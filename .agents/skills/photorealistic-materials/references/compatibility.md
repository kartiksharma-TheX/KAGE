# Compatibility

Statuses: `Tested` (run here), `Documented, not tested` (from documentation), `Conceptual` (reasoned, neither).

Test machine: Windows 11, Blender 5.3.1 (Cycles on CPU), Python 3.13, Node.js 26, three 0.188.0, playwright-core 1.66.1 with headless Chrome using SwiftShader, numpy 2.5.5, Pillow 13.0.0.

| Item | Status | Notes |
|---|---|---|
| Preset builder, texture loader, ball render, optics measurement | Tested, Blender 5.3.1 | Cycles CPU |
| Measured behaviour (F0, transmission tint, absorption, anisotropy, screen colour) | Tested, Blender 5.3.1 | `assets/previews/optics.json` |
| glTF export behaviour and `patch_gltf.py` | Tested, Blender 5.3.1 exporter | |
| Anisotropy conversion | Tested, Blender 5.3.1 Cycles and three 0.188.0 | Point-light highlight widths agree within 0.05 px of 96 |
| GLB loading and `MeshPhysicalMaterial` values | Tested, three 0.188.0 | WebGLRenderer |
| Mapping export (`export_mappings.py`), validator, texture checks, texture naming, contact sheet | Tested, Python 3.13 | Linux is what CI runs |
| Python 3.10 to 3.12 | Documented, not tested | |
| EEVEE | Documented, not tested | Manual: anisotropy, diffuse roughness, subsurface IOR, dispersion and thin film are Cycles only |
| Blender 4.2 LTS to 5.2 | Conceptual | Scripts address sockets by 5.3 identifiers and stop with the missing name; Thin Wall, dispersion inputs and the Normal Map convention option may be absent |
| `load_texture_set.py` green-channel inversion for Blender without the convention option | Conceptual | |
| Three.js WebGPURenderer and TSL materials | Conceptual | |
| Unity, Unreal, Godot import of the GLB | Conceptual | Check each importer's extension support |
| GPU rendering | Conceptual | |

## Version-sensitive facts

- Blender 5.3.1's Principled BSDF inputs, by identifier: Base Color, Metallic, Roughness, IOR, Alpha, Thin Wall, Normal, Diffuse Roughness, Subsurface Weight, Radius, Scale, IOR and Anisotropy, Specular IOR Level, Specular Tint, Anisotropic, Anisotropic Rotation, Tangent, Transmission Weight, Transmission Dispersion Scale and Abbe Number, Coat Weight, Roughness, IOR, Tint and Normal, Sheen Weight, Roughness and Tint, Emission Color and Strength, Thin Film Thickness and IOR.
- `Material.use_nodes` is deprecated and scheduled for removal in Blender 6.0; new materials already have a node tree.
- The Normal Map node has a `convention` property (OpenGL or DirectX) in 5.3.1.
- three 0.188.0 reads DirectX normals only if you flip them yourself; glTF requires +Y.
