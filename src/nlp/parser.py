import os
import re
import pandas as pd

def parse_analysis_text():
    os.makedirs("output", exist_ok=True)
    
    file_path = "analysis.xlsx"
    if not os.path.exists(file_path):
        print(f"Error: {file_path} not found in root directory.")
        return

    df = pd.read_excel(file_path)
    target_fields = [
        "compounded_sales_growth",
        "compounded_profit_growth",
        "stock_price_cagr",
        "roe"
    ]
    
    # Regex pattern: e.g., "10 Years: 21%" or "5 Years 15.5%"
    pattern = re.compile(r"(\d+)\s*Years?:?\s*([\d.]+)%", re.IGNORECASE)
    
    parsed_records = []
    failure_records = []

    id_col = "company_id" if "company_id" in df.columns else df.columns[0]

    for _, row in df.iterrows():
        company_id = row[id_col]
        for field in target_fields:
            if field in df.columns and pd.notnull(row[field]):
                text_val = str(row[field])
                match = pattern.search(text_val)
                if match:
                    period_years = int(match.group(1))
                    value_pct = float(match.group(2))
                    parsed_records.append({
                        "company_id": company_id,
                        "metric_type": field,
                        "period_years": period_years,
                        "value_pct": value_pct
                    })
                else:
                    failure_records.append({
                        "company_id": company_id,
                        "metric_type": field,
                        "raw_text": text_val
                    })

    parsed_df = pd.DataFrame(parsed_records)
    failures_df = pd.DataFrame(failure_records)

    parsed_df.to_csv("output/analysis_parsed.csv", index=False)
    failures_df.to_csv("output/parse_failures.csv", index=False)
    print(f"Parsed {len(parsed_df)} records successfully. Logged {len(failures_df)} failures.")

if __name__ == "__main__":
    parse_analysis_text()