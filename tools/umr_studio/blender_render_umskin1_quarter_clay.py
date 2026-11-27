"""Light a native candidate's existing clay diagnostic as a useful 3D form view.

The imported UMSKIN1 scene is still a neutral static mesh, not a Blender
armature or a Minecraft-client capture. Runtime resources are never written.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector


def aim(obj, location: Vector, target: Vector) -> None:
    obj.location = location
    forward = (target - location).normalized()
    up = Vector((0.0, 1.0, 0.0))
    right = forward.cross(up).normalized()
    corrected_up = right.cross(forward).normalized()
    screen_down = -corrected_up
    basis = Matrix((
        (-right.x, screen_down.x, -forward.x),
        (-right.y, screen_down.y, -forward.y),
        (-right.z, screen_down.z, -forward.z),
    ))
    obj.rotation_euler = basis.to_quaternion().to_euler()


def main() -> None:
    args = sys.argv[sys.argv.index("--") + 1:]
    if len(args) != 1:
        raise ValueError("Usage: blender -b --python ... -- <candidate-folder>")
    folder = Path(args[0]).resolve()
    source = folder / "model/umskin1-sixview-clay/umskin1-diagnostic.blend"
    if not source.is_file():
        raise FileNotFoundError(source)
    bpy.ops.wm.open_mainfile(filepath=str(source))
    objects = [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]
    if len(objects) != 1:
        raise ValueError(f"Expected one UMSKIN1 diagnostic mesh, found {len(objects)}")
    obj = objects[0]
    points = [obj.matrix_world @ vertex.co for vertex in obj.data.vertices]
    low = Vector(tuple(min(point[axis] for point in points) for axis in range(3)))
    high = Vector(tuple(max(point[axis] for point in points) for axis in range(3)))
    centre = (low + high) * 0.5
    span = high - low
    scene = bpy.context.scene
    try:
        scene.render.engine = "BLENDER_EEVEE_NEXT"
    except (TypeError, ValueError):
        scene.render.engine = "BLENDER_EEVEE"
    material = bpy.data.materials.new("Neutral warm clay · 3D form only")
    material.use_nodes = True
    nodes = material.node_tree.nodes
    nodes.clear()
    surface = nodes.new("ShaderNodeBsdfPrincipled")
    surface.inputs["Base Color"].default_value = (0.76, 0.63, 0.49, 1.0)
    surface.inputs["Roughness"].default_value = 0.85
    output = nodes.new("ShaderNodeOutputMaterial")
    material.node_tree.links.new(surface.outputs["BSDF"], output.inputs["Surface"])
    obj.data.materials.clear()
    obj.data.materials.append(material)
    for polygon in obj.data.polygons:
        polygon.use_smooth = False
    camera_data = bpy.data.cameras.new("Quarter form camera")
    camera_data.type = "ORTHO"
    camera_data.ortho_scale = max(span.z * 1.05, span.y * 2.15)
    camera = bpy.data.objects.new("Quarter form camera", camera_data)
    bpy.context.collection.objects.link(camera)
    scene.camera = camera
    aim(camera, centre + Vector((span.z * 0.74, span.y * 0.65, -span.z * 0.82)), centre)
    for name, offset, energy, size in (
        ("Key", (16.0, -18.0, -24.0), 4300.0, 12.0),
        ("Fill", (-22.0, -5.0, -8.0), 2700.0, 15.0),
        ("Rim", (2.0, -16.0, 23.0), 3800.0, 13.0),
    ):
        lamp_data = bpy.data.lights.new(name, "AREA")
        lamp_data.energy = energy
        lamp_data.size = size
        lamp = bpy.data.objects.new(name, lamp_data)
        bpy.context.collection.objects.link(lamp)
        aim(lamp, centre + Vector(offset), centre)
    world = bpy.data.worlds.new("Neutral grey form studio")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.18, 0.20, 0.23, 1.0)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.7
    scene.world = world
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 800
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False
    image_path = folder / "model/umskin1-quarter-clay.png"
    scene.render.filepath = str(image_path)
    bpy.ops.render.render(write_still=True)
    bpy.context.preferences.filepaths.save_version = 0
    blend_path = folder / "model/umskin1-quarter-clay.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    (folder / "model/umskin1-quarter-clay.json").write_text(json.dumps({
        "source": str(source.relative_to(folder)),
        "image": str(image_path.relative_to(folder)),
        "scene": str(blend_path.relative_to(folder)),
        "camera": "orthographic three-quarter, neutral diffuse clay",
        "static_form_only": True,
        "form_approved": False,
        "runtime_changed": False,
    }, indent=2) + "\n", encoding="utf-8")
    print("UMSKIN1_QUARTER_CLAY_RENDERED", image_path)


if __name__ == "__main__":
    main()
