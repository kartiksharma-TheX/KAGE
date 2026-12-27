#!/usr/bin/env python3
"""Render one look-development ball per material under identical light, then label them with contact_sheet.py.

    blender -b -t 4 --python-exit-code 1 --python render_material_balls.py -- --out out/balls
    python contact_sheet.py out/balls --out out/sheet.jpg

The rig has a striped floor (to show refraction and reflection sharpness), a large soft key, a thin
strip for an edge highlight and a dim gradient world. Cycles CPU; Khronos PBR Neutral by default so
base colours stay recognisable.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_materials  # noqa: E402
import materials_core as core  # noqa: E402

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = None

RADIUS = 0.05


def look_at(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()


def area_light(name, location, target, size, size_y, watts, colour=(1, 1, 1)):
    light = bpy.data.lights.new(name, "AREA")
    light.shape, light.size, light.size_y = "RECTANGLE", size, size_y
    light.energy, light.color = watts, colour
    obj = bpy.data.objects.new(name, light)
    obj.location = location
    bpy.context.scene.collection.objects.link(obj)
    look_at(obj, target)
    return obj


def gradient_world(scene):
    scene.world = bpy.data.worlds.new("studio")
    tree = scene.world.node_tree
    background = next(n for n in tree.nodes if n.type == "BACKGROUND")
    coords = tree.nodes.new("ShaderNodeTexCoord")
    split = tree.nodes.new("ShaderNodeSeparateXYZ")
    tree.links.new(coords.outputs["Generated"], split.inputs[0])
    ramp = tree.nodes.new("ShaderNodeValToRGB")
    stops = ramp.color_ramp.elements
    stops[0].position, stops[0].color = 0.0, (0.02, 0.022, 0.026, 1)
    stops[1].position, stops[1].color = 0.9, (0.45, 0.47, 0.5, 1)
    middle = stops.new(0.25)
    middle.color = (0.12, 0.13, 0.15, 1)
    tree.links.new(split.outputs["Z"], ramp.inputs["Fac"])
    tree.links.new(ramp.outputs["Color"], background.inputs["Color"])


def striped_floor():
    bpy.ops.mesh.primitive_plane_add(size=4)
    floor = bpy.context.object
    material = bpy.data.materials.new("floor")
    tree = material.node_tree
    bsdf = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
    coords = tree.nodes.new("ShaderNodeTexCoord")
    split = tree.nodes.new("ShaderNodeSeparateXYZ")
    tree.links.new(coords.outputs["Object"], split.inputs[0])

    def math_node(operation, source, value):
        node = tree.nodes.new("ShaderNodeMath")
        node.operation = operation
        tree.links.new(source, node.inputs[0])
        node.inputs[1].default_value = value
        return node.outputs[0]

    stripes = math_node("GREATER_THAN", math_node("PINGPONG", split.outputs["X"], 0.022), 0.011)
    _, factor, dark, light, result = build_materials.mix_colour(tree)
    dark.default_value = (0.05, 0.05, 0.055, 1)
    light.default_value = (0.45, 0.45, 0.45, 1)
    tree.links.new(stripes, factor)
    tree.links.new(result, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.55
    floor.data.materials.append(material)


def rig(size: int, samples: int, view: str):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.seed = 7
    scene.cycles.use_denoising = True
    scene.cycles.transmission_bounces = 12
    scene.cycles.transparent_max_bounces = 12
    scene.render.resolution_x = scene.render.resolution_y = size
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = view
    gradient_world(scene)
    striped_floor()
    target = (0, 0, RADIUS)
    camera = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    camera.data.lens = 85
    camera.location = (0, -0.37, 0.18)
    look_at(camera, (0, 0, RADIUS * 0.95))
    scene.collection.objects.link(camera)
    scene.camera = camera
    area_light("key", (-0.28, -0.16, 0.36), target, 0.24, 0.18, 2.2)
    area_light("strip", (0.27, 0.14, 0.14), target, 0.02, 0.35, 1.0, (0.85, 0.9, 1.0))
    area_light("top", (0.06, 0.04, 0.42), target, 0.3, 0.06, 0.8)


def ball():
    bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=64, radius=RADIUS, location=(0, 0, RADIUS))
    obj = bpy.context.object
    bpy.ops.object.shade_smooth()
    return obj


def parse(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0],
                                     epilog="Run through Blender: blender -b --python render_material_balls.py -- ...")
    parser.add_argument("--out", type=Path, default=Path("out/balls"), help="folder for PNGs and manifest.json")
    parser.add_argument("--presets", type=Path, default=core.PRESETS)
    parser.add_argument("--only", nargs="+")
    parser.add_argument("--size", type=int, default=400)
    parser.add_argument("--samples", type=int, default=96)
    parser.add_argument("--view", default="Khronos PBR Neutral", help="view transform, e.g. AgX or Standard")
    parser.add_argument("--no-wear", action="store_true")
    parser.add_argument("--wear-strength", type=float, default=1.0)
    return parser.parse_args(argv)


def main() -> int:
    if bpy is None:
        parse()
        print("error: run this inside Blender", file=sys.stderr)
        return 2
    args = parse(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    presets = core.load_presets(args.presets)
    names = args.only or list(presets)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    materials = build_materials.build_all(presets, names, not args.no_wear, args.wear_strength)
    rig(args.size, args.samples, args.view)
    subject = ball()
    args.out.mkdir(parents=True, exist_ok=True)
    manifest = []
    for name in names:
        subject.data.materials.clear()
        subject.data.materials.append(materials[name])
        bpy.context.scene.render.filepath = str((args.out / f"{name}.png").resolve())
        bpy.ops.render.render(write_still=True)
        values = core.resolved(presets[name])
        detail = (f"metallic {values['Metallic']:g}   roughness {values['Roughness']:g}"
                  + (f"   IOR {values['IOR']:g}" if values["Metallic"] < 1 else ""))
        manifest.append({"file": f"{name}.png", "label": presets[name]["label"], "detail": detail})
    info = {"blender": bpy.app.version_string, "engine": "Cycles CPU", "samples": args.samples,
            "view_transform": args.view, "items": manifest}
    (args.out / "manifest.json").write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")
    print(f"rendered {len(manifest)} balls to {args.out}")
    return 0


if __name__ == "__main__":
    code = main()
    if code:
        sys.exit(code)
