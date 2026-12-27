# PROJECT STATE — read this first in a new session

Updated: 2026-12-27 · Branch: `arena/353b7766-kage` · Phase: **1 complete (foundation), 2 next**

## Done and verified
- Repository audit + environment audit → `docs/PHASE01_AUDIT.md`
- **199 skills** installed: 83 gamedev pack + 39 official Unity Technologies + 28 Blender
  production + 27 cherry-picked horror/character/cinematography + photorealistic-materials +
  multi-agent-orchestrator + 17 KAGE-local → `python3 tools/verify_skills.py` **PASS**
- Licence-gated asset pipeline working: 10 CC0 recordings fetched, screened, hashed
- 6 original PBR families (24 maps) + 19 original audio cues, all verified by `verify.py --all`
- CI: `validate` **SUCCESS** on GitHub (run 52116604099)
- CI: `secrets-preflight` identifies secret state: EMAIL ✅ PASSWORD ✅ **LICENSE ❌**

## Immediate blocker
`UNITY_LICENSE` is not set. Every Unity compile/build is blocked until it is. Route A (phone only)
is in `docs/BUILD_SETUP.md`. Until then: **no build may be claimed**.

## Next three actions (Phase 2)
1. Create the Unity 6 URP project skeleton (`ProjectSettings/`, `Packages/manifest.json` with URP 17,
   Input System, Addressables, Cinemachine, Timeline, Cinemachine; asmdef graph; Brief §K folders).
2. Add `compile.yml` + `build-android.yml` + `build-windows.yml` (game-ci, version from
   `ProjectVersion.txt`, split runners per platform).
3. Build the vertical slice: Tsukimori street + one house interior, Ren controller, flashlight,
   interaction, recorder clue, reflection puzzle, one KAGE Observation→Imitation encounter,
   save/load, subtitles, menus, PC + touch input, plus EditMode/PlayMode tests.

## Non-negotiables (repeat)
No voice acting. No fake builds. Licence row before asset. Additive changes. Evidence per phase.
