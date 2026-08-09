import os
import sqlite3
import pandas as pd
from fastapi import APIRouter, HTTPException

router = APIRouter()
DB_PATH = "financials.db"


@router.get("/portfolio/stats")
def get_portfolio_stats():
  if not os.path.exists(DB_PATH):
    raise HTTPException(status_code=500, detail="Database not found.")
  conn = sqlite3.connect(DB_PATH)
  try:
    df = pd.read_sql("SELECT * FROM financial_ratios", conn)
  except Exception:
    conn.close()
    raise HTTPException(status_code=404, detail="Financial ratios missing.")
  conn.close()

  if df.empty:
    return {"portfolio_stats": []}

  df.columns = [c.lower() for c in df.columns]
  kpis = ["roe", "roce", "npm", "debt_to_equity", "pe", "revenue_cagr_5yr"]
  available = [k for k in kpis if k in df.columns]

  stats = []
  numeric_df = df[available].apply(pd.to_numeric, errors="coerce")
  for kpi in available:
    s = numeric_df[kpi].dropna()
    if not s.empty:
      stats.append({
          "metric": kpi,
          "p10": float(s.quantile(0.10)),
          "p25": float(s.quantile(0.25)),
          "p50": float(s.quantile(0.50)),
          "p75": float(s.quantile(0.75)),
          "p90": float(s.quantile(0.90)),
          "mean": float(s.mean()),
          "std": float(s.std()),
      })

  return {"portfolio_stats": stats}