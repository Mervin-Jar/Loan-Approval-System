import json
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent
from models.loan_application import LoanApplication
from models.agent_outputs import LoanDecisionOutput, ComplianceActionOutput
from agents.base_agent import get_llm, get_mcp_server_config

SYSTEM_PROMPT = """You are the Compliance & Action Orchestrator Agent for a loan approval system.
Your job is to execute the appropriate notification and generate a case summary.

Based on the classification:
- If "Approved": call send_approval_notification, then generate_case_summary
- If "Rejected": call send_rejection_notification, then generate_case_summary
- If "Requires Manual Review": call send_manual_review_alert, then generate_case_summary

After calling the tools, respond with a JSON object containing EXACTLY these keys:
{
  "action_taken": "<string>",
  "notification_sent": <true|false>,
  "case_id": "<string>",
  "timestamp": "<ISO timestamp string>",
  "summary": "<string>"
}
"""


async def run_compliance_action_agent(
    application: LoanApplication,
    decision_output: LoanDecisionOutput,
) -> ComplianceActionOutput:
    user_message = f"""Execute compliance actions for this loan decision:

Applicant ID: {application.applicant_id}
Loan Amount: ${application.loan_amount:,.2f}

Decision Results:
- Classification: {decision_output.classification.value}
- Overall Risk Score: {decision_output.overall_risk_score}
- Confidence Level: {decision_output.confidence_level}
- Key Decision Factors: {decision_output.key_decision_factors}
- Explanation: {decision_output.explanation}

Call the appropriate notification tool based on the classification, then call generate_case_summary.
Return the structured JSON result from the notification tool (case_id, timestamp, summary, etc.)."""

    async with MultiServerMCPClient(
        {"NotificationSystem": get_mcp_server_config("notification_server.py")}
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
    return ComplianceActionOutput(**data)
