from ai.models.analysis import AnalysisResult
from ai.services.extraction import extract_requirements
from ai.services.classification import classify_requirements
from ai.services.evidence_matching import attach_evidence
from ai.services.missing_detection import detect_missing_areas
from ai.services.question_generator import generate_questions
from ai.services.brief_generator import generate_brief

def run_analysis_pipeline(project_name: str, raw_text: str) -> AnalysisResult:
    items = extract_requirements(raw_text)
    items = classify_requirements(items)
    items = attach_evidence(items, raw_text)
    missing = detect_missing_areas(raw_text)
    questions = generate_questions(items, missing)
    brief = generate_brief(project_name, items, missing)
    return AnalysisResult(
        project_name=project_name,
        requirements=items,
        clarification_questions=questions,
        project_brief=brief,
        missing_areas=missing,
    )
