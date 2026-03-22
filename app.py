"""
SCOP MVP - Enhanced Streamlit Dashboard
5 AI Agents | Real ML Metrics | Route Map | 7-Day Forecast | Dark Design
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from main import SCOPOrchestrator
import json
from datetime import datetime

# ─── Page Config ───────────────────────────────────────────────────────────
st.set_page_config(
    page_title="SCOP — Supply Chain AI Platform",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── Styling ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

    .main { background: #0d1117; color: #e6edf3; }

    /* KPI Cards */
    .kpi-card {
        background: linear-gradient(135deg, #1a2332 0%, #161b27 100%);
        border: 1px solid #30363d;
        border-radius: 12px;
        padding: 18px 20px;
        margin: 6px 0;
        transition: transform 0.2s;
    }
    .kpi-card:hover { transform: translateY(-2px); }

    .kpi-label { color: #8b949e; font-size: 12px; font-weight: 500; text-transform: uppercase; letter-spacing: 0.8px; margin-bottom: 4px; }
    .kpi-value { color: #58a6ff; font-size: 28px; font-weight: 700; line-height: 1.1; }
    .kpi-sub   { color: #8b949e; font-size: 12px; margin-top: 2px; }

    /* Risk badges */
    .badge-critical { background:#da3633; color:white; padding:3px 10px; border-radius:20px; font-size:11px; font-weight:600; }
    .badge-high     { background:#d1242f; color:white; padding:3px 10px; border-radius:20px; font-size:11px; font-weight:600; }
    .badge-medium   { background:#d4a017; color:white; padding:3px 10px; border-radius:20px; font-size:11px; font-weight:600; }
    .badge-low      { background:#238636; color:white; padding:3px 10px; border-radius:20px; font-size:11px; font-weight:600; }
    .badge-reroute  { background:#1f6feb; color:white; padding:3px 10px; border-radius:20px; font-size:11px; font-weight:600; }
    .badge-maintain { background:#238636; color:white; padding:3px 10px; border-radius:20px; font-size:11px; font-weight:600; }

    /* Section headers */
    .section-header {
        color: #e6edf3;
        font-size: 16px;
        font-weight: 600;
        border-left: 3px solid #58a6ff;
        padding-left: 12px;
        margin: 18px 0 12px;
    }

    /* Metric box */
    .metric-box {
        background: #1a2332;
        border-radius: 10px;
        padding: 14px;
        border: 1px solid #30363d;
        text-align: center;
    }
    .metric-box .mb-val { font-size: 22px; font-weight: 700; color: #58a6ff; }
    .metric-box .mb-lbl { font-size: 11px; color: #8b949e; margin-top: 2px; }

    /* Sidebar */
    [data-testid="stSidebar"] { background: #161b27; border-right: 1px solid #30363d; }
    [data-testid="stSidebar"] .block-container { padding: 20px 16px; }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] { background: #161b27; border-radius: 8px; }
    .stTabs [data-baseweb="tab"] { color: #8b949e; font-weight: 500; }
    .stTabs [aria-selected="true"] { color: #58a6ff; border-bottom: 2px solid #58a6ff; }

    /* Forecast card */
    .fc-card {
        background: #1a2332;
        border: 1px solid #30363d;
        border-radius: 8px;
        padding: 10px 12px;
        margin: 4px 0;
    }
    .fc-high   { border-left: 3px solid #da3633; }
    .fc-medium { border-left: 3px solid #d4a017; }
    .fc-low    { border-left: 3px solid #238636; }

    div[data-testid="stMetric"] label { color: #8b949e !important; font-size:12px !important; }
    div[data-testid="stMetric"] [data-testid="stMetricValue"] { color: #58a6ff !important; }

    .stDataFrame { border-radius: 8px; }
    .stButton > button {
        background: linear-gradient(135deg, #1f6feb, #388bfd);
        color: white; border: none; border-radius: 8px;
        font-weight: 600; transition: all 0.2s;
    }
    .stButton > button:hover { opacity: 0.9; transform: translateY(-1px); }
    hr { border-color: #30363d !important; }
</style>
""", unsafe_allow_html=True)

