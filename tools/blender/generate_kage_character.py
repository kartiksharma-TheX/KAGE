"""
Headless Blender script to generate KAGE's organic shadowed character mesh + basic armature rig.
Run via: blender --background --python tools/blender/generate_kage_character.py
Exports: Assets/Art/Characters/KAGE/KAGE_Figure.fbx
"""
import os
import bpy

OUT_DIR = "Assets/Art/Characters/KAGE"
OUT_FBX = os.path.join(OUT_DIR, "KAGE_Figure.fbx")


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def add_subsurf_smooth(obj, levels=2):
    mod = obj.modifiers.new(name="Subsurf", type="SUBSURF")
    mod.levels = levels
    mod.render_levels = levels
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.shade_smooth()


def make_material(name, color, roughness=0.55):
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
    add_subsurf_smooth(obj, subsurf)
    return obj


def build_kage():
    clear_scene()
    os.makedirs(OUT_DIR, exist_ok=True)

    coat_mat = make_material("Mat_KAGE_WetCoat", (0.02, 0.022, 0.03), roughness=0.35)
    skin_mat = make_material("Mat_KAGE_ShadowSkin", (0.012, 0.012, 0.018), roughness=0.65)
    hair_mat = make_material("Mat_KAGE_Hair", (0.008, 0.008, 0.012), roughness=0.45)

    parts = []
    # Flared wet lower coat
    parts.append(add_part(
        "KAGE_Coat",
        lambda **kw: bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.42, radius2=0.22, depth=1.25, **kw),
        loc=(0.0, 0.0, 0.64), scale=(1.05, 0.85, 1.0), mat=coat_mat, subsurf=2
    ))
    # Elongated torso
    parts.append(add_part(
        "KAGE_Torso",
        lambda **kw: bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=0.24, **kw),
        loc=(0.0, 0.0, 1.42), scale=(1.05, 0.72, 1.55), mat=coat_mat, subsurf=2
    ))
    # Hunched shoulders
    parts.append(add_part(
        "KAGE_Shoulders",
        lambda **kw: bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=0.22, **kw),
        loc=(0.0, 0.02, 1.66), scale=(1.45, 0.72, 0.45), mat=coat_mat, subsurf=2
    ))
    # Neck
    parts.append(add_part(
        "KAGE_Neck",
        lambda **kw: bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.065, depth=0.20, **kw),
        loc=(0.0, 0.03, 1.82), scale=(1.0, 1.0, 1.0), mat=skin_mat, subsurf=1
    ))
    # Slightly tilted organic head
    parts.append(add_part(
        "KAGE_Head",
        lambda **kw: bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=0.145, **kw),
        loc=(0.0, 0.05, 2.02), scale=(0.92, 0.96, 1.18), mat=skin_mat, rot=(0.08, 0.14, 0.0), subsurf=2
    ))
    # Draped dark hair hood
    parts.append(add_part(
        "KAGE_Hair",
        lambda **kw: bpy.ops.mesh.primitive_cone_add(vertices=20, radius1=0.20, radius2=0.11, depth=0.46, **kw),
        loc=(0.0, 0.01, 1.98), scale=(0.98, 1.05, 1.0), mat=hair_mat, rot=(0.08, 0.14, 0.0), subsurf=2
    ))
    # Elongated arms
    for side, sign in (("L", -1.0), ("R", 1.0)):
        parts.append(add_part(
            f"KAGE_Arm_{side}",
            lambda **kw: bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.055, depth=0.95, **kw),
            loc=(sign * 0.30, 0.02, 1.18), scale=(1.0, 1.0, 1.0), mat=coat_mat, rot=(0.05, sign * 0.08, 0.0), subsurf=2
        ))
        parts.append(add_part(
            f"KAGE_Hand_{side}",
            lambda **kw: bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=0.048, **kw),
            loc=(sign * 0.33, 0.03, 0.68), scale=(0.8, 0.6, 1.55), mat=skin_mat, subsurf=1
        ))

    # Join all parts into one clean mesh
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    mesh_obj = bpy.context.active_object
    mesh_obj.name = "KAGE_Figure"

    # Basic armature rig
    bpy.ops.object.armature_add(location=(0.0, 0.0, 0.0))
    arm = bpy.context.active_object
    arm.name = "KAGE_Armature"

    mesh_obj.select_set(True)
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.parent_set(type="ARMATURE_AUTO")

    bpy.ops.export_scene.fbx(
        filepath=OUT_FBX,
        use_selection=True,
        apply_unit_scale=True,
        bake_space_transform=True,
        add_leaf_bones=False,
    )
    size_bytes = os.path.getsize(OUT_FBX)
    print(f"[KAGE-BLENDER] Exported {OUT_FBX} ({size_bytes} bytes, verts={len(mesh_obj.data.vertices)})")


if __name__ == "__main__":
    build_kage()
