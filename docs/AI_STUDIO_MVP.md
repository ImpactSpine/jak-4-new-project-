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
- Unit tests for routing and safety-mode behavior.

## What does not exist yet

This MVP still does **not** contain autonomous LLM agents, shell execution, file-editing tools, Git write access, OpenGOAL integration, or automatic pull-request creation. Multi-agent assignment currently produces a deterministic plan only; it does not dispatch work to independent model sessions. The specialist profiles currently classify and plan work; they do not claim to implement it. A model provider and narrowly scoped tool adapters will be added only after the control plane and approval boundaries are tested.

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

## Safety boundary

- Bind the server to localhost; do not expose it to the network.
- The current application only plans tasks and stores task descriptions locally.
- Never put credentials, retail ISO contents, extracted proprietary assets, or machine-specific absolute paths in this repository.
- Do not enable command execution or Git writes until approval gates, workspace isolation, audit logs, and tests are implemented.
- Human approval remains mandatory for destructive actions, merges, releases, and changes to the OpenGOAL installation or game data.
