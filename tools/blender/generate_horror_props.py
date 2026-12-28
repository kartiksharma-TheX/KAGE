"""
Headless Blender 5.0 script to generate high-detail Japanese horror hero props.
Exports smooth, subdivided Wavefront OBJ meshes to Assets/Art/Props/:
  - Shrine_Torii.obj
  - Stone_Lantern_Toro.obj
  - Mirror_OrnateFrame.obj
"""
import os
import bpy

OUT_DIR = "Assets/Art/Props"


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_mat(name, color, roughness=0.65):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Roughness"].default_value = roughness
    return mat


def add_part(name, prim_fn, loc, scale, mat, rot=(0, 0, 0), subsurf=2):
    prim_fn(location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(scale=True, rotation=True)
    if mat:
        obj.data.materials.append(mat)
    mod = obj.modifiers.new(name="Subsurf", type="SUBSURF")
    mod.levels = subsurf
    mod.render_levels = subsurf
    bpy.ops.object.shade_smooth()
    return obj


def join_and_export(parts, filename):
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    obj = bpy.context.active_object
    path = os.path.join(OUT_DIR, filename)
    bpy.ops.wm.obj_export(filepath=path)
    sz = os.path.getsize(path)
    print(f"[KAGE-BLENDER] Exported {path} ({sz} bytes, verts={len(obj.data.vertices)})")


def build_torii():
    clear_scene()
    wood = make_mat("Mat_Torii_AgedWood", (0.18, 0.05, 0.04), roughness=0.72)
    stone = make_mat("Mat_Torii_StoneBase", (0.16, 0.16, 0.17), roughness=0.88)
    parts = []
    for sign in (-1.0, 1.0):
        # Stone plinth base
        parts.append(add_part(
            f"Base_{sign}",
            lambda **kw: bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.34, depth=0.55, **kw),
            loc=(sign * 2.1, 0.0, 0.275), scale=(1.0, 1.0, 1.0), mat=stone, subsurf=1
        ))
        # Tapered pillar
        parts.append(add_part(
            f"Pillar_{sign}",
            lambda **kw: bpy.ops.mesh.primitive_cone_add(vertices=20, radius1=0.26, radius2=0.20, depth=4.4, **kw),
            loc=(sign * 2.1, 0.0, 2.5), scale=(1.0, 1.0, 1.0), mat=wood, subsurf=2
        ))
    # Lower crossbeam (nuki)
    parts.append(add_part(
        "Nuki",
        lambda **kw: bpy.ops.mesh.primitive_cube_add(size=1.0, **kw),
        loc=(0.0, 0.0, 3.65), scale=(5.4, 0.22, 0.26), mat=wood, subsurf=2
    ))
    # Upper lintel (kasagi)
    parts.append(add_part(
        "Kasagi",
        lambda **kw: bpy.ops.mesh.primitive_cube_add(size=1.0, **kw),
        loc=(0.0, 0.0, 4.65), scale=(6.3, 0.50, 0.34), mat=wood, subsurf=2
    ))
    # Central plaque (gakuzuka)
    parts.append(add_part(
        "Plaque",
        lambda **kw: bpy.ops.mesh.primitive_cube_add(size=1.0, **kw),
        loc=(0.0, 0.0, 4.15), scale=(0.62, 0.16, 0.78), mat=stone, subsurf=2
    ))
    join_and_export(parts, "Shrine_Torii.obj")


def build_stone_lantern():
    clear_scene()
    stone = make_mat("Mat_Toro_Stone", (0.20, 0.20, 0.21), roughness=0.9)
    parts = [
        add_part("Base", lambda **kw: bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.45, depth=0.22, **kw),
                 loc=(0, 0, 0.11), scale=(1, 1, 1), mat=stone, subsurf=1),
        add_part("Shaft", lambda **kw: bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.20, radius2=0.14, depth=0.95, **kw),
                 loc=(0, 0, 0.68), scale=(1, 1, 1), mat=stone, subsurf=2),
        add_part("Tray", lambda **kw: bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.38, depth=0.16, **kw),
                 loc=(0, 0, 1.22), scale=(1, 1, 1), mat=stone, subsurf=1),
        add_part("Firebox", lambda **kw: bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.24, depth=0.42, **kw),
                 loc=(0, 0, 1.50), scale=(1, 1, 1), mat=stone, subsurf=1),
        add_part("Roof", lambda **kw: bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.58, radius2=0.16, depth=0.36, **kw),
                 loc=(0, 0, 1.88), scale=(1, 1, 1), mat=stone, subsurf=2),
        add_part("Finial", lambda **kw: bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.09, **kw),
                 loc=(0, 0, 2.12), scale=(1, 1, 1.25), mat=stone, subsurf=1),
    ]
    join_and_export(parts, "Stone_Lantern_Toro.obj")


def build_mirror_frame():
    clear_scene()
    frame_mat = make_mat("Mat_Mirror_AntiqueBronze", (0.14, 0.11, 0.08), roughness=0.42)
    parts = [
        add_part("Left", lambda **kw: bpy.ops.mesh.primitive_cube_add(size=1.0, **kw),
                 loc=(-1.48, 0.0, 0.0), scale=(0.22, 0.20, 2.25), mat=frame_mat, subsurf=2),
        add_part("Right", lambda **kw: bpy.ops.mesh.primitive_cube_add(size=1.0, **kw),
                 loc=(1.48, 0.0, 0.0), scale=(0.22, 0.20, 2.25), mat=frame_mat, subsurf=2),
        add_part("Top", lambda **kw: bpy.ops.mesh.primitive_cube_add(size=1.0, **kw),
                 loc=(0.0, 0.0, 1.12), scale=(3.20, 0.22, 0.24), mat=frame_mat, subsurf=2),
        add_part("Bottom", lambda **kw: bpy.ops.mesh.primitive_cube_add(size=1.0, **kw),
                 loc=(0.0, 0.0, -1.12), scale=(3.20, 0.24, 0.24), mat=frame_mat, subsurf=2),
        add_part("Crest", lambda **kw: bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.22, **kw),
                 loc=(0.0, 0.0, 1.32), scale=(1.8, 0.5, 0.65), mat=frame_mat, subsurf=2),
    ]
    join_and_export(parts, "Mirror_OrnateFrame.obj")


if __name__ == "__main__":
    os.makedirs(OUT_DIR, exist_ok=True)
    build_torii()
    build_stone_lantern()
    build_mirror_frame()
