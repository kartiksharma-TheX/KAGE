# START HERE — KAGE: THE LAST REFLECTION

Read these files **in this order** before starting work, then work autonomously without asking
questions. This is the entry point for a new session.

1. **`START_HERE.md`** — this file. The entry point.
2. **`AGENTS.md`** — skill-router rules + non-negotiables (no fake builds, no voice acting,
   licence gate, additive changes, evidence per phase).
3. **`docs/QUALITY_BAR.md`** — the owner's taste: top-tier cinematics, the mirror shows a second
   world, brutal authored scares, extreme intensity. **This overrides anything gentler.**
4. **`docs/PROJECT_STATE.md`** — current phase, done/verified, blockers, next actions.
5. **`docs/AUTONOMOUS_PLAN.md`** — the operating plan. Follow it top to bottom.
6. **`docs/REQUIREMENT_TRACEABILITY.md`** — Master Brief § coverage + acceptance criteria.
7. **`docs/PHASE01_AUDIT.md`** + **`docs/BUILD_SETUP.md`** — environment reality + licence/build
   setup (the owner has only a phone; CI is the only build path).

## Skills

200 skills installed in `.agents/skills` (83 gamedev pack, 39 Unity official, 28 Blender
production, 27 cherry-picked horror/character/cinematography, photoreal materials, orchestrators,
17 KAGE-local). Run `python3 tools/verify_skills.py` first — it **must PASS**. Use the router
(`.agents/skills/router/SKILL.md`) first, then Unity + `kage-*` skills only. Never load
Godot/Unreal/Roblox/Bevy/Defold/LÖVE/Phaser/PixiJS/three.js/pygame skills into the Unity path.

## Verify before anything

```bash
.venv/bin/python tools/kage_assets/verify.py --all   # asset + manifest integrity
gh run list --limit 5                                # read latest CI diagnostics
```

Logs/artifacts are NOT downloadable from the agent sandbox — read workflow diagnostics from
check-runs annotations / step conclusions.

## The owner's constraint (hard)

The owner has **only a phone** — no PC, no local Unity. **CI is the only build path.** Every
Unity compile/build/test happens on GitHub Actions runners. Never claim a build works without a
verified artifact (sha256 + run id). The agent (not the owner) runs the licence workflow and
triggers builds.

## Work order

1. Check the latest `unity-license-request` run. Unity 6 licence = `Unity.Licensing.Client
   --activate-ulf` (UNITY_EMAIL + UNITY_PASSWORD already in secrets) or
   `--create-manual-activation-file`. UNITY_LICENSE is the only thing blocking builds.
2. `compile.yml` (EditMode+PlayMode), `build-android.yml` (ubuntu, ARM64 APK),
   `build-windows.yml` (windows-latest, IL2CPP). Every workflow self-diagnoses via `::error::`.
   Push-trigger only.
3. Vertical slice: Tsukimori street + one house interior (procedural OBJ kit — write
   `tools/kage_assets/procgen_meshes.py` first), Ren controller polish, flashlight, recorder
   clue, mirror second-world puzzle, one KAGE Observation→Imitation encounter, save/load,
   subtitles, menus, Android touch controls, EditMode+PlayMode tests.
4. Then Chapter 1 → School → Mori Residence → Silent Forest → Reflection Shrine → 3 endings
   (A Dawn / B Empty Village / C Last Reflection) with route tests.

## Hard rules (repeat)

No voice acting (text-only dialogue). Licence manifest row before any asset. Never claim a build
works without a verified artifact. Additive changes only. No screamer images, no random scares —
brutal but authored. Report every phase as DONE AND VERIFIED / IMPLEMENTED NOT VERIFIED /
BLOCKED / NOT STARTED.
