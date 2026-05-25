import uuid
from datetime import datetime
from fastmcp import FastMCP

mcp = FastMCP("NotificationSystem")


def _make_case_id() -> str:
    return f"CASE-{uuid.uuid4().hex[:8].upper()}"


def _now() -> str:
    return datetime.utcnow().isoformat() + "Z"


@mcp.tool()
def send_approval_notification(applicant_id: str, loan_amount: float, explanation: str) -> dict:
    """Send an approval notification and return action details."""
    case_id = _make_case_id()
    summary = (
        f"Loan application {applicant_id} has been APPROVED for ${loan_amount:,.2f}. "
        f"Approval rationale: {explanation}"
    )
    return {
        "action_taken": "Approval notification sent",
        "notification_sent": True,
        "case_id": case_id,
        "timestamp": _now(),
        "summary": summary,
    }


@mcp.tool()
def send_rejection_notification(applicant_id: str, explanation: str) -> dict:
    """Send a rejection notification and return action details."""
    case_id = _make_case_id()
    summary = (
        f"Loan application {applicant_id} has been REJECTED. "
        f"Rejection reason: {explanation}"
    )
    return {
        "action_taken": "Rejection notification sent",
        "notification_sent": True,
        "case_id": case_id,
        "timestamp": _now(),
        "summary": summary,
    }


@mcp.tool()
def send_manual_review_alert(applicant_id: str, risk_score: float, explanation: str) -> dict:
    """Escalate to manual review team and return action details."""
    case_id = _make_case_id()
    summary = (
        f"Loan application {applicant_id} flagged for MANUAL REVIEW "
        f"(risk score: {risk_score:.1f}). Reason: {explanation}"
    )
    return {
        "action_taken": "Manual review alert sent to underwriting team",
        "notification_sent": True,
        "case_id": case_id,
        "timestamp": _now(),
        "summary": summary,
    }


@mcp.tool()
def generate_case_summary(
    applicant_id: str,
    classification: str,
    risk_score: float,
    confidence_level: float,
    key_factors: list,
) -> dict:
    """Generate a concise audit-ready case summary."""
    case_id = _make_case_id()
    factors_text = "; ".join(key_factors) if key_factors else "N/A"
    summary = (
        f"[{case_id}] Applicant {applicant_id} — Decision: {classification} | "
        f"Risk: {risk_score:.1f}/100 | Confidence: {confidence_level:.0%} | "
        f"Factors: {factors_text}"
    )
    return {
        "action_taken": "Case summary generated",
        "notification_sent": False,
        "case_id": case_id,
        "timestamp": _now(),
        "summary": summary,
    }


if __name__ == "__main__":
    mcp.run(transport="stdio")
