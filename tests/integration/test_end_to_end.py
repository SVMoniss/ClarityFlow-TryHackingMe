from fastapi.testclient import TestClient

from ai.pipeline import run_analysis_pipeline
from backend.app.main import app


def test_brief_and_missing_detection(monkeypatch):
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    res = run_analysis_pipeline("CRM Upgrade", "Build a customer table with CSV export.")
    assert "CRM Upgrade" in res.project_brief
    assert "Budget & Payment Terms" in res.missing_areas


def test_health_endpoint():
    client = TestClient(app)
    resp = client.get("/api/v1/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"


def test_analyze_endpoint_detects_vague_missing_and_conflicts(monkeypatch):
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    client = TestClient(app)
    raw_text = (
        "We need a fast and modern customer portal with CSV exports.\n"
        "The total project budget is capped at $18,000 for Phase 1.\n"
        "CFO update: approved a $28,000 budget for Phase 1.\n"
        "The launch deadline must be May 15, 2026 before board review.\n"
        "Target launch date is now June 30, 2026."
    )
    resp = client.post(
        "/api/v1/analyze",
        json={
            "project_name": "FinPulse Portal",
            "client_name": "FinPulse",
            "raw_text": raw_text,
            "currency": "USD",
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["analysis_mode"] == "rule_based_fallback"

    unclear = [r for r in data["requirements"] if r["status"] == "unclear"]
    assert any("fast" in r["ambiguous_terms"] and "modern" in r["ambiguous_terms"] for r in unclear)

    assert "Hosting & Deployment" in data["missing_areas"]

    conflict_titles = [c["title"] for c in data["conflicts"]]
    assert "Conflicting Budget Figures" in conflict_titles
    assert "Conflicting Delivery Timeline" in conflict_titles


def test_scope_check_endpoint_out_of_scope():
    client = TestClient(app)
    resp = client.post(
        "/api/v1/scope-check",
        json={
            "project_name": "FinPulse Portal",
            "confirmed_requirements": [
                "Export monthly billing reports in CSV and PDF",
                "Role-based access control for Admins and Clients",
            ],
            "new_request": "Build native iOS mobile app with Stripe subscription billing",
            "hourly_rate": 110.0,
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["classification"] == "out_of_scope"
    assert data["estimated_addon_cost"] > 0
