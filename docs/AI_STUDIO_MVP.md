# AI Studio MVP — local planning control plane

**Version:** 0.1.1  
**Execution mode:** planning-only

## What exists in this milestone

- A local FastAPI application and browser dashboard.
- Six profiles: Lead Orchestrator plus OpenGOAL, Environment/3D, Gameplay, QA, and Git/Build specialists.
- Intent-aware deterministic routing, cross-functional specialist selection, explicit workstreams, and a structured coordinated plan.
- Local JSONL persistence under .studio-data/ by default.
- Read-only workspace inventory, bounded UTF-8 file reads, and deterministic per-agent evidence mapping.
- Specialist coverage reporting with explicit missing-evidence notices.
- Optional OpenAI Responses API integration for five independent, read-only specialist analyses followed by Lead Orchestrator consolidation.
- Bounded in-memory cache for the latest ten analyses, enabling Orchestrator-only retry without rerunning specialists.
- Deterministic fallback assembly when Orchestrator consolidation fails.
- A deterministic post-analysis quality gate that checks expected specialist IDs, missing/duplicate/unexpected reports, non-completed statuses, probable mid-sentence truncation, and a known contradiction where the Lead claims four reports are missing despite receiving all five.
- The quality gate downgrades an apparently completed Lead report to review_required when structural issues are found. It does not silently rewrite the model's claims.
- Local-only API key loading, bounded evidence selection, bounded output, request timeout, and provider error handling.
- Workspace path confinement, symlink rejection, sensitive-file exclusions, ignored-directory exclusions, and file-size limits.

## What does not exist yet

This milestone does not contain autonomous execution agents, shell execution, file-editing tools, Git write access, OpenGOAL integration, or automatic pull-request creation. The workspace analyzer maps evidence paths to specialist scopes; it does not semantically prove code behavior. Binary asset contents are never opened or sent to the model.

## API

- GET /api/health
- GET /api/agents
- GET /api/tasks
- POST /api/tasks
- GET /api/workspace/tree?path=
- GET /api/workspace/read?path=README.md
- GET /api/workspace/analysis
- POST /api/workspace/analyze-ai — five specialists and Lead consolidation, followed by deterministic quality checks.
- POST /api/workspace/analyze-ai/{analysis_id}/consolidate — retry only the Lead using cached specialist reports.

## Evidence and safety boundaries

- Workspace root defaults to the AI Studio repository root. Absolute paths, parent traversal, symlinks, ignored folders, secret-like files, and out-of-workspace paths are rejected.
- File reads are limited to allowlisted UTF-8 text files, 256 KiB per file. Binary assets are inventoried only by path, extension, and size.
- The AI endpoint sends selected repository text and the user's question to OpenAI. Do not use it on material you do not want sent to the configured provider.
- The current analysis is read-only. Models receive no shell, file-write, Git, or build tools.
- Quality-gate results are deterministic indicators, not proof of factual correctness. The end-of-text truncation check is heuristic and can produce false positives or miss a semantically incomplete report. Human review remains required.
- The gate recognizes a narrow set of contradiction patterns; it does not perform general semantic fact-checking.
- The cache retains at most ten analyses and is cleared when the server restarts.
- Human approval remains mandatory for destructive actions, merges, releases, and changes to OpenGOAL installation or game data.
