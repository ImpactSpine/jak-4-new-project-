# Jak 4 AI Studio — Initial Architecture

**Project:** Jak 4: Legacy of the Dark Makers  
**Status:** Foundation planning  
**Engine direction:** OpenGOAL-based development, subject to technical audit

## 1. Product goal
Build a maintainable development workspace in which specialized AI agents can research, implement, validate, and document game-development tasks under human supervision.
The AI Studio is development infrastructure; it is not itself the game runtime.

## 2. Initial architecture
```text
Human direction
      |
      v
Orchestrator
      |
      +---- OpenGOAL / Engine agent
      +---- Environment / 3D agent
      +---- Gameplay agent
      +---- QA / Validation agent
      |
      v
Task branches + review + integration
      |
      v
Build and test pipeline
```
This is a target architecture, not a claim that the agents or automation have already been implemented.

## 3. Responsibilities
### Orchestrator
- Convert design goals into bounded engineering tasks.
- Identify dependencies and assign one clear owner per task.
- Require acceptance criteria and a validation plan.
- Track blocked work and summarize decisions.
- Never merge its own work without the required review.

### OpenGOAL / Engine agent
- Map the relevant engine and game-code systems.
- Identify build inputs, generated outputs, and runtime dependencies.
- Propose the smallest safe engine changes.
- Keep engine modifications isolated and documented.

### Environment / 3D agent
- Create and validate original environment assets.
- Check scale, transforms, materials, level assembly, and collision geometry.
- Keep source assets separate from generated/imported outputs.

### Gameplay agent
- Work on player movement, combat, weapons, vehicles, puzzles, missions, and bosses.
- Define behavior and edge-case acceptance criteria.
- Coordinate changes to shared engine interfaces.

### QA / Validation agent
- Maintain reproducible smoke tests and regression checks.
- Verify collision, traversal, combat, mission flow, and stability.
- Distinguish tests that passed from checks that could not be run.

## 4. Repository layout target
The following layout will be introduced incrementally as real components are implemented:
```text
/
|-- AGENTS.md
|-- README.md
|-- docs/
|   |-- ARCHITECTURE.md
|   |-- ROADMAP.md
|   |-- OPEN_GOAL_AUDIT.md
|   `-- decisions/
|-- studio/
|   |-- orchestrator/
|   |-- agents/
|   `-- automation/
|-- game/
|   |-- source/
|   |-- levels/
|   `-- assets-src/
|-- tools/
|-- tests/
`-- .github/
    `-- workflows/
```
Do not create placeholder modules merely to make this tree appear complete. Add directories when they contain a defined responsibility and usable implementation.

## 5. Working model
- One task, one owner, one branch.
- Agents work in isolated branches or worktrees.
- Integration happens through pull requests and review.
- Automated checks are required where technically feasible.
- Human approval is required for destructive operations, changes to shared infrastructure, merges, releases, and actions involving proprietary game data.

## 6. OpenGOAL boundary
The existing local OpenGOAL installation is an external development dependency and an audit target. It is not part of this repository.
The team must first establish:
- exact executable and source provenance;
- supported build procedure;
- compiler and SDK compatibility;
- required game-data layout;
- a reproducible minimal build/test path;
- safe separation between source code and proprietary retail data.
No local absolute paths or retail game data should be committed.

## 7. Technical decision status
OpenGOAL is the current development direction, not yet a validated end-to-end build configuration. The first technical milestone is a read-only audit followed by a minimal, reversible validation experiment.