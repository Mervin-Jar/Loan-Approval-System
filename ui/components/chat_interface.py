import streamlit as st


def init_chat_history():
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": (
                    "Welcome to the AI Loan Approval System! "
                    "Please fill in the application form on the left sidebar and click **Submit Application** to begin analysis."
                ),
            }
        ]


def render_chat_history():
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            if isinstance(msg.get("content"), str):
                st.markdown(msg["content"])
            elif msg.get("type") == "result":
                from ui.components.result_display import render_decision_card
                render_decision_card(msg["data"])


def add_message(role: str, content: str):
    st.session_state.messages.append({"role": role, "content": content})


def add_result_message(data: dict):
    st.session_state.messages.append({"role": "assistant", "type": "result", "data": data})
