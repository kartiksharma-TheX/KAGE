---
name: kage-character-production
description: >
  Character production for Ren, Hana, Sachiko and The Girl in the Glass: topology budget, rig
  and avatar setup, facial blendshapes, LOD chain, animation retargeting and the honesty rules
  about what is authored vs licensed. Use when building, rigging, animating or fixing any KAGE
  character. Not for environment kit (`kage-japanese-environment-art`).
---

# KAGE character production

## Cast and required rig features
| Character | Rig | Face | Notes |
|---|---|---|---|
| Ren (24) | humanoid + IK feet/hands | 12 blendshapes | first-person hands must match the body |
| Hana (19) | humanoid | 24 blendshapes | appears in memory states, graded differently |
| Sachiko (68) | humanoid, stooped idle | 20 blendshapes | aged silhouette, slower transitions |
| The Girl in the Glass | custom, non-humanoid ok | none | 6 fps stepped motion, silhouette-first |

## Budgets
PC: 45k tris hero / 18k secondary, 4 LODs (100/60/30/12%). Android: 20k hero, 3 LODs,
no cloth sim, hair as cards with 2 LODs. 4 skin weights max, 1 UV set + face UV island.

## Honesty rule (this project's hard line)
Procedurally generated or primitive-assembled characters are labelled **stylised production
assets**, never "photoreal" or "scanned". If a licensed base mesh is supplied by the user it is
recorded in the manifest with its licence. We do not claim sculpting, photogrammetry or facial
capture we did not perform.

## Procedure
1. Build or import the body, verify height (Ren 1.78 m), eye height 1.66 m, arm span match.
2. Rig with a clean humanoid avatar; test foot IK on a 15-degree slope and a 0.2 m step.
3. Blendshapes named exactly: `blink_L`, `blink_R`, `brow_raise`, `brow_furrow`, `mouth_A`,
   `mouth_E`, `mouth_I`, `mouth_O`, `mouth_U`, `smile`, `fear`, `grief`.
4. LOD chain + collider capsule, then set import presets per platform tier.
5. Anime the required set: idle, walk, run, crouch, inspect, open, recoil, kneel, look-up.

## Validation
In-engine review scene: animation contact sheet rendered at 4 angles, foot-slide measured,
facial test with all shapes at 100%, and an Android memory check on the character bundle.
