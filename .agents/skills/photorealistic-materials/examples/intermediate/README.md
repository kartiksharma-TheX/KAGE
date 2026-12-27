# Intermediate: a texture set from check to render

A painted steel plate with worn edges, as five maps. The exercise is the hand-off: catch a bad export before it reaches a render, load a good one with the right colour spaces, render it and export it.

From this folder:

```bash
python make_textures.py --out out/panel
python make_textures.py --out out/bad --broken
python ../../scripts/check_textures.py out/bad
python ../../scripts/check_textures.py out/panel
blender -b -t 4 --python-exit-code 1 --python render_panel.py -- --textures out/panel --out out/render
python make_sheet.py --textures out/panel --render out/render/panel.png --out out/sheet.jpg
```

## Expected result

The broken set fails:

```text
warn   metallic: 100.0% of pixels are between metal and dielectric; keep grey to mask edges
error  base_color: 81.6% of metal pixels are under sRGB 170
error  normal: named OPENGL but agrees with the height map as DIRECTX
2 error(s), 1 warning(s)
```

The clean set reports 0 errors and that the normal map matches its height map as OpenGL. The render step writes `panel.png` and `panel.glb` and prints each map's colour space. The sheet `../../assets/previews/texture-set.jpg` shows the render beside four of the maps.

`render_panel.py` remaps the cube's UVs so each face takes the whole texture, and passes `ao="ignore"`: the set has no occlusion map.

## Status

Tested: Python 3.13, numpy 2.5.5, Pillow 13.0.0, Blender 5.3.1 Cycles CPU.
