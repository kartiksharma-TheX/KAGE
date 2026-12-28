# AGENTS.md — KAGE: THE LAST REFLECTION

> New session? Read `START_HERE.md` first, then this file.

Read this file first in every session. The project is a Unity 6 URP psychological survival-horror
game for Windows x64 and Android ARM64, built from the repository as the single source of truth.

## 1. Skill routing (mandatory)

For **any** game-development task in this repository, load `.agents/skills/router/SKILL.md`
first and follow the skill it selects. Never load Godot, Unreal, Roblox, Bevy, Defold, LÖVE,
Phaser, PixiJS, three.js or pygame skills into the Unity implementation path.

Unity work path (in order of use): `router` → `unity-csharp-scripting`, `unity-input-system`,
`unity-physics`, `unity-animation`, `unity-scriptableobjects`, `unity-navmesh`,
`unity-build-pipeline`, `unity-build-size` → disciplines (`game-ai`, `game-visuals`,
`audio-design`, `save-systems`, `dialogue-systems`, `shader-programming`, `level-design`,
`game-ui-ux`, `camera-systems`, `performance-optimization`, `puzzle`, `visual-novel`,
`game-loop`, `create-game-assets`, `ai-behavior-trees-utility-ai`).

Project-local skills (`.agents/skills/kage-*`) carry KAGE's own rules and override generic advice
where they conflict: `kage-horror-narrative`, `kage-japanese-environment-art`,
`kage-blender-asset-pipeline`, `kage-pbr-material-pipeline`, `kage-asset-license-auditor`,
`kage-asset-scout`, `kage-character-production`, `kage-procedural-audio`,
`kage-voice-localization`, `kage-urp-rendering`, `kage-android-performance`,
`kage-pc-release`, `kage-gameplay-qa`, `kage-cinematic-pipeline`, `kage-build-evidence`.

Verify the skill installation at any time:

```
python3 tools/verify_skills.py        # writes docs/SKILLS_INSTALL_REPORT.md, must exit 0
```

## 2. Non-negotiables

- **No fake success.** A build/feature is only "verified" per `kage-build-evidence` (run id,
  artifact, hash, editor version, tests, working link). Everything else is labelled
  IMPLEMENTED NOT VERIFIED / BLOCKED / NOT STARTED.
- **No voice acting.** Text-only dialogue (see `kage-voice-localization`). Audio is
  generated score/SFX plus licence-cleared recordings.
- **Licence gate.** Nothing enters `Assets/` without a manifest row first
  (`Assets/ThirdParty/ASSET_MANIFEST.csv`, `AUDIO_MANIFEST.csv`).
- **Additive changes.** Preserve working systems; justify any rewrite in `CHANGELOG.md`.
- **Evidence before claims.** Every phase ends with `docs/PHASE_REPORTS/PHASE<NN>.md`.

## 3. Environment reality (re-audit each session)

The agent sandbox has **no Unity Editor, no C# compiler, no Blender, no ffmpeg/dotnet**. Network
egress is limited to GitHub, npm and PyPI; Poly Haven, ambientCG, Pixabay, Mixkit, Freesound and
Kenney are blocked. Therefore compilation, Unity import, baking, builds and device testing happen
on the user's GitHub Actions runner (game-ci) or the user's machine — never claimed from here.

## 4. Commands

```bash
python3 tools/verify_skills.py                                  # skill + router audit
.venv/bin/python tools/kage_assets/procgen_textures.py          # regenerate PBR families
.venv/bin/python tools/kage_assets/procgen_audio.py [--only ID] # regenerate score/SFX
.venv/bin/python tools/kage_assets/fetch.py --check             # source reachability
.venv/bin/python tools/kage_assets/verify.py --all [--strict]   # asset integrity gate
```

Python dependencies live in `.venv` (not committed): `bash tools/bootstrap.sh`.
