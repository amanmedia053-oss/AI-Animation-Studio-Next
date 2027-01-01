"""Validate generated animation actions by sampling pose changes; never renders."""
import argparse
import sys
from pathlib import Path

import bpy


EXPECTED = {
    "ACT_Idle_Natural": ("chest",),
    "ACT_Walk_Cycle": ("thigh.L", "thigh.R", "upper_arm.L", "upper_arm.R"),
    "ACT_Talk_Performance": ("head", "jaw"),
}


def validate(path: Path):
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()))
    rig = bpy.data.objects.get("Humanoid_Advanced_Rig")
    if rig is None or rig.animation_data is None:
        raise RuntimeError("Animated humanoid rig is missing")

    scene = bpy.context.scene
    checked = 0
    for action_name, bones in EXPECTED.items():
        action = bpy.data.actions.get(action_name)
        if action is None:
            raise RuntimeError(f"Expected action missing: {action_name}")
        rig.animation_data.action = action
        start, end = map(int, action.frame_range)
        if end <= start:
            raise RuntimeError(f"Action has no usable frame range: {action_name}")
        for bone_name in bones:
            bone = rig.pose.bones.get(bone_name)
            if bone is None:
                raise RuntimeError(f"Animated bone missing: {bone_name}")
            scene.frame_set(start)
            first = bone.rotation_euler.copy()
            scene.frame_set(end)
            last = bone.rotation_euler.copy()
            if (last - first).length < 1e-5:
                # Walk cycles can return to the same endpoint; sample midpoint too.
                scene.frame_set((start + end) // 2)
                middle = bone.rotation_euler.copy()
                if max(abs(v) for v in middle) < 1e-5:
                    raise RuntimeError(f"No animated pose detected: {action_name}/{bone_name}")
            checked += 1
        print(f"ACTION_VALIDATED name={action_name} frames={start}-{end}")
    rig.animation_data.action = None
    print(f"ANIMATION_VALIDATION_OK actions={len(EXPECTED)} animated_bones={checked}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="artifacts/character_blockout.blend")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    validate(Path(args.input))
