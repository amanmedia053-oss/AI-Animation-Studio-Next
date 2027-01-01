"""Upgrade the generated humanoid with animator-friendly IK controls."""
import argparse
import sys
from pathlib import Path
import bpy

def enhance(path: Path):
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()))
    rig = bpy.data.objects.get("Humanoid_Advanced_Rig")
    if rig is None or rig.type != "ARMATURE":
        raise RuntimeError("Humanoid_Advanced_Rig armature is missing")
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    definitions = {
        "hand_ik.L": ((-0.91, 0, 1.04), (-0.91, 0, 1.18)),
        "hand_ik.R": ((0.91, 0, 1.04), (0.91, 0, 1.18)),
        "foot_ik.L": ((-0.22, -0.22, 0.07), (-0.22, -0.22, 0.20)),
        "foot_ik.R": ((0.22, -0.22, 0.07), (0.22, -0.22, 0.20)),
        "arm_pole.L": ((-0.9, 0.55, 1.35), (-0.9, 0.55, 1.48)),
        "arm_pole.R": ((0.9, 0.55, 1.35), (0.9, 0.55, 1.48)),
        "leg_pole.L": ((-0.65, 0.45, 0.48), (-0.65, 0.45, 0.61)),
        "leg_pole.R": ((0.65, 0.45, 0.48), (0.65, 0.45, 0.61)),
    }
    for name, (head, tail) in definitions.items():
        if name not in rig.data.edit_bones:
            bone = rig.data.edit_bones.new(name)
            bone.head, bone.tail = head, tail
            bone.parent = rig.data.edit_bones["root"]
            bone.use_deform = False
    bpy.ops.object.mode_set(mode="OBJECT")
    for side in ("L", "R"):
        for bone_name, target, pole, label in (
            (f"forearm.{side}", f"hand_ik.{side}", f"arm_pole.{side}", "Arm"),
            (f"shin.{side}", f"foot_ik.{side}", f"leg_pole.{side}", "Leg"),
        ):
            pose_bone = rig.pose.bones.get(bone_name)
            if pose_bone is None:
                raise RuntimeError(f"Required deform bone missing: {bone_name}")
            for old in list(pose_bone.constraints):
                if old.type == "IK" and old.name == f"{label} IK {side}":
                    pose_bone.constraints.remove(old)
            constraint = pose_bone.constraints.new("IK")
            constraint.name = f"{label} IK {side}"
            constraint.target = rig
            constraint.subtarget = target
            constraint.pole_target = rig
            constraint.pole_subtarget = pole
            constraint.chain_count = 2
            constraint.use_stretch = False
    count = sum(1 for p in rig.pose.bones for c in p.constraints if c.type == "IK")
    if count != 4:
        raise RuntimeError(f"Expected four IK chains, got {count}")
    bpy.ops.wm.save_as_mainfile(filepath=str(path.resolve()))
    print(f"RIG_ENHANCEMENT_OK bones={len(rig.data.bones)} ik_chains={count}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="artifacts/character_blockout.blend")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    enhance(Path(args.input))
