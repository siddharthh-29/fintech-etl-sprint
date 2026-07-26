import os
import pandas as pd
from datetime import datetime

class DataValidator:
    def __init__(self, output_dir="output"):
        self.output_dir = output_dir
        self.failures = []
        os.makedirs(self.output_dir, exist_ok=True)
        self.failures_file = os.path.join(self.output_dir, "validation_failures.csv")

    def log_failure(self, rule_id, severity, table, row_id, description):
        self.failures.append({
            "timestamp": datetime.now().isoformat(),
            "rule_id": rule_id,
            "severity": CRITICAL if severity == "CRITICAL" else WARNING,
            "table": table,
            "row_identifier": row_id,
            "description": description
        })
        
    def export_failures(self):
        if self.failures:
            df = pd.DataFrame(self.failures)
            mode = 'a' if os.path.exists(self.failures_file) else 'w'
            header = not os.path.exists(self.failures_file)
            df.to_csv(self.failures_file, mode=mode, header=header, index=False)
            print(f"Logged {len(self.failures)} DQ failures to {self.failures_file}")
            self.failures = []

    def dq01_pk_uniqueness(self, df: pd.DataFrame, table_name: str, pk_col: str):
        duplicates = df[df.duplicated(subset=[pk_col], keep=False)]
        for _, row in duplicates.iterrows():
            self.log_failure("DQ-01", "CRITICAL", table_name, row[pk_col], f"Duplicate Primary Key found: {row[pk_col]}")
        return df.drop_duplicates(subset=[pk_col], keep='first')

    def dq02_composite_pk(self, df: pd.DataFrame, table_name: str, col1: str, col2: str):
        duplicates = df[df.duplicated(subset=[col1, col2], keep=False)]
        for _, row in duplicates.iterrows():
            row_identifier = f"{row[col1]}-{row[col2]}"
            self.log_failure("DQ-02", "CRITICAL", table_name, row_identifier, f"Duplicate Composite PK found for {col1} and {col2}")
        return df.drop_duplicates(subset=[col1, col2], keep='first')

    def dq04_balance_sheet_match(self, df: pd.DataFrame, table_name: str):
        if 'Total Assets' in df.columns and 'Total Liabilities' in df.columns:
            for index, row in df.iterrows():
                assets = pd.to_numeric(row['Total Assets'], errors='coerce')
                liab = pd.to_numeric(row['Total Liabilities'], errors='coerce')
                if pd.notna(assets) and pd.notna(liab) and assets != 0:
                    diff_pct = abs(assets - liab) / assets
                    if diff_pct > 0.01:
                        identifier = f"{row.get('Ticker', 'Unknown')}-{row.get('Year', 'Unknown')}"
                        self.log_failure("DQ-04", "WARNING", table_name, identifier, f"Balance Sheet mismatch >1%: Assets={assets}, Liab={liab}")
        return df

    def dq06_positive_sales(self, df: pd.DataFrame, table_name: str):
        if 'Sales' in df.columns:
            for index, row in df.iterrows():
                sales = pd.to_numeric(row['Sales'], errors='coerce')
                if pd.notna(sales) and sales < 0:
                    identifier = f"{row.get('Ticker', 'Unknown')}-{row.get('Year', 'Unknown')}"
                    self.log_failure("DQ-06", "WARNING", table_name, identifier, f"Negative Sales detected: {sales}")
        return df

CRITICAL = "CRITICAL"
WARNING = "WARNING"
