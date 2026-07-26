import os
import sqlite3
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

def generate_radar_charts(db_path="financials.db", output_dir="reports/radar_charts/"):
    os.makedirs(output_dir, exist_ok=True)
    
    conn = sqlite3.connect(db_path)
    try:
        ratios_df = pd.read_sql("SELECT * FROM financial_ratios", conn)
        percentiles_df = pd.read_sql("SELECT * FROM peer_percentiles", conn)
        try:
            comp_df = pd.read_sql("SELECT * FROM companies", conn)
        except Exception:
            comp_df = pd.DataFrame()
    except Exception as e:
        print(f"Error loading data for radar charts: {e}")
        conn.close()
        return
    conn.close()

    if ratios_df.empty:
        print("No financial ratios available for radar charts.")
        return

    ratios_df.columns = [c.lower() for c in ratios_df.columns]
    
    # Define 8 axes for the radar chart
    axes_metrics = ["roe", "roce", "npm", "debt_to_equity", "fcf", "pat_cagr_5yr", "revenue_cagr_5yr", "asset_turnover"]
    labels = ["ROE", "ROCE", "NPM", "D/E (Inv)", "FCF", "PAT CAGR", "Rev CAGR", "Asset Turn"]
    num_vars = len(axes_metrics)

    angles = np.linspace(0, 2 * np.pi, num_vars, endpoint=False).tolist()
    angles += angles[:1]  # Close the loop

    for _, row in ratios_df.iterrows():
        company_id = row.get("company_id", row.get("ticker", "UNKNOWN"))
        
        # Extract values and normalize/clip for radar display (0 to 1 scale roughly)
        values = []
        for m in axes_metrics:
            val = row.get(m, 0)
            if pd.isna(val):
                val = 0
            if m == "debt_to_equity":
                # Invert leverage so lower is better on chart
                val = max(0.0, 1.0 - (val / 5.0))
            else:
                val = max(0.0, min(1.0, val / 50.0))  # arbitrary scaling for visualization
            values.append(val)
        values += values[:1]

        fig, ax = plt.subplots(figsize=(6, 6), subplot_kw=dict(polar=True))
        ax.plot(angles, values, linewidth=2, linestyle='solid', label=str(company_id))
        ax.fill(angles, values, alpha=0.25)

        ax.set_theta_offset(np.pi / 2)
        ax.set_theta_direction(-1)
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(labels, fontsize=10)
        
        plt.title(f"Radar Chart: {company_id}", y=1.08, fontsize=12, fontweight='bold')
        plt.legend(loc='upper right', bbox_to_anchor=(0.1, 0.1))
        
        file_path = os.path.join(output_dir, f"{company_id}_radar.png")
        plt.savefig(file_path, bbox_inches='tight')
        plt.close()

    print(f"Successfully generated radar charts for companies in {output_dir}")

if __name__ == "__main__":
    generate_radar_charts()