from typing import List
from ai.models.requirement import RequirementItem, ClarificationQuestion

def generate_questions(items: List[RequirementItem], missing_areas: List[str]) -> List[ClarificationQuestion]:
    questions: List[ClarificationQuestion] = []
    for item in items:
        if item.status == "unclear":
            terms = ", ".join(item.ambiguous_terms) or "vague criteria"
            questions.append(
                ClarificationQuestion(
                    category=item.category.title(),
                    question=f"For {item.code} ('{item.title}'), what measurable target defines '{terms}'?",
                    priority="high",
                )
            )
    for area in missing_areas:
        questions.append(
            ClarificationQuestion(
                category="Scope",
                question=f"Could you confirm your expectations regarding {area}?",
                priority="medium",
            )
        )
    return questions
