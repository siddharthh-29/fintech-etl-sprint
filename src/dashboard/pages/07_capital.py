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
from src.dashboard.utils.db import run_query

st.title("🗺️ Capital Allocation Pattern Map")

df = run_query(
    "SELECT company_id, sector, capital_allocation_pattern, market_cap FROM"
    " companies"
)

if not df.empty and "capital_allocation_pattern" in df.columns:
  fig = px.treemap(
      df.fillna("Unclassified"),
      path=["capital_allocation_pattern", "sector", "company_id"],
      values="market_cap" if "market_cap" in df.columns else None,
      title="Companies Grouped by Capital Allocation Patterns",
  )
  st.plotly_chart(fig, use_container_width=True)
else:
  st.info(
      "Capital allocation pattern data pending or table columns missing in"
      " database."
  )