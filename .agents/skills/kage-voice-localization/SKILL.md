---
name: kage-voice-localization
description: >
  KAGE dialogue delivery without voice acting: subtitle timing, speaker tags, text distortion
  for KAGE imitation, English subtitles plus a Japanese string table, and the structure that
  would accept real VO later. Use for every line the player reads. Not for branching logic
  (`dialogue-systems`) or narrative content (`kage-horror-narrative`).
---

# KAGE voice & localization

## Project decision (recorded)
There is **no voice acting** in KAGE. The user chose text-only delivery: the player reads what
is said. All dialogue is therefore authored for the eye, and the sound design carries emotion.

## Delivery rules
- Max 2 lines x 42 characters per beat, 3.5 s minimum display, +0.35 s per extra line.
- Speaker name in small caps above the line: REN, HANA, SACHIKO, HANA (RECORDING), UNKNOWN.
- Recordings get a timecode prefix and `[ ]` framing: `[00:14] HANA: Ren... are you listening?`
- **KAGE imitation tells** (never random): wrong name, past tense where present is expected, an
  answer before the question, a line with no speaker tag, or the same line twice with one word
  changed. Each imitation must be replayable from the recorder to be fair.
- Japanese text column exists from day one for flavour signage; dialogue itself is English-first.

## Data shape
`DialogueLine { id, speaker, textEn, textJp, seconds, isImitation, distortion, audioId? }`
ids are stable `CH1_HOUSE_DOOR_02`; never renumber, never reuse. `audioId` stays null until a
licensed performance exists — the schema already supports VO without a rewrite.

## Validation
- Subtitle reader speed test: 17 characters/second ceiling; script asserts every line's
  `seconds` against its length.
- Safe area: subtitles above the bottom 12% (Android gesture bar) and below the top 8%.
- No line length over 84 characters; accessibility size scaler tested at 130%.
