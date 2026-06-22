from langchain.tools import tool
from src.storage import postgres_client as pg

@tool
def run_sql_query(query: str) -> str:
    """
    Execute a SQL query on the database and return results.
    Use this to fetch data, count rows, or analyze tables.
    """
    try:
        results = pg.run_query(query)
        if not results:
            return "Query executed. No rows returned."
        output = []
        for row in results[:20]:
            output.append(str(dict(row)))
        return f"Results ({len(results)} rows):\n" + "\n".join(output)
    except Exception as e:
        return f"SQL Error: {str(e)}"

@tool
def get_table_info(table_name: str) -> str:
    """
    Get schema/structure of a table.
    Use this to understand what columns a table has.
    """
    try:
        schema = pg.get_table_schema(table_name)
        if not schema:
            return f"Table '{table_name}' not found."
        output = f"Table: {table_name}\nColumns:\n"
        for col in schema:
            output += f"  - {col['column_name']}: {col['data_type']}\n"
        return output
    except Exception as e:
        return f"Error: {str(e)}"

@tool
def list_all_tables(dummy: str = "") -> str:
    """
    List all tables in the database.
    Use this when user asks what tables exist.
    """
    try:
        tables = pg.get_all_tables()
        names = [t['table_name'] for t in tables]
        return f"Tables in database: {', '.join(names)}"
    except Exception as e:
        return f"Error: {str(e)}"
