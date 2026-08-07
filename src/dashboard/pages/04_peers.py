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
from src.dashboard.utils.db import get_companies, get_ratios

st.title("⚔️ Peer Comparison & Benchmarking")

comp_df = get_companies()
ratios_df = get_ratios()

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
      how="inner",
      suffixes=("", "_comp"),
  )

  if "sector" in df.columns:
    sectors = df["sector"].dropna().unique().tolist()
    selected_sector = st.selectbox("Filter Peers by Sector", sectors)

    sector_df = df[df["sector"] == selected_sector]

    if not sector_df.empty:
      # Pick latest year available for each company if year column exists
      if "year" in sector_df.columns:
        latest_year = sector_df["year"].max()
        sector_df = sector_df[sector_df["year"] == latest_year]
        st.caption(f"Showing benchmark metrics for Fiscal Year {latest_year}")

      # Select key metrics to display
      potential_metrics = [
          "roe",
          "roce",
          "npm",
          "debt_to_equity",
          "pe",
          "revenue_cagr_5yr",
      ]
      display_metrics = [
          m for m in potential_metrics if m in sector_df.columns
      ]

      id_col = "company_id" if "company_id" in sector_df.columns else "ticker"
      name_col = (
          "company_name" if "company_name" in sector_df.columns else id_col
      )

      cols_to_show = [id_col, name_col] + display_metrics
      final_peer_table = sector_df[cols_to_show].drop_duplicates(
          subset=[id_col]
      )

      st.subheader(f"📊 Peer Benchmarking Matrix: {selected_sector}")
      st.dataframe(
          final_peer_table.set_index(id_col), use_container_width=True
      )

      # Highlight top performers if metrics exist
      if "roe" in final_peer_table.columns:
        top_roe = final_peer_table.sort_values(by="roe", ascending=False).iloc[
            0
        ]
        st.success(
            f"🏆 **Highest ROE in {selected_sector}**: {top_roe[name_col]}"
            f" ({top_roe['roe']:.1f}%)"
        )
    else:
      st.info("No companies found for this sector.")
  else:
    st.warning("Sector data column missing from company records.")
else:
    st.warning("Database records for ratios or companies are empty.")