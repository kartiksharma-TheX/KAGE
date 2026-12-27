#!/usr/bin/env python3
"""Wire a PBR texture set into a Principled BSDF with the correct colour spaces.

    blender -b -t 4 --python-exit-code 1 --python load_texture_set.py -- --folder textures/steel \
        --name steel --blend out/steel.blend [--export-glb out/steel.glb]

Handles separate or ORM-packed maps, gloss maps, OpenGL or DirectX normals (from the file name or
--normal-convention), height as bump, emission and alpha. Importable: load_material(folder, name).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_materials  # noqa: E402
import texture_sets  # noqa: E402

try:
    import bpy
except ImportError:
    bpy = None


def load_material(folder: Path, name: str, ao: str = "gltf", normal_convention: str | None = None,
                  bump_distance: float = 0.0, scale: float = 1.0):
    scanned = texture_sets.scan(folder)
    maps = scanned["maps"]
    if not maps:
        raise ValueError(f"no recognisable texture maps in {folder}")
    material = bpy.data.materials.new(name)
    tree = material.node_tree
    if tree is None:
        material.use_nodes = True
        tree = material.node_tree
    links = tree.links
    bsdf = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
    uv = tree.nodes.new("ShaderNodeTexCoord").outputs["UV"]
    mapping = tree.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (scale, scale, 1)
    links.new(uv, mapping.inputs["Vector"])
    nodes = {}
    for role, info in maps.items():
        node = tree.nodes.new("ShaderNodeTexImage")
        node.image = bpy.data.images.load(str(Path(info["path"]).resolve()), check_existing=True)
        node.image.colorspace_settings.name = info["colour_space"]
        node.label = role
        links.new(mapping.outputs[0], node.inputs["Vector"])
        nodes[role] = node

    def separate(node):
        split = tree.nodes.new("ShaderNodeSeparateColor")
        links.new(node.outputs["Color"], split.inputs["Color"])
        return split.outputs

    if "base_color" in nodes:
        links.new(nodes["base_color"].outputs["Color"], bsdf.inputs["Base Color"])
    occlusion = None
    if "orm" in nodes:
        channels = separate(nodes["orm"])
        occlusion = channels["Red"]
        links.new(channels["Green"], bsdf.inputs["Roughness"])
        links.new(channels["Blue"], bsdf.inputs["Metallic"])
    if "roughness" in nodes:
        links.new(nodes["roughness"].outputs["Color"], bsdf.inputs["Roughness"])
    elif "gloss" in nodes:
        invert = tree.nodes.new("ShaderNodeMath")
        invert.operation = "SUBTRACT"
        invert.inputs[0].default_value = 1.0
        links.new(nodes["gloss"].outputs["Color"], invert.inputs[1])
        links.new(invert.outputs[0], bsdf.inputs["Roughness"])
    if "metallic" in nodes:
        links.new(nodes["metallic"].outputs["Color"], bsdf.inputs["Metallic"])
    if "ao" in nodes:
        occlusion = nodes["ao"].outputs["Color"]

    normal_socket = None
    if "normal" in nodes:
        normal = tree.nodes.new("ShaderNodeNormalMap")
        convention = normal_convention or maps["normal"]["convention"] or "OPENGL"
        if hasattr(normal, "convention"):  # Blender 5.x
            normal.convention = convention
            links.new(nodes["normal"].outputs["Color"], normal.inputs["Color"])
        elif convention == "DIRECTX":
            invert = tree.nodes.new("ShaderNodeRGBCurve")
            curve = invert.mapping.curves[1]
            curve.points[0].location, curve.points[1].location = (0, 1), (1, 0)
            links.new(nodes["normal"].outputs["Color"], invert.inputs["Color"])
            links.new(invert.outputs["Color"], normal.inputs["Color"])
        else:
            links.new(nodes["normal"].outputs["Color"], normal.inputs["Color"])
        normal_socket = normal.outputs["Normal"]
    if "height" in nodes and bump_distance > 0:
        bump = tree.nodes.new("ShaderNodeBump")
        bump.inputs["Distance"].default_value = bump_distance
        links.new(nodes["height"].outputs["Color"], bump.inputs["Height"])
        if normal_socket:
            links.new(normal_socket, bump.inputs["Normal"])
        normal_socket = bump.outputs["Normal"]
    if normal_socket:
        links.new(normal_socket, bsdf.inputs["Normal"])
    if "emission" in nodes:
        links.new(nodes["emission"].outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = 1.0
    if "alpha" in nodes:
        links.new(nodes["alpha"].outputs["Color"], bsdf.inputs["Alpha"])

    if occlusion is not None and ao == "gltf":
        group = build_materials.gltf_output_group(tree, 0.0)
        links.new(occlusion, group.inputs["Occlusion"])
    elif occlusion is not None and ao == "multiply" and "base_color" in nodes:
        _, factor, colour_a, colour_b, result = build_materials.mix_colour(tree, "MULTIPLY")
        factor.default_value = 1.0
        links.new(nodes["base_color"].outputs["Color"], colour_a)
        links.new(occlusion, colour_b)
        links.new(result, bsdf.inputs["Base Color"])
    report = {role: {"file": Path(i["path"]).name, "colour_space": nodes[role].image.colorspace_settings.name}
              for role, i in maps.items()}
    return material, report


def parse(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0],
                                     epilog="Run through Blender: blender -b --python load_texture_set.py -- ...")
    parser.add_argument("--folder", type=Path, required=True)
    parser.add_argument("--name", default="textured")
    parser.add_argument("--ao", choices=("gltf", "multiply", "ignore"), default="gltf",
                        help="gltf: export only (path tracing makes its own occlusion); multiply: bake into colour")
    parser.add_argument("--normal-convention", choices=("OPENGL", "DIRECTX"))
    parser.add_argument("--bump-distance", type=float, default=0.0, help="metres; 0 ignores the height map")
    parser.add_argument("--scale", type=float, default=1.0, help="UV tiling")
    parser.add_argument("--blend", type=Path, help="save a preview sphere scene")
    parser.add_argument("--export-glb", type=Path)
    return parser.parse_args(argv)


def main() -> int:
    if bpy is None:
        parse()
        print("error: run this inside Blender", file=sys.stderr)
        return 2
    args = parse(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    material, report = load_material(args.folder, args.name, args.ao, args.normal_convention,
                                     args.bump_distance, args.scale)
    build_materials.swatches({args.name: material})
    print(json.dumps({"material": args.name, "maps": report}, indent=2))
    if args.blend:
        args.blend.parent.mkdir(parents=True, exist_ok=True)
        material.use_fake_user = True
        bpy.ops.wm.save_as_mainfile(filepath=str(args.blend.resolve()), relative_remap=True)
    if args.export_glb:
        used = args.normal_convention or texture_sets.scan(args.folder)["maps"].get("normal", {}).get("convention")
        if used == "DIRECTX":
            print("warning: the glTF exporter ignores the DirectX convention; flip the green channel of the "
                  "normal map and load it as OpenGL before exporting")
        build_materials.export_glb(args.export_glb)
    return 0


if __name__ == "__main__":
    code = main()
    if code:
        sys.exit(code)
