import json
import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def test_income_stability_salaried():
    from mcp_servers.applicant_db_server import get_income_stability
    result = get_income_stability(100000.0, "salaried", 35)
    assert "income_stability_score" in result
    assert 0 <= result["income_stability_score"] <= 100


def test_income_stability_unemployed():
    from mcp_servers.applicant_db_server import get_income_stability
    result = get_income_stability(10000.0, "unemployed", 40)
    assert result["income_stability_score"] == 0.0


def test_employment_risk_labels():
    from mcp_servers.applicant_db_server import assess_employment_risk
    assert assess_employment_risk("salaried")["employment_risk"] == "Low"
    assert assess_employment_risk("unemployed")["employment_risk"] == "High"
    assert assess_employment_risk("self_employed")["employment_risk"] == "Medium"


def test_check_completeness_missing_field():
    from mcp_servers.applicant_db_server import check_application_completeness
    payload = json.dumps({"applicant_id": "APP-000001", "age": 30})
    result = check_application_completeness(payload)
    assert any("Missing" in flag for flag in result["completeness_flags"])


def test_dti_ratio_calculation():
    from mcp_servers.risk_rules_server import calculate_dti_ratio
    result = calculate_dti_ratio(
        existing_liabilities=500.0,
        annual_income=60000.0,
        loan_amount=120000.0,
        loan_tenure_months=120,
    )
    assert "dti_ratio" in result
    assert result["dti_ratio"] > 0


def test_credit_risk_levels():
    from mcp_servers.risk_rules_server import score_credit_risk
    assert score_credit_risk(780)["credit_score_risk_level"] == "Low"
    assert score_credit_risk(720)["credit_score_risk_level"] == "Medium"
    assert score_credit_risk(660)["credit_score_risk_level"] == "High"
    assert score_credit_risk(580)["credit_score_risk_level"] == "Very High"


def test_anomaly_unemployed_large_loan():
    from mcp_servers.risk_rules_server import detect_anomalies
    result = detect_anomalies(
        age=35,
        annual_income=10000.0,
        loan_amount=300000.0,
        credit_score=600,
        employment_type="unemployed",
        existing_liabilities=0.0,
    )
    assert any("unemployed" in a.lower() for a in result["anomalies_detected"])


def test_classify_approved():
    from mcp_servers.decision_synthesis_server import classify_application
    result = classify_application(risk_score=20.0, confidence_level=0.90)
    assert result["classification"] == "Approved"


def test_classify_rejected():
    from mcp_servers.decision_synthesis_server import classify_application
    result = classify_application(risk_score=80.0, confidence_level=0.88)
    assert result["classification"] == "Rejected"


def test_classify_manual_review():
    from mcp_servers.decision_synthesis_server import classify_application
    result = classify_application(risk_score=50.0, confidence_level=0.65)
    assert result["classification"] == "Requires Manual Review"


def test_approval_notification():
    from mcp_servers.notification_server import send_approval_notification
    result = send_approval_notification("APP-000001", 200000.0, "Strong credit profile")
    assert result["notification_sent"] is True
    assert result["case_id"].startswith("CASE-")


def test_rejection_notification():
    from mcp_servers.notification_server import send_rejection_notification
    result = send_rejection_notification("APP-000002", "High DTI and low credit score")
    assert result["notification_sent"] is True
