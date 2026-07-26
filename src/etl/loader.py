import os
import sys
import sqlite3
import pandas as pd
from dotenv import load_dotenv

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from normaliser import normalize_year, normalize_ticker
from validator import DataValidator

load_dotenv()
RAW_DATA_DIR = os.getenv("RAW_DATA_DIR", "data/raw")
DB_PATH = os.getenv("DB_PATH", "financials.db")

validator = DataValidator()

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def process_and_load(file_path: str, table_name: str, conn: sqlite3.Connection):
    print(f"Loading {file_path} into '{table_name}'...")
    df = pd.read_excel(file_path)
    
    if 'Ticker' in df.columns:
        df['Ticker'] = df['Ticker'].apply(normalize_ticker)
        if table_name != 'companies':
            comp_df = pd.read_sql("SELECT company_id, ticker FROM companies", conn)
            df = df.merge(comp_df, left_on='Ticker', right_on='ticker', how='inner')
            df.drop(columns=['Ticker', 'ticker'], inplace=True)
            
    if 'Year' in df.columns:
        df['Year'] = df['Year'].apply(normalize_year)
        df.rename(columns={'Year': 'year'}, inplace=True)
        
    df.columns = [c.lower().replace(' ', '_') for c in df.columns]
    
    # Ensure company_id exists for the companies master table
    if table_name == 'companies':
        if 'company_id' not in df.columns:
            if 'id' in df.columns:
                df.rename(columns={'id': 'company_id'}, inplace=True)
            elif 'ticker' in df.columns:
                df['company_id'] = df['ticker']
            else:
                df['company_id'] = range(1, len(df) + 1)
                
    if table_name == 'companies' and 'ticker' in df.columns:
        df = validator.dq01_pk_uniqueness(df, table_name, 'ticker')
    elif 'company_id' in df.columns and 'year' in df.columns:
        df = validator.dq02_composite_pk(df, table_name, 'company_id', 'year')
        
    df = validator.dq04_balance_sheet_match(df, table_name)
    df = validator.dq06_positive_sales(df, table_name)
    
    loaded_rows = len(df)
    df.to_sql(name=table_name, con=conn, if_exists='append', index=False)
    print(f" -> Success: {loaded_rows} loaded.")

def run_pipeline():
    print("--- ETL Pipeline Started ---")
    conn = get_db_connection()
    files = [f for f in os.listdir(RAW_DATA_DIR) if f.endswith('.xlsx')]
    
    companies_file = next((f for f in files if 'companies' in f.lower()), None)
    if companies_file:
        process_and_load(os.path.join(RAW_DATA_DIR, companies_file), 'companies', conn)
        files.remove(companies_file)
        
    for file in files:
        table_name = file.replace('.xlsx', '').lower().replace(' ', '_')
        process_and_load(os.path.join(RAW_DATA_DIR, file), table_name, conn)
        
    conn.close()

if __name__ == '__main__':
    run_pipeline()