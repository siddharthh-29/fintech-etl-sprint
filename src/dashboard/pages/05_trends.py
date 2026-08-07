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
from src.dashboard.utils.db import get_companies, get_ratios

st.title("📈 Multi-Metric Trend Analysis")

comp_df = get_companies()
tickers = (
    comp_df["company_id"].astype(str).tolist()
    if not comp_df.empty
    else ["RELIANCE"]
)
selected_ticker = st.selectbox("Select Company Ticker", tickers)

ratios = get_ratios(selected_ticker)

if not ratios.empty:
  numeric_cols = [
      c
      for c in ratios.select_dtypes(include=["number"]).columns
      if c not in ["year"]
  ]
  selected_metrics = st.multiselect(
      "Select Metrics to Overlay (Up to 3)",
      numeric_cols,
      default=["roe", "roce"] if "roe" in numeric_cols else numeric_cols[:2],
  )

  if selected_metrics and "year" in ratios.columns:
    fig = px.line(
        ratios,
        x="year",
        y=selected_metrics,
        markers=True,
        labels={"value": "Metric Value", "year": "Fiscal Year"},
    )
    st.plotly_chart(fig, use_container_width=True)
  else:
    st.warning("Please select at least one metric and ensure year data exists.")
else:
  st.info("No ratio history found for this company.")