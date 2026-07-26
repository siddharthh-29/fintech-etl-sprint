import numpy as np
import pandas as pd
log_records = []
def log_edge_case(cat, desc): log_records.append({"category": cat, "description": desc})
def compute_net_profit_margin(np_val, sales):
    if sales == 0 or pd.isna(sales) or pd.isna(np_val): return None
    return (np_val / sales) * 100
def compute_operating_profit_margin(op, sales, rep=None):
    if sales == 0 or pd.isna(sales) or pd.isna(op): return None
    val = (op / sales) * 100
    if rep is not None and not pd.isna(rep) and abs(val - rep) > 1.0: log_edge_case("version difference", "OPM mismatch")
    return val
def compute_roe(np_val, eq_cap, res):
    eq = eq_cap + res
    if eq <= 0 or pd.isna(eq) or pd.isna(np_val): return None
    return (np_val / eq) * 100
def compute_roce(ebit, eq_cap, res, bor, sector=None, benchmark_roce=15.0):
    ce = eq_cap + res + bor
    if ce <= 0 or pd.isna(ce) or pd.isna(ebit): return None
    if sector and sector.strip().title() == "Financials": return benchmark_roce
    return (ebit / ce) * 100
def compute_roa(np_val, ta):
    if ta == 0 or pd.isna(ta) or pd.isna(np_val): return None
    return (np_val / ta) * 100
def compute_debt_to_equity(bor, eq_cap, res, sector=None):
    eq = eq_cap + res
    if bor == 0: return 0.0
    if eq <= 0 or pd.isna(eq) or pd.isna(bor): return None
    de = bor / eq
    if de > 5.0 and not (sector and sector.strip().title() == "Financials"): log_edge_case("formula discrepancy", "High leverage")
    return de
def compute_interest_coverage(op, oth, intr):
    if intr == 0 or pd.isna(intr): return None, "Debt Free"
    if pd.isna(op): return None, "Normal"
    icr = (op + oth) / intr
    return icr, ("At Risk" if icr < 1.5 else "Normal")
compute_icr = compute_interest_coverage
def compute_asset_turnover(sales, ta):
    if ta == 0 or pd.isna(ta) or pd.isna(sales): return None
    return sales / ta
