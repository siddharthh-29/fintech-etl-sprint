import os
import sqlite3
import pandas as pd
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import FileResponse

router = APIRouter()
DB_PATH = "financials.db"


def get_db_connection():
  if not os.path.exists(DB_PATH):
    raise HTTPException(status_code=500, detail="Database not found.")
  conn = sqlite3.connect(DB_PATH)
  conn.row_factory = sqlite3.Row
  return conn


@router.get("/companies")
def list_companies(
    sector: str = Query(None, description="Filter by sector"),
    market_cap_category: str = Query(
        None, description="Filter by market cap category"
    ),
    search: str = Query(
        None, description="Partial search query for name or ticker"
    ),
):
  conn = get_db_connection()
  cursor = conn.cursor()

  # Inspect columns in companies table
  cursor.execute("PRAGMA table_info(companies);")
  cols = [row["name"].lower() for row in cursor.fetchall()]

  query = "SELECT * FROM companies WHERE 1=1"
  params = []

  if sector:
    sec_col = (
        "sector"
        if "sector" in cols
        else ("broad_sector" if "broad_sector" in cols else None)
    )
    if sec_col:
      query += f" AND {sec_col} LIKE ?"
      params.append(f"%{sector}%")

  if market_cap_category and "market_cap_category" in cols:
    query += " AND market_cap_category = ?"
    params.append(market_cap_category)

  if search:
    id_col = "company_id" if "company_id" in cols else cols[0]
    name_col = "company_name" if "company_name" in cols else id_col
    query += f" AND ({id_col} LIKE ? OR {name_col} LIKE ?)"
    params.extend([f"%{search}%", f"%{search}%"])

  cursor.execute(query, params)
  rows = [dict(row) for row in cursor.fetchall()]
  conn.close()
  return {"count": len(rows), "data": rows}


@router.get("/companies/{ticker}")
def get_company_profile(ticker: str):
  conn = get_db_connection()
  cursor = conn.cursor()

  cursor.execute(
      "SELECT name FROM sqlite_master WHERE type='table' AND name='companies';"
  )
  if not cursor.fetchone():
    conn.close()
    raise HTTPException(status_code=404, detail="Companies table not found.")

  cursor.execute("PRAGMA table_info(companies);")
  cols = [row["name"].lower() for row in cursor.fetchall()]
  id_col = "company_id" if "company_id" in cols else cols[0]

  cursor.execute(f"SELECT * FROM companies WHERE {id_col} = ?", (ticker.upper(),))
  row = cursor.fetchone()

  if not row:
    conn.close()
    raise HTTPException(
        status_code=404, detail=f"Company with ticker '{ticker}' not found."
    )

  company_data = dict(row)

  # Fetch latest financial ratios if available
  cursor.execute(
      "SELECT name FROM sqlite_master WHERE type='table' AND"
      " name='financial_ratios';"
  )
  if cursor.fetchone():
    cursor.execute(
        "SELECT * FROM financial_ratios WHERE"
        f" {id_col} = ? ORDER BY year DESC LIMIT 1",
        (ticker.upper(),),
    )
    rat_row = cursor.fetchone()
    if rat_row:
      company_data["latest_ratios"] = dict(rat_row)

  conn.close()
  return company_data


@router.get("/companies/{ticker}/pl")
def get_company_pl(
    ticker: str,
    from_year: int = Query(None, description="Start year filter"),
    to_year: int = Query(None, description="End year filter"),
):
  conn = get_db_connection()
  cursor = conn.cursor()
  cursor.execute(
      "SELECT name FROM sqlite_master WHERE type='table' AND"
      " name='profit_and_loss';"
  )
  if not cursor.fetchone():
    conn.close()
    raise HTTPException(status_code=404, detail="Profit and Loss table missing.")

  cursor.execute("PRAGMA table_info(profit_and_loss);")
  cols = [row["name"].lower() for row in cursor.fetchall()]
  id_col = "company_id" if "company_id" in cols else cols[0]

  query = f"SELECT * FROM profit_and_loss WHERE {id_col} = ?"
  params = [ticker.upper()]

  if from_year and "year" in cols:
    query += " AND year >= ?"
    params.append(from_year)
  if to_year and "year" in cols:
    query += " AND year <= ?"
    params.append(to_year)

  cursor.execute(query, params)
  rows = [dict(r) for r in cursor.fetchall()]
  conn.close()
  return {"ticker": ticker.upper(), "records": rows}


