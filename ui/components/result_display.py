import streamlit as st


DECISION_STYLES = {
    "Approved": {"color": "#1a7a3c", "bg": "#d4edda", "icon": "✅"},
    "Rejected": {"color": "#721c24", "bg": "#f8d7da", "icon": "❌"},
    "Requires Manual Review": {"color": "#856404", "bg": "#fff3cd", "icon": "⚠️"},
}


def render_decision_card(result: dict) -> None:
    classification = result.get("classification", "Unknown")
    style = DECISION_STYLES.get(classification, {"color": "#333", "bg": "#eee", "icon": "❓"})

    st.markdown(
        f"""
        <div style="background-color:{style['bg']};border-left:5px solid {style['color']};
             padding:1.2rem;border-radius:6px;margin-top:1rem;">
          <h3 style="color:{style['color']};margin:0">{style['icon']} {classification}</h3>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns(3)
    col1.metric("Risk Score", f"{result.get('overall_risk_score', 0):.1f} / 100")
    col2.metric("Confidence", f"{result.get('confidence_level', 0):.0%}")
    col3.metric("Case ID", result.get("case_id", "N/A"))

    st.markdown("**Explanation**")
    st.info(result.get("explanation", ""))

    factors = result.get("key_decision_factors", [])
    if factors:
        st.markdown("**Key Decision Factors**")
        for factor in factors:
            st.markdown(f"- {factor}")

    with st.expander("Profile Analysis Details"):
        profile = result.get("profile_output", {})
        st.json(profile)

    with st.expander("Financial Risk Details"):
        risk = result.get("risk_output", {})
        st.json(risk)

    with st.expander("Compliance Summary"):
        compliance = result.get("compliance_output", {})
        st.json(compliance)
