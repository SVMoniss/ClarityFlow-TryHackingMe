from fastapi import APIRouter

from backend.app.schemas.request import AnalyzeRequest, ScopeCheckRequest
from backend.app.schemas.response import AnalyzeResponse, ScopeCheckResponse
from backend.app.services.analysis_service import (
    analyze_project_text,
    evaluate_scope_creep,
)

router = APIRouter()


@router.get("/health")
def health_check():
    return {"status": "ok", "service": "ClarityFlow API"}


@router.post("/analyze", response_model=AnalyzeResponse)
def analyze_endpoint(payload: AnalyzeRequest):
    return analyze_project_text(payload)


@router.post("/scope-check", response_model=ScopeCheckResponse)
def scope_check_endpoint(payload: ScopeCheckRequest):
    return evaluate_scope_creep(payload)
