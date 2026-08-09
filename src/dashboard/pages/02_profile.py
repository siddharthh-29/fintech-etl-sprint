import os
import sys

# Automatically find and add the project root to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
while current_dir != os.path.dirname(current_dir):
  if os.path.exists(os.path.join(current_dir, "financials.db")) or os.path.exists(
      os.path.join(current_dir, "src")
  ):
    if current_dir not in sys.path:
      sys.path.insert(0, current_dir)
    break
  current_dir = os.path.dirname(current_dir)

# Now your standard module imports will work smoothly
import pandas as pd
import streamlit as st
from src.dashboard.utils.db import get_companies, get_ratios
# Add project root to Python path
sys.path.append(
    os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../"))
)

st.title("🔍 Company Financial Profile")

comp_df = get_companies()
tickers = []
if not comp_df.empty:
    id_col = "company_id" if "company_id" in comp_df.columns else "ticker"
    name_col = "company_name" if "company_name" in comp_df.columns else id_col
    comp_df["label"] = comp_df[id_col].astype(str) + " - " + comp_df[name_col].astype(str)
    tickers = comp_df["label"].tolist()

selected_label = st.selectbox("Search Company (Ticker / Name)", options=["Select..."] + tickers)

if selected_label != "Select...":
    ticker = selected_label.split(" - ")[0]
    
    ratios = get_ratios(ticker)
    pl = get_pl(ticker)
    bs = get_bs(ticker)
    cf = get_cf(ticker)
    
    company_info = comp_df[comp_df["company_id"].astype(str) == ticker] if not comp_df.empty else pd.DataFrame()
    
    st.header(f"Profile: {ticker}")
    
    if not company_info.empty:
        info = company_info.iloc[0]
        st.markdown(f"**Sector:** {info.get('sector', 'N/A')} | **Sub-Sector:** {info.get('sub_sector', 'N/A')}")
        st.markdown(f"> *{info.get('about', 'No description available.')}*")

    st.markdown("---")
    st.subheader("📊 Latest Key Financial Ratios")
    
    latest_ratio = ratios.iloc[0] if not ratios.empty else pd.Series()
    
    c1, c2, c3, c4, c5, c6 = st.columns(6)
    c1.metric("ROE", f"{latest_ratio.get('roe', 0):.1f}%" if pd.notnull(latest_ratio.get('roe')) else "N/A")
    c2.metric("ROCE", f"{latest_ratio.get('roce', 0):.1f}%" if pd.notnull(latest_ratio.get('roce')) else "N/A")
    c3.metric("NPM", f"{latest_ratio.get('npm', 0):.1f}%" if pd.notnull(latest_ratio.get('npm')) else "N/A")
    c4.metric("D/E", f"{latest_ratio.get('debt_to_equity', 0):.2f}" if pd.notnull(latest_ratio.get('debt_to_equity')) else "N/A")
    c5.metric("Rev CAGR 5Y", f"{latest_ratio.get('revenue_cagr_5yr', 0):.1f}%" if pd.notnull(latest_ratio.get('revenue_cagr_5yr')) else "N/A")
    c6.metric("FCF", f"₹{latest_ratio.get('fcf', 0):,.0f} Cr" if pd.notnull(latest_ratio.get('fcf')) else "N/A")

    st.markdown("---")
    
    col_chart1, col_chart2 = st.columns(2)
    
    with col_chart1:
        st.subheader("📈 Revenue & Net Profit Trend")
        if not pl.empty and "year" in pl.columns:
            fig_pl = px.bar(pl, x="year", y=["sales", "net_profit"], barmode="group", labels={"value": "Crores", "variable": "Metric"})
            st.plotly_chart(fig_pl, use_container_width=True)
        else:
            st.info("P&L time-series data unavailable.")

    with col_chart2:
        st.subheader("⚡ ROE vs ROCE Trajectory")
        if not ratios.empty and "year" in ratios.columns:
            fig_ratio = px.line(ratios, x="year", y=["roe", "roce"], markers=True, labels={"value": "Percentage (%)", "variable": "Ratio"})
            st.plotly_chart(fig_ratio, use_container_width=True)
        else:
            st.info("Ratio history unavailable.")

    st.markdown("---")
    st.subheader("💡 Analyst Insights & Badges")
    
    roe_val = latest_ratio.get('roe', 0)
    de_val = latest_ratio.get('debt_to_equity', 0)
    
    if pd.notnull(roe_val) and roe_val > 15:
        st.markdown("✅ **High Return on Equity (ROE > 15%)**: Strong capital compounding ability.")
    else:
        st.markdown("❌ **Sub-par ROE (< 15%)**: Returns lag quality compounder benchmarks.")
        
    if pd.notnull(de_val) and de_val < 0.5:
        st.markdown("✅ **Low Leverage (D/E < 0.5)**: Financially stable balance sheet.")
    else:
        st.markdown("⚠️ **Moderate/High Leverage**: Monitor debt repayment obligations.")
else:
    st.info("Please select a valid company from the dropdown search above.")