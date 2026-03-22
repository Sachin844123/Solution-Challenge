"""
SCOP MVP - Streamlit Dashboard
Interactive visualization of Supply Chain Optimization Platform
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from main import SCOPOrchestrator
import json
from datetime import datetime

# Page config
st.set_page_config(
    page_title="SCOP MVP - Supply Chain Dashboard",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        margin: 10px 0;
    }
    .reroute-badge {
        background-color: #ff4444;
        color: white;
        padding: 5px 10px;
        border-radius: 5px;
        font-weight: bold;
    }
    .maintain-badge {
        background-color: #44aa44;
        color: white;
        padding: 5px 10px;
        border-radius: 5px;
        font-weight: bold;
    }
    .high-risk {
        color: #ff0000;
        font-weight: bold;
    }
    .medium-risk {
        color: #ff9900;
        font-weight: bold;
    }
    .low-risk {
        color: #00aa00;
        font-weight: bold;
    }
    </style>
""", unsafe_allow_html=True)

# Sidebar
st.sidebar.title("⚙️ Control Panel")
st.sidebar.markdown("---")

run_simulation = st.sidebar.button("🚀 Run Simulation", key="run_sim", use_container_width=True)
num_shipments = st.sidebar.slider("Number of Shipments", 5, 50, 15, step=5)
disruption_rate = st.sidebar.slider("Disruption Probability (%)", 10, 100, 40, step=10)

st.sidebar.markdown("---")
st.sidebar.info("""
**SCOP MVP** - Smart Supply Chain Optimization Platform

4 Collaborative AI Agents:
- 🔍 Monitoring
- 🎯 Prediction
- 🚗 Optimization
- 🤖 Decision
""")

# Initialize session state
if "simulation_results" not in st.session_state:
    st.session_state.simulation_results = None
if "simulation_run" not in st.session_state:
    st.session_state.simulation_run = False

# Header
col1, col2 = st.columns([0.7, 0.3])
with col1:
    st.title("📦 SCOP MVP Dashboard")
    st.subheader("Smart Supply Chain Optimization Platform")
with col2:
    if st.session_state.simulation_results:
        st.metric("Last Run", datetime.now().strftime("%H:%M:%S"))

st.markdown("---")

# Run simulation
if run_simulation:
    with st.spinner("🔄 Running simulation with 4 collaborative agents..."):
        try:
            orchestrator = SCOPOrchestrator(
                disruption_probability=disruption_rate / 100,
                num_shipments=num_shipments
            )
            orchestrator.setup_simulation()
            orchestrator.run_simulation()
            
            st.session_state.simulation_results = {
                "decisions": orchestrator.decisions,
                "summary": orchestrator.get_summary(),
                "shipments": orchestrator.shipments.to_dict('records'),
                "optimizations": orchestrator.optimizations
            }
            st.session_state.simulation_run = True
            st.success("✅ Simulation completed successfully!")
            st.rerun()
        except Exception as e:
            st.error(f"❌ Error running simulation: {str(e)}")

