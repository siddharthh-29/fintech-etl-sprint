import sqlite3
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Trend Analysis", layout="wide")


def run_query(query, params=()):
  conn = sqlite3.connect("financials.db")
  try:
    df = pd.read_sql(query, conn, params=params)
  except Exception:
    df = pd.DataFrame()
  conn.close()
  return df


st.title("📈 Multi-Metric Trend Analysis")

comp_df = run_query(
    "SELECT DISTINCT company_id FROM financial_ratios ORDER BY company_id"
)
if comp_df.empty:
  st.warning("No financial ratio history found in database.")
else:
  tickers = comp_df["company_id"].tolist()
  selected_ticker = st.selectbox("Select Company Ticker", tickers)

  df_trend = run_query(
      "SELECT * FROM financial_ratios WHERE company_id = ? ORDER BY year ASC",
      (selected_ticker,),
  )
  if not df_trend.empty:
    st.markdown(f"### Historical Ratios for {selected_ticker}")
    st.dataframe(df_trend, use_container_width=True)

    # Plot trend chart if numeric columns exist
    numeric_cols = df_trend.select_dtypes(
        include=["number"]
    ).columns.tolist()
    if "year" in numeric_cols:
      numeric_cols.remove("year")
    if numeric_cols:
      selected_metric = st.selectbox("Select Metric to Plot", numeric_cols)
      st.line_chart(df_trend.set_index("year")[selected_metric])
  else:
    st.info(f"No ratio history found for {selected_ticker}.")