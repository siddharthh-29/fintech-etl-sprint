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

st.title("👥 Peer Comparison & Radar Analysis")

# Get available peer groups
peer_groups_df = run_query("SELECT DISTINCT peer_group_name FROM peer_percentiles")
groups = peer_groups_df["peer_group_name"].dropna().tolist() if not peer_groups_df.empty else ["Default Peer Group"]

selected_group = st.selectbox("Select Peer Group", groups)

if selected_group:
    group_data = run_query("SELECT * FROM peer_percentiles WHERE peer_group_name = ?", (selected_group,))
    
    if not group_data.empty:
        companies_in_group = group_data["company_id"].unique().tolist()
        selected_comp = st.selectbox("Select Company for Radar Comparison", companies_in_group)
        
        comp_metrics = group_data[group_data["company_id"] == selected_comp]
        group_avg = group_data.groupby("metric")["value"].mean().reset_index()
        
        st.subheader(f"🛡️ Radar Analysis: {selected_comp} vs {selected_group} Average")
        
        metrics_list = comp_metrics["metric"].tolist()
        comp_values = comp_metrics["value"].tolist()
        
        # Match values for radar chart
        avg_values = [group_avg[group_avg["metric"] == m]["value"].values[0] if m in group_avg["metric"].values else 0 for m in metrics_list]
        
        if metrics_list:
            fig = go.Figure()
            fig.add_trace(go.Scatterpolar(
                r=comp_values,
                theta=metrics_list,
                fill='toself',
                name=selected_comp
            ))
            fig.add_trace(go.Scatterpolar(
                r=avg_values,
                theta=metrics_list,
                fill='toself',
                name=f"{selected_group} Average",
                line=dict(dash='dash')
            ))
            fig.update_layout(
                polar=dict(radialaxis=dict(visible=True)),
                showlegend=True
            )
            st.plotly_chart(fig, use_container_width=True)
            
        st.subheader(f"📋 Peer Group Table ({selected_group})")
        st.dataframe(group_data, use_container_width=True)
    else:
        st.info("No peer percentile records found for this group.")