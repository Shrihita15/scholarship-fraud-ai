import streamlit as st
import re
from datetime import datetime

# Set page config
st.set_page_config(page_title="Government Portal", layout="wide")

# --- Initialize session for logging ---
if 'gov_logins' not in st.session_state:
    st.session_state['gov_logins'] = []  # list of dicts: username, email, timestamp

# --- Page Title ---
st.title("🏛 Government Portal")
st.markdown("Secure login to verify student applications. Check FAQs first.")

# --- Government FAQs ---
with st.expander("📌 Verification Process – Q&A", expanded=False):
    gov_qa = {
        "What is the first step?": "Cross-check Aadhaar, income, caste, and marksheets using the system.",
        "How do we detect duplicates?": "AI flags duplicate Aadhaar, bank accounts, and repeated details.",
        "Can forged documents be detected?": "Yes, OCR + AI checks PDFs/images for manipulation.",
        "What happens to fraudulent cases?": "Flagged for manual review and possible rejection.",
    }
    for q, a in gov_qa.items():
        with st.expander(f"👉 {q}", expanded=False):
            st.write(a)

st.markdown("---")

# --- Government Login ---
st.subheader("🔐 Government Official Login")
username = st.text_input("Enter System Username (Shared)")
password = st.text_input("Enter System Password", type="password")
email = st.text_input("Enter Your Official Email or Aadhaar")

# --- Shared credentials ---
SYSTEM_USERNAME = "gov_official"
SYSTEM_PASSWORD = "Gov@Secure1234"  # Example strong password

if st.button("🎯 Let's Start Verification"):
    if not username or not password or not email:
        st.warning("Enter username, password, and email/Aadhaar.")
    else:
        if username == SYSTEM_USERNAME and password == SYSTEM_PASSWORD:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            st.session_state['gov_logins'].append({"email": email, "timestamp": timestamp})
            st.success(f"Login Successful! Logged in as {email}")

            # Show dashboard button after successful login
            if st.button("➡️ Go to Verification Dashboard"):
                st.switch_page("pages/gov_dashboard.py")
        else:
            st.error("Incorrect system username or password.")

# --- Back Button ---
if st.button("🔙 Back to Home"):
    st.session_state['role'] = None
    st.switch_page("Home")
