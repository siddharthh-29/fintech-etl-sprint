import sqlite3
import pandas as pd
import os

def compute_peer_percentiles(db_path="financials.db", peer_groups_path="data/raw/peer_groups.xlsx"):
    conn = sqlite3.connect(db_path)
    try:
        ratios_df = pd.read_sql("SELECT * FROM financial_ratios", conn)
    except Exception as e:
        print(f"Error loading financial ratios: {e}")
        conn.close()
        return

    # Try loading peer groups mapping if available
    peer_df = pd.DataFrame()
    if os.path.exists(peer_groups_path):
        try:
            peer_df = pd.read_excel(peer_groups_path)
        except Exception:
            pass

    conn.close()

    if ratios_df.empty:
        print("No financial ratios found to compute peer percentiles.")
        return

    ratios_df.columns = [c.lower() for c in ratios_df.columns]

    # If peer groups file doesn't exist or lacks mapping, assign a default group
    if peer_df.empty:
        ratios_df["peer_group_name"] = "Default Peer Group"
    else:
        peer_df.columns = [c.lower() for c in peer_df.columns]
        # Merge peer group mapping
        company_col = 'company_id' if 'company_id' in ratios_df.columns else 'ticker'
        peer_company_col = 'company_id' if 'company_id' in peer_df.columns else ('ticker' if 'ticker' in peer_df.columns else 'company_name')
        group_col = 'peer_group_name' if 'peer_group_name' in peer_df.columns else 'sector'
        
        ratios_df = pd.merge(
            ratios_df, 
            peer_df[[peer_company_col, group_col]], 
            left_on=company_col, 
            right_on=peer_company_col, 
            how='left'
        )
        ratios_df["peer_group_name"] = ratios_df[group_col].fillna("No peer group assigned")

    metrics_to_rank = [
        "roe", "roce", "npm", "debt_to_equity", "fcf", 
        "pat_cagr_5yr", "revenue_cagr_5yr", "eps_cagr_5yr", "icr", "asset_turnover"
    ]

    percentile_records = []
    
    for group_name, group_data in ratios_df.groupby("peer_group_name"):
        if group_name == "No peer group assigned":
            continue
            
        for metric in metrics_to_rank:
            if metric not in group_data.columns:
                continue
            
            sub_df = group_data[["company_id", "year", metric]].dropna(subset=[metric])
            if sub_df.empty:
                continue
                
            # Compute percentile rank (0 to 1 scale)
            # For Debt-to-Equity, lower is better, so we invert the percentile rank
            if metric == "debt_to_equity":
                sub_df["percentile_rank"] = 1.0 - sub_df[metric].rank(pct=True, ascending=True)
            else:
                sub_df["percentile_rank"] = sub_df[metric].rank(pct=True, ascending=True)
                
            for _, row in sub_df.iterrows():
                percentile_records.append({
                    "company_id": row["company_id"],
                    "peer_group_name": group_name,
                    "metric": metric,
                    "value": row[metric],
                    "percentile_rank": row["percentile_rank"],
                    "year": row.get("year", 2024)
                })

    res_df = pd.DataFrame(percentile_records)
    
    conn = sqlite3.connect(db_path)
    if not res_df.empty:
        res_df.to_sql("peer_percentiles", conn, if_exists="replace", index=False)
        print(f"Successfully computed and stored {len(res_df)} peer percentile records in SQLite.")
    else:
        print("No valid peer percentile records generated (check peer group mappings).")
    conn.close()

if __name__ == "__main__":
    compute_peer_percentiles()