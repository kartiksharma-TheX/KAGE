#!/usr/bin/env python3
"""Fictional handheld recorder close-up: eight materials on one product, then glTF and HDRI for Three.js.

    blender -b -t 4 --python-exit-code 1 --python product_closeup.py -- --out out/closeup

Writes hero.png (Cycles), device.glb (factors patched from the presets), env.hdr (the same softboxes
and world, baked as a panorama) and camera.json. three/render.mjs renders the GLB with those.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SKILL / "scripts"))
import build_materials  # noqa: E402
import materials_core as core  # noqa: E402
import patch_gltf  # noqa: E402
import render_material_balls as studio  # noqa: E402

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = None


def rounded_box(name, size, location, radius, material, segments=6):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bevel = obj.modifiers.new("bevel", "BEVEL")
    bevel.width, bevel.segments = radius, segments
    bpy.ops.object.shade_smooth()
    obj.data.materials.append(material)
    return obj


def cylinder(name, radius, depth, location, material, rotation=(0, 0, 0), bevel=0.0012):
    bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=radius, depth=depth, location=location,
                                        rotation=rotation)
    obj = bpy.context.object
    obj.name = name
    modifier = obj.modifiers.new("bevel", "BEVEL")
    modifier.width, modifier.segments, modifier.limit_method = bevel, 4, "ANGLE"
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
    obj.modifiers.new("triangulate", "TRIANGULATE").keep_custom_normals = True  # n-gon caps have no tangents
    obj.data.materials.append(material)
    return obj


def ui_image(width=360, height=660):
    """A generated screen: title bar, level meters and a record button. Fictional interface."""
    import numpy as np

    canvas = np.zeros((height, width, 4), np.float32)
    canvas[...] = (0.035, 0.045, 0.07, 1)

    def rect(x0, y0, x1, y1, hex_code):
        canvas[y0:y1, x0:x1, :3] = [int(hex_code[i:i + 2], 16) / 255 for i in (0, 2, 4)]

    rect(28, 40, 210, 62, "F2F4F8")
    rect(28, 76, 150, 88, "6B7488")
    for i in range(24):
        level = int(90 + 190 * abs(math.sin(i * 0.57) * math.cos(i * 0.21)))
        x = 28 + i * 13
        rect(x, 330 - level // 2, x + 7, 330 + level // 2, "1E6BFF" if i < 17 else "6B7488")
    yy, xx = np.mgrid[0:height, 0:width]
    r = np.hypot(xx - width / 2, yy - 540)
    canvas[(r < 62) & (r > 54), :3] = (0.95, 0.96, 0.97)
    canvas[r < 42, :3] = (1.0, 0.48, 0.1)
    image = bpy.data.images.new("ui", width, height, alpha=True)
    image.pixels.foreach_set(canvas[::-1].ravel())  # Blender rows start at the bottom
    image.file_format = "PNG"
    image.pack()
    return image


def screen_plane(material, width, height, location):
    bpy.ops.mesh.primitive_plane_add(size=1, location=location, rotation=(math.pi / 2, 0, 0))
    obj = bpy.context.object
    obj.name = "screen"
    obj.scale = (width, height, 1)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(material)
    return obj


def build(presets):
    names = ["anodised_blue", "display_glass", "brushed_steel", "polished_aluminium", "rubber",
             "glossy_plastic", "frosted_glass", "soft_touch_plastic"]
    m = build_materials.build_all(presets, names)
    screen = m["display_glass"]
    tree = screen.node_tree
    bsdf = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
    texture = tree.nodes.new("ShaderNodeTexImage")
    texture.image = ui_image()
    tree.links.new(texture.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 1.0

    rounded_box("body", (0.072, 0.014, 0.146), (0, 0, 0.0752), 0.0055, m["anodised_blue"])
    screen_plane(screen, 0.063, 0.1155, (0, -0.00708, 0.0775))
    cylinder("button", 0.0045, 0.004, (0.0372, 0, 0.115), m["glossy_plastic"], (0, math.pi / 2, 0), 0.0008)
    cylinder("foot", 0.0262, 0.004, (0.069, -0.022, 0.002), m["rubber"])
    cylinder("dial", 0.025, 0.02, (0.069, -0.022, 0.0138), m["brushed_steel"])
    cylinder("cap", 0.0135, 0.004, (0.069, -0.022, 0.0257), m["polished_aluminium"], bevel=0.0015)
    rounded_box("block", (0.036, 0.022, 0.05), (-0.064, 0.004, 0.0251), 0.003, m["frosted_glass"])
    cylinder("puck", 0.019, 0.011, (-0.042, -0.045, 0.0056), m["soft_touch_plastic"], bevel=0.0035)
    return names


def softbox(name, location, target, width, height, strength, colour=(1, 1, 1)):
    """An emissive card: visible in reflections and in the baked panorama, hidden from the hero camera."""
    material = bpy.data.materials.new(name)
    tree = material.node_tree
    emission = tree.nodes.new("ShaderNodeEmission")
    emission.inputs["Color"].default_value = (*colour, 1)
    emission.inputs["Strength"].default_value = strength
    output = next(n for n in tree.nodes if n.type == "OUTPUT_MATERIAL")
    tree.links.new(emission.outputs[0], output.inputs["Surface"])
    bpy.ops.mesh.primitive_plane_add(size=1, location=location)
    card = bpy.context.object
    card.name = name
    card.scale = (width, height, 1)
    card.rotation_euler = (Vector(target) - card.location).to_track_quat("Z", "Y").to_euler()
    card.data.materials.append(material)
    return card


def stage():
    scene = bpy.context.scene
    studio.gradient_world(scene)
    bpy.ops.mesh.primitive_plane_add(size=30)
    floor = bpy.context.object
    floor.name = "floor"
    material = bpy.data.materials.new("floor")
    bsdf = next(n for n in material.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (0.16, 0.165, 0.175, 1)
    bsdf.inputs["Roughness"].default_value = 0.5
    floor.data.materials.append(material)
    target = (0, 0, 0.07)
    cards = [softbox("key", (-0.45, -0.3, 0.4), target, 0.35, 0.25, 6.0),
             softbox("strip", (0.42, 0.06, 0.16), target, 0.04, 0.5, 9.0, (0.82, 0.89, 1.0)),
             softbox("top", (0.05, 0.1, 0.55), target, 0.5, 0.12, 4.0),
             softbox("front", (0.15, -0.7, 0.3), target, 0.12, 0.3, 1.2, (1.0, 0.95, 0.9))]
    return floor, cards


def camera_for(size):
    scene = bpy.context.scene
    camera = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    camera.data.lens = 85
    camera.location = (0.17, -0.76, 0.25)
    target = (0.004, 0, 0.072)
    studio.look_at(camera, target)
    scene.collection.objects.link(camera)
    scene.camera = camera
    scene.render.resolution_x, scene.render.resolution_y = size, size * 9 // 16
    horizontal = 2 * math.atan(18 / camera.data.lens)
    vertical = 2 * math.atan(math.tan(horizontal / 2) * 9 / 16)
    y_up = lambda v: [v[0], v[2], -v[1]]  # noqa: E731  glTF and Three.js are Y-up
    return camera, {"position": y_up(camera.location), "target": y_up(target), "fov": math.degrees(vertical),
                    "width": size, "height": size * 9 // 16}


def parse(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--out", type=Path, default=Path("out/closeup"))
    parser.add_argument("--size", type=int, default=960, help="width; 16:9")
    parser.add_argument("--samples", type=int, default=96)
    return parser.parse_args(argv)


def main() -> int:
    if bpy is None:
        parse()
        print("error: run this inside Blender", file=sys.stderr)
        return 2
    args = parse(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    args.out.mkdir(parents=True, exist_ok=True)
    out = args.out.resolve()
    presets = core.load_presets()
    presets["frosted_glass"]["thickness_m"] = 0.05  # the block's longest edge; the preset suits a 10 cm ball
    bpy.ops.wm.read_factory_settings(use_empty=True)
    names = build(presets)
    product = [o for o in bpy.context.scene.objects if o.type == "MESH"]

    # Export first, while the scene holds only the product. patch_gltf restores what procedural nodes drop.
    bpy.ops.object.select_all(action="DESELECT")
    build_materials.export_glb(out / "device.glb")
    patch_gltf.patch_file(out / "device.glb", {n: presets[n] for n in names})

    floor, cards = stage()
    camera, info = camera_for(args.size)
    info["floor"] = {"color": [0.16, 0.165, 0.175], "roughness": 0.5}
    (out / "camera.json").write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")

    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = args.samples
    scene.cycles.seed = 7
    scene.cycles.use_denoising = True
    scene.view_settings.view_transform = "Khronos PBR Neutral"
    for card in cards:
        card.visible_camera = False
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(out / "hero.png")
    bpy.ops.render.render(write_still=True)

    # Panorama from the product's position: centre of the image faces +X, matching Three.js equirect UVs.
    for obj in product:
        obj.hide_render = True
    for card in cards:
        card.visible_camera = True
    panorama = bpy.data.objects.new("pano", bpy.data.cameras.new("pano"))
    panorama.data.type = "PANO"
    panorama.data.panorama_type = "EQUIRECTANGULAR"
    panorama.location = (0, 0, 0.07)
    panorama.rotation_euler = (math.pi / 2, 0, -math.pi / 2)
    scene.collection.objects.link(panorama)
    scene.camera = panorama
    scene.render.resolution_x, scene.render.resolution_y = 1024, 512
    scene.cycles.samples = 16
    scene.cycles.use_denoising = False
    scene.render.image_settings.file_format = "HDR"
    scene.render.filepath = str(out / "env.hdr")
    bpy.ops.render.render(write_still=True)
    print(f"wrote hero.png, device.glb, env.hdr and camera.json to {args.out}")
    return 0


if __name__ == "__main__":
    code = main()
    if code:
        sys.exit(code)
