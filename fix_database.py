import os
import sqlite3
import pandas as pd

DB_PATH = "financials.db"


def fix_database():
  if not os.path.exists(DB_PATH):
    print("Database not found.")
    return

  conn = sqlite3.connect(DB_PATH)
  cursor = conn.cursor()

  # 1. Fix peer_percentiles table schema (ensure group_name column exists)
  cursor.execute(
      "SELECT name FROM sqlite_master WHERE type='table' AND"
      " name='peer_percentiles';"
  )
  if cursor.fetchone():
    cursor.execute("PRAGMA table_info(peer_percentiles);")
    cols = [row[1].lower() for row in cursor.fetchall()]
    if "group_name" not in cols:
      print("Adding 'group_name' column to peer_percentiles...")
      try:
        cursor.execute("ALTER TABLE peer_percentiles ADD COLUMN group_name TEXT;")
        cursor.execute(
            "UPDATE peer_percentiles SET group_name = sector WHERE group_name"
            " IS NULL;"
        )
        conn.commit()
      except Exception as e:
        print(f"Could not alter peer_percentiles: {e}")
  else:
    # Create peer_percentiles if missing
    cursor.execute("""
            CREATE TABLE peer_percentiles (
                company_id TEXT,
                group_name TEXT,
                sector TEXT,
                roe REAL,
                pe REAL,
                debt_to_equity REAL
            )
        """)
    conn.commit()

  # 2. Normalise raw financial ratios percentages if inflated (> 100%)
  cursor.execute(
      "SELECT name FROM sqlite_master WHERE type='table' AND"
      " name='financial_ratios';"
  )
  if cursor.fetchone():
    try:
      df_rat = pd.read_sql("SELECT * FROM financial_ratios", conn)
      if not df_rat.empty:
        for col in ["roe", "roce", "npm", "dividend_yield"]:
          if col in df_rat.columns:
            # If values look like raw multiplied percentages (e.g. > 100), scale down or cap reasonably
            df_rat[col] = pd.to_numeric(df_rat[col], errors="coerce")
            df_rat.loc[df_rat[col] > 100, col] = (
                df_rat.loc[df_rat[col] > 100, col] / 100
            )
        df_rat.to_sql("financial_ratios", conn, if_exists="replace", index=False)
        print("Normalised financial_ratios percentage metrics.")
    except Exception as e:
      print(f"Error normalising ratios: {e}")

  conn.close()
  print("Database fix completed successfully.")


if __name__ == "__main__":
  fix_database()