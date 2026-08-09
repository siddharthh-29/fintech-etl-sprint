import os
import sqlite3
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler


def run_clustering():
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

  sector_col = "sector" if "sector" in df.columns else "broad_sector"
  if sector_col not in df.columns:
    df["sector"] = "Unclassified"
    sector_col = "sector"

  feature_candidates = {
      "roe": ["roe", "return_on_equity_pct", "return_on_equity"],
      "de": ["debt_to_equity", "de_ratio", "debt_equity"],
      "rev_cagr": ["revenue_cagr_5yr", "rev_cagr_5yr", "revenue_cagr"],
      "fcf_cagr": ["fcf_cagr_5yr", "fcf_growth_5yr", "fcf_cagr"],
      "opm": ["opm", "operating_profit_margin_pct", "operating_margin"],
  }

  resolved_features = {}
  for feat_name, candidates in feature_candidates.items():
    found = next((c for c in candidates if c in df.columns), None)
    resolved_features[feat_name] = found

  work_df = pd.DataFrame()
  work_df["company_id"] = df[id_col]
  work_df["sector"] = df[sector_col]

  for feat_name, col in resolved_features.items():
    if col:
      work_df[feat_name] = pd.to_numeric(df[col], errors="coerce")
    else:
      work_df[feat_name] = 0.0

  feature_cols = list(resolved_features.keys())

  for col in feature_cols:
    work_df[col] = work_df.groupby("sector")[col].transform(
        lambda x: x.fillna(x.median())
    )
    work_df[col] = work_df[col].fillna(work_df[col].median()).fillna(0.0)

  n_samples = len(work_df)
  if n_samples < 2:
    print(f"Error: Insufficient samples for clustering (n_samples={n_samples}).")
    return

  scaler = StandardScaler()
  X_scaled = scaler.fit_transform(work_df[feature_cols])

  # Dynamically bound elbow range based on available samples
  max_k = min(10, n_samples)
  min_k = 2
  if max_k < min_k:
    min_k = max(2, max_k)

  inertias = []
  K_range = range(min_k, max_k + 1)
  for k in K_range:
    km = KMeans(n_clusters=k, random_state=42, n_init=10)
    km.fit(X_scaled)
    inertias.append(km.inertia_)

  plt.figure(figsize=(8, 5))
  plt.plot(list(K_range), inertias, marker="o", linestyle="-", color="#1A365D")
  plt.title("KMeans Clustering Elbow Plot", fontsize=14, fontweight="bold")
  plt.xlabel("Number of Clusters (k)", fontsize=12)
  plt.ylabel("Inertia", fontsize=12)
  plt.grid(True, linestyle="--", alpha=0.6)
  plt.savefig("reports/elbow_plot.png", dpi=300, bbox_inches="tight")
  plt.close()

  # Set clusters dynamically based on sample size (default to 5 or max possible samples)
  n_clusters = min(5, n_samples)
  kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
  cluster_labels = kmeans.fit_predict(X_scaled)

  centroids = kmeans.cluster_centers_
  distances = []
  for i, row in enumerate(X_scaled):
    c_id = cluster_labels[i]
    dist = np.linalg.norm(row - centroids[c_id])
    distances.append(dist)

  work_df["cluster_id"] = cluster_labels
  work_df["distance_from_centroid"] = distances

  name_map = {
      0: "High-Quality Compounders",
      1: "Defensive Dividend Payers",
      2: "Value Cyclicals",
      3: "Distressed or Turnaround",
      4: "Emerging Growth",
  }
  work_df["cluster_name"] = work_df["cluster_id"].map(
      lambda x: name_map.get(x, f"Cluster {x}")
  )

  output_df = work_df[[
      "company_id",
      "cluster_id",
      "cluster_name",
      "distance_from_centroid",
  ]]
  output_df.to_csv("output/cluster_labels.csv", index=False)
  print(
      f"Assigned {len(output_df)} companies to {n_clusters} clusters. Saved to"
      " output/cluster_labels.csv."
  )


if __name__ == "__main__":
  run_clustering()