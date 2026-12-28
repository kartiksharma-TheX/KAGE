# KAGE — Story Script (Tsukimori)

**Tone:** Grounded Japanese psychological horror (*P.T.*, *Visage*, *Chilla's Art*). No voice acting — all story is delivered through diegetic tape transcripts, environmental signage, subtitles, and silence.

**Protagonist:** Ren (carrying a handheld Memory Recorder & flashlight).  
**Entity:** KAGE — an observation→imitation reflection that begins by copying Ren's movement and ends by replacing what the mirror remembers.

---

## Act 1 — Tsukimori Street (`Tsukimori_Street.unity`)
- **Opening Dolly (5.5s):** Camera glides down wet asphalt toward the Torii gate and Mirror Shrine in steady rain.
- **Objective:** `slice_find_shrine` — *Find the lantern-lit shrine at the end of Tsukimori Street.*
- **Tape Note 01 (Subtitles):**
  > *"Tsukimori stopped answering the morning train three weeks ago. The lanterns still turn on at dusk."*
- **Distant Bell Beat (d < 16m):** `sfx_bell_distant.wav` rings once. Fog tightens.
- **Mirror Scare Beat (`E` or d < 3.2m):** Lanterns black out for `1.8s`, `sfx_kage_swell.wav` hits, camera micro-shakes.
  > *"It isn't copying you anymore."*
- **Objective:** `slice_escape_street` → Return to the street checkpoint and press **`E`** to enter the School (`chapter_street_complete`).

## Act 2 — Tsukimori School (`School.unity`)
- **Atmosphere:** Low fluorescent hum (`amb_electrical_hum.ogg`), cool concrete corridor, heavy stillness.
- **Environmental Clue:** Attendance register left open on the corridor floor — every student's name is written twice, the second copy slightly crooked.
- **Tape Note 02:**
  > *"We put black paper over the hallway glass. In the morning the tape was still intact, but the paper was wet from the inside."*
- **Transition:** Portal at the far end leads to `Mori_Residence` (`chapter_school_complete`).

## Act 3 — Mori Residence (`Mori_Residence.unity`)
- **Atmosphere:** Warm dying lantern over tatami, steady rain drizzle outside.
- **Environmental Clue:** Old family photograph in the hallway — one figure is standing too close to the shoji screen, head tilted at an impossible angle.
- **Tape Note 03:**
  > *"If you look away before it finishes blinking, it remembers where you were standing."*
- **Flag Set:** `memories_complete = true` upon entering the exit portal to `Silent_Forest`.

## Act 4 — Silent Forest (`Silent_Forest.unity`)
- **Atmosphere:** Moonlight through dense blue-black fog, `amb_forest_night.ogg`, `amb_wind_low.ogg`, `RainVfx`.
- **Pacing:** Quiet stretch with long sightlines. KAGE's presence is felt through tightening fog and footsteps just off the path.
- **Transition:** Shrine approach portal leads to `Reflection_Shrine` (`chapter_forest_complete`).

## Act 5 — Reflection Shrine (`Reflection_Shrine.unity`)
- **Atmosphere:** Cedar sanctuary, single cold blue shrine glow, ornate antique mirror, `muz_drone_dread.ogg`.
- **Final Choice (`ShrineEndingController` + `EndingSystem`):**
  - **Ending A — Dawn** (`memories_complete` + `mirror_aligned` + `shrine_escaped`):  
    > *"The rain stops before the first bus arrives. For the first time, the mirror shows only an empty street."*
  - **Ending B — Empty Village** (`shrine_escaped` without full resolution):  
    > *"You make it back to the road. Every lantern in Tsukimori is still lit, and nobody is waiting on the other side."*
  - **Ending C — Last Reflection** (`kage_confronted` inside the shrine):  
    > *"You step close enough to see your own eyes blink a second too late."*
- **Ending Screen (`EndingScreen.cs`):** Fade to black with ending title and `Press R to return to Tsukimori`.
