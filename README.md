# ClarityFlow

AI Requirements Engineering & Scope Governance platform that converts scattered client notes, emails, and documents into evidence-backed requirements, contradiction alerts, clarification queues, and scope change impact checks.

## Architecture

ClarityFlow runs as a single-URL FastAPI + static HTML application:

- **Frontend (`frontend/index.html`)**: Single-page workspace UI served directly by FastAPI at `/`, featuring project intake, requirements audit, conflict review, clarification tracking, scope creep checking, and HTML/CSV/JSON handoff exports.
- **API Layer (`backend/app/main.py`, `backend/app/api/routes.py`)**: FastAPI service exposing `/api/v1/health`, `/api/v1/analyze`, and `/api/v1/scope-check`, with CORS middleware and static mounting for `frontend/`.
- **AI Pipeline + Deterministic Guardrail (`ai/pipeline.py`, `ai/services/`)**:
  - `LLMService` (`ai/services/llm_service.py`) connects via `httpx` to OpenAI-compatible chat completion APIs (auto-detecting Groq `gsk_` or xAI Grok `xai-` keys, with graceful fallback to rule-based extraction when offline or unconfigured).
  - Deterministic guardrails always verify verbatim source evidence (auto-downgrading unverified `confirmed` items to `proposed_assumption`), enforce the `VAGUE_TERMS` blocklist (`ai/services/classification.py`), and merge deterministic conflict detection (`ai/services/conflict_detection.py`) for budgets, calendar dates, durations, and feature contradictions.

## Getting Started (Local)

1. **Create and activate a virtual environment, then install dependencies:**

   ```bash
   python -m venv .venv
   # Windows PowerShell:
   .\.venv\Scripts\Activate.ps1
   # macOS / Linux:
   source .venv/bin/activate

   pip install -r backend/requirements.txt
   ```

2. **Optional — enable a live LLM provider:**

   ```bash
   export LLM_API_KEY="your_groq_or_xai_key"
   export LLM_PROVIDER="groq"   # or "xai" (auto-detected from gsk_ / xai- prefix)
   ```

3. **Run the unified server (UI + API on one URL):**

   ```bash
   uvicorn backend.app.main:app --reload --port 8000
   ```

   Open `http://127.0.0.1:8000/` for the workspace UI and `http://127.0.0.1:8000/api/v1/health` for the API health check.

4. **Run the test suite:**

   ```bash
   pytest -v
   ```

## Render Deployment

Deploy ClarityFlow as a single Python Web Service on Render:

- **Build Command:** `pip install -r backend/requirements.txt`
- **Start Command:** `uvicorn backend.app.main:app --host 0.0.0.0 --port $PORT`
- **Environment Variables:**
  - `LLM_API_KEY`: Your Groq (`gsk_...`) or xAI (`xai-...`) API key (leave unset to run in deterministic `rule_based_fallback` mode).
  - `LLM_PROVIDER`: Provider identifier (`groq`, `xai`, or `rule_based`).
  - `LLM_MODEL` *(optional)*: Override the default model (`llama-3.3-70b-versatile` for Groq, `grok-3-mini` for xAI).
  - `LLM_BASE_URL` *(optional)*: Custom OpenAI-compatible chat completions endpoint URL.
  - `CORS_ORIGINS` *(optional)*: Comma-separated allowed origins (defaults to `*`).
