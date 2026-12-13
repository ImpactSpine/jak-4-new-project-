# Jak 4: Legacy of the Dark Makers

A prototype-first fan development project exploring a new Jak and Daxter sequel concept, with a locally hosted AI-assisted engineering workspace.

## Project direction
- Preserve the classic Jak and Daxter identity and atmosphere.
- Prioritize a polished playable vertical slice over broad but unstable content.
- Initial target: one original interconnected region, one main mission, one boss, and the core gameplay loop.
- OpenGOAL is the current engine direction, pending a documented technical audit.

## Start here
- [Agent operating rules](AGENTS.md)
- [AI Studio architecture](docs/ARCHITECTURE.md)
- [AI Studio MVP setup and limitations](docs/AI_STUDIO_MVP.md)
- [Project roadmap](docs/ROADMAP.md)
- [OpenGOAL technical audit](docs/OPEN_GOAL_AUDIT.md)

## AI Studio — current status
The first local control-plane MVP is implemented on the `foundation/ai-studio-bootstrap` branch:
- FastAPI backend and local browser dashboard.
- Five specialist profiles and deterministic task routing.
- Structured task plans, acceptance criteria, safety notes, and local JSONL persistence.
- Initial automated tests and GitHub Actions CI.

**Important:** this release is planning-only. It does not yet run autonomous LLM agents, execute shell commands, edit project files, modify Git branches, or build OpenGOAL. See [AI Studio MVP documentation](docs/AI_STUDIO_MVP.md) before running it.

## Run the AI Studio locally
Requires Python 3.10 or newer. From the repository root in PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn studio.main:app --host 127.0.0.1 --port 8765
```

Open `http://127.0.0.1:8765`. The API documentation is at `http://127.0.0.1:8765/docs`.

For tests, install `requirements-dev.txt` and run `python -m pytest`.

## Safety and assets
Do not commit retail game ISOs, extracted proprietary assets, credentials, or machine-specific paths. Keep local game data and the existing OpenGOAL installation outside this repository. The local dashboard binds to localhost by default; do not expose it to an untrusted network.
