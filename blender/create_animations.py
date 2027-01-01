"""Create reusable procedural idle, walk and talk actions (no rendering)."""
import argparse
import math
import sys
from pathlib import Path

import bpy


def key_pose(rig, frame, values):
    for bone_name, rotation in values.items():
        bone = rig.pose.bones.get(bone_name)
        if bone is None:
            raise RuntimeError(f"Animation bone missing: {bone_name}")
        bone.rotation_mode = "XYZ"
        bone.rotation_euler = rotation
        bone.keyframe_insert(data_path="rotation_euler", frame=frame, group=bone_name)


def make_action(rig, name, frames):
    if rig.animation_data is None:
        rig.animation_data_create()
    action = bpy.data.actions.new(name)
    # Keep reusable actions in the .blend even while no action is actively assigned.
    action.use_fake_user = True
    rig.animation_data.action = action
    for frame, pose in frames:
        key_pose(rig, frame, pose)
    # Smooth interpolation and cyclic repetition make actions reusable.
    anim = rig.animation_data
    for curve in getattr(action, "fcurves", []):
        for point in curve.keyframe_points:
            point.interpolation = "BEZIER"
        modifier = curve.modifiers.new("CYCLES")
        modifier.mode_before = "REPEAT"
        modifier.mode_after = "REPEAT"
    return action


def build(path: Path):
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()))
    rig = bpy.data.objects.get("Humanoid_Advanced_Rig")
    if rig is None:
        raise RuntimeError("Humanoid_Advanced_Rig is missing")

    # Idle: subtle breathing and a restrained head/torso micro-sway.
    make_action(rig, "ACT_Idle_Natural", [
        (1, {"spine": (0.00, 0.000, 0.000), "chest": (0.015, 0, 0), "head": (0, 0.012, 0)}),
        (12, {"spine": (-0.012, 0.000, 0.000), "chest": (-0.025, 0, 0), "head": (0, -0.010, 0)}),
        (24, {"spine": (0.00, 0.000, 0.000), "chest": (0.015, 0, 0), "head": (0, 0.012, 0)}),
    ])

    # Walk: alternating leg/arm counter-swing and a small pelvis weight shift.
    make_action(rig, "ACT_Walk_Cycle", [
        (1, {"thigh.L": (0.34, 0, 0), "thigh.R": (-0.34, 0, 0),
             "shin.L": (-0.10, 0, 0), "shin.R": (0.42, 0, 0),
             "upper_arm.L": (-0.22, 0, 0), "upper_arm.R": (0.22, 0, 0),
             "pelvis": (0, 0.025, 0)}),
        (7, {"thigh.L": (0, 0, 0), "thigh.R": (0, 0, 0),
             "shin.L": (0.34, 0, 0), "shin.R": (0.34, 0, 0),
             "upper_arm.L": (0, 0, 0), "upper_arm.R": (0, 0, 0),
             "pelvis": (0, -0.025, 0)}),
        (13, {"thigh.L": (-0.34, 0, 0), "thigh.R": (0.34, 0, 0),
              "shin.L": (0.42, 0, 0), "shin.R": (-0.10, 0, 0),
              "upper_arm.L": (0.22, 0, 0), "upper_arm.R": (-0.22, 0, 0),
              "pelvis": (0, 0.025, 0)}),
        (19, {"thigh.L": (0, 0, 0), "thigh.R": (0, 0, 0),
              "shin.L": (0.34, 0, 0), "shin.R": (0.34, 0, 0),
              "upper_arm.L": (0, 0, 0), "upper_arm.R": (0, 0, 0),
              "pelvis": (0, -0.025, 0)}),
        (25, {"thigh.L": (0.34, 0, 0), "thigh.R": (-0.34, 0, 0),
              "shin.L": (-0.10, 0, 0), "shin.R": (0.42, 0, 0),
              "upper_arm.L": (-0.22, 0, 0), "upper_arm.R": (0.22, 0, 0),
              "pelvis": (0, 0.025, 0)}),
    ])

    # Talk: restrained head gestures and jaw movement; audio-driven timing is a later stage.
    make_action(rig, "ACT_Talk_Performance", [
        (1, {"head": (0.015, 0.010, 0), "jaw": (0.06, 0, 0), "chest": (0.01, 0, 0)}),
        (6, {"head": (-0.025, -0.012, 0.008), "jaw": (0.20, 0, 0), "chest": (-0.01, 0, 0)}),
        (11, {"head": (0.010, 0.014, -0.006), "jaw": (0.02, 0, 0), "chest": (0.01, 0, 0)}),
        (16, {"head": (-0.012, -0.008, 0), "jaw": (0.14, 0, 0), "chest": (-0.01, 0, 0)}),
        (21, {"head": (0.015, 0.010, 0), "jaw": (0.06, 0, 0), "chest": (0.01, 0, 0)}),
    ])

    rig.animation_data.action = None
    bpy.ops.wm.save_as_mainfile(filepath=str(path.resolve()))
    print("PROCEDURAL_ACTIONS_CREATED actions=3 names=ACT_Idle_Natural,ACT_Walk_Cycle,ACT_Talk_Performance")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="artifacts/character_blockout.blend")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    build(Path(args.input))
