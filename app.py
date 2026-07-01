import os
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px

# Import custom modules
import document_processor as doc_proc
import risk_model as r_model
import generate_samples as gen_samples

# Set page config
st.set_page_config(
    page_title="Intelligent Loan Risk Analyzer",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Premium Custom CSS injection
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap');
    
    /* Font overrides */
    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif;
    }
    
    /* Elegant Title Gradient */
    .title-banner {
        background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 50%, #311042 100%);
        border: 1px solid rgba(99, 102, 241, 0.2);
        padding: 30px;
        border-radius: 20px;
        text-align: center;
        margin-bottom: 30px;
        box-shadow: 0 20px 40px rgba(0, 0, 0, 0.35);
        position: relative;
        overflow: hidden;
    }
    
    .title-banner::before {
        content: '';
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: radial-gradient(circle, rgba(99, 102, 241, 0.1) 0%, transparent 70%);
        pointer-events: none;
    }

    .title-text {
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(90deg, #38bdf8, #818cf8, #c084fc);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 8px;
        letter-spacing: -0.025em;
    }
    
    .subtitle-text {
        color: #94a3b8;
        font-size: 1.1rem;
        font-weight: 300;
    }
    
    /* Premium Glass Cards */
    .card-container {
        background: rgba(15, 23, 42, 0.6);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 24px;
        margin-bottom: 20px;
        box-shadow: 0 12px 24px rgba(0, 0, 0, 0.2);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }
    
    .card-container:hover {
        transform: translateY(-4px);
        border-color: rgba(99, 102, 241, 0.3);
        box-shadow: 0 16px 32px rgba(99, 102, 241, 0.1);
    }
    
    .card-title {
        font-size: 1.25rem;
        font-weight: 600;
        color: #f1f5f9;
        margin-bottom: 15px;
        border-left: 4px solid #6366f1;
        padding-left: 10px;
    }
    
    /* Underwriting Scorecards */
    .scorecard-banner {
        padding: 24px;
        border-radius: 16px;
        text-align: center;
        box-shadow: 0 10px 25px rgba(0,0,0,0.15);
        color: white;
        margin-bottom: 25px;
        transition: transform 0.3s ease;
    }
    
    .scorecard-banner:hover {
        transform: scale(1.02);
    }
    
    .status-badge {
        font-size: 2.2rem;
        font-weight: 700;
        letter-spacing: 0.05em;
        margin-bottom: 5px;
        text-transform: uppercase;
    }
    
    .status-desc {
        font-size: 1.05rem;
        opacity: 0.9;
        font-weight: 300;
    }
    
    /* Metrics numbers styling */
    .metric-val {
        font-size: 2.0rem;
        font-weight: 700;
        color: #ffffff;
    }
    
    .metric-lbl {
        font-size: 0.85rem;
        color: #94a3b8;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    
    .metric-src {
        font-size: 0.75rem;
        color: #38bdf8;
        margin-top: 5px;
        font-style: italic;
    }
</style>
""", unsafe_allow_html=True)

# App Title Banner
st.markdown("""
<div class="title-banner">
    <div class="title-text">🛡️ Intelligent Loan Application Risk Analyzer</div>
    <div class="subtitle-text">Document AI, Credit Analytics, and ML-Powered Default Risk Prediction</div>
</div>
""", unsafe_allow_html=True)

# ----------------- SIDEBAR -----------------
st.sidebar.markdown("### ⚙️ System Controls")

# Initialize models
@st.cache_resource
def load_ml_model():
    return r_model.get_risk_model()

try:
    risk_classifier = load_ml_model()
    st.sidebar.success("✅ Risk Model Loaded Successfully")
except Exception as e:
    st.sidebar.error(f"❌ Error Loading Risk Model: {e}")

# Sample File Generator
st.sidebar.markdown("---")
st.sidebar.markdown("### 📂 Sample Test Files")
st.sidebar.write("No test documents? Click below to generate realistic mock documents in the workspace.")

if st.sidebar.button("✨ Generate Sample Documents", use_container_width=True):
    try:
        sample_path = "sample_docs"
        gen_samples.generate_all_samples(sample_path)
        st.sidebar.success(f"Generated samples in `{sample_path}/` directory!")
        st.sidebar.info("You can find `.txt` & `.png` files representing applications, paystubs, and bank statements.")
    except Exception as e:
        st.sidebar.error(f"Error generating samples: {e}")

# Document Uploader
st.sidebar.markdown("---")
st.sidebar.markdown("### 📤 Upload Documents")
uploaded_files = st.sidebar.file_uploader(
    "Upload application forms, paystubs, or bank statements:",
    type=["pdf", "png", "jpg", "jpeg", "txt"],
    accept_multiple_files=True
)

st.sidebar.markdown("""
<div style='margin-top: 30px; font-size: 0.8rem; color: #64748b;'>
    <strong>Supported Buckets:</strong><br>
    - Application Forms (Requested Amount)<br>
    - Paystubs (Monthly Income)<br>
    - Bank Statements (Existing Debt)
</div>
""", unsafe_allow_html=True)

# ----------------- PIPELINE WORKFLOW -----------------
processed_documents = []

if uploaded_files:
    st.markdown("### ⚡ Document Processing & OCR Zone")
    
    # Save files to a temporary directory in workspace to process them
    temp_dir = os.path.join("temp_uploads")
    os.makedirs(temp_dir, exist_ok=True)
    
    cols = st.columns(min(len(uploaded_files), 3))
    
    for idx, uploaded_file in enumerate(uploaded_files):
        # Determine target column
        col = cols[idx % 3]
        
        # Save file
        file_path = os.path.join(temp_dir, uploaded_file.name)
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
            
        with col:
            with st.spinner(f"Analyzing {uploaded_file.name}..."):
                try:
                    # Run processor pipeline
                    result = doc_proc.process_document(file_path, uploaded_file.name)
                    processed_documents.append(result)
                    
                    # Style document cards
                    type_colors = {
                        "application_form": "#38bdf8",
                        "paystub": "#34d399",
                        "bank_statement": "#fb7185",
                        "unknown": "#94a3b8"
                    }
                    type_labels = {
                        "application_form": "Application Form",
                        "paystub": "Paystub Document",
                        "bank_statement": "Bank Statement",
                        "unknown": "Unclassified"
                    }
                    
                    doc_color = type_colors.get(result["type"], "#94a3b8")
                    doc_label = type_labels.get(result["type"], "Unclassified")
                    
                    # Format value
                    val = result["extracted_value"]
                    val_str = f"${val:,.2f}" if val is not None else "Not Found"
                    
                    st.markdown(f"""
                    <div class="card-container" style="border-top: 4px solid {doc_color};">
                        <div style="font-weight: 600; color: #f1f5f9; font-size: 1.0rem; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;">
                            📄 {result['filename']}
                        </div>
                        <div style="margin-top: 8px;">
                            <span style="background-color: {doc_color}22; color: {doc_color}; padding: 3px 8px; border-radius: 6px; font-size: 0.8rem; font-weight: 600;">
                                {doc_label}
                            </span>
                        </div>
                        <div style="margin-top: 15px;">
                            <div style="font-size: 0.75rem; color: #94a3b8; text-transform: uppercase;">Extracted Figure</div>
                            <div style="font-size: 1.5rem; font-weight: 700; color: #ffffff;">{val_str}</div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Expandable preview of OCR text
                    with st.expander("🔍 View OCR Text Preview", expanded=False):
                        st.code(result["raw_text_preview"], language="text")
                        
                except Exception as e:
                    st.error(f"Error processing {uploaded_file.name}: {e}")
                    
        # Cleanup temporary file
        try:
            os.remove(file_path)
        except Exception:
            pass
            
    # Cleanup temp directory
    try:
        os.rmdir(temp_dir)
    except Exception:
        pass
else:
    # Banner showing defaults are active
    st.info("💡 No documents uploaded. Showing the risk score simulator with safe baseline configuration defaults. Upload documents in the sidebar to run the live OCR extractor.")

# ----------------- DATA CONSOLIDATION -----------------
financial_profile = doc_proc.consolidate_metrics(processed_documents)

# Render Consolidated Profile Card
st.markdown("---")
st.markdown("### 📊 Financial Risk Scorecard & Metrics")

col_scorecard, col_details = st.columns([1, 2])

# Perform risk prediction
risk_result = r_model.predict_risk(
    financial_profile["requested_loan_amount"],
    financial_profile["monthly_gross_income"],
    financial_profile["existing_monthly_debt"]
)

# Colors matching risk response
scorecard_styles = {
    "Green": {
        "bg": "linear-gradient(135deg, #064e3b 0%, #065f46 100%)",
        "border": "#059669",
        "shadow": "rgba(16, 185, 129, 0.25)"
    },
    "Yellow": {
        "bg": "linear-gradient(135deg, #78350f 0%, #854d0e 100%)",
        "border": "#d97706",
        "shadow": "rgba(245, 158, 11, 0.25)"
    },
    "Red": {
        "bg": "linear-gradient(135deg, #7f1d1d 0%, #991b1b 100%)",
        "border": "#dc2626",
        "shadow": "rgba(239, 68, 68, 0.25)"
    }
}
style = scorecard_styles.get(risk_result["color"], scorecard_styles["Green"])

with col_scorecard:
    # Visual Underwriting Decision Card
    st.markdown(f"""
    <div class="scorecard-banner" style="background: {style['bg']}; border: 1px solid {style['border']}; box-shadow: 0 15px 35px {style['shadow']};">
        <div style="font-size: 0.85rem; text-transform: uppercase; letter-spacing: 0.1em; opacity: 0.85;">Underwriting Decision</div>
        <div class="status-badge">{risk_result['status']}</div>
        <div class="status-desc">Classification: <strong>{risk_result['risk_level']} Risk</strong></div>
        <hr style="border: 0; border-top: 1px solid rgba(255, 255, 255, 0.2); margin: 15px 0;">
        <div style="font-size: 0.85rem; text-transform: uppercase; letter-spacing: 0.1em; opacity: 0.85; margin-bottom: 5px;">ML Default Risk Probability</div>
        <div style="font-size: 3.0rem; font-weight: 800;">{risk_result['default_risk_probability']*100:.1f}%</div>
    </div>
    """, unsafe_allow_html=True)
    
    # Message explanation
    st.markdown(f"""
    <div class="card-container" style="border-left: 4px solid {style['border']}; font-size: 0.95rem; line-height: 1.5; color: #e2e8f0;">
        <strong>System Assessment Summary:</strong><br>
        {risk_result['message']}
    </div>
    """, unsafe_allow_html=True)

with col_details:
    # 3 Column metrics list
    st.markdown('<div class="card-container">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">Consolidated Financial Metrics</div>', unsafe_allow_html=True)
    
    met_col1, met_col2, met_col3 = st.columns(3)
    
    with met_col1:
        st.markdown(f"""
        <div style="padding: 10px 0;">
            <div class="metric-lbl">Requested Loan</div>
            <div class="metric-val">${financial_profile['requested_loan_amount']:,.0f}</div>
            <div class="metric-src">{financial_profile['sources']['requested_loan_amount']}</div>
        </div>
        """, unsafe_allow_html=True)
        
    with met_col2:
        st.markdown(f"""
        <div style="padding: 10px 0;">
            <div class="metric-lbl">Monthly Gross Income</div>
            <div class="metric-val">${financial_profile['monthly_gross_income']:,.0f}</div>
            <div class="metric-src">{financial_profile['sources']['monthly_gross_income']}</div>
        </div>
        """, unsafe_allow_html=True)
        
    with met_col3:
        st.markdown(f"""
        <div style="padding: 10px 0;">
            <div class="metric-lbl">Existing Monthly Debt</div>
            <div class="metric-val">${financial_profile['existing_monthly_debt']:,.0f}</div>
            <div class="metric-src">{financial_profile['sources']['existing_monthly_debt']}</div>
        </div>
        """, unsafe_allow_html=True)
        
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Visual Plots Dashboard (DTI Gauge & Breakdown)
    plot_col1, plot_col2 = st.columns(2)
    
    with plot_col1:
        # Debt to income Gauge
        dti_pct = financial_profile['dti'] * 100
        
        fig = go.Figure(go.Indicator(
            mode = "gauge+number",
            value = dti_pct,
            domain = {'x': [0, 1], 'y': [0, 1]},
            title = {'text': "Debt-to-Income (DTI) Ratio %", 'font': {'size': 16, 'color': '#ffffff'}},
            number = {'suffix': "%", 'font': {'color': '#ffffff', 'size': 36}},
            gauge = {
                'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': "#94a3b8"},
                'bar': {'color': "#6366f1"},
                'bgcolor': "rgba(15, 23, 42, 0.6)",
                'borderwidth': 2,
                'bordercolor': "rgba(255, 255, 255, 0.1)",
                'steps': [
                    {'range': [0, 36], 'color': '#064e3b'},
                    {'range': [36, 45], 'color': '#78350f'},
                    {'range': [45, 100], 'color': '#7f1d1d'}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 45.0
                }
            }
        ))
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            margin=dict(l=20, r=20, t=50, b=20),
            height=220
        )
        st.plotly_chart(fig, use_container_width=True)
        
    with plot_col2:
        # Cash Flow Breakdown Stack Bar Chart
        categories = ['Monthly Income', 'Monthly Debt', 'Proposed Loan Payment*']
        # Estimate proposed payment: 3% of requested loan amount as monthly payment
        est_proposed_payment = financial_profile['requested_loan_amount'] * 0.02
        values = [financial_profile['monthly_gross_income'], financial_profile['existing_monthly_debt'], est_proposed_payment]
        
        df_plot = pd.DataFrame({
            'Financial Category': categories,
            'Amount ($)': values,
            'Type': ['Income', 'Obligation', 'Obligation']
        })
        
        fig = px.bar(
            df_plot,
            x='Amount ($)',
            y='Financial Category',
            color='Type',
            orientation='h',
            color_discrete_map={'Income': '#10b981', 'Obligation': '#f43f5e'},
            title="Income vs Debt Breakdown"
        )
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color='#f1f5f9',
            margin=dict(l=10, r=10, t=40, b=10),
            height=220,
            showlegend=False
        )
        fig.update_xaxes(showgrid=True, gridcolor='rgba(255,255,255,0.05)')
        fig.update_yaxes(showgrid=False)
        
        st.plotly_chart(fig, use_container_width=True)
        st.caption("*Proposed Loan Payment is estimated at 2.0% of requested principal monthly.")

