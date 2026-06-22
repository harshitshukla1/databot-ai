from langchain.tools import tool
from src.storage import postgres_client as pg

@tool
def detect_schema_change(table_name: str) -> str:
    """Check current schema of a table and detect any changes."""
    try:
        schema = pg.get_table_schema(table_name)
        output = f"Current schema of '{table_name}':\n"
        for col in schema:
            output += f"  - {col['column_name']}: {col['data_type']}\n"
        return output
    except Exception as e:
        return f"Error: {str(e)}"

@tool
def apply_schema_change(sql: str) -> str:
    """Apply a schema change (ALTER TABLE) to the database."""
    try:
        pg.run_query(sql)
        return f"✅ Schema change applied: {sql}"
    except Exception as e:
        return f"Error: {str(e)}"
