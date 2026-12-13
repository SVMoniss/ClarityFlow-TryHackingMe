from typing import List
from ai.models.requirement import RequirementItem

VAGUE_TERMS = [
    "fast", "modern", "seamless", "user-friendly", "intuitive",
    "scalable", "clean", "nice", "quick", "easy", "asap", "robust",
]

def classify_requirements(items: List[RequirementItem]) -> List[RequirementItem]:
    for item in items:
        lower = item.description.lower()
        hits = [term for term in VAGUE_TERMS if term in lower]
        item.ambiguous_terms = hits
        item.status = "unclear" if hits else "confirmed"
    return items
