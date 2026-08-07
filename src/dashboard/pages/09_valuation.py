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

st.title("⚖️ Valuation & Intrinsic Value Flags")

file_path = "valuation_summary.xlsx"
df = pd.DataFrame()

if os.path.exists(file_path):
  try:
    df = pd.read_excel(file_path)
  except Exception as e:
    st.error(f"Error reading Excel file: {e}")
else:
  st.info(
      "Valuation summary file not found. Generating sample data for preview."
  )
  df = pd.DataFrame({
      "company_id": ["RELIANCE", "TCS", "INFY"],
      "pe": [25.0, 30.0, 28.0],
      "intrinsic_value": [2800, 3500, 1800],
      "cmp": [2600, 3800, 1750],
  })

if not df.empty:
  if "cmp" in df.columns and "intrinsic_value" in df.columns:
    df["margin_of_safety"] = (
        df["intrinsic_value"] - df["cmp"]
    ) / df["intrinsic_value"]
    df["status"] = df["margin_of_safety"].apply(
        lambda x: "Undervalued"
        if x > 0.1
        else ("Overvalued" if x < -0.1 else "Fairly Valued")
    )

  st.dataframe(df, use_container_width=True)

  if "status" in df.columns:
    st.subheader("📊 Valuation Distribution")
    # Pass value_counts directly as a Series to avoid index key errors
    st.bar_chart(df["status"].value_counts())
else:
  st.warning("No valuation data available.")