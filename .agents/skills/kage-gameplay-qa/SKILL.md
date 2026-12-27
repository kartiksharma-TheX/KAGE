---
name: kage-gameplay-qa
description: >
  KAGE test strategy and evidence: EditMode/PlayMode coverage, progression and soft-lock checks,
  puzzle solvability, save/load integrity, ending-route coverage and regression gates. Use when
  adding a system, fixing a bug or preparing a phase report. Not for build provenance
  (`kage-build-evidence`).
---

# KAGE gameplay QA

## Test layers
| Layer | Where | Must cover |
|---|---|---|
| EditMode | pure logic | save schema+migration, objective state, ending rules, fragment registry, subtitle timing |
| PlayMode | scene-based | controller movement, interaction raycast, recorder record/replay, reflection puzzle solve, KAGE state transitions, pause/settings |
| Route tests | scripted playthrough flags | Ending A, B, C each reachable; no route hits a null fragment |
| Soak | 30 min idle+move | no memory growth > 25 MB, no exception spam |

## Hard rules
- A bug is "fixed" only with a test that failed before and passes after, or a documented manual
  reproduction with before/after evidence.
- Every phase report separates: **DONE AND VERIFIED** / **IMPLEMENTED NOT VERIFIED** /
  **BLOCKED** / **NOT STARTED**. No item moves up a column without evidence.
- Soft-lock audit per chapter: can the player lose the only key item, drop below a ledge, or
  trigger a door before its flag? Gating must be flag-driven, never physics-driven.

## Commands
```
python3 tools/kage_assets/verify.py --all        # asset/manifest/audio/mesh integrity
gh workflow run compile.yml                       # Unity compile + EditMode/PlayMode tests
```
Route tests are driven by `Assets/Tests/Routes/EndingRouteTests.cs` with a headless Bot that
walks the flag graph; a route that cannot reach its ending fails the build, not the reviewer.