# Display results
if st.session_state.simulation_results:
    results = st.session_state.simulation_results
    summary = results["summary"]
    
    # Key Metrics Row
    st.markdown("### 📊 Key Metrics")
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric(
            "Total Shipments",
            len(results["shipments"]),
            delta=None
        )
    
    with col2:
        reroute_count = sum(1 for d in results["decisions"] if d["decision"] == "REROUTE")
        st.metric(
            "Rerouted",
            reroute_count,
            delta=f"{(reroute_count/len(results['shipments'])*100):.1f}%"
        )
    
    with col3:
        maintain_count = sum(1 for d in results["decisions"] if d["decision"] == "MAINTAIN")
        st.metric(
            "Maintained",
            maintain_count,
            delta=f"{(maintain_count/len(results['shipments'])*100):.1f}%"
        )
    
    with col4:
        high_risk = sum(1 for d in results["decisions"] if "HIGH" in d.get("risk_level", ""))
        st.metric(
            "High Risk",
            high_risk,
            delta=f"{(high_risk/len(results['shipments'])*100):.1f}%"
        )
    
    with col5:
        avg_confidence = sum(d.get("confidence", 0) for d in results["decisions"]) / len(results["decisions"])
        st.metric(
            "Avg Confidence",
            f"{avg_confidence:.1f}%",
            delta=None
        )
    
    st.markdown("---")
    
    # Charts Row
    col1, col2 = st.columns(2)
    
    # Decision Breakdown Pie Chart
    with col1:
        st.markdown("#### 🎯 Decision Breakdown")
        decision_counts = {}
        for d in results["decisions"]:
            dec = d["decision"]
            decision_counts[dec] = decision_counts.get(dec, 0) + 1
        
        fig = go.Figure(data=[go.Pie(
            labels=list(decision_counts.keys()),
            values=list(decision_counts.values()),
            marker=dict(colors=["#ff4444", "#44aa44", "#ffaa00"]),
            hovertemplate="<b>%{label}</b><br>Count: %{value}<br>%{percent}<extra></extra>"
        )])
        fig.update_layout(height=350, showlegend=True)
        st.plotly_chart(fig, use_container_width=True)
    
    # Risk Assessment Bar Chart
    with col2:
        st.markdown("#### ⚠️ Risk Assessment")
        risk_levels = {}
        for d in results["decisions"]:
            risk = d.get("risk_level", "UNKNOWN")
            risk_levels[risk] = risk_levels.get(risk, 0) + 1
        
        risk_order = ["LOW", "MEDIUM", "HIGH", "CRITICAL"]
        risk_colors = {"LOW": "#44aa44", "MEDIUM": "#ffaa00", "HIGH": "#ff6600", "CRITICAL": "#ff0000"}
        
        fig = go.Figure(data=[go.Bar(
            x=[r for r in risk_order if r in risk_levels],
            y=[risk_levels.get(r, 0) for r in risk_order if r in risk_levels],
            marker_color=[risk_colors.get(r, "#999999") for r in risk_order if r in risk_levels],
            hovertemplate="<b>%{x}</b><br>Shipments: %{y}<extra></extra>"
        )])
        fig.update_layout(
            height=350,
            xaxis_title="Risk Level",
            yaxis_title="Number of Shipments",
            showlegend=False
        )
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Disruption Impact
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 🌊 Disruption Metrics")
        disruption_count = sum(1 for s in results["shipments"] if s.get("has_disruption", False))
        avg_delay = sum(d.get("delay_estimate", 0) for d in results["decisions"]) / len(results["decisions"])
        avg_prob = sum(d.get("disruption_prob", 0) for d in results["decisions"]) / len(results["decisions"])
        
        col_a, col_b, col_c = st.columns(3)
        col_a.metric("Disruptions Triggered", disruption_count)
        col_b.metric("Avg Delay Estimate", f"{avg_delay:.1f}h")
        col_c.metric("Avg Risk Probability", f"{avg_prob:.1f}%")
    
    with col2:
        st.markdown("#### 📈 Confidence Analysis")
        confidences = [d.get("confidence", 0) for d in results["decisions"]]
        
        fig = go.Figure(data=[go.Histogram(
            x=confidences,
            nbinsx=8,
            marker_color="#3366ff",
            hovertemplate="Confidence: %{x:.0f}%<br>Count: %{y}<extra></extra>"
        )])
        fig.update_layout(
            height=300,
            xaxis_title="Confidence Level (%)",
            yaxis_title="Number of Decisions",
            showlegend=False
        )
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Detailed Decisions Table
    st.markdown("### 📋 Detailed Decision Log")
    
    decision_df = pd.DataFrame([
        {
            "Shipment ID": d["shipment_id"],
            "Route": f"{d['origin']} → {d['destination']}",
            "Distance (mi)": d.get("distance", 0),
            "Decision": d["decision"],
            "Risk Level": d.get("risk_level", "N/A"),
            "Disruption Prob (%)": f"{d.get('disruption_prob', 0):.1f}",
            "Delay Est (h)": f"{d.get('delay_estimate', 0):.1f}",
            "Confidence (%)": f"{d.get('confidence', 0):.1f}"
        }
        for d in results["decisions"]
    ])
    
    # Color-code decision column
    def style_decision(val):
        if val == "REROUTE":
            return "background-color: #ffcccc"
        elif val == "MAINTAIN":
            return "background-color: #ccffcc"
        return ""
    
    styled_df = decision_df.copy()
    st.dataframe(
        styled_df,
        use_container_width=True,
        height=400,
        hide_index=True
    )
    
    st.markdown("---")
    
    # Agent Reasoning
    st.markdown("### 🤖 Agent Insights")
    
    tab1, tab2, tab3 = st.tabs(["🔍 Monitoring", "🎯 Prediction", "🚗 Optimization"])
    
    with tab1:
        st.info("""
        **Monitoring Agent** tracks real-time shipment status:
        - Calculates composite risk score from multiple factors
        - Detects anomalies (high distance, long delivery times, unusual routes)
        - Monitors disruption events directly impacting shipments
        - Alerts on critical status changes
        """)
        
        high_risk_shipments = [d for d in results["decisions"] if d.get("risk_level") == "HIGH"]
        if high_risk_shipments:
            st.write(f"**{len(high_risk_shipments)} High-Risk Shipments Detected:**")
            for ship in high_risk_shipments[:5]:
                st.write(f"- {ship['shipment_id']}: {ship['origin']} → {ship['destination']} ({ship.get('disruption_prob', 0):.1f}% disruption)")
    
    with tab2:
        st.info("""
        **Prediction Agent** forecasts disruptions using ML:
        - Random Forest classifier trained on historical patterns
        - Estimates disruption probability and delay hours
        - Analyzes distance, delivery time, and risk factors
        - Provides confidence scores for predictions
        """)
        
        high_prob = [d for d in results["decisions"] if d.get("disruption_prob", 0) > 75]
        if high_prob:
            st.write(f"**{len(high_prob)} Shipments with >75% Disruption Risk:**")
            for ship in high_prob[:5]:
                st.write(f"- {ship['shipment_id']}: {ship.get('disruption_prob', 0):.1f}% prob, {ship.get('delay_estimate', 0):.1f}h delay")
    
    with tab3:
        st.info("""
        **Optimization Agent** calculates route improvements:
        - Identifies alternative paths using graph algorithms
        - Quantifies savings: time, cost, and risk reduction
        - Compares current vs optimized routing
        - Recommends actions based on ROI analysis
        """)
        
        reroutes = [d for d in results["decisions"] if d["decision"] == "REROUTE"]
        if reroutes:
            st.write(f"**{len(reroutes)} Recommended Reroutes:**")
            for ship in reroutes[:5]:
                risk_red = ship.get("risk_reduction", 0)
                st.write(f"- {ship['shipment_id']}: {risk_red:.1f}% risk reduction")
    
    st.markdown("---")
    
    # Export Options
    st.markdown("### 💾 Export Data")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        csv = decision_df.to_csv(index=False)
        st.download_button(
            label="📥 Download CSV",
            data=csv,
            file_name=f"scop_decisions_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv"
        )
    
    with col2:
        json_data = json.dumps(results["decisions"], indent=2, default=str)
        st.download_button(
            label="📥 Download JSON",
            data=json_data,
            file_name=f"scop_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json"
        )
    
    with col3:
        st.write("✅ Data exported in CSV/JSON format")

else:
    st.info("""
    👋 **Welcome to SCOP MVP Dashboard**
    
    Click **"🚀 Run Simulation"** in the sidebar to:
    1. Generate realworld shipments
    2. Deploy 4 collaborative AI agents
    3. Make autonomous routing decisions
    4. Analyze supply chain optimization impact
    
    **What happens:**
    - **Monitoring Agent** detects anomalies & risks
    - **Prediction Agent** forecasts disruptions with ML
    - **Optimization Agent** finds better routes
    - **Decision Agent** makes final routing calls
    
    Customize simulation with sidebar controls ⚙️
    """)
