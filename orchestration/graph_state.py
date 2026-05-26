from typing import Annotated, Optional
import operator
from typing_extensions import TypedDict
from models.loan_application import LoanApplication
from models.agent_outputs import (
    ApplicantProfileOutput,
    FinancialRiskOutput,
    LoanDecisionOutput,
    ComplianceActionOutput,
)


class LoanWorkflowState(TypedDict):
    application: LoanApplication
    profile_output: Optional[ApplicantProfileOutput]
    risk_output: Optional[FinancialRiskOutput]
    decision_output: Optional[LoanDecisionOutput]
    compliance_output: Optional[ComplianceActionOutput]
    agent_messages: Annotated[list[str], operator.add]
    error: Annotated[Optional[str], lambda a, b: a if a is not None else b]
