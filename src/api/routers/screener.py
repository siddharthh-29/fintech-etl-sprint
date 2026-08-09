import os
import sqlite3
import pandas as pd
from fastapi import APIRouter, HTTPException, Query

router = APIRouter()
DB_PATH = "financials.db"


@router.get("/screener")
def run_screener(
    min_roe: float = Query(None),
    max_de: float = Query(None),
    min_fcf: float = Query(None),
    sector: str = Query(None),
    min_rev_cagr_5yr: float = Query(None),
    min_pat_cagr_5yr: float = Query(None),
    max_pe: float = Query(None),
):
  if not os.path.exists(DB_PATH):
    raise HTTPException(status_code=500, detail="Database not found.")

  conn = sqlite3.connect(DB_PATH)
  try:
    ratios_df = pd.read_sql("SELECT * FROM financial_ratios", conn)
    comp_df = pd.read_sql("SELECT * FROM companies", conn)
  except Exception as e:
    conn.close()
    raise HTTPException(status_code=500, detail=str(e))
  conn.close()

  if ratios_df.empty:
    return {"count": 0, "data": []}

  ratios_df.columns = [c.lower() for c in ratios_df.columns]
  comp_df.columns = (
      [c.lower() for c in comp_df.columns] if not comp_df.empty else []
  )
  id_col = "company_id" if "company_id" in ratios_df.columns else "ticker"

  if not comp_df.empty:
    comp_key = "company_id" if "company_id" in comp_df.columns else "ticker"
    df = pd.merge(
        ratios_df,
        comp_df,
        left_on=id_col,
        right_on=comp_key,
        how="left",
        suffixes=("", "_comp"),
    )
  else:
    df = ratios_df

  try:
    if min_roe is not None and "roe" in df.columns:
      df = df[pd.to_numeric(df["roe"], errors="coerce") >= min_roe]
    if max_de is not None and "debt_to_equity" in df.columns:
      df = df[pd.to_numeric(df["debt_to_equity"], errors="coerce") <= max_de]
    if sector and "sector" in df.columns:
      df = df[df["sector"].astype(str).str.upper() == sector.upper()]
    if min_rev_cagr_5yr is not None and "revenue_cagr_5yr" in df.columns:
      df = df[
          pd.to_numeric(df["revenue_cagr_5yr"], errors="coerce")
          >= min_rev_cagr_5yr
      ]
    if max_pe is not None and "pe" in df.columns:
      df = df[pd.to_numeric(df["pe"], errors="coerce") <= max_pe]
  except Exception as err:
    raise HTTPException(
        status_code=400, detail=f"Invalid parameter value: {err}"
    )

  records = df.to_dict(orient="records")
  return {"count": len(records), "data": records}