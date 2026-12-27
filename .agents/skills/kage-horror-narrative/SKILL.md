---
name: kage-horror-narrative
description: >
  KAGE-specific narrative playbook: psychological-horror pacing, clue placement, character arcs,
  the three endings (Dawn / Empty Village / Last Reflection) and continuity checking of the
  screenplay in Master Brief §5-§6. Use when writing or editing KAGE dialogue, recordings,
  letters, memory fragments, chapter beats, ending gates or subtitle text. Not for generic
  dialogue engine wiring (`dialogue-systems`) or save data (`save-systems`).
---

# KAGE horror narrative

## Rules this project commits to
1. **Dread before shock.** Fear comes from anticipation, reflection and being observed. No jump
   scare may be the only content of an encounter; every scare needs a story reason.
2. **No voice performance.** Dialogue is authored as text (see `kage-voice-localization`).
   Write lines that survive being *read*, not heard.
3. **Every clue has a job.** A clue must (a) name a character, (b) explain the village, or
   (c) gate an ending. Delete decoration that does none of the three.
4. **Fair endings.** Ending A/B/C are decided by recovered evidence + the final choice, and the
   player must be told, in-fiction, which evidence still matters before the point of no return.

## Evidence model (source of truth)
`Assets/Scripts/Narrative/` — `MemoryFragment` ScriptableObjects, ids `MEM_001`... Each carries:
`id, title, chapter, locationId, transcript, audioClipId, isEndingCritical, weight`.
`EndingRules` evaluates: `truthScore = critical found / critical total`, plus `finalChoice`
(`Confront | Preserve | Escape`). A = truthScore == 1 and Confront; B = Escape with
truthScore < 0.6; C = Preserve. Anything else falls forward to B with a nudge line, never a dead end.

## Procedure
1. Read the current beat sheet (`docs/NARRATIVE_BEATS.md`) and the required chapter duration
   from Brief §4 before writing.
2. Write lines in pairs: what the player reads, and what the sound does under it.
3. Give every hostile imitation a tell the player can learn: wrong name, wrong tense, an
   answer that arrives before the question, or text with no speaker.
4. Register every new fragment, recording or photo in the beats doc **and** in the fragment table.
5. Run the continuity pass: character ages, 1989/1997/2004 dates, who knows what when.

## Validation
- Every ending-critical fragment is reachable in a single playthrough without backtracking past
  a point of no return.
- No line says out loud what the environment already shows.
- `kage-gameplay-qa` route tests: A, B, C each reachable and asserted by test.

## References
Master Brief §3-§6; `docs/NARRATIVE_BEATS.md`; `Assets/Scripts/Narrative/EndingRules.cs`.
