from typing import List
from ai.models.requirement import RequirementItem

def generate_brief(project_name: str, items: List[RequirementItem], missing_areas: List[str]) -> str:
    confirmed = sum(1 for r in items if r.status == "confirmed")
    unclear = sum(1 for r in items if r.status == "unclear")
    missing_note = ", ".join(missing_areas) if missing_areas else "None"
    return (
        f"Project Brief — {project_name}: Extracted {len(items)} requirements "
        f"({confirmed} confirmed, {unclear} needing measurable criteria). "
        f"Open areas to verify with client: {missing_note}."
    )
