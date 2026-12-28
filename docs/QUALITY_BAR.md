# Quality Bar — KAGE: THE LAST REFLECTION

**This is the owner's taste. It overrides anything gentler in other docs.** When a decision
between "safe/comfortable" and "cinematic/brutal" is open, choose the latter. This bar is the
reference for every discipline: cinematics, level design, horror, AI, visuals, audio, UI.

## 1. Top-tier cinematics

- Every cutscene is a **filmed scene**, not a slideshow. Multi-shot camera (wide → close →
  detail), deliberate lens choices, camera movement that earns the emotion.
- 2.39:1 letterbox for cinematics. Subtitles always on. The player **watches** a cutscene —
  control is removed for the first play-through (pause only, no skip on first view).
- Camera language: static holds for dread, slow push-ins for reveal, handheld for panic,
  reframing through doorways/windows to compose shots.
- Lighting is authored: hard practical sources, deep shadows, practical flicker, volumetric
  shafts where they earn the shot. No flat "everything lit" look.
- Timeline-driven cutscenes with baked camera tracks; no raw engine slouch.

## 2. The mirror shows a second world

- The mirror is not a gimmick — it is a **second, parallel world** reflected into the real one.
  The reflection is a fully authored space: it can differ from reality (a closed door open in
  the reflection, a figure present only in the mirror, a different sky).
- The reflection puzzle is the signature: an object exists **only in the reflection** (no real
  collider, invisible to the naked eye). Solving it requires aligning the reflected world to a
  target.
- Reflections are planar (RenderTexture-based), authored per-mirror, and readable at a glance:
  the player must see the *difference* between world and reflection instantly.
- The "second world" escalates through the game: early mirrors show small discrepancies; later
  mirrors open into wholly different spaces (the Reflection Shrine, ending C).

## 3. Brutal authored scares

- **Authored, never random.** Every scare is written, placed, timed, and tested. No screamer
  images, no jump-scare roulette, no RNG scare spawns. The director knows exactly when and why a
  scare fires.
- Brutal means earned: build tension (silence, sound design, a held shot), then pay it off with
  a clear, designed image. The player should feel the scare was *crafted for them*, not that a
  system randomly fired.
- Scare types are authored per location: presence-reveal (a figure that should not be there),
  spatial violation (the world shifts when unwatched), auditory dread (a sound with no source),
  and the KAGE reveal (imitation → reveal, the emotional climax of an encounter).
- No cheap imagery. Horror comes from atmosphere, implication, and the wrongness of the reflected
  world — not gore for shock.

## 4. Extreme intensity

- The game is **intense by design**: relentless atmosphere, a tightening clock, scarcity of
  safety, and KAGE always closing in. Comfort is not the goal; a controlled, mastered dread is.
- Difficulty/intensity is a tuned axis, not a single switch: NOWHERE default is high-intensity;
  the hardcore layer adds death-clock, town memory, scarcity, and hardened puzzles. Fairness
  laws never bend (escape route always exists, autosave intact, scare-gap intact).
- Audio intensity: score + soundscape are authored to escalate. Silence is used as a weapon —
  the absence of sound is part of the terror.
- The 10-minute scare-gap law and fairness rules hold even at extreme intensity.

## How this bar is applied

- **Cinematics:** `kage-cinematic-pipeline` — multi-shot, letterboxed, Timeline-driven, authored
  camera language.
- **Mirror / second world:** `kage-pbr-material-pipeline` + `shader-programming` +
  `puzzle` — planar reflections, authored discrepancy, reflection-only objects.
- **Horror:** `kage-horror-narrative` + `game-ai` + `audio-design` — authored scares, director
  control, sound-driven dread.
- **Intensity:** `kage-gameplay-qa` + `performance-optimization` — tuned difficulty, fairness
  laws, performance budgets so the intensity holds on Android.

**Status vocabulary reminder:** a feature that meets this bar but is not yet compiled is
IMPLEMENTED NOT VERIFIED, not DONE AND VERIFIED. Only a verified artifact (sha256 + run id) is
DONE AND VERIFIED.
