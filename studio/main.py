import json
import os
from pathlib import Path
from threading import Lock

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

from studio.ai_analysis import AIConfigurationError, AIProviderError, ai_status, analyze_with_ai, consolidate_cached_analysis
from studio.agents import AGENTS, public_agent
from studio.audit_quality import validate_analysis_result
from studio.models import AIAnalysisRequest, TaskRecord, TaskRequest
from studio.orchestrator import create_plan
from studio.workspace import WorkspaceError, analyze_workspace, list_workspace, read_workspace_file


APP_ROOT = Path(__file__).resolve().parent
STATIC_DIR = APP_ROOT / "static"
DATA_DIR = Path(os.getenv("STUDIO_DATA_DIR", ".studio-data")).resolve()
TASKS_FILE = DATA_DIR / "tasks.jsonl"
_LOCK = Lock()

app = FastAPI(
    title="Jak 4 AI Studio",
    version="0.1.0",
    description="Local, human-supervised development control plane. Initial mode is planning-only.",
)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


def read_tasks() -> list[TaskRecord]:
    if not TASKS_FILE.exists():
        return []
    records: list[TaskRecord] = []
    with TASKS_FILE.open("r", encoding="utf-8") as stream:
        for line in stream:
            if line.strip():
                records.append(TaskRecord.model_validate_json(line))
    return records


def persist_task(task: TaskRecord) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with TASKS_FILE.open("a", encoding="utf-8") as stream:
        stream.write(task.model_dump_json() + "\n")


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "mode": "read-only-ai" if ai_status()["configured"] else "planning-only",
        "ai": ai_status(),
        "execution_enabled": False,
    }


@app.get("/api/agents")
def list_agents():
    return [public_agent(agent) for agent in AGENTS.values()]


@app.get("/api/tasks")
def list_tasks():
    with _LOCK:
        return [task.model_dump(mode="json") for task in reversed(read_tasks())]


@app.get("/api/workspace/tree")
def workspace_tree(path: str = ""):
    try:
        return list_workspace(path)
    except WorkspaceError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/workspace/read")
def workspace_read(path: str):
    try:
        return read_workspace_file(path)
    except WorkspaceError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/workspace/analysis")
def workspace_analysis():
    try:
        return analyze_workspace()
    except WorkspaceError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/workspace/analyze-ai")
def workspace_analyze_ai(request: AIAnalysisRequest):
    try:
        return validate_analysis_result(analyze_with_ai(request.question))
    except AIConfigurationError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except AIProviderError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


@app.post("/api/workspace/analyze-ai/{analysis_id}/consolidate")
def workspace_retry_consolidation(analysis_id: str):
    try:
        return validate_analysis_result(consolidate_cached_analysis(analysis_id))
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except AIConfigurationError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except AIProviderError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


@app.post("/api/tasks", response_model=TaskRecord, status_code=201)
def submit_task(request: TaskRequest):
    try:
        task = create_plan(request)
        with _LOCK:
            persist_task(task)
        return task
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Unable to create task plan: {exc}") from exc
