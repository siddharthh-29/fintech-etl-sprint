import sqlite3
import time
from fastapi import APIRouter

router = APIRouter()
START_TIME = time.time()


@router.get("/health")
def health_check():
  db_path = "financials.db"
  row_counts = {}
  status = "ok"

  try:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = [row[0] for row in cursor.fetchall()]

    for table in tables:
      cursor.execute(f"SELECT COUNT(*) FROM {table}")
      row_counts[table] = cursor.fetchone()[0]
    conn.close()
  except Exception as e:
    status = "degraded"
    row_counts = {"error": str(e)}

  uptime = int(time.time() - START_TIME)
  return {
      "status": status,
      "uptime_seconds": uptime,
      "version": "1.0.0",
      "db_row_counts": row_counts,
  }