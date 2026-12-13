from pydantic import BaseModel
from typing import List

class RequirementOut(BaseModel):
    code: str
    title: str
    description: str
    category: str
    status: str
    priority: str
    evidence_quote: str
    ambiguous_terms: List[str] = []

class QuestionOut(BaseModel):
    category: str
    question: str
    priority: str

class AnalyzeResponse(BaseModel):
    project_name: str
    requirements: List[RequirementOut]
    clarification_questions: List[QuestionOut]
    project_brief: str
    missing_areas: List[str]

class ScopeCheckResponse(BaseModel):
    classification: str
    estimated_hours: int
    estimated_addon_cost: float
    reasoning: str
