---
name: kage-parallel-workstreams
description: >
  How KAGE work is split into parallel workstreams with disjoint file ownership, dependency
  waves and merge gates, so several streams can run at once without overwriting each other.
  Use when a phase has independent deliverables (art / audio / code / docs), when the build
  matrix fans out, or when a task must be resumed without context loss. Not for Unity API
  questions (`unity-*`) or the general playtest loop (`game-loop`).
---

# KAGE parallel workstreams

## What "parallel" means here (no invented capability)
The agent cannot spawn independent LLM sub-agents in this environment. What it *does* do is:
1. issue genuinely concurrent tool calls (multiple `bash`/file operations per step),
2. partition the repository into **file-owned streams** so concurrent edits cannot collide,
3. fan out CI jobs across platforms,
4. keep a resumable state file so a later session continues without re-discovery.

If you are reading this in an environment that *can* spawn sub-agents, the same ownership table
applies unchanged — give each sub-agent exactly one stream and its allowed paths.

## Stream table (owner = exclusive write scope)
| Stream | Owns | Never touches |
|---|---|---|
| A · Engine | `Assets/Scripts/`, `Assets/Scenes/`, `ProjectSettings/`, `Packages/` | art, audio, docs |
| B · Art | `Assets/Art/`, `Assets/Environments/`, `Assets/Materials/`, `tools/kage_assets/procgen_*` | scripts, audio |
| C · Audio | `Assets/Audio/`, `tools/kage_assets/procgen_audio.py` | scripts, art |
| D · Content | `Assets/Cinematics/`, `Assets/Data/`, narrative docs | engine code |
| E · Pipeline | `.github/workflows/`, `tools/kage_assets/{fetch,verify,manifest,audit}.py`, `docs/builds/` | gameplay code |
| F · Docs/QA evidence | `docs/`, `CHANGELOG.md` | anything else |

## Dependency waves
- **Wave 1 (parallel):** E pipeline + B art + C audio — no shared files.
- **Wave 2 (after A skeleton exists):** A engine + D content — D writes data assets only.
- **Wave 3 (serial):** F evidence, then merge gates.

## Merge gates (each stream must pass before its outputs are "done")
1. `python3 tools/verify_skills.py` exit 0 (only when skills changed).
2. `.venv/bin/python tools/kage_assets/verify.py --all` exit 0 (only when assets changed).
3. `Files:` list in the phase report is disjoint from other streams' claims.
4. No stream edits another stream's file without a note in `CHANGELOG.md`.

## Resume protocol
`docs/PROJECT_STATE.md` records: current wave, completed deliverables, open blockers, next three
actions. Update it at the end of every turn. A new session reads it before anything else.
