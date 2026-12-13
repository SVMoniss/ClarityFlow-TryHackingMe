# ClarityFlow Architecture

- **Frontend (`frontend/`)**: Includes a zero-setup standalone `frontend/index.html` (open directly in any browser) plus modular React + Tailwind source components in `frontend/src/`.
- **Backend (`backend/`)**: FastAPI REST service exposing `/api/v1/health`, `/api/v1/analyze`, and `/api/v1/scope-check`.
- **AI Engine (`ai/`)**: Multi-stage extraction, vague-term classification, evidence matching, missing-scope detection, clarification question generation, and project brief synthesis.
