import numpy as np
import pandas as pd

def compute_cagr(start_val, end_val, n_years):
    if n_years <= 0:
        return None, "INSUFFICIENT"
        
    if start_val == 0:
        return None, "ZERO_BASE"
        
    if start_val > 0 and end_val > 0:
        cagr = ((end_val / start_val) ** (1 / n_years) - 1) * 100
        return cagr, "NORMAL"
        
    if start_val > 0 and end_val < 0:
        return None, "DECLINE_TO_LOSS"
        
    if start_val < 0 and end_val > 0:
        return None, "TURNAROUND"
        
    if start_val < 0 and end_val < 0:
        return None, "BOTH_NEGATIVE"
        
    return None, "UNKNOWN"

def evaluate_cagr_series(series: pd.Series, n_years: int):
    cleaned = series.dropna()
    if len(cleaned) < (n_years + 1):
        return None, "INSUFFICIENT"
        
    start_val = cleaned.iloc[-(n_years + 1)]
    end_val = cleaned.iloc[-1]
    
    return compute_cagr(start_val, end_val, n_years)