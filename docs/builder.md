# ClarityFlow Studio
The baseline at 758957c5 contained 91 tracked files. The implemented café brief UI and typed response contract are retained. The backend routes, prompts, pipeline and test files were empty. The old UI selected a fixed fixture even for edited text.

## Local build
Use a current Node release with TypeScript stripping and Python 3.11+. From frontend run npm ci and npm run build. From the repository root run python3 backend/app/main.py and open http://127.0.0.1:8765. Set OPENAI_API_KEY in the server environment for generation. CLARITYFLOW_MODEL optionally overrides the model. A request sends the prompt and the three active files to the provider after confirmation. The gateway accepts same-origin requests on loopback. Keep this server local.

Load the reading list sample, add a title inside the preview, edit style.css, save a checkpoint, restore an earlier version and export the application as a standalone HTML document. Preview refresh resets generated application memory. The editor persists projects and checkpoints in browser storage. To create a portable editor after building, run python3 scripts/portable.py studio.html. For file patch and packaging checks run node --experimental-strip-types --test tests/test_builder.mjs.

## Architecture and gates
React/TypeScript provides both workspaces. The three-file browser target has an explicit file allowlist. Model changes pass through applyChanges before being committed. The Python standard-library gateway avoids adding a framework dependency to the empty API scaffold. Generated HTML uses a sandboxed opaque-origin iframe. This preview does not impose CPU or memory quotas and should be used only with reviewed source. The offline editor has no model endpoint.

The production target retains the evidence workflow as blueprint input. Next dependencies are project ownership and persistent jobs, structured approval and streaming, a resource-limited disposable runtime with a separate preview origin, quality checks and bounded repair, then GitHub export and deployment. Multi-user hosting requires these gates. The current local adapter, browser storage and DOM preview are the first development slice.

## Blueprint, preview and repair

Start with a prompt or choose a starter to prefill one. Draft the blueprint, edit its pages, components and paths, then approve generation. Files can include nested HTML, CSS and classic JavaScript. The preview and standalone HTML export inline project CSS and JavaScript. Select the active HTML document in Preview page when a project contains multiple documents. Use client-side views for navigation within the exported document.

Follow-up requests send the current files and merge the returned paths into the project. Preview reports script and rejected-promise errors. Fix Error uses the reported script path when available and otherwise uses the selected JavaScript file or the first available script. Review the resulting checkpoint and rerun the interaction.
