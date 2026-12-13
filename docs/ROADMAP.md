# Project Roadmap

**Project:** Jak 4: Legacy of the Dark Makers  
**Strategy:** Prototype first; quality before content quantity.

## Milestone 0 — Repository and safety foundation
- [x] Confirm the new GitHub repository.
- [x] Create a dedicated foundation branch.
- [x] Define agent operating rules.
- [x] Document the target AI Studio architecture.
- [ ] Establish local clone and branch workflow.
- [ ] Add baseline CI checks.
- [ ] Define asset and generated-file policies.

## Milestone 1 — OpenGOAL technical audit
- [ ] Identify the exact OpenGOAL distribution and version.
- [ ] Map the relationship between executables, source trees, configuration, game data, and build outputs.
- [ ] Determine the supported Windows build procedure.
- [ ] Verify compiler, linker, SDK, and build-generator compatibility.
- [ ] Identify a safe minimal build or smoke test.
- [ ] Document known constraints and a reproducible setup guide.

**Exit criteria:** a reviewed technical report with evidence, commands, results, and a safe repeatable validation procedure.

## Milestone 2 — AI Studio minimum viable system
- [ ] Implement a task orchestrator with explicit task ownership.
- [ ] Add specialized agent instructions and scoped tool permissions.
- [ ] Add branch/worktree isolation.
- [ ] Add automated review and validation gates.
- [ ] Add logs, task reports, and recovery procedures.

**Exit criteria:** agents can complete a bounded documentation or code task, validate it, and submit a reviewable change without directly modifying the protected main branch.

## Milestone 3 — Playable vertical slice
Target scope:
- One original, interconnected region.
- One main mission.
- One boss encounter.
- Core player movement and traversal.
- Core combat and Morph Gun functionality.
- Essential puzzles and environmental interactions.
- A stable save/load and mission-completion path, subject to engine capabilities.

**Exit criteria:** a repeatable playable sequence with no known blocking defects in the agreed acceptance tests.

## Milestone 4 — Production foundation
- Expand the content pipeline.
- Improve tools for level assembly and asset validation.
- Establish performance budgets and profiling.
- Add regression coverage for core gameplay systems.
- Plan additional regions only after the vertical slice is stable.

## Project guardrails
- Do not expand world content to hide unstable core systems.
- Do not accept placeholder collision or traversal behavior as complete.
- Do not claim a build or test passed without recorded evidence.
- Keep original assets and source files traceable.
- Preserve the classic series identity while ensuring new locations and encounters feel distinct.