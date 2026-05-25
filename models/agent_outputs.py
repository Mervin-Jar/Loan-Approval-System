from enum import Enum
from pydantic import BaseModel, Field


class DecisionClassification(str, Enum):
    APPROVED = "Approved"
    REJECTED = "Rejected"
    MANUAL_REVIEW = "Requires Manual Review"


class ApplicantProfileOutput(BaseModel):
    income_stability_score: float = Field(ge=0, le=100)
    employment_risk: str
    credit_history_summary: str
    completeness_flags: list[str] = Field(default_factory=list)


class FinancialRiskOutput(BaseModel):
    dti_ratio: float
    credit_score_risk_level: str
    loan_amount_risk: str
    anomalies_detected: list[str] = Field(default_factory=list)
    risk_reasoning: str


class LoanDecisionOutput(BaseModel):
    classification: DecisionClassification
    overall_risk_score: float = Field(ge=0, le=100)
    confidence_level: float = Field(ge=0.0, le=1.0)
    key_decision_factors: list[str] = Field(default_factory=list)
    explanation: str


class ComplianceActionOutput(BaseModel):
    action_taken: str
    notification_sent: bool
    case_id: str
    timestamp: str
    summary: str
