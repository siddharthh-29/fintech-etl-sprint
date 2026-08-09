import os
import sqlite3
import pandas as pd
from fastapi import APIRouter, HTTPException

router = APIRouter()
DB_PATH = "financials.db"


@router.get("/peers/{group_name}")
def get_peer_group(group_name: str):
  if not os.path.exists(DB_PATH):
    raise HTTPException(status_code=500, detail="Database not found.")
  conn = sqlite3.connect(DB_PATH)
  try:
    df = pd.read_sql("SELECT * FROM peer_percentiles", conn)
  except Exception:
    conn.close()
    raise HTTPException(status_code=404, detail="Peer table not found.")
  conn.close()

  if df.empty:
    raise HTTPException(status_code=404, detail="No peer data available.")

  df.columns = [c.lower() for c in df.columns]
  group_col = (
      "group_name"
      if "group_name" in df.columns
      else ("sector" if "sector" in df.columns else df.columns[0])
  )

  filtered = df[df[group_col].astype(str).str.upper() == group_name.upper()]
  if filtered.empty:
    raise HTTPException(
        status_code=404, detail=f"Peer group '{group_name}' not found."
    )

  return {"group_name": group_name, "data": filtered.to_dict(orient="records")}


@router.get("/companies/{ticker}/peers/compare")
def compare_peer_metrics(ticker: str):
  conn = sqlite3.connect(DB_PATH)
  try:
    ratios_df = pd.read_sql("SELECT * FROM financial_ratios", conn)
  except Exception:
    conn.close()
    raise HTTPException(status_code=404, detail="Financial ratios missing.")
  conn.close()

  ratios_df.columns = [c.lower() for c in ratios_df.columns]
  id_col = "company_id" if "company_id" in ratios_df.columns else "ticker"

  comp_data = ratios_df[
      ratios_df[id_col].astype(str).str.upper() == ticker.upper()
  ]
  if comp_data.empty:
    raise HTTPException(status_code=404, detail=f"Company '{ticker}' not found.")

  return {
      "ticker": ticker.upper(),
      "company_metrics": comp_data.iloc[0].to_dict(),
      "peer_group_average": ratios_df.mean(numeric_only=True).to_dict(),
  }