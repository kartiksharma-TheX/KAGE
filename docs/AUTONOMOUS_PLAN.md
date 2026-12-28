# Autonomous work plan — KAGE: THE LAST REFLECTION

> Owner directive: build the best possible game per the **two briefs** — (1) the **Master Brief**
> (game design: Unity 6 URP psychological survival-horror, PC x64 + Android ARM64, 3 endings,
> 5 locations, 20 gameplay systems, KAGE Observation→Imitation AI) and (2) the **Build Brief**
> (licence-gated, CI-verified, evidence-first, no fake builds, no voice acting, additive changes).
> Keep going. Work top to bottom. Never claim unverified work. Resume here; no questions needed.

This file is the single operating plan. It is written to be followed literally, in order, by an
agent that cannot run Unity. Every item states what to do, what proves it, and what blocks it.

---

## 0. First action every session (run this exact checklist)

1. Read `docs/PROJECT_STATE.md`, this file, and `AGENTS.md`.
2. Run the integrity gates (must PASS before any new work):
   - `python3 tools/verify_skills.py` → writes `docs/SKILLS_INSTALL_REPORT.md`, must exit 0.
   - `.venv/bin/python tools/kage_assets/verify.py --all` → manifest/asset integrity, must be clean.
3. Read the latest CI state: `gh run list --limit 5`. Read the most recent `unity-license-request`
   and `secrets-preflight` results. Their **step conclusions / annotations** carry the licensing
   diagnosis (workflow logs and artifacts are NOT downloadable from the agent sandbox).
4. If `UNITY_EMAIL` + `UNITY_PASSWORD` can activate Unity inside the container, skip `.ulf` entirely.
5. Confirm the current blocker from `docs/BUILD_SETUP.md`: **`UNITY_LICENSE` is the gate**. Until it
   is set, no Unity compile/import/build/test may be claimed as done.

## 1. Licence (unblocks everything — do this first)

**Owner constraint (hard): the owner has only a phone. No PC, no local Unity. Every Unity build
happens on GitHub Actions. Nothing is ever built or verified locally.**

- **Primary build path = `.github/workflows/build-all.yml`.** One tap ("Run workflow") → validate
  → compile (EditMode+PlayMode) → Android APK → Windows build, in order, on GitHub runners.
  Choose `all` / `android` / `windows` / `compile` at the prompt. Re-runs cancel the previous run.
- Licence activation is **phone-only, Route A** (see `docs/BUILD_SETUP.md`):
  1. Repo → **Actions** → `unity-license-request` → **Run workflow** (phone browser).
  2. Run → **Artifacts** → download `unity-activation-file` (`.alf`).
  3. https://license.unity3d.com/manual in the phone browser → sign in → upload `.alf` →
     choose **Unity Personal** → download the `.ulf`.
  4. Repo → **Settings → Secrets and variables → Actions → New repository secret** →
     name `UNITY_LICENSE`, paste the whole `.ulf` (including `<root>`/XML tags).
  5. Re-run `secrets-preflight` — it must go fully green.
- Then the standalone game-ci workflows (each self-diagnoses via `::error::` lines):
  - `compile.yml` — EditMode + PlayMode tests (ubuntu).
  - `build-android.yml` — ubuntu, ARM64 APK.
  - `build-windows.yml` — windows-latest, IL2CPP.
- Pin the editor from `ProjectSettings/ProjectVersion.txt` (currently `6000.0.58f1`); the CI image
  tag is derived from it. Change the file and the image version together, never one alone.

## 2. Vertical slice (Master Brief §15) — build in this exact order

1. **URP asset + renderer settings** (`Assets/Settings/`): PC High / Android Low presets.
2. **Tsukimori street block + one house interior** from the procedural OBJ kit.
   `tools/kage_assets/procgen_meshes.py` is **NOT YET WRITTEN — write it first** (modular Japanese
   kit as OBJ + MTL, verified by `verify.py --meshes` bounds/degenerate-face checks).
3. **Ren controller polish**: footstep surface events, head bob, flashlight + battery, hand interaction.
4. **Memory Recorder**: record/replay, hidden dialogue clue, save integration.
5. **Reflection puzzle**: planar reflection on a mirror; an object present only in the reflection.
6. **KAGE**: Observation → Imitation state machine + encounter director, deterministic for tests.
7. **Save/load + checkpoint + objective tracker + subtitle system + pause/settings/accessibility.**
8. **Android touch controls** (OnScreenStick/Button), safe area.
9. **EditMode + PlayMode tests** for every system above.

## 3. Then (in order)

Chapter 1 village → School → Mori Residence → Silent Forest → Reflection Shrine → 3 endings
(`EndingRules` + route tests); cinematics via Timeline; audio mixer buses; Addressables groups;
Android presets + PAD; PC presets; final QA + build evidence in `docs/builds/`.

## 4. Status vocabulary (use in every phase report)

- **DONE AND VERIFIED** — evidence exists in this repo and is reproducible.
- **IMPLEMENTED NOT VERIFIED** — real code/asset exists, not yet compiled/imported/built.
- **BLOCKED** — impossible in the current environment (state the exact blocker).
- **NOT STARTED** — nothing yet.

## Rules that never bend

- **No voice acting.** Text-only dialogue (VO slot preserved in schema). Audio = generated
  score/SFX + licence-cleared recordings.
- **Licence row before any asset.** Nothing enters `Assets/` without a manifest row
  (`Assets/ThirdParty/ASSET_MANIFEST.csv`, `AUDIO_MANIFEST.csv`).
- **No fake builds.** A build/feature is only "verified" per `kage-build-evidence` (run id,
  artifact, hash, editor version, tests, working link). Everything else is labelled per §4.
- **Additive changes only.** Preserve working systems; justify any rewrite in `CHANGELOG.md`.
- **Evidence before claims.** Every phase ends with `docs/PHASE_REPORTS/PHASE<NN>.md`.
- **Skill routing is mandatory.** For any game-dev task, load `.agents/skills/router/SKILL.md`
  first and follow the skill it selects (see `AGENTS.md` §1). KAGE-local `kage-*` skills override
  generic advice where they conflict.
