# OpenGOAL Engineering Scope

## Responsibility

Own technical investigation of OpenGOAL integration, GOAL source organization, compiler/runtime assumptions, and reproducible build requirements.

## Current confirmed evidence

- The AI Studio repository currently has no verified OpenGOAL source integration or end-to-end game build.
- The existing local OpenGOAL installation and retail game data are outside this repository.
- The project rules require read-only inspection first and human approval before changes to the existing installation or game data.

## Investigation checklist

- [ ] Document the intended OpenGOAL version and provenance.
- [ ] Identify the minimal legal and reproducible development workflow.
- [ ] Map required source modules and build entry points from verified sources.
- [ ] Record compiler, SDK, and tool versions only after direct verification.
- [ ] Define a non-destructive smoke test and its expected evidence.
- [ ] Document failure modes and rollback boundaries.

## Constraints

Do not copy retail ISO contents, extracted proprietary assets, credentials, or machine-specific absolute paths into this repository. Do not claim a build works without command, exit-code, and log evidence.

## Open questions

All implementation details remain **unknown or unverified** until supported by repository evidence and an approved technical investigation.
