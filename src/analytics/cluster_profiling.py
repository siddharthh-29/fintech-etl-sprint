import os
import sqlite3
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


def run_profiling_and_stats():
  os.makedirs("reports", exist_ok=True)
  os.makedirs("output", exist_ok=True)

  db_path = "financials.db"
  if not os.path.exists(db_path):
    print("Error: financials.db not found.")
    return

  conn = sqlite3.connect(db_path)
  try:
    ratios_df = pd.read_sql("SELECT * FROM financial_ratios", conn)
    comp_df = pd.read_sql("SELECT * FROM companies", conn)
  except Exception as e:
    print(f"Database error: {e}")
    conn.close()
    return
  conn.close()

  if ratios_df.empty:
    print("Error: financial_ratios table is empty.")
    return

  ratios_df.columns = [c.lower() for c in ratios_df.columns]
  comp_df.columns = (
      [c.lower() for c in comp_df.columns] if not comp_df.empty else []
  )

  id_col = "company_id" if "company_id" in ratios_df.columns else "ticker"

  if "year" in ratios_df.columns:
    ratios_df = ratios_df.sort_values(
        by="year", ascending=False
    ).drop_duplicates(subset=[id_col])

  if not comp_df.empty:
    comp_key = "company_id" if "company_id" in comp_df.columns else "ticker"
    df = pd.merge(
        ratios_df,
        comp_df,
        left_on=id_col,
        right_on=comp_key,
        how="left",
        suffixes=("", "_comp"),
    )
  else:
    df = ratios_df
    df["sector"] = "Unclassified"

  # Load cluster labels if generated from Day 36
  cluster_path = "output/cluster_labels.csv"
  if os.path.exists(cluster_path):
    cluster_df = pd.read_csv(cluster_path)
    df = pd.merge(df, cluster_df, on="company_id", how="left")
  else:
    df["cluster_id"] = 0
    df["cluster_name"] = "Default Cluster"

  # 1. Correlation Matrix Heatmap of up to 10 KPIs
  kpi_candidates = [
      "roe",
      "roce",
      "npm",
      "debt_to_equity",
      "pe",
      "revenue_cagr_5yr",
      "fcf_cagr_5yr",
      "opm",
      "dividend_yield",
      "eps_cagr_5yr",
  ]
  available_kpis = [k for k in kpi_candidates if k in df.columns]

  if len(available_kpis) >= 2:
    corr_data = df[available_kpis].apply(pd.to_numeric, errors="coerce")
    corr_matrix = corr_data.corr()

    plt.figure(figsize=(10, 8))
    sns.heatmap(
        corr_matrix,
        annot=True,
        fmt=".2f",
        cmap="coolwarm",
        cbar=True,
        square=True,
        linewidths=0.5,
    )
    plt.title(
        "Pearson Correlation Matrix of Key Financial KPIs",
        fontsize=14,
        fontweight="bold",
    )
    plt.tight_layout()
    plt.savefig("reports/correlation_heatmap.png", dpi=300)
    plt.close()
    print("Generated reports/correlation_heatmap.png successfully.")

  # 2. Outlier Detection via Sector Z-Scores (Absolute Z > 3)
  sector_col = (
      "sector"
      if "sector" in df.columns
      else ("broad_sector" if "broad_sector" in df.columns else None)
  )
  outlier_records = []

  if sector_col and available_kpis:
    for sector, group in df.groupby(sector_col):
      for kpi in available_kpis:
        sub_vals = pd.to_numeric(group[kpi], errors="coerce")
        mean_val = sub_vals.mean()
        std_val = sub_vals.std()
        if std_val and std_val > 0:
          z_scores = (sub_vals - mean_val) / std_val
          outliers = group[abs(z_scores) > 3]
          for _, o_row in outliers.iterrows():
            outlier_records.append({
                "company_id": o_row[id_col],
                "sector": sector,
                "metric": kpi,
                "value": o_row[kpi],
                "z_score": round(float(z_scores.loc[o_row.name]), 2),
            })

  outlier_df = pd.DataFrame(outlier_records)
  outlier_df.to_csv("output/outlier_report.csv", index=False)
  print(
      f"Detected {len(outlier_df)} statistical outliers (Z > 3). Saved to"
      " output/outlier_report.csv."
  )

  # 3. Portfolio Statistics (P10, P25, P50, P75, P90, Mean, Std)
  stats_records = []
  if available_kpis:
    numeric_kpis = df[available_kpis].apply(pd.to_numeric, errors="coerce")
    for kpi in available_kpis:
      s = numeric_kpis[kpi].dropna()
      if not s.empty:
        stats_records.append({
            "metric": kpi,
            "p10": s.quantile(0.10),
            "p25": s.quantile(0.25),
            "p50": s.quantile(0.50),
            "p75": s.quantile(0.75),
            "p90": s.quantile(0.90),
            "mean": s.mean(),
            "std": s.std(),
        })

  stats_df = pd.DataFrame(stats_records)
  stats_df.to_excel("output/portfolio_stats.xlsx", index=False)
  stats_df.to_csv("output/portfolio_stats.csv", index=False)
  print(
      "Generated portfolio statistics summary (P10-P90, Mean, Std). Saved to"
      " output/portfolio_stats.csv."
  )


if __name__ == "__main__":
  run_profiling_and_stats()