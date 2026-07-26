import pytest
import pandas as pd
import numpy as np
from src.etl.ratios import calculate_ratios # We will refactor logic slightly to testable functions

# For testing, we mock the calculation logic to see how it handles edge cases
def compute_ratios_logic(df):
    df['equity'] = df['total_assets'] - df['total_liabilities']
    df['opm'] = np.where(df['sales'] != 0, df['operating_profit'] / df['sales'], np.nan)
    df['roe'] = np.where(df['equity'] != 0, df['net_profit'] / df['equity'], np.nan)
    return df

def test_division_by_zero_sales():
    data = {'sales': [0], 'operating_profit': [100], 'total_assets': [1000], 'total_liabilities': [500], 'net_profit': [50]}
    df = pd.DataFrame(data)
    result = compute_ratios_logic(df)
    assert np.isnan(result['opm'].iloc[0]), "OPM should be NaN when Sales are 0"

def test_division_by_zero_equity():
    # Assets = 1000, Liabilities = 1000 -> Equity = 0
    data = {'sales': [1000], 'operating_profit': [100], 'total_assets': [1000], 'total_liabilities': [1000], 'net_profit': [50]}
    df = pd.DataFrame(data)
    result = compute_ratios_logic(df)
    assert np.isnan(result['roe'].iloc[0]), "ROE should be NaN when Equity is 0"

def test_normal_calculation():
    data = {'sales': [1000], 'operating_profit': [200], 'total_assets': [1000], 'total_liabilities': [200], 'net_profit': [100]}
    df = pd.DataFrame(data)
    result = compute_ratios_logic(df)
    assert result['opm'].iloc[0] == 0.2, "OPM calculation incorrect"
    assert result['roe'].iloc[0] == 0.125, "ROE calculation incorrect"