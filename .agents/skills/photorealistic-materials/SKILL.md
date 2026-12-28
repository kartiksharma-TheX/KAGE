---
name: photorealistic-materials
description: "Authors physically based materials in Blender Principled BSDF, glTF and Three.js MeshPhysicalMaterial: metal, anodised, brushed, glass, plastic, rubber, screens, texture sets and colour spaces. Use when a render looks like CG plastic, metal or glass looks wrong, a glTF export changes the look, or PBR values need checking. Not for generating maps (procedural-texture-generation), reflections (realistic-reflections) or lights (cinematic-lighting)."
license: MIT
compatibility: "Guidance needs nothing. Scripts need Python 3.10+; Blender 5.3 for the Blender tools; numpy and Pillow for texture checks and sheets; Node.js, three and Chrome for the Three.js render (tested on Node 26)."
metadata:
  author: cbevss
  version: "1.0.0"
  collection: cinematic-production-skills
  category: materials
---

# Photorealistic materials

Build materials that survive a close-up and survive delivery: values a physicist would accept, imperfections at real-world size, and the same look after export. A material is three separate claims: what the surface is made of (metal or not, IOR, colour), what its finish is (roughness, anisotropy, coat), and what has happened to it (smudges, grain, wear). Get them right in that order, and never fix a wrong one by bending another.

## Settle first

Inspect before asking: the renderer (Cycles, EEVEE, Three.js, a game engine), the delivery route (still, video, GLB on the web), existing texture sets and their file names, object scale (apply it; wear sizes are metres), and the view transform. Then ask only what is still open:

1. What is the object really made of and finished with? A photo or a named process (bead-blasted then anodised, injection-moulded with soft-touch paint) beats an adjective.
2. How close does the camera get, and how big is the part in frame?
3. Does it have to match across Blender and the web? If so, author only what glTF can carry, or plan baking.
4. Is there a screen or a brand colour that must reproduce exactly?

## Choose the approach

| Need | Use | Avoid |
|---|---|---|
| Uniform manufactured part | Factors from `templates/materials.json` plus small procedural wear | A 4K texture set for one flat colour |
| Paint chips, printing, mixed metal and paint | Texture set with a mask in the metallic map | Metallic 0.5 |
| Anodised or dyed aluminium | Metallic 1, dye in Base Color, roughness from the blast finish | A coloured dielectric with high specular |
| Black anodise | Metallic 1, base about 0.02, plus a coat for the oxide surface | Base colour 0.0 |
| Lathe-turned or brushed metal | Anisotropic with a real tangent, grooves matched to it | Painting streaks into base colour |
| Solid glass | Transmission 1, solid closed mesh, Volume Absorption for tint | A single plane, Alpha below 1 |
| Window pane, film, bubble | Thin-walled (Blender 5.3 Thin Wall; glTF thickness 0) | Two coincident solid faces |
| Phone or monitor screen | Near-black glossy dielectric plus emission | Glass transmission over an emissive plane |
| Web delivery | Build without wear, export, run `patch_gltf.py`, look at it in the target | Trusting the exporter |

## Workflow

1. **Identify each surface**: substrate, finish, coating, handling. Exit: one line per material naming all four.
2. **Set class and physics**: metallic 0 or 1; base colour or metal reflectance in range; IOR from a table. Exit: `python "${CLAUDE_SKILL_DIR}/scripts/validate_materials.py" file.json` reports 0 errors.
3. **Set the finish**: roughness first, then anisotropy, coat, sheen, transmission. Judge under a large soft source and a small hard edge, never a flat ambient. Exit: the highlight's size and edge match the reference.
4. **Wire textures**: sRGB for colour and emission, Non-Color for everything else; normal convention stated. Exit: `check_textures.py` clean; loader report shows the colour space of each map.
5. **Add imperfection at real scale**: smudges 10 to 30 mm, brush lines 0.3 to 1 mm, moulding grain 0.5 to 2 mm. Roughness varies, colour barely does. Exit: visible at hero distance only as a change in the highlight, not as a pattern.
6. **Look-dev sheet**: render every material under one rig. Exit: each material is identifiable with its label hidden.
7. **Deliver**: export, patch, re-validate the GLB, render in the target engine. Exit: `validate_materials.py asset.glb` shows no `default-roughness` warning and the target render matches.

## Numbers to start from

