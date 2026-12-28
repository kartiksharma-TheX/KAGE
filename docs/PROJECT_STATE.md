# PROJECT STATE — read this first in a new session

Updated: 2026-12-28 · Branch: `arena/44f5fd46-kage` · Phase: **2 complete (5-chapter playable pipeline + Windows build GREEN)**

## Done and verified
- **199 skills verified**: `python3 tools/verify_skills.py` → `PASS` (including all 82/82 skills from `gamedev-skills/awesome-gamedev-agent-skills` and 17 kage-local skills).
- **Asset pipeline verified**: `verify.py --all` green (61 manifests, 19 audio cues, 24 PBR textures across 6 families, 8-piece Japanese modular OBJ kit).
- **CI `compile.yml`: `SUCCESS`** (EditMode + PlayMode tests pass, including `EndingSystemTests`).
- **CI `build-windows.yml`: `SUCCESS`** (`unityci/editor:ubuntu-6000.0.58f1-windows-mono-3`, `Mono2x`, real `builds/KAGE-Windows-x64/KAGE.exe` artifact uploaded with all 5 chapters).
- **Complete 5-chapter flow wired**:
  1. `Tsukimori_Street.unity` — real PBR materials, 8-piece Japanese OBJ kit, rain/wind/dread audio beds, `HorrorAtmosphere` (Perlin lantern flicker, dread fog tightening, bell/swell stingers), `VerticalSliceDirector`, `ChapterPortal` → `School` (`E`).
  2. `School.unity` — fluorescent hum, concrete corridor, portal → `Mori_Residence`.
  3. `Mori_Residence.unity` — tatami floor, warm lantern, rain drizzle, portal → `Silent_Forest` (sets `memories_complete`).
  4. `Silent_Forest.unity` — moonlight, dense blue-black fog, forest night + wind beds, portal → `Reflection_Shrine`.
  5. `Reflection_Shrine.unity` — cedar shrine, `ReflectionPuzzle` mirror, `KAGE` (`KageBrain`), `ShrineEndingController` → 3 endings (`Ending A — Dawn`, `Ending B — Empty Village`, `Ending C — Last Reflection`).

## Known limitation
- **Android ARM64 APK (`build-android.yml`)**: container has `PLAYBACK_ENGINES=AndroidPlayer,LinuxStandaloneSupport,` installed, but Unity reports `IsBuildTargetSupported(Android)=False` under the current `--activate-ulf` licence file. Windows x64 is the active green CI build target.

## Non-negotiables
No voice acting. No fake builds. Licence row before asset. Additive changes. Evidence per phase.
