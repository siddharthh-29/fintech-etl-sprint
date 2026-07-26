import sqlite3
import pandas as pd

try:
    conn = sqlite3.connect('db/nifty100.db')
    tables = pd.read_sql("SELECT name FROM sqlite_master WHERE type='table';", conn)['name'].tolist()
    
    print('\n--- DATABASE ROW COUNTS ---')
    for table in tables:
        count = pd.read_sql(f"SELECT COUNT(*) FROM {table}", conn).iloc[0,0]
        print(f"{table}: {count} rows")
        
except Exception as e:
    print(f"Error: {e}")
finally:
    if 'conn' in locals():
        conn.close()