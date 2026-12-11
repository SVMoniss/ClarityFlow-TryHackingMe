# ClarityFlow-TryHackingMe(Team Liminal)
AI-powered requirement analysis tool that transforms unstructured client requests into structured project briefs, validated requirements, and actionable clarification questions.

## Local Docker development on macOS

From the repository root on `clarityflow-builder`, start Docker Desktop and wait for the engine. Keep port 8765 available. Compose builds the locked React/Vite frontend on Node 24 and serves its compiled assets and generation endpoint from one Python 3.13 process. The default platform follows Docker Desktop's native architecture. The image installs FastAPI, Pydantic and Uvicorn from backend/requirements.txt.

```sh
docker info
docker compose version
docker compose config --quiet
docker compose build
docker compose up -d --wait
docker compose ps
curl --fail --show-error http://127.0.0.1:8765/healthz
```

Expect a healthy studio service and HTTP 200 with `{"status": "ready"}`. Open [ClarityFlow Studio](http://127.0.0.1:8765/). Use this exact host and port for generation. Browser requests use the relative path `/api/generate`. The gateway checks the Host and Origin. No cross-origin setup is needed. Load Sample opens the café analysis fixture. New client requests use the configured model. Approving the brief sends confirmed scope and answered questions to the builder.

### Optional model configuration

The editor, sample project, preview, checkpoints and export work without a model key. For live generation, copy the template if you have no existing .env, then edit .env locally and recreate the service.

```sh
test -e .env || cp .env.example .env
# Set OPENAI_API_KEY in .env using your editor. Optionally set CLARITYFLOW_MODEL.
docker compose up -d --force-recreate --wait
```

The key is supplied to the server at runtime. Avoid sharing resolved Compose configuration, container inspection output or .env. Health checks do not contact the provider. A missing key should return HTTP 503 with a configuration message on generation.

### Verify the builder

1. Open the Studio and create a project. Load the reading-list sample and add a book inside the preview. Change its CSS and save a checkpoint.
2. Edit the CSS again, restore the checkpoint, reload the page and check the saved project. Projects live in browser storage for this exact origin. UI state inside the preview resets on refresh.
3. In a fresh project with a configured key, request a task list with add and complete controls. Approve the provider request. Inspect the generated HTML, CSS and JS, the recorded plan and the running preview.
4. Request a targeted change, inspect the changed files in version history, and check the earlier behavior. Export HTML, open the downloaded file and repeat the interaction.
5. Open the brief workspace and load the café sample. Check the highlighted evidence, brief and checklist.

Generated JavaScript runs inside the browser preview iframe. Docker runs the Studio control plane only. The iframe has no per-project CPU or memory quota. Review generated source before opening an exported HTML file outside the preview.

### Development and diagnostics

```sh
docker compose logs --tail=100 -f studio
docker compose restart studio
docker compose watch
docker compose down
```

Use these commands independently. Watch rebuilds and replaces the service on source edits. Restart reuses the current environment. After changing .env, recreate the service. There are no application volumes.

| Symptom | Check |
| --- | --- |
| Cannot connect to daemon | Open Docker Desktop and wait until docker info returns server information. |
| Address already in use | Run `lsof -nP -iTCP:8765 -sTCP:LISTEN` and identify the existing listener. Free the port before starting Compose. |
| Image pull or npm ci failure | Read the first failed build step. Check Docker Desktop internet/proxy access to Docker Hub and registry.npmjs.org. Keep the committed npm lockfile. |
| Unhealthy or frontend unavailable | Run `docker compose ps -a` and `docker compose logs --tail=100 studio`. Health requires the built index.html. |
| Generation returns 403 | Reopen the exact 127.0.0.1 URL. A localhost alias or another origin fails the gateway check. |
| Generation returns 503 or 502 | For 503 check runtime key configuration. For 502 check provider access, model availability, quota and outbound connectivity. |

### Checks outside Docker

```sh
(cd frontend && npm ci && npm run lint && npm run build)
node --test tests/test_builder.mjs
python3 -m pip install -r backend/requirements.txt pytest httpx
python3 -m pytest -q
```

The build script includes TypeScript checking. Gateway tests exercise the HTTP handler in memory and mock the provider on the success path. The image build also runs both test suites. For a local test report, send the branch and commit, Docker/Compose versions, config exit status, first failing build step or success, Compose service status, health response, and the result of each browser check. Redact credentials.

### Template discovery and project export

Remix fills the home prompt. Pins appear under Moodboard and are saved in this browser. The preview inspector edits text on leaf elements and applies color or padding to elements backed by the active HTML file. Inspect edits create checkpoints. Preview errors can be repaired against the detected file or a file you select. ZIP export contains the complete source, design notes, a README and a runnable bundled preview.

Model settings apply to clarification and generation. Enter keys for the current tab or use the server environment variables in .env.example. Browser storage retains provider preferences with the key omitted. For Ollama on Docker Desktop, use http://host.docker.internal:11434 and the name of a locally installed model. For a server running directly on the host, use http://127.0.0.1:11434.
