import pytest
import pandas as pd
from src.analytics.ratios import (
    compute_net_profit_margin, compute_roe, compute_roce, 
    compute_debt_to_equity, compute_interest_coverage
)
from src.analytics.cagr import compute_cagr
from src.analytics.cashflow_kpis import classify_capital_allocation

def test_npm_normal():
    assert compute_net_profit_margin(20, 200) == 10.0

def test_npm_zero_sales():
    assert compute_net_profit_margin(20, 0) is None

def test_roe_negative_equity():
    assert compute_roe(50, -100, 20) is None

def test_roce_bank_carve_out():
    roce = compute_roce(100, 50, 50, 500, sector="Financials", benchmark_roce=14.0)
    assert roce == 14.0

def test_de_debt_free():
    assert compute_debt_to_equity(0, 500, 200, sector="Energy") == 0.0

def test_icr_debt_free():
    icr, label = compute_interest_coverage(100, 10, 0)
    assert icr is None
    assert label == "Debt Free"
    
def test_cagr_normal():
    cagr, flag = compute_cagr(100, 133.1, 3)
    assert flag == "NORMAL"
    assert round(cagr, 1) == 10.0

def test_cagr_turnaround():
    cagr, flag = compute_cagr(-50, 100, 3)
    assert flag == "TURNAROUND"
    assert cagr is None

def test_cagr_zero_base():
    cagr, flag = compute_cagr(0, 100, 3)
    assert flag == "ZERO_BASE"
    assert cagr is None

def test_capital_allocation_pattern():
    cfo, cfi, cff, label = classify_capital_allocation(100, -50, -20)
    assert cfo == "+"
    assert cfi == "-"
    assert cff == "-"
    assert label == "Reinvestor"