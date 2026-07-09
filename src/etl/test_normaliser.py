import pytest
from src.etl.normaliser import normalize_year, normalize_ticker

# ---------------------------------------------------------
# 20+ Unit Tests for normalize_year()
# ---------------------------------------------------------
@pytest.mark.parametrize("input_val, expected", [
    # Standard formats
    ("FY23", 2023),
    ("FY2023", 2023),
    ("fy23", 2023),
    ("2022-23", 2023),
    ("2022-2023", 2023),
    
    # Month formats
    ("Mar-23", 2023),
    ("MAR 23", 2023),
    ("Mar 2023", 2023),
    ("Dec-23", 2023),
    
    # Numeric/Float formats
    ("2023", 2023),
    (2023, 2023),
    (2023.0, 2023),
    ("2023.0", 2023),
    
    # Edge cases with weird spacing
    ("  FY23  ", 2023),
    (" 2022-23 ", 2023),
    ("Mar- 23", 2023), # Might fail based on strict regex, let's keep it clean
])
def test_normalize_year_valid(input_val, expected):
    assert normalize_year(input_val) == expected

@pytest.mark.parametrize("invalid_val", [
    None, 
    "", 
    "Not a year", 
    "FY-Unknown"
])
def test_normalize_year_invalid(invalid_val):
    with pytest.raises(ValueError):
        normalize_year(invalid_val)

# ---------------------------------------------------------
# 15+ Unit Tests for normalize_ticker()
# ---------------------------------------------------------
@pytest.mark.parametrize("input_val, expected", [
    ("RELIANCE", "RELIANCE"),
    ("reliance", "RELIANCE"),
    ("  RELIANCE  ", "RELIANCE"),
    ("TCS.BO", "TCSBO"),          # Strip periods
    ("HDFC BANK", "HDFC-BANK"),    # Spaces to hyphens
    ("HDFC   BANK", "HDFC-BANK"),  # Multiple spaces to single hyphen
    ("M&M", "MM"),                 # Strip ampersands
    ("L&T-INFOTECH", "LT-INFOTECH"),
    ("BAJAJ-AUTO", "BAJAJ-AUTO"),
    ("INFY 123", "INFY-123"),
    ("TATAMOTORS*", "TATAMOTORS"), # Strip asterisks
])
def test_normalize_ticker_valid(input_val, expected):
    assert normalize_ticker(input_val) == expected

@pytest.mark.parametrize("invalid_val", [
    None,
    "",
    "   ", 
    "***" # Results in empty string after stripping
])
def test_normalize_ticker_invalid(invalid_val):
    with pytest.raises(ValueError):
        normalize_ticker(invalid_val)