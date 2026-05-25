from models.loan_application import LoanApplication
from orchestration.graph_state import LoanWorkflowState
from orchestration.workflow import get_compiled_workflow


async def run_loan_workflow(application: LoanApplication) -> LoanWorkflowState:
    workflow = get_compiled_workflow()
    initial_state: LoanWorkflowState = {
        "application": application,
        "profile_output": None,
        "risk_output": None,
        "decision_output": None,
        "compliance_output": None,
        "agent_messages": [],
        "error": None,
    }
    final_state = await workflow.ainvoke(initial_state)
    return final_state
