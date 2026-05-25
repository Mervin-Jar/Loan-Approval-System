from fastmcp import FastMCP

mcp = FastMCP("DecisionSynthesis")


@mcp.tool()
def compute_risk_score(
    income_stability_score: float,
    dti_ratio: float,
    credit_score: int,
    anomaly_count: int,
) -> dict:
    """Compute a composite risk score 0–100. Higher = more risk."""
    credit_component = max(0, (850 - credit_score) / 550) * 40
    dti_component = min(dti_ratio / 0.6, 1.0) * 30
    stability_component = (1 - income_stability_score / 100) * 20
    anomaly_component = min(anomaly_count * 5, 10)

    risk_score = credit_component + dti_component + stability_component + anomaly_component
    return {"overall_risk_score": round(min(risk_score, 100), 2)}


@mcp.tool()
def compute_confidence(
    risk_score: float,
    dti_ratio: float,
    anomaly_count: int,
) -> dict:
    """Compute classification confidence level 0.0–1.0."""
    base = 0.95
    # reduce confidence when score is in grey zone 35–70
    if 35 < risk_score < 70:
        base -= 0.20
    if anomaly_count > 0:
        base -= 0.05 * anomaly_count
    if 0.38 < dti_ratio < 0.50:
        base -= 0.05
    confidence = max(0.40, min(base, 0.99))
    return {"confidence_level": round(confidence, 4)}


@mcp.tool()
def classify_application(risk_score: float, confidence_level: float) -> dict:
    """Classify loan application as Approved / Rejected / Requires Manual Review."""
    if risk_score <= 35 and confidence_level >= 0.75:
        classification = "Approved"
    elif risk_score >= 70 and confidence_level >= 0.75:
        classification = "Rejected"
    else:
        classification = "Requires Manual Review"
    return {"classification": classification}


@mcp.tool()
def extract_decision_factors(
    credit_score: int,
    dti_ratio: float,
    income_stability_score: float,
    employment_risk: str,
    loan_amount_risk: str,
    anomalies: list,
    classification: str,
) -> dict:
    """Extract the key decision factors and produce an explanation."""
    factors = []

    if credit_score >= 750:
        factors.append(f"Excellent credit score ({credit_score})")
    elif credit_score >= 700:
        factors.append(f"Good credit score ({credit_score})")
    elif credit_score < 650:
        factors.append(f"Below-average credit score ({credit_score})")

    if dti_ratio <= 0.30:
        factors.append(f"Low debt-to-income ratio ({dti_ratio:.1%})")
    elif dti_ratio > 0.43:
        factors.append(f"High debt-to-income ratio ({dti_ratio:.1%})")

    if income_stability_score >= 70:
        factors.append(f"Strong income stability ({income_stability_score:.0f}/100)")
    elif income_stability_score < 40:
        factors.append(f"Weak income stability ({income_stability_score:.0f}/100)")

    if employment_risk == "High":
        factors.append("High employment risk")

    if loan_amount_risk in ("High", "Very High"):
        factors.append(f"{loan_amount_risk} loan-to-income ratio")

    for anomaly in anomalies:
        factors.append(f"Anomaly: {anomaly}")

    explanation = (
        f"Application classified as '{classification}'. "
        f"Key factors: {'; '.join(factors) if factors else 'standard profile'}."
    )

    return {"key_decision_factors": factors, "explanation": explanation}


if __name__ == "__main__":
    mcp.run(transport="stdio")
