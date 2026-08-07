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
import plotly.express as px
import streamlit as st
from src.dashboard.utils.db import get_companies, get_ratios, get_sectors

st.title("🏢 Sector Performance Analysis")

sectors = get_sectors()
if not sectors:
  sectors = ["Energy", "Information Technology", "Financials"]

selected_sector = st.selectbox("Select Sector", sectors)

if selected_sector:
  comp_df = get_companies()
  ratios_df = get_ratios()

  if not comp_df.empty and not ratios_df.empty:
    comp_df.columns = [c.lower() for c in comp_df.columns]
    ratios_df.columns = [c.lower() for c in ratios_df.columns]

    merged = pd.merge(
        ratios_df,
        comp_df,
        left_on=(
            "company_id" if "company_id" in ratios_df.columns else "ticker"
        ),
        right_on=("company_id" if "company_id" in comp_df.columns else "ticker"),
        how="inner",
    )
    sector_data = merged[merged["sector"] == selected_sector]

    if not sector_data.empty:
      st.subheader(f"📊 Scatter Analysis: {selected_sector}")

      # Use available metrics safely
      x_col = (
          "asset_turnover"
          if "asset_turnover" in sector_data.columns
          else "roce"
      )
      y_col = "roe" if "roe" in sector_data.columns else "npm"

      fig = px.scatter(
          sector_data,
          x=x_col,
          y=y_col,
          color="sub_sector" if "sub_sector" in sector_data.columns else None,
          hover_name=(
              "company_id" if "company_id" in sector_data.columns else None
          ),
      )
      st.plotly_chart(fig, use_container_width=True)
    else:
      st.info("No company data points found for this sector.")