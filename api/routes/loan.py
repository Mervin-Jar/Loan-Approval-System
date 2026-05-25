from fastapi import APIRouter, HTTPException, Depends
from models.api_schemas import LoanApplicationRequest, LoanApplicationResponse
from api.dependencies import get_workflow_runner

router = APIRouter(prefix="/loan", tags=["loan"])


@router.post("/apply", response_model=LoanApplicationResponse)
async def apply_for_loan(
    request: LoanApplicationRequest,
    run_workflow=Depends(get_workflow_runner),
):
    state = await run_workflow(request.application)

    if state.get("error"):
        raise HTTPException(status_code=500, detail=state["error"])

    if not all([state.get("decision_output"), state.get("compliance_output")]):
        raise HTTPException(status_code=500, detail="Workflow did not complete successfully")

    decision = state["decision_output"]
    compliance = state["compliance_output"]

    return LoanApplicationResponse(
        case_id=compliance.case_id,
        classification=decision.classification.value,
        overall_risk_score=decision.overall_risk_score,
        confidence_level=decision.confidence_level,
        key_decision_factors=decision.key_decision_factors,
        explanation=decision.explanation,
        profile_output=state["profile_output"],
        risk_output=state["risk_output"],
        decision_output=decision,
        compliance_output=compliance,
    )


@router.get("/status/{case_id}")
async def get_loan_status(case_id: str):
    return {
        "case_id": case_id,
        "message": "Status lookup not yet persisted — see response from /loan/apply",
    }
