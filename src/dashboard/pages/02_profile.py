import sqlite3
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Company Profile", layout="wide")


def run_query(query, params=()):
  conn = sqlite3.connect("financials.db")
  try:
    df = pd.read_sql(query, conn, params=params)
  except Exception:
    df = pd.DataFrame()
  conn.close()
  return df


st.title("🔍 Company Financial Profile")

comp_df = run_query(
    "SELECT company_id, company_name FROM companies ORDER BY company_id"
)
if comp_df.empty:
  st.error(
      "No companies found in database. Please run your ETL data loader first."
  )
else:
  comp_options = (
      comp_df["company_id"] + " - " + comp_df["company_name"].fillna("")
  ).tolist()
  selected = st.selectbox("Search Company (Ticker / Name)", comp_options)
  ticker = selected.split(" - ")[0]

  # Fetch company details
  profile = run_query("SELECT * FROM companies WHERE company_id = ?", (ticker,))
  if not profile.empty:
    st.markdown("### Executive Summary")
    st.write(profile.iloc[0].to_dict())

  # P&L Table
  st.markdown("### Profit & Loss Statement")
  pl_df = run_query(
      "SELECT * FROM profit_and_loss WHERE company_id = ? ORDER BY year DESC",
      (ticker,),
  )
  if not pl_df.empty:
    st.dataframe(pl_df, use_container_width=True)
  else:
    st.info("No P&L records found for this ticker.")

  # Balance Sheet Table
  st.markdown("### Balance Sheet Statement")
  bs_df = run_query(
      "SELECT * FROM balance_sheet WHERE company_id = ? ORDER BY year DESC",
      (ticker,),
  )
  if not bs_df.empty:
    st.dataframe(bs_df, use_container_width=True)
  else:
    st.info("No Balance Sheet records found for this ticker.")