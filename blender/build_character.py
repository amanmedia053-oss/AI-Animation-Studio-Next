"""Build a detailed, bone-driven humanoid character asset without rendering."""
import argparse
import sys
from pathlib import Path

import bpy
from mathutils import Vector


BONES = [
    ("root", (0, 0, 0), (0, 0, 0.35), None),
    ("pelvis", (0, 0, 0.78), (0, 0, 1.08), "root"),
    ("spine", (0, 0, 1.02), (0, 0, 1.48), "pelvis"),
    ("chest", (0, 0, 1.42), (0, 0, 1.78), "spine"),
    ("neck", (0, 0, 1.76), (0, 0, 1.98), "chest"),
    ("head", (0, 0, 1.94), (0, 0, 2.48), "neck"),
    ("upper_arm.L", (-0.34, 0, 1.66), (-0.69, 0, 1.35), "chest"),
    ("forearm.L", (-0.69, 0, 1.35), (-0.91, 0, 1.04), "upper_arm.L"),
    ("hand.L", (-0.91, 0, 1.04), (-1.02, 0, 0.98), "forearm.L"),
    ("upper_arm.R", (0.34, 0, 1.66), (0.69, 0, 1.35), "chest"),
    ("forearm.R", (0.69, 0, 1.35), (0.91, 0, 1.04), "upper_arm.R"),
    ("hand.R", (0.91, 0, 1.04), (1.02, 0, 0.98), "forearm.R"),
    ("thigh.L", (-0.19, 0, 0.88), (-0.22, 0, 0.48), "pelvis"),
    ("shin.L", (-0.22, 0, 0.48), (-0.22, 0, 0.12), "thigh.L"),
    ("foot.L", (-0.22, 0, 0.12), (-0.22, -0.22, 0.07), "shin.L"),
    ("thigh.R", (0.19, 0, 0.88), (0.22, 0, 0.48), "pelvis"),
    ("shin.R", (0.22, 0, 0.48), (0.22, 0, 0.12), "thigh.R"),
    ("foot.R", (0.22, 0, 0.12), (0.22, -0.22, 0.07), "shin.R"),
]


def material(name, color, roughness=0.62, metallic=0.0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    return mat


def bind_to_bone(obj, rig, bone_name):
    group = obj.vertex_groups.new(name=bone_name)
    if obj.type == "MESH" and obj.data.vertices:
        group.add([v.index for v in obj.data.vertices], 1.0, "REPLACE")
    modifier = obj.modifiers.new("Character Deformation", "ARMATURE")
    modifier.object = rig


def ellipsoid(name, location, scale, mat, rig, bone):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    bind_to_bone(obj, rig, bone)
    for poly in obj.data.polygons:
        poly.use_smooth = True
    return obj


def segment(name, start, end, radius, mat, rig, bone, radius_y=None):
    a, b = Vector(start), Vector(end)
    direction = b - a
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=24, radius=radius, depth=direction.length,
        location=(a + b) * 0.5
    )
    obj = bpy.context.object
    obj.name = name
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = direction.to_track_quat("Z", "Y")
    if radius_y is not None:
        obj.scale.y = radius_y / radius
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    bind_to_bone(obj, rig, bone)
    for poly in obj.data.polygons:
        poly.use_smooth = True
    return obj


