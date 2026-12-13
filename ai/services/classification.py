import re
from typing import List
from ai.models.requirement import RequirementItem

VAGUE_TERMS = [
    "fast", "modern", "seamless", "user-friendly", "intuitive",
    "scalable", "clean", "nice", "quick", "easy", "asap", "robust",
]

_VALID_STATUSES = {
    "confirmed",
    "unclear",
    "missing",
    "proposed_assumption",
    "not_applicable",
}


def classify_requirements(items: List[RequirementItem]) -> List[RequirementItem]:
    """Flag requirements containing vague terms as unclear while preserving valid non-confirmed statuses."""
    for item in items:
        combined = f"{item.title} {item.description}".lower()
        hits = [
            term
            for term in VAGUE_TERMS
            if re.search(rf"\b{re.escape(term)}\b", combined)
        ]
        item.ambiguous_terms = hits
        if hits:
            item.status = "unclear"
        elif item.status not in _VALID_STATUSES:
            item.status = "confirmed"
    return items
