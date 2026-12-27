# Autonomous work plan (resume here, no questions needed)

Owner directive: build the best possible game per the two briefs, keep going, do not stop after one
small task. Work top to bottom. Never claim unverified work.

## 0. First action every session
1. Read `docs/PROJECT_STATE.md`, this file, `AGENTS.md`.
2. `python3 tools/verify_skills.py` (must PASS) and `.venv/bin/python tools/kage_assets/verify.py --all`.
3. `gh run list --limit 5` — read the latest `unity-license-request` result. Its annotations carry
   the licensing diagnosis (logs/artifacts are NOT downloadable from the agent sandbox).
4. If `UNITY_EMAIL`+`UNITY_PASSWORD` activate Unity inside the container, skip `.ulf` entirely.

## 1. Licence (unblocks everything)
- Try `Unity.Licensing.Client --activate-ulf --username --password --include-personal`.
- Fallback: `--create-manual-activation-file --activation-file-path /tmp/lic/unity.alf --username
  --password` -> artifact -> collaborator exchanges at license.unity3d.com/manual -> UNITY_LICENSE.
- Then add `compile.yml` (EditMode+PlayMode), `build-android.yml` (ubuntu, ARM64 APK),
  `build-windows.yml` (windows-latest, IL2CPP). Every workflow self-diagnoses via `::error::` lines.

## 2. Vertical slice (Brief §15) — build in this order
1. URP asset + renderer settings (`Assets/Settings/`), PC High / Android Low presets.
2. Tsukimori street block + one house interior from procedural OBJ kit
   (`tools/kage_assets/procgen_meshes.py` — NOT YET WRITTEN, write it first).
3. Ren controller polish: footstep surface events, head bob, flashlight + battery, hand interaction.
4. Memory Recorder: record/replay, hidden dialogue clue, save integration.
5. Reflection puzzle: planar reflection on a mirror, object present only in reflection.
6. KAGE: Observation -> Imitation state machine + encounter director, deterministic for tests.
7. Save/load + checkpoint + objective tracker + subtitle system + pause/settings/accessibility.
8. Android touch controls (OnScreenStick/Button), safe area.
9. EditMode + PlayMode tests for every system above.

## 3. Then (in order)
Chapter 1 village -> School -> Mori Residence -> Silent Forest -> Reflection Shrine -> 3 endings
(`EndingRules` + route tests); cinematics via Timeline; audio mixer buses; Addressables groups;
Android presets + PAD; PC presets; final QA + build evidence in `docs/builds/`.

## Rules that never bend
No voice acting (text only). Licence row before any asset. No fake builds. Additive changes only.
Report per phase: DONE AND VERIFIED / IMPLEMENTED NOT VERIFIED / BLOCKED / NOT STARTED.