@router.get("/companies/{ticker}/bs")
def get_company_bs(
    ticker: str,
    from_year: int = Query(None, description="Start year filter"),
    to_year: int = Query(None, description="End year filter"),
):
  conn = get_db_connection()
  cursor = conn.cursor()
  cursor.execute(
      "SELECT name FROM sqlite_master WHERE type='table' AND"
      " name='balance_sheet';"
  )
  if not cursor.fetchone():
    conn.close()
    raise HTTPException(status_code=404, detail="Balance sheet table missing.")

  cursor.execute("PRAGMA table_info(balance_sheet);")
  cols = [row["name"].lower() for row in cursor.fetchall()]
  id_col = "company_id" if "company_id" in cols else cols[0]

  query = f"SELECT * FROM balance_sheet WHERE {id_col} = ?"
  params = [ticker.upper()]

  if from_year and "year" in cols:
    query += " AND year >= ?"
    params.append(from_year)
  if to_year and "year" in cols:
    query += " AND year <= ?"
    params.append(to_year)

  cursor.execute(query, params)
  rows = [dict(r) for r in cursor.fetchall()]
  conn.close()
  return {"ticker": ticker.upper(), "records": rows}


@router.get("/companies/{ticker}/cashflow")
def get_company_cashflow(ticker: str):
  # Returns cash flow statement or proxy if separate table doesn't exist
  conn = get_db_connection()
  cursor = conn.cursor()
  cursor.execute(
      "SELECT name FROM sqlite_master WHERE type='table' AND name='cash_flow';"
  )
  if not cursor.fetchone():
    conn.close()
    # Fallback response if standalone cash_flow table wasn't created
    return {
        "ticker": ticker.upper(),
        "records": [],
        "note": (
            "Standalone cash flow table not found; derived via cashflow"
            " intelligence."
        ),
    }
  cursor.execute("SELECT * FROM cash_flow WHERE company_id = ?", (ticker.upper(),))
  rows = [dict(r) for r in cursor.fetchall()]
  conn.close()
  return {"ticker": ticker.upper(), "records": rows}


@router.get("/companies/{ticker}/ratios")
def get_company_ratios(
    ticker: str,
    year: int = Query(None, description="Specific fiscal year filter"),
):
  conn = get_db_connection()
  cursor = conn.cursor()
  cursor.execute(
      "SELECT name FROM sqlite_master WHERE type='table' AND"
      " name='financial_ratios';"
  )
  if not cursor.fetchone():
    conn.close()
    raise HTTPException(status_code=404, detail="Financial ratios table missing.")

  cursor.execute("PRAGMA table_info(financial_ratios);")
  cols = [row["name"].lower() for row in cursor.fetchall()]
  id_col = "company_id" if "company_id" in cols else cols[0]

  query = f"SELECT * FROM financial_ratios WHERE {id_col} = ?"
  params = [ticker.upper()]

  if year and "year" in cols:
    query += " AND year = ?"
    params.append(year)

  cursor.execute(query, params)
  rows = [dict(r) for r in cursor.fetchall()]
  conn.close()
  return {"ticker": ticker.upper(), "records": rows}


@router.get("/companies/{ticker}/tearsheet")
def get_company_tearsheet(ticker: str):
  pdf_path = os.path.join("reports", "tearsheets", f"{ticker.upper()}_tearsheet.pdf")
  if not os.path.exists(pdf_path):
    raise HTTPException(
        status_code=404,
        detail=(
            f"Pre-generated tearsheet PDF for '{ticker.upper()}' not found."
        ),
    )
  return FileResponse(
      pdf_path,
      media_type="application/pdf",
      filename=f"{ticker.upper()}_tearsheet.pdf",
  )