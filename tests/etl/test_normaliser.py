import pytest
from src.etl.normaliser import normalize_year, normalize_ticker

@pytest.mark.parametrize("input_val, expected", [
    ("FY23", 2023), ("FY2023", 2023), ("fy23", 2023),
    ("2022-23", 2023), ("2022-2023", 2023), ("Mar-23", 2023),
    ("MAR 23", 2023), ("Mar 2023", 2023), ("Dec-23", 2023),
    ("2023", 2023), (2023, 2023), (2023.0, 2023), ("2023.0", 2023),
    ("  FY23  ", 2023), (" 2022-23 ", 2023),
])
def test_normalize_year_valid(input_val, expected):
    assert normalize_year(input_val) == expected

@pytest.mark.parametrize("invalid_val", [None, "", "Not a year", "FY-Unknown"])
def test_normalize_year_invalid(invalid_val):
    with pytest.raises(ValueError):
        normalize_year(invalid_val)

@pytest.mark.parametrize("input_val, expected", [
    ("RELIANCE", "RELIANCE"), ("reliance", "RELIANCE"), ("  RELIANCE  ", "RELIANCE"),
    ("TCS.BO", "TCSBO"), ("HDFC BANK", "HDFC-BANK"), ("HDFC   BANK", "HDFC-BANK"),
    ("M&M", "MM"), ("L&T-INFOTECH", "LT-INFOTECH"), ("BAJAJ-AUTO", "BAJAJ-AUTO"),
    ("INFY 123", "INFY-123"), ("TATAMOTORS*", "TATAMOTORS"),
])
def test_normalize_ticker_valid(input_val, expected):
    assert normalize_ticker(input_val) == expected

@pytest.mark.parametrize("invalid_val", [None, "", "   ", "***"])
def test_normalize_ticker_invalid(invalid_val):
    with pytest.raises(ValueError):
        normalize_ticker(invalid_val)
