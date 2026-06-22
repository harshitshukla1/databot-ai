import sys
sys.path.append('/workspaces/databot-ai')
import psycopg2
from src.config import config

conn = psycopg2.connect(config.DATABASE_URL)
cur = conn.cursor()

customers = [
    ('Rahul Sharma', 'rahul@gmail.com', 'Mumbai', 45000),
    ('Priya Singh', 'priya@gmail.com', 'Delhi', 82000),
    ('Amit Kumar', 'amit@gmail.com', 'Bangalore', 63000),
    ('Neha Gupta', 'neha@gmail.com', 'Chennai', 29000),
    ('Rohit Verma', 'rohit@gmail.com', 'Pune', 91000),
    ('Anjali Mehta', 'anjali@gmail.com', 'Hyderabad', 54000),
    ('Vikram Joshi', 'vikram@gmail.com', 'Kolkata', 37000),
    ('Pooja Patel', 'pooja@gmail.com', 'Ahmedabad', 71000),
    ('Suresh Rao', 'suresh@gmail.com', 'Mumbai', 48000),
    ('Kavya Nair', 'kavya@gmail.com', 'Bangalore', 95000),
]

cur.executemany("INSERT INTO customers (name, email, city, revenue) VALUES (%s, %s, %s, %s)", customers)

runs = [
    ('csv_ingestion', 'success', 1000, None),
    ('api_sync', 'failed', 0, 'Connection timeout'),
    ('data_transform', 'success', 500, None),
    ('schema_check', 'success', 200, None),
    ('data_export', 'failed', 0, 'Permission denied'),
]

cur.executemany("INSERT INTO pipeline_runs (pipeline_name, status, records_processed, error_message) VALUES (%s, %s, %s, %s)", runs)

conn.commit()
conn.close()
print('✅ Sample data inserted!')
