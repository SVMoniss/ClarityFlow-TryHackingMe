from typing import List

ESSENTIAL_AREAS = {
    "Authentication & Roles": ("login", "auth", "role", "admin", "permission"),
    "Hosting & Deployment": ("host", "deploy", "aws", "cloud", "vercel", "server"),
    "Timeline & Milestones": ("deadline", "week", "month", "launch", "milestone"),
    "Budget & Payment Terms": ("budget", "cost", "price", "revenue", "$", "inr", "usd"),
}

def detect_missing_areas(raw_text: str) -> List[str]:
    lower = (raw_text or "").lower()
    return [
        area
        for area, keywords in ESSENTIAL_AREAS.items()
        if not any(kw in lower for kw in keywords)
    ]
