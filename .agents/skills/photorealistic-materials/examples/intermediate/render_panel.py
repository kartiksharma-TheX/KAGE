#!/usr/bin/env python3
"""Load a texture set on a bevelled plate under the look-development rig, render it and export GLB.

    blender -b -t 4 --python-exit-code 1 --python render_panel.py -- --textures out/panel --out out/render
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import build_materials  # noqa: E402
import load_texture_set  # noqa: E402
import render_material_balls as studio  # noqa: E402

try:
    import bpy
except ImportError:
    bpy = None


def parse(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--textures", type=Path, default=Path("out/panel"))
    parser.add_argument("--out", type=Path, default=Path("out/render"))
    parser.add_argument("--samples", type=int, default=64)
    return parser.parse_args(argv)


def main() -> int:
    if bpy is None:
        parse()
        print("error: run this inside Blender", file=sys.stderr)
        return 2
    args = parse(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    args.out.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    material, report = load_texture_set.load_material(args.textures, "painted_steel", ao="ignore",
                                                      bump_distance=0.0)
    bpy.ops.mesh.primitive_cube_add(size=1)
    plate = bpy.context.object
    plate.name = "plate"
    plate.scale = (0.092, 0.092, 0.01)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    # Give the front face the whole texture; the default cube unwrap uses only a sixth of it.
    uv = plate.data.uv_layers.active.data
    for polygon in plate.data.polygons:
        axes = sorted(range(3), key=lambda i: abs(polygon.normal[i]))[:2]
        axes.sort()
        for loop in polygon.loop_indices:
            co = plate.data.vertices[plate.data.loops[loop].vertex_index].co
            uv[loop].uv = tuple(co[a] / 0.092 + 0.5 for a in axes)
    bevel = plate.modifiers.new("bevel", "BEVEL")
    bevel.width, bevel.segments = 0.002, 4
    bpy.ops.object.shade_smooth()
    plate.data.materials.append(material)

    build_materials.export_glb(args.out / "panel.glb")
    plate.rotation_euler = (math.radians(68), 0, math.radians(-14))
    plate.location = (0, 0, 0.047)
    studio.rig(560, args.samples, "Khronos PBR Neutral")
    scene = bpy.context.scene
    scene.render.resolution_y = 420
    scene.render.filepath = str((args.out / "panel.png").resolve())
    bpy.ops.render.render(write_still=True)
    print(json.dumps({"maps": report}, indent=2))
    return 0


if __name__ == "__main__":
    code = main()
    if code:
        sys.exit(code)
