# PROJECT STATE — read this first in a new session

Updated: 2026-12-28 · Branch: `arena/44f5fd46-kage` · Phase: **2 in progress (vertical slice code compiles + tests pass; builds being wired)**

## Done and verified
- Repository audit + environment audit → `docs/PHASE01_AUDIT.md`
- **199 skills** installed: 83 gamedev pack + 39 official Unity Technologies + 28 Blender
  production + 27 cherry-picked horror/character/cinematography + photorealistic-materials +
  multi-agent-orchestrator + 17 KAGE-local → `python3 tools/verify_skills.py` **PASS**
- Licence-gated asset pipeline working: 10 CC0 recordings fetched, screened, hashed
- 6 original PBR families (24 maps) + 19 original audio cues + 8-piece OBJ kit, all verified by
  `verify.py --all` (61 manifests, 19 audio, 24 textures, 8 meshes)
- CI: `validate` **SUCCESS** on GitHub
- **Licence activation works via CI** — `Unity.Licensing.Client --activate-ulf` with
  `UNITY_EMAIL` + `UNITY_PASSWORD` (already in secrets) activates Unity 6 Personal in the
  `unityci/editor` container. No `UNITY_LICENSE` secret needed. (Verified: compile run
  52218252353 — Unity compiled scripts and ran tests.)
- **CI: `compile` SUCCESS** (run 52218252353) — EditMode + PlayMode tests pass. All C# compiles.

## Licence (resolved — no longer a blocker)
The owner has only a phone; CI is the only build path. Licence activation is fully automated:
each Unity job runs `Unity.Licensing.Client --activate-ulf --username $UNITY_EMAIL
--password $UNITY_PASSWORD --include-personal` in-container. game-ci/unity-builder is NOT used
(it requires a `UNITY_LICENSE` secret/serial and does not do credential activation). Builds use
Unity batchmode directly via `Assets/Scripts/Editor/BuildScript.cs`.

## Phase 2 progress
- `tools/kage_assets/procgen_meshes.py`: 8-piece modular Japanese OBJ kit, `verify.py --meshes` OK.
- Workflows: `compile.yml` (EditMode+PlayMode, **green**), `build-android.yml` (ARM64 APK via
  Unity batchmode), `build-windows.yml` (Windows x64 IL2CPP via Unity batchmode) — all
  self-diagnosing via `::error::`, push-trigger only.
- Vertical-slice C# **compiles and tests pass** (DONE AND VERIFIED via CI run 52218252353):
  KAGE Observation→Imitation brain, encounter director, flashlight (battery), memory recorder
  (clue), reflection puzzle (second-world mirror), objective tracker, subtitles, touch controls,
  menus (main/pause/settings/accessibility), checkpoints (auto-save), footsteps (surface-aware),
  head-bob (reduced-motion aware), EditMode + PlayMode tests.

## Next actions (Phase 2 continues)
1. **Confirm builds go green** — `build-android.yml` + `build-windows.yml` (Unity batchmode).
   Fix any build errors they surface (scene list, Android SDK, Windows toolchain).
2. **Assemble the playable Tsukimori slice**: place the OBJ kit into a scene, wire Ren controller +
   flashlight + interaction + recorder clue + reflection puzzle + one KAGE encounter. Add a
   scene-builder or hand-authored scene.
3. **Chapter 1 → School → Mori Residence → Silent Forest → Reflection Shrine → 3 endings**
   (A Dawn / B Empty Village / C Last Reflection) with route tests.

## Non-negotiables (repeat)
No voice acting. No fake builds. Licence row before asset. Additive changes. Evidence per phase.
