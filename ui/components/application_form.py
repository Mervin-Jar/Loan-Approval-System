import re
import streamlit as st
from datetime import datetime


def render_application_form() -> dict | None:
    pending = st.session_state.get("manual_review_pending", False)

    st.sidebar.title("Loan Application")
    st.sidebar.markdown("---")

    applicant_id = st.sidebar.text_input(
        "Applicant ID", value="APP-000001", placeholder="APP-XXXXXX", disabled=pending
    )
    age = st.sidebar.number_input("Age", min_value=18, max_value=90, value=35, disabled=pending)
    annual_income = st.sidebar.number_input(
        "Annual Income ($)", min_value=1000.0, value=75000.0, step=1000.0, disabled=pending
    )
    employment_type = st.sidebar.selectbox(
        "Employment Type",
        options=["salaried", "self_employed", "contract", "unemployed", "retired"],
        index=0,
        disabled=pending,
    )
    credit_score = st.sidebar.number_input(
        "Credit Score", min_value=300, max_value=850, value=720, disabled=pending
    )
    loan_amount = st.sidebar.number_input(
        "Loan Amount ($)", min_value=1000.0, value=200000.0, step=1000.0, disabled=pending
    )
    loan_tenure_months = st.sidebar.number_input(
        "Loan Tenure (months)", min_value=6, max_value=360, value=120, disabled=pending
    )
    existing_liabilities = st.sidebar.number_input(
        "Monthly Liabilities ($)", min_value=0.0, value=500.0, step=100.0, disabled=pending
    )
    location = st.sidebar.text_input("Location", value="New York, NY", disabled=pending)

    st.sidebar.markdown("---")

    if pending:
        _render_manual_review_sidebar()
        return None

    submitted = st.sidebar.button("Submit Application", type="primary", use_container_width=True)

    if submitted:
        if not re.match(r"^APP-\d{6}$", applicant_id):
            st.sidebar.error("Applicant ID must match format APP-XXXXXX (6 digits)")
            return None
        if not location.strip():
            st.sidebar.error("Location is required")
            return None

        return {
            "application": {
                "applicant_id": applicant_id,
                "age": int(age),
                "annual_income": float(annual_income),
                "employment_type": employment_type,
                "credit_score": int(credit_score),
                "loan_amount": float(loan_amount),
                "loan_tenure_months": int(loan_tenure_months),
                "existing_liabilities": float(existing_liabilities),
                "location": location,
                "application_timestamp": datetime.utcnow().isoformat(),
            }
        }
    return None


def _render_manual_review_sidebar():
    st.sidebar.markdown("## 🔍 Manual Review Pending")
    st.sidebar.info("Review the analysis in the main panel and use the Approve / Reject buttons to make your decision.")
