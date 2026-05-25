import pytest
from datetime import datetime
from models.loan_application import LoanApplication, EmploymentType


@pytest.fixture
def good_application():
    return LoanApplication(
        applicant_id="APP-000001",
        age=35,
        annual_income=85000.0,
        employment_type=EmploymentType.SALARIED,
        credit_score=720,
        loan_amount=200000.0,
        loan_tenure_months=120,
        existing_liabilities=500.0,
        location="Austin, TX",
        application_timestamp=datetime(2026, 5, 25, 10, 0, 0),
    )


@pytest.fixture
def risky_application():
    return LoanApplication(
        applicant_id="APP-000002",
        age=28,
        annual_income=30000.0,
        employment_type=EmploymentType.CONTRACT,
        credit_score=580,
        loan_amount=250000.0,
        loan_tenure_months=360,
        existing_liabilities=1200.0,
        location="Detroit, MI",
        application_timestamp=datetime(2026, 5, 25, 10, 0, 0),
    )


@pytest.fixture
def unemployed_application():
    return LoanApplication(
        applicant_id="APP-000003",
        age=45,
        annual_income=10000.0,
        employment_type=EmploymentType.UNEMPLOYED,
        credit_score=450,
        loan_amount=100000.0,
        loan_tenure_months=240,
        existing_liabilities=0.0,
        location="Chicago, IL",
        application_timestamp=datetime(2026, 5, 25, 10, 0, 0),
    )
