"""Give each modeled finger an independently deforming rig bone."""
import argparse
import sys
from pathlib import Path
import bpy

def upgrade(path: Path):
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()))
    rig = bpy.data.objects.get("Humanoid_Advanced_Rig")
    if rig is None:
        raise RuntimeError("Character armature is missing")
    definitions = {}
    for side, sign in (("L", -1), ("R", 1)):
        for finger in range(4):
            x = sign * (0.89 + finger * 0.045)
            definitions[f"finger.{side}.{finger+1}"] = ((x, -0.018, 0.94), (x, -0.025, 0.86), f"hand.{side}")
        definitions[f"thumb.{side}"] = ((sign*0.89, -0.02, 1.02), (sign*0.84, -0.035, 0.96), f"hand.{side}")
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    for name, (head, tail, parent_name) in definitions.items():
        if name not in rig.data.edit_bones:
            bone = rig.data.edit_bones.new(name)
            bone.head, bone.tail = head, tail
            bone.parent = rig.data.edit_bones[parent_name]
            bone.use_deform = True
    bpy.ops.object.mode_set(mode="OBJECT")
    bound = 0
    for side in ("L", "R"):
        for finger in range(4):
            name = f"Hand {side} | finger {finger+1}"
            bone_name = f"finger.{side}.{finger+1}"
            obj = bpy.data.objects.get(name)
            if obj is None or obj.type != "MESH":
                raise RuntimeError(f"Finger geometry missing: {name}")
            for group in list(obj.vertex_groups):
                obj.vertex_groups.remove(group)
            group = obj.vertex_groups.new(name=bone_name)
            group.add([v.index for v in obj.data.vertices], 1.0, "REPLACE")
            bound += 1
        name = f"Hand {side} | thumb"
        obj = bpy.data.objects.get(name)
        if obj is None or obj.type != "MESH":
            raise RuntimeError(f"Thumb geometry missing: {name}")
        for group in list(obj.vertex_groups):
            obj.vertex_groups.remove(group)
        group = obj.vertex_groups.new(name=f"thumb.{side}")
        group.add([v.index for v in obj.data.vertices], 1.0, "REPLACE")
        bound += 1
    if bound != 10:
        raise RuntimeError(f"Expected 10 finger mesh bindings, got {bound}")
    bpy.ops.wm.save_as_mainfile(filepath=str(path.resolve()))
    print(f"FINGER_RIG_OK independent_controls={bound} total_bones={len(rig.data.bones)}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="artifacts/character_blockout.blend")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    upgrade(Path(args.input))
