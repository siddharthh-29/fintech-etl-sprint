import os
import sqlite3
import pandas as pd
from fastapi import APIRouter, HTTPException

router = APIRouter()
DB_PATH = "financials.db"


@router.get("/sectors")
def get_sectors():
  if not os.path.exists(DB_PATH):
    raise HTTPException(status_code=500, detail="Database not found.")
  conn = sqlite3.connect(DB_PATH)
  try:
    comp_df = pd.read_sql("SELECT * FROM companies", conn)
    ratios_df = pd.read_sql("SELECT * FROM financial_ratios", conn)
  except Exception:
    conn.close()
    return {"sectors": []}
  conn.close()

  if comp_df.empty or "sector" not in comp_df.columns:
    return {"sectors": []}

  comp_df.columns = [c.lower() for c in comp_df.columns]
  ratios_df.columns = (
      [c.lower() for c in ratios_df.columns] if not ratios_df.empty else []
  )

  comp_key = "company_id" if "company_id" in comp_df.columns else "ticker"
  ratio_key = "company_id" if "company_id" in ratios_df.columns else "ticker"

  merged = pd.merge(
      ratios_df,
      comp_df,
      left_on=ratio_key,
      right_on=comp_key,
      how="inner",
      suffixes=("", "_comp"),
  )

  sector_summary = []
  for sector, group in merged.groupby("sector"):
    sector_summary.append({
        "sector": sector,
        "company_count": int(group[comp_key].nunique()),
        "median_roe": (
            float(group["roe"].median()) if "roe" in group.columns else 0.0
        ),
        "median_pe": (
            float(group["pe"].median()) if "pe" in group.columns else 0.0
        ),
        "median_de": (
            float(group["debt_to_equity"].median())
            if "debt_to_equity" in group.columns
            else 0.0
        ),
    })

  return {"sectors": sector_summary}


@router.get("/sectors/{sector}/companies")
def get_sector_companies(sector: str):
  conn = sqlite3.connect(DB_PATH)
  try:
    comp_df = pd.read_sql("SELECT * FROM companies", conn)
    ratios_df = pd.read_sql("SELECT * FROM financial_ratios", conn)
  except Exception:
    conn.close()
    raise HTTPException(status_code=500, detail="Database error.")
  conn.close()

  if comp_df.empty or "sector" not in comp_df.columns:
    raise HTTPException(status_code=404, detail="Sector not found.")

  comp_df.columns = [c.lower() for c in comp_df.columns]
  ratios_df.columns = (
      [c.lower() for c in ratios_df.columns] if not ratios_df.empty else []
  )

  match = comp_df[comp_df["sector"].astype(str).str.upper() == sector.upper()]
  if match.empty:
    raise HTTPException(
        status_code=404, detail=f"Sector '{sector}' not found."
    )

  comp_key = "company_id" if "company_id" in comp_df.columns else "ticker"
  ratio_key = "company_id" if "company_id" in ratios_df.columns else "ticker"

  merged = pd.merge(
      match, ratios_df, left_on=comp_key, right_on=ratio_key, how="left"
  )
  records = merged.to_dict(orient="records")
  return {"sector": sector, "count": len(records), "data": records}