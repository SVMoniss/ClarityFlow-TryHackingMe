import re
from typing import Set

from ai.pipeline import run_analysis_pipeline
from backend.app.schemas.request import AnalyzeRequest, ScopeCheckRequest
from backend.app.schemas.response import (
    AnalyzeResponse,
    ClarificationOut,
    ConflictOut,
    RequirementOut,
    ScopeCheckResponse,
)

_STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "from", "into", "will", "must",
    "should", "can", "could", "able", "need", "needs", "want", "also", "have",
    "has", "are", "was", "were", "use", "using", "via", "per", "all", "any",
    "new", "add", "system", "app", "application", "users", "user",
}

_HIGH_RISK_RE = re.compile(
    r"\b(database|migration|payment|auth|authentication|security|integration|api|mobile|ios|android)\b",
    re.IGNORECASE,
)


def _tokenize(text: str) -> Set[str]:
    tokens = set(re.findall(r"[a-z0-9]{3,}", (text or "").lower()))
    return {t for t in tokens if t not in _STOPWORDS}


def analyze_project_text(payload: AnalyzeRequest) -> AnalyzeResponse:
    res = run_analysis_pipeline(payload.project_name, payload.raw_text)
    return AnalyzeResponse(
        project_name=res.project_name,
        client_name=payload.client_name,
        requirements=[
            RequirementOut(
                code=r.code,
                title=r.title,
                description=r.description,
                category=r.category,
                status=r.status,
                priority=r.priority,
                evidence_quote=r.evidence_quote,
                ambiguous_terms=r.ambiguous_terms,
                auto_downgraded=r.auto_downgraded,
            )
            for r in res.requirements
        ],
        conflicts=[
            ConflictOut(
                title=c.title,
                statement_a=c.statement_a,
                statement_b=c.statement_b,
                explanation=c.explanation,
                severity=c.severity,
            )
            for c in res.conflicts
        ],
        clarification_questions=[
            ClarificationOut(
                category=q.category,
                question=q.question,
                priority=q.priority,
            )
            for q in res.clarification_questions
        ],
        project_brief=res.project_brief,
        missing_areas=res.missing_areas,
        analysis_mode=res.analysis_mode,
    )


def evaluate_scope_creep(payload: ScopeCheckRequest) -> ScopeCheckResponse:
    req_tokens = _tokenize(payload.new_request)
    best_overlap = 0.0
    if req_tokens:
        for baseline_item in payload.confirmed_requirements:
            base_tokens = _tokenize(baseline_item)
            if not base_tokens:
                continue
            overlap = len(req_tokens & base_tokens) / len(req_tokens)
            if overlap > best_overlap:
                best_overlap = overlap

    overlap_score = round(best_overlap, 2)
    word_count = len((payload.new_request or "").split())
    high_risk = bool(_HIGH_RISK_RE.search(payload.new_request or ""))
    base_hours = (8.0 if word_count < 25 else 16.0) + (12.0 if high_risk else 0.0)

    if not payload.confirmed_requirements:
        classification = "requires_clarification"
        hours = base_hours
        risk = "medium"
        reasoning = (
            "No confirmed baseline requirements were provided; verify against an approved baseline."
        )
    elif best_overlap >= 0.55:
        classification = "already_included"
        hours = 4.0
        risk = "low"
        reasoning = "High token overlap with existing confirmed baseline requirements."
    elif best_overlap >= 0.25:
        classification = "potential_scope_change"
        hours = base_hours
        risk = "medium"
        reasoning = (
            "Partial overlap suggests extending an existing requirement; share effort impact for approval."
        )
    else:
        classification = "out_of_scope"
        hours = base_hours
        risk = "high"
        reasoning = (
            "Net-new capability not covered in confirmed baseline requirements. Review effort impact with client."
        )

    cost = round(hours * payload.hourly_rate, 2)
    return ScopeCheckResponse(
        classification=classification,
        overlap_score=overlap_score,
        estimated_hours=hours,
        estimated_cost=cost,
        estimated_addon_cost=cost,
        risk=risk,
        reasoning=reasoning,
    )
