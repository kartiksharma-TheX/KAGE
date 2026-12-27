# Basic: check values, then build them

Two preset files for a product plinth: one with three common mistakes, one correct.

From the skill root:

```bash
python scripts/validate_materials.py examples/basic/broken_materials.json
python scripts/validate_materials.py examples/basic/plinth_materials.json
blender -b -t 4 --python-exit-code 1 --python scripts/build_materials.py -- --presets examples/basic/plinth_materials.json --blend out/plinth.blend
```

## Expected result

The first command exits 1 and reports:

```text
error  cg_black: [albedo-low] base colour 0.0000 linear (sRGB 0) is below sRGB 30
warn   cg_black: [mirror] Roughness 0.0 is a flawless mirror; real products sit above 0.02
warn   half_metal: [metallic-mid] Metallic 0.5 is neither metal nor dielectric; use 0 or 1 and blend with a mask texture where a surface is partly covered
error  half_metal: [dielectric-metallic] class dielectric needs Metallic 0; found 0.5
error  half_metal: [albedo-high] base colour 0.950 linear (sRGB 249) is above sRGB 240; fresh snow is the ceiling
error  dark_gold: [metal-dark] bare metal reflectance 0.373 (sRGB 164) is below sRGB 170; tag it tinted_metal if it is anodised, oxidised or dyed
3 material(s), 4 error(s), 2 warning(s)
```

The second prints `2 material(s), 0 error(s), 0 warning(s)`. The third saves a `.blend` with one swatch sphere per material.

`dark_gold` is the instructive one: the sRGB hex of gold typed where linear values belong.

## Status

Tested: Python 3.13 and Blender 5.3.1, Windows 11.
