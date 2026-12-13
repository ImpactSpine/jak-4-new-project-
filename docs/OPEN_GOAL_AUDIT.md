# OpenGOAL Technical Audit

**Status:** Not started  
**Target:** Existing local Windows OpenGOAL installation  
**Mode:** Read-only discovery first

## Known local environment observations
These observations were supplied during the initial machine inspection. They are not yet an end-to-end build validation.
- OpenGOAL test root reported as `%USERPROFILE%\Jak4-Development\OpenGOAL-BuildTest`.
- Executables reported under `bin\`: `goalc.exe`, `gk.exe`, and `extractor.exe`.
- Data directories reported under `data\`: `goal_src`, `iso_data`, `game`, `out`, `custom_assets`, `decompiler`, and `decompiler_out`.
- Source tree includes `goal_src\jak3` with `build`, `dgos`, `engine`, `kernel`, `levels`, `lib`, and `pc`.
- Existing output directories include `out\jak3` and `out\jak3-buildtest`.
- The reported `jak3-buildtest\obj` directory contains object/intermediate files.
- A startup log lists OpenGOAL REPL commands including `mi`, `mng`, `build-kernel`, `m`, `ml`, and `make`.
- No `.git` directory or CMake/Ninja build manifest was found in the inspected OpenGOAL test root.
- Toolchain executables were found in Visual Studio Build Tools: CMake 3.31.6, Ninja 1.12.1, Clang/Clang-CL 19.1.5, MSVC 14.44.35207, Windows SDK 10.0.26100.0, and Visual Studio Build Tools 17.14.46.
- Python 3.15.3 and Git were found.

## Questions to resolve
### Distribution and provenance
- Which OpenGOAL release/build produced the executables?
- Which source revision corresponds to the included `goal_src` tree?
- Are the binaries and sources from the same compatible revision?

### Build system
- Is the supported build process driven by the OpenGOAL REPL, a separate source checkout, CMake/Ninja, or another wrapper?
- Where are the build definitions and dependency manifests?
- Which compiler/toolset versions are supported by this OpenGOAL revision?

### Runtime and data
- Which configuration directory is actually consumed by the launcher/runtime?
- Which data files are required for a minimal startup?
- How are generated outputs separated from source inputs?
- Which paths point to user-owned retail data and must remain outside Git?

### Validation
- Can the compiler report its version or start in a non-mutating diagnostic mode?
- Is there a documented no-op or minimal target?
- Can a clean test be performed in a disposable copy or dedicated worktree?
- What exact evidence demonstrates a successful build and runtime launch?

## Safety rules
- Do not run full-game builds during discovery.
- Do not delete or clean existing output directories.
- Do not overwrite the current OpenGOAL installation.
- Do not commit ISO contents, extracted retail assets, credentials, or local absolute paths.
- Prefer documentation and read-only inspection before any experiment.
- Any build experiment must be isolated, reversible, and approved before execution.

## Required audit report
The final report must include:
1. Distribution/source provenance and confidence level.
2. Directory map and data-flow explanation.
3. Toolchain compatibility assessment.
4. Supported build procedure with exact commands.
5. Minimal reproducible validation and its observed result.
6. Known blockers and recommended next actions.