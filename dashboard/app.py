import sys
sys.path.append('/workspaces/databot-ai')

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from src.storage import postgres_client as pg
from src.rag.knowledge_base import search_documents, add_document

st.set_page_config(page_title="DataBot AI", page_icon="🤖", layout="wide")

st.markdown("""<style>
[data-testid="stAppViewContainer"] {background: #0e1117;}
[data-testid="stHeader"] {background: transparent;}
</style>""", unsafe_allow_html=True)

st.title("🤖 DataBot AI")
st.caption("AI Data Engineering Agent | LangGraph | RAG | Groq | MinIO | Neon")

c1, c2, c3, c4 = st.columns(4)
try:
    cust = pg.run_query("SELECT COUNT(*) AS c FROM customers")[0]["c"]
    rev = pg.run_query("SELECT COALESCE(SUM(revenue),0) AS r FROM customers")[0]["r"]
    pipe = pg.run_query("SELECT COUNT(*) AS c FROM pipeline_runs")[0]["c"]
    fail = pg.run_query("SELECT COUNT(*) AS c FROM pipeline_runs WHERE status='failed'")[0]["c"]
    c1.metric("Customers", cust)
    c2.metric("Revenue", f"Rs {int(rev):,}")
    c3.metric("Pipelines", pipe)
    c4.metric("Failed", fail)
except:
    pass

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(["Chat", "Data", "Pipelines", "Schema", "RAG", "Architecture"])

with tab1:
    st.subheader("Chat with AI Agent")
    st.write("Ask any question about your data in plain English.")
    if "msgs" not in st.session_state:
        st.session_state.msgs = []
    q1, q2, q3 = st.columns(3)
    quick = None
    with q1:
        if st.button("Count Customers"): quick = "How many customers do we have?"
    with q2:
        if st.button("Top Customer"): quick = "Who is our top customer by revenue?"
    with q3:
        if st.button("Failed Pipelines"): quick = "Show me all failed pipelines"
    for m in st.session_state.msgs:
        with st.chat_message(m["role"]):
            st.write(m["content"])
    prompt = st.chat_input("Type your question here...")
    if quick: prompt = quick
    if prompt:
        st.session_state.msgs.append({"role": "user", "content": prompt})
        with st.chat_message("user"): st.write(prompt)
        with st.chat_message("assistant"):
            with st.spinner("Processing your question..."):
                from src.agents.graph import run_agent
                reply = run_agent(prompt)
            st.write(reply)
        st.session_state.msgs.append({"role": "assistant", "content": reply})
        st.rerun()

with tab2:
    st.subheader("Data Explorer")
    d1, d2 = st.columns(2)
    with d1:
        st.write("**Customer Records**")
        try:
            df = pd.DataFrame(pg.run_query("SELECT name, email, city, revenue FROM customers ORDER BY revenue DESC"))
            st.dataframe(df, use_container_width=True)
        except Exception as e: st.error(str(e))
    with d2:
        st.write("**Revenue by City**")
        try:
            df = pd.DataFrame(pg.run_query("SELECT city, SUM(revenue) AS total FROM customers GROUP BY city ORDER BY total DESC"))
            fig = px.bar(df, x="city", y="total", color="total", color_continuous_scale="Purples", template="plotly_dark")
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig, use_container_width=True)
        except Exception as e: st.error(str(e))
    st.write("**Revenue Distribution**")
    try:
        df = pd.DataFrame(pg.run_query("SELECT name, revenue FROM customers ORDER BY revenue DESC"))
        fig = px.pie(df, values="revenue", names="name", template="plotly_dark", hole=0.4, color_discrete_sequence=px.colors.sequential.Purples_r)
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, use_container_width=True)
    except: pass

with tab3:
    st.subheader("Pipeline Monitor")
    p1, p2 = st.columns(2)
    try:
        df = pd.DataFrame(pg.run_query("SELECT pipeline_name, status, records_processed, error_message FROM pipeline_runs ORDER BY created_at DESC"))
        with p1:
            st.write("**Success vs Failed**")
            counts = df["status"].value_counts().reset_index()
            counts.columns = ["status", "count"]
            fig = px.pie(counts, values="count", names="status", color="status", color_discrete_map={"success": "#38ef7d", "failed": "#f45c43"}, template="plotly_dark", hole=0.5)
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig, use_container_width=True)
        with p2:
            st.write("**Records Processed**")
            fig = px.bar(df, x="pipeline_name", y="records_processed", color="status", color_discrete_map={"success": "#38ef7d", "failed": "#f45c43"}, template="plotly_dark")
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig, use_container_width=True)
        st.write("**All Pipeline Runs**")
        st.dataframe(df, use_container_width=True)
    except Exception as e: st.error(str(e))