# ----------------- SIMULATOR MODE CONTROLS -----------------
st.markdown("---")
st.markdown("### 🎛️ Risk Profile Sensitivity Simulator")
st.write("Modify figures dynamically below to observe how the ML default model updates risk probabilities in real-time.")

sim_col1, sim_col2, sim_col3 = st.columns(3)

with sim_col1:
    sim_loan = st.number_input(
        "Simulated Requested Loan ($)",
        min_value=1000, max_value=1000000,
        value=int(financial_profile["requested_loan_amount"]),
        step=5000
    )
with sim_col2:
    sim_income = st.number_input(
        "Simulated Monthly Income ($)",
        min_value=500, max_value=100000,
        value=int(financial_profile["monthly_gross_income"]),
        step=250
    )
with sim_col3:
    sim_debt = st.number_input(
        "Simulated Monthly Debt ($)",
        min_value=0, max_value=50000,
        value=int(financial_profile["existing_monthly_debt"]),
        step=100
    )

# Real time prediction on simulator parameters
sim_risk = r_model.predict_risk(sim_loan, sim_income, sim_debt)

sim_style = scorecard_styles.get(sim_risk["color"], scorecard_styles["Green"])
sim_dti = (sim_debt / sim_income) * 100

st.markdown(f"""
<div class="card-container" style="border-left: 8px solid {sim_style['border']}; background: rgba(30, 41, 59, 0.4);">
    <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap;">
        <div>
            <div style="font-size: 0.85rem; color: #94a3b8; text-transform: uppercase;">Simulated Decision</div>
            <div style="font-size: 1.6rem; font-weight: 700; color: #ffffff;">{sim_risk['status']} ({sim_risk['risk_level']} Risk)</div>
        </div>
        <div style="text-align: right;">
            <div style="font-size: 0.85rem; color: #94a3b8; text-transform: uppercase;">Simulated DTI</div>
            <div style="font-size: 1.6rem; font-weight: 700; color: #ffffff;">{sim_dti:.1f}%</div>
        </div>
        <div style="text-align: right;">
            <div style="font-size: 0.85rem; color: #94a3b8; text-transform: uppercase;">Simulated Default Probability</div>
            <div style="font-size: 2.0rem; font-weight: 800; color: {sim_style['border']};">{sim_risk['default_risk_probability']*100:.1f}%</div>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)
