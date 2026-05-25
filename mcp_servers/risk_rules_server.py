from fastmcp import FastMCP

mcp = FastMCP("RiskRulesDB")


@mcp.tool()
def calculate_dti_ratio(existing_liabilities: float, annual_income: float, loan_amount: float, loan_tenure_months: int) -> dict:
    """Calculate the debt-to-income ratio including new loan obligation."""
    monthly_income = annual_income / 12
    monthly_loan_payment = loan_amount / loan_tenure_months if loan_tenure_months > 0 else 0
    total_monthly_debt = existing_liabilities + monthly_loan_payment
    dti = (total_monthly_debt / monthly_income) if monthly_income > 0 else 1.0
    return {"dti_ratio": round(dti, 4)}


@mcp.tool()
def score_credit_risk(credit_score: int) -> dict:
    """Return a credit score risk level: Low / Medium / High / Very High."""
    if credit_score >= 750:
        level = "Low"
    elif credit_score >= 700:
        level = "Medium"
    elif credit_score >= 650:
        level = "High"
    else:
        level = "Very High"
    return {"credit_score_risk_level": level}


@mcp.tool()
def assess_loan_amount_risk(loan_amount: float, annual_income: float) -> dict:
    """Classify loan amount risk based on loan-to-income ratio."""
    lti = loan_amount / annual_income if annual_income > 0 else 99
    if lti <= 3.0:
        risk = "Low"
    elif lti <= 5.0:
        risk = "Medium"
    elif lti <= 8.0:
        risk = "High"
    else:
        risk = "Very High"
    return {"loan_amount_risk": risk, "loan_to_income_ratio": round(lti, 2)}


@mcp.tool()
def detect_anomalies(
    age: int,
    annual_income: float,
    loan_amount: float,
    credit_score: int,
    employment_type: str,
    existing_liabilities: float,
) -> dict:
    """Detect anomalous patterns in the loan application data."""
    anomalies = []

    if employment_type.lower() == "unemployed" and loan_amount > 50_000:
        anomalies.append("Unemployed applicant requesting substantial loan")

    if credit_score < 500 and loan_amount > 200_000:
        anomalies.append("Very low credit score with high loan amount")

    monthly_income = annual_income / 12
    if existing_liabilities > monthly_income * 0.6:
        anomalies.append("Existing liabilities exceed 60% of monthly income")

    if age > 70 and loan_amount / max(annual_income, 1) > 5:
        anomalies.append("Elderly applicant with high loan-to-income ratio")

    if annual_income > 500_000 and loan_amount < 10_000:
        anomalies.append("Very high income applicant requesting minimal loan — verify purpose")

    return {"anomalies_detected": anomalies}


@mcp.tool()
def generate_risk_reasoning(
    dti_ratio: float,
    credit_score_risk_level: str,
    loan_amount_risk: str,
    anomalies: list,
) -> dict:
    """Synthesize a risk reasoning narrative from the individual risk signals."""
    parts = [
        f"DTI ratio of {dti_ratio:.1%} is {'acceptable' if dti_ratio < 0.43 else 'elevated'}.",
        f"Credit score risk is {credit_score_risk_level}.",
        f"Loan amount risk is {loan_amount_risk}.",
    ]
    if anomalies:
        parts.append(f"Anomalies detected: {'; '.join(anomalies)}.")
    else:
        parts.append("No anomalies detected.")

    reasoning = " ".join(parts)
    return {"risk_reasoning": reasoning}


if __name__ == "__main__":
    mcp.run(transport="stdio")