# ─── Sidebar ───────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ⚡ SCOP Control Panel")
    st.markdown("---")
    run_sim = st.button("🚀 Run Simulation", use_container_width=True)

    st.markdown("**Simulation Parameters**")
    num_shipments    = st.slider("Shipments",        5, 60, 15, 5)
    disruption_rate  = st.slider("Disruption Rate (%)", 10, 100, 35, 5)

    st.markdown("---")
    st.markdown("""
    **5 Collaborative AI Agents**
    - 🔍 Monitoring (Isolation Forest)
    - 🎯 Prediction (Gradient Boosting)
    - 🚗 Optimization (Graph Routing)
    - 🤖 Decision (Rule + ML Fusion)
    - 📅 Forecasting (Time Series)
    """)
    st.markdown("---")
    st.caption("SCOP MVP v2.0 | Sachin Singh | 2026")

# ─── State ─────────────────────────────────────────────────────────────────
for key, val in [("results", None), ("ran", False)]:
    if key not in st.session_state:
        st.session_state[key] = val

# ─── Header ────────────────────────────────────────────────────────────────
c1, c2 = st.columns([0.75, 0.25])
with c1:
    st.markdown("# ⚡ SCOP — Supply Chain AI Platform")
    st.markdown("🤝 **5 AI Agents** · Gradient Boosting ML · 20-City Network · Real-time Routing")
with c2:
    if st.session_state["results"]:
        st.metric("Last Run", datetime.now().strftime("%H:%M:%S"))
st.markdown("---")

# ─── Run Simulation ────────────────────────────────────────────────────────
if run_sim:
    with st.spinner("⚙️ Training ML model & running 5-agent pipeline..."):
        try:
            orch = SCOPOrchestrator(
                disruption_probability=disruption_rate / 100,
                num_shipments=num_shipments
            )
            orch.setup_simulation()
            orch.run_simulation()

            st.session_state["results"] = {
                "decisions": orch.decisions,
                "summary": orch.get_summary(),
                "shipments": orch.shipments.to_dict("records"),
                "optimizations": orch.optimizations,
                "forecast": orch.get_forecast(),
                "ml_metrics": orch.get_ml_metrics(),
                "feature_importance": orch.get_feature_importance(),
            }
            st.session_state["ran"] = True
            st.success("✅ Simulation complete!")
            st.rerun()
        except Exception as e:
            st.error(f"❌ Error: {e}")
            import traceback
            st.code(traceback.format_exc())

