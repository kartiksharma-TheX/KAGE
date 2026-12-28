# START HERE — KAGE: THE LAST REFLECTION

Read this file first, then the four files below **in this order**. Do not ask the collaborator to
re-explain anything; everything needed is in the repository.

1. `AGENTS.md` — mandatory skill routing, non-negotiables, real command list.
2. `docs/PROJECT_STATE.md` — what is done, what is blocked, the next three actions.
3. `docs/AUTONOMOUS_PLAN.md` — the ordered work plan (licence → vertical slice → campaign).
4. `docs/REQUIREMENT_TRACEABILITY.md` — every requirement from both briefs and its true status.
5. `docs/QUALITY_BAR.md` — the collaborator's taste: cinematics, reflections, fear level (BINDING).
6. `docs/PHASE01_AUDIT.md` + `docs/BUILD_SETUP.md` — environment facts and licence setup.

## Immediate first actions (no questions)
```bash
python3 tools/verify_skills.py                      # must PASS (200 skills)
.venv/bin/python tools/kage_assets/verify.py --all  # assets + manifests (bootstrap.sh if no venv)
gh run list --limit 5                                # latest CI results
gh api repos/kartiksharma-TheX/KAGE/commits/$(git rev-parse HEAD)/check-runs \
  --jq '.check_runs[] | "\(.name) \(.conclusion)"'  # step-level status
```
Workflow **logs and artifacts are not downloadable from the agent sandbox** — workflows are written
to self-diagnose through `::error::`/`::notice::` annotations; read those via the check-runs
annotations endpoint.

## Where work stands
- Licence: `UNITY_EMAIL` + `UNITY_PASSWORD` present in secrets, `UNITY_LICENSE` still required.
  Unity 6 licensing client = `--activate-ulf` / `--create-manual-activation-file`. See BUILD_SETUP.
- Code: `FirstPersonController`, `InteractionProbe`, `SaveSystem`, `Kage.Runtime.asmdef`.
- Assets: 24 procedural PBR maps, 19 original audio cues, 10 CC0 recordings, 43 manifest rows.
- CI: `validate` green. Build workflows not written yet (deliberately, until licence activates).

## Rules that never bend
No voice acting (text only). Licence row before any asset. No claim of a build without a verified
artifact. Additive changes only. Report per phase: DONE AND VERIFIED / IMPLEMENTED NOT VERIFIED /
BLOCKED / NOT STARTED.
