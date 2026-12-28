---
name: kage-asset-scout
description: >
  Finds and screens candidate assets for KAGE from approved sources (Poly Haven, ambientCG,
  Pixabay, Mixkit, Freesound CC0 only, Kenney), compares them against the production need and
  rejects stylistically inconsistent or unlicensed items. Use when a location or prop needs
  real assets. Not for the licence record itself (`kage-asset-license-auditor`).
---

# KAGE asset scout

## Approved sources and what they are for
| Source | Use | Licence reality |
|---|---|---|
| Poly Haven | scanned PBR, HDRIs, models | CC0, still record page metadata |
| ambientCG | PBR families, weathering | CC0 1.0 |
| Mixkit SFX | rain, wind, doors, radio | their free-SFX terms, check page |
| Pixabay music | candidate beds | Content License, no standalone redistribution |
| Freesound | specific recordings | **CC0 uploads only** unless reviewed otherwise |
| Kenney | UI, prototyping, impacts | per-pack, many CC0, bundle may be paid |

## Screen order (stop at first reject)
1. Licence known and compatible with a commercial PC+Android release?
2. Does it match the need exactly (Japanese rural 2004, wet, worn), or "close enough Japan"?
3. Technical: format, resolution, poly count, UVs, pivot, scale, audio sample rate/bit depth.
4. Style consistency with the KAGE kit (see `kage-japanese-environment-art`).
5. Cost of integration vs authoring it ourselves.

## Environment reality (verified 2026-12-27)
In the current sandbox only `github.com`, `api.github.com`, `codeload.github.com`,
`registry.npmjs.org` and PyPI are reachable. Every approved library in the table above is
**blocked**. The one verified reachable CC0 audio source is the GitHub repo
`lavenderdotpet/CC0-Public-Domain-Sounds` (CC0-1.0) fetched through the GitHub API.
Therefore: prefer `kage-procedural-audio` and `kage-pbr-material-pipeline` generation, and treat
downloads as opportunistic. Never record an asset you did not actually verify.

## Output
A candidate table with source URL, licence verdict, technical verdict, style verdict and a
single recommendation, written into `docs/ASSET_SCOUT_<date>.md` before any download.
