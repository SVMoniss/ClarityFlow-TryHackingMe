import re
from typing import List
from ai.models.requirement import RequirementItem

def extract_requirements(raw_text: str) -> List[RequirementItem]:
    chunks = [
        c.strip(" -•\t")
        for c in re.split(r"[\n\.]+", raw_text or "")
        if len(c.strip()) >= 12
    ]
    items: List[RequirementItem] = []
    for idx, sentence in enumerate(chunks, start=1):
        title = sentence[:68].rstrip(".,;:") + ("..." if len(sentence) > 68 else "")
        category = "technical" if any(k in sentence.lower() for k in ("api", "database", "auth", "login", "cloud", "pdf")) else "functional"
        items.append(
            RequirementItem(
                code=f"REQ-{idx:03d}",
                title=title,
                description=sentence,
                category=category,
                evidence_quote=sentence,
            )
        )
    return items
