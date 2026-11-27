"""Render one perspective view from an existing UMSKIN1 diagnostic blend."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector


def look_at(camera, target: Vector) -> None:
    forward = (target - camera.location).normalized()
    requested_up = Vector((0, 1, 0))
    right = forward.cross(requested_up).normalized()
    corrected_up = right.cross(forward).normalized()
    screen_down = -corrected_up
    basis = Matrix((
        (-right.x, screen_down.x, -forward.x),
        (-right.y, screen_down.y, -forward.y),
        (-right.z, screen_down.z, -forward.z),
    ))
    camera.rotation_euler = basis.to_quaternion().to_euler()


def main() -> None:
    folder = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
    blend = folder / "model" / "umskin1-sixview" / "umskin1-diagnostic.blend"
    output = folder / "model" / "umskin1-perspective.png"
    bpy.ops.wm.open_mainfile(filepath=str(blend))

    objects = [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]
    if len(objects) != 1:
        raise ValueError(f"Expected one diagnostic mesh, found {len(objects)}")
    mesh_object = objects[0]
    coordinates = [mesh_object.matrix_world @ vertex.co for vertex in mesh_object.data.vertices]
    low = Vector((min(v[axis] for v in coordinates) for axis in range(3)))
    high = Vector((max(v[axis] for v in coordinates) for axis in range(3)))
    centre = (low + high) * 0.5
    spans = high - low

    scene = bpy.context.scene
    scene.render.resolution_x = 960
    scene.render.resolution_y = 640
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = True

    bpy.ops.object.camera_add()
    camera = bpy.context.object
    scene.camera = camera
    camera.data.type = "PERSP"
    camera.data.lens = 52
    camera.location = centre + Vector((spans.x * 1.65, spans.y * 0.8, -spans.z * 2.15))
    look_at(camera, centre)
    scene.render.filepath = str(output)
    bpy.ops.render.render(write_still=True)
    output.with_suffix(".json").write_text(json.dumps({
        "format": "UMSKIN1 perspective diagnostic",
        "mesh": "model/umskin1-sixview/umskin1-diagnostic.blend",
        "output": "model/umskin1-perspective.png",
        "camera_location": list(camera.location),
        "target": list(centre),
        "runtime_changed": False,
        "form_approved": False,
    }, indent=2) + "\n", encoding="utf-8")
    print("UMSKIN1_PERSPECTIVE_RENDERED", output)


if __name__ == "__main__":
    main()
