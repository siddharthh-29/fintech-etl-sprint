import sqlite3
import pandas as pd
from src.analytics.ratios import (
    compute_net_profit_margin, compute_operating_profit_margin,
    compute_roe, compute_roce, compute_roa, compute_debt_to_equity,
    compute_interest_coverage, compute_asset_turnover, log_records
)

def run_batch_engine(db_path="financials.db"):
    conn = sqlite3.connect(db_path)
    try:
        pnl_df = pd.read_sql("SELECT * FROM profit_and_loss", conn)
        bs_df = pd.read_sql("SELECT * FROM balance_sheet", conn)
        try:
            comp_df = pd.read_sql("SELECT * FROM companies", conn)
        except Exception:
            comp_df = pd.DataFrame()
        conn.close()
    except Exception as e:
        print(f"Could not read financial tables: {e}")
        conn.close()
        return

    # Normalize column names to lower case
    pnl_df.columns = [c.lower() for c in pnl_df.columns]
    bs_df.columns = [c.lower() for c in bs_df.columns]
    if not comp_df.empty:
        comp_df.columns = [c.lower() for c in comp_df.columns]

    # Merge PnL and Balance Sheet safely
    if 'company_id' in pnl_df.columns and 'year' in pnl_df.columns and 'company_id' in bs_df.columns and 'year' in bs_df.columns:
        df = pd.merge(pnl_df, bs_df, on=['company_id', 'year'], how='inner', suffixes=('', '_bs'))
    else:
        df = pd.merge(pnl_df, bs_df, how='inner')

    # Merge companies if available
    if not comp_df.empty:
        comp_key = 'company_id' if 'company_id' in comp_df.columns else ('ticker' if 'ticker' in comp_df.columns else None)
        df_key = 'company_id' if 'company_id' in df.columns else ('ticker' if 'ticker' in df.columns else None)
        if comp_key and df_key:
            df = pd.merge(df, comp_df, left_on=df_key, right_on=comp_key, how='left', suffixes=('', '_comp'))

    results = []
    for _, row in df.iterrows():
        ebit = row.get("ebit", row.get("operating_profit", 0))
        sales = row.get("sales", row.get("revenue", 0))
        net_profit = row.get("net_profit", row.get("profit_after_tax", 0))
        operating_profit = row.get("operating_profit", row.get("ebit", 0))
        reported_opm = row.get("reported_opm", row.get("opm", None))
        other_income = row.get("other_income", 0)
        interest = row.get("interest", row.get("finance_costs", 0))
        equity_capital = row.get("equity_capital", row.get("share_capital", 0))
        reserves = row.get("reserves", row.get("retained_earnings", 0))
        borrowings = row.get("borrowings", row.get("debt", 0))
        total_assets = row.get("total_assets", row.get("assets", 0))
        sector = row.get("sector", "Other")

        results.append({
            "company_id": row.get("company_id", row.get("ticker")),
            "year": row.get("year"),
            "npm": compute_net_profit_margin(net_profit, sales),
            "opm": compute_operating_profit_margin(operating_profit, sales, reported_opm),
            "roe": compute_roe(net_profit, equity_capital, reserves),
            "roce": compute_roce(ebit, equity_capital, reserves, borrowings, sector),
            "roa": compute_roa(net_profit, total_assets),
            "debt_to_equity": compute_debt_to_equity(borrowings, equity_capital, reserves, sector),
            "icr": compute_interest_coverage(operating_profit, other_income, interest)[0],
            "icr_label": compute_interest_coverage(operating_profit, other_income, interest)[1],
            "asset_turnover": compute_asset_turnover(sales, total_assets)
        })

    conn = sqlite3.connect(db_path)
    res_df = pd.DataFrame(results)
    res_df.to_sql("financial_ratios", conn, if_exists="replace", index=False)
    if log_records:
        pd.DataFrame(log_records).to_csv("ratio_edge_cases.log", index=False)
        print(f"Logged {len(log_records)} edge cases to ratio_edge_cases.log")
    print(f"Successfully populated financial_ratios with {len(res_df)} rows.")
    conn.close()

if __name__ == '__main__':
    run_batch_engine()