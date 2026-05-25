import pytest
from pydantic import ValidationError
from models.loan_application import LoanApplication, EmploymentType
from models.agent_outputs import (
    ApplicantProfileOutput,
    FinancialRiskOutput,
    LoanDecisionOutput,
    ComplianceActionOutput,
    DecisionClassification,
)


def test_valid_loan_application(good_application):
    assert good_application.applicant_id == "APP-000001"
    assert good_application.credit_score == 720


def test_invalid_applicant_id():
    with pytest.raises(ValidationError):
        LoanApplication(
            applicant_id="BADID",
            age=30,
            annual_income=50000,
            employment_type=EmploymentType.SALARIED,
            credit_score=700,
            loan_amount=100000,
            loan_tenure_months=60,
            location="NYC",
        )


def test_credit_score_bounds():
    with pytest.raises(ValidationError):
        LoanApplication(
            applicant_id="APP-000001",
            age=30,
            annual_income=50000,
            employment_type=EmploymentType.SALARIED,
            credit_score=900,
            loan_amount=100000,
            loan_tenure_months=60,
            location="NYC",
        )


def test_loan_amount_ceiling():
    with pytest.raises(ValidationError):
        LoanApplication(
            applicant_id="APP-000001",
            age=30,
            annual_income=50000,
            employment_type=EmploymentType.SALARIED,
            credit_score=700,
            loan_amount=15_000_000,
            loan_tenure_months=60,
            location="NYC",
        )


def test_applicant_profile_output():
    out = ApplicantProfileOutput(
        income_stability_score=72.5,
        employment_risk="Low",
        credit_history_summary="Good credit",
        completeness_flags=[],
    )
    assert out.income_stability_score == 72.5


def test_loan_decision_output_classification():
    out = LoanDecisionOutput(
        classification=DecisionClassification.APPROVED,
        overall_risk_score=25.0,
        confidence_level=0.90,
        key_decision_factors=["Good credit score"],
        explanation="Approved based on strong credit profile",
    )
    assert out.classification == DecisionClassification.APPROVED