| Surface | Base colour (linear) | Roughness | IOR | Notes |
|---|---|---|---|---|
| Aluminium, polished | 0.916, 0.923, 0.924 | 0.05 to 0.15 | metal | Edge tint 0.91, 0.94, 0.96 |
| Stainless steel | 0.67, 0.64, 0.60 | 0.2 to 0.4 | metal | Anisotropy 0.5 to 0.8 when brushed |
| Anodised, coloured | dye colour | 0.3 to 0.45 | metal | Blasted finish |
| Soda-lime glass | 1, 1, 1 | 0 | 1.52 | Tint by absorption |
| Frosted glass | 1, 1, 1 | 0.3 to 0.5 | 1.52 | Both faces roughen in one BSDF |
| Acrylic / polycarbonate | pigment | 0.05 to 0.2 gloss | 1.49 / 1.585 | |
| Soft-touch paint | pigment | 0.5 to 0.65 | 1.5 | Sheen 0.15 to 0.3 |
| Black rubber | 0.02 to 0.05 | 0.65 to 0.9 | 1.5 | |
| Cover glass, screen off | 0.002 to 0.006 | 0.02 to 0.05 | 1.5 | Smudges carry the realism |

Dielectric base colour belongs between sRGB 50 and 240 (charcoal-like things may go to 30). Bare metal reflectance belongs above sRGB 170 to 180.

## Rules and reasons

- **Metallic is binary.** Intermediate values describe no real surface; use a mask to blend two real ones.
- **IOR sets dielectric reflectance, not a "specular" slider.** F0 = ((n-1)/(n+1))^2: 0.04 at 1.5. Leave Specular IOR Level at 0.5 except for AR coatings or cavity masks.
- **Never paint lighting into base colour.** A path tracer makes its own shadows and occlusion; keep AO for glTF's occlusion slot.
- **Transmission tint is Base Color applied once over the whole pass** (measured: base 0.5 transmits 0.5 through both faces). Thickness-dependent colour needs volume absorption.
- **Blender's absorption colour is not glTF's attenuation colour.** Blender absorbs (1 - colour) x density; glTF gives the colour left after a distance. Convert with `absorption_for_blender()`; copying turns a 0.2 channel into 0.45.
- **Anisotropy stretches the highlight along the tangent** (measured). Highlights run across the grooves, so for circumferential grooves with a radial tangent set Anisotropic Rotation 0.25.
- **Anisotropy, thin film, dispersion and diffuse roughness are Cycles only** according to the manual; do not rely on them in EEVEE.
- **Screens need the Standard view transform or compositing.** At emission 1, white renders as #C5C5C5 under AgX, #EFEFEF under Khronos PBR Neutral and #FFFFFF under Standard (measured).
- **Anisotropy is not the same number in glTF.** Cycles widens one axis and narrows the other; glTF only widens. Copying Blender's 0.8 makes the highlight three times too long in Three.js (measured); `gltf_anisotropy()` converts roughness and strength together, and the patch and mapping scripts use it.
- **Thickness belongs to the object, not the material.** glTF rasterisers cannot trace the path, so set `thickness_m` per part, starting from its real wall or body depth, or the tint and refraction are wrong.
- **A procedural node on Roughness exports as roughness 1.0.** The exporter cannot write it, and 1.0 is the default.
- **glTF normals are OpenGL only.** Blender's DirectX switch does not survive export; flip the green channel first.
- **The exporter also drops or distorts** IOR (unless transmission or specular is present), sheen weight, coat IOR and tint, and absorption colour, and copies anisotropy unconverted. Run `patch_gltf.py`, or bake.
- **Triangulate n-gons before exporting anisotropic or normal-mapped parts**; otherwise no tangents are written.

## Failure, cause, fix

| Failure | Cause | Fix |
|---|---|---|
| Looks like CG plastic | One uniform roughness everywhere | Roughness variation 0.05 to 0.15 at real sizes |
| Metal looks grey and dead | Nothing bright to reflect, or base too dark | Softboxes (realistic-reflections); base to the metal table |
| Black object is a hole | Base colour near 0, no specular source | Base 0.02 or above; give it a large light to mirror |
| Glass looks like grey film | Alpha blending, or a plane with no thickness | Transmission on a closed mesh; bounces 12 or more |
| Glass renders black in places | Too few transmission bounces, or flipped normals | Raise bounces; recalculate normals |
| GLB is matte everywhere | Roughness was node-driven | Bake, or export without wear and patch |
| Bumps look inverted | DirectX normal read as OpenGL | Normal Map convention DIRECTX (5.x) |
| Data maps look washed or crushed | Roughness or normal tagged sRGB | Set Non-Color |
| Brand colour drifts on screen | AgX or tone mapping on emission | Standard view, or composite the screen |

