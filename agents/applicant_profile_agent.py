import json
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent
from models.loan_application import LoanApplication
from models.agent_outputs import ApplicantProfileOutput
from agents.base_agent import get_llm, get_mcp_server_config

SYSTEM_PROMPT = """You are the Applicant Profile Agent for a loan approval system.
Your job is to evaluate the applicant's profile using the available tools.

You MUST call ALL of the following tools:
1. get_income_stability — with annual_income, employment_type, age
2. assess_employment_risk — with employment_type
3. summarize_credit_history — with credit_score, existing_liabilities, annual_income
4. check_application_completeness — with the full application as a JSON string

After calling all tools, respond with a JSON object containing EXACTLY these keys:
{
  "income_stability_score": <float 0-100>,
  "employment_risk": "<Low|Medium|High>",
  "credit_history_summary": "<string>",
  "completeness_flags": [<list of strings>]
}
"""


async def run_applicant_profile_agent(application: LoanApplication) -> ApplicantProfileOutput:
    app_dict = application.model_dump(mode="json")
    # Convert datetime to string for JSON serialisation
    app_dict["application_timestamp"] = str(app_dict["application_timestamp"])

    user_message = f"""Evaluate this loan applicant's profile:
{json.dumps(app_dict, indent=2)}

Call all required tools and return the structured JSON result."""

    async with MultiServerMCPClient(
        {"ApplicantDB": get_mcp_server_config("applicant_db_server.py")}
    ) as client:
        tools = client.get_tools()
        agent = create_react_agent(get_llm(), tools, prompt=SYSTEM_PROMPT)
        result = await agent.ainvoke({"messages": [("human", user_message)]})

    last_message = result["messages"][-1].content
    # Extract JSON from the agent response
    if isinstance(last_message, list):
        last_message = " ".join(
            block.get("text", "") if isinstance(block, dict) else str(block)
            for block in last_message
        )

    start = last_message.find("{")
    end = last_message.rfind("}") + 1
    data = json.loads(last_message[start:end])
    return ApplicantProfileOutput(**data)