with tab4:
    st.subheader("Schema Copilot")
    st.write("Monitor database schema changes and get AI-powered suggestions.")
    s1, s2 = st.columns(2)
    with s1:
        st.write("**Current Table Schema**")
        try:
            tables = pg.get_all_tables()
            sel = st.selectbox("Select Table", [t["table_name"] for t in tables])
            if sel:
                schema = pg.get_table_schema(sel)
                st.dataframe(pd.DataFrame(schema), use_container_width=True)
        except Exception as e: st.error(str(e))
    with s2:
        st.write("**Schema Change History**")
        try:
            changes = pg.run_query("SELECT table_name, change_type, column_name, new_type, approved FROM schema_changes ORDER BY created_at DESC")
            if changes:
                for c in changes:
                    status = "Approved" if c["approved"] else "Pending"
                    icon = "✅" if c["approved"] else "⏳"
                    st.write(f"{icon} **{c['table_name']}**.{c['column_name']} - Type: {c['new_type']} - Status: {status}")
            else: st.info("No schema changes detected yet.")
        except: st.info("No schema changes detected yet.")

with tab5:
    st.subheader("Knowledge Base (RAG)")
    st.write("This is where the AI stores and retrieves documentation to answer your questions.")

    # RAG Architecture Diagram
    st.write("**How RAG Works in DataBot AI:**")
    fig = go.Figure()

    # Nodes
    nodes_x = [0, 1, 2, 3, 4]
    nodes_y = [1, 1, 1, 1, 1]
    labels = ["User Question", "Embedding Model", "Vector Search", "Context + LLM", "Answer"]
    colors = ["#667eea", "#764ba2", "#f093fb", "#f5576c", "#38ef7d"]

    # Draw arrows (lines)
    for i in range(len(nodes_x) - 1):
        fig.add_trace(go.Scatter(
            x=[nodes_x[i] + 0.15, nodes_x[i+1] - 0.15],
            y=[1, 1],
            mode="lines",
            line=dict(color="white", width=2),
            showlegend=False,
            hoverinfo="skip"
        ))
        # Arrow head
        fig.add_annotation(
            x=nodes_x[i+1] - 0.15, y=1,
            ax=nodes_x[i+1] - 0.3, ay=1,
            xref="x", yref="y", axref="x", ayref="y",
            showarrow=True,
            arrowhead=2, arrowsize=1.5, arrowcolor="white"
        )

    # Draw nodes
    for x, label, color in zip(nodes_x, labels, colors):
        fig.add_trace(go.Scatter(
            x=[x], y=[1],
            mode="markers+text",
            marker=dict(size=50, color=color, line=dict(width=2, color="white")),
            text=[label],
            textposition="bottom center",
            textfont=dict(color="white", size=11),
            showlegend=False,
            hoverinfo="text",
            hovertext=label
        ))

    # Document Store
    fig.add_trace(go.Scatter(
        x=[2], y=[0.3],
        mode="markers+text",
        marker=dict(size=40, color="#764ba2", symbol="square", line=dict(width=2, color="white")),
        text=["Document Store\n(Postgres + MinIO)"],
        textposition="bottom center",
        textfont=dict(color="white", size=10),
        showlegend=False
    ))
    fig.add_trace(go.Scatter(
        x=[2, 2], y=[0.75, 0.5],
        mode="lines",
        line=dict(color="white", width=2, dash="dot"),
        showlegend=False
    ))

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[-0.5, 4.5]),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[-0.2, 1.5]),
        height=350,
        margin=dict(l=20, r=20, t=20, b=20)
    )
    st.plotly_chart(fig, use_container_width=True)

    # RAG Steps explained
    st.write("**Step-by-Step Process:**")
    st.write("1. **User Question** - You type a question in natural language")
    st.write("2. **Embedding Model** - Question is converted to a vector (numbers)")
    st.write("3. **Vector Search** - System finds most similar documents in the database")
    st.write("4. **Context + LLM** - Relevant documents are sent to AI along with your question")
    st.write("5. **Answer** - AI generates accurate answer based on your documents")

    st.markdown("---")

    r1, r2 = st.columns(2)
    with r1:
        st.write("**Stored Documents**")
        try:
            docs = pg.run_query("SELECT filename, LEFT(content, 150) AS preview FROM documents")
            if docs:
                for d in docs:
                    with st.expander(f"Document: {d['filename']}"):
                        st.write(d["preview"])
            else: st.info("No documents added yet.")
        except: st.info("No documents added yet.")
    with r2:
        st.write("**Search Documents**")
        sq = st.text_input("Enter search query", placeholder="e.g. NULL values, pipeline failures")
        if sq:
            results = search_documents(sq)
            for r in results:
                st.success(f"**{r['filename']}** (relevance: {r['score']:.2f})")
                st.write(r["content"][:200])

    st.markdown("---")
    st.write("**Add New Document to Knowledge Base**")
    dn = st.text_input("Document Name", placeholder="e.g. pipeline_guide.txt")
    dc = st.text_area("Document Content", height=100, placeholder="Write documentation here...")
    if st.button("Add Document"):
        if dn and dc:
            add_document(dn, dc)
            st.success(f"Document '{dn}' added successfully.")
            st.rerun()
        else:
            st.warning("Please provide both name and content.")

