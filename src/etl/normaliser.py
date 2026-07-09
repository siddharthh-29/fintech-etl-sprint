import re
import pandas as pd
from typing import Any

def normalize_year(year_val: Any) -> int:
    if pd.isna(year_val) or year_val is None:
        raise ValueError("Year value cannot be null")
    year_str = str(year_val).strip().upper()
    if match := re.search(r'FY(\d{2,4})', year_str):
        yr = int(match.group(1))
        return yr if yr > 1000 else 2000 + yr
    if match := re.search(r'(\d{4})-(\d{2,4})', year_str):
        yr = int(match.group(2))
        return yr if yr > 1000 else 2000 + yr
    if match := re.search(r'[A-Z]{3}[-\s]+(\d{2,4})', year_str):
        yr = int(match.group(1))
        return yr if yr > 1000 else 2000 + yr
    if match := re.search(r'^(\d{4})(?:\.0)?$', year_str):
        return int(match.group(1))
    raise ValueError(f"Unrecognized year format: {year_val}")

def normalize_ticker(ticker_val: Any) -> str:
    if pd.isna(ticker_val) or ticker_val is None:
        raise ValueError("Ticker cannot be null")
    clean_str = str(ticker_val).upper()
    clean_str = re.sub(r'[^A-Z0-9\s-]', '', clean_str)
    clean_str = re.sub(r'\s+', ' ', clean_str).strip()
    clean_str = clean_str.replace(' ', '-')
    if not clean_str:
        raise ValueError("Ticker empty after normalization")
    return clean_str
