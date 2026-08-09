import os
import sqlite3
import pandas as pd
from fastapi import APIRouter, HTTPException

router = APIRouter()
DB_PATH = "financials.db"


@router.get("/market-cap/{ticker}")
def get_historical_valuation(ticker: str):
  if not os.path.exists(DB_PATH):
    raise HTTPException(status_code=500, detail="Database not found.")
  conn = sqlite3.connect(DB_PATH)
  try:
    df = pd.read_sql("SELECT * FROM financial_ratios", conn)
  except Exception:
    conn.close()
    raise HTTPException(status_code=404, detail="Financial ratios missing.")
  conn.close()

  df.columns = [c.lower() for c in df.columns]
  id_col = "company_id" if "company_id" in df.columns else "ticker"

  match = df[
      df[id_col].astype(str).str.upper() == ticker.upper()
  ].sort_values(by="year")
  if match.empty:
    raise HTTPException(status_code=404, detail=f"Company '{ticker}' not found.")

  fields = ["year", "pe", "pb", "ev_ebitda", "dividend_yield"]
  available = [f for f in fields if f in match.columns]

  return {
      "ticker": ticker.upper(),
      "historical_valuation": match[available].to_dict(orient="records"),
  }