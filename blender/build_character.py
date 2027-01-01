"""Build a simple rigged humanoid blockout .blend asset; does not render."""
import argparse
import sys
from pathlib import Path


def build(output: Path) -> None:
    import bpy
    from mathutils import Vector
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    parts = [("Torso",(0,0,1.45),(0.38,0.24,0.58)),("Head",(0,0,2.25),(0.25,0.23,0.29)),("LeftUpperArm",(-0.52,0,1.55),(0.14,0.14,0.39)),("RightUpperArm",(0.52,0,1.55),(0.14,0.14,0.39)),("LeftThigh",(-0.18,0,0.72),(0.18,0.19,0.42)),("RightThigh",(0.18,0,0.72),(0.18,0.19,0.42)),("LeftShin",(-0.18,0,0.25),(0.14,0.15,0.30)),("RightShin",(0.18,0,0.25),(0.14,0.15,0.30))]
    for name, location, scale in parts:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, location=location)
        obj = bpy.context.object
        obj.name = name
        obj.scale = scale
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    data = bpy.data.armatures.new("HumanoidRig")
    rig = bpy.data.objects.new("HumanoidRig", data)
    bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    root = data.edit_bones.new("root")
    root.head, root.tail = Vector((0,0,0)), Vector((0,0,0.8))
    spine = data.edit_bones.new("spine")
    spine.head, spine.tail, spine.parent = root.tail, Vector((0,0,1.9)), root
    head = data.edit_bones.new("head")
    head.head, head.tail, head.parent = spine.tail, Vector((0,0,2.45)), spine
    bpy.ops.object.mode_set(mode="OBJECT")
    output.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(output.resolve()))
    print("CHARACTER_ASSET_SAVED:", output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="artifacts/character_blockout.blend")
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    args = parser.parse_args(argv)
    build(Path(args.output))
