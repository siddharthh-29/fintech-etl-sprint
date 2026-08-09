import sqlite3
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Executive Home", layout="wide")


def run_query(query):
  conn = sqlite3.connect("financials.db")
  try:
    df = pd.read_sql(query, conn)
  except Exception:
    df = pd.DataFrame()
  conn.close()
  return df


st.title("🏠 Nifty 100 Analytics — Executive Home")

# Fetch ratios and companies
ratios_df = run_query("SELECT * FROM financial_ratios")
comp_df = run_query("SELECT * FROM companies")

if not ratios_df.empty:
  ratios_df.columns = [c.lower() for c in ratios_df.columns]
  id_col = "company_id" if "company_id" in ratios_df.columns else "ticker"

  col1, col2, col3 = st.columns(3)
  with col1:
    avg_roe = (
        ratios_df["roe"].astype(float).mean() if "roe" in ratios_df.columns else 0
    )
    st.metric("Average Portfolio ROE", f"{avg_roe:.2f}%")
  with col2:
    med_pe = (
        ratios_df["pe"].astype(float).median() if "pe" in ratios_df.columns else 0
    )
    st.metric("Median Portfolio P/E", f"{med_pe:.2f}")
  with col3:
    med_de = (
        ratios_df["debt_to_equity"].astype(float).median()
        if "debt_to_equity" in ratios_df.columns
        else 0
    )
    st.metric("Median D/E Ratio", f"{med_de:.2f}")

  st.markdown("---")
  st.subheader("⭐ Top 5 Companies by Quality Score (ROE & Margin)")

  if not comp_df.empty:
    comp_df.columns = [c.lower() for c in comp_df.columns]
    comp_key = "company_id" if "company_id" in comp_df.columns else "ticker"
    merged = pd.merge(
        ratios_df,
        comp_df,
        left_on=id_col,
        right_on=comp_key,
        how="inner",
        suffixes=("", "_comp"),
    )
    if "roe" in merged.columns and "npm" in merged.columns:
      merged["quality_score"] = pd.to_numeric(
          merged["roe"], errors="coerce"
      ).fillna(0) + pd.to_numeric(merged["npm"], errors="coerce").fillna(0)
      top5 = (
          merged.sort_values(by="quality_score", ascending=False)
          .head(5)[
              [
                  id_col,
                  (
                      "company_name"
                      if "company_name" in merged.columns
                      else id_col
                  ),
                  "sector" if "sector" in merged.columns else id_col,
                  "quality_score",
              ]
          ]
          .drop_duplicates(subset=[id_col])
      )
      st.dataframe(top5, use_container_width=True)
    else:
      st.info("Insufficient metrics to compute composite scores.")
else:
  st.warning(
      "No financial ratio data found. Please verify your database tables."
  )