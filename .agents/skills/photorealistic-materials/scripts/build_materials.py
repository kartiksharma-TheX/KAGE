#!/usr/bin/env python3
"""Build the preset materials as Principled BSDF node trees in Blender (tested with 5.3.1).

    blender -b -t 4 --python-exit-code 1 --python build_materials.py -- --blend out/materials.blend
    blender -b -t 4 --python-exit-code 1 --python build_materials.py -- --export-glb out/materials.glb

--export-glb builds without procedural wear (glTF cannot carry it), exports one swatch sphere per
material, then rewrites the material factors from the preset (see patch_gltf.py).
Also importable inside Blender: build_material(name, preset) returns a bpy material.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import materials_core as core  # noqa: E402
import patch_gltf  # noqa: E402

try:
    import bpy
except ImportError:  # --help outside Blender
    bpy = None

GLTF_GROUP = "glTF Material Output"


def _socket(node, identifier):
    for item in node.inputs:
        if item.identifier == identifier:
            return item
    raise KeyError(f"{node.bl_idname} has no input {identifier!r}; this Blender version differs from 5.3")


def mix_colour(tree, blend="MIX"):
    """A colour Mix node and its (factor, a, b, result) sockets, which share names across data types."""
    node = tree.nodes.new("ShaderNodeMix")
    node.data_type, node.blend_type = "RGBA", blend
    result = next(o for o in node.outputs if o.identifier == "Result_Color")
    return node, _socket(node, "Factor_Float"), _socket(node, "A_Color"), _socket(node, "B_Color"), result


def _set(node, identifier, value):
    socket = _socket(node, identifier)
    if isinstance(value, (list, tuple)) and socket.type == "RGBA":
        value = [*value[:3], 1.0]
    socket.default_value = value


def _noise(tree, coords, scale, detail=3.0):
    node = tree.nodes.new("ShaderNodeTexNoise")
    _set(node, "Scale", scale)
    _set(node, "Detail", detail)
    tree.links.new(coords, _socket(node, "Vector"))
    return node.outputs[0]


def _map_range(tree, source, from_min, from_max, to_min, to_max):
    node = tree.nodes.new("ShaderNodeMapRange")
    node.interpolation_type = "SMOOTHSTEP"
    for key, value in (("From Min", from_min), ("From Max", from_max), ("To Min", to_min), ("To Max", to_max)):
        _set(node, key, value)
    tree.links.new(source, _socket(node, "Value"))
    return node.outputs[0]


def _add(tree, a, b):
    node = tree.nodes.new("ShaderNodeMath")
    node.operation = "ADD"
    node.use_clamp = True
    for i, item in enumerate((a, b)):
        if isinstance(item, (int, float)):
            node.inputs[i].default_value = item
        else:
            tree.links.new(item, node.inputs[i])
    return node.outputs[0]


def add_wear(material, bsdf, wear: dict, roughness: float, strength: float = 1.0):
    """Procedural imperfections in object space, so sizes are in metres when object scale is applied."""
    tree = material.node_tree
    coords = tree.nodes.new("ShaderNodeTexCoord").outputs["Object"]
    value = roughness
    if "smudge_m" in wear:
        mask = _noise(tree, coords, 1.0 / wear["smudge_m"], 5.0)
        value = _add(tree, value, _map_range(tree, mask, 0.48, 0.62, 0.0, wear["smudge_roughness"] * strength))
    if "streak_m" in wear:
        mapping = tree.nodes.new("ShaderNodeMapping")
        across = 1.0 / wear["streak_m"]
        along = across / wear["streak_stretch"]
        _set(mapping, "Scale", (along, along, across))
        tree.links.new(coords, _socket(mapping, "Vector"))
        lines = _noise(tree, mapping.outputs[0], 1.0, 2.0)
        delta = wear["streak_roughness"] * strength
        value = _add(tree, value, _map_range(tree, lines, 0.35, 0.65, -delta, delta))
    if not isinstance(value, float):
        tree.links.new(value, _socket(bsdf, "Roughness"))
    if "grain_m" in wear:
        height = _noise(tree, coords, 1.0 / wear["grain_m"], 1.0)
        bump = tree.nodes.new("ShaderNodeBump")
        _set(bump, "Distance", wear["grain_bump_m"] * strength)
        tree.links.new(height, _socket(bump, "Height"))
        tree.links.new(bump.outputs[0], _socket(bsdf, "Normal"))


def gltf_output_group(tree, thickness_m: float):
    """The node group the Blender glTF exporter reads Thickness from."""
    group = bpy.data.node_groups.get(GLTF_GROUP)
    if group is None:
        group = bpy.data.node_groups.new(GLTF_GROUP, "ShaderNodeTree")
        group.interface.new_socket("Occlusion", in_out="INPUT", socket_type="NodeSocketFloat")
        group.interface.new_socket("Thickness", in_out="INPUT", socket_type="NodeSocketFloat")
        group.nodes.new("NodeGroupInput")
    node = tree.nodes.new("ShaderNodeGroup")
    node.node_tree = group
    node.name = GLTF_GROUP
    node.inputs["Thickness"].default_value = thickness_m
    return node


def build_material(name: str, preset: dict, wear: bool = True, wear_strength: float = 1.0):
    """Create (or replace) a material from a preset entry."""
    old = bpy.data.materials.get(name)
    if old:
        bpy.data.materials.remove(old)
    material = bpy.data.materials.new(name)
    tree = material.node_tree
    if tree is None:  # Blender 4.x needs use_nodes; 5.x creates the tree
        material.use_nodes = True
        tree = material.node_tree
    bsdf = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
    output = next(n for n in tree.nodes if n.type == "OUTPUT_MATERIAL")
    for key, value in preset.get("principled", {}).items():
        _set(bsdf, key, value)
    values = core.resolved(preset)
    if preset.get("tangent") == "radial_z":
        tangent = tree.nodes.new("ShaderNodeTangent")
        tangent.direction_type, tangent.axis = "RADIAL", "Z"
        tree.links.new(tangent.outputs[0], _socket(bsdf, "Tangent"))
    attenuation = preset.get("attenuation")
    if attenuation:
        color, density = core.absorption_for_blender(attenuation["color"], attenuation["distance_m"])
        volume = tree.nodes.new("ShaderNodeVolumeAbsorption")
        _set(volume, "Color", color)
        _set(volume, "Density", density)
        tree.links.new(volume.outputs[0], output.inputs["Volume"])
    if preset.get("thickness_m"):
        gltf_output_group(tree, preset["thickness_m"])
    if wear and preset.get("wear") and wear_strength > 0:
        add_wear(material, bsdf, preset["wear"], values["Roughness"], wear_strength)
    material.diffuse_color = [*values["Base Color"][:3], 1.0]
    return material


def build_all(presets: dict, only=None, wear: bool = True, wear_strength: float = 1.0) -> dict:
    names = only or list(presets)
    unknown = [n for n in names if n not in presets]
    if unknown:
        raise SystemExit(f"unknown material(s) {unknown}; choose from {list(presets)}")
    return {n: build_material(n, presets[n], wear, wear_strength) for n in names}


def swatches(materials: dict, radius: float = 0.05):
    """One smooth sphere per material, in a row."""
    for index, (name, material) in enumerate(materials.items()):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=radius,
                                             location=(index * radius * 2.5, 0, radius))
        ball = bpy.context.object
        ball.name = f"ball_{name}"
        bpy.ops.object.shade_smooth()
        ball.data.materials.append(material)


def export_glb(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", export_tangents=True,
                              export_apply=True)


def parse(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0],
                                     epilog="Run through Blender: blender -b --python build_materials.py -- ...")
    parser.add_argument("--presets", type=Path, default=core.PRESETS, help="preset JSON file")
    parser.add_argument("--only", nargs="+", help="material names to build")
    parser.add_argument("--no-wear", action="store_true", help="omit procedural imperfections")
    parser.add_argument("--wear-strength", type=float, default=1.0, help="multiplier for imperfections")
    parser.add_argument("--blend", type=Path, help="save the swatch scene to this .blend")
    parser.add_argument("--export-glb", type=Path, help="export swatches to GLB and patch factors")
    return parser.parse_args(argv)


def main() -> int:
    if bpy is None:
        parse()
        print("error: run this inside Blender (blender -b --python build_materials.py -- ...)", file=sys.stderr)
        return 2
    args = parse(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    presets = core.load_presets(args.presets)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    wear = not (args.no_wear or args.export_glb)
    materials = build_all(presets, args.only, wear, args.wear_strength)
    swatches(materials)
    for material in materials.values():
        material.use_fake_user = True
    if args.blend:
        args.blend.parent.mkdir(parents=True, exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(args.blend.resolve()))
        print(f"saved {args.blend}")
    if args.export_glb:
        export_glb(args.export_glb)
        changed = patch_gltf.patch_file(args.export_glb, {n: presets[n] for n in materials})
        print(f"exported {args.export_glb}; patched {len(changed)} materials")
    print("built " + ", ".join(materials))
    return 0


if __name__ == "__main__":
    code = main()
    if code:
        sys.exit(code)
