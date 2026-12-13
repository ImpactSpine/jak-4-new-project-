from __future__ import annotations

import os
from collections import Counter
from pathlib import Path
from typing import Any


APP_ROOT = Path(__file__).resolve().parent
DEFAULT_WORKSPACE_ROOT = APP_ROOT.parent
WORKSPACE_ROOT = Path(os.getenv("JAK4_WORKSPACE_ROOT", str(DEFAULT_WORKSPACE_ROOT))).resolve()

IGNORED_DIRS = {
    ".git", ".venv", "venv", "__pycache__", ".pytest_cache",
    ".mypy_cache", ".ruff_cache", ".studio-data", "node_modules",
    "dist", "build", ".next", ".tox", ".idea", ".vscode",
}
SENSITIVE_NAMES = {".env", ".env.local", ".env.production", "id_rsa", "id_ed25519"}
SENSITIVE_SUFFIXES = {".pem", ".key", ".p12", ".pfx"}
TEXT_SUFFIXES = {
    ".py", ".md", ".txt", ".toml", ".ini", ".cfg", ".yml", ".yaml",
    ".json", ".jsonl", ".html", ".css", ".js", ".ts", ".tsx", ".jsx",
    ".xml", ".cmake", ".ps1", ".bat", ".sh", ".c", ".cc", ".cxx",
    ".h", ".hh", ".hpp", ".cpp", ".goal", ".gc", ".inc", ".s", ".asm",
    ".gitignore", ".example",
}
TEXT_FILENAMES = {
    ".gitignore", "Dockerfile", "Containerfile", "Makefile",
    "CMakeLists.txt", "CMakePresets.json", "Justfile", "meson.build", ".env.example",
}
BINARY_ASSET_SUFFIXES = {
    ".glb", ".gltf", ".fbx", ".obj", ".mtl", ".blend", ".png", ".jpg",
    ".jpeg", ".tga", ".dds", ".ktx", ".ktx2", ".wav", ".ogg", ".mp3",
    ".mp4", ".webm", ".bin", ".pak", ".iso",
}
MAX_FILE_BYTES = 256 * 1024
MAX_INDEX_FILES = 5000
MAX_EVIDENCE_PATHS_PER_AGENT = 80


class WorkspaceError(ValueError):
    pass


def _is_sensitive(path: Path) -> bool:
    name = path.name.lower()
    return (
        name in SENSITIVE_NAMES
        or (name.startswith(".env") and name != ".env.example")
        or path.suffix.lower() in SENSITIVE_SUFFIXES
    )


def _safe_path(relative_path: str = "") -> Path:
    requested = Path(relative_path) if relative_path else Path(".")
    if requested.is_absolute():
        raise WorkspaceError("Sono ammessi solo percorsi relativi alla workspace.")
    for part in requested.parts:
        if part in IGNORED_DIRS or (part.startswith(".") and part not in {".github", ".gitignore", ".env.example"}):
            raise WorkspaceError("Il percorso richiesto appartiene a un'area esclusa.")
    lexical = WORKSPACE_ROOT
    for part in requested.parts:
        if part in {"", "."}:
            continue
        lexical = lexical / part
        if lexical.is_symlink():
            raise WorkspaceError("I collegamenti simbolici non sono accessibili.")
    candidate = lexical.resolve()
    try:
        candidate.relative_to(WORKSPACE_ROOT)
    except ValueError as exc:
        raise WorkspaceError("Il percorso richiesto esce dalla workspace autorizzata.") from exc
    if not candidate.exists():
        raise WorkspaceError("Percorso non trovato nella workspace.")
    return candidate


def _is_ignored(path: Path) -> bool:
    return any(part in IGNORED_DIRS for part in path.parts)


