# Workflows

## 1. A material from a description or photo

1. Name substrate, finish, coating, handling. "Black phone frame" might be bead-blasted aluminium with black anodise and finger oil, or glass-filled nylon; they need different materials.
2. Decide metallic from the outermost optically thick layer. Paint over steel: 0. Dyed oxide over aluminium: 1.
3. Base colour from a table or a cross-polarised photo. A normal photo includes reflection and lighting, so sampled pixels run too light on glossy things and too dark in shade.
4. Roughness from the highlight: put the reference's kind of light on a ball and match the highlight's edge softness, not its brightness.
5. Then layers, then imperfection.
6. Validate, render the ball, compare side by side at the same framing.

## 2. Recipes

Values are in `templates/materials.json`; this is how to judge them.

**Anodised aluminium.** Roughness 0.3 to 0.45 for bead blast. Grain at 1 mm with about 0.012 mm bump. If it looks like car paint, roughness is too low; like plastic, the colour is too light and the light too flat. Sharp machined chamfers are a second material at roughness 0.08 with the same base colour.

**Brushed or lathe-turned steel.** Anisotropy 0.8, a tangent that follows the grooves' frame (`Tangent` node, Radial about the turning axis, or UV), rotation chosen so the highlight runs across the grooves. Add roughness streaks aligned with the grooves. Check by orbiting the light: the highlight must stay elongated across the lines.

**Clear glass.** Solid, closed, outward normals, real thickness. Roughness 0, IOR 1.52, transmission 1, base white. Edge tint through absorption: pick the colour you want after 10 cm, convert, set density. Give it something with contrast to refract; glass over a plain sweep is invisible.

**Frosted glass.** Same with roughness 0.3 to 0.5. For etching on one face only, make the mesh's two faces separate material slots.

**Glossy plastic.** IOR 1.49 to 1.585, roughness 0.05 to 0.2, smudges +0.1. Moulded parts have a parting line and slight flow marks; a perfect sphere of colour reads as a billiard ball.

**Soft-touch.** Roughness 0.55 to 0.65, a little sheen, fine grain. Handling polishes it, so smudge roughness is negative.

**Rubber.** Base 0.02 to 0.05, roughness 0.65 to 0.9, coarser grain. It needs a rim light to have a shape at all.

**Display glass.** One surface: near-black base, roughness 0.03, emission from the UI image in sRGB at strength 1. Smudges in roughness are what make it read as glass. Do not stack a transmissive sheet over an emissive plane unless the parallax gap is visible; it costs noise and tints the UI.

### Writing a preset file

Copy the shape of `templates/materials.json`: `{"schema": 1, "materials": {"name": {...}}}`. Use the Blender material name as the key, because the GLB patch and validator match on it.

| Key | Meaning |
|---|---|
| `label` | text for the ball sheet (required by `render_material_balls.py`) |
| `class` | `metal`, `tinted_metal`, `dielectric`, `glass`, `screen` or `emissive`; decides which limits apply |
| `principled` | socket name to value; colours are three linear numbers (`hex_to_linear()` in `materials_core.py` converts a swatch) |
| `attenuation` | `color` left after `distance_m`; use the distance at which you can judge the colour, often the wall seen edge-on |
| `thickness_m` | depth of this object for glTF: 0.003 for a 3 mm bottle wall, the full depth for a solid block. Without it the attenuation is lost |
| `tangent` | `radial_z` for parts turned about their Z axis; omit to use UVs |
| `wear` | `smudge_m` with `smudge_roughness`; `grain_m` with `grain_bump_m`; `streak_m` with `streak_stretch` and `streak_roughness` |

A hollow vessel needs an inner surface with its normals facing the air inside, or it renders as a solid lump of tinted glass. The ball sheet is a solid 10 cm sphere: a tint authored for a thin wall looks almost black there, so judge it on the real geometry.

## 3. A supplied texture set

1. `python scripts/texture_sets.py folder` to confirm every file has a role.
2. `python scripts/check_textures.py folder`. Fix at source: grey metallic, albedo out of range, flat roughness, flipped normals.
3. Load with `load_texture_set.py`. For an ORM-packed set the channels are R occlusion, G roughness, B metallic.
4. Gloss maps are inverted by the loader. Height is bump only when `--bump-distance` gives a physical depth; do not double a normal map that already contains it.
5. Verify texel density: a 2K map on a 20 cm face is 10 texels per mm, enough for a close-up; the same map on a 2 m wall is 1 per mm.

## 4. Look development

1. Fix the rig: large soft key, narrow strip, gradient world, contrasting floor. Do not change it between materials.
2. Fix the view transform and exposure. Khronos PBR Neutral keeps base colours between 0.08 and 0.8 nearly as authored; AgX compresses and desaturates highlights more, which flatters footage but misleads when matching a colour chip.
3. `render_material_balls.py`, then `contact_sheet.py`.
4. Review with labels covered. Then drop the winners onto the real geometry: curvature changes how roughness reads.
5. Only then light the shot. If a material needs changing to suit one shot, make a shot-specific copy and say so.

## 5. Delivering to the web

1. List what will be lost: `materials_core.gltf_losses(material)`.
2. Bake wear to textures if it matters, otherwise export without it (`build_materials.py --export-glb` does this).
3. Triangulate, apply modifiers, export with tangents.
4. `patch_gltf.py`, then `validate_materials.py asset.glb --target realtime`.
5. Render in the target with an environment baked from the Blender rig (`examples/advanced/`), compare, and adjust the environment before adjusting materials.
