# Phase 1 — Repository and environment audit

**Date:** 2026-12-27 · **Branch:** `arena/353b7766-kage` · **Base commit:** `3332c94`

## 1. Repository state at audit time

| Item | Finding |
|---|---|
| Tracked files before this phase | 1 (`README.md`, 6 bytes: `# KAGE`) |
| Commits | 1 (`Initial commit`) |
| Unity project | **absent** — no `Assets/`, `ProjectSettings/`, `Packages/manifest.json` |
| Unity version to detect | **none** — there is no `ProjectVersion.txt`; the version pin is our decision, not an existing fact |
| Scenes / scripts / assets | none |
| Build workflows | none |
| Existing functionality to preserve | none |
| Repo visibility | public (free GitHub Actions minutes) |
| Actions API | `actions/runs` readable; `actions/secrets` returns 403 with the agent token (user must add licence secrets) |

The Master Brief's assumption of an existing project does not hold: this is greenfield.

## 2. Environment audit (actually executed, not assumed)

| Tool | Result | Consequence |
|---|---|---|
| Unity Editor | **absent**, installer unreachable (`download.unity3d.com` refused) | no compile, no import, no bake, no build, no PlayMode test in-sandbox |
| Unity licence | none | builds require the user's `UNITY_LICENSE` secret |
| C# compiler (`dotnet`, `mono`, `csc`) | **absent**; `api.nuget.org` blocked | cannot even type-check C# against stubs; syntax-only review |
| Blender | **absent** (also unreachable) | headless modelling BLOCKED; procedural OBJ path used instead |
| ffmpeg / sox | absent | audio must be written directly by `soundfile` |
| Python | 3.11 + venv (`numpy 2.4.6`, `pillow 13.0.0`, `scipy 1.17.1`, `soundfile 0.14.0`) | texture + audio generation works |
| Node.js | 22.22.3 (installer needs ≥ 22.20) | `npx skills` install works |
| Git | 2.4x, no Git LFS | keep binary assets small; no LFS dependency |
| CPU / RAM / disk | 2 vCPU / 3 GB / 20 GB free | heavy DSP must be run per-cue; large repos must not be cloned |

### Network reachability (probed 2026-12-27)
`github.com`, `api.github.com`, `codeload.github.com`, `registry.npmjs.org`, `pypi.org`,
`files.pythonhosted.org` = **reachable**.
`polyhaven.com`, `api.polyhaven.com`, `ambientcg.com`, `pixabay.com`, `mixkit.co`,
`freesound.org`, `kenney.nl`, `raw.githubusercontent.com`, `objects.githubusercontent.com`
= **BLOCKED**.

**Consequence:** the Asset Pack's approved libraries cannot be contacted from this sandbox. The
acquisition pipeline is implemented and proven end-to-end against the one reachable CC0 source
(a GitHub-hosted CC0 audio repository). Everything else is generated, and the pipeline is ready
to run unchanged on a host with normal egress.

## 3. Decisions taken in this phase

| Decision | Value | Source |
|---|---|---|
| Engine | Unity 6 LTS `6000.0.x` + URP | user: "best" |
| Build verification | GitHub Actions (game-ci), user supplies `UNITY_LICENSE` | user |
| Build order | vertical slice first | user |
| Voice acting | **none** — text/subtitle delivery only | user |
| Art production | procedural + licence-cleared, art-directed stylised realism | user |
| Character base meshes | procedurally authored in-project for now; licensed base meshes optional later | open |

## 4. Blockers (exact)

1. **BLOCKED — Unity compile/import/build/test.** No editor, no licence. Requires the user's CI
   secrets. Nothing in this repository may be reported as build-verified until that exists.
2. **BLOCKED — approved asset libraries.** Egress allowlist. Workaround in place: procedural
   generation + GitHub CC0 acquisition.
3. **BLOCKED — device performance numbers.** No Android hardware. Any FPS/memory figure would be
   invented, so none is given.
4. **OPEN — character fidelity.** Procedural humanoids will be stylised. Photoreal cast needs
   licensed base meshes or a human artist.
