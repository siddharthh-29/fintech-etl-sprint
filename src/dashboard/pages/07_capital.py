import sqlite3
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Capital Allocation", layout="wide")


def run_query(query):
  conn = sqlite3.connect("financials.db")
  try:
    df = pd.read_sql(query, conn)
  except Exception:
    df = pd.DataFrame()
  conn.close()
  return df


st.title("🗺️ Capital Allocation Pattern Map")

df_ratios = run_query(
    "SELECT company_id, year, roce, roe, debt_to_equity FROM"
    " financial_ratios"
)

if not df_ratios.empty:
  st.markdown("### Capital Efficiency Matrix (ROCE vs Debt-to-Equity)")
  st.dataframe(df_ratios, use_container_width=True)

  if (
      "roce" in df_ratios.columns
      and "debt_to_equity" in df_ratios.columns
  ):
    st.scatter_chart(
        df_ratios.dropna(subset=["roce", "debt_to_equity"]),
        x="debt_to_equity",
        y="roce",
        color="company_id",
    )
else:
  st.info("Insufficient data to generate Capital Allocation Map.")