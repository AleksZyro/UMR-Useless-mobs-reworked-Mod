"""Create a Blockbench armature project from an approved UMR weighted rig."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys
from typing import Any, Mapping, Sequence

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from tools.mob_tripo.exact_mesh_to_bbmodel import (
    _blockbench_position,
    _outliner_tree,
    _texture_source,
    _uuid,
    validate_document,
    write_document,
)
from tools.mob_tripo.weighted_runtime import (
    WeightedRig,
    build_report,
    build_weighted_rig,
)


def _mesh_element(rig: WeightedRig, texture_width: int, texture_height: int) -> dict:
    mesh_id = _uuid("weighted_element", rig.name)
    vertices = {
        _uuid("weighted_vertex", rig.name, index): _blockbench_position(position)
        for index, position in enumerate(rig.positions)
    }
    vertex_ids = tuple(vertices)
    faces = {}
    for face_index, triangle in enumerate(rig.triangles):
        ids = [vertex_ids[int(index)] for index in triangle]
        faces[_uuid("weighted_face", rig.name, face_index)] = {
            "uv": {
                vertex_id: [
                    round(float(rig.uvs[int(vertex_index), 0]) * texture_width, 5),
                    round(float(rig.uvs[int(vertex_index), 1]) * texture_height, 5),
                ]
                for vertex_id, vertex_index in zip(ids, triangle)
            },
            "texture": 0,
            "vertices": ids,
        }
    return {
        "name": f"{rig.name}_weighted_surface",
        "color": 0,
        "origin": [0, 0, 0],
        "rotation": [0, 0, 0],
        "shading": True,
        "export": True,
        "visibility": True,
        "locked": False,
        "render_order": "default",
        "scope": "",
        "allow_mirror_modeling": True,
        "vertices": vertices,
        "faces": faces,
        "type": "mesh",
        "uuid": mesh_id,
    }


def _armature_elements(rig: WeightedRig, mesh_id: str) -> tuple[dict, list[dict]]:
    bone_ids = {
        name: _uuid("weighted_armature_bone", rig.name, name)
        for name in rig.bone_names
    }
    children = {name: [] for name in rig.bone_names}
    for bone_index, parent in enumerate(rig.parents):
        if parent >= 0:
            children[rig.bone_names[parent]].append(bone_ids[rig.bone_names[bone_index]])

    vertex_ids = tuple(
        _uuid("weighted_vertex", rig.name, index)
        for index in range(len(rig.positions))
    )
    weight_prefix = mesh_id[:6] + ":"
    weights = {name: {} for name in rig.bone_names}
    for vertex, vertex_id in enumerate(vertex_ids):
        for influence in range(4):
            weight = float(rig.weights[vertex, influence])
            if weight <= 0.0:
                continue
            bone_name = rig.bone_names[int(rig.bone_indices[vertex, influence])]
            weights[bone_name][weight_prefix + vertex_id] = round(weight, 7)

    absolute_origins = [
        _blockbench_position(rig.pivots[index])
        for index in range(len(rig.bone_names))
    ]

    bones = []
    for index, name in enumerate(rig.bone_names):
        parent = rig.parents[index]
        if parent < 0:
            local_origin = absolute_origins[index]
        else:
            local_origin = [
                round(absolute_origins[index][axis] - absolute_origins[parent][axis], 7)
                for axis in range(3)
            ]
        bones.append(
            {
                "isOpen": True,
                "uuid": bone_ids[name],
                "type": "armature_bone",
                "name": name,
                "children": children[name],
                # Armature-bone origins are parent-relative in Blockbench. The
                # runtime pivots are absolute, so exporting them unchanged makes
                # every nested joint drift farther away from the mesh.
                "origin": local_origin,
                "rotation": [0, 0, 0],
                "length": 4,
                "width": 1.5,
                "connected": False,
                "color": index % 8,
                "vertex_weights": weights[name],
                "export": True,
                "locked": False,
                "visibility": True,
            }
        )
    root_bones = [
        bone_ids[rig.bone_names[index]]
        for index, parent in enumerate(rig.parents)
        if parent < 0
    ]
    armature = {
        "isOpen": True,
        "uuid": _uuid("weighted_armature", rig.name),
        "type": "armature",
        "name": f"{rig.name}_weighted_armature",
        "children": [mesh_id, *root_bones],
        "origin": [0, 0, 0],
        "export": True,
        "locked": False,
        "visibility": True,
    }
    return armature, bones


def build_document(rig: WeightedRig, texture_path: Path) -> dict[str, Any]:
    source, width, height = _texture_source(Path(texture_path))
    mesh = _mesh_element(rig, width, height)
    armature, bones = _armature_elements(rig, mesh["uuid"])
    document = {
        "meta": {
            "format_version": "5.0",
            "model_format": "free",
            "box_uv": False,
            "umr_weighted_rig": build_report(rig),
        },
        "name": f"{rig.name} Weighted Rig QA",
        "model_identifier": f"{rig.name}_weighted_rig_qa",
        "visible_box": [4, 4, 0],
        "resolution": {"width": width, "height": height},
        "elements": [mesh, armature, *bones],
        "groups": [],
        "textures": [
            {
                "name": Path(texture_path).name,
                "path": str(Path(texture_path).resolve()),
                "folder": "",
                "namespace": "",
                "id": "0",
                "group": "",
                "scope": 0,
                "width": width,
                "height": height,
                "uv_width": width,
                "uv_height": height,
                "particle": False,
                "use_as_default": True,
                "layers_enabled": False,
                "file_format": "png",
                "render_mode": "default",
                "render_sides": "auto",
                "wrap_mode": "repeat",
                "pbr_channel": "color",
                "visible": True,
                "internal": True,
                "saved": True,
                "uuid": _uuid("weighted_texture", rig.name),
                "source": source,
            }
        ],
        "animations": [],
        "outliner": _outliner_tree(armature, bones, mesh["uuid"]),
    }
    validate_document(document)
    return document


def convert(name: str, texture_path: Path, output: Path) -> Mapping[str, int]:
    rig = build_weighted_rig(name)
    document = build_document(rig, texture_path)
    write_document(output, document)
    return validate_document(document)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mob", choices=("rooted_husk", "ocelot"))
    parser.add_argument("--texture", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        result = convert(args.mob, args.texture, args.output)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"WEIGHTED_BBMODEL_FAILED: {exc}\n")
    print(
        "WEIGHTED_BBMODEL_PASS "
        f"BONES={result['bones']} TRIANGLES={result['triangles']} "
        f"VERTICES={result['vertices']} OUTPUT={args.output}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