def _file_kind(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix in BINARY_ASSET_SUFFIXES:
        return "binary_asset_or_data"
    if suffix in TEXT_SUFFIXES or path.name in TEXT_FILENAMES:
        return "text_candidate"
    return "other_file"


def list_workspace(relative_path: str = "") -> dict[str, Any]:
    base = _safe_path(relative_path)
    if not base.is_dir():
        raise WorkspaceError("Il percorso richiesto non è una cartella.")

    entries: list[dict[str, Any]] = []
    for current, dirs, files in os.walk(base, followlinks=False):
        current_path = Path(current)
        dirs[:] = sorted(
            name for name in dirs
            if name not in IGNORED_DIRS
            and not (current_path / name).is_symlink()
            and not (name.startswith(".") and name != ".github")
        )
        for name in sorted(files):
            path = current_path / name
            if path.is_symlink() or _is_sensitive(path):
                continue
            try:
                resolved = path.resolve(strict=True)
                resolved.relative_to(WORKSPACE_ROOT)
                stat = resolved.stat()
            except (OSError, ValueError):
                continue
            rel = resolved.relative_to(WORKSPACE_ROOT).as_posix()
            entries.append({
                "path": rel,
                "kind": _file_kind(resolved),
                "size": stat.st_size,
                "extension": resolved.suffix.lower() or "[no extension]",
            })
            if len(entries) >= MAX_INDEX_FILES:
                break
        if len(entries) >= MAX_INDEX_FILES:
            break

    return {
        "workspace_root_name": WORKSPACE_ROOT.name,
        "requested_path": relative_path or ".",
        "file_count": len(entries),
        "truncated": len(entries) >= MAX_INDEX_FILES,
        "entries": entries,
    }


def read_workspace_file(relative_path: str) -> dict[str, Any]:
    if not relative_path or Path(relative_path).is_absolute():
        raise WorkspaceError("Specificare un percorso relativo alla workspace.")
    path = _safe_path(relative_path)
    if not path.is_file():
        raise WorkspaceError("Il percorso richiesto non è un file.")
    if _is_ignored(path) or _is_sensitive(path):
        raise WorkspaceError("Questo file è escluso dalla lettura.")
    if path.suffix.lower() not in TEXT_SUFFIXES and path.name not in TEXT_FILENAMES:
        raise WorkspaceError("Formato non testuale o non autorizzato.")
    size = path.stat().st_size
    if size > MAX_FILE_BYTES:
        raise WorkspaceError(f"File troppo grande: limite {MAX_FILE_BYTES} byte.")
    try:
        content = path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        raise WorkspaceError("Il file non è testo UTF-8 leggibile.") from exc
    return {"path": path.relative_to(WORKSPACE_ROOT).as_posix(), "size": size, "content": content}


# Explicit scopes combine directory conventions, filenames and source extensions.
# Binary assets are inventoried by metadata only; their contents are never sent to the model.
AGENT_SCOPES = {
    "orchestrator": (
        "Panoramica repository, struttura, dipendenze e stato delle aree.",
        lambda p: True,
    ),
    "opengoal": (
        "Sorgenti e configurazione OpenGOAL, GOAL, motore, compiler, runtime e build.",
        lambda p: (
            p.startswith(("docs/opengoal/", "opengoal/", "goal_src/", "game_src/"))
            or any(k in p.lower() for k in (
                "opengoal", "goal_src", "cmake", "compiler", "engine", "runtime",
                "decompiler", "build_level",
            ))
            or p.lower().endswith((
                ".goal", ".gc", ".cpp", ".cc", ".cxx", ".hpp", ".hh", ".h",
                ".cmake", ".s", ".asm",
            ))
        ),
    ),
    "environment": (
        "Pipeline, specifiche e asset degli ambienti 3D, geometrie e collisioni.",
        lambda p: (
            p.startswith((
                "docs/environment/", "assets/", "custom_assets/", "environments/",
                "levels/", "models/", "textures/", "materials/",
            ))
            or any(k in p.lower() for k in (
                "asset_pipeline", "environment", "level_design", "geometry",
                "collision", "gltf", "texture", "mesh", "terrain", "material",
            ))
            or Path(p).suffix.lower() in BINARY_ASSET_SUFFIXES
        ),
    ),
    "gameplay": (
        "Specifiche e sorgenti dei sistemi di gioco, giocatore, missioni e combattimento.",
        lambda p: (
            p.startswith((
                "docs/gameplay/", "gameplay/", "goal_src/jak3/game/",
                "src/gameplay/", "src/game/",
            ))
            or any(k in p.lower() for k in (
                "gameplay", "player", "combat", "weapon", "vehicle",
                "mission", "boss", "input", "movement", "enemy",
            ))
        ),
    ),
    "qa": (
        "Test, workflow CI, validazione e documentazione QA.",
        lambda p: (
            p.startswith(("docs/qa/", "tests/", ".github/workflows/"))
            or any(k in p.lower() for k in ("test", "validation", "verification", "qa"))
            or p.lower().endswith(("pytest.ini", "tox.ini"))
        ),
    ),
    "git_build": (
        "Configurazione Git, dipendenze, CI, packaging e pipeline di build.",
        lambda p: (
            p.startswith(("docs/git-build/", ".github/"))
            or p.lower() in {
                "requirements.txt", "requirements-dev.txt", "pyproject.toml",
                "cmakelists.txt", "cmakepresets.json", ".gitignore", "makefile",
                "justfile", "meson.build", "poetry.lock", "uv.lock",
                "pdm.lock", "pipfile", "pipfile.lock",
            }
            or any(k in p.lower() for k in (
                "build.", "cmake", "ninja", "workflow", "dockerfile",
                "pyproject", "requirements", "lockfile",
            ))
        ),
    ),
}


def analyze_workspace() -> dict[str, Any]:
    inventory = list_workspace()
    entries = inventory["entries"]
    extensions = Counter(item["extension"] for item in entries)
    kinds = Counter(item["kind"] for item in entries)
    top_level = sorted({item["path"].split("/", 1)[0] for item in entries})
    agents = {}
    for agent_id, (scope, predicate) in AGENT_SCOPES.items():
        matched = [item for item in entries if predicate(item["path"])]
        agents[agent_id] = {
            "scope": scope,
            "matched_file_count": len(matched),
            "evidence": [item["path"] for item in matched[:MAX_EVIDENCE_PATHS_PER_AGENT]],
            "evidence_inventory": matched[:MAX_EVIDENCE_PATHS_PER_AGENT],
            "evidence_truncated": len(matched) > MAX_EVIDENCE_PATHS_PER_AGENT,
            "evidence_status": "available" if matched else "missing",
            "gap_notice": None if matched else (
                "Nessuna evidenza pertinente trovata nei percorsi indicizzati. "
                "Non formulare conclusioni tecniche; richiedere documentazione o sorgenti."
            ),
        }
    missing_agents = [
        agent_id for agent_id, data in agents.items()
        if agent_id != "orchestrator" and data["evidence_status"] == "missing"
    ]
    return {
        "workspace_root_name": inventory["workspace_root_name"],
        "file_count": inventory["file_count"],
        "truncated": inventory["truncated"],
        "top_level_paths": top_level,
        "extensions": dict(sorted(extensions.items())),
        "file_kinds": dict(sorted(kinds.items())),
        "agents": agents,
        "coverage": {
            "specialist_count": len(AGENT_SCOPES) - 1,
            "specialists_with_evidence": len(AGENT_SCOPES) - 1 - len(missing_agents),
            "specialists_missing_evidence": missing_agents,
        },
        "limitations": [
            "Analisi strutturale deterministica: non sono state avviate sessioni LLM indipendenti.",
            "L'assegnazione si basa su percorsi, nomi, estensioni e metadati; non equivale a una revisione semantica.",
            "I file binari e gli asset sono inventariati solo tramite percorso, estensione e dimensione; i contenuti non vengono letti né inviati al modello.",
            "I contenuti testuali sono letti solo tramite endpoint read-only e rispettano allowlist e limiti dimensionali.",
            "Le lacune sono esplicitate: nessuna informazione tecnica viene inventata per riempirle.",
            "Nessun file è stato modificato e nessun comando o processo di build è stato eseguito.",
        ],
    }
