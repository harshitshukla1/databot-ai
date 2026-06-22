import pandas as pd
from src.storage import postgres_client as pg
from src.alerts.telegram_alerts import send_schema_approval_request
import uuid

def get_csv_schema(filepath: str) -> dict:
    """CSV ka schema nikalo"""
    df = pd.read_csv(filepath)
    schema = {}
    for col in df.columns:
        dtype = str(df[col].dtype)
        if 'int' in dtype:
            schema[col] = 'integer'
        elif 'float' in dtype:
            schema[col] = 'float'
        else:
            schema[col] = 'varchar'
    return schema

def get_db_schema(table_name: str) -> dict:
    """Database table ka schema nikalo"""
    cols = pg.get_table_schema(table_name)
    schema = {}
    for col in cols:
        schema[col['column_name']] = col['data_type']
    return schema

def detect_changes(table_name: str, csv_filepath: str) -> list:
    """CSV aur DB schema compare karo"""
    csv_schema = get_csv_schema(csv_filepath)
    db_schema  = get_db_schema(table_name)
    
    changes = []
    for col, dtype in csv_schema.items():
        if col not in db_schema:
            changes.append({
                'type'   : 'NEW_COLUMN',
                'column' : col,
                'dtype'  : dtype,
                'sql'    : f"ALTER TABLE {table_name} ADD COLUMN {col} {dtype};"
            })
    
    return changes

def run_schema_check(table_name: str, csv_filepath: str):
    """Full schema check + Telegram approval bhejo"""
    print(f"🔍 Checking schema for {table_name}...")
    changes = detect_changes(table_name, csv_filepath)
    
    if not changes:
        print("✅ No schema changes detected!")
        return []
    
    print(f"⚠️  {len(changes)} change(s) detected!")
    
    for change in changes:
        run_id = str(uuid.uuid4())[:8]
        print(f"  - {change['type']}: {change['column']} ({change['dtype']})")
        
        # DB me log karo
        pg.run_query("""
            INSERT INTO schema_changes (table_name, change_type, column_name, new_type, approved)
            VALUES (%s, %s, %s, %s, FALSE)
        """, (table_name, change['type'], change['column'], change['dtype']))
        
        # Telegram pe approval request bhejo
        send_schema_approval_request(
            table  = table_name,
            column = change['column'],
            change = change['sql'],
            run_id = run_id
        )
        print(f"  📱 Approval request sent to Telegram! ID: {run_id}")
    
    return changes
