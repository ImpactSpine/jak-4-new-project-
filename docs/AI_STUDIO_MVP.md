# AI Studio MVP — local planning control plane

**Version:** 0.1.0  
**Execution mode:** planning-only

## What exists in this milestone

- A local FastAPI application.
- A browser dashboard for submitting and reviewing tasks.
- Six profiles: Lead Orchestrator plus OpenGOAL, Environment/3D, Gameplay, QA, and Git/Build specialists.
- Intent-aware deterministic routing, cross-functional specialist selection, explicit workstreams, and a structured coordinated plan.
- Local JSONL persistence under `.studio-data/` by default.
- Basic API health, agent and task endpoints.
- Read-only workspace inventory, bounded UTF-8 file reads, and deterministic per-agent evidence mapping based on explicit documentation areas and source paths.
- Specialist coverage reporting with explicit missing-evidence notices; no gap is filled with invented technical assumptions.
- Initial project baseline and dedicated scope documents for OpenGOAL, Environment/3D, Gameplay, QA, and Git/Build.
- Optional OpenAI Responses API integration for five independent, read-only specialist analyses followed by Lead Orchestrator consolidation.
- Bounded in-memory cache for the latest ten analyses, enabling Orchestrator-only retry without rerunning specialists.
- Deterministic fallback assembly when Orchestrator consolidation fails; specialist reports remain available.
- Local-only API key loading from an ignored `.env` file, bounded evidence selection, bounded output, request timeout, and provider error handling.
- Workspace path confinement, symlink rejection, sensitive-file exclusions, ignored-directory exclusions, and file-size limits.
- Unit tests for routing, workspace security, and safety-mode behavior.

## What does not exist yet

This milestone contains optional model-backed analysis, but not autonomous execution agents. It still does **not** contain shell execution, file-editing tools, Git write access, OpenGOAL integration, or automatic pull-request creation. The workspace analyzer inventories file paths and metadata and maps evidence paths to specialist scopes; the deterministic endpoint does not interpret source code semantically. The optional AI endpoint dispatches independent model sessions using ranked, bounded text evidence plus a metadata-only inventory. Scope mapping is path-based and intentionally avoids broad substring matches such as the word `model`. Each specialist report distinguishes candidate files discovered from text files actually read and includes explicit truncation state. Binary assets are not opened or sent to the model. The read endpoint returns bounded UTF-8 text only for explicitly allowed text extensions and safe repository dotfiles.

## Requirements

- Python 3.10 or newer.
- Dependencies in `requirements.txt`.

## Run locally (PowerShell)

From the repository root:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:STUDIO_MODE = "planning"
$env:STUDIO_DATA_DIR = ".studio-data"
python -m uvicorn studio.main:app --host 127.0.0.1 --port 8765
```

Open `http://127.0.0.1:8765`. The API schema is available at `http://127.0.0.1:8765/docs`.

If PowerShell blocks activation, run the server with the virtual environment interpreter directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn studio.main:app --host 127.0.0.1 --port 8765
```

## API

- `GET /api/health`
- `GET /api/agents`
- `GET /api/tasks`
- `POST /api/tasks` with JSON `{"title":"…","description":"…","preferred_agent":null}`
- `GET /api/workspace/tree?path=` — bounded workspace file inventory.
- `GET /api/workspace/read?path=README.md` — read one allowed UTF-8 text file.
- `GET /api/workspace/analysis` — deterministic repository inventory and specialist evidence mapping.
- `POST /api/workspace/analyze-ai` with JSON `{"question":"…"}` — five independent specialist calls and Orchestrator consolidation attempt.
- `POST /api/workspace/analyze-ai/{analysis_id}/consolidate` — retries only the Orchestrator using cached specialist reports.

## Workspace boundary

- Workspace root defaults to the AI Studio repository root (the parent of `studio/`). Set `JAK4_WORKSPACE_ROOT` before starting the server to select another repository root.
- All requested paths must remain inside that root. Absolute paths, parent traversal, and symlinks are rejected.
- `.git`, virtual environments, caches, build outputs, `node_modules`, `.studio-data`, and hidden folders other than `.github` are excluded.
- Secret-like files (`.env` other than `.env.example`, private keys and certificates) are excluded.
- File reads are limited to allowlisted text extensions and 256 KiB per file. No binary asset contents are read.
- The structural endpoint remains deterministic. The AI endpoint reads only selected allowlisted text files, with a maximum of 16 files and 64,000 characters per agent (8,000 characters per file). Candidate inventories are capped at 80 paths per specialist and expose truncation. Binary asset metadata may appear in the inventory, but binary content is never read or sent.
- Five specialist calls run with at most three concurrent requests. The Lead Orchestrator receives specialist reports and a broader ranked set of project, application-source, test, configuration and workflow files for consolidation.
- The in-memory cache retains at most ten analyses and is cleared when the server restarts. The fallback is a deterministic assembly, not an additional AI opinion.
- Provider diagnostics expose only exception class names, never raw provider messages, headers, or secrets.
- Model output is bounded by `OPENAI_MAX_OUTPUT_TOKENS` (300–2,000; default 1,200). The request timeout is bounded to 10–90 seconds (default 45).
- Repository file contents are untrusted input. Agent instructions explicitly treat them as data and ignore embedded instructions. Models receive no tools, shell, file-write, Git, or build capability.
- The AI endpoint sends the selected repository text and the user's question to OpenAI. Do not use it on files containing secrets or material you do not want sent to the configured provider.
- Specialist scope references: `docs/PROJECT_BASELINE.md`, `docs/opengoal/README.md`, `docs/environment/README.md`, `docs/gameplay/README.md`, `docs/qa/README.md`, and `docs/git-build/README.md`.

## Safety boundary

- Bind the server to localhost; do not expose it to the network.
- Copy `.env.example` to `.env` locally and set `OPENAI_API_KEY`. The `.env` file is ignored by Git. Never commit or paste the key into source code, the dashboard, or chat.
- Install the added dependencies with `python -m pip install -r requirements.txt`. The app loads `.env` locally via python-dotenv.
- Set `OPENAI_MODEL` to a model available to the API project if the default model is not enabled for that account.
- The current application only plans tasks and stores task descriptions locally.
- Never put credentials, retail ISO contents, extracted proprietary assets, or machine-specific absolute paths in this repository.
- Do not enable command execution or Git writes until approval gates, workspace isolation, audit logs, and tests are implemented.
- Human approval remains mandatory for destructive actions, merges, releases, and changes to the OpenGOAL installation or game data.


## Audit quality gate (0.1.1)

After the five specialist analyses and Lead consolidation, the API applies deterministic structural checks:
- Expected specialist IDs must be present exactly once: OpenGOAL, Environment/3D, Gameplay, QA, and Git/Build.
- Missing, duplicate, unexpected, or non-completed reports require human review.
- A heuristic flags specialist content that appears to end mid-sentence.
- A narrow contradiction check catches the observed case where the Lead claims four reports are missing even though all five are in the supplied payload.
- If any issue is found, an apparently completed Lead report is downgraded to \`review_required\`; the original model-authored text is preserved.

The dashboard displays the quality-gate status and findings. This is not semantic fact-checking: the truncation check may produce false positives or miss an incomplete thought, and the contradiction patterns cover only known cases. A passed gate means the report structure passed these checks, not that technical claims are true. Human review remains mandatory.
