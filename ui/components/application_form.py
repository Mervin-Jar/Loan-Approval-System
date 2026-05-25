import streamlit as st
from datetime import datetime


def render_application_form() -> dict | None:
    st.sidebar.title("Loan Application")
    st.sidebar.markdown("---")

    applicant_id = st.sidebar.text_input(
        "Applicant ID", value="APP-000001", placeholder="APP-XXXXXX"
    )
    age = st.sidebar.number_input("Age", min_value=18, max_value=90, value=35)
    annual_income = st.sidebar.number_input(
        "Annual Income ($)", min_value=1000.0, value=75000.0, step=1000.0
    )
    employment_type = st.sidebar.selectbox(
        "Employment Type",
        options=["salaried", "self_employed", "contract", "unemployed", "retired"],
        index=0,
    )
    credit_score = st.sidebar.number_input(
        "Credit Score", min_value=300, max_value=850, value=720
    )
    loan_amount = st.sidebar.number_input(
        "Loan Amount ($)", min_value=1000.0, value=200000.0, step=1000.0
    )
    loan_tenure_months = st.sidebar.number_input(
        "Loan Tenure (months)", min_value=6, max_value=360, value=120
    )
    existing_liabilities = st.sidebar.number_input(
        "Monthly Liabilities ($)", min_value=0.0, value=500.0, step=100.0
    )
    location = st.sidebar.text_input("Location", value="New York, NY")

    st.sidebar.markdown("---")
    submitted = st.sidebar.button("Submit Application", type="primary", use_container_width=True)

    if submitted:
        import re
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
