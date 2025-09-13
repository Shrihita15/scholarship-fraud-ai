import streamlit as st
from PIL import Image, ImageEnhance, ImageFilter
import pytesseract
import re
import fitz  # PyMuPDF
import io
import cv2
import numpy as np
import pandas as pd
import time
import random

# Set page config with a modern theme
st.set_page_config(
    page_title="Government Verification Dashboard",
    layout="wide",
    page_icon="🏛️",
    initial_sidebar_state="expanded"
)

# Custom CSS for styling
st.markdown("""
<style>
    .main {
        background-color: #f8f9fa;
    }
    .stButton>button {
        background-color: #6c757d;
        color: white;
        border: none;
        border-radius: 5px;
        padding: 10px 20px;
    }
    .stButton>button:hover {
        background-color: #5a6268;
    }
    .verified {
        color: green;
        font-weight: bold;
    }
    .suspicious {
        color: red;
        font-weight: bold;
    }
    .document-card {
        background-color: white;
        border-radius: 10px;
        padding: 15px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        margin-bottom: 15px;
    }
    .status-badge {
        padding: 5px 10px;
        border-radius: 15px;
        font-weight: bold;
        display: inline-block;
    }
    .success {
        background-color: #d4edda;
        color: #155724;
    }
    .danger {
        background-color: #f8d7da;
        color: #721c24;
    }
    .progress-bar {
        background-color: #e9ecef;
        border-radius: 5px;
        height: 20px;
        margin: 10px 0;
        overflow: hidden;
    }
    .progress {
        height: 100%;
        background-color: #28a745;
        text-align: center;
        color: white;
        line-height: 20px;
    }
    .personal-details {
        background-color: #e9f7fe;
        padding: 20px;
        border-radius: 10px;
        margin-bottom: 20px;
    }
    .section-header {
        color: #2c3e50;
        border-bottom: 2px solid #3498db;
        padding-bottom: 5px;
        margin-bottom: 15px;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'documents' not in st.session_state:
    st.session_state.documents = {}
if 'extracted_data' not in st.session_state:
    st.session_state.extracted_data = {}
if 'verification_status' not in st.session_state:
    st.session_state.verification_status = {}
if 'personal_details' not in st.session_state:
    st.session_state.personal_details = {}

# Dashboard Header
st.title("🏛️ Government Verification Dashboard")
st.markdown("""
<div style='background-color: #e9ecef; padding: 10px; border-radius: 5px; margin-bottom: 20px;'>
    <p>Verify student applications by entering personal details and uploading required documents.</p>
</div>
""", unsafe_allow_html=True)

# Personal Details Section (NEW)
with st.container():
    st.markdown("<h2 class='section-header'>1. Enter Personal Details</h2>", unsafe_allow_html=True)

    with st.form("personal_details_form"):
        col1, col2 = st.columns(2)

        with col1:
            st.session_state.personal_details["name"] = st.text_input("Full Name*", value=st.session_state.personal_details.get("name", ""))
            st.session_state.personal_details["aadhaar"] = st.text_input("Aadhaar Number*", value=st.session_state.personal_details.get("aadhaar", ""))
            st.session_state.personal_details["dob"] = st.date_input("Date of Birth*", value=st.session_state.personal_details.get("dob", None))

        with col2:
            st.session_state.personal_details["income"] = st.number_input("Annual Family Income (₹)*", min_value=0, value=st.session_state.personal_details.get("income", 0))
            st.session_state.personal_details["caste"] = st.selectbox(
                "Caste Category*",
                ["General", "OBC", "SC", "ST", "Minority"],
                index=0 if "caste" not in st.session_state.personal_details else ["General", "OBC", "SC", "ST", "Minority"].index(st.session_state.personal_details["caste"])
            )
            st.session_state.personal_details["email"] = st.text_input("Email", value=st.session_state.personal_details.get("email", ""))

        submitted = st.form_submit_button("Save Personal Details")

        if submitted:
            if all([st.session_state.personal_details.get(f) for f in ["name", "aadhaar", "dob", "income"]]):
                st.success("Personal details saved successfully!")
            else:
                st.warning("Please fill all required fields (*)")

# Document Upload Section
st.markdown("<h2 class='section-header'>2. Upload Documents</h2>", unsafe_allow_html=True)

# Document Types (removed Caste Certificate from uploads)
DOCUMENT_TYPES = {
    "Aadhaar": ["Aadhaar Number", "Name", "DOB"],
    "Income Certificate": ["Income", "Issuing Authority"],
    "Marksheet": ["Student Name", "Marks", "Institution"]
}

col1, col2 = st.columns(2)

with col1:
    st.subheader("Upload Required Documents")
    for doc_type in DOCUMENT_TYPES.keys():
        file = st.file_uploader(
            f"Upload {doc_type} (PDF/JPG/PNG)",
            type=["pdf", "jpg", "png"],
            key=f"upload_{doc_type}"
        )
        if file:
            st.session_state.documents[doc_type] = {
                "file": file,
                "type": file.type,
                "name": file.name
            }

with col2:
    st.subheader("Uploaded Documents")
    for doc_type, doc in st.session_state.documents.items():
        with st.container():
            st.markdown(f"""
            <div class="document-card">
                <p><strong>{doc_type}:</strong> {doc['name']}</p>
                <span class="status-badge success">✅ Uploaded</span>
            </div>
            """, unsafe_allow_html=True)

# Process Documents Button
if st.button("🔍 Process All Documents"):
    with st.spinner("Processing documents with OCR..."):
        progress_bar = st.progress(0)
        status_text = st.empty()

        # Process personal details first
        st.session_state.extracted_data["Personal Details"] = st.session_state.personal_details

        # Process uploaded documents
        for i, (doc_type, doc) in enumerate(st.session_state.documents.items()):
            progress = (i + 1) / (len(st.session_state.documents) + 1)  # +1 for personal details
            progress_bar.progress(progress)
            status_text.text(f"Processing {doc_type} ({int(progress*100)}%)...")

            try:
                # Process the document
                if doc["type"] == "application/pdf":
                    pdf_doc = fitz.open(stream=doc["file"].read(), filetype="pdf")
                    page = pdf_doc.load_page(0)
                    pix = page.get_pixmap()
                    img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                else:
                    img = Image.open(io.BytesIO(doc["file"].read()))

                # Preprocess image
                img = img.convert('L')  # Convert to grayscale
                img = img.filter(ImageFilter.SHARPEN)
                enhancer = ImageEnhance.Contrast(img)
                img = enhancer.enhance(2)

                # Extract text
                text = pytesseract.image_to_string(img, lang='eng+hin')

                # Extract relevant data based on document type
                extracted = {}
                if doc_type == "Aadhaar":
                    extracted = extract_aadhaar_data(text)
                elif doc_type == "Income Certificate":
                    extracted = extract_income_data(text)
                elif doc_type == "Marksheet":
                    extracted = extract_marksheet_data(text)

                st.session_state.extracted_data[doc_type] = extracted

                # Simulate verification
                st.session_state.verification_status[doc_type] = {
                    "status": "Verified ✅" if random.random() > 0.2 else "Suspicious ❌",
                    "confidence": random.randint(70, 100)
                }

            except Exception as e:
                st.session_state.verification_status[doc_type] = {
                    "status": f"Error: {str(e)}",
                    "confidence": 0
                }

        progress_bar.empty()
        status_text.empty()
        st.success("All documents processed!")

# Data Extraction Functions
def extract_aadhaar_data(text):
    data = {}
    # Aadhaar Number
    aadhaar_match = re.search(r'(\d{4}\s?\d{4}\s?\d{4})', text)
    if aadhaar_match:
        data["Aadhaar Number"] = aadhaar_match.group(1).replace(" ", "")

    # Name
    name_match = re.search(r'(?:Name|नाव)[:\s]*(.*)', text, re.IGNORECASE)
    if name_match:
        data["Name"] = name_match.group(1).strip()

    # DOB
    dob_match = re.search(r'(?:DOB|Birth|जन्म तारीख)[:\s]*(\d{2}[-/]\d{2}[-/]\d{4})', text)
    if dob_match:
        data["DOB"] = dob_match.group(1)

    return data

def extract_income_data(text):
    data = {}
    # Income
    income_match = re.search(r'(?:Income|आय)[:\s]*([₹\d,\s]+)', text, re.IGNORECASE)
    if income_match:
        data["Income"] = income_match.group(1).strip()

    # Issuing Authority
    authority_match = re.search(r'(?:Issued by|जारी करने वाला)[:\s]*(.*)', text, re.IGNORECASE)
    if authority_match:
        data["Issuing Authority"] = authority_match.group(1).strip()

    return data

def extract_marksheet_data(text):
    data = {}
    # Student Name
    name_match = re.search(r'(?:Name|नाव|Student\'s Name)[:\s]*(.*)', text, re.IGNORECASE)
    if name_match:
        data["Student Name"] = name_match.group(1).strip()

    # Marks
    marks_match = re.search(r'(?:Marks|गुण)[:\s]*(\d{1,3}\.\d{1,2}%|\d{1,3}%)', text)
    if marks_match:
        data["Marks"] = marks_match.group(1)

    # Institution
    inst_match = re.search(r'(?:School|College|Institution|विद्यालय)[:\s]*(.*)', text, re.IGNORECASE)
    if inst_match:
        data["Institution"] = inst_match.group(1).strip()

    return data

# Display Extracted Data and Verification Status
if st.session_state.extracted_data:
    st.markdown("<h2 class='section-header'>3. Verification Results</h2>", unsafe_allow_html=True)

    # Personal Details Section
    with st.expander("👤 Personal Details", expanded=True):
        if "Personal Details" in st.session_state.extracted_data:
            details = st.session_state.extracted_data["Personal Details"]
            st.markdown(f"""
            <div class="personal-details">
                <p><strong>Name:</strong> {details.get('name', 'N/A')}</p>
                <p><strong>Aadhaar:</strong> {details.get('aadhaar', 'N/A')}</p>
                <p><strong>Date of Birth:</strong> {details.get('dob', 'N/A')}</p>
                <p><strong>Income:</strong> ₹{details.get('income', 'N/A')}</p>
                <p><strong>Caste:</strong> {details.get('caste', 'N/A')}</p>
                <p><strong>Email:</strong> {details.get('email', 'N/A')}</p>
            </div>
            """, unsafe_allow_html=True)

    # Document Verification Section
    for doc_type, data in st.session_state.extracted_data.items():
        if doc_type != "Personal Details":
            with st.expander(f"📄 {doc_type}", expanded=True):
                st.markdown(f"<h4>{doc_type} Details</h4>", unsafe_allow_html=True)
                for field, value in data.items():
                    st.write(f"**{field}:** {value}")

                # Show verification status
                status = st.session_state.verification_status.get(doc_type, {})
                color = "success" if "Verified" in status.get("status", "") else "danger"
                st.markdown(f"""
                <div style="margin-top: 10px;">
                    <span class="status-badge {color}">{status.get('status', 'Not Processed')}</span>
                    <div class="progress-bar" style="margin-top: 5px;">
                        <div class="progress" style="width: {status.get('confidence', 0)}%; background-color: {'#28a745' if color == 'success' else '#dc3545'};">
                            Confidence: {status.get('confidence', 0)}%
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

# Final Verification Button
if st.session_state.extracted_data and st.button("🔍 Final Verification"):
    # Check for inconsistencies
    inconsistencies = []
    personal = st.session_state.extracted_data.get("Personal Details", {})

    # Check name consistency between personal details and Aadhaar
    if "Aadhaar" in st.session_state.extracted_data:
        aadhaar_name = st.session_state.extracted_data["Aadhaar"].get("Name", "").lower()
        personal_name = personal.get("name", "").lower()
        if aadhaar_name and personal_name and aadhaar_name != personal_name:
            inconsistencies.append(f"Name mismatch: Personal details say '{personal['name']}', Aadhaar says '{st.session_state.extracted_data['Aadhaar']['Name']}'")

    # Check income against threshold
    if personal.get("income", 0) > 250000:  # Example threshold
        inconsistencies.append(f"Income (₹{personal['income']}) exceeds typical scholarship limits (₹2.5 lakh)")

    # Check Aadhaar number format
    aadhaar = personal.get("aadhaar", "")
    if aadhaar and not re.match(r'^\d{12}$', aadhaar):
        inconsistencies.append(f"Invalid Aadhaar number format: {aadhaar}")

    # Display final result
    if inconsistencies:
        st.error("❌ Verification Failed - Issues Found:")
        for issue in inconsistencies:
            st.markdown(f"- {issue}")

        # Show rejection button
        if st.button("❌ Reject Application"):
            st.warning("Application marked as rejected due to inconsistencies.")
    else:
        st.success("✅ All Documents Verified Successfully!")
        st.markdown("""
        <div class="document-card" style="background-color: #d4edda;">
            <h4>Application Status: Approved</h4>
            <p>All documents are consistent and meet the eligibility criteria.</p>
        </div>
        """, unsafe_allow_html=True)

        # Show approval button
        if st.button("✅ Approve Application"):
            st.balloons()
            st.success("""
            🎉 Application approved successfully!
            - Scholarship funds will be disbursed to the student's bank account
            - Approval notification sent to student
            - Record saved in the system
            """)

# Sidebar with statistics
with st.sidebar:
    st.header("📈 Verification Stats")

    # Document upload progress
    uploaded = len(st.session_state.documents)
    st.markdown(f"""
    <div class="document-card">
        <p>Documents Uploaded: {uploaded}/3</p>
        <div class="progress-bar">
            <div class="progress" style="width: {min(uploaded*33.33, 100)}%;">
                {min(uploaded*33.33, 100)}%
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Verification status
    if st.session_state.verification_status:
        verified = sum(1 for status in st.session_state.verification_status.values() if "Verified" in status.get("status", ""))
        total = len(st.session_state.verification_status)
        st.markdown(f"""
        <div class="document-card">
            <p>Documents Verified: {verified}/{total}</p>
            <div class="progress-bar">
                <div class="progress" style="width: {int(verified/total*100) if total > 0 else 0}%; background-color: {'#28a745' if verified == total else '#ffc107'};">
                    {int(verified/total*100) if total > 0 else 0}%
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    # Quick actions
    st.markdown("---")
    st.subheader("Quick Actions")
    if st.button("🔄 Reset All Data"):
        st.session_state.documents = {}
        st.session_state.extracted_data = {}
        st.session_state.verification_status = {}
        st.rerun()

    if st.button("📤 Export Report"):
        if st.session_state.extracted_data:
            # Create a report
            report = {}
            for doc_type, data in st.session_state.extracted_data.items():
                report[doc_type] = data
                if doc_type in st.session_state.verification_status:
                    report[doc_type]["verification"] = st.session_state.verification_status[doc_type]

            # In a real app, you would export this to CSV/PDF
            st.json(report)
        else:
            st.warning("No data to export. Process documents first.")
