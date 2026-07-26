import os
import sqlite3
import pandas as pd
import yaml

CONFIG_PATH = "config/screener_config.yaml"

def load_config():
    if os.path.exists(CONFIG_PATH):
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)
    return {}

def compute_composite_score(df):
    """Computes the weighted composite quality score (0 to 100 scale)."""
    # Fill missing values safely
    roe = df.get("roe", pd.Series(0, index=df.index)).fillna(0)
    roce = df.get("roce", pd.Series(0, index=df.index)).fillna(0)
    npm = df.get("npm", pd.Series(0, index=df.index)).fillna(0)
    
    fcf_cagr = df.get("fcf_cagr", df.get("fcf", pd.Series(0, index=df.index))).fillna(0)
    cfo_pat = df.get("cfo_pat", pd.Series(1.0, index=df.index)).fillna(1.0)
    fcf_flag = df.get("fcf", pd.Series(0, index=df.index)).apply(lambda x: 1.0 if x > 0 else 0.0)
    
    rev_cagr = df.get("revenue_cagr_5yr", df.get("revenue_cagr", pd.Series(0, index=df.index))).fillna(0)
    pat_cagr = df.get("pat_cagr_5yr", df.get("pat_cagr", pd.Series(0, index=df.index))).fillna(0)
    
    de = df.get("debt_to_equity", pd.Series(1.0, index=df.index)).fillna(1.0)
    de_score = de.apply(lambda x: max(0.0, 1.0 - (x / 5.0))) # Lower D/E is better
    icr = df.get("icr", pd.Series(3.0, index=df.index)).fillna(3.0)
    icr_score = icr.apply(lambda x: min(1.0, x / 10.0))

    # Weighted sub-scores normalized roughly to 0-100 scale
    profitability = (roe * 0.15 + roce * 0.10 + npm * 0.10) * 2.5
    cash_quality = (fcf_cagr * 0.15 + cfo_pat * 0.10 + fcf_flag * 0.05) * 25
    growth = (rev_cagr * 0.10 + pat_cagr * 0.10) * 2.5
    leverage = (de_score * 0.10 + icr_score * 0.05) * 66.6

    composite = profitability + cash_quality + growth + leverage
    return composite.clip(0, 100)

def run_screener(preset_name: str = None, custom_filters: dict = None, db_path: str = "financials.db"):
    conn = sqlite3.connect(db_path)
    try:
        ratios_df = pd.read_sql("SELECT * FROM financial_ratios", conn)
        try:
            comp_df = pd.read_sql("SELECT * FROM companies", conn)
        except Exception:
            comp_df = pd.DataFrame()
        conn.close()
    except Exception as e:
        print(f"Error loading tables for screening: {e}")
        conn.close()
        return pd.DataFrame()

    if ratios_df.empty:
        return ratios_df

    ratios_df.columns = [c.lower() for c in ratios_df.columns]
    if not comp_df.empty:
        comp_df.columns = [c.lower() for c in comp_df.columns]
        comp_key = 'company_id' if 'company_id' in comp_df.columns else ('ticker' if 'ticker' in comp_df.columns else None)
        ratio_key = 'company_id' if 'company_id' in ratios_df.columns else ('ticker' if 'ticker' in ratios_df.columns else None)
        if comp_key and ratio_key:
            df = pd.merge(ratios_df, comp_df, left_on=ratio_key, right_on=comp_key, how='left', suffixes=('', '_comp'))
        else:
            df = ratios_df
    else:
        df = ratios_df

    config = load_config()
    filters = {}
    if preset_name and "presets" in config and preset_name in config["presets"]:
        filters = config["presets"][preset_name]
    if custom_filters:
        filters.update(custom_filters)

    # Apply dynamic threshold rules safely
    for key, threshold in filters.items():
        if key == "roe_min" and "roe" in df.columns:
            df = df[df["roe"].fillna(0) >= threshold]
        elif key == "de_max" and "debt_to_equity" in df.columns:
            sector_col = "sector" if "sector" in df.columns else None
            if sector_col:
                df = df[(df[sector_col].str.lower() == "financials") | (df["debt_to_equity"].fillna(0) <= threshold)]
            else:
                df = df[df["debt_to_equity"].fillna(0) <= threshold]
        elif key == "fcf_min" and "fcf" in df.columns:
            df = df[df["fcf"].fillna(0) >= threshold]
        elif key == "icr_min" and "icr" in df.columns:
            icr_label_col = "icr_label" if "icr_label" in df.columns else None
            if icr_label_col:
                df = df[(df["icr"].fillna(0) >= threshold) | (df[icr_label_col].str.lower().isin(["debt free", "infinite"]))]
            else:
                df = df[df["icr"].fillna(0) >= threshold]
        elif key == "dividend_yield_min" and "dividend_yield" in df.columns:
            df = df[df["dividend_yield"].fillna(0) >= threshold]
        elif key == "revenue_min" and "revenue" in df.columns:
            df = df[df["revenue"].fillna(0) >= threshold]
        elif key == "pe_max" and "pe" in df.columns:
            df = df[df["pe"].fillna(float('inf')) <= threshold]
        elif key == "pb_max" and "pb" in df.columns:
            df = df[df["pb"].fillna(float('inf')) <= threshold]
        elif key == "pat_cagr_5yr_min" and "pat_cagr_5yr" in df.columns:
            df = df[df["pat_cagr_5yr"].fillna(0) >= threshold]
        elif key == "revenue_cagr_5yr_min" and "revenue_cagr_5yr_min" in df.columns:
            df = df[df["revenue_cagr_5yr"].fillna(0) >= threshold]

    # Compute composite quality score
    df["composite_quality_score"] = compute_composite_score(df)
    df = df.sort_values(by="composite_quality_score", ascending=False)
    return df

def generate_screener_excel(output_path="output/screener_output.xlsx"):
    os.makedirs("output", exist_ok=True)
    presets = [
        "quality_compounder", "value_pick", "growth_accelerator", 
        "dividend_champion", "debt_free_blue_chip", "turnaround_watch"
    ]
    
    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        for preset in presets:
            res_df = run_screener(preset_name=preset)
            sheet_name = preset[:31]  # Excel sheet name length limit
            res_df.to_excel(writer, sheet_name=sheet_name, index=False)
            print(f"Exported preset [{preset}] with {len(res_df)} rows to sheet [{sheet_name}].")
    print(f"Successfully generated {output_path}")

if __name__ == "__main__":
    generate_screener_excel()