# Jak 4 — Project Baseline

## Confirmed project direction

- This repository is the clean start for **Jak 4: Legacy of the Dark Makers**.
- The project follows a prototype-first strategy: one polished playable vertical slice before content expansion.
- The initial vertical slice target is one original region, one main mission, one boss, and the core gameplay loop.
- Preserve the classic Jak and Daxter identity and atmosphere while creating original content.
- Favor physically connected exploration; avoid visible loading transitions unless justified by story or level design.
- Keep the existing OpenGOAL installation and game data outside this repository.

## Current implementation status

This repository currently contains the AI Studio planning and read-only analysis control plane. The presence of an agent profile or a planning document does not mean that a game subsystem has been implemented.

## Decisions still required

The following are not established by the current repository and must not be treated as approved design decisions:

- Final setting, geography, narrative outline, characters, factions, and mission sequence.
- OpenGOAL integration architecture and verified toolchain workflow.
- Player movement, combat, Morph Gun, Dark/Light Jak, vehicle, puzzle, and boss specifications.
- Asset authoring formats, import pipeline, collision standards, and performance budgets.
- Supported runtime targets and measurable performance requirements.

## Evidence policy

Every analysis must distinguish:
- **Confirmed:** explicitly documented or implemented in the repository.
- **Proposed:** a recommendation that still requires human approval.
- **Unknown:** information not present in the available evidence.
- **Not verified:** a claim that requires a test or inspection that has not been performed.

Do not fill gaps with invented project decisions. Cite repository paths for factual claims.
