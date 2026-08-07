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
import plotly.graph_objects as go
import streamlit as st
from src.dashboard.utils.db import (
    get_bs,
    get_cf,
    get_companies,
    get_pl,
    get_ratios,
)

st.title("🔍 Company Financial Profile")

comp_df = get_companies()
if not comp_df.empty:
  comp_df.columns = [c.lower() for c in comp_df.columns]
  id_col = (
      "company_id"
      if "company_id" in comp_df.columns
      else ("ticker" if "ticker" in comp_df.columns else comp_df.columns[0])
  )
  name_col = (
      "company_name"
      if "company_name" in comp_df.columns
      else (
          "name"
          if "name" in comp_df.columns
          else comp_df.columns[1] if len(comp_df.columns) > 1 else id_col
      )
  )
  comp_df["label"] = (
      comp_df[id_col].astype(str) + " - " + comp_df[name_col].astype(str)
  )
  tickers = comp_df["label"].tolist()
else:
  tickers = []

selected_label = st.selectbox(
    "Search Company (Ticker / Name)", options=["Select..."] + tickers
)

if selected_label != "Select...":
  ticker = selected_label.split(" - ")[0].strip()

  # Fetch ratio and statement data safely using the ticker argument
  try:
    ratios = get_ratios(ticker)
  except Exception:
    ratios = pd.DataFrame()

  try:
    pl = get_pl(ticker)
  except Exception:
    pl = pd.DataFrame()

  try:
    bs = get_bs(ticker)
  except Exception:
    bs = pd.DataFrame()

  try:
    cf = get_cf(ticker)
  except Exception:
    cf = pd.DataFrame()

  company_info = (
      comp_df[comp_df[id_col].astype(str).str.upper() == ticker.upper()]
      if not comp_df.empty
      else pd.DataFrame()
  )

  st.header(f"Profile: {ticker}")

  if not company_info.empty:
    info = company_info.iloc[0]
    st.markdown(
        f"**Sector:** {info.get('sector', 'N/A')} | **Sub-Sector:**"
        f" {info.get('sub_sector', 'N/A')}"
    )
    st.markdown(
        f"> *{info.get('about', info.get('description', 'No description available.'))}*"
    )

  st.markdown("---")
  st.subheader("📊 Latest Key Financial Ratios")

  latest_ratio = (
      ratios.sort_values(by="year", ascending=False).iloc[0]
      if not ratios.empty and "year" in ratios.columns
      else (ratios.iloc[0] if not ratios.empty else pd.Series())
  )

  c1, c2, c3, c4, c5, c6 = st.columns(6)
  c1.metric(
      "ROE",
      f"{float(latest_ratio.get('roe', 0)):.1f}%"
      if pd.notnull(latest_ratio.get("roe"))
      else "N/A",
  )
  c2.metric(
      "ROCE",
      f"{float(latest_ratio.get('roce', 0)):.1f}%"
      if pd.notnull(latest_ratio.get("roce"))
      else "N/A",
  )
  c3.metric(
      "NPM",
      f"{float(latest_ratio.get('npm', 0)):.1f}%"
      if pd.notnull(latest_ratio.get("npm"))
      else "N/A",
  )
  c4.metric(
      "D/E",
      f"{float(latest_ratio.get('debt_to_equity', 0)):.2f}"
      if pd.notnull(latest_ratio.get("debt_to_equity"))
      else "N/A",
  )
  c5.metric(
      "Rev CAGR 5Y",
      f"{float(latest_ratio.get('revenue_cagr_5yr', 0)):.1f}%"
      if pd.notnull(latest_ratio.get("revenue_cagr_5yr"))
      else "N/A",
  )
  c6.metric(
      "FCF",
      f"₹{float(latest_ratio.get('fcf', 0)):,.0f} Cr"
      if pd.notnull(latest_ratio.get("fcf"))
      else "N/A",
  )

  st.markdown("---")

  col_chart1, col_chart2 = st.columns(2)

  with col_chart1:
    st.subheader("📈 Revenue & Net Profit Trend")
    if not pl.empty and "year" in pl.columns:
      sales_col = (
          "sales"
          if "sales" in pl.columns
          else ("revenue" if "revenue" in pl.columns else None)
      )
      np_col = "net_profit" if "net_profit" in pl.columns else None
      y_cols = [c for c in [sales_col, np_col] if c]
      if y_cols:
        fig_pl = px.bar(
            pl,
            x="year",
            y=y_cols,
            barmode="group",
            labels={"value": "Crores", "variable": "Metric"},
        )
        st.plotly_chart(fig_pl, use_container_width=True)
      else:
        st.info("P&L metric columns not found.")
    else:
      st.info("P&L time-series data unavailable.")

  with col_chart2:
    st.subheader("⚡ ROE vs ROCE Trajectory")
    if not ratios.empty and "year" in ratios.columns:
      r_cols = [c for c in ["roe", "roce"] if c in ratios.columns]
      if r_cols:
        fig_ratio = px.line(
            ratios,
            x="year",
            y=r_cols,
            markers=True,
            labels={"value": "Percentage (%)", "variable": "Ratio"},
        )
        st.plotly_chart(fig_ratio, use_container_width=True)
      else:
        st.info("ROE/ROCE ratio columns missing.")
    else:
      st.info("Ratio history unavailable.")

  st.markdown("---")
  st.subheader("💡 Analyst Insights & Badges")

  roe_val = latest_ratio.get("roe", 0)
  de_val = latest_ratio.get("debt_to_equity", 0)

  if pd.notnull(roe_val) and float(roe_val) > 15:
    st.markdown(
        "✅ **High Return on Equity (ROE > 15%)**: Strong capital compounding"
        " ability."
    )
  else:
    st.markdown(
        "❌ **Sub-par ROE (< 15%)**: Returns lag quality compounder"
        " benchmarks."
    )

  if pd.notnull(de_val) and float(de_val) < 0.5:
    st.markdown(
        "✅ **Low Leverage (D/E < 0.5)**: Financially stable balance sheet."
    )
  else:
    st.markdown(
        "⚠️ **Moderate/High Leverage**: Monitor debt repayment obligations."
    )
else:
  st.info("Please select a valid company from the dropdown search above.")