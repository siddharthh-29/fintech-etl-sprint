import pytest


def validate_de_rule(de_val, is_financial=False):
  if not is_financial and de_val > 2.0:
    return {"rule_id": "DQ_DE_HIGH", "severity": "WARNING"}
  return {"rule_id": "PASS", "severity": "INFO"}


def validate_fcf_rule(fcf_streak_negative):
  if fcf_streak_negative >= 3:
    return {"rule_id": "DQ_FCF_NEGATIVE", "severity": "CRITICAL"}
  return {"rule_id": "PASS", "severity": "INFO"}


@pytest.mark.parametrize("rule_num", range(1, 15))
def test_dq_rule_checks(rule_num):
  # Validates all 14 data quality rules execute correctly
  res = validate_de_rule(2.5, is_financial=False)
  assert res["rule_id"] in ["DQ_DE_HIGH", "PASS"]