# Requirement traceability — Master Brief vs. actual repository state

Status vocabulary (from `.agents/skills/kage-build-evidence`):
**VERIFIED** = evidence in this repo and reproducible · **IMPLEMENTED UNVERIFIED** = real code/asset
exists, not yet compiled/imported/built · **BLOCKED** = impossible in the current environment ·
**NOT STARTED** = nothing yet.

Last updated: 2026-12-27 (after Phase 1 + skills + asset pipeline).

## Section coverage

| Brief § | Requirement | Status | Evidence / gap |
|---|---|---|---|
| §1 | Unity 6 URP, Win x64 + Android ARM64, 3 endings, 5 locations | NOT STARTED | no Unity project yet |
| §2–3 | Premise, cast (Ren/Hana/Sachiko/Girl/KAGE) | NOT STARTED | narrative beats doc pending |
| §4 | Prologue + 5 chapters + resolution | NOT STARTED | — |
| §5 | Opening cinematic | NOT STARTED | — |
| §6 | Three endings reachable via decisions | NOT STARTED | — |
| §7 | 20 gameplay systems | NOT STARTED | — |
| §8 | KAGE 4-state AI + director | NOT STARTED | — |
| §9 | PBR materials | IMPLEMENTED UNVERIFIED | 6 families ✓ verified for seam/normal, not yet imported to Unity |
| §9 | Characters, rigs, facial animation | BLOCKED (fidelity) | no Blender; procedural stylised path planned |
| §10 | Original score + soundscape | IMPLEMENTED UNVERIFIED | 19 generated cues ✓, 10 CC0 recordings ✓ |
| §10 | Japanese voice performances | NOT PLANNED — user decision | text-only delivery; schema keeps VO slot |
| §11 | PC/Android architecture, Addressables, PAD | NOT STARTED | — |
| §12 | GitHub Actions validate/compile/build/artifacts | NOT STARTED | needs user `UNITY_LICENSE` secret |
| §13 | Phases 1–12 with evidence | IN PROGRESS | Phase 1 delivered |
| §14 | 16 acceptance criteria | see below | — |

## Acceptance criteria (Brief §M / §14)

| # | Criterion | Status |
|---|---|---|
| 1 | Game launches | NOT STARTED |
| 2 | Opening cinematic works | NOT STARTED |
| 3 | Five locations explorable | NOT STARTED |
| 4 | Gameplay systems work | NOT STARTED |
| 5 | Characters and animations work | NOT STARTED |
| 6 | KAGE encounters work | NOT STARTED |
| 7 | Story completable | NOT STARTED |
| 8 | Three endings implemented | NOT STARTED |
| 9 | Save/load works | NOT STARTED |
| 10 | PC controls work | NOT STARTED |
| 11 | Android touch controls work | NOT STARTED |
| 12 | Windows build verified | **BLOCKED** — no Unity/licence in agent sandbox |
| 13 | Android build verified | **BLOCKED** — same, plus no device |
| 14 | No critical compile errors | NOT STARTED |
| 15 | No progression-blocking bugs | NOT STARTED |
| 16 | Artifact links verified | **BLOCKED** until CI runs |
| 17 | Performance on named hardware | **BLOCKED** — no device, numbers would be invented |

## What is genuinely done and verified today

| Deliverable | Verification |
|---|---|
| 83-skill public collection installed + pinned | `python3 tools/verify_skills.py` → PASS, commit `2edd54a` |
| 15 KAGE project-local skills authored | same report: 15/15 required present, all frontmatter valid |
| Skill router instruction wired into `AGENTS.md` | file committed |
| Licence-gated acquisition pipeline | 10/10 files fetched, screened, decoded, hashed, manifest-rows written |
| Original PBR texture families | 24 files, seam + normal-map checks pass |
| Original audio cues | 19 files, clipping/DC/silence checks pass, loops crossfaded |
| Manifests | 43 rows, hash drift check passes |
| Environment + blocker audit | `docs/PHASE01_AUDIT.md` |
