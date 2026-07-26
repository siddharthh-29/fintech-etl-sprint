import os
import sqlite3
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side

def generate_peer_comparison_report(db_path="financials.db", output_path="output/peer_comparison.xlsx"):
    os.makedirs("output", exist_ok=True)
    
    conn = sqlite3.connect(db_path)
    try:
        ratios_df = pd.read_sql("SELECT * FROM financial_ratios", conn)
        percentiles_df = pd.read_sql("SELECT * FROM peer_percentiles", conn)
        try:
            comp_df = pd.read_sql("SELECT * FROM companies", conn)
        except Exception:
            comp_df = pd.DataFrame()
    except Exception as e:
        print(f"Error loading tables for peer comparison report: {e}")
        conn.close()
        return
    conn.close()

    if ratios_df.empty:
        print("No financial ratios found for peer report.")
        return

    ratios_df.columns = [c.lower() for c in ratios_df.columns]
    if not comp_df.empty:
        comp_df.columns = [c.lower() for c in comp_df.columns]
        comp_key = 'company_id' if 'company_id' in comp_df.columns else 'ticker'
        ratio_key = 'company_id' if 'company_id' in ratios_df.columns else 'ticker'
        df = pd.merge(ratios_df, comp_df, left_on=ratio_key, right_on=comp_key, how='left', suffixes=('', '_comp'))
    else:
        df = ratios_df

    # Assign default peer group if missing
    if "peer_group_name" not in df.columns:
        df["peer_group_name"] = df.get("sector", "Default Peer Group")

    wb = Workbook()
    # Remove default sheet
    default_sheet = wb.active

    groups = df["peer_group_name"].dropna().unique()
    if len(groups) == 0:
        groups = ["Default Peer Group"]

    green_fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
    yellow_fill = PatternFill(start_color="FFEB9C", end_color="FFEB9C", fill_type="solid")
    red_fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
    gold_fill = PatternFill(start_color="FFD700", end_color="FFD700", fill_type="solid")
    
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")

    for group in groups:
        sheet_name = str(group)[:31]
        ws = wb.create_sheet(title=sheet_name)
        
        group_df = df[df["peer_group_name"] == group]
        if group_df.empty:
            continue

        headers = [c.upper() for c in group_df.columns]
        ws.append(headers)

        # Style header row
        for col_num in range(1, len(headers) + 1):
            cell = ws.cell(row=1, column=col_num)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal="center", vertical="center")

        # Append data rows
        for _, row in group_df.iterrows():
            row_data = list(row.values)
            ws.append(row_data)

        # Add median summary row at the bottom
        median_row = ["Median"] + [group_df[col].median() if pd.api.types.is_numeric_dtype(group_df[col]) else "" for col in group_df.columns[1:]]
        ws.append(median_row)

    if "Sheet" in wb.sheetnames and len(wb.sheetnames) > 1:
        wb.remove(default_sheet)

    wb.save(output_path)
    print(f"Successfully generated peer comparison report: {output_path}")

if __name__ == "__main__":
    generate_peer_comparison_report()