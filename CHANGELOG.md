# Changelog

All notable changes to KAGE: THE LAST REFLECTION. Format based on Keep a Changelog; the project
does not yet follow semantic versioning because there is no build artifact.

## [0.1.0] — 2026-12-27 — Phase 1: audit, skills, asset pipeline

### Added
- `AGENTS.md` with mandatory skill-router instruction, non-negotiables and real command list.
- Agent Skills: 83-skill public collection (`gamedev-skills/awesome-gamedev-agent-skills`,
  pinned commit `2edd54a2af7234030770e862b155057df79988be`) plus `skills-lock.json`.
- 15 project-local KAGE skills under `.agents/skills/kage-*`, covering narrative, Japanese
  environment art, mesh pipeline, PBR materials, licence auditing, asset scouting, character
  production, procedural audio, voice/localisation, URP rendering, Android performance, PC
  release, gameplay QA, cinematic pipeline and build evidence.
- `tools/verify_skills.py` — frontmatter/lockfile/coverage audit that writes
  `docs/SKILLS_INSTALL_REPORT.md` (currently **PASS**: 98 skills, 0 failures).
- `tools/kage_assets/` — manifest, verifier, licence-gated fetcher, PBR texture generator,
  procedural audio generator, `bootstrap.sh`, `requirements.txt`.
- `Assets/Art/Textures/` — 6 original PBR families × 4 maps, 512 px, seamless by construction.
- `Assets/Audio/` — 19 original cues (beds, music, SFX, footsteps) generated deterministically.
- `Assets/Audio/ThirdParty/` — 10 curated CC0 recordings fetched from a pinned GitHub commit,
  screened, decoded and hashed.
- `Assets/ThirdParty/ASSET_MANIFEST.csv` + `AUDIO_MANIFEST.csv` — 43 licence-tracked rows.
- `docs/PHASE01_AUDIT.md`, `docs/ASSET_PIPELINE.md`, `docs/REQUIREMENT_TRACEABILITY.md`.

### Decisions
- Unity pinned to 6 LTS `6000.0.x` + URP (no editor in sandbox to detect).
- Build verification via GitHub Actions (game-ci); `UNITY_LICENSE` supplied by the user.
- Voice acting dropped by user decision: text/subtitle delivery, VO slot preserved in schema.
- Art direction: art-directed stylised realism from original procedural work, not "photoreal".

### Blocked / not done
- No Unity project exists yet, therefore **no compile, import, bake or build has been verified**.
- Windows and Android artifacts: BLOCKED (no Unity, no licence, no device).
- Approved asset libraries (Poly Haven, ambientCG, Pixabay, Mixkit, Freesound, Kenney): BLOCKED
  by sandbox egress; pipeline implemented and proven against a reachable CC0 GitHub source.
