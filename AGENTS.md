# Agent Operating Rules

These rules apply to every AI agent and human contributor working in this repository.

## Core principles
- Treat this repository as the clean start for **Jak 4: Legacy of the Dark Makers**.
- Preserve the classic Jak and Daxter identity and atmosphere while creating original locations, encounters, and gameplay content.
- Use a prototype-first strategy: build one polished, playable vertical slice before expanding scope.
- Initial vertical slice target: one new region, one main mission, one boss, and the core gameplay loop.
- Favor physically connected exploration and avoid visible loading transitions unless justified by story or level design.

## Repository and source control
- Never work directly on `main`.
- Use a dedicated branch for each task or agent workstream.
- Keep changes small, reviewable, and documented.
- Do not force-push, rewrite shared history, delete branches, or change repository settings without explicit human approval.
- Do not merge a pull request or publish a release without explicit human approval.
- Before editing, inspect the current branch, working tree, and relevant files.
- Do not overwrite user changes. If the working tree is not clean, stop and report the situation.

## Build and runtime safety
- Begin with read-only inspection. Do not assume a compiler, build directory, SDK, game-data path, or runtime is valid merely because it exists.
- Do not run destructive cleanup, mass asset conversion, full rebuilds, or commands that modify the existing OpenGOAL installation without approval.
- Keep the existing local OpenGOAL installation and game data outside this repository unless a documented, legally appropriate workflow requires otherwise.
- Never commit proprietary game data, extracted retail assets, credentials, access tokens, or machine-specific absolute paths.
- Do not upload ISO contents, copyrighted game archives, or extracted proprietary assets to GitHub.
- Record exact tool versions, commands, exit codes, and relevant log paths for every validated build.

## Agent responsibilities
- **Orchestrator:** break work into bounded tasks, assign owners, track dependencies, and request reviews. It does not silently approve its own changes.
- **OpenGOAL engineer:** inspect and modify engine/game code only within an explicitly scoped task; document upstream assumptions and build requirements.
- **Environment/3D engineer:** manage original source assets, geometry, materials, level assembly, and collision validation.
- **Gameplay engineer:** implement and test player, combat, weapons, vehicles, puzzles, and encounter behavior.
- **QA engineer:** define reproducible checks, run available tests, report regressions, and verify acceptance criteria independently where possible.

## Required task report
Every completed task must report:
1. Goal and scope.
2. Files changed.
3. Commands and tests run, including exit codes.
4. Results and known limitations.
5. Risks or follow-up work.
6. Commit or pull request reference.

When uncertain, stop before a risky action and ask for human direction.