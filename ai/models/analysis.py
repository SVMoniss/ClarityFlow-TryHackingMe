from dataclasses import dataclass, field
from typing import List
from .requirement import RequirementItem, ClarificationQuestion, ConflictItem

@dataclass
class AnalysisResult:
    project_name: str
    requirements: List[RequirementItem] = field(default_factory=list)
    conflicts: List[ConflictItem] = field(default_factory=list)
    clarification_questions: List[ClarificationQuestion] = field(default_factory=list)
    project_brief: str = ""
    missing_areas: List[str] = field(default_factory=list)
    analysis_mode: str = "rule_based_fallback"
