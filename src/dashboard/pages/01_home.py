import os
import sys

# Automatically find and add the project root to Python path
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
import plotly.express as px
import streamlit as st
from src.dashboard.utils.db import get_companies, get_ratios

st.title("🏠 Nifty 100 Analytics - Executive Home")

# Sidebar Year Selector
years = [2024, 2023, 2022, 2021, 2020, 2019]
selected_year = st.sidebar.selectbox("Select Fiscal Year", years, index=0)

ratios_df = get_ratios(year=selected_year)
comp_df = get_companies()

if ratios_df.empty:
  ratios_df = get_ratios()  # Fallback if specific year filter yields nothing

# Merge with companies for sector data
if not comp_df.empty and not ratios_df.empty:
  comp_df.columns = [c.lower() for c in comp_df.columns]
  ratios_df.columns = [c.lower() for c in ratios_df.columns]
  comp_key = "company_id" if "company_id" in comp_df.columns else "ticker"
  ratio_key = "company_id" if "company_id" in ratios_df.columns else "ticker"
  df = pd.merge(
      ratios_df,
      comp_df,
      left_on=ratio_key,
      right_on=comp_key,
      how="left",
      suffixes=("", "_comp"),
  )
else:
  df = ratios_df

st.subheader(f"📈 Key Portfolio Metrics ({selected_year})")

col1, col2, col3 = st.columns(3)
with col1:
  avg_roe = df["roe"].mean() if "roe" in df.columns else 0
  st.metric(
      "Average ROE",
      f"{avg_roe:.2f}%" if pd.notnull(avg_roe) else "N/A",
  )

  med_revenue_cagr = (
      df["revenue_cagr_5yr"].median()
      if "revenue_cagr_5yr" in df.columns
      else 0
  )
  st.metric(
      "Median Revenue CAGR (5Yr)",
      f"{med_revenue_cagr:.2f}%" if pd.notnull(med_revenue_cagr) else "N/A",
  )

with col2:
  med_pe = df["pe"].median() if "pe" in df.columns else 0
  st.metric(
      "Median P/E",
      f"{med_pe:.2f}" if pd.notnull(med_pe) else "N/A",
  )

  total_comps = (
      df["company_id"].nunique() if "company_id" in df.columns else len(df)
  )
  st.metric("Total Companies Tracked", total_comps)

with col3:
  med_de = df["debt_to_equity"].median() if "debt_to_equity" in df.columns else 0
  st.metric(
      "Median D/E Ratio",
      f"{med_de:.2f}" if pd.notnull(med_de) else "N/A",
  )

  debt_free_count = (
      len(df[df["debt_to_equity"].fillna(1) == 0])
      if "debt_to_equity" in df.columns
      else 0
  )
  st.metric("Debt-Free Companies", debt_free_count)

st.markdown("---")

col_left, col_right = st.columns(2)

with col_left:
  st.subheader("🏢 Sector Distribution")
  if not comp_df.empty and "sector" in comp_df.columns:
    sector_counts = comp_df["sector"].value_counts().reset_index()
    sector_counts.columns = ["Sector", "Count"]
    fig_donut = px.pie(sector_counts, names="Sector", values="Count", hole=0.4)
    st.plotly_chart(fig_donut, use_container_width=True)
  else:
    st.info("Sector distribution data unavailable.")

with col_right:
  st.subheader("🌟 Top 5 Companies by Composite Quality Score")
  if "composite_quality_score" in df.columns:
    top_5 = df.sort_values(
        by="composite_quality_score", ascending=False
    ).head(5)
    display_cols = [
        c
        for c in [
            "company_id",
            "company_name",
            "sector",
            "roe",
            "composite_quality_score",
        ]
        if c in top_5.columns
    ]
    st.dataframe(top_5[display_cols], use_container_width=True)
  else:
    st.info("Composite scores pending calculation.")