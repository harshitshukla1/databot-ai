import os
os.environ["LANGSMITH_TRACING"] = "false"

from langchain_openai import ChatOpenAI
from src.config import config
from src.storage import postgres_client as pg

llm = ChatOpenAI(
    base_url=config.GROK_API_URL,
    api_key=config.GROK_API_KEY,
    model=config.GROK_MODEL,
    temperature=0,
    max_tokens=120
)

def run_agent(user_message):
    q = user_message.lower().strip()

    # FAST ROUTES - no LLM
    if "how many customer" in q or "count customer" in q or q == "how many customers?":
        n = pg.run_query("SELECT COUNT(*) AS cnt FROM customers")[0]["cnt"]
        return f"There are {n} customers."

    if "top customer" in q or "highest revenue" in q or "by revenue" in q:
        row = pg.run_query("SELECT name, revenue FROM customers ORDER BY revenue DESC LIMIT 1")[0]
        return f"Top customer is {row['name']} with revenue ₹{int(row['revenue'])}."

    if "failed pipeline" in q or "failed pipelines" in q:
        rows = pg.run_query("SELECT pipeline_name, error_message FROM pipeline_runs WHERE status='failed' ORDER BY created_at DESC")
        if not rows:
            return "No failed pipelines found."
        lines = [f"- {r['pipeline_name']}: {r['error_message']}" for r in rows]
        return "Failed pipelines:\n" + "\n".join(lines)

    if "list tables" in q or "what tables" in q:
        rows = pg.run_query("""
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema='public'
            ORDER BY table_name
        """)
        return "Tables: " + ", ".join([r["table_name"] for r in rows])

    if "schema of" in q:
        table = q.replace("schema of", "").strip().replace("?", "")
        rows = pg.run_query("""
            SELECT column_name, data_type
            FROM information_schema.columns
            WHERE table_name = %s
            ORDER BY ordinal_position
        """, (table,))
        if not rows:
            return f"Table '{table}' not found."
        return "Schema of " + table + ":\n" + "\n".join([f"- {r['column_name']}: {r['data_type']}" for r in rows])

    if "null value" in q or "documentation" in q or "guide" in q:
        try:
            from src.rag.knowledge_base import search_documents
            results = search_documents(user_message, top_k=1)
            if results:
                return f"From {results[0]['filename']}:\n{results[0]['content'][:300]}"
        except Exception as e:
            return f"RAG error: {str(e)}"

    # FALLBACK - LLM only
    prompt = f"""
You are DataBot AI.
Answer briefly in 1-2 lines.
If user asks about business/data and exact data is not available, say that clearly.

User question: {user_message}
"""
    try:
        reply = llm.invoke(prompt).content
        try:
            pg.run_query(
                "INSERT INTO conversations (user_message, ai_response, agent_used) VALUES (%s, %s, %s)",
                (user_message, reply, "fast_hybrid_agent")
            )
        except:
            pass
        return reply
    except Exception as e:
        return f"Could not process: {str(e)}"
