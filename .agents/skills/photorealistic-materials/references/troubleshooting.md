# Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `KeyError: ... has no input 'X'` from a script | Blender version other than 5.3 | See `compatibility.md`; adjust the socket identifier |
| `node.inputs["A_Color"]` fails in your own script | `inputs[...]` looks up names, not identifiers; the Mix node has several inputs called A | Match on `socket.identifier` (`build_materials.mix_colour`) |
| Python error but Blender exits 0 | Missing `--python-exit-code 1` | Add it |
| `--export-glb` material comes in matte | Roughness was linked to nodes | Export without wear and patch, or bake |
| Exporter warns "Could not calculate tangents" | N-gon faces (cylinder caps) | Triangulate modifier or triangulate faces before export |
| No `KHR_materials_volume` in the file | No `glTF Material Output` group with Thickness | Use `build_materials.gltf_output_group()` |
| Glass in the GLB has the wrong tint | Absorption node colour copied into attenuation | `patch_gltf.py` |
| `patch_gltf.py` says no name matched | Materials renamed or suffixed `.001` | Match preset keys to material names |
| Three.js metal or glass is black | No environment map | `scene.environment` with an HDR or `RoomEnvironment` |
| Three.js colours too bright or washed | Linear factors passed as hex, or colour map without `SRGBColorSpace` | `setRGB(..., LinearSRGBColorSpace)`; set `colorSpace` |
| Three.js render differs in shadow and contact only | No shadow or occlusion pass | Add shadow maps or baked AO; not a material error |
| `render.mjs` cannot start a browser | Chrome not installed | `BROWSER_CHANNEL=msedge`, or install Chrome |
| Brushed highlight far too long or washed out in Three.js | Blender's Anisotropic copied as glTF strength | `patch_gltf.py`, or `gltf_anisotropy()` for roughness and strength together |
| Glass in the GLB too dark, too pale or over-refracting | `thickness_m` is not this object's depth | Set it per part, in metres, with scale applied |
| Frosted solid nearly invisible in Three.js | One screen-space sample, no internal bounces, plain backdrop | Put contrast behind it, or raise thickness toward the longest edge |
| Fine grain sparkles or crawls in animation | Features under about 2 pixels | Increase `grain_m`, lower bump, more samples |
| Brushed highlight runs the wrong way | Rotation or tangent frame | Add 0.25 to Anisotropic Rotation; check UV direction for Three.js |
| Bumps right in Blender, inverted in the GLB | DirectX map with the node convention switch; the exporter ignores it | Flip the green channel and load as OpenGL |
| Checker says normal convention contradicts the name | Wrong export preset | Flip green or rename; verify on a bump you know |
| A preview image is read as a metallic map | The bare word `metal` in a file name counts as a role | Rename it, or include `preview`, `render` or `sphere` in the name |
| Screen looks grey-white | AgX on emission | Standard view or composite |
