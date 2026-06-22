import psycopg2
import psycopg2.extras
from src.config import config

def get_connection():
    return psycopg2.connect(config.DATABASE_URL)

def run_query(sql, params=None):
    conn = get_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    try:
        cur.execute(sql, params)
        conn.commit()
        try:
            return cur.fetchall()
        except:
            return []
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def get_table_schema(table_name):
    sql = """
        SELECT column_name, data_type 
        FROM information_schema.columns
        WHERE table_name = %s
        ORDER BY ordinal_position
    """
    return run_query(sql, (table_name,))

def get_all_tables():
    sql = """
        SELECT table_name FROM information_schema.tables
        WHERE table_schema = 'public'
    """
    return run_query(sql)
