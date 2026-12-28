---
name: kage-procedural-audio
description: >
  Generates KAGE's original score, ambience beds and sound events with numpy/scipy so the game
  owns its audio outright: rain layers, wind, room tone, tape hiss, radio interference, bells,
  wooden creaks, footsteps per surface and low drones. Use when a sound or music cue is needed
  and no licensed recording exists. Not for Unity mixer wiring (`audio-design`).
---

# KAGE procedural audio

## House sound (write to this, not to a named soundtrack)
- **Score**: sustained low strings/drone (D and A), sparse felt-piano single notes, bowed metal
  harmonics, distant shrine bell. 60-70 BPM implied, no drums, no melody that resolves.
- **Ambience**: rain = filtered noise bed + droplet transients; wind = band-passed noise with
  slow LFO; room tone = very low PWM hum + faint 50 Hz electrical; forest = air + sparse
  insect clicks + branch creaks.
- **KAGE identity**: a rising reversed-bell swell, a 31 Hz sub pulse, and a "breath" band.
  It never plays as a sting without a story reason.
- **Tape**: wow/flutter (0.5-2 Hz pitch drift), hiss floor at -38 dB, dropouts.

## Technical contract
44.1 kHz, 16-bit, mono for point sources, stereo for beds. OGG Vorbis q4 for PC beds,
q2 for Android; short SFX as WAV 16-bit when under 100 KB. Loudness: beds -23 LUFS,
stings peak -6 dBFS, never clip. Every loop must be seam-tested (last 20 ms crossfades to
first 20 ms; assert no step discontinuity above 0.02 full scale).

## Procedure
1. Pick the cue from `docs/AUDIO_CUES.md` (id, purpose, length, loop or one-shot).
2. Generate deterministically (`--seed`), never by hand-tweaking a binary.
3. Run `tools/kage_assets/procgen/audio.py --cue <id>`; it writes the file and the manifest row.
4. Verify: duration, peak, LUFS estimate, loop seam test, spectral sanity (no DC, no clipping).
5. Only then add the AudioClip to the mixer bus: `Music`, `Ambience`, `SFX`, `Voice` (spare).

## Validation
`python3 tools/kage_assets/verify.py --audio` prints per-file metrics and fails on clipping,
DC offset > 0.01, or a bad loop seam.
