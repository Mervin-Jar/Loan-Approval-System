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

if st.session_state.get("manual_review_pending"):
    st.divider()
    st.markdown("### 🔍 Manual Review Required")
    st.warning(
        "The AI system could not reach a high-confidence automated decision. "
        "Please review the analysis above and make the final call."
    )
    col_approve, col_reject, col_spacer = st.columns([1, 1, 3])
    with col_approve:
        if st.button("✅ Approve", type="primary", use_container_width=True, key="main_approve"):
            for msg in reversed(st.session_state.messages):
                if msg.get("type") == "result":
                    msg["data"]["classification"] = "Approved"
                    msg["data"]["explanation"] = (
                        "Manually overridden to **Approved** by reviewer. "
                        "Original AI classification was Requires Manual Review."
                    )
                    if msg["data"].get("compliance_output"):
                        msg["data"]["compliance_output"]["action_taken"] = "Manual review override: Approved"
                    break
            st.session_state.manual_review_pending = False
            st.rerun()
    with col_reject:
        if st.button("❌ Reject", use_container_width=True, key="main_reject"):
            for msg in reversed(st.session_state.messages):
                if msg.get("type") == "result":
                    msg["data"]["classification"] = "Rejected"
                    msg["data"]["explanation"] = (
                        "Manually overridden to **Rejected** by reviewer. "
                        "Original AI classification was Requires Manual Review."
                    )
                    if msg["data"].get("compliance_output"):
                        msg["data"]["compliance_output"]["action_taken"] = "Manual review override: Rejected"
                    break
            st.session_state.manual_review_pending = False
            st.rerun()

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
                if result.get("classification") == "Requires Manual Review":
                    st.session_state.manual_review_pending = True
                st.rerun()
            except Exception as e:
                error_msg = f"An error occurred while processing the application: {str(e)}"
                add_message("assistant", f"Error: {error_msg}")
                st.error(error_msg)
                st.rerun()