## Acceptance criteria

- `validate_materials.py --strict` passes, or each warning has a written reason.
- Every data map is Non-Color; every colour map sRGB; `check_textures.py` has no errors.
- Metallic is 0 or 1 outside mask edges under 5 percent of pixels.
- At hero distance no tiling repeat or noise pattern can be pointed to.
- The exported GLB passes the validator, and a render in the target engine sits beside the Blender reference with no material that changes identity.
- A screen or brand colour measures within 2 of 255 per channel of its source where the brief demands exactness.

## Scripts

Paths are relative to this skill. `B` below stands for `blender -b -t 4 --python-exit-code 1 --python`.

| Script | Does | Command |
|---|---|---|
| `scripts/validate_materials.py` | Plausibility rules for presets or GLB | `python "${CLAUDE_SKILL_DIR}/scripts/validate_materials.py" asset.glb --target realtime` |
| `scripts/check_textures.py` | Pixel checks on a texture folder | `python "${CLAUDE_SKILL_DIR}/scripts/check_textures.py" textures/panel` |
| `scripts/texture_sets.py` | Map roles and colour spaces by file name | `python "${CLAUDE_SKILL_DIR}/scripts/texture_sets.py" textures/panel` |
| `scripts/build_materials.py` | Builds the presets; saves .blend or patched GLB | `B "${CLAUDE_SKILL_DIR}/scripts/build_materials.py" -- --blend out/materials.blend` |
| `scripts/load_texture_set.py` | Wires a texture set into Principled | `B "${CLAUDE_SKILL_DIR}/scripts/load_texture_set.py" -- --folder textures/panel --name panel --blend out/panel.blend` |
| `scripts/export_mappings.py` | Presets as glTF JSON, Three.js parameters or a table | `python "${CLAUDE_SKILL_DIR}/scripts/export_mappings.py" --format three` |
| `scripts/patch_gltf.py` | Restores factors the exporter loses | `python "${CLAUDE_SKILL_DIR}/scripts/patch_gltf.py" asset.glb --presets materials.json` |
| `scripts/render_material_balls.py` | One ball per material, same light | `B "${CLAUDE_SKILL_DIR}/scripts/render_material_balls.py" -- --out out/balls` |
| `scripts/contact_sheet.py` | Labelled sheet from those renders | `python "${CLAUDE_SKILL_DIR}/scripts/contact_sheet.py" out/balls --out out/sheet.jpg` |
| `scripts/measure_optics.py` | Re-measures the renderer behaviour claimed here | `B "${CLAUDE_SKILL_DIR}/scripts/measure_optics.py" -- --out out/optics.json` |

`scripts/materials_core.py` holds the colour maths and the glTF and Three.js mappings (`gltf_material`, `three_material`, `gltf_losses`); import it rather than retyping them.

## Read when

| File | Read it when |
|---|---|
| `references/fundamentals.md` | Choosing values: F0, IOR, albedo, metal reflectance, roughness, energy |
| `references/workflows.md` | Building a specific material, writing a preset file (key reference) or doing look development |
| `references/advanced-techniques.md` | Imperfection layers, anisotropy, glass tint, screens, matching engines |
| `references/interchange.md` | Exporting to glTF or writing Three.js materials |
| `references/compatibility.md` | Another Blender or three version, or EEVEE |
| `references/troubleshooting.md` | A render or export looks wrong |
| `references/quality-control.md` | Before signing off materials |
| `references/sources.md` | A claim needs its source |
| `templates/materials.json` | Starting values; copy and edit for a project |
| `templates/material-brief.md` | Collecting what a client or designer knows about the surfaces |
| `examples/basic/` | Checking and building from a preset file |
| `examples/intermediate/` | A texture set from check to render |
| `examples/advanced/` | A product close-up matched between Blender and Three.js |

## Related skills

- `realistic-reflections`: what appears in the surface (cards, flags, environments).
- `cinematic-lighting`: lighting the object.
- `procedural-texture-generation`: creating and baking maps.
- `shader-development`: custom shader code.
- `product-visualisation`: import, cameras, turntables, screen UI placement.

If a neighbour is not installed, say where the boundary lies and carry on with the basics: one large softbox and one strip light are enough to judge a material.
