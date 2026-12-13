from typing import List
from ai.models.requirement import RequirementItem

def attach_evidence(items: List[RequirementItem], raw_text: str) -> List[RequirementItem]:
    source = raw_text or ""
    for item in items:
        if not item.evidence_quote and item.description in source:
            item.evidence_quote = item.description
    return items
