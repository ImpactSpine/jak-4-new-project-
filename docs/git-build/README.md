# Git and Build Engineering Scope

## Responsibility

Own branch hygiene, reviewable change flow, dependency and CI configuration, reproducible build planning, and task completion reports.

## Current confirmed evidence

- Work must not be performed directly on `main`.
- Use a dedicated branch for each task or agent workstream.
- Do not force-push, rewrite shared history, delete branches, change repository settings, merge, or release without explicit human approval.
- The repository currently has a GitHub Actions workflow for project checks.
- OpenGOAL build integration has not been verified in this repository.

## Investigation checklist

- [ ] Document branch naming and task isolation conventions.
- [ ] Keep CI scoped to checks that can run safely and reproducibly.
- [ ] Define dependency pinning and update policy.
- [ ] Define build artifact and log retention policy.
- [ ] Require task reports and reviewable commits.
- [ ] Add build jobs only after the toolchain and workflow are verified.

## Constraints

Never place credentials, retail game data, extracted proprietary assets, or machine-specific absolute paths in Git. No force-push, merge, release, or destructive cleanup without human approval.

## Open questions

A verified game build pipeline, artifact strategy, and release process are **not yet established**.
