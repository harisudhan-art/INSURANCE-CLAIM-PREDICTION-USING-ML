import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import google.generativeai as genai

# -----------------------------
# 1. Page Configuration & Professional CSS
# -----------------------------
st.set_page_config(page_title="InsureML | AI Dashboard", layout="wide", page_icon="🛡️")

st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');
    html, body, [class*="css"] { font-family: 'Inter', sans-serif; background-color: #f8fafc; }

    .prediction-card {
        background: white; padding: 25px 40px; border-radius: 20px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.03); border: 1px solid #f1f5f9;
    }

    .input-label {
        font-size: 10px; font-weight: 700; color: #94a3b8;
        text-transform: uppercase; letter-spacing: 1px;
        margin-bottom: -5px; margin-top: 10px;
    }

    .stButton>button {
        background-color: #0f172a !important; color: white !important;
        border-radius: 12px !important; padding: 12px 30px !important;
        font-weight: 700 !important; border: none !important;
        float: right; margin-top: 20px;
    }
    
    .pillar { padding: 15px; border-radius: 12px; min-height: 120px; color: #1e293b; font-size: 14px; }
    .blue-p { background-color: #e0f2fe; border-top: 6px solid #0ea5e9; }
    .orange-p { background-color: #ffedd5; border-top: 6px solid #f97316; }
    .purple-p { background-color: #f3e8ff; border-top: 6px solid #a855f7; }
    .green-p { background-color: #dcfce7; border-top: 6px solid #22c55e; }
    </style>
    """, unsafe_allow_html=True)

# -----------------------------
# 2. Domain Data Configurations
# -----------------------------
DOMAIN_CONFIG = {
    "Health": {"fields": [{"label": "Age", "v": 30}, {"label": "BMI", "v": 25}, {"label": "Smoker", "type": "select", "opt": ["no", "yes"]}, {"label": "Children", "v": 0}]},
    "Auto": {"fields": [{"label": "Driver Age", "v": 28}, {"label": "Years Licensed", "v": 10}, {"label": "Vehicle Age", "v": 5}, {"label": "Annual Mileage", "v": 12000}]},
    "Home": {"fields": [{"label": "Home Age", "v": 15}, {"label": "Square Footage", "v": 2000}, {"label": "Risk Area", "type": "select", "opt": ["Low", "Medium", "High"]}, {"label": "Security System", "type": "select", "opt": ["Yes", "No"]}]},
    "Business": {"fields": [{"label": "Employees", "v": 10}, {"label": "Revenue", "v": 1000000}, {"label": "Industry", "type": "select", "opt": ["Retail", "Tech", "Mfg"]}, {"label": "Location Risk", "type": "select", "opt": ["Low", "High"]}]},
    "Life": {"fields": [{"label": "Age", "v": 35}, {"label": "Income", "v": 1200000}, {"label": "Medical History", "type": "select", "opt": ["None", "Critical"]}, {"label": "Tobacco", "type": "select", "opt": ["No", "Yes"]}]},
    "Disability": {"fields": [{"label": "Monthly Income", "v": 80000}, {"label": "Waiting Period", "v": 90}, {"label": "Occupation", "type": "select", "opt": ["Class 1", "Class 2"]}, {"label": "Duration", "type": "select", "opt": ["2 Yrs", "To Age 65"]}]}
}

# -----------------------------
# 3. App Tabs
# -----------------------------
tab_main, tab_academy = st.tabs(["🚀 AI Inference", "📖 ML Fundamentals"])

with tab_main:
    st.sidebar.title("🛡️ InsureML")
    domain = st.sidebar.selectbox("Insurance Domain", list(DOMAIN_CONFIG.keys()))
    module = st.sidebar.selectbox("Module", ["Premium Pricing", "Claim Prediction", "Risk Profiling"])
    api_key = st.sidebar.text_input("Gemini API Key", type="password")

    st.markdown(f"### 🧬 Smart {domain} {module}")

    with st.container():
        st.markdown('<div class="prediction-card">', unsafe_allow_html=True)
        user_inputs = {}
        fields = DOMAIN_CONFIG[domain]["fields"]
        
        # Grid layout for inputs
        for i in range(0, len(fields), 2):
            col1, col2 = st.columns(2)
            with col1:
                f = fields[i]
                st.markdown(f'<p class="input-label">{f["label"]}</p>', unsafe_allow_html=True)
                if "opt" in f: user_inputs[f["label"]] = st.selectbox("", f["opt"], key=f"f1{domain}{i}", label_visibility="collapsed")
                else: user_inputs[f["label"]] = st.number_input("", value=f["v"], key=f"f1{domain}{i}", label_visibility="collapsed")
            if i+1 < len(fields):
                with col2:
                    f2 = fields[i+1]
                    st.markdown(f'<p class="input-label">{f2["label"]}</p>', unsafe_allow_html=True)
                    if "opt" in f2: user_inputs[f2["label"]] = st.selectbox("", f2["opt"], key=f"f2{domain}{i}", label_visibility="collapsed")
                    else: user_inputs[f2["label"]] = st.number_input("", value=f2["v"], key=f"f2{domain}{i}", label_visibility="collapsed")
        
        if st.button("Run AI Prediction  >"):
            # Simulation Calculation
            base_price = 5000
            # Correctly handle Age across different domains
            age_val = user_inputs.get('Age', user_inputs.get('Driver Age', 30))
            age_impact = age_val * 150
            risk_val = 12000 if ("yes" in str(user_inputs).lower() or "high" in str(user_inputs).lower()) else 0
            total = base_price + age_impact + risk_val

            st.divider()
            col_res, col_graph = st.columns([1, 1.5])
            
            with col_res:
                st.markdown(f"<p style='color:#94a3b8; font-weight:700;'>ESTIMATED {module.upper()}</p>", unsafe_allow_html=True)
                st.header(f"₹ {total:,.2f}")
                
                # Risk Gauge
                fig_gauge = go.Figure(go.Indicator(
                    mode = "gauge+number", value = total,
                    gauge = {'axis': {'range': [None, 50000]}, 'bar': {'color': "#0f172a"},
                             'steps': [{'range': [0, 15000], 'color': "#dcfce7"},
                                       {'range': [15000, 35000], 'color': "#ffedd5"},
                                       {'range': [35000, 50000], 'color': "#fee2e2"}]}))
                fig_gauge.update_layout(height=250, margin=dict(t=30, b=0, l=10, r=10))
                st.plotly_chart(fig_gauge, use_container_width=True)

            with col_graph:
                st.markdown("<p style='color:#94a3b8; font-weight:700;'>PREDICTION WATERFALL (COST DRIVERS)</p>", unsafe_allow_html=True)
                # Waterfall Chart
                fig_wf = go.Figure(go.Waterfall(
                    orientation = "v",
                    measure = ["relative", "relative", "relative", "total"],
                    x = ["Base Rate", "Age Factor", "Risk/Habits", "Final Estimate"],
                    text = [f"+{base_price}", f"+{age_impact}", f"+{risk_val}", f"{total}"],
                    y = [base_price, age_impact, risk_val, 0],
                    connector = {"line":{"color":"#cbd5e1"}},
                    increasing = {"marker":{"color":"#ef4444"}},
                    totals = {"marker":{"color":"#0f172a"}}
                ))
                fig_wf.update_layout(height=350, margin=dict(t=20, b=20, l=0, r=0), template="plotly_white")
                st.plotly_chart(fig_wf, use_container_width=True)

            if api_key:
                try:
                    genai.configure(api_key=api_key)
                    model = genai.GenerativeModel('gemini-pro')
                    st.info(model.generate_content(f"Explain why {domain} {module} is ₹{total}.").text)
                except: st.error("AI Insight Error. Please check API Key.")

        st.markdown('</div>', unsafe_allow_html=True)

# -----------------------------
# 4. Academy Tab
# -----------------------------
with tab_academy:
    st.markdown("### 🎓 The 4 Pillars of ML Lifecycle")
    p1, p2, p3, p4 = st.columns(4)
    with p1: st.markdown("<div class='pillar blue-p'><b>🧹 Data Wrangling</b><br>Cleaning messy demographics and Indian Tier data.</div>", unsafe_allow_html=True)
    with p2: st.markdown("<div class='pillar orange-p'><b>⚙️ Feature Engineering</b><br>Creating markers like 'Risk Area' and 'Asset Age'.</div>", unsafe_allow_html=True)
    with p3: st.markdown("<div class='pillar purple-p'><b>🤖 Model Training</b><br>Teaching patterns from 10k+ historical claims.</div>", unsafe_allow_html=True)
    with p4: st.markdown("<div class='pillar green-p'><b>📈 Evaluation</b><br>Testing AI accuracy against live market history.</div>", unsafe_allow_html=True)

    st.divider()
    st.subheader("Global Feature Importance")
    importance = pd.DataFrame({'Feature': ['Smoking', 'Age', 'BMI', 'Zone', 'History'], 'Impact %': [45, 25, 15, 10, 5]})
    st.plotly_chart(px.bar(importance, x='Impact %', y='Feature', orientation='h', color_discrete_sequence=['#0f172a']), use_container_width=True)

st.divider()
st.caption("InsureML | High-Performance Predictive Engine | Build v5.0")
