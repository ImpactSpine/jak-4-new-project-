from __future__ import annotations

import json
import os
from collections import OrderedDict
from threading import Lock
from uuid import uuid4
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any

from openai import OpenAI

from studio.agents import AGENTS
from studio.workspace import WorkspaceError, analyze_workspace, read_workspace_file


MAX_FILES_PER_AGENT = 16
MAX_CHARS_PER_AGENT = 64_000
MAX_CHARS_PER_FILE = 8_000
MAX_QUESTION_CHARS = 2_000
try:
    MAX_OUTPUT_TOKENS = max(300, min(int(os.getenv("OPENAI_MAX_OUTPUT_TOKENS", "1200")), 2000))
except ValueError:
    MAX_OUTPUT_TOKENS = 1200
DEFAULT_MODEL = os.getenv("OPENAI_MODEL", "gpt-6.2-sol")
AGENT_ORDER = ("opengoal", "environment", "gameplay", "qa", "git_build")
_ANALYSIS_CACHE: OrderedDict[str, dict[str, Any]] = OrderedDict()
_CACHE_LOCK = Lock()
MAX_CACHED_ANALYSES = 10

AGENT_INSTRUCTIONS = {
    "opengoal": "Analizza esclusivamente evidenze su OpenGOAL, GOAL, motore, compiler, runtime e build. Distingui implementato, documentato, proposto e non verificato.",
    "environment": "Analizza esclusivamente pipeline asset, ambienti 3D, geometria, materiali, livelli e collisioni. Non inventare budget o formati mancanti.",
    "gameplay": "Analizza esclusivamente sistemi giocatore, movimento, combattimento, armi, veicoli, missioni, puzzle e boss. Distingui obiettivi di progetto da sistemi implementati.",
    "qa": "Analizza test, CI, criteri di accettazione, rischi e riproducibilità. Non dichiarare superato alcun test senza evidenza.",
    "git_build": "Analizza Git, dipendenze, CI e pipeline build. Non suggerire operazioni distruttive o modifiche a main.",
    "orchestrator": "Consolida le analisi specialistiche, evidenzia dipendenze, contraddizioni e lacune. Non trasformare ipotesi in decisioni approvate.",
}


class AIConfigurationError(RuntimeError):
    pass


class AIProviderError(RuntimeError):
    pass


def ai_status() -> dict[str, Any]:
    configured = bool(os.getenv("OPENAI_API_KEY", "").strip())
    return {
        "configured": configured,
        "provider": "openai",
        "model": DEFAULT_MODEL,
        "analysis_enabled": configured,
        "execution_enabled": False,
    }


def _client() -> OpenAI:
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        raise AIConfigurationError("OPENAI_API_KEY non configurata. Imposta la chiave localmente nel file .env.")
    try:
        timeout = float(os.getenv("OPENAI_TIMEOUT_SECONDS", "45"))
    except ValueError:
        timeout = 45.0
    timeout = max(10.0, min(timeout, 90.0))
    return OpenAI(api_key=api_key, timeout=timeout, max_retries=1)


def _evidence_priority(agent_id: str, path: str) -> tuple[int, str]:
    lower = path.lower()
    name = lower.rsplit("/", 1)[-1]
    priorities = {
        "opengoal": (
            ("docs/opengoal/", 0), ("opengoal/", 1), ("goal_src/", 1),
            ("cmakelists.txt", 2), ("cmake", 3), ("compiler", 4),
            ("engine", 5), ("runtime", 5), (".goal", 6), (".gc", 6),
        ),
        "environment": (
            ("docs/environment/", 0), ("asset_pipeline", 1), ("level_design", 2),
            ("collision", 3), ("geometry", 3), ("gltf", 4), ("environment", 5),
            ("assets/", 6), ("custom_assets/", 6),
        ),
        "gameplay": (
            ("docs/gameplay/", 0), ("gameplay/", 1), ("goal_src/jak3/game/", 2),
            ("player", 3), ("combat", 4), ("mission", 4), ("boss", 4),
        ),
        "qa": (
            ("docs/qa/", 0), ("tests/", 1), (".github/workflows/", 2),
            ("pytest", 3), ("test", 4), ("validation", 5),
        ),
        "git_build": (
            ("docs/git-build/", 0), (".github/workflows/", 1),
            ("requirements", 2), ("pyproject", 2), ("cmake", 3),
            ("makefile", 3), ("dockerfile", 4), ("lock", 5),
        ),
        "orchestrator": (
            ("readme.md", 0), ("agents.md", 1), ("docs/project_baseline.md", 2),
            ("docs/ai_studio_mvp.md", 3), ("studio/main.py", 4),
            ("studio/workspace.py", 4), ("studio/ai_analysis.py", 4),
            ("studio/agents.py", 5), ("studio/orchestrator.py", 5),
            ("requirements", 6), (".github/workflows/", 6), ("tests/", 7),
            ("docs/", 8),
        ),
    }
    score = 50
    for needle, value in priorities.get(agent_id, ()):
        if needle in lower:
            score = min(score, value)
    if name in {"readme.md", "cmakelists.txt", "pyproject.toml"}:
        score = min(score, 2)
    return score, lower


def _select_evidence(agent_id: str, analysis: dict[str, Any]) -> list[dict[str, str]]:
    inventory = analysis["agents"]["orchestrator"]["evidence_inventory"]
    if agent_id == "orchestrator":
        candidates = inventory
    else:
        candidates = analysis["agents"][agent_id]["evidence_inventory"]

    ranked = sorted(
        candidates,
        key=lambda item: _evidence_priority(agent_id, item["path"]),
    )
    selected: list[dict[str, str]] = []
    used_chars = 0
    for item in ranked:
        if len(selected) >= MAX_FILES_PER_AGENT or used_chars >= MAX_CHARS_PER_AGENT:
            break
        path = item["path"]
        if item.get("kind") != "text_candidate":
            continue
        try:
            file_data = read_workspace_file(path)
        except WorkspaceError:
            continue
        remaining = MAX_CHARS_PER_AGENT - used_chars
        text = file_data["content"][:min(MAX_CHARS_PER_FILE, remaining)]
        if not text:
            continue
        selected.append({"path": path, "content": text})
        used_chars += len(text)
    return selected
