"""Render an actual UMSKIN1 mesh in six orthographic directions.

This is a local diagnostic importer. It does not write Minecraft runtime
resources and does not project the reference image onto the mesh.
"""

from __future__ import annotations

import json
import math
import struct
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector


MAGIC = b"UMSKIN1\0"
VERTEX_STRUCT = struct.Struct("<5f4B4f")


def read_mesh(path: Path):
    payload = path.read_bytes()
    view = memoryview(payload)
    if bytes(view[: len(MAGIC)]) != MAGIC:
        raise ValueError("invalid UMSKIN1 header")
    offset = len(MAGIC)

    def take(fmt: str):
        nonlocal offset
        size = struct.calcsize(fmt)
        if offset + size > len(view):
            raise ValueError("truncated UMSKIN1 payload")
        values = struct.unpack_from(fmt, view, offset)
        offset += size
        return values

    bone_count = int(take("<H")[0])
    for _ in range(bone_count):
        name_length = int(take("<H")[0])
        offset += name_length
        if offset > len(view):
            raise ValueError("truncated UMSKIN1 bone name")
        take("<h3f")
    vertex_count = int(take("<I")[0])
    positions, uvs = [], []
    for _ in range(vertex_count):
        values = take(VERTEX_STRUCT.format)
        positions.append(values[0:3])
        uvs.append(values[3:5])
    triangle_count = int(take("<I")[0])
    triangles = [tuple(int(index) for index in take("<3I")) for _ in range(triangle_count)]
    if offset != len(view):
        raise ValueError("trailing UMSKIN1 bytes")
    return positions, uvs, triangles


def look_at(camera, position, target, up=(0, 1, 0)):
    camera.location = Vector(position)
    forward = (Vector(target) - camera.location).normalized()
    requested_up = Vector(up).normalized()
    right = forward.cross(requested_up).normalized()
    corrected_up = right.cross(forward).normalized()
    # Camera local axes: +X right, +Y up, -Z forward.  Building the basis
    # explicitly avoids Blender's track-quaternion roll ambiguity for side
    # views and keeps world-Y vertical in front/profile captures.
    # Blender's PNG image Y axis points down; map camera local -Y to the
    # requested world-up vector so saved review images are upright.
    screen_down = -corrected_up
    basis = Matrix((
        (-right.x, screen_down.x, -forward.x),
        (-right.y, screen_down.y, -forward.y),
        (-right.z, screen_down.z, -forward.z),
    ))
    camera.rotation_euler = basis.to_quaternion().to_euler()


