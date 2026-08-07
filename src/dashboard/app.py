import streamlit as st

st.set_page_config(
    page_title="Nifty 100 Analytics",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("📊 Nifty 100 Financial Analytics & Valuation Dashboard")
st.markdown("""
Welcome to the **FinTech Analytics Dashboard**. Use the sidebar navigation to explore company profiles, 
screener tools, peer comparisons, trends, sector analysis, capital allocation maps, and annual reports.
""")

st.sidebar.success("Select a screen above from the pages list to navigate.")