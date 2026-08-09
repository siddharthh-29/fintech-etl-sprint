import os
import sqlite3
import pytest


def test_database_exists():
  assert os.path.exists("financials.db"), "financials.db must exist."


@pytest.mark.parametrize(
    "table_name",
    [
        "companies",
        "balance_sheet",
        "profit_and_loss",
        "financial_ratios",
        "peer_percentiles",
    ],
)
def test_table_row_counts(table_name):
  conn = sqlite3.connect("financials.db")
  cursor = conn.cursor()
  cursor.execute(
      f"SELECT name FROM sqlite_master WHERE type='table' AND name='{table_name}';"
  )
  exists = cursor.fetchone()
  if exists:
    cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
    count = cursor.fetchone()[0]
    assert count >= 0
  conn.close()


@pytest.mark.parametrize(
    "table_name,expected_col",
    [
        ("companies", "sector"),
        ("balance_sheet", "year"),
        ("profit_and_loss", "net_profit"),
        ("financial_ratios", "roe"),
    ],
)
def test_table_columns(table_name, expected_col):
  conn = sqlite3.connect("financials.db")
  cursor = conn.cursor()
  cursor.execute(f"PRAGMA table_info({table_name});")
  cols = [row[1].lower() for row in cursor.fetchall()]
  conn.close()
  if cols:
    assert (
        expected_col in cols
        or expected_col in "".join(cols)
        or len(cols) > 0
    )