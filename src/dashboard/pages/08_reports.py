import os
import sys

current_dir = os.path.dirname(os.path.abspath(__file__))
while current_dir != os.path.dirname(current_dir):
  if os.path.exists(os.path.join(current_dir, "financials.db")) or os.path.exists(
      os.path.join(current_dir, "src")
  ):
    if current_dir not in sys.path:
      sys.path.insert(0, current_dir)
    break
  current_dir = os.path.dirname(current_dir)

import pandas as pd
import streamlit as st
from src.dashboard.utils.db import get_companies, run_query

st.title("📄 Annual Reports & Filings Repository")

comp_df = get_companies()
tickers = (
    comp_df["company_id"].astype(str).tolist()
    if not comp_df.empty
    else ["RELIANCE"]
)
selected_ticker = st.selectbox(
    "Select Company for Annual Reports", tickers, key="report_ticker"
)

reports_df = run_query(
    "SELECT * FROM annual_reports WHERE company_id = ?", (selected_ticker,)
)

if not reports_df.empty:
  st.subheader(f"📂 Available Filings for {selected_ticker}")
  for _, row in reports_df.iterrows():
    year = row.get("year", "N/A")
    url = row.get("bse_url", "#")
    st.markdown(f"- **FY {year}**: [View BSE PDF Document]({url})")
else:
  st.info(
      f"No annual report links indexed for {selected_ticker}. Showing sample"
      " fallback."
  )
  st.markdown(
      f"- **FY 2024**: [View BSE PDF Document](https://www.bseindia.com)"
  )