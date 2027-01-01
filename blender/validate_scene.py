"""Validate camera, lighting and MP4 configuration without rendering."""
import argparse
import sys
from pathlib import Path

import bpy


def validate(path: Path):
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()))
    scene = bpy.context.scene
    camera = scene.camera
    if camera is None or camera.type != "CAMERA":
        raise RuntimeError("Cinematic camera is missing")
    if camera.data.lens < 20 or camera.data.lens > 120:
        raise RuntimeError("Camera focal length outside expected range")
    area_lights = [obj for obj in scene.objects if obj.type == "LIGHT" and obj.data.type == "AREA"]
    if len(area_lights) < 3:
        raise RuntimeError(f"Expected at least three area lights, got {len(area_lights)}")
    if scene.render.engine != "CYCLES":
        raise RuntimeError("Expected Cycles scene configuration")
    if scene.render.image_settings.file_format != "FFMPEG" or scene.render.ffmpeg.format != "MPEG4":
        raise RuntimeError("MP4 output configuration missing")
    if scene.render.resolution_x < 1280 or scene.render.resolution_y < 720:
        raise RuntimeError("Scene resolution is below HD")
    if not bpy.data.objects.get("Studio | seamless ground"):
        raise RuntimeError("Studio ground is missing")
    print(f"SCENE_VALIDATION_OK camera=1 area_lights={len(area_lights)} resolution={scene.render.resolution_x}x{scene.render.resolution_y} mp4_configured=true render=NOT_EXECUTED")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="artifacts/character_blockout.blend")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    validate(Path(args.input))
