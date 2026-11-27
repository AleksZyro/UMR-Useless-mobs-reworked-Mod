"""Colour actual UMSKIN1 triangle owners to locate a shoulder/hip seam."""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector


ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "Modelle/Exports/umr-studio/ocelot"
IO_SOURCE = BASE / "native-v105-authored-loft-body-uv-20260924/source/build_v105_authored_loft_body_uv.py"
COLORS = {
    "torso": (0.36, 0.55, 0.77, 1.0),
    "front": (0.95, 0.46, 0.20, 1.0),
    "hind": (0.40, 0.72, 0.40, 1.0),
    "mixed": (0.77, 0.42, 0.84, 1.0),
    "other": (0.76, 0.68, 0.56, 1.0),
}


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def group(name: str) -> str:
    if name in {"pelvis", "spine_mid", "chest"}:
        return "torso"
    if name.startswith("front_"):
        return "front"
    if name.startswith("hind_"):
        return "hind"
    return "other"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    candidate = (ROOT / args.candidate).resolve() if not args.candidate.is_absolute() else args.candidate.resolve()
    if candidate.parent != BASE.resolve():
        raise ValueError(f"candidate must be directly under {BASE}")
    mesh_path = candidate / "rig/ocelot.skinmesh"
    scene_path = candidate / "model/umskin1-quarter-clay.blend"
    for path in (mesh_path, scene_path, IO_SOURCE):
        if not path.is_file():
            raise FileNotFoundError(path)
    io = load("umskin1_owner_scene_io", IO_SOURCE)
    _, names, records, triangles = io.reader.read_mesh(mesh_path)
    bpy.ops.wm.open_mainfile(filepath=str(scene_path))
    objects = [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]
    if len(objects) != 1:
        raise ValueError(f"expected one diagnostic mesh, found {len(objects)}")
    obj = objects[0]
    if len(obj.data.polygons) != len(triangles):
        raise ValueError("Blender mesh polygons do not match UMSKIN1 triangle order")
    obj.data.materials.clear()
    materials = {}
    for material_index, (name, color) in enumerate(COLORS.items()):
        material = bpy.data.materials.new(f"owner {name}")
        material.use_nodes = True
        bsdf = material.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = color
        bsdf.inputs["Roughness"].default_value = 0.9
        obj.data.materials.append(material)
        materials[name] = material_index
    counts = {name: 0 for name in COLORS}
    for polygon, triangle in zip(obj.data.polygons, triangles):
        categories = {group(names[int(records[index][5])]) for index in triangle}
        category = next(iter(categories)) if len(categories) == 1 else "mixed"
        polygon.material_index = materials[category]
        counts[category] += 1
    scene = bpy.context.scene
    camera = scene.camera
    if camera is None or camera.data.type != "ORTHO":
        raise ValueError("quarter camera missing")
    camera.location += Vector((0.0, 0.0, -6.0))
    camera.data.ortho_scale *= 0.65
    scene.render.filepath = str(candidate / "evidence/root-owner-closeup.png")
    bpy.ops.render.render(write_still=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(candidate / "evidence/root-owner-closeup.blend"))
    (candidate / "evidence/root-owner-closeup.json").write_text(json.dumps({
        "source_mesh": str(mesh_path.relative_to(ROOT)).replace("\\", "/"),
        "source_scene": str(scene_path.relative_to(ROOT)).replace("\\", "/"),
        "owner_colour_legend": {name: list(color) for name, color in COLORS.items()},
        "triangles_by_group": counts,
        "static_clay_diagnostic_only": True,
        "form_approved": False,
        "runtime_changed": False,
    }, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"candidate": candidate.name, "triangles_by_group": counts}))


if __name__ == "__main__":
    main()
