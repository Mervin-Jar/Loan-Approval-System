import json
from fastmcp import FastMCP

mcp = FastMCP("ApplicantDB")

EMPLOYMENT_WEIGHTS = {
    "salaried": 1.0,
    "self_employed": 0.7,
    "contract": 0.6,
    "unemployed": 0.0,
    "retired": 0.8,
}

EMPLOYMENT_RISK_MAP = {
    "salaried": "Low",
    "self_employed": "Medium",
    "contract": "Medium",
    "unemployed": "High",
    "retired": "Low",
}


@mcp.tool()
def get_income_stability(annual_income: float, employment_type: str, age: int) -> dict:
    """Compute an income stability score from 0 to 100."""
    weight = EMPLOYMENT_WEIGHTS.get(employment_type.lower(), 0.5)
    base = min(annual_income / 100_000, 1.0) * 100
    score = base * weight
    # slight boost for prime working age 28–55
    if 28 <= age <= 55:
        score = min(score * 1.05, 100.0)
    return {"income_stability_score": round(score, 2)}


@mcp.tool()
def assess_employment_risk(employment_type: str) -> dict:
    """Return Low / Medium / High employment risk label."""
    risk = EMPLOYMENT_RISK_MAP.get(employment_type.lower(), "High")
    return {"employment_risk": risk}


@mcp.tool()
def summarize_credit_history(
    credit_score: int, existing_liabilities: float, annual_income: float
) -> dict:
    """Produce a human-readable credit history summary."""
    if credit_score >= 750:
        quality = "excellent"
    elif credit_score >= 700:
        quality = "good"
    elif credit_score >= 650:
        quality = "fair"
    elif credit_score >= 600:
        quality = "poor"
    else:
        quality = "very poor"

    monthly_income = annual_income / 12
    liability_ratio = (existing_liabilities / monthly_income * 100) if monthly_income > 0 else 0

    summary = (
        f"Credit score of {credit_score} indicates {quality} credit standing. "
        f"Existing monthly liabilities represent {liability_ratio:.1f}% of monthly income."
    )
    return {"credit_history_summary": summary}


@mcp.tool()
def check_application_completeness(application_json: str) -> dict:
    """Check for missing or suspicious fields in the loan application JSON."""
    flags = []
    try:
        app = json.loads(application_json)
    except json.JSONDecodeError:
        return {"completeness_flags": ["Invalid JSON payload"]}

    required_fields = [
        "applicant_id", "age", "annual_income", "employment_type",
        "credit_score", "loan_amount", "loan_tenure_months", "location",
    ]
    for field in required_fields:
        if field not in app or app[field] is None:
            flags.append(f"Missing required field: {field}")

    if app.get("annual_income", 0) <= 0:
        flags.append("Annual income must be positive")
    if app.get("loan_amount", 0) > 10 * app.get("annual_income", 1):
        flags.append("Loan amount exceeds 10x annual income — unusual")
    if app.get("age", 0) < 18:
        flags.append("Applicant is under minimum age of 18")

    return {"completeness_flags": flags}


if __name__ == "__main__":
    mcp.run(transport="stdio")
