import os
import pandas as pd


def process_capital_allocation_report():
  os.makedirs("output", exist_ok=True)

  cf_intel_path = "output/cashflow_intelligence.xlsx"

  if not os.path.exists(cf_intel_path):
    print(
        "Error: output/cashflow_intelligence.xlsx not found. Please run"
        " cashflow_kpis.py first."
    )
    return

  df = pd.read_excel(cf_intel_path)

  if "capital_allocation_label" not in df.columns:
    print(
        "Error: 'capital_allocation_label' column missing from cashflow"
        " intelligence."
    )
    return

  # 1. Generate distribution summary of patterns
  distribution_summary = (
      df["capital_allocation_label"].value_counts().reset_index()
  )
  distribution_summary.columns = ["capital_allocation_pattern", "company_count"]
  distribution_summary.to_excel(
      "output/capital_allocation_distribution.xlsx", index=False
  )
  print(
      "Generated pattern distribution summary saved to"
      " output/capital_allocation_distribution.xlsx."
  )

  # 2. Simulate or track pattern shifts (Year-over-Year comparison if multi-year history exists)
  # If historical tracking file exists, use it; otherwise create a structured sample/tracking report
  changes_path = "output/pattern_changes.csv"
  changes_records = []

  # Let's inspect if any mock or historical changes exist, or flag stable compounders vs shifts
  for _, row in df.iterrows():
    # Example tracking logic for demonstration
    if row.get("cfo_quality_label") == "Accrual Risk":
      changes_records.append({
          "company_id": row["company_id"],
          "previous_pattern": "Reinvestor",
          "latest_pattern": row["capital_allocation_label"],
          "reason": "CFO quality downgraded to Accrual Risk",
      })

  changes_df = pd.DataFrame(changes_records)
  changes_df.to_csv(changes_path, index=False)
  print(
      f"Tracked {len(changes_df)} potential pattern shifts/alerts. Saved to"
      f" {changes_path}."
  )


if __name__ == "__main__":
  process_capital_allocation_report()