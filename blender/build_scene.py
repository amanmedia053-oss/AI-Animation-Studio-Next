"""Build a reusable cinematic studio scene around the procedural character; no render."""
import argparse
import sys
from pathlib import Path

import bpy
from mathutils import Vector


def make_material(name, color, roughness=0.7, metallic=0.0):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    return mat


def aim(obj, point):
    obj.rotation_euler = (Vector(point) - obj.location).to_track_quat("-Z", "Y").to_euler()


def build(path: Path):
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()))
    if bpy.data.objects.get("Humanoid_Advanced_Rig") is None:
        raise RuntimeError("Character rig missing; cannot stage scene")

    # A neutral studio floor gives later materials and shadows a stable reference.
    floor_mat = make_material("Studio | graphite floor", (0.035, 0.045, 0.065), 0.82)
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -0.025))
    floor = bpy.context.object
    floor.name = "Studio | seamless ground"
    floor.data.materials.append(floor_mat)

    camera_data = bpy.data.cameras.new("Camera | cinematic portrait")
    camera = bpy.data.objects.new("Camera | cinematic portrait", camera_data)
    bpy.context.collection.objects.link(camera)
    camera.location = (3.25, -7.5, 2.75)
    aim(camera, (0, 0, 1.22))
    camera_data.lens = 58
    camera_data.dof.use_dof = True
    camera_data.dof.focus_object = bpy.data.objects["Humanoid_Advanced_Rig"]
    camera_data.dof.aperture_fstop = 5.6
    bpy.context.scene.camera = camera

    lights = [
        ("Light | key softbox", (-3.8, -4.2, 5.5), 950, 4.0, (1.0, 0.82, 0.68)),
        ("Light | fill softbox", (4.2, -2.2, 3.4), 520, 3.5, (0.66, 0.79, 1.0)),
        ("Light | rim", (0.8, 3.0, 4.4), 1100, 2.8, (0.55, 0.72, 1.0)),
    ]
    for name, location, power, size, color in lights:
        data = bpy.data.lights.new(name, "AREA")
        data.energy = power
        data.shape = "DISK"
        data.size = size
        data.color = color
        obj = bpy.data.objects.new(name, data)
        bpy.context.collection.objects.link(obj)
        obj.location = location
        aim(obj, (0, 0, 1.25))

    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 32
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.fps = 24
    scene.render.image_settings.file_format = "FFMPEG"
    scene.render.ffmpeg.format = "MPEG4"
    scene.render.filepath = "//output/animation.mp4"
    scene.view_settings.view_transform = "AgX"
    scene.render.film_transparent = False
    world = scene.world or bpy.data.worlds.new("Studio | world")
    scene.world = world
    world.use_nodes = True
    background = world.node_tree.nodes.get("Background")
    background.inputs["Color"].default_value = (0.055, 0.07, 0.10, 1)
    background.inputs["Strength"].default_value = 0.32

    bpy.ops.wm.save_as_mainfile(filepath=str(path.resolve()))
    print("STUDIO_SCENE_CREATED camera=1 area_lights=3 engine=CYCLES output=MP4 render=NOT_EXECUTED")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="artifacts/character_blockout.blend")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    build(Path(args.input))
