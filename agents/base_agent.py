import os
import sys
from langchain_anthropic import ChatAnthropic
from config.settings import settings


def get_llm() -> ChatAnthropic:
    return ChatAnthropic(
        model=settings.claude_model,
        api_key=settings.anthropic_api_key,
        temperature=0,
    )


def get_server_script_path(filename: str) -> str:
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, "mcp_servers", filename)


def get_mcp_server_config(server_filename: str) -> dict:
    return {
        "command": sys.executable,
        "args": [get_server_script_path(server_filename)],
        "transport": "stdio",
    }
