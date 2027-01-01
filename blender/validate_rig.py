"""Exercise the IK controls and verify that the limb chains respond (no render)."""
import argparse
import sys
from pathlib import Path
import bpy
from mathutils import Vector

def tail_position(rig, bone_name):
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()
    evaluated = rig.evaluated_get(depsgraph)
    bone = evaluated.pose.bones[bone_name]
    return evaluated.matrix_world @ (bone.matrix @ Vector((0.0, bone.bone.length, 0.0)))

def validate(path: Path):
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()))
    rig = bpy.data.objects.get("Humanoid_Advanced_Rig")
    if rig is None:
        raise RuntimeError("Rig asset not found")
    expected_fingers = {"finger." + side + "." + str(n) for side in ("L", "R") for n in range(1, 5)}
    expected_fingers.update({"thumb." + side for side in ("L", "R")})
    missing = expected_fingers.difference(rig.data.bones.keys())
    if missing:
        raise RuntimeError("Finger rig bones missing: " + str(sorted(missing)))
    for side in ("L", "R"):
        for n in range(1, 5):
            obj = bpy.data.objects.get("Hand " + side + " | finger " + str(n))
            if obj is None or ("finger." + side + "." + str(n)) not in {g.name for g in obj.vertex_groups}:
                raise RuntimeError("Finger mesh is not bound to its control: " + side + "/" + str(n))
        thumb = bpy.data.objects.get("Hand " + side + " | thumb")
        if thumb is None or ("thumb." + side) not in {g.name for g in thumb.vertex_groups}:
            raise RuntimeError("Thumb mesh is not bound to its control: " + side)
    print("FINGER_BINDING_VALIDATION_OK controls=10")

    tested = 0
    for side in ("L", "R"):
        for control, chain in ((f"hand_ik.{side}", f"forearm.{side}"), (f"foot_ik.{side}", f"shin.{side}")):
            control_bone = rig.pose.bones.get(control)
            if control_bone is None:
                raise RuntimeError(f"IK control missing: {control}")
            before = tail_position(rig, chain)
            original = control_bone.location.copy()
            control_bone.location.x += 0.12 if side == "L" else -0.12
            bpy.context.view_layer.update()
            after = tail_position(rig, chain)
            control_bone.location = original
            bpy.context.view_layer.update()
            displacement = (after - before).length
            if displacement < 0.015:
                raise RuntimeError(f"IK chain did not respond: {chain}, delta={displacement:.5f}")
            tested += 1
            print(f"IK_CHAIN_RESPONDS {chain} delta={displacement:.4f}")
    if tested != 4:
        raise RuntimeError(f"Expected 4 IK checks, completed {tested}")
    print("IK_POSE_VALIDATION_OK chains=4")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="artifacts/character_blockout.blend")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    validate(Path(args.input))
