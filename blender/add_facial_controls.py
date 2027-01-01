"""Add facial animation controls and phoneme-ready shape keys."""
import argparse
import sys
from pathlib import Path
import bpy

def add_key(obj, name, transform):
    if obj.data.shape_keys and name in obj.data.shape_keys.key_blocks:
        return
    basis = obj.shape_key_add(name="Basis", from_mix=False) if not obj.data.shape_keys else obj.data.shape_keys.key_blocks["Basis"]
    key = obj.shape_key_add(name=name, from_mix=False)
    for index, vertex in enumerate(basis.data):
        key.data[index].co = transform(vertex.co.copy())

def build(path: Path):
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()))
    rig = bpy.data.objects.get("Humanoid_Advanced_Rig")
    if rig is None:
        raise RuntimeError("Character rig missing")
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    face_bones = {
        "jaw": ((0, -0.02, 2.08), (0, -0.02, 2.00), "head"),
        "eye.L": ((-0.095, -0.16, 2.245), (-0.095, -0.25, 2.245), "head"),
        "eye.R": ((0.095, -0.16, 2.245), (0.095, -0.25, 2.245), "head"),
    }
    for name, (head, tail, parent) in face_bones.items():
        if name not in rig.data.edit_bones:
            bone = rig.data.edit_bones.new(name)
            bone.head, bone.tail = head, tail
            bone.parent = rig.data.edit_bones[parent]
            bone.use_deform = False
    bpy.ops.object.mode_set(mode="OBJECT")
    mouth = bpy.data.objects.get("Face | mouth")
    if mouth is None:
        raise RuntimeError("Mouth mesh missing")
    add_key(mouth, "viseme_A", lambda p: (p.x, p.y * 1.8, p.z))
    add_key(mouth, "viseme_O", lambda p: (p.x * 0.65, p.y * 2.0, p.z))
    add_key(mouth, "viseme_M", lambda p: (p.x, p.y * 0.25, p.z))
    for side in ("L", "R"):
        eye = bpy.data.objects.get("Face | eye white " + side)
        iris = bpy.data.objects.get("Face | iris " + side)
        if eye is None or iris is None:
            raise RuntimeError("Eye geometry missing for " + side)
        add_key(eye, "blink", lambda p: (p.x, p.y, p.z * 0.08))
        add_key(iris, "blink", lambda p: (p.x, p.y, p.z * 0.08))
    required = {"viseme_A", "viseme_O", "viseme_M"}
    if not required.issubset({k.name for k in mouth.data.shape_keys.key_blocks}):
        raise RuntimeError("Mouth viseme shape keys were not created")
    bpy.ops.wm.save_as_mainfile(filepath=str(path.resolve()))
    print("FACIAL_RIG_OK jaw_control=1 eye_controls=2 visemes=3 blink_shapes=4")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="artifacts/character_blockout.blend")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    build(Path(args.input))