with tab6:
    st.subheader("System Architecture")
    st.write("Complete architecture of DataBot AI showing how all components connect.")

    fig = go.Figure()

    # Layer 1: User Interface
    boxes = [
        {"x": 1, "y": 5, "text": "Telegram Bot", "color": "#667eea"},
        {"x": 3, "y": 5, "text": "Streamlit Dashboard", "color": "#667eea"},
    ]
    # Layer 2: AI Brain
    boxes += [
        {"x": 2, "y": 4, "text": "LangGraph Agent\n(AI Brain)", "color": "#f093fb"},
    ]
    # Layer 3: Tools
    boxes += [
        {"x": 0.5, "y": 3, "text": "SQL Tool", "color": "#764ba2"},
        {"x": 2, "y": 3, "text": "RAG Tool", "color": "#764ba2"},
        {"x": 3.5, "y": 3, "text": "Schema Tool", "color": "#764ba2"},
    ]
    # Layer 4: Storage
    boxes += [
        {"x": 0.5, "y": 2, "text": "Neon Postgres\n(Database)", "color": "#38ef7d"},
        {"x": 2, "y": 2, "text": "Embedding Model\n(MiniLM)", "color": "#38ef7d"},
        {"x": 3.5, "y": 2, "text": "MinIO\n(Data Lake)", "color": "#38ef7d"},
    ]
    # Layer 5: AI
    boxes += [
        {"x": 2, "y": 1, "text": "Groq LLM\n(llama-3.1-8b)", "color": "#f5576c"},
    ]

    # Draw boxes
    for b in boxes:
        fig.add_shape(
            type="rect",
            x0=b["x"]-0.45, y0=b["y"]-0.3,
            x1=b["x"]+0.45, y1=b["y"]+0.3,
            fillcolor=b["color"],
            line=dict(color="white", width=1),
            opacity=0.8
        )
        fig.add_trace(go.Scatter(
            x=[b["x"]], y=[b["y"]],
            mode="text",
            text=[b["text"]],
            textfont=dict(color="white", size=10),
            showlegend=False,
            hoverinfo="skip"
        ))

    # Connections
    connections = [
        (1, 5, 2, 4), (3, 5, 2, 4),
        (2, 4, 0.5, 3), (2, 4, 2, 3), (2, 4, 3.5, 3),
        (0.5, 3, 0.5, 2), (2, 3, 2, 2), (3.5, 3, 3.5, 2),
        (2, 4, 2, 1),
    ]
    for x1, y1, x2, y2 in connections:
        fig.add_trace(go.Scatter(
            x=[x1, x2], y=[y1-0.3, y2+0.3],
            mode="lines",
            line=dict(color="rgba(255,255,255,0.4)", width=1.5),
            showlegend=False,
            hoverinfo="skip"
        ))

    # Layer Labels
    labels = [
        (4.3, 5, "User Interface"),
        (4.3, 4, "AI Brain"),
        (4.3, 3, "Agent Tools"),
        (4.3, 2, "Storage Layer"),
        (4.3, 1, "LLM Provider"),
    ]
    for x, y, text in labels:
        fig.add_trace(go.Scatter(
            x=[x], y=[y],
            mode="text",
            text=[text],
            textfont=dict(color="rgba(255,255,255,0.5)", size=10),
            showlegend=False
        ))

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[-0.5, 5]),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[0.3, 5.7]),
        height=500,
        margin=dict(l=20, r=20, t=20, b=20)
    )
    st.plotly_chart(fig, use_container_width=True)

    st.write("**Technology Stack:**")
    tc1, tc2, tc3 = st.columns(3)
    with tc1:
        st.write("**AI Layer**")
        st.write("- LangGraph (Agent)")
        st.write("- Groq LLM (Fast AI)")
        st.write("- MiniLM (Embeddings)")
        st.write("- RAG (Doc Search)")
    with tc2:
        st.write("**Storage Layer**")
        st.write("- Neon Postgres (DB)")
        st.write("- MinIO (Data Lake)")
        st.write("- Vector Store (RAG)")
    with tc3:
        st.write("**Interface Layer**")
        st.write("- Streamlit (Dashboard)")
        st.write("- Telegram Bot (Chat)")
        st.write("- Schema Copilot")

st.markdown("---")
st.caption("DataBot AI v1.0 | LangGraph | RAG | Groq | MinIO | Neon Postgres")
