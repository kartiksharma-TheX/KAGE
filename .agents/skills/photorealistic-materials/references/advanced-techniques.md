# Advanced techniques

## Imperfection as layers, in physical order

Manufacturing (grain, parting lines, brush marks), then handling (fingerprints, smears), then environment (dust, scratches, wear at edges). Each layer changes one or two channels:

| Layer | Roughness | Normal | Base colour |
|---|---|---|---|
| Moulding or blast grain | none | bump, 0.005 to 0.05 mm | none |
| Finger oil on gloss | +0.05 to +0.15 | none | none |
| Finger oil on matte | -0.05 to -0.15 | none | very slightly darker |
| Hairline scratches | +0.2 in the line | tiny groove | none |
| Dust | +0.3 where present | none | lighter, dielectric |
| Edge wear on paint | new material | step | substrate colour, metallic 1 if bare metal |

Use `Texture Coordinate: Object` so sizes are metres once scale is applied. One noise octave at a single size looks synthetic; combine a mask at one scale with detail five to ten times finer. The presets keep `smudge_m`, `grain_m` and `streak_m` in metres so a material moves between a 3 cm button and a 30 cm panel unchanged.

At 4K a feature smaller than about two pixels turns into noise or vanishes. For a part 500 px tall and 10 cm high, one pixel is 0.2 mm, so 0.3 mm brush lines are at the limit: widen them or accept that only their effect on the highlight survives.

### Fingerprints for a macro shot

The presets' smudges are soft blotches: right at arm's length, wrong once ridges should resolve. For macro, make a mask image (see `procedural-texture-generation`) and mix it into Roughness:

1. Ovals about 12 by 18 mm, ridges about 0.5 mm apart (a working figure, not a sourced one), broken by dry patches and slid at one end.
2. Place three to six where a hand would hold or press the object, at different angles and strengths. Even coverage reads as a pattern.
3. Drive roughness only: +0.08 to +0.15 on gloss, -0.05 to -0.1 on matte. No bump and no base colour.
4. Ridges need at least 4 pixels per period, so 0.12 mm per pixel or finer. Below that, use the smudge without ridges.
5. Light it with a card whose edge crosses the print; in the middle of a softbox or in the dark it cannot be seen.

## Edge tint and F82

Real aluminium dips slightly in reflectance near grazing angles and other metals shift hue there. Blender exposes this as Specular Tint on metals. It is subtle; use measured values, and expect glTF to drop it.

## Glass colour that follows thickness

Base Color tints every part of the object equally, so a thin lip is as green as a thick base. Volume absorption deepens colour with path length. Author intent as "white light becomes colour C after distance d" and convert:

```python
colour, density = absorption_for_blender(C, d)   # scripts/materials_core.py
```

Blender transmits exp(-(1 - colour) x density x length); glTF and Three.js transmit C^(length / d). For faint tints (C above 0.9) the two nearly agree, which is why copying the number often goes unnoticed until a saturated glass arrives.

## Screens that keep their colours

Three options, best first:

1. Render the beauty under the chosen view transform with the screen's emission off (reflections only), render the UI as its own pass, and composite: display-space UI plus the reflection pass added in linear light.
2. Render the whole frame under Standard and control highlights with lighting.
3. Keep AgX or Neutral and accept the shift, having told the client. Do not push emission strength above 1 to recover white: the blues clip first and the brand colour moves in hue.

## Anisotropy that holds up

- Blender's radial tangent about Z is circumferential. With Anisotropic Rotation 0 the highlight stretches around the axis; 0.25 turns it along the axis, which is what circumferential grooves produce.
- Convert strength and roughness together for glTF (`interchange.md`); the same 0.8 means a different highlight there.
- glTF and Three.js have no radial generator: direction comes from UV tangents plus `anisotropyRotation` in radians (Blender rotation x 2 pi). Unwrap turned parts so U runs around the axis; the two engines then agree.
- Disc faces need radial or concentric UVs; a planar unwrap gives straight brushing, which is a different part.

## Matching two renderers

Compare under the same radiance. Bake the Blender rig as an equirectangular panorama from the product's position, use emissive cards rather than lamps for softboxes so they appear in it, and load it as the Three.js environment with the same tone mapper (`NeutralToneMapping` for Khronos PBR Neutral). What still differs: contact shadows and interreflection (absent without extra passes), refraction through transmissive objects (screen-space in Three.js), and procedural wear. Judge materials on highlights and colour, not shadows.

## Variation across instances

Ten identical buttons with identical smudges reveal the trick. Offset the noise by the Object Info node's Random output, or vary roughness by 0.02 and base colour luminance by 3 percent per instance.
