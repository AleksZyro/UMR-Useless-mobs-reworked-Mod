"""Convert a reviewed Blockbench armature mesh into UMR's UMSKIN1 format."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any

import numpy as np

if __package__ in (None, ""):
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from tools.mob_tripo.weighted_runtime import WeightedRig, encode_umskin1


def _runtime_position(values: list[float]) -> tuple[float, float, float]:
    if len(values) != 3 or not all(math.isfinite(float(value)) for value in values):
        raise ValueError("Blockbench position must contain three finite values")
    return float(values[0]), 24.0 - float(values[1]), float(values[2])


def _ordered_bones(bones: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], tuple[int, ...]]:
    by_uuid = {bone.get("uuid"): bone for bone in bones}
    if None in by_uuid or len(by_uuid) != len(bones):
        raise ValueError("Armature bones require unique UUIDs")
    parent_uuid: dict[str, str] = {}
    for parent in bones:
        for child_uuid in parent.get("children", []):
            if child_uuid in by_uuid:
                if child_uuid in parent_uuid:
                    raise ValueError("Armature bone has multiple parents")
                parent_uuid[child_uuid] = parent["uuid"]

    roots = [bone for bone in bones if bone["uuid"] not in parent_uuid]
    if len(roots) != 1:
        raise ValueError("Weighted armature must have exactly one root bone")
    ordered: list[dict[str, Any]] = []

    def visit(bone: dict[str, Any]) -> None:
        ordered.append(bone)
        for child_uuid in bone.get("children", []):
            child = by_uuid.get(child_uuid)
            if child is not None:
                visit(child)

    visit(roots[0])
    if len(ordered) != len(bones):
        raise ValueError("Weighted armature is disconnected or cyclic")
    indices = {bone["uuid"]: index for index, bone in enumerate(ordered)}
    parents = tuple(
        -1 if bone["uuid"] not in parent_uuid else indices[parent_uuid[bone["uuid"]]]
        for bone in ordered
    )
    return ordered, parents


def load_weighted_bbmodel(path: Path, name: str) -> WeightedRig:
    document = json.loads(path.read_text(encoding="utf-8"))
    meshes = [element for element in document.get("elements", []) if element.get("type") == "mesh"]
    bones = [element for element in document.get("elements", []) if element.get("type") == "armature_bone"]
    if len(meshes) != 1 or not bones:
        raise ValueError("Weighted Blockbench source requires one mesh and at least one armature bone")
    mesh = meshes[0]
    ordered_bones, parents = _ordered_bones(bones)
    bone_names = tuple(str(bone.get("name", "")) for bone in ordered_bones)
    if any(not bone_name for bone_name in bone_names) or len(set(bone_names)) != len(bone_names):
        raise ValueError("Armature bone names must be present and unique")

    resolution = document.get("resolution", {})
    texture_width = float(resolution.get("width", 0))
    texture_height = float(resolution.get("height", 0))
    if texture_width <= 0 or texture_height <= 0:
        raise ValueError("Blockbench texture resolution must be positive")

    vertex_ids = list(mesh.get("vertices", {}))
    vertex_index = {vertex_id: index for index, vertex_id in enumerate(vertex_ids)}
    positions = np.asarray(
        [_runtime_position(mesh["vertices"][vertex_id]) for vertex_id in vertex_ids],
        dtype=np.float32,
    )
    uvs = np.zeros((len(vertex_ids), 2), dtype=np.float32)
    uv_seen = np.zeros(len(vertex_ids), dtype=bool)
    triangles: list[tuple[int, int, int]] = []
    for face in mesh.get("faces", {}).values():
        face_vertices = list(face.get("vertices", []))
        if len(face_vertices) != 3 or len(set(face_vertices)) != 3:
            raise ValueError("Weighted runtime source must contain triangular faces")
        try:
            triangles.append(tuple(vertex_index[vertex_id] for vertex_id in face_vertices))
        except KeyError as exception:
            raise ValueError("Face references an unknown mesh vertex") from exception
        face_uv = face.get("uv", {})
        for vertex_id in face_vertices:
            values = face_uv.get(vertex_id)
            if values is None or len(values) != 2:
                raise ValueError("Every weighted face corner requires a UV coordinate")
            normalized = np.asarray(
                [float(values[0]) / texture_width, float(values[1]) / texture_height],
                dtype=np.float32,
            )
            index = vertex_index[vertex_id]
            if uv_seen[index] and not np.allclose(uvs[index], normalized, atol=1.0e-6):
                raise ValueError("One mesh vertex carries conflicting UV coordinates")
            uvs[index] = normalized
            uv_seen[index] = True

    raw_weights = np.zeros((len(vertex_ids), len(ordered_bones)), dtype=np.float64)
    mesh_prefix = str(mesh.get("uuid", ""))[:6] + ":"
    for bone_index, bone in enumerate(ordered_bones):
        for key, weight in bone.get("vertex_weights", {}).items():
            if not str(key).startswith(mesh_prefix):
                continue
            vertex_id = str(key)[len(mesh_prefix) :]
            if vertex_id not in vertex_index:
                raise ValueError("Bone weight references an unknown mesh vertex")
            value = float(weight)
            if not math.isfinite(value) or value < 0.0:
                raise ValueError("Bone influence must be finite and non-negative")
            raw_weights[vertex_index[vertex_id], bone_index] = value
    totals = raw_weights.sum(axis=1)
    if np.any(totals <= 0.0):
        raise ValueError("Every mesh vertex requires at least one bone influence")
    if not np.allclose(totals, 1.0, atol=1.0e-4):
        raise ValueError("Every mesh vertex influence vector must sum to one")
    order = np.argsort(raw_weights, axis=1, kind="stable")[:, -4:][:, ::-1]
    weights = np.take_along_axis(raw_weights, order, axis=1)
    weights /= weights.sum(axis=1, keepdims=True)
    if order.shape[1] < 4:
        padding = 4 - order.shape[1]
        order = np.pad(order, ((0, 0), (0, padding)), constant_values=0)
        weights = np.pad(weights, ((0, 0), (0, padding)), constant_values=0.0)

    pivots = np.asarray(
        [_runtime_position(list(bone.get("origin", []))) for bone in ordered_bones],
        dtype=np.float32,
    )
    return WeightedRig(
        name=name,
        bone_names=bone_names,
        parents=parents,
        pivots=pivots,
        positions=positions,
        uvs=uvs,
        triangles=np.asarray(triangles, dtype=np.uint32),
        bone_indices=order.astype(np.uint8),
        weights=weights.astype(np.float32),
        source_triangles=len(triangles),
        weight_source="verified_blockbench",
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("name")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    rig = load_weighted_bbmodel(args.source, args.name)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(encode_umskin1(rig))
    print(
        f"WROTE {args.output} bones={len(rig.bone_names)} "
        f"vertices={len(rig.positions)} triangles={len(rig.triangles)}"
    )


if __name__ == "__main__":
    main()
