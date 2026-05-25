import json
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent
from models.loan_application import LoanApplication
from models.agent_outputs import ApplicantProfileOutput, FinancialRiskOutput
from agents.base_agent import get_llm, get_mcp_server_config

SYSTEM_PROMPT = """You are the Financial Risk Analysis Agent for a loan approval system.
Your job is to assess financial risk using the available tools.

You MUST call ALL of the following tools in order:
1. calculate_dti_ratio — compute debt-to-income ratio
2. score_credit_risk — assess credit score risk level
3. assess_loan_amount_risk — evaluate loan amount vs income
4. detect_anomalies — identify any suspicious patterns
5. generate_risk_reasoning — synthesize overall risk narrative

After calling all tools, respond with a JSON object containing EXACTLY these keys:
{
  "dti_ratio": <float>,
  "credit_score_risk_level": "<Low|Medium|High|Very High>",
  "loan_amount_risk": "<Low|Medium|High|Very High>",
  "anomalies_detected": [<list of strings>],
  "risk_reasoning": "<string>"
}
"""


async def run_financial_risk_agent(
    application: LoanApplication,
    profile_output: ApplicantProfileOutput,
) -> FinancialRiskOutput:
    user_message = f"""Perform financial risk analysis for this application:

Applicant ID: {application.applicant_id}
Annual Income: ${application.annual_income:,.2f}
Loan Amount: ${application.loan_amount:,.2f}
Loan Tenure: {application.loan_tenure_months} months
Existing Liabilities (monthly): ${application.existing_liabilities:,.2f}
Credit Score: {application.credit_score}
Employment Type: {application.employment_type.value}
Age: {application.age}
Income Stability Score (from profile agent): {profile_output.income_stability_score}

Call all required tools and return the structured JSON result."""

    async with MultiServerMCPClient(
        {"RiskRulesDB": get_mcp_server_config("risk_rules_server.py")}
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
    return FinancialRiskOutput(**data)
