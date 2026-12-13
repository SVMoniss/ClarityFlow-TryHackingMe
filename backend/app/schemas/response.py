from typing import List
from pydantic import BaseModel, Field


class RequirementOut(BaseModel):
    code: str
    title: str
    description: str
    category: str
    status: str
    priority: str
    evidence_quote: str = ""
    ambiguous_terms: List[str] = Field(default_factory=list)
    auto_downgraded: bool = False


class ConflictOut(BaseModel):
    title: str
    statement_a: str
    statement_b: str
    explanation: str
    severity: str = "high"


class ClarificationOut(BaseModel):
    category: str
    question: str
    priority: str = "high"


class AnalyzeResponse(BaseModel):
    project_name: str
    client_name: str
    requirements: List[RequirementOut] = Field(default_factory=list)
    conflicts: List[ConflictOut] = Field(default_factory=list)
    clarification_questions: List[ClarificationOut] = Field(default_factory=list)
    project_brief: str = ""
    missing_areas: List[str] = Field(default_factory=list)
    analysis_mode: str = "rule_based_fallback"


class ScopeCheckResponse(BaseModel):
    classification: str
    overlap_score: float
    estimated_hours: float
    estimated_cost: float
    estimated_addon_cost: float
    risk: str
    reasoning: str