# ─── Results ───────────────────────────────────────────────────────────────
if st.session_state["results"]:
    R = st.session_state["results"]
    decisions = R["decisions"]
    summary   = R["summary"]
    shipments = R["shipments"]
    forecast  = R["forecast"]
    ml_m      = R["ml_metrics"]
    feat_imp  = R["feature_importance"]

    total = len(shipments)
    reroute_n = sum(1 for d in decisions if d["decision"] == "REROUTE")
    maintain_n = sum(1 for d in decisions if d["decision"] == "MAINTAIN")
    consider_n = sum(1 for d in decisions if d["decision"] == "CONSIDER")
    high_risk_n = sum(1 for d in decisions if d.get("risk_level", "") in ["HIGH", "CRITICAL"])
    avg_conf  = sum(d.get("confidence", 0) for d in decisions) / max(len(decisions), 1)
    avg_delay = sum(d.get("delay_estimate", 0) for d in decisions) / max(len(decisions), 1)

    # ── KPIs ──────────────────────────────────────────────────────────────
    st.markdown('<div class="section-header">📊 Key Performance Indicators</div>', unsafe_allow_html=True)
    k1, k2, k3, k4, k5, k6 = st.columns(6)
    kpis = [
        (k1, "Total Shipments", total, ""),
        (k2, "Rerouted", reroute_n, f"{reroute_n/max(total,1)*100:.1f}% of total"),
        (k3, "Maintained", maintain_n, f"{maintain_n/max(total,1)*100:.1f}% of total"),
        (k4, "High Risk", high_risk_n, f"{high_risk_n/max(total,1)*100:.1f}% of total"),
        (k5, "Avg Confidence", f"{avg_conf:.1f}%", "model certainty"),
        (k6, "Avg Delay Est.", f"{avg_delay:.1f}h", "expected delay"),
    ]
    for col, label, val, sub in kpis:
        with col:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">{label}</div>
                <div class="kpi-value">{val}</div>
                <div class="kpi-sub">{sub}</div>
            </div>""", unsafe_allow_html=True)

    st.markdown("---")

    # ─────────────────────────────────────────────────────────────────────
    # TABS
    # ─────────────────────────────────────────────────────────────────────
    tab_main, tab_ml, tab_map, tab_forecast, tab_log = st.tabs([
        "📈 Overview",
        "🧠 ML Performance",
        "🗺️ Route Map",
        "📅 7-Day Forecast",
        "📋 Decision Log"
    ])

    # ══════════════════════════════════════════════════════════════════════
    # TAB 1: OVERVIEW
    # ══════════════════════════════════════════════════════════════════════
    with tab_main:
        c1, c2 = st.columns(2)

        # Decision pie
        with c1:
            st.markdown('<div class="section-header">🎯 Decision Breakdown</div>', unsafe_allow_html=True)
            dec_counts = {}
            for d in decisions:
                dec_counts[d["decision"]] = dec_counts.get(d["decision"], 0) + 1
            fig = go.Figure(go.Pie(
                labels=list(dec_counts.keys()),
                values=list(dec_counts.values()),
                marker=dict(colors=["#1f6feb", "#238636", "#d4a017"]),
                hole=0.45,
                hovertemplate="<b>%{label}</b><br>Count: %{value}<br>%{percent}<extra></extra>"
            ))
            fig.update_layout(
                height=320, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#e6edf3"), showlegend=True,
                legend=dict(bgcolor="rgba(0,0,0,0)")
            )
            st.plotly_chart(fig, use_container_width=True)

        # Risk bar
        with c2:
            st.markdown('<div class="section-header">⚠️ Risk Level Distribution</div>', unsafe_allow_html=True)
            risk_counts = {}
            for d in decisions:
                r = d.get("risk_level", "UNKNOWN")
                risk_counts[r] = risk_counts.get(r, 0) + 1
            order  = ["LOW", "MEDIUM", "HIGH", "CRITICAL"]
            colors = {"LOW": "#238636", "MEDIUM": "#d4a017", "HIGH": "#d1242f", "CRITICAL": "#da3633"}
            fig = go.Figure(go.Bar(
                x=[r for r in order if r in risk_counts],
                y=[risk_counts.get(r, 0) for r in order if r in risk_counts],
                marker_color=[colors.get(r, "#8b949e") for r in order if r in risk_counts],
                hovertemplate="<b>%{x}</b><br>Shipments: %{y}<extra></extra>"
            ))
            fig.update_layout(
                height=320, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#e6edf3"), showlegend=False,
                xaxis=dict(gridcolor="#30363d"), yaxis=dict(gridcolor="#30363d"),
                xaxis_title="Risk Level", yaxis_title="Shipments"
            )
            st.plotly_chart(fig, use_container_width=True)

        c3, c4 = st.columns(2)

        # Confidence histogram
        with c3:
            st.markdown('<div class="section-header">📈 Confidence Distribution</div>', unsafe_allow_html=True)
            confs = [d.get("confidence", 0) for d in decisions]
            fig = go.Figure(go.Histogram(
                x=confs, nbinsx=10,
                marker_color="#388bfd",
                hovertemplate="Confidence: %{x:.0f}%<br>Count: %{y}<extra></extra>"
            ))
            fig.update_layout(
                height=280, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#e6edf3"), showlegend=False,
                xaxis=dict(gridcolor="#30363d", title="Confidence (%)"),
                yaxis=dict(gridcolor="#30363d", title="Count")
            )
            st.plotly_chart(fig, use_container_width=True)

        # Carrier breakdown
        with c4:
            st.markdown('<div class="section-header">🚛 Carrier Type Breakdown</div>', unsafe_allow_html=True)
            ct_counts = {}
            for d in decisions:
                ct = d.get("carrier_type", "road")
                ct_counts[ct] = ct_counts.get(ct, 0) + 1
            fig = go.Figure(go.Pie(
                labels=[c.upper() for c in ct_counts.keys()],
                values=list(ct_counts.values()),
                marker=dict(colors=["#58a6ff", "#3fb950", "#d29922", "#f78166"]),
                hole=0.4,
                hovertemplate="<b>%{label}</b><br>%{value} shipments<extra></extra>"
            ))
            fig.update_layout(
                height=280, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#e6edf3"), showlegend=True,
                legend=dict(bgcolor="rgba(0,0,0,0)")
            )
            st.plotly_chart(fig, use_container_width=True)

        # Disruption prob scatter
        st.markdown('<div class="section-header">🔮 Disruption Probability vs Delay Estimate</div>', unsafe_allow_html=True)
        scatter_df = pd.DataFrame([{
            "Shipment": d["shipment_id"],
            "Disruption Prob (%)": d.get("disruption_prob", 0),
            "Delay Estimate (h)": d.get("delay_estimate", 0),
            "Decision": d["decision"],
            "Risk Level": d.get("risk_level", "LOW"),
            "Route": f"{d.get('origin','')} → {d.get('destination','')}",
        } for d in decisions])

        color_map = {"REROUTE": "#1f6feb", "MAINTAIN": "#238636", "CONSIDER": "#d4a017"}
        fig = px.scatter(
            scatter_df, x="Disruption Prob (%)", y="Delay Estimate (h)",
            color="Decision", hover_name="Shipment",
            color_discrete_map=color_map,
            hover_data=["Route", "Risk Level"],
            size_max=12
        )
        fig.update_layout(
            height=340, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#e6edf3"),
            xaxis=dict(gridcolor="#30363d"), yaxis=dict(gridcolor="#30363d"),
            legend=dict(bgcolor="rgba(0,0,0,0)")
        )
        st.plotly_chart(fig, use_container_width=True)

    # ══════════════════════════════════════════════════════════════════════
    # TAB 2: ML PERFORMANCE
    # ══════════════════════════════════════════════════════════════════════
    with tab_ml:
        st.markdown('<div class="section-header">🧠 Model Selection & Performance</div>', unsafe_allow_html=True)

        if ml_m:
            m1, m2, m3, m4, m5 = st.columns(5)
            for col, label, key, fmt in [
                (m1, "Model", "model_name", "{}"),
                (m2, "Accuracy", "test_accuracy", "{:.1%}"),
                (m3, "Precision", "test_precision", "{:.1%}"),
                (m4, "Recall", "test_recall", "{:.1%}"),
                (m5, "F1 Score", "test_f1", "{:.1%}"),
            ]:
                with col:
                    raw_val = ml_m.get(key, 0)
                    display = fmt.format(raw_val)
                    st.markdown(f"""<div class="metric-box">
                        <div class="mb-val">{display}</div>
                        <div class="mb-lbl">{label}</div>
                    </div>""", unsafe_allow_html=True)

            st.markdown(f"""
            > 📌 **Auto-selected**: `{ml_m.get('model_name','GradientBoosting')}`
              via 5-fold cross-validation from 3 candidates
              (GradientBoosting, RandomForest, LogisticRegression).
              Trained on **{ml_m.get('training_samples', '—')}** samples.
            """)
        else:
            st.info("Run a simulation to view ML metrics.")

        st.markdown("---")

        # Feature Importance
        if feat_imp:
            st.markdown('<div class="section-header">📊 Feature Importance</div>', unsafe_allow_html=True)
            fi_df = pd.DataFrame(list(feat_imp.items()), columns=["Feature", "Importance"])
            fi_df = fi_df.sort_values("Importance", ascending=True)

            FEATURE_LABELS = {
                "distance_miles": "Distance (miles)",
                "planned_delivery_hours": "Planned Delivery Hours",
                "cargo_weight_kg": "Cargo Weight (kg)",
                "carrier_risk": "Carrier Risk Factor",
                "weather_risk": "Weather Risk",
                "is_high_season": "High Season Flag",
                "risk_score": "Composite Risk Score",
                "distance_bucket": "Distance Bucket",
                "delivery_time_bucket": "Delivery Time Bucket",
                "log_weight": "Log Cargo Weight",
            }
            fi_df["Feature"] = fi_df["Feature"].map(lambda x: FEATURE_LABELS.get(x, x))

            fig = go.Figure(go.Bar(
                x=fi_df["Importance"], y=fi_df["Feature"],
                orientation="h",
                marker=dict(
                    color=fi_df["Importance"],
                    colorscale=[[0, "#161b27"], [0.5, "#1f6feb"], [1, "#388bfd"]],
                    showscale=False,
                    line=dict(color="#30363d", width=0.5)
                ),
                hovertemplate="<b>%{y}</b><br>Importance: %{x:.4f}<extra></extra>"
            ))
            fig.update_layout(
                height=380, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#e6edf3"),
                xaxis=dict(gridcolor="#30363d", title="Importance"),
                yaxis=dict(gridcolor="rgba(0,0,0,0)")
            )
            st.plotly_chart(fig, use_container_width=True)

            st.caption("Feature importance from the selected ML model (higher = more influential for predicting disruptions).")

        st.markdown("---")
        st.markdown('<div class="section-header">🧩 Model Architecture</div>', unsafe_allow_html=True)
        st.markdown("""
        | Component | Details |
        |---|---|
        | **Candidate Models** | GradientBoosting · RandomForest · LogisticRegression |
        | **Selection Method** | 5-fold Stratified Cross-Validation (F1-weighted) |
        | **Features** | 10 engineered features (distance, weight, carrier, weather, season…) |
        | **Preprocessing** | StandardScaler pipeline |
        | **Unsupervised** | Isolation Forest anomaly detection (MonitoringAgent) |
        | **Data Source** | DataCo SMART / USAID / Synthetic (500 samples) |
        | **Persistence** | Saved to `data/models/prediction_model.joblib` |
        """)

    # ══════════════════════════════════════════════════════════════════════
    # TAB 3: ROUTE MAP
    # ══════════════════════════════════════════════════════════════════════
    with tab_map:
        st.markdown('<div class="section-header">🗺️ Shipment Route Map (20-City US Network)</div>', unsafe_allow_html=True)

        CITY_COORDS = {
            'NewYork': (40.71, -74.01), 'Boston': (42.36, -71.06),
            'Philadelphia': (39.95, -75.17), 'Washington': (38.91, -77.04),
            'Atlanta': (33.75, -84.39), 'Miami': (25.76, -80.19),
            'Charlotte': (35.23, -80.84), 'Nashville': (36.17, -86.78),
            'Chicago': (41.88, -87.63), 'Detroit': (42.33, -83.05),
            'Columbus': (39.96, -82.99), 'Minneapolis': (44.98, -93.27),
            'Houston': (29.76, -95.37), 'Dallas': (32.78, -96.80),
            'Phoenix': (33.45, -112.07), 'Denver': (39.74, -104.99),
            'SaltLake': (40.76, -111.89), 'LosAngeles': (34.05, -118.24),
            'SanFrancisco': (37.77, -122.42), 'Seattle': (47.61, -122.33),
        }

        RISK_COLOR = {"LOW": "#238636", "MEDIUM": "#d4a017", "HIGH": "#d1242f", "CRITICAL": "#da3633"}

        fig = go.Figure()

        # Draw shipment arcs
        for d in decisions:
            origin = d.get("origin", "")
            dest   = d.get("destination", "")
            if origin not in CITY_COORDS or dest not in CITY_COORDS:
                continue
            oc = CITY_COORDS[origin]
            dc = CITY_COORDS[dest]
            color = RISK_COLOR.get(d.get("risk_level", "LOW"), "#238636")
            lw = 2.5 if d["decision"] == "REROUTE" else 1.2

            fig.add_trace(go.Scattergeo(
                lon=[oc[1], dc[1]],
                lat=[oc[0], dc[0]],
                mode="lines",
                line=dict(width=lw, color=color),
                opacity=0.75,
                hoverinfo="text",
                text=f"{d['shipment_id']}: {origin}→{dest}<br>Decision: {d['decision']}<br>Risk: {d.get('risk_level','?')}",
                showlegend=False
            ))

        # City markers
        city_lats = [v[0] for v in CITY_COORDS.values()]
        city_lons = [v[1] for v in CITY_COORDS.values()]
        city_names = list(CITY_COORDS.keys())

        fig.add_trace(go.Scattergeo(
            lat=city_lats, lon=city_lons,
            mode="markers+text",
            marker=dict(size=7, color="#58a6ff", symbol="circle",
                        line=dict(width=1.5, color="#e6edf3")),
            text=city_names,
            textposition="top center",
            textfont=dict(size=9, color="#e6edf3"),
            hovertemplate="<b>%{text}</b><extra></extra>",
            showlegend=False
        ))

        fig.update_geos(
            scope="usa", bgcolor="rgba(0,0,0,0)",
            landcolor="#1a2332", lakecolor="#0d1117",
            coastlinecolor="#30363d", countrycolor="#30363d",
            showland=True, showlakes=True
        )
        fig.update_layout(
            height=480, paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#e6edf3"),
            margin=dict(l=0, r=0, t=10, b=0)
        )
        st.plotly_chart(fig, use_container_width=True)

        # Legend
        lc1, lc2, lc3, lc4 = st.columns(4)
        for col, label, clr in [(lc1, "LOW Risk", "#238636"), (lc2, "MEDIUM Risk", "#d4a017"),
                                  (lc3, "HIGH Risk", "#d1242f"), (lc4, "CRITICAL", "#da3633")]:
            with col:
                st.markdown(f"<span style='color:{clr};font-weight:600;'>●</span> {label}", unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════
    # TAB 4: 7-DAY FORECAST
    # ══════════════════════════════════════════════════════════════════════
    with tab_forecast:
        if forecast:
            st.markdown('<div class="section-header">📅 7-Day Supply Chain Outlook</div>', unsafe_allow_html=True)
            st.info(f"🔮 {forecast['summary']}")

            fc_data = forecast["forecast"]

            # Volume + disruption line chart
            dates     = [d["date"] for d in fc_data]
            volumes   = [d["predicted_volume"] for d in fc_data]
            rates     = [d["disruption_rate"] for d in fc_data]
            risk_lvls = [d["risk_level"] for d in fc_data]

            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=dates, y=volumes, name="Predicted Volume",
                marker_color="#1f6feb", opacity=0.7,
                hovertemplate="<b>%{x}</b><br>Volume: %{y}<extra></extra>",
                yaxis="y1"
            ))
            fig.add_trace(go.Scatter(
                x=dates, y=rates, name="Disruption Rate (%)",
                mode="lines+markers",
                line=dict(color="#d29922", width=2.5),
                marker=dict(size=8, symbol="circle"),
                hovertemplate="<b>%{x}</b><br>Disruption: %{y:.1f}%<extra></extra>",
                yaxis="y2"
            ))
            fig.update_layout(
                height=320, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#e6edf3"),
                xaxis=dict(gridcolor="#30363d"),
                yaxis =dict(title="Shipment Volume", gridcolor="#30363d", side="left"),
                yaxis2=dict(title="Disruption Rate (%)", overlaying="y", side="right",
                            gridcolor="rgba(0,0,0,0)"),
                legend=dict(bgcolor="rgba(0,0,0,0)", orientation="h", y=1.05)
            )
            st.plotly_chart(fig, use_container_width=True)

            # Per-day cards
            st.markdown("**Daily Breakdown:**")
            cols = st.columns(7)
            for col, day in zip(cols, fc_data):
                risk_cls = day["risk_level"].lower()
                emoji = {"LOW": "✅", "MEDIUM": "⚠️", "HIGH": "🔴"}.get(day["risk_level"], "❓")
                with col:
                    st.markdown(f"""
                    <div class="fc-card fc-{risk_cls}">
                        <div style="font-size:11px;color:#8b949e;">{day['day_name'][:3]}</div>
                        <div style="font-size:12px;font-weight:600;color:#e6edf3;">{day['date'][5:]}</div>
                        <div style="font-size:18px;font-weight:700;color:#58a6ff;">{day['predicted_volume']}</div>
                        <div style="font-size:10px;color:#8b949e;">ships</div>
                        <div style="font-size:12px;margin-top:4px;">{emoji} {day['disruption_rate']}%</div>
                    </div>""", unsafe_allow_html=True)

            # High risk days callout
            if forecast.get("high_risk_days"):
                st.warning(f"🚨 **High-risk days:** {', '.join(forecast['high_risk_days'])}")
        else:
            st.info("Run a simulation to view the 7-day forecast.")

    # ══════════════════════════════════════════════════════════════════════
    # TAB 5: DECISION LOG
    # ══════════════════════════════════════════════════════════════════════
    with tab_log:
        st.markdown('<div class="section-header">📋 Detailed Decision Log</div>', unsafe_allow_html=True)

        log_df = pd.DataFrame([{
            "Shipment": d["shipment_id"],
            "Route": f"{d.get('origin','')} → {d.get('destination','')}",
            "Carrier": d.get("carrier_type", "?").upper(),
            "Dist (mi)": round(d.get("distance", 0), 0),
            "Decision": d["decision"],
            "Risk": d.get("risk_level", "?"),
            "Disrupt %": f"{d.get('disruption_prob', 0):.1f}%",
            "Delay (h)": f"{d.get('delay_estimate', 0):.1f}",
            "Confidence": f"{d.get('confidence', 0):.1f}%",
            "Anomaly Score": f"{d.get('anomaly_score', 0):.2f}",
            "Risk ↓": f"{d.get('risk_reduction', 0):.1f}%",
        } for d in decisions])

        st.dataframe(log_df, use_container_width=True, height=500, hide_index=True)

        st.markdown("---")
        st.markdown("### 💾 Export Data")
        ex1, ex2 = st.columns(2)
        with ex1:
            st.download_button(
                "📥 Download CSV",
                log_df.to_csv(index=False),
                f"scop_decisions_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                "text/csv"
            )
        with ex2:
            st.download_button(
                "📥 Download JSON",
                json.dumps(decisions, indent=2, default=str),
                f"scop_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                "application/json"
            )

# ─── Welcome screen ────────────────────────────────────────────────────────
else:
    st.markdown("""
    <div style="text-align:center; padding: 40px 20px;">
        <div style="font-size:64px;">⚡</div>
        <h2 style="color:#58a6ff; margin-bottom:8px;">Welcome to SCOP v2.0</h2>
        <p style="color:#8b949e; font-size:16px;">Smart Supply Chain Optimization Platform</p>
    </div>
    """, unsafe_allow_html=True)

    f1, f2, f3, f4, f5 = st.columns(5)
    for col, icon, title, desc in [
        (f1, "🔍", "Monitoring", "Isolation Forest anomaly detection"),
        (f2, "🎯", "Prediction", "Gradient Boosting ML (CV-selected)"),
        (f3, "🚗", "Optimization", "Graph-based route optimization"),
        (f4, "🤖", "Decision", "Rule + ML fusion decisions"),
        (f5, "📅", "Forecasting", "7-day demand & disruption outlook"),
    ]:
        with col:
            st.markdown(f"""
            <div class="kpi-card" style="text-align:center;">
                <div style="font-size:28px;">{icon}</div>
                <div style="color:#e6edf3;font-weight:600;margin-top:8px;">{title}</div>
                <div style="color:#8b949e;font-size:12px;margin-top:4px;">{desc}</div>
            </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("""
    <div style="text-align:center;">
        <p style="color:#8b949e;">👈 Click <strong style="color:#58a6ff;">🚀 Run Simulation</strong> in the sidebar to start</p>
    </div>
    """, unsafe_allow_html=True)
