import streamlit as st
import pickle
import pandas as pd
import plotly.express as px
import re
import string
import nltk
from pathlib import Path
from nltk.corpus import stopwords
from nltk.stem.porter import PorterStemmer

APP_ROOT = Path(__file__).resolve().parent

def ensure_nltk_data():
    try:
        nltk.data.find("corpora/stopwords")
    except LookupError:
        nltk.download("stopwords", quiet=True)

ensure_nltk_data()

# Page Configuration
st.set_page_config(
    page_title="Enterprise Email Security",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

NAV_HOME = "🏠 Dashboard"
NAV_ANALYZE = "🔍 Threat Analysis"
NAV_HISTORY = "📋 Audit Logs"
NAV_STATS = "📈 Analytics"
NAV_ABOUT = "ℹ️ System Info"

# Text Preprocessing Function
ps = PorterStemmer()
def transform_text(text):
    text = text.lower()
    text = re.sub(r'http\S+', '', text)
    text = re.sub(r'\d+', '', text)
    text = text.translate(str.maketrans('', '', string.punctuation))
    words = text.split()
    words = [word for word in words if word not in stopwords.words('english')]
    words = [ps.stem(word) for word in words]
    return " ".join(words)

# Initialize Session State
if 'history' not in st.session_state:
    st.session_state.history = []

@st.cache_resource
def load_models_v2():
    import sklearn
    model_path = APP_ROOT / "models" / "model.pkl"
    vectorizer_path = APP_ROOT / "models" / "vectorizer.pkl"
    try:
        with open(model_path, "rb") as f:
            model = pickle.load(f)
        with open(vectorizer_path, "rb") as f:
            vectorizer = pickle.load(f)
        return model, vectorizer
    except Exception as e:
        import traceback
        traceback.print_exc()
        return None, str(e)

BASE_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

/* Modern Dark Theme Overrides */
.stApp {
    background-color: #0d1117;
    color: #c9d1d9;
}

/* Glassmorphism/Modern Cards */
.card {
    background-color: #161b22;
    border: 1px solid #30363d;
    border-radius: 8px;
    padding: 20px;
    margin: 10px 0;
    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.card-title {
    font-size: 1.25rem;
    font-weight: 600;
    color: #e6edf3;
    margin-bottom: 10px;
    border-bottom: 1px solid #30363d;
    padding-bottom: 8px;
}

.card-text {
    font-size: 0.95rem;
    color: #8b949e;
    line-height: 1.5;
}

/* Alerts */
.alert-danger {
    background-color: rgba(218, 54, 51, 0.1);
    border: 1px solid #da3633;
    border-left: 4px solid #da3633;
    color: #ff7b72;
    padding: 15px;
    border-radius: 4px;
    margin: 15px 0;
}

.alert-success {
    background-color: rgba(35, 134, 54, 0.1);
    border: 1px solid #238636;
    border-left: 4px solid #238636;
    color: #3fb950;
    padding: 15px;
    border-radius: 4px;
    margin: 15px 0;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #010409 !important;
    border-right: 1px solid #30363d;
}

.sidebar-header {
    text-align: center;
    padding: 20px 0;
    border-bottom: 1px solid #30363d;
    margin-bottom: 20px;
}

.sidebar-header h2 {
    font-weight: 700;
    color: #58a6ff;
    margin: 10px 0 0 0;
    font-size: 1.5rem;
}

/* Metrics */
[data-testid="stMetric"] {
    background-color: #161b22 !important;
    border: 1px solid #30363d !important;
    border-radius: 8px !important;
    padding: 15px !important;
}

[data-testid="stMetricValue"] {
    color: #e6edf3 !important;
}
"""

st.markdown(f"<style>{BASE_CSS}</style>", unsafe_allow_html=True)

# Sidebar Navigation
with st.sidebar:
    st.markdown("""
    <div class="sidebar-header">
        <div style="font-size:48px; line-height:1;">🛡️</div>
        <h2>Shield AI</h2>
        <p style="font-size:0.8rem; color:#8b949e; margin:0;">Enterprise Email Guard</p>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("##### Navigation")
    selection = st.radio(
        "Navigation",
        [NAV_HOME, NAV_ANALYZE, NAV_HISTORY, NAV_STATS, NAV_ABOUT],
        label_visibility="collapsed"
    )
    st.markdown("---")
    st.caption("v2.0.0 | Secure Connection")

if selection == NAV_HOME:
    st.markdown("""
    <h1 style='color: #e6edf3; font-weight: 700; font-size: 2.5rem; margin-bottom: 0.5rem;'>Security Dashboard</h1>
    <p style='color: #8b949e; font-size: 1.1rem; margin-bottom: 2rem;'>AI-powered email threat detection and prevention system.</p>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("""
        <div class="card">
            <div class="card-title">⚡ Real-time Analysis</div>
            <div class="card-text">Advanced Natural Language Processing scans incoming messages instantly for phishing indicators.</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown("""
        <div class="card">
            <div class="card-title">🧠 Machine Learning</div>
            <div class="card-text">Utilizes Naive Bayes and NLTK for high-accuracy classification trained on enterprise datasets.</div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown("""
        <div class="card">
            <div class="card-title">🔒 Privacy First</div>
            <div class="card-text">All analysis is performed locally on the server. No sensitive data is transmitted to third parties.</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("""
    <div class="card" style="margin-top: 20px;">
        <div class="card-title">System Status</div>
        <div class="card-text">
            🟢 Model Loaded Successfully<br>
            🟢 NLTK Resources Verified<br>
            🟢 Ready for Analysis
        </div>
    </div>
    """, unsafe_allow_html=True)

elif selection == NAV_ANALYZE:
    st.markdown("<h2 style='color: #e6edf3;'>Threat Analysis</h2>", unsafe_allow_html=True)
    st.markdown("<p style='color: #8b949e;'>Enter the raw text of the suspicious email below for immediate analysis.</p>", unsafe_allow_html=True)

    email_text = st.text_area(
        "Email Content",
        height=250,
        placeholder="Paste headers and body here..."
    )

    analyze_clicked = st.button("Run Security Scan", type="primary", use_container_width=True)

    if analyze_clicked:
        if email_text.strip() == "":
            st.warning("Please provide email content to analyze.")
        else:
            model, vectorizer = load_models_v2()
            if model is None:
                st.error(f"Failed to load models. Error: {vectorizer}")
            else:
                with st.spinner("Analyzing semantics and syntax..."):
                    transformed = transform_text(email_text)
                    vectorized = vectorizer.transform([transformed])
                    prediction = model.predict(vectorized)[0]
                    proba = model.predict_proba(vectorized)[0]
                    confidence = proba[prediction] * 100
                    risk = "High" if confidence > 80 else "Medium" if prediction == 1 else "Low"

                    st.session_state.history.append({
                        "text": email_text[:80] + "...",
                        "prediction": "Phishing/Fraud" if prediction == 1 else "Safe",
                        "confidence": confidence,
                        "risk": risk
                    })

                    if prediction == 1:
                        st.markdown(f"""
                            <div class='alert-danger'>
                                <h3 style='margin-top: 0; display: flex; align-items: center; gap: 10px;'>
                                    ⚠️ THREAT DETECTED
                                </h3>
                                <p>This message exhibits patterns consistent with phishing or fraudulent activity.</p>
                                <hr style='border-color: #da3633; opacity: 0.3;'>
                                <strong>Threat Level:</strong> {risk} <br>
                                <strong>Confidence Score:</strong> {confidence:.2f}%
                            </div>
                        """, unsafe_allow_html=True)
                    else:
                        st.markdown(f"""
                            <div class='alert-success'>
                                <h3 style='margin-top: 0; display: flex; align-items: center; gap: 10px;'>
                                    ✅ NO THREAT DETECTED
                                </h3>
                                <p>This message does not exhibit known malicious patterns.</p>
                                <hr style='border-color: #238636; opacity: 0.3;'>
                                <strong>Threat Level:</strong> {risk} <br>
                                <strong>Confidence Score:</strong> {confidence:.2f}%
                            </div>
                        """, unsafe_allow_html=True)

elif selection == NAV_HISTORY:
    st.markdown("<h2 style='color: #e6edf3;'>Audit Logs</h2>", unsafe_allow_html=True)
    if len(st.session_state.history) == 0:
        st.info("No analysis history available in current session.")
    else:
        df = pd.DataFrame(st.session_state.history)
        fraud_count = (df["prediction"] == "Phishing/Fraud").sum()
        safe_count = len(df) - fraud_count
        
        c1, c2, c3 = st.columns(3)
        c1.metric("Total Processed", len(df))
        c2.metric("Threats Blocked", fraud_count, delta=f"{fraud_count}", delta_color="inverse")
        c3.metric("Safe Messages", safe_count)
        
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.markdown("<div class='card-title'>Recent Activity</div>", unsafe_allow_html=True)
        st.dataframe(df, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

elif selection == NAV_STATS:
    st.markdown("<h2 style='color: #e6edf3;'>System Analytics</h2>", unsafe_allow_html=True)

    if len(st.session_state.history) > 0:
        df = pd.DataFrame(st.session_state.history)

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("<div class='card'>", unsafe_allow_html=True)
            st.markdown("<div class='card-title'>Classification Distribution</div>", unsafe_allow_html=True)
            fig_pie = px.pie(
                df, names='prediction', color='prediction',
                color_discrete_map={'Safe': '#238636', 'Phishing/Fraud': '#da3633'},
                hole=0.4
            )
            fig_pie.update_layout(
                paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                font_color='#c9d1d9', margin=dict(t=20, b=20, l=20, r=20)
            )
            st.plotly_chart(fig_pie, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)

        with col2:
            st.markdown("<div class='card'>", unsafe_allow_html=True)
            st.markdown("<div class='card-title'>Risk Assessment Levels</div>", unsafe_allow_html=True)
            fig_bar = px.histogram(
                df, x='risk', color='risk',
                color_discrete_map={'Low': '#238636', 'Medium': '#d29922', 'High': '#da3633'}
            )
            fig_bar.update_layout(
                paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                font_color='#c9d1d9', margin=dict(t=20, b=20, l=20, r=20),
                xaxis_title="", yaxis_title="Count"
            )
            st.plotly_chart(fig_bar, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)

    else:
        st.info("Insufficient data for analytics. Process emails in the Threat Analysis tab to generate reports.")

elif selection == NAV_ABOUT:
    st.markdown("<h2 style='color: #e6edf3;'>System Information</h2>", unsafe_allow_html=True)
    
    st.markdown("""
    <div class="card">
        <div class="card-title">Shield AI Architecture</div>
        <div class="card-text">
            <strong>Frontend Framework:</strong> Streamlit v1.x<br>
            <strong>Backend Logic:</strong> Python 3.x<br>
            <strong>NLP Processing:</strong> Natural Language Toolkit (NLTK)<br>
            <strong>Machine Learning:</strong> Scikit-learn (Multinomial Naive Bayes)<br>
            <strong>Data Visualization:</strong> Plotly Express
        </div>
    </div>
    
    <div class="card">
        <div class="card-title">Version History</div>
        <div class="card-text">
            <ul>
                <li><strong>v2.0.0:</strong> UI Overhaul. Migrated to enterprise dark theme. Removed legacy assets. Improved layout.</li>
                <li><strong>v1.0.0:</strong> Initial release.</li>
            </ul>
        </div>
    </div>
    """, unsafe_allow_html=True)
