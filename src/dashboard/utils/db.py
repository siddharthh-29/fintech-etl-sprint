import sqlite3
import pandas as pd
import streamlit as st

DB_PATH = "financials.db"

@st.cache_data(ttl=600)
def run_query(query, params=()):
    conn = sqlite3.connect(DB_PATH)
    try:
        df = pd.read_sql(query, conn, params=params)
    except Exception as e:
        df = pd.DataFrame()
    conn.close()
    df.columns = [c.lower() for c in df.columns]
    return df

def get_companies():
    return run_query("SELECT * FROM companies")

def get_ratios(ticker=None, year=None):
    if ticker and year:
        return run_query("SELECT * FROM financial_ratios WHERE (company_id = ? OR ticker = ?) AND year = ?", (ticker, ticker, year))
    elif ticker:
        return run_query("SELECT * FROM financial_ratios WHERE company_id = ? OR ticker = ?", (ticker, ticker))
    return run_query("SELECT * FROM financial_ratios")

def get_pl(ticker):
    return run_query("SELECT * FROM profit_and_loss WHERE company_id = ? OR ticker = ?", (ticker, ticker))

def get_bs(ticker):
    return run_query("SELECT * FROM balance_sheet WHERE company_id = ? OR ticker = ?", (ticker, ticker))

def get_cf(ticker):
    try:
        return run_query("SELECT * FROM cash_flow WHERE company_id = ? OR ticker = ?", (ticker, ticker))
    except Exception:
        return pd.DataFrame()

def get_sectors():
    df = get_companies()
    if "sector" in df.columns:
        return df["sector"].dropna().unique().tolist()
    return []

def get_peers(group_name):
    return run_query("SELECT * FROM peer_percentiles WHERE peer_group_name = ?", (group_name,))

def get_valuation(ticker=None):
    if ticker:
        return run_query("SELECT * FROM valuation_summary WHERE company_id = ? OR ticker = ?", (ticker, ticker))
    try:
        return run_query("SELECT * FROM valuation_summary")
    except Exception:
        return pd.DataFrame()