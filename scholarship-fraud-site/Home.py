import streamlit as st
from PIL import Image

# --- Page Config ---
st.set_page_config(
    page_title="Scholarship Fraud Detection",
    layout="wide"
)

# --- Custom CSS for Styling ---
st.markdown(
    """
    <style>
    body {
        font-family: 'Segoe UI', sans-serif;
        background-color: #f9fafc;
    }
    .hero {
        background: linear-gradient(135deg, #2c3e50 0%, #4ca1af 100%);
        padding: 4rem 2rem;
        border-radius: 12px;
        color: white;
        text-align: center;
        margin-bottom: 2.5rem;
    }
    .hero h1 {
        font-size: 3rem;
        margin-bottom: 1rem;
        font-weight: bold;
    }
    .hero p {
        font-size: 1.2rem;
        margin-bottom: 2rem;
        line-height: 1.6;
    }
    .section-title {
        text-align: center;
        margin: 3rem 0 1.5rem 0;
        font-size: 2rem;
        font-weight: 600;
        color: #2c3e50;
    }
    .feature-card {
        background: white;
        border-radius: 12px;
        padding: 1.5rem;
        box-shadow: 0 4px 10px rgba(0,0,0,0.08);
        margin: 1rem;
        text-align: center;
        height: 100%;
        transition: transform 0.2s ease;
    }
    .feature-card:hover {
        transform: translateY(-5px);
    }
    .feature-card h3 {
        font-size: 1.4rem;
        margin-bottom: 0.8rem;
        color: #2c3e50;
    }
    .feature-card p {
        font-size: 1rem;
        color: #555;
        line-height: 1.6;
    }
    .role-card {
        background: linear-gradient(135deg, #667eea, #764ba2);
        color: white;
        text-align:center;
        padding:40px;
        border-radius:15px;
        font-weight:bold;
        font-size:20px;
        cursor:pointer;
        margin: 1rem 0;
    }
    .role-card-gov {
        background: linear-gradient(135deg, #ff758c, #ff7eb3);
    }
    .role-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 10px 20px rgba(0,0,0,0.2);
    }
    </style>
    """,
    unsafe_allow_html=True
)

# --- Hero Section ---
st.markdown(
    """
    <div class="hero">
        <h1>🎓 Smart Detection, Fair Distribution</h1>
        <p>AI-powered scholarship fraud detection ensuring transparency, security, and equal opportunities for students while protecting government funds.</p>
    </div>
    """,
    unsafe_allow_html=True
)

# --- Features / Goals ---
st.markdown("<h2 class='section-title'>Our Core Features</h2>", unsafe_allow_html=True)
cols = st.columns(2)
features = [
    ("📄 Fake Document Detection", "Uses OCR and deep learning to detect tampered documents, mismatched fonts, blurred stamps, and Photoshop traces."),
    ("🔍 Duplicate Applications Finder", "Fuzzy matching and graph-based ML to identify duplicate Aadhaar numbers, phone numbers, or bank accounts and detect suspicious clusters.")
]

for i, (title, desc) in enumerate(features):
    with cols[i]:
        st.markdown(f"<div class='feature-card'><h3>{title}</h3><p>{desc}</p></div>", unsafe_allow_html=True)

# --- Target Audience ---
st.markdown("<h2 class='section-title'>Who We Help</h2>", unsafe_allow_html=True)
cols = st.columns(2)
audience = [
    ("👩‍🎓 Students", "Ensures fair opportunities and fraud-free scholarship distribution."),
    ("🏛 Government", "Prevents fund leakage and improves trust through transparent allocation.")
]

for i, (icon, text) in enumerate(audience):
    with cols[i]:
        st.markdown(f"<div class='feature-card'><h3>{icon}</h3><p>{text}</p></div>", unsafe_allow_html=True)

# --- Role Selection ---
st.markdown("<h2 class='section-title'>Select Your Role</h2>", unsafe_allow_html=True)
col1, col2 = st.columns(2)

with col1:
    st.markdown("<div class='role-card'>🎓 Student Portal</div>", unsafe_allow_html=True)
    if st.button("Go to Student Portal"):
        st.session_state['role'] = 'student'
        st.switch_page("pages/2_student.py")

with col2:
    st.markdown("<div class='role-card role-card-gov'>🏛 Government Portal</div>", unsafe_allow_html=True)
    if st.button("Go to Government Portal"):
        st.session_state['role'] = 'government'
        st.switch_page("pages/2_government.py")