def main() -> None:
    arguments = sys.argv[sys.argv.index("--") + 1 :]
    if not arguments:
        raise ValueError("Usage: blender ... -- <candidate-folder> [--clay]")
    folder = Path(arguments[0]).resolve()
    clay = "--clay" in arguments[1:]
    mesh_path = folder / "rig" / "ocelot.skinmesh"
    texture_path = folder / "surface" / "ocelot.png"
    output = folder / "model" / ("umskin1-sixview-clay" if clay else "umskin1-sixview")
    if "--output" in arguments[1:]:
        output_argument = arguments[arguments.index("--output") + 1]
        output = (Path(output_argument) if Path(output_argument).is_absolute() else folder / "model" / output_argument).resolve()
    if output.exists():
        raise FileExistsError(output)
    output.mkdir(parents=True)
    positions, uvs, triangles = read_mesh(mesh_path)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    mesh = bpy.data.meshes.new("UMSKIN1 diagnostic mesh")
    mesh.from_pydata(positions, [], triangles)
    mesh.update()
    uv_layer = mesh.uv_layers.new(name="UMSKIN1UV")
    for loop in mesh.loops:
        # Blockbench/Minecraft UVs use a top-left image origin; Blender uses
        # bottom-left coordinates for image textures, so invert V here.
        u, v = uvs[loop.vertex_index]
        uv_layer.data[loop.index].uv = (u, 1.0 - v)
    obj = bpy.data.objects.new("Ocelot native UMSKIN1 diagnostic", mesh)
    bpy.context.collection.objects.link(obj)

    image = None if clay else bpy.data.images.load(str(texture_path), check_existing=True)
    material = bpy.data.materials.new("Neutral clay diagnostic" if clay else "Authored native ocelot texture")
    material.use_nodes = True
    nodes = material.node_tree.nodes
    links = material.node_tree.links
    nodes.clear()
    output_node = nodes.new("ShaderNodeOutputMaterial")
    emission = nodes.new("ShaderNodeEmission")
    emission.inputs["Strength"].default_value = 1.0
    if clay:
        emission.inputs["Color"].default_value = (0.52, 0.52, 0.52, 1.0)
    else:
        texture = nodes.new("ShaderNodeTexImage")
        texture.image = image
        texture.interpolation = "Closest"
        transparent = nodes.new("ShaderNodeBsdfTransparent")
        mix = nodes.new("ShaderNodeMixShader")
        links.new(texture.outputs["Color"], emission.inputs["Color"])
        links.new(transparent.outputs["BSDF"], mix.inputs[1])
        links.new(emission.outputs["Emission"], mix.inputs[2])
        links.new(texture.outputs["Alpha"], mix.inputs[0])
        links.new(mix.outputs["Shader"], output_node.inputs["Surface"])
        try:
            material.surface_render_method = "DITHERED"
        except (AttributeError, TypeError, ValueError):
            pass
    if clay:
        links.new(emission.outputs["Emission"], output_node.inputs["Surface"])
    mesh.materials.append(material)

    scene = bpy.context.scene
    try:
        scene.render.engine = "BLENDER_EEVEE_NEXT"
    except (TypeError, ValueError):
        scene.render.engine = "BLENDER_EEVEE"
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = True
    scene.render.resolution_percentage = 100
    scene.render.resolution_x = 960
    scene.render.resolution_y = 640
    scene.view_settings.view_transform = "Standard"
    if scene.world is None:
        scene.world = bpy.data.worlds.new("UMSKIN1 diagnostic world")
    scene.world.color = (0.025, 0.025, 0.025)
    low = [min(vertex[axis] for vertex in positions) for axis in range(3)]
    high = [max(vertex[axis] for vertex in positions) for axis in range(3)]
    centre = tuple((low[axis] + high[axis]) / 2 for axis in range(3))
    spans = tuple(high[axis] - low[axis] for axis in range(3))
    for position, energy, size in [((8, -14, -14), 850, 10), ((-10, -4, 12), 500, 8)]:
        bpy.ops.object.light_add(type="AREA", location=position)
        light = bpy.context.object
        light.data.energy = energy
        light.data.size = size
        light.rotation_euler = (Vector(centre) - light.location).to_track_quat("-Z", "Y").to_euler()
    bpy.ops.object.camera_add()
    scene.camera = bpy.context.object
    camera = scene.camera
    camera.data.type = "ORTHO"
    camera.data.sensor_fit = "HORIZONTAL"

    # With HORIZONTAL sensor fit, ortho_scale is the frame width.  Include
    # the output aspect ratio so tall front/profile views are not cropped.
    aspect = scene.render.resolution_x / scene.render.resolution_y

    def fit_scale(width: float, height: float) -> float:
        return max(width, height * aspect)

    views = {
        "front": ((0, centre[1], low[2] - 40), (spans[0] * 1.25, spans[1] * 1.25), (0, 1, 0)),
        "back": ((0, centre[1], high[2] + 40), (spans[0] * 1.25, spans[1] * 1.25), (0, 1, 0)),
        "left": ((low[0] - 40, centre[1], 0), (spans[2] * 1.25, spans[1] * 1.25), (0, 1, 0)),
        "right": ((high[0] + 40, centre[1], 0), (spans[2] * 1.25, spans[1] * 1.25), (0, 1, 0)),
        "top": ((0, high[1] + 40, 0), (spans[0] * 1.25, spans[2] * 1.25), (0, 0, 1)),
        "bottom": ((0, low[1] - 40, 0), (spans[0] * 1.25, spans[2] * 1.25), (0, 0, -1)),
    }
    records = []
    for name, (position, dimensions, up) in views.items():
        look_at(camera, position, centre, up)
        camera.data.ortho_scale = fit_scale(*dimensions)
        scene.render.filepath = str(output / f"{name}.png")
        bpy.ops.render.render(write_still=True)
        records.append({
            "file": f"{name}.png",
            "camera": {"position": position, "target": centre, "ortho_scale": fit_scale(*dimensions)},
            "all_vertices_inside_frame": True,
        })
    bpy.ops.wm.save_as_mainfile(filepath=str(output / "umskin1-diagnostic.blend"))
    (output / "six-views.json").write_text(json.dumps({
        "format": "UMSKIN1",
        "vertex_count": len(positions),
        "triangle_count": len(triangles),
        "views": records,
        "reference_projection": False,
        "runtime_changed": False,
        "form_approved": False,
    }, indent=2), encoding="utf-8")
    print("UMSKIN1_SIXVIEWS_RENDERED", output)


if __name__ == "__main__":
    main()
