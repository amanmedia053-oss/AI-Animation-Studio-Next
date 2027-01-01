"""Validate facial control bones and shape-key channels without rendering."""
import argparse
import sys
from pathlib import Path
import bpy

def validate(path: Path):
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()))
    rig = bpy.data.objects.get("Humanoid_Advanced_Rig")
    if rig is None:
        raise RuntimeError("Rig missing")
    for name in ("jaw", "eye.L", "eye.R"):
        if name not in rig.data.bones:
            raise RuntimeError("Facial control missing: " + name)
    mouth = bpy.data.objects.get("Face | mouth")
    if mouth is None or mouth.data.shape_keys is None:
        raise RuntimeError("Mouth shape keys missing")
    for name in ("viseme_A", "viseme_O", "viseme_M"):
        if name not in mouth.data.shape_keys.key_blocks:
            raise RuntimeError("Viseme missing: " + name)
        key = mouth.data.shape_keys.key_blocks[name]
        if len(key.data) == 0:
            raise RuntimeError("Viseme has no vertices: " + name)
    for side in ("L", "R"):
        for label in ("eye white ", "iris "):
            obj = bpy.data.objects.get("Face | " + label + side)
            if obj is None or obj.data.shape_keys is None or "blink" not in obj.data.shape_keys.key_blocks:
                raise RuntimeError("Blink shape missing: " + side + "/" + label)
            blink = obj.data.shape_keys.key_blocks["blink"]
            if len(blink.data) == 0:
                raise RuntimeError("Blink shape has no vertices")
            blink.value = 0.75
            bpy.context.view_layer.update()
            blink.value = 0.0
    print("FACIAL_VALIDATION_OK controls=3 visemes=3 blink_shapes=4")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="artifacts/character_blockout.blend")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    validate(Path(args.input))
