from ai.pipeline import run_analysis_pipeline

def test_brief_and_missing_detection():
    res = run_analysis_pipeline("CRM Upgrade", "Build a customer table with CSV export.")
    assert "CRM Upgrade" in res.project_brief
    assert "Budget & Payment Terms" in res.missing_areas
