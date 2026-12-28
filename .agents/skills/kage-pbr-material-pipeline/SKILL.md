---
name: kage-pbr-material-pipeline
description: >
  KAGE material contract: which maps exist, channel packing, sRGB flags, tiling, wet/dry
  variants, resolution tiers (PC 2K / Android 1K-512) and compression (ASTC 6x6 mobile).
  Use when creating, importing or fixing any material or texture for KAGE. Not for lighting
  (`kage-urp-rendering`) or licence records (`kage-asset-license-auditor`).
---

# KAGE PBR material pipeline

## Map contract (URP Lit)
| Map | Suffix | Colour space | Channel use |
|---|---|---|---|
| Base colour | `_BaseColor` | sRGB | RGB |
| Normal | `_Normal` | Linear | DirectX-style, OpenGL flip done on import if needed |
| Metallic/Smoothness | `_MaskMap` | Linear | R=metallic, G=AO, B=detail, A=smoothness |
| Height (optional) | `_Height` | Linear | R |

Every material is authored once as a **Material Family** ScriptableObject with a `wetness`
float 0-1 that drives roughness offset, base-colour darkening (~0.78x) and smoothness boost.
Never duplicate textures to make a wet copy.

## Tiers
- PC: 2048 base, 1024 normal, CRUNCH-less, BC7/BC5.
- Android: 1024 base, 512 normal, ASTC 6x6, no height map, mask channel unused bits dropped.
- Ground vs hero prop vs background prop tier is set by import preset, not by hand.

## Tiling / detail
Tile scale 1 texture unit = 2 m for ground, 1 m for wall, 0.5 m for props. Detail normal at
8x tiling on top so 2K never looks like wallpaper. Triplanar only for terrain/organic.

## Procedure
1. Generate or fetch maps from a verified source, record licence, then validate:
   normal map must be mostly flat blue (mean B > 0.8, |mean R| and |mean G| within 0.05 of 0.5),
   seamless edges (left column vs right column mean delta < 2% of range).
2. Create the family asset, assign maps, set tiers, then the material variant for the mesh.
3. Add to `Assets/Materials/_FAMILIES.md` with tile scale and wetness range.
4. Check in a preview: 3 m ground patch, 2 m wall panel, both lit by the KAGE key light.

## Validation
- No magenta in a rendered preview; no texture with sRGB enabled on data maps.
- Mobile build report: no texture above 1024 on Android, total texture memory within budget.
- `tools/kage_assets` material verifier passes for every generated family.
