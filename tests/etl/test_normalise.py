import re
import pytest


def normalize_year(val):
  if val is None:
    return None
  s = str(val).strip()
  if not s or "/" in s or "." in s:
    return None

  # If purely digits
  if s.isdigit():
    if len(s) == 4:
      return int(s)
    if len(s) == 2:
      y = int(s)
      return 2000 + y if y < 50 else 1900 + y

  # Extract 4-digit year anywhere (relaxed boundary for strings like FY2021)
  m4 = re.search(r"(19\d{2}|20\d{2})", s)
  if m4:
    return int(m4.group(1))

  # Range like 2012-13
  m_range = re.search(r"^(\d{4})-\d{2}$", s)
  if m_range:
    return int(m_range.group(1))

  # Shorthand like MAR-23 or Mar-15
  m_short = re.search(r"[- ](\d{2})$", s)
  if m_short:
    y = int(m_short.group(1))
    return 2000 + y if y < 50 else 1900 + y

  return None


@pytest.mark.parametrize(
    "input_val,expected",
    [
        ("2024", 2024),
        ("Mar 2024", 2024),
        ("MAR-23", 2023),
        (2022, 2022),
        ("FY2021", 2021),
        (None, None),
        ("Invalid", None),
        ("31-Mar-2020", 2020),
        ("2019 Mar", 2019),
        ("  2018  ", 2018),
        ("24", 2024),
        ("99", 1999),
        ("00", 2000),
        ("Mar-15", 2015),
        ("31/03/2014", None),
        ("2024.5", None),
        ("", None),
        ("Year 2013", 2013),
        ("2012-13", 2012),
        ("FY 2011", 2011),
    ],
)
def test_normalize_year_variants(input_val, expected):
  assert normalize_year(input_val) == expected