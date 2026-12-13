import re
from typing import Any, Dict, List

from ai.models.analysis import AnalysisResult
from ai.models.requirement import ClarificationQuestion, ConflictItem, RequirementItem
from ai.services.brief_generator import generate_brief
from ai.services.classification import classify_requirements
from ai.services.conflict_detection import detect_conflicts
from ai.services.evidence_matching import attach_evidence
from ai.services.extraction import extract_requirements
from ai.services.llm_service import LLMService
from ai.services.missing_detection import detect_missing_areas
from ai.services.question_generator import generate_questions

_VALID_REQ_STATUSES = {
    "confirmed",
    "unclear",
    "missing",
    "proposed_assumption",
    "not_applicable",
}


def _parse_llm_requirements(raw_reqs: List[Any]) -> List[RequirementItem]:
    items: List[RequirementItem] = []
    for idx, entry in enumerate(raw_reqs, start=1):
        if not isinstance(entry, dict):
            continue
        title = str(entry.get("title") or entry.get("description") or "").strip()
        desc = str(entry.get("description") or title).strip()
        if not title and not desc:
            continue
        code = str(entry.get("code") or f"REQ-{idx:03d}").strip()
        category = str(entry.get("category") or "functional").strip().lower()
        status = str(entry.get("status") or "confirmed").strip().lower()
        if status not in _VALID_REQ_STATUSES:
            status = "confirmed"
        priority = str(entry.get("priority") or "medium").strip().lower()
        evidence = str(entry.get("evidence_quote") or "").strip()
        items.append(
            RequirementItem(
                code=code,
                title=title[:120],
                description=desc,
                category=category,
                status=status,
                priority=priority,
                evidence_quote=evidence,
            )
        )
    return items


def _parse_llm_conflicts(raw_conflicts: Any) -> List[ConflictItem]:
    if not isinstance(raw_conflicts, list):
        return []
    conflicts: List[ConflictItem] = []
    for entry in raw_conflicts:
        if not isinstance(entry, dict):
            continue
        title = str(entry.get("title") or "").strip()
        stmt_a = str(entry.get("statement_a") or "").strip()
        stmt_b = str(entry.get("statement_b") or "").strip()
        explanation = str(entry.get("explanation") or "").strip()
        if not (title and explanation):
            continue
        severity = str(entry.get("severity") or "high").strip().lower()
        conflicts.append(
            ConflictItem(
                title=title,
                statement_a=stmt_a,
                statement_b=stmt_b,
                explanation=explanation,
                severity=severity,
            )
        )
    return conflicts


def _parse_llm_questions(raw_questions: Any) -> List[ClarificationQuestion]:
    if not isinstance(raw_questions, list):
        return []
    questions: List[ClarificationQuestion] = []
    for entry in raw_questions:
        if not isinstance(entry, dict):
            continue
        question_text = str(entry.get("question") or "").strip()
        if not question_text:
            continue
        category = str(entry.get("category") or "Scope").strip()
        priority = str(entry.get("priority") or "high").strip().lower()
        questions.append(
            ClarificationQuestion(
                category=category,
                question=question_text,
                priority=priority,
            )
        )
    return questions


def _apply_verbatim_guardrail(
    items: List[RequirementItem], raw_text: str
) -> List[RequirementItem]:
    """Downgrade confirmed items whose evidence_quote is not an exact case-insensitive substring of raw_text."""
    raw_lower = (raw_text or "").lower()
    raw_ws = re.sub(r"\s+", " ", raw_lower)
    for item in items:
        quote = (item.evidence_quote or "").strip().lower()
        quote_ws = re.sub(r"\s+", " ", quote)
        is_verbatim = bool(quote) and (quote in raw_lower or quote_ws in raw_ws)
        if not is_verbatim and item.status == "confirmed":
            item.status = "proposed_assumption"
            item.auto_downgraded = True
    return items


def _merge_conflicts(
    llm_conflicts: List[ConflictItem], det_conflicts: List[ConflictItem]
) -> List[ConflictItem]:
    merged: List[ConflictItem] = []
    seen: set[tuple[str, str, str]] = set()
    for conflict in [*det_conflicts, *llm_conflicts]:
        pair = tuple(
            sorted(
                [
                    conflict.statement_a.strip().lower(),
                    conflict.statement_b.strip().lower(),
                ]
            )
        )
        key = (conflict.title.strip().lower(), pair[0], pair[1])
        if key in seen:
            continue
        seen.add(key)
        merged.append(conflict)
    return merged


def run_analysis_pipeline(project_name: str, raw_text: str) -> AnalysisResult:
    llm = LLMService()
    analysis_mode = "rule_based_fallback"
    items: List[RequirementItem] = []
    llm_conflicts: List[ConflictItem] = []
    missing: List[str] = []
    questions: List[ClarificationQuestion] = []
    brief = ""

    if llm.is_live_llm_configured():
        system_prompt = llm.build_analysis_system_prompt()
        user_payload = f"Project Name: {project_name}\n\nClient Input:\n{raw_text}"
        llm_result: Dict[str, Any] | None = llm.call_llm_json(
            system_prompt, user_payload
        )
        if isinstance(llm_result, dict) and isinstance(
            llm_result.get("requirements"), list
        ):
            parsed_items = _parse_llm_requirements(llm_result["requirements"])
            if parsed_items:
                items = parsed_items
                llm_conflicts = _parse_llm_conflicts(llm_result.get("conflicts"))
                raw_missing = llm_result.get("missing_areas") or []
                missing = [str(m).strip() for m in raw_missing if str(m).strip()]
                questions = _parse_llm_questions(
                    llm_result.get("clarification_questions")
                )
                brief = str(llm_result.get("project_brief") or "").strip()
                analysis_mode = "live_llm_with_guardrail"

    if analysis_mode != "live_llm_with_guardrail":
        items = extract_requirements(raw_text)
        items = attach_evidence(items, raw_text)
        missing = detect_missing_areas(raw_text)
        questions = generate_questions(items, missing)
        brief = generate_brief(project_name, items, missing)

    # Deterministic guardrails always run regardless of LLM vs fallback mode
    items = _apply_verbatim_guardrail(items, raw_text)
    items = classify_requirements(items)

    det_conflicts = detect_conflicts(raw_text)
    merged_conflicts = _merge_conflicts(llm_conflicts, det_conflicts)

    if not missing:
        missing = detect_missing_areas(raw_text)
    if not questions and (
        any(i.status in ("unclear", "missing") for i in items) or missing
    ):
        questions = generate_questions(items, missing)
    if not brief:
        brief = generate_brief(project_name, items, missing)

    return AnalysisResult(
        project_name=project_name,
        requirements=items,
        conflicts=merged_conflicts,
        clarification_questions=questions,
        project_brief=brief,
        missing_areas=missing,
        analysis_mode=analysis_mode,
    )