def build(output: Path):
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)

    skin = material("Skin | warm natural", (0.52, 0.29, 0.20), 0.48)
    shirt = material("Clothing | deep navy", (0.025, 0.075, 0.16), 0.72)
    trousers = material("Clothing | charcoal", (0.055, 0.065, 0.08), 0.78)
    shoes = material("Footwear | leather", (0.025, 0.022, 0.02), 0.38)
    white = material("Eyes | ivory", (0.82, 0.82, 0.76), 0.28)
    iris = material("Eyes | dark brown", (0.075, 0.035, 0.018), 0.24)
    detail = material("Face | detail", (0.19, 0.075, 0.045), 0.58)

    arm_data = bpy.data.armatures.new("Humanoid_Advanced_Rig")
    rig = bpy.data.objects.new("Humanoid_Advanced_Rig", arm_data)
    bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    edit_bones = {}
    for name, head, tail, parent in BONES:
        bone = arm_data.edit_bones.new(name)
        bone.head, bone.tail = head, tail
        edit_bones[name] = bone
        if parent:
            bone.parent = edit_bones[parent]
            bone.use_connect = (Vector(head) - Vector(edit_bones[parent].tail)).length < 0.001
    bpy.ops.object.mode_set(mode="OBJECT")
    rig.show_in_front = True
    rig.display_type = "WIRE"

    # Torso, pelvis and neck.
    ellipsoid("Body | pelvis", (0, 0, 0.91), (0.31, 0.19, 0.24), trousers, rig, "pelvis")
    ellipsoid("Body | shirt torso", (0, 0.0, 1.48), (0.39, 0.22, 0.48), shirt, rig, "spine")
    ellipsoid("Body | chest", (0, 0.0, 1.66), (0.40, 0.225, 0.25), shirt, rig, "chest")
    segment("Body | neck", (0, 0, 1.78), (0, 0, 2.02), 0.105, skin, rig, "neck", 0.9)
    ellipsoid("Head | skull", (0, 0, 2.20), (0.255, 0.225, 0.31), skin, rig, "head")
    ellipsoid("Head | jaw", (0, -0.018, 2.055), (0.205, 0.19, 0.16), skin, rig, "head")

    # Arms, hands and individual fingers.
    for side, sign in (("L", -1), ("R", 1)):
        segment(f"Arm {side} | upper", (sign*0.34, 0, 1.66), (sign*0.69, 0, 1.35), 0.125, shirt, rig, f"upper_arm.{side}", 0.9)
        ellipsoid(f"Arm {side} | elbow", (sign*0.69, 0, 1.35), (0.12, 0.115, 0.12), skin, rig, f"forearm.{side}")
        segment(f"Arm {side} | forearm", (sign*0.69, 0, 1.35), (sign*0.91, 0, 1.04), 0.085, skin, rig, f"forearm.{side}", 0.88)
        ellipsoid(f"Hand {side} | palm", (sign*0.96, -0.005, 0.99), (0.105, 0.055, 0.13), skin, rig, f"hand.{side}")
        for finger in range(4):
            x = sign * (0.89 + finger * 0.045)
            segment(f"Hand {side} | finger {finger+1}", (x, -0.018, 0.94), (x, -0.025, 0.86), 0.014, skin, rig, f"hand.{side}")
        segment(f"Hand {side} | thumb", (sign*0.89, -0.02, 1.02), (sign*0.84, -0.035, 0.96), 0.019, skin, rig, f"hand.{side}")

    # Legs and footwear.
    for side, sign in (("L", -1), ("R", 1)):
        ellipsoid(f"Leg {side} | thigh", (sign*0.20, 0, 0.69), (0.17, 0.17, 0.30), trousers, rig, f"thigh.{side}")
        ellipsoid(f"Leg {side} | knee", (sign*0.22, 0, 0.47), (0.135, 0.14, 0.13), trousers, rig, f"shin.{side}")
        segment(f"Leg {side} | shin", (sign*0.22, 0, 0.46), (sign*0.22, 0, 0.12), 0.105, trousers, rig, f"shin.{side}", 0.9)
        ellipsoid(f"Shoe {side}", (sign*0.22, -0.105, 0.075), (0.13, 0.23, 0.085), shoes, rig, f"foot.{side}")

    # Facial features, placed on the front (-Y) side.
    for side, x in (("L", -0.095), ("R", 0.095)):
        ellipsoid(f"Face | eye white {side}", (x, -0.205, 2.245), (0.052, 0.025, 0.034), white, rig, "head")
        ellipsoid(f"Face | iris {side}", (x, -0.229, 2.245), (0.021, 0.012, 0.024), iris, rig, "head")
        segment(f"Face | eyebrow {side}", (x-0.045, -0.213, 2.30), (x+0.045, -0.213, 2.31), 0.012, detail, rig, "head")
        ellipsoid(f"Face | ear {side}", (x*2.55, 0, 2.17), (0.045, 0.055, 0.075), skin, rig, "head")
    ellipsoid("Face | nose", (0, -0.235, 2.17), (0.043, 0.055, 0.075), skin, rig, "head")
    segment("Face | mouth", (-0.055, -0.218, 2.075), (0.055, -0.218, 2.075), 0.009, detail, rig, "head")

    output.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(output.resolve()))
    mesh_count = sum(1 for obj in bpy.data.objects if obj.type == "MESH")
    bone_count = len(arm_data.bones)
    print(f"CHARACTER_ASSET_SAVED meshes={mesh_count} bones={bone_count} path={output}")
    if mesh_count < 30 or bone_count < 18:
        raise RuntimeError("Character asset failed structural completeness checks")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="artifacts/character_blockout.blend")
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    args = parser.parse_args(argv)
    build(Path(args.output))
