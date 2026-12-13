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
- Workspace path confinement, symlink rejection, sensitive-file exclusions, ignored-directory exclusions, and file-size limits.
- Unit tests for routing, workspace security, and safety-mode behavior.

## What does not exist yet

This milestone still does **not** contain autonomous LLM agents, shell execution, file-editing tools, Git write access, OpenGOAL integration, or automatic pull-request creation. The workspace analyzer inventories file paths and metadata and maps evidence paths to specialist scopes; it does not interpret source code semantically and does not dispatch independent model sessions. Scope mapping is path-based and intentionally avoids broad substring matches such as the word `model`. Each specialist report includes an evidence status and a gap notice when no relevant files are found. The read endpoint returns bounded UTF-8 text only for explicitly allowed text extensions. A model provider and narrowly scoped tool adapters will be added only after the control plane and approval boundaries are tested.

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

## Workspace boundary

- Workspace root defaults to the AI Studio repository root (the parent of `studio/`). Set `JAK4_WORKSPACE_ROOT` before starting the server to select another repository root.
- All requested paths must remain inside that root. Absolute paths, parent traversal, and symlinks are rejected.
- `.git`, virtual environments, caches, build outputs, `node_modules`, `.studio-data`, and hidden folders other than `.github` are excluded.
- Secret-like files (`.env` other than `.env.example`, private keys and certificates) are excluded.
- File reads are limited to allowlisted text extensions and 256 KiB per file. No binary asset contents are read.
- The current analysis is structural and deterministic. It reports file evidence by specialist scope; it is not an LLM-generated code review.
- Specialist scope references: `docs/PROJECT_BASELINE.md`, `docs/opengoal/README.md`, `docs/environment/README.md`, `docs/gameplay/README.md`, `docs/qa/README.md`, and `docs/git-build/README.md`.

## Safety boundary

- Bind the server to localhost; do not expose it to the network.
- The current application only plans tasks and stores task descriptions locally.
- Never put credentials, retail ISO contents, extracted proprietary assets, or machine-specific absolute paths in this repository.
- Do not enable command execution or Git writes until approval gates, workspace isolation, audit logs, and tests are implemented.
- Human approval remains mandatory for destructive actions, merges, releases, and changes to the OpenGOAL installation or game data.
