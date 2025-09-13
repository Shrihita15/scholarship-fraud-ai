import streamlit as st
import re

# Page config
st.set_page_config(page_title="Student Portal", layout="wide")

# Initialize attempts tracker in session state
if "student_attempts" not in st.session_state:
    st.session_state["student_attempts"] = {}  # { username: attempts }

# Title and intro
st.title("🎓 Student Portal")
st.markdown("Upload your Aadhaar for verification, review FAQs, then login securely to apply for scholarships.")

# -----------------------
# FAQs
# -----------------------
with st.expander("🎓 School-Level Scholarship – FAQs", expanded=False):
    school_qa = {
        "Who can apply for school scholarships?": "Students from Class 1 to 12 can apply depending on the scheme.",
        "Is there any minimum marks requirement?": "Most scholarships expect 50–60% in previous year; some are purely need-based.",
        "Is there an income limit?": "Often family income limits range from ₹1 lakh to ₹2.5 lakh yearly depending on scheme.",
        "What documents are required?": "Aadhaar, Student ID, Marksheet, Income Certificate, Caste Certificate (if applicable), Bank Passbook."
    }
    for q, a in school_qa.items():
        with st.expander(f"👉 {q}", expanded=False):
            st.write(a)

with st.expander("🎓 College-Level Scholarship – FAQs", expanded=False):
    college_qa = {
        "Who can apply?": "Students enrolled in UG/PG/diploma programmes in recognized institutions.",
        "Marks requirement?": "Typically 50–60% in the previous qualifying exam for merit-based schemes.",
        "Income limit?": "Government scholarships may require incomes below ₹2.5–8 lakh/year depending on scheme.",
        "What documents are required?": "Aadhaar, Admission Letter, Fee Receipt, Marksheets, Income Certificate, Bank Passbook."
    }
    for q, a in college_qa.items():
        with st.expander(f"👉 {q}", expanded=False):
            st.write(a)

st.markdown("---")

# -----------------------
# Aadhaar upload (required) & login fields
# -----------------------
st.subheader("🔐 Aadhaar Verification & Login")

# Aadhaar upload — required before login
aadhaar_file = st.file_uploader("Upload Aadhaar (PDF / Image)", type=["pdf", "png", "jpg", "jpeg"])

# Username (name as per Aadhaar)
username = st.text_input("Enter Name (as per Aadhaar)")

# Password (12-digit Aadhaar number, but not mentioned explicitly)
password = st.text_input("Enter Password", type="password",
                         help="Enter a secure 12-digit value (format: xxxx xxxx xxxx).")

# Helper: validate + normalize 12-digit input
def _validate_and_format_12digits(value: str):
    if not value:
        return False, None, "Empty value"
    cleaned = re.sub(r"\s+", "", value)
    if not cleaned.isdigit():
        return False, None, "Only digits are allowed"
    if len(cleaned) != 12:
        return False, None, "Must be exactly 12 digits"
    formatted = f"{cleaned[:4]} {cleaned[4:8]} {cleaned[8:12]}"
    return True, formatted, ""

# Login button behaviour with 3-attempt limit
if st.button("🎯 Verify & Continue"):
    if not aadhaar_file:
        st.warning("Please upload your Aadhaar file first.")
    elif not username or not username.strip():
        st.warning("Please enter your name as per Aadhaar.")
    elif not password:
        st.warning("Please enter your password.")
    else:
        attempts = st.session_state["student_attempts"].get(username.strip(), 0)
        if attempts >= 3:
            st.error("❌ Maximum login attempts reached for this username. Contact support.")
        else:
            valid, formatted_value, msg = _validate_and_format_12digits(password)
            if not valid:
                attempts += 1
                st.session_state["student_attempts"][username.strip()] = attempts
                st.error(f"Invalid password format: {msg} | Attempts left: {3 - attempts}")
            else:
                st.session_state["student_attempts"][username.strip()] = 0
                st.success("✅ Verified Account")
                st.info("You can now continue to the next step in the process.")

# Back to Home
if st.button("🔙 Back to Home"):
    st.session_state["role"] = None
    try:
        st.switch_page("Home")
    except Exception:
        st.info("Use the app's navigation to go back to the Home page.")
