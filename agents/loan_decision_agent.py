import json
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent
from models.loan_application import LoanApplication
from models.agent_outputs import (
    ApplicantProfileOutput,
    FinancialRiskOutput,
    LoanDecisionOutput,
)
from agents.base_agent import get_llm, get_mcp_server_config

SYSTEM_PROMPT = """You are the Loan Decision Agent for a loan approval system.
Your job is to synthesize all prior analysis into a final decision using the available tools.

You MUST call ALL of the following tools in order:
1. compute_risk_score — calculate composite risk score 0–100
2. compute_confidence — determine confidence level 0.0–1.0
3. classify_application — classify as Approved / Rejected / Requires Manual Review
4. extract_decision_factors — extract key factors and generate explanation

After calling all tools, respond with a JSON object containing EXACTLY these keys:
{
  "classification": "<Approved|Rejected|Requires Manual Review>",
  "overall_risk_score": <float 0-100>,
  "confidence_level": <float 0.0-1.0>,
  "key_decision_factors": [<list of strings>],
  "explanation": "<string>"
}
"""


async def run_loan_decision_agent(
    application: LoanApplication,
    profile_output: ApplicantProfileOutput,
    risk_output: FinancialRiskOutput,
) -> LoanDecisionOutput:
    user_message = f"""Make the final loan decision based on all analysis:

Applicant ID: {application.applicant_id}
Credit Score: {application.credit_score}
Loan Amount: ${application.loan_amount:,.2f}
Annual Income: ${application.annual_income:,.2f}
Employment Type: {application.employment_type.value}

Profile Analysis Results:
- Income Stability Score: {profile_output.income_stability_score}
- Employment Risk: {profile_output.employment_risk}
- Credit History: {profile_output.credit_history_summary}
- Completeness Flags: {profile_output.completeness_flags}

Financial Risk Analysis Results:
- DTI Ratio: {risk_output.dti_ratio}
- Credit Score Risk Level: {risk_output.credit_score_risk_level}
- Loan Amount Risk: {risk_output.loan_amount_risk}
- Anomalies Detected: {risk_output.anomalies_detected}
- Risk Reasoning: {risk_output.risk_reasoning}

Call all required tools and return the structured JSON result."""

    async with MultiServerMCPClient(
        {"DecisionSynthesis": get_mcp_server_config("decision_synthesis_server.py")}
    ) as client:
        tools = client.get_tools()
        agent = create_react_agent(get_llm(), tools, prompt=SYSTEM_PROMPT)
        result = await agent.ainvoke({"messages": [("human", user_message)]})

    last_message = result["messages"][-1].content
    if isinstance(last_message, list):
        last_message = " ".join(
            block.get("text", "") if isinstance(block, dict) else str(block)
            for block in last_message
        )

    start = last_message.find("{")
    end = last_message.rfind("}") + 1
    data = json.loads(last_message[start:end])
    return LoanDecisionOutput(**data)
