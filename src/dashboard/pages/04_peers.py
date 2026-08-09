import sqlite3
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Peer Comparison", layout="wide")


def run_query(query, params=()):
  conn = sqlite3.connect("financials.db")
  try:
    df = pd.read_sql(query, conn, params=params)
  except Exception:
    df = pd.DataFrame()
  conn.close()
  return df


st.title("👥 Peer Comparison & Radar Analysis")

# Get sectors from companies table
sec_df = run_query(
    "SELECT DISTINCT sector FROM companies WHERE sector IS NOT NULL"
)
if sec_df.empty or "sector" not in sec_df.columns:
  st.warning("No sectors found in companies table.")
else:
  sectors = sec_df["sector"].dropna().tolist()
  selected_sector = st.selectbox("Select Sector Peer Group", sectors)

  # Fetch companies and ratios for this sector
  query = """
        SELECT c.company_id, c.company_name, c.sector, r.year, r.roe, r.roce, r.npm, r.opm, r.debt_to_equity, r.pe
        FROM companies c
        LEFT JOIN financial_ratios r ON c.company_id = r.company_id
        WHERE c.sector = ?
    """
  df_sector = run_query(query, (selected_sector,))
  if not df_sector.empty:
    st.markdown(f"### Sector Peers: {selected_sector}")
    st.dataframe(df_sector, use_container_width=True)
  else:
    st.info(f"No financial records found for sector '{selected_sector}'.")