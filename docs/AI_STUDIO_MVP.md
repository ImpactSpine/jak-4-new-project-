# AI Studio MVP — local planning control plane

**Version:** 0.2.0  
**Execution mode:** planning-only  
**Default inference:** local-first

## Provider modes

- `AI_PROVIDER=local` is the default. It connects to an OpenAI-compatible local server, configured by `LOCAL_AI_BASE_URL` (default LM Studio at `http://127.0.0.1:1234/v1`) and `LOCAL_AI_MODEL`.
- Local mode uses the Chat Completions-compatible endpoint and does not call OpenAI cloud APIs. The `OPENAI_API_KEY` is not read or used in local mode.
- `AI_PROVIDER=openai` explicitly opts into cloud inference. This requires `OPENAI_API_KEY` and `OPENAI_MODEL`; requests use the OpenAI Responses API and incur separate API usage charges.
- There is no automatic fallback between providers. If the selected local server is unavailable or the model is not configured, the analysis fails rather than silently switching to cloud.
- The health endpoint reports the selected provider, model, configuration status, and whether cloud API usage is enabled. Configuration status does not guarantee that the local server is reachable.
- Local inference avoids per-token API charges but uses local RAM/CPU/GPU, disk space and electricity. Model download and runtime performance depend on the selected model and hardware.

## What exists in this milestone

- A local FastAPI application.
- A browser dashboard for submitting and reviewing tasks.
- Six profiles: Lead Orchestrator plus OpenGOAL, Environment/3D, Gameplay, QA, and Git/Build specialists.
- Intent-aware deterministic routing, cross-functional specialist selection, explicit workstreams, and a structured coordinated plan.
- Local JSONL persistence under `.studio-data/` by default.
- Basic API health, agent and task endpoints.
- Read-only workspace inventory, bounded UTF-8 file reads, and deterministic per-agent evidence mapping based on explicit documentation areas and source paths.
- Specialist coverage reporting with explicit missing-evidence notices; no gap is filled with invented technical assumptions.
- Optional local model inference by default, with explicit OpenAI cloud opt-in.
- Five independent specialist analyses followed by Lead Orchestrator consolidation.
- Bounded in-memory cache for the latest ten analyses, enabling Orchestrator-only retry without rerunning specialists.
- Deterministic fallback assembly when Orchestrator consolidation fails; specialist reports remain available.
- Bounded evidence selection, bounded output, request timeout, and provider error handling.
- Workspace path confinement, symlink rejection, sensitive-file exclusions, ignored-directory exclusions, and file-size limits.
- Unit tests for routing, workspace security, provider isolation and safety-mode behavior.

## What does not exist yet

This milestone contains model-backed analysis, but not autonomous execution agents. It still does **not** contain shell execution, file-editing tools, Git write access, OpenGOAL integration, or automatic pull-request creation. The workspace analyzer inventories file paths and metadata and maps evidence paths to specialist scopes; the deterministic endpoint does not interpret source code semantically. The AI endpoint reads only selected allowlisted text files. Binary assets are not opened or sent to the model.

## Requirements

- Python 3.10 or newer.
- Dependencies in `requirements.txt`.
- LM Studio installed separately for local inference.

## Run locally (PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:STUDIO_MODE = "planning"
$env:STUDIO_DATA_DIR = ".studio-data"
python -m uvicorn studio.main:app --host 127.0.0.1 --port 8765
```

Open `http://127.0.0.1:8765`.

If PowerShell blocks activation:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn studio.main:app --host 127.0.0.1 --port 8765
```

## Configure local inference (recommended)

1. Install and open LM Studio.
2. Download a small quantized instruct model suitable for the PC's available memory.
3. Load the model in LM Studio.
4. Open the Developer / Local Server section and start the server on port `1234`.
5. Copy the exact model identifier shown by LM Studio into `LOCAL_AI_MODEL` in the local `.env` file.
6. Keep `AI_PROVIDER=local` and `LOCAL_AI_BASE_URL=http://127.0.0.1:1234/v1`.
7. Restart AI Studio and confirm that the health status reports provider `local`.

Do not assume the default model identifier; use the exact value exposed by the local server. A configured status only validates settings, not server connectivity. Test with a small prompt before sending a long repository audit.

## Explicit cloud opt-in

To use OpenAI cloud inference, set `AI_PROVIDER=openai`, configure `OPENAI_API_KEY` and `OPENAI_MODEL`, then restart the server. Cloud mode is never selected automatically. The ChatGPT subscription does not include API usage; API billing is separate.

## API

- `GET /api/health`
- `GET /api/agents`
- `GET /api/tasks`
- `POST /api/tasks`
- `GET /api/workspace/tree?path=`
- `GET /api/workspace/read?path=README.md`
- `GET /api/workspace/analysis`
- `POST /api/workspace/analyze-ai`
- `POST /api/workspace/analyze-ai/{analysis_id}/consolidate`

## Workspace and safety boundary

- Workspace root defaults to the AI Studio repository root (the parent of `studio/`). Set `JAK4_WORKSPACE_ROOT` before starting the server to select another repository root.
- All requested paths must remain inside that root. Absolute paths, parent traversal, and symlinks are rejected.
- `.git`, virtual environments, caches, build outputs, `node_modules`, `.studio-data`, and hidden folders other than `.github` are excluded.
- Secret-like files (`.env` other than `.env.example`, private keys and certificates) are excluded.
- File reads are limited to allowlisted text extensions and 256 KiB per file. No binary asset contents are read.
- The AI endpoint sends selected repository text and the user's question only to the explicitly configured provider. In local mode, this is the local server. In cloud mode, it is OpenAI.
- Repository file contents are untrusted input. Agent instructions treat them as data and ignore embedded instructions. Models receive no tools, shell, file-write, Git, or build capability.
- Bind the server to localhost; do not expose it to the network.
- Never commit or paste API keys into source files, the dashboard, or chat. The `.env` file is ignored by Git.
- Human approval remains mandatory for destructive actions, merges, releases, and changes to the OpenGOAL installation or game data.

## Audit quality gate

After the five specialist analyses and Lead consolidation, deterministic structural checks detect missing, duplicate, unexpected, or incomplete reports, heuristic truncation, and a narrow known contradiction. A failed check downgrades the Lead report to `review_required`. This is not semantic fact-checking; human review remains mandatory.
