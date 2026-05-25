from pydantic import BaseModel
from models.loan_application import LoanApplication
from models.agent_outputs import (
    ApplicantProfileOutput,
    FinancialRiskOutput,
    LoanDecisionOutput,
    ComplianceActionOutput,
)


class LoanApplicationRequest(BaseModel):
    application: LoanApplication


class LoanApplicationResponse(BaseModel):
    case_id: str
    classification: str
    overall_risk_score: float
    confidence_level: float
    key_decision_factors: list[str]
    explanation: str
    profile_output: ApplicantProfileOutput
    risk_output: FinancialRiskOutput
    decision_output: LoanDecisionOutput
    compliance_output: ComplianceActionOutput


class HealthResponse(BaseModel):
    status: str
    version: str = "1.0.0"
