---
name: kage-cinematic-pipeline
description: >
  KAGE cinematics: Timeline structure, camera cuts, subtitle sync, audio sync, skip rules,
  save-state safety during cinematics and the opening cassette sequence. Use for any scripted
  scene. Not for the text itself (`kage-horror-narrative`).
---

# KAGE cinematic pipeline

## Structure
One `PlayableDirector` per sequence asset in `Assets/Cinematics/`, named
`CH<chapter>_<beat>.playable`. Tracks: Camera (Cinemachine shot), Animation, Audio, Signal
(receives gameplay events), Subtitle (custom track bound to `SubtitlePlayer`).

## Rules
- Every cinematic is **skippable after first view** and recorded as viewed in save data.
- A cinematic never owns gameplay state: it emits Signals (`OnBeatRevealed`, `OnCinematicEnd`)
  that gameplay scripts consume. This keeps saves valid if a cinematic is skipped.
- Subtitles are authored on the Subtitle track with explicit durations matching
  `kage-voice-localization` speed law; no auto-fit.
- The game saves a checkpoint *before* the cinematic starts and not during it.
- Letterboxing is UI, never camera crop, so aspect ratios stay correct on Android.

## Opening sequence (Brief §5, verbatim beats)
Black + tape audio -> cassette lines as `[00:14] HANA:` subtitles with hiss -> cut to car in rain
-> Ren line -> radio swells and speaks "Welcome home, Ren." -> headlights reveal
`TSUKIMORI — POPULATION: 0` -> player control granted. KAGE is never shown.

## Validation
Frame-accurate audio/subtitle sync check at 3 points per sequence; skip and resume tested;
Android playback at 0.75 render scale tested; no allocation spike over 4 MB during a cut.
