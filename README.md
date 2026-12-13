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
**Turn unclear client requests into clear, traceable project requirements.**

ClarityFlow is a requirements analysis and project-scope management web application designed to help software agencies, freelancers, product teams, and clients convert scattered project information into an organised project brief.

Clients often describe projects through informal messages, notes, documents, and changing instructions. Important details can be missing, requirements may be ambiguous, and separate messages can contradict one another. These problems can lead to misunderstandings, rework, missed deadlines, and uncontrolled scope changes.

ClarityFlow brings this information into one workspace. It helps teams review requirements, identify gaps and conflicts, prepare clarification questions, manage scope, and generate a structured handoff.

> **Project type:** Hackathon prototype  
> **Current demo mode:** Standalone browser application  
> **Data storage:** Browser local storage  
> **Analysis implementation:** Local rule-based analysis (not a connected production LLM service)

---

## Table of Contents

- [Problem Statement](#problem-statement)
- [Our Solution](#our-solution)
- [Objectives](#project-objectives)
- [Key Features](#key-features)
- [How ClarityFlow Works](#how-clarityflow-works)
- [Requirements Classification](#requirements-classification)
- [Scope and Change Management](#scope-and-change-management)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [How to Use the Application](#how-to-use-the-application)
- [Demo Scenario](#recommended-hackathon-demo-scenario)
- [Data and Privacy](#data-and-privacy)
- [Current Prototype Limitations](#current-prototype-limitations)
- [Future Enhancements](#future-enhancements)
- [Expected Impact](#expected-impact)
- [Contributing](#contributing)
- [Team](#team)
- [License](#license)

---

## Problem Statement

Software projects frequently begin with incomplete or unclear client instructions. Project information may be distributed across emails, chat messages, PDFs, spreadsheets, meeting notes, and other documents.

This creates several challenges:

1. **Ambiguous requirements:** Words such as "fast", "modern", "simple", and "user-friendly" do not explain what the development team must build or how the result will be tested.
2. **Missing information:** Essential details such as user roles, integrations, security expectations, budget, and deadlines may not be specified.
3. **Conflicting instructions:** Different client messages or documents may contain contradictory requirements.
4. **Uncontrolled scope changes:** New requests may be introduced after the project scope has been agreed.
5. **Poor traceability:** Teams may struggle to connect a requirement to its original source, clarification, decision, or delivery item.

Without a structured requirements process, teams risk building the wrong product, repeating work, and having disagreements about what was agreed.

## Our Solution

ClarityFlow provides a single workspace for organising client inputs and reviewing project requirements.

The application is designed to help users:

- Bring project notes and supported documents into one project workspace.
- Extract and organise requirement information.
- Distinguish confirmed requirements from unclear or missing information.
- Highlight potential ambiguity and contradictions.
- Prepare prioritised questions for the client.
- Record decisions and maintain a scope baseline.
- Review new requests against the agreed scope.
- Prepare a structured project handoff.

ClarityFlow supports human review and decision-making. Its analysis results should be checked by the project team before they are treated as final client-approved requirements.

## Project Objectives

- Reduce misunderstandings between clients and development teams.
- Make unclear requirements easier to identify and resolve.
- Preserve the source context behind project requirements.
- Make scope changes easier to review.
- Improve project documentation and handoff readiness.
- Demonstrate a clear, interactive requirements workflow in a hackathon setting.

## Key Features

### 1. Project Workspace

Create and manage project workspaces in one place. Each project can contain its client inputs, requirements, conflicts, clarification questions, scope information, decisions, and activity history.

### 2. Multi-Format Client Input

The interface supports written client requests and multiple document/data formats, including text, CSV, Markdown, JSON, HTML, XML, and project briefs. The standalone project also includes browser-side document extraction support for PDF and DOCX files where the required libraries are available.

### 3. Evidence-Linked Requirements

Organise extracted requirement candidates and retain source quotations or source references where available. This helps reviewers understand where a requirement came from.

### 4. Requirement Classification

Classify requirement information into clear review categories:

- **Confirmed:** Explicitly supported by the supplied source.
- **Unclear:** Mentioned, but not sufficiently specific.
- **Missing:** Important information that has not been provided.
- **Proposed Assumption:** A possible interpretation that requires review.
- **Not Applicable:** A category that does not apply to the project.

### 5. Ambiguity and Conflict Review

Highlight vague wording and potential contradictions across project inputs. This helps teams identify statements that need clarification before development proceeds.

### 6. Prioritised Clarification Questions

Prepare questions for the client based on unclear or missing details. Questions can be organised around areas such as functionality, design, technical requirements, budget, and timeline.

The application can compile questions into text that can be copied into a client communication channel, such as email or WhatsApp.

### 7. Scope Baseline

Organise the current project scope into a versioned baseline. A baseline provides a reference point for reviewing later requests and understanding what was included in the project scope.

**Important:** A generated or draft baseline is not the same as actual client approval. A team member must review the scope and obtain the appropriate approval.

### 8. Scope Change Review

Compare a new request with the recorded scope and show a preliminary assessment. This helps the team discuss whether the request appears to be included, additional, or in need of clarification.

Any displayed effort or cost estimate should be treated as an indicative prototype estimate, not a professional quotation.

### 9. Decisions and Activity History

Keep project decisions and important workflow activities visible so reviewers can follow how the project information has progressed.

### 10. Project Handoff and Export

Prepare project information for handoff. The prototype supports downloadable handoff outputs such as HTML, CSV, and JSON, depending on the selected export option.

---

## How ClarityFlow Works

The product is organised around the following end-to-end workflow:

| Step | Stage | What happens |
|---|---|---|
| 1 | Client Intake | Create a project and add client notes or supported files. |
| 2 | Source Structuring | Read the supplied information and organise source content. |
| 3 | Requirements Analysis | Identify requirement candidates and classify their status. |
| 4 | Conflict and Ambiguity Review | Highlight vague statements and potential contradictions. |
| 5 | Clarification | Prepare prioritised questions for missing or unclear details. |
| 6 | Client Decisions | Review answers and record project decisions. |
| 7 | Scope Baseline | Prepare a versioned record of the agreed project scope. |
| 8 | Change Impact | Compare new requests with the baseline and review possible effort or risk. |
| 9 | Verification and Handoff | Organise delivery information and export a handoff package. |

### Workflow Overview

```text
Client Notes and Documents
           |
           v
    Client Intake
           |
           v
   Source Structuring
           |
           v
 Requirements Analysis
           |
           v
 Ambiguity and Conflict Review
           |
           v
 Clarification Questions
           |
           v
 Client Review and Decisions
           |
           v
     Scope Baseline
           |
           v
 Change Impact Assessment
           |
           v
 Verification and Handoff
```

---

## Requirements Classification

ClarityFlow separates explicit information from items that still need attention.

| Category | Meaning | Suggested action |
|---|---|---|
| Confirmed | Clearly stated in the supplied information | Review and retain source evidence |
| Unclear | The request is too vague or incomplete | Ask the client for clarification |
| Missing | Required information has not been supplied | Identify the information needed |
| Proposed Assumption | A possible interpretation, not yet confirmed | Obtain review and approval |
| Not Applicable | The item does not apply to this project | Record the reason where appropriate |

This separation is important: an assumption should not silently become a confirmed client requirement.

## Scope and Change Management

A project scope baseline is intended to describe the requirements that have been reviewed and approved.

When a new request arrives, the team can compare it with the baseline and consider:

- Whether the request is already covered.
- Whether it changes an existing requirement.
- Whether it introduces new functionality.
- Whether more clarification is needed.
- What additional effort, schedule, or risk may be involved.

The prototype's automated assessment is preliminary. Final scope decisions, estimates, and approvals remain the responsibility of the project stakeholders.

---

## Technology Stack

The repository and standalone demo have been developed using the following technologies. The exact technologies used by a particular screen may differ from the planned modular architecture.

| Technology | Purpose |
|---|---|
| HTML5 | Standalone application structure |
| CSS and Tailwind CSS | Layout, styling, and responsive interface |
| JavaScript | Client-side interactions and workflow logic |
| Browser Local Storage | Saving prototype project data locally |
| PDF.js | Browser-side PDF text extraction support |
| Mammoth.js | Browser-side DOCX text extraction support |
| Lucide | Interface icons |
| React and TypeScript | Frontend source architecture present in the repository scaffold |
| Python and FastAPI | Backend architecture planned in the repository scaffold |

### Current Analysis Approach

The current standalone demo records its analysis mode as `local_rule_based_engine`. It uses local application logic and heuristics to organise and assess project information. It is **not currently connected to a live AI model or production backend**.

The project is presented as an AI-assisted requirements engineering concept, with a rule-based interactive prototype for the hackathon demonstration. A real LLM-based analysis service is a future enhancement.

---

## Project Structure

The repository is organised around the following intended modules:

```text
ClarityFlow/
│
├── frontend/
│   ├── index.html
│   └── src/
│       ├── components/
│       ├── pages/
│       ├── services/
│       └── styles/
│
├── backend/
│   └── app/
│       ├── api/
│       ├── core/
│       ├── schemas/
│       └── services/
│
├── ai/
│   ├── extraction/
│   ├── classification/
│   ├── conflict_detection/
│   └── brief_generation/
│
├── tests/
│
├── docs/
│   ├── architecture/
│   ├── api/
│   └── workflow/
│
└── README.md
```

This tree describes the intended modular organisation. The standalone browser demo is the current runnable prototype; not every listed module is necessarily implemented or connected yet.

---

## Getting Started

### Option 1: Run the Standalone Demo

The fastest way to try the current prototype:

1. Download or clone this repository.
2. Open the repository folder.
3. Locate `frontend/index.html`.
4. Open `index.html` in a modern browser such as Chrome, Edge, Firefox, or Safari.
5. Use the landing page to start a project or open the workspace.

No local backend server or frontend build command is required for the standalone demo.

> Some document extraction features rely on browser-accessible JavaScript libraries. An internet connection may be required if those libraries are loaded from a CDN.

### Option 2: Clone the Repository

```bash
git clone https://github.com/SVMoniss/ClarityFlow-TryHackingMe.git
cd ClarityFlow-TryHackingMe
```

Then open `frontend/index.html` in your browser.

### Browser Recommendation

Use an up-to-date version of Chrome or Edge for the hackathon demonstration. Keep the browser session open during the demo because the standalone prototype stores project information in browser local storage.

---

## How to Use the Application

1. Open the ClarityFlow landing page.
2. Select **Start Your Project** or **Open Workspace**.
3. Create a project and enter the relevant project details.
4. Add a written client request and/or upload supported source files.
5. Run the requirements analysis.
6. Review the extracted requirements and their classifications.
7. Inspect potential conflicts and unclear statements.
8. Review the clarification questions and edit or copy them for client communication.
9. Review scope information and any proposed change assessment.
10. Prepare and download the available handoff outputs.

Always review the generated information before using it as an official project decision.

## Recommended Hackathon Demo Scenario

Use one realistic example throughout the demonstration so judges can understand the problem and see the workflow.

**Example project:** A client wants a food delivery mobile application.

**Initial client request:**

> We need a modern food delivery app. It should be fast and easy to use. Customers should be able to browse restaurants, place orders, and pay online. We want to launch as soon as possible. The project should stay within our agreed budget. We do not need any third-party integrations for the first version.

For the demonstration, add a second client note that introduces a potential contradiction, such as a later request for a third-party payment gateway.

### What to Show the Judges

1. Create the food delivery project.
2. Add the initial client request and the second note.
3. Run the analysis and show the processing workflow.
4. Open the requirements view and explain the classifications.
5. Show vague terms such as "modern" and "fast" as items requiring measurable clarification.
6. Show the potential conflict between the integration exclusion and the later payment-gateway request.
7. Display the questions that should be sent to the client.
8. Review the scope and demonstrate how a new request can be assessed.
9. Export the handoff report.

**Demo message:** ClarityFlow helps teams move from scattered and unclear client instructions to a structured, reviewable project handoff.

Use the actual results generated by the running prototype during the presentation. Do not promise that every example will be detected unless you have tested it in the demo build.

---

## Data and Privacy

The current standalone prototype stores project information in the browser's local storage.

- Data is associated with the browser profile used for the demo.
- Clearing browser storage can remove saved prototype data.
- Data is not automatically synchronised between different devices or browsers.
- The current demo does not provide a production account system or central server-side database.
- Do not enter real client secrets, passwords, API keys, private keys, or confidential business information into a hackathon demo.

The prototype's local storage model is useful for demonstrating the workflow, but it should not be interpreted as a complete enterprise security or data-governance solution.

---

## Current Prototype Limitations

ClarityFlow is currently a hackathon prototype intended to demonstrate the product concept and user workflow.

- The standalone demo runs in the browser and uses local storage.
- The current analysis mode is rule-based; a live LLM integration is not included.
- Automated conflict detection and scope assessments are heuristic and may miss context or produce false positives.
- Effort and cost estimates are indicative and require human review.
- A generated scope baseline or draft decision must not be represented as genuine client approval.
- The modular React, FastAPI, and AI pipeline structure describes the intended architecture; it is not evidence that all those services are currently deployed or integrated.
- The prototype is not intended for production use with confidential customer data.

These limitations do not prevent the project from demonstrating its central hackathon idea: making requirements and scope discussions more structured and transparent.

## Future Enhancements

Potential next steps for evolving ClarityFlow beyond the hackathon prototype:

1. **LLM-Based Requirements Extraction:** Integrate a language model to understand natural-language client documents and generate structured requirement candidates.
2. **Semantic Conflict Detection:** Detect contradictions using context and meaning rather than only keyword or rule matching.
3. **Advanced Document Processing:** Improve extraction from scanned PDFs, images, tables, and additional document formats.
4. **Human-in-the-Loop Review:** Require explicit user review before confirming requirements, resolving conflicts, or approving a scope baseline.
5. **Client Collaboration Portal:** Allow clients and project teams to review questions, provide answers, and approve decisions.
6. **Backend and Database:** Add secure server-side storage, user authentication, project permissions, and backups.
7. **Improved Estimation:** Use configurable estimation models and historical project data to support effort and cost planning.
8. **Integrations:** Connect with project management, issue tracking, version control, and communication platforms.
9. **Audit and Governance:** Add role-based approvals, version history, and reliable audit records.
10. **Testing and Deployment:** Add automated tests, monitoring, accessibility checks, and production deployment workflows.

---

## Expected Impact

ClarityFlow aims to help:

- **Clients** communicate expectations and answer clarification questions.
- **Project managers** organise requirements, decisions, and scope changes.
- **Business analysts** identify gaps, ambiguity, and conflicting information.
- **Developers and designers** work from clearer and more traceable requirements.
- **Agencies and freelancers** reduce avoidable misunderstandings and improve handoff quality.

The intended outcome is a more transparent path from the first client request to an agreed project scope and delivery handoff.

## Contributing

This is a student hackathon project. Contributions, feedback, bug reports, and suggestions are welcome.

If you would like to contribute:

1. Fork the repository.
2. Create a branch for your change.
3. Make and test your changes.
4. Submit a pull request describing what changed and why.

## Team

**Project:** ClarityFlow  
**Repository:** [SVMoniss/ClarityFlow-TryHackingMe](https://github.com/SVMoniss/ClarityFlow-TryHackingMe)

Add the project team members and their roles here before the final submission.

## License

No license has been specified yet. Unless a license is added to this repository, the project should not be assumed to be available for unrestricted reuse or redistribution.
