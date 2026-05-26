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

    if "Manually overridden" in result.get("explanation", ""):
        st.success("Decision overridden by manual reviewer")

    st.markdown("**Explanation**")
    st.info(result.get("explanation", ""))

    factors = result.get("key_decision_factors", [])
    if factors:
        st.markdown("**Key Decision Factors**")
        for factor in factors:
            st.markdown(f"- {factor}")

    if classification == "Requires Manual Review":
        _render_manual_review_checklist(result)

    with st.expander("Profile Analysis Details"):
        profile = result.get("profile_output", {})
        st.json(profile)

    with st.expander("Financial Risk Details"):
        risk = result.get("risk_output", {})
        st.json(risk)

    with st.expander("Compliance Summary"):
        compliance = result.get("compliance_output", {})
        st.json(compliance)


def _render_manual_review_checklist(result: dict) -> None:
    st.markdown("---")
    st.markdown("**Reviewer Checklist**")

    risk_score = result.get("overall_risk_score", 0)
    confidence = result.get("confidence_level", 0)
    profile = result.get("profile_output") or {}
    risk = result.get("risk_output") or {}

    checks = [
        (
            risk_score < 55,
            f"Risk score {risk_score:.1f}/100 is {'moderate — review carefully' if risk_score >= 55 else 'borderline acceptable'}",
        ),
        (
            confidence >= 0.65,
            f"AI confidence {confidence:.0%} — {'low, human judgment critical' if confidence < 0.65 else 'borderline, verify key factors'}",
        ),
        (
            (risk.get("dti_ratio") or 0) < 0.50,
            f"DTI ratio {(risk.get('dti_ratio') or 0):.0%} — {'elevated, verify repayment capacity' if (risk.get('dti_ratio') or 0) >= 0.43 else 'acceptable'}",
        ),
        (
            profile.get("employment_risk") != "High",
            f"Employment risk: {profile.get('employment_risk', 'N/A')} — {'verify income source stability' if profile.get('employment_risk') == 'High' else 'acceptable'}",
        ),
        (
            not (risk.get("anomalies_detected") or []),
            f"Anomalies: {', '.join(risk.get('anomalies_detected') or []) or 'None detected'}",
        ),
    ]

    for passed, label in checks:
        icon = "✅" if passed else "⚠️"
        st.markdown(f"{icon} {label}")

    if risk.get("anomalies_detected"):
        st.warning(f"Anomalies require manual verification before proceeding.")
