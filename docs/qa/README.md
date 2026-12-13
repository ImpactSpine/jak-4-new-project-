# QA and Validation Scope

## Responsibility

Own reproducible test strategy, regression prevention, acceptance criteria, risk reporting, and independent validation.

## Current confirmed evidence

- The AI Studio has automated tests for orchestration and read-only workspace inspection.
- The project requires task reports containing scope, changed files, commands and exit codes, results, limitations, risks, and commit or pull request reference.
- No game runtime or OpenGOAL build has been verified by this repository's current test suite.

## Validation layers

1. **Static checks:** formatting, import/compile checks, and configuration validation.
2. **Unit tests:** deterministic logic and boundary conditions.
3. **Integration tests:** API, workspace isolation, and agent/provider boundaries.
4. **Build validation:** only after a documented, approved, non-destructive build workflow exists.
5. **Gameplay validation:** reproducible in-game acceptance criteria once a runnable vertical slice exists.

## Reporting rules

Separate passed, failed, skipped, and not-run checks. Never describe a skipped or unavailable check as passed. Include exact evidence and known limitations.

## Open questions

Game-specific test harnesses, target performance budgets, and gameplay acceptance thresholds remain **not yet defined**.
