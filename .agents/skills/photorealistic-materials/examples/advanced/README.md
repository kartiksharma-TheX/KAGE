# Advanced: one product, two renderers

A fictional handheld recorder with anodised body, cover glass with a lit interface, lathe-turned steel dial, polished cap, rubber foot, glossy button, frosted glass block and soft-touch puck. It combines preset materials, procedural wear, an emissive screen under glass, glTF export with factor patching, a baked panorama of the softboxes, and a Three.js render that reads back what the loader built.

From this folder:

```bash
blender -b -t 4 --python-exit-code 1 --python product_closeup.py -- --out out/closeup
cd three
npm install
node render.mjs ../out/closeup
node measure_anisotropy.mjs
```

## Expected result

`out/closeup/` holds `hero.png` (Cycles), `device.glb`, `env.hdr`, `camera.json`, `three.png` and `report.json`. The two images side by side are `../../assets/previews/blender-three.jpg`.

`measure_anisotropy.mjs` prints highlight widths for an isotropic, a copied and a converted anisotropic metal; compare them with `anisotropy` in `../../assets/previews/optics.json`. Expect 27.09 x 4.98 px copied and 8.50 x 2.47 px converted, against 8.48 x 2.51 px in Cycles.

What matches: base colours, metal and glass identity, the screen, the highlight positions.

What does not, and why:

- No contact shadows or interreflection in Three.js: the script adds no shadow or occlusion pass.
- The frosted block is much flatter in Three.js and loses its bright edges: transmission there samples a render of the scene behind once, with no light bouncing inside the solid.
- Grain, brush streaks and smudges are absent from the GLB: they are procedural nodes. Bake them if the web version needs them.

`report.json` lists each material's `MeshPhysicalMaterial` values. The frosted block's thickness is overridden to 0.05 m, its longest edge: at its true 22 mm depth it nearly disappears against the plain backdrop in Three.js. Note `soft_touch_plastic`: `sheen` 1 with `sheenColor` 0.25, which is the weight folded into the colour by `patch_gltf.py`.

## Status

Tested: Blender 5.3.1 Cycles CPU, three 0.188.0, playwright-core 1.66.1, headless Chrome with SwiftShader, Node.js 26.
