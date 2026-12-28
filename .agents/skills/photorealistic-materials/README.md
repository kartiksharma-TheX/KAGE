<p align="center">
  <img src="assets/banner.svg" alt="Photorealistic Materials: Physically based materials that hold up in a close-up" width="100%">
</p>

# Photorealistic Materials

> With this skill installed, Claude can author physically plausible materials in Blender, check their values and textures, and carry them through glTF into Three.js without them quietly changing.

[![Validate](https://github.com/cbevss/claude-photorealistic-materials/actions/workflows/validate.yml/badge.svg)](https://github.com/cbevss/claude-photorealistic-materials/actions/workflows/validate.yml)
[![Release](https://img.shields.io/github/v/release/cbevss/claude-photorealistic-materials?sort=semver)](https://github.com/cbevss/claude-photorealistic-materials/releases)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-compatible-informational)](https://agentskills.io)
[![Claude Code](https://img.shields.io/badge/Claude%20Code-skill-8A63D2)](https://code.claude.com/docs/en/skills)

It covers metal and dielectric values, anodised and brushed finishes, glass, plastics, rubber and screens, imperfection at real-world scale, texture-set wiring, and the Principled to glTF to `MeshPhysicalMaterial` mapping. Claims about renderer behaviour were measured with a script in this repository that you can re-run.

![Ten labelled material balls: blue and black anodised aluminium, brushed steel, polished aluminium, clear glass, frosted glass, red acrylic, graphite soft-touch, black rubber and display glass](assets/previews/material-balls.jpg)

The ten bundled presets, rendered by `scripts/render_material_balls.py` and laid out by `scripts/contact_sheet.py` (Blender 5.3.1, Cycles CPU, 96 samples, Khronos PBR Neutral).

## What it does

- Sets base colour, metallic, roughness, IOR, coat, sheen, transmission and anisotropy from sourced ranges, and rejects values no real surface has.
- Builds ten materials as Principled BSDF node trees with smudges, grain and brush lines sized in metres.
- Recognises texture maps by file name, assigns colour spaces and checks the pixels, including whether a normal map is OpenGL or DirectX when a height map is present.
- Converts anisotropy and glass absorption between the Blender and glTF definitions, which differ.
- Restores what Blender's glTF exporter loses, by patching factors from the preset file.
- Gives the equivalent glTF JSON and Three.js parameters for each material, and names what cannot be carried.

## Use cases

- Look development for a product advert where the camera goes close.
- A render that reads as CG plastic and needs diagnosing.
- A GLB that looks matte, over-sheened or wrongly tinted on the web.
- Accepting texture sets from a supplier before they enter a scene.
- Keeping a phone screen's brand colour exact inside a rendered shot.

## Install

Requires [Claude Code](https://code.claude.com/docs/en/setup). The commands use the [`skills` CLI](https://github.com/vercel-labs/skills), which needs Node.js 22.20 or newer.

Every project on this machine:

```bash
npx skills add cbevss/claude-photorealistic-materials --agent claude-code --global --yes
```

One project (run in the project root):

```bash
npx skills add cbevss/claude-photorealistic-materials --agent claude-code --yes
```

Without Node.js, clone the repository into your skills folder under the skill's name:

```bash
git clone https://github.com/cbevss/claude-photorealistic-materials.git ~/.claude/skills/photorealistic-materials
```

On Windows PowerShell use `git clone https://github.com/cbevss/claude-photorealistic-materials.git "$HOME\.claude\skills\photorealistic-materials"`. For a single project, clone into `.claude/skills/photorealistic-materials` inside it.

Start a new Claude Code session, or run `/reload-skills`, then type `/photorealistic-materials`.

To update: `npx skills update photorealistic-materials --global`. To remove: `npx skills remove photorealistic-materials --global --agent claude-code`.

To install the whole collection, see [Cinematic Production Director](https://github.com/cbevss/claude-cinematic-production-director).

## Use

Claude loads the skill when a task is about how a surface is made to look; you can also call it directly with `/photorealistic-materials` followed by the task.

```text
This render of our speaker looks like toy plastic. The body should be bead-blasted anodised aluminium.
Make a frosted glass and a clear glass for the bottle, with a faint green edge that deepens with thickness.
Check the textures in assets/steel before we use them.
I exported the scene to GLB and everything went matte on the website. Why, and fix it.
Give me the Three.js MeshPhysicalMaterial equivalents of these Blender materials.
The app screen on the phone renders grey-white. The blue must match our swatch.
Add fingerprints and brush marks that will hold up in a macro shot.
```

## Example output

The same fictional device rendered twice: in Cycles, and in Three.js from the exported GLB under a panorama of the same softboxes.

![Left, a Cycles render of a blue anodised handheld recorder with a lit screen, frosted block, puck and steel dial; right, the same scene in Three.js](assets/previews/blender-three.jpg)

Produced by `examples/advanced/product_closeup.py` and `examples/advanced/three/render.mjs` (Blender 5.3.1; three 0.188.0). Three.js has no contact shadows or occlusion here, so objects sit less firmly on the floor, and its frosted glass is much flatter, without the bright edges.

![A painted steel plate with worn edges beside its base colour, roughness, metallic and normal maps](assets/previews/texture-set.jpg)

Produced by the intermediate example: `make_textures.py`, `load_texture_set.py`, `render_panel.py` and `make_sheet.py` (Blender 5.3.1).

Some of what `scripts/measure_optics.py` measured on Blender 5.3.1 (full report in `assets/previews/optics.json`); the Three.js rows are from `examples/advanced/three/measure_anisotropy.mjs`:

| Test | Result |
|---|---|
| White UI at emission 1, saved under Standard / AgX / Khronos PBR Neutral | `#FFFFFF` / `#C5C5C5` / `#EFEFEF` |
| Transmission with base colour 0.5, light through both faces of a slab | 0.4997 |
| glTF attenuation colour 0.2, 0.6, 0.9 typed into Volume Absorption | transmits 0.45, 0.67, 0.90 |
| The same after conversion | transmits 0.2, 0.6, 0.9 |
| Brushed highlight, length x width in pixels: Cycles | 8.48 x 2.51 |
| Three.js with Blender's numbers copied | 27.09 x 4.98 |
| Three.js after conversion | 8.50 x 2.47 |

## Compatibility

| Item | Status |
|---|---|
| Blender 5.3.1, Cycles CPU | Tested |
| Blender glTF exporter 5.3.1 | Tested |
| three 0.188.0, WebGLRenderer | Tested |
| Python 3.13 | Tested |
| EEVEE | Documented, not tested |
| Blender 4.2 LTS to 5.2 | Conceptual |
| Three.js WebGPU and TSL, game engines, GPU rendering | Conceptual |

Details in [references/compatibility.md](references/compatibility.md).

## Requirements

To use the guidance: Claude Code.

To run the scripts:

- Python 3.10 or newer. The validator, naming and glTF patch scripts need only the standard library.
- numpy 2 and Pillow 10.1 or newer for `check_textures.py`, `contact_sheet.py` and the intermediate example.
- Blender 5.3 for the Blender scripts.
- Node.js (tested on 26), `npm install` in `examples/advanced/three`, and Chrome (or `BROWSER_CHANNEL=msedge`) for the Three.js render.

## Repository structure

```text
SKILL.md                      the working manual Claude reads
references/
  fundamentals.md             F0, IOR, albedo, metal values, roughness, colour spaces
  workflows.md                material, texture-set, look-dev and web delivery procedures
  advanced-techniques.md      imperfection, glass tint, screens, anisotropy, renderer matching
  interchange.md              Principled, glTF and Three.js mapping; exporter behaviour
  compatibility.md            what was tested
  troubleshooting.md          symptom, cause, fix
  quality-control.md          sign-off checklist
  sources.md                  research record
scripts/                      validators, builders, loader, renderer, glTF mapping and patch, measurements
templates/                    materials.json presets and a material brief
examples/                     basic, intermediate and advanced, each with a README
tests/                        pytest suite
assets/                       banner and previews produced by this repository
```

## Testing and validation

```bash
python -m pip install -r tests/requirements.txt
python scripts/validate.py
python -m pytest tests -q
```

The tests check colour maths against known values, each plausibility rule, the anisotropy conversion against both renderers' formulas, the glTF and Three.js mappings, GLB patching at byte level, texture classification, clean and broken texture sets, and `--help` for every script. Blender tests build and export all presets, re-measure the optics and load a texture set; they run when `blender` is on PATH or `BLENDER_RUNNER` names a wrapper command, and skip otherwise. CI runs the validator and the tests on Ubuntu without Blender.

Local result on Windows 11 with Python 3.13, Node.js 26 and Blender 5.3.1: 98 passed, 0 failed, 0 skipped. Without Blender the same suite gives 94 passed and 4 skipped.

Not tested: GPU rendering, EEVEE output, Blender releases other than 5.3.1, and the Three.js render in CI.

## Troubleshooting

- **The GLB is matte.** Roughness was driven by nodes. Export with `--export-glb` (no wear), or bake.
- **`KeyError: ... has no input`.** Your Blender differs from 5.3; see the compatibility notes.
- **Metals or glass are black in Three.js.** Set `scene.environment`.
- **The brushed highlight runs the wrong way.** Add 0.25 to Anisotropic Rotation, and check the UV direction.
- **The texture checker disagrees with the normal map's name.** Flip the green channel or rename, after testing on a shape you know.

More in [references/troubleshooting.md](references/troubleshooting.md).

## FAQ

**Are the preset colours measured?** Metal reflectance and glass IOR come from published data (CC0). Pigment colours, roughness and wear are art-directed; each preset's `provenance` says which.

**Why is anodised aluminium metallic 1 with a dark colour?** It keeps the tinted, directional reflection of anodise and survives glTF. The validator treats it as its own class.

**Does the validator prove a material is realistic?** No. It catches impossible values. Judgement still needs a render beside a reference.

**Can I use my own preset file?** Yes. Copy `templates/materials.json`, edit it and pass `--presets`.

**Do I need textures?** Not for uniform manufactured parts. Use them for paint, print, chips and mixed surfaces.

## Known limitations

- Procedural wear does not export; this repository does not bake it.
- `patch_gltf.py` changes factors and extension values, not textures, and matches by material name.
- The sheen models of Blender and glTF differ, so sheen matches only approximately.
- IOR values for ABS, rubber and sealed anodic oxide were not confirmed from a primary source.
- No subsurface presets (skin, wax, food).
- Blender's glTF exporter may change; re-check after upgrading.

## Related skills

- [realistic-reflections](https://github.com/cbevss/claude-realistic-reflections) owns what appears in the surface: cards, flags, environments.
- [cinematic-lighting](https://github.com/cbevss/claude-cinematic-lighting) owns lighting the object.
- [procedural-texture-generation](https://github.com/cbevss/claude-procedural-texture-generation) owns creating and baking maps.
- [shader-development](https://github.com/cbevss/claude-shader-development) owns custom shader code.
- [product-visualisation](https://github.com/cbevss/claude-product-visualisation) owns the product-shot pipeline: import, cameras, turntables, screens.

The whole collection: [Cinematic Production Director](https://github.com/cbevss/claude-cinematic-production-director).

## Contributing

Corrections with a primary source or a measurement are the most useful; see [CONTRIBUTING.md](CONTRIBUTING.md).

If this skill saves you time, a star helps other people find it.

## License

[MIT](LICENSE). The preset metal colours and glass IOR values are drawn from the Physically Based database, released under CC0 1.0. No third-party images or models are bundled.
