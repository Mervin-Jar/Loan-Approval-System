from langgraph.graph import StateGraph, START, END
from orchestration.graph_state import LoanWorkflowState
from agents.applicant_profile_agent import run_applicant_profile_agent
from agents.financial_risk_agent import run_financial_risk_agent
from agents.loan_decision_agent import run_loan_decision_agent
from agents.compliance_action_agent import run_compliance_action_agent


async def applicant_profile_node(state: LoanWorkflowState) -> dict:
    try:
        output = await run_applicant_profile_agent(state["application"])
        return {
            "profile_output": output,
            "agent_messages": [f"[ApplicantProfileAgent] income_stability={output.income_stability_score}, employment_risk={output.employment_risk}"],
        }
    except Exception as e:
        return {"error": f"ApplicantProfileAgent failed: {e}", "agent_messages": []}


async def financial_risk_node(state: LoanWorkflowState) -> dict:
    if state.get("error"):
        return {}
    try:
        output = await run_financial_risk_agent(state["application"])
        return {
            "risk_output": output,
            "agent_messages": [f"[FinancialRiskAgent] dti={output.dti_ratio:.2%}, credit_risk={output.credit_score_risk_level}"],
        }
    except Exception as e:
        return {"error": f"FinancialRiskAgent failed: {e}", "agent_messages": []}


async def loan_decision_node(state: LoanWorkflowState) -> dict:
    if state.get("error"):
        return {}
    try:
        output = await run_loan_decision_agent(
            state["application"], state["profile_output"], state["risk_output"]
        )
        return {
            "decision_output": output,
            "agent_messages": [f"[LoanDecisionAgent] classification={output.classification.value}, risk_score={output.overall_risk_score}"],
        }
    except Exception as e:
        return {"error": f"LoanDecisionAgent failed: {e}", "agent_messages": []}


async def compliance_action_node(state: LoanWorkflowState) -> dict:
    if state.get("error"):
        return {}
    try:
        output = await run_compliance_action_agent(state["application"], state["decision_output"])
        return {
            "compliance_output": output,
            "agent_messages": [f"[ComplianceAgent] case_id={output.case_id}, action={output.action_taken}"],
        }
    except Exception as e:
        return {"error": f"ComplianceAgent failed: {e}", "agent_messages": []}


def build_workflow():
    graph = StateGraph(LoanWorkflowState)

    graph.add_node("applicant_profile", applicant_profile_node)
    graph.add_node("financial_risk", financial_risk_node)
    graph.add_node("loan_decision", loan_decision_node)
    graph.add_node("compliance_action", compliance_action_node)

    graph.add_edge(START, "applicant_profile")
    graph.add_edge(START, "financial_risk")
    graph.add_edge("applicant_profile", "loan_decision")
    graph.add_edge("financial_risk", "loan_decision")
    graph.add_edge("loan_decision", "compliance_action")
    graph.add_edge("compliance_action", END)

    return graph.compile()


_compiled_workflow = None


def get_compiled_workflow():
    global _compiled_workflow
    if _compiled_workflow is None:
        _compiled_workflow = build_workflow()
    return _compiled_workflow
