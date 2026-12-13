from dataclasses import dataclass, field
from typing import List

@dataclass
class RequirementItem:
    code: str
    title: str
    description: str
    category: str = "functional"
    status: str = "confirmed"
    priority: str = "medium"
    evidence_quote: str = ""
    ambiguous_terms: List[str] = field(default_factory=list)
    auto_downgraded: bool = False

@dataclass
class ClarificationQuestion:
    category: str
    question: str
    priority: str = "high"

@dataclass
class ConflictItem:
    title: str
    statement_a: str
    statement_b: str
    explanation: str
    severity: str = "high"
