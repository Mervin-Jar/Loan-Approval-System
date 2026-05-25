import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
from ui.components.application_form import render_application_form
from ui.components.chat_interface import (
    init_chat_history,
    render_chat_history,
    add_message,
    add_result_message,
)
from ui.api_client import submit_loan_application_sync

st.set_page_config(
    page_title="AI Loan Approval System",
    page_icon="🏦",
    layout="wide",
)

st.title("🏦 Agentic AI Loan Approval System")
st.caption("Powered by Claude Sonnet 4.6 · LangGraph · FastMCP")

init_chat_history()

form_data = render_application_form()

render_chat_history()

if form_data:
    applicant_id = form_data["application"]["applicant_id"]
    loan_amount = form_data["application"]["loan_amount"]

    add_message(
        "user",
        f"Loan application submitted for **{applicant_id}** — requesting **${loan_amount:,.2f}**.",
    )

    with st.chat_message("assistant"):
        with st.spinner("Analysing application across 4 AI agents..."):
            try:
                result = submit_loan_application_sync(form_data)
                add_message(
                    "assistant",
                    f"Analysis complete. Here is the decision for case **{result.get('case_id')}**:",
                )
                add_result_message(result)
                st.rerun()
            except Exception as e:
                error_msg = f"An error occurred while processing the application: {str(e)}"
                add_message("assistant", f"Error: {error_msg}")
                st.error(error_msg)
                st.rerun()
