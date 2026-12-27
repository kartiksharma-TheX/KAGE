#!/usr/bin/env python3
"""Measure what Blender's renderer really does with material inputs, using tiny Cycles renders.

    blender -b -t 4 --python-exit-code 1 --python measure_optics.py -- --out out/optics.json

Checks: normal-incidence reflectance against the F0 formula, how base colour tints transmission,
Volume Absorption against the glTF definition of attenuation colour, the direction an anisotropic
highlight stretches, and how view transforms shift the colour of an emissive screen.
Run it after a Blender upgrade; a changed number means a rule in this skill needs checking.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import materials_core as core  # noqa: E402

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = None


def fresh(size=16, samples=256, world=1.0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = False
    scene.cycles.use_adaptive_sampling = False
    scene.cycles.filter_width = 0.01
    scene.render.resolution_x = scene.render.resolution_y = size
    scene.render.resolution_percentage = 100
    scene.world = bpy.data.worlds.new("w")
    background = next(n for n in scene.world.node_tree.nodes if n.type == "BACKGROUND")
    background.inputs["Color"].default_value = (world, world, world, 1)
    camera = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 0.2
    camera.location = (0, 0, 2)
    scene.collection.objects.link(camera)
    scene.camera = camera
    return scene


def pixels(scene, folder: Path, encoded_view: str | None = None):
    """Render and return (width, rows of RGB). Linear EXR unless a view transform is named."""
    settings = scene.render.image_settings
    if encoded_view:
        scene.view_settings.view_transform = encoded_view
        settings.file_format = "PNG"
        settings.color_depth = "16"
        path = folder / "m.png"
    else:
        settings.file_format = "OPEN_EXR"
        settings.color_depth = "32"
        path = folder / "m.exr"
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    image = bpy.data.images.load(str(path), check_existing=False)
    if encoded_view:
        image.colorspace_settings.name = "Non-Color"
    width, height = image.size
    data = list(image.pixels)
    bpy.data.images.remove(image)
    return width, [[data[(y * width + x) * 4:(y * width + x) * 4 + 3] for x in range(width)] for y in range(height)]


def mean(rows):
    flat = [p for row in rows for p in row]
    return [sum(p[i] for p in flat) / len(flat) for i in range(3)]


def principled(**inputs):
    material = bpy.data.materials.new("m")
    bsdf = next(n for n in material.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    for key, value in inputs.items():
        socket = bsdf.inputs[key.replace("_", " ")]
        socket.default_value = (*value, 1) if isinstance(value, (list, tuple)) else value
    return material


def plane(material, size=1.0, z=0.0):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, z))
    bpy.context.object.data.materials.append(material)


def slab(material, thickness):
    bpy.ops.mesh.primitive_cube_add(size=1)
    cube = bpy.context.object
    cube.scale = (1, 1, thickness)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    cube.data.materials.append(material)


def reflectance(folder):
    cases = [
        ("dielectric IOR 1.5", dict(Base_Color=(0, 0, 0), IOR=1.5, Roughness=0.0), core.f0_from_ior(1.5)),
        ("dielectric IOR 1.33", dict(Base_Color=(0, 0, 0), IOR=1.33, Roughness=0.0), core.f0_from_ior(1.33)),
        ("IOR 1.5, Specular IOR Level 0.25", dict(Base_Color=(0, 0, 0), IOR=1.5, Roughness=0.0,
                                                   Specular_IOR_Level=0.25), core.f0_from_ior(1.5) / 2),
        ("metal base 0.6", dict(Base_Color=(0.6, 0.6, 0.6), Metallic=1.0, Roughness=0.0), 0.6),
    ]
    out = []
    for label, inputs, expected in cases:
        scene = fresh()
        plane(principled(**inputs))
        got = mean(pixels(scene, folder)[1])[0]
        out.append({"case": label, "expected": round(expected, 5), "measured": round(got, 5)})
    return out


def transmission(folder):
    scene = fresh()
    slab(principled(Base_Color=(0.5, 0.5, 0.5), IOR=1.0, Roughness=0.0, Transmission_Weight=1.0), 0.05)
    return {"base_colour": 0.5, "surfaces_crossed": 2, "measured_through": round(mean(pixels(scene, folder)[1])[0], 4)}


def absorption(folder):
    target, distance = [0.2, 0.6, 0.9], 0.1

    def render(color, density):
        scene = fresh()
        material = bpy.data.materials.new("v")
        tree = material.node_tree
        tree.nodes.remove(next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED"))
        volume = tree.nodes.new("ShaderNodeVolumeAbsorption")
        volume.inputs["Color"].default_value = (*color, 1)
        volume.inputs["Density"].default_value = density
        output = next(n for n in tree.nodes if n.type == "OUTPUT_MATERIAL")
        tree.links.new(volume.outputs[0], output.inputs["Volume"])
        slab(material, distance)
        return [round(v, 4) for v in mean(pixels(scene, folder)[1])]

    color, density = core.absorption_for_blender(target, distance)
    return {
        "gltf_attenuation_colour": target, "distance_m": distance,
        "copied_straight_into_blender": render(target, 1.0 / distance),
        "expected_if_copied": [round(math.exp(-(1 - c)), 4) for c in target],
        "converted_with_absorption_for_blender": render(color, density),
    }


def anisotropy(folder):
    """Spread of a point-light highlight along and across the tangent (+X on a default plane)."""
    out = {}
    for label, amount, turn in (("isotropic", 0.0, 0.0), ("anisotropy_0.8", 0.8, 0.0), ("rotation_0.25", 0.8, 0.25)):
        scene = fresh(size=96, samples=64, world=0.0)
        scene.camera.data.ortho_scale = 2.0
        material = principled(Base_Color=(0.9, 0.9, 0.9), Metallic=1.0, Roughness=0.25, Anisotropic=amount,
                              Anisotropic_Rotation=turn)
        tree = material.node_tree
        tangent = tree.nodes.new("ShaderNodeTangent")
        tangent.direction_type = "UV_MAP"
        bsdf = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
        tree.links.new(tangent.outputs[0], bsdf.inputs["Tangent"])
        plane(material, size=2.0)
        light = bpy.data.objects.new("l", bpy.data.lights.new("l", "AREA"))
        light.data.shape, light.data.size, light.data.energy = "DISK", 0.05, 20
        light.location = Vector((0, 0, 1.0))
        scene.collection.objects.link(light)
        _, rows = pixels(scene, folder)
        peak = max(p[0] for row in rows for p in row)
        points = [(x, y) for y, row in enumerate(rows) for x, p in enumerate(row) if p[0] > 0.1 * peak]
        cx = sum(p[0] for p in points) / len(points)
        cy = sum(p[1] for p in points) / len(points)
        along = math.sqrt(sum((p[0] - cx) ** 2 for p in points) / len(points))
        across = math.sqrt(sum((p[1] - cy) ** 2 for p in points) / len(points))
        out[label] = {"spread_along_tangent_px": round(along, 2), "spread_across_tangent_px": round(across, 2)}
    return out


def radial_tangent(folder):
    """Which way the Radial / Z tangent points at the +X side of a sphere."""
    scene = fresh(size=16, samples=4, world=0.0)
    material = bpy.data.materials.new("t")
    tree = material.node_tree
    tangent = tree.nodes.new("ShaderNodeTangent")
    tangent.direction_type, tangent.axis = "RADIAL", "Z"
    absolute = tree.nodes.new("ShaderNodeVectorMath")
    absolute.operation = "ABSOLUTE"
    emission = tree.nodes.new("ShaderNodeEmission")
    tree.links.new(tangent.outputs[0], absolute.inputs[0])
    tree.links.new(absolute.outputs[0], emission.inputs["Color"])
    output = next(n for n in tree.nodes if n.type == "OUTPUT_MATERIAL")
    tree.links.new(emission.outputs[0], output.inputs["Surface"])
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.5)
    bpy.context.object.data.materials.append(material)
    camera = scene.camera
    camera.location, camera.rotation_euler = (2, 0, 0), (math.pi / 2, 0, math.pi / 2)
    camera.data.ortho_scale = 0.05
    return {"abs_tangent_xyz_at_plus_x": [round(v, 3) for v in mean(pixels(scene, folder)[1])]}


def screen_colour(folder):
    """An emissive UI colour at strength 1 rendered through each view transform, as 8-bit sRGB."""
    swatches = {"white": "#FFFFFF", "brand_blue": "#1E6BFF", "warm_orange": "#FF7A1A", "mid_grey": "#808080"}
    out = {}
    for label, code in swatches.items():
        row = {"source": code}
        for view in ("Standard", "AgX", "Khronos PBR Neutral"):
            scene = fresh(size=8, samples=4, world=0.0)
            scene.render.dither_intensity = 0.0
            material = principled(Base_Color=(0, 0, 0), Specular_IOR_Level=0.0,
                                  Emission_Color=core.hex_to_linear(code), Emission_Strength=1.0)
            plane(material)
            value = mean(pixels(scene, folder, view)[1])
            row[view] = "#" + "".join(f"{round(min(max(c, 0), 1) * 255):02X}" for c in value)
        out[label] = row
    return out


CHECKS = {"reflectance": reflectance, "transmission": transmission, "absorption": absorption,
          "anisotropy": anisotropy, "radial_tangent": radial_tangent, "screen_colour": screen_colour}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--only", nargs="+", choices=sorted(CHECKS), help="run some checks only")
    parser.add_argument("--out", type=Path, help="write the JSON report here")
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ([] if bpy else sys.argv[1:])
    args = parser.parse_args(argv)
    if bpy is None:
        print("error: run this inside Blender (blender -b --python measure_optics.py)", file=sys.stderr)
        return 2
    report = {"blender": bpy.app.version_string}
    with tempfile.TemporaryDirectory() as temp:
        for name in args.only or CHECKS:
            report[name] = CHECKS[name](Path(temp))
    text = json.dumps(report, indent=2)
    print(text)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    code = main()
    if code:
        sys.exit(code)
