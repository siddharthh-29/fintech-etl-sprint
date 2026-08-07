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

import os
import pandas as pd
import streamlit as st
import yaml
from src.dashboard.utils.db import get_companies, get_ratios

st.title("🎯 Interactive Financial Screener")

config_path = "config/screener_config.yaml"
presets = {}
if os.path.exists(config_path):
  with open(config_path, "r", encoding="utf-8") as f:
    config = yaml.safe_load(f)
    presets = config.get("presets", {})

st.sidebar.subheader("🎛️ Screener Presets")
preset_choice = st.sidebar.selectbox(
    "Choose a Preset", ["Custom"] + list(presets.keys())
)

roe_min, de_max, fcf_min = 0.0, 5.0, -1000.0
rev_cagr_min, pe_max = 0.0, 100.0

if preset_choice != "Custom" and preset_choice in presets:
  p_vals = presets[preset_choice]
  roe_min = p_vals.get("roe_min", roe_min)
  de_max = p_vals.get("de_max", de_max)
  fcf_min = p_vals.get("fcf_min", fcf_min)

st.sidebar.subheader("📊 Threshold Sliders")
f_roe = st.sidebar.slider("Min ROE (%)", 0.0, 50.0, float(roe_min))
f_de = st.sidebar.slider("Max Debt-to-Equity", 0.0, 10.0, float(de_max))
f_pe = st.sidebar.slider("Max P/E Ratio", 0.0, 150.0, float(pe_max))

ratios_df = get_ratios()
comp_df = get_companies()

if not ratios_df.empty and not comp_df.empty:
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

if not df.empty:
  # Safe dynamic filtering based on available columns
  mask = pd.Series([True] * len(df))
  if "roe" in df.columns:
    mask &= df["roe"].fillna(0) >= f_roe
  if "debt_to_equity" in df.columns:
    mask &= df["debt_to_equity"].fillna(0) <= f_de
  if "pe" in df.columns:
    mask &= df["pe"].fillna(float("inf")) <= f_pe
  if "fcf" in df.columns:
    mask &= df["fcf"].fillna(0) >= fcf_min

  filtered_df = df[mask]

  st.markdown(
      f"### 🔎 Found **{len(filtered_df)}** companies matching your criteria."
  )

  display_cols = [
      c
      for c in [
          "company_id",
          "company_name",
          "sector",
          "roe",
          "debt_to_equity",
          "pe",
      ]
      if c in filtered_df.columns
  ]
  st.dataframe(filtered_df[display_cols], use_container_width=True)

  csv_data = filtered_df.to_csv(index=False).encode("utf-8")
  st.download_button(
      label="📥 Download Filtered Results as CSV",
      data=csv_data,
      file_name="screener_filtered_output.csv",
      mime="text/csv",
  )
else:
  st.warning("No data loaded in the screener database.")