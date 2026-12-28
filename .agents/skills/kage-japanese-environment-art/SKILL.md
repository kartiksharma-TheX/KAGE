---
name: kage-japanese-environment-art
description: >
  Builds believable rural Japanese environment art for KAGE (Tsukimori 2004): modular timber
  kits, tatami, shoji, engawa, genkan, kerb/paving modules, vending machines, utility poles,
  signage rules and cultural accuracy review. Use when blocking or detailing the five KAGE
  locations. Not for material channel authoring (`kage-pbr-material-pipeline`) or lighting
  (`kage-urp-rendering`).
---

# KAGE Japanese environment art

## Scale law (enforce in every kit)
| Element | Metric | Note |
|---|---|---|
| Tatami | 1.82 x 0.91 m, 55 mm thick | room counts in tatami matter (4.5, 6, 8 jō) |
| Shoji height | 1.80 m to lintel | 2 panels per bay typical |
| Genkan step | 0.15-0.20 m rise | shoe removal plane must be readable |
| Engawa deck | 0.30-0.45 m above ground | edge beam visible from outside |
| Corridor | 0.90-1.20 m | school corridor 2.0-2.4 m |
| Ceiling (house) | 2.40 m | never hero-scale 3 m rooms |
| Utility pole | 8-11 m, ~30 m spacing | wires sag, attach above 6 m |

## Kit modules to author first (Yokohama-of-the-mountains, 1970s-1990s rural)
Post-and-beam timber walls, plaster over lath, corrugated metal sheet, kawara-look roof strips,
sliding aluminium sash windows (late Showa), shoji, fusuma, ranma transom, concrete block wall,
asphalt patch, gutter grate, rice-crate stack, kerosene tank, bicycle, kei-truck, vending machine,
utility pole + transformer, paper ofuda, hand-painted shop sign.

## Accuracy rules (avoid "Japan-themed decoration")
- Signage: vertical mono for shopfronts, horizontal for schools; use plausible place/name words,
  never random kanji strings or real trademarks.
- 2004 anachronism check: no smartphones, no LED signage, no modern EV cars. Flip phones,
  CRT TVs, cassette players, fax machines are correct.
- Weathering comes from the climate: heavy snow load and humidity. Wood silvering, moss on the
  north face, rust streaks under fixings, tide-line staining at wall bases.
- Absence must read: mail in the genkan, a kettle still on the stove, shoes lined up.

## Procedure
1. Block with 1 m grid + 0.15 m wall thickness. Prove walkable flow before adding props.
2. Author kit pieces at real dimensions, pivot at floor contact point, +Z forward.
3. Prop families share materials; never a unique material per prop.
4. Colliders: box colliders on kit, mesh collider only on hero props; layer `Environment`.
5. Register the kit in `Assets/Environments/_KITS.md` with dimensions and slot names.

## Validation
- Player-height 1.75 m eye line clears every lintel; no crouch-crawl in main routes.
- Walk test: no gap wider than 0.4 m between modular wall pieces.
- Kit piece count per location below 120 unique meshes; instancing on repeats.
