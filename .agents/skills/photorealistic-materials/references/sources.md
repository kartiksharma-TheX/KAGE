# Sources

Each page was opened on the date shown. Behaviour marked "measured" in this skill comes from running this repository's scripts, not from these pages.

| Source | URL | Version or date of the source | Used for | Checked |
|---|---|---|---|---|
| Blender manual source: Principled BSDF | https://projects.blender.org/blender/blender-manual/raw/branch/blender-v5.3-release/manual/render/shader_nodes/shader/principled.rst | 5.3 release branch | Input meanings, Cycles-only features, IOR Level, rotation | 2026-12-22 |
| Blender manual source: Volume Absorption | https://projects.blender.org/blender/blender-manual/raw/branch/blender-v5.3-release/manual/render/shader_nodes/shader/volume_absorption.rst | 5.3 release branch | Node inputs (the formula was measured) | 2026-12-22 |
| glTF-Blender-IO manual: glTF 2.0 | https://raw.githubusercontent.com/KhronosGroup/glTF-Blender-IO/main/docs/blender_docs/scene_gltf2.rst | main branch | Exporter node setups, thickness group | 2026-12-22 |
| glTF extension index | https://raw.githubusercontent.com/KhronosGroup/glTF/main/extensions/README.md | main branch | Which material extensions are ratified | 2026-12-22 |
| KHR_materials_volume | https://raw.githubusercontent.com/KhronosGroup/glTF/main/extensions/2.0/Khronos/KHR_materials_volume/README.md | ratified | Attenuation law, thickness | 2026-12-22 |
| KHR_materials_transmission | https://raw.githubusercontent.com/KhronosGroup/glTF/main/extensions/2.0/Khronos/KHR_materials_transmission/README.md | ratified | Thin-surface model, base colour tint | 2026-12-22 |
| KHR_materials_ior | https://raw.githubusercontent.com/KhronosGroup/glTF/main/extensions/2.0/Khronos/KHR_materials_ior/README.md | ratified | F0 formula, default, IOR examples | 2026-12-22 |
| KHR_materials_specular | https://raw.githubusercontent.com/KhronosGroup/glTF/main/extensions/2.0/Khronos/KHR_materials_specular/README.md | ratified | Factors and colour spaces | 2026-12-22 |
| KHR_materials_clearcoat | https://raw.githubusercontent.com/KhronosGroup/glTF/main/extensions/2.0/Khronos/KHR_materials_clearcoat/README.md | ratified | Fixed IOR 1.5, channels | 2026-12-22 |
| KHR_materials_sheen | https://raw.githubusercontent.com/KhronosGroup/glTF/main/extensions/2.0/Khronos/KHR_materials_sheen/README.md | ratified | Factors, channels, colour spaces | 2026-12-22 |
| KHR_materials_anisotropy | https://raw.githubusercontent.com/KhronosGroup/glTF/main/extensions/2.0/Khronos/KHR_materials_anisotropy/README.md | ratified | Strength formula, rotation units, tangents | 2026-12-22 |
| glTF core metallic-roughness schema | https://raw.githubusercontent.com/KhronosGroup/glTF/main/specification/2.0/schema/material.pbrMetallicRoughness.schema.json | main branch | Factor defaults | 2026-12-22 |
| Three.js MeshPhysicalMaterial | https://threejs.org/docs/pages/MeshPhysicalMaterial.html | r188 era | Properties, defaults, map colour spaces | 2026-12-22 |
| Khronos PBR Neutral tone mapper | https://raw.githubusercontent.com/KhronosGroup/ToneMapping/main/PBR_Neutral/README.md | main branch | What it preserves and compresses | 2026-12-22 |
| Filament design document | https://google.github.io/filament/Filament.md.html | current page | Albedo ranges, metal table, roughness floor | 2026-12-22 |
| Adobe, The PBR Guide part 2 | https://www.adobe.com/learn/substance-3d-designer/web/the-pbr-guide-part-2 | current page | sRGB 30/50/240 limits, metal range, metallic masks | 2026-12-22 |
| Lagarde, Feeding a physically based shading model | https://seblagarde.wordpress.com/2011/08/17/feeding-a-physical-based-lighting-mode/ | 2011-08-17 | Charcoal and snow albedo, metal F0 | 2026-12-22 |
| Physically Based API data | https://api.physicallybased.info/v2/materials | v2 | Metal colours, glass and plastic IOR | 2026-12-22 |
| Physically Based API licence | https://raw.githubusercontent.com/AntonPalmqvist/physically-based-api/main/README.md | main branch | Data is CC0 1.0 | 2026-12-22 |
| OpenPBR Surface specification | https://academysoftwarefoundation.github.io/OpenPBR/ | current page | F82 metal tint model, transmission depth | 2026-12-22 |

The Blender exporter's behaviour was also read in the source shipped with Blender 5.3.1 (`scripts/addons_core/io_scene_gltf2`), and `GLTFLoader.js` of three 0.188.0 for texture colour spaces. The Cycles anisotropy formula was read in `node_principled_bsdf.oso`, shipped with Blender 5.3.1 in `scripts/addons_core/cycles/shader`, and agrees with the measured spreads.

Not confirmed from a primary source: the IOR of ABS and of rubber, and the IOR of a sealed anodic oxide (the preset's 1.6 is an assumption).
