"""Measure visible shape damage produced by a UMSKIN1 skeletal pose."""

from __future__ import annotations

from dataclasses import dataclass
import argparse
import json
import math
from pathlib import Path
from typing import Mapping, Tuple

import numpy as np

from tools.mob_tripo.weighted_runtime import (
    DecodedWeightedRig,
    WeightedRig,
    decode_umskin1,
    encode_umskin1,
)


Rotation = Tuple[float, float, float]


@dataclass(frozen=True)
class PoseAudit:
    max_edge_stretch_ratio: float
    max_edge_compression_ratio: float
    severe_edge_fraction: float
    collapsed_triangle_fraction: float


@dataclass(frozen=True)
class BoneSweepAudit:
    bone: str
    axis: str
    pose: PoseAudit


@dataclass(frozen=True)
class ComponentAudit:
    component_count: int
    largest_vertex_fraction: float


def _translation(x: float, y: float, z: float) -> np.ndarray:
    result = np.identity(4, dtype=np.float64)
    result[:3, 3] = (x, y, z)
    return result


def _rotation_xyz(rotation: Rotation) -> np.ndarray:
    x, y, z = rotation
    sx, cx = math.sin(x), math.cos(x)
    sy, cy = math.sin(y), math.cos(y)
    sz, cz = math.sin(z), math.cos(z)
    rx = np.asarray(((1, 0, 0, 0), (0, cx, -sx, 0), (0, sx, cx, 0), (0, 0, 0, 1)), dtype=np.float64)
    ry = np.asarray(((cy, 0, sy, 0), (0, 1, 0, 0), (-sy, 0, cy, 0), (0, 0, 0, 1)), dtype=np.float64)
    rz = np.asarray(((cz, -sz, 0, 0), (sz, cz, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)), dtype=np.float64)
    return rx @ ry @ rz


def _world_matrices(rig: DecodedWeightedRig, rotations: Mapping[str, Rotation]) -> np.ndarray:
    matrices = np.empty((len(rig.bone_names), 4, 4), dtype=np.float64)
    for index, name in enumerate(rig.bone_names):
        pivot = rig.pivots[index].astype(np.float64)
        local = (
            _translation(*pivot)
            @ _rotation_xyz(rotations.get(name, (0.0, 0.0, 0.0)))
            @ _translation(*-pivot)
        )
        parent = rig.parents[index]
        matrices[index] = local if parent < 0 else matrices[parent] @ local
    return matrices


def deform_positions(
    rig: DecodedWeightedRig, rotations: Mapping[str, Rotation]
) -> np.ndarray:
    matrices = _world_matrices(rig, rotations)
    positions4 = np.column_stack(
        (rig.positions.astype(np.float64), np.ones(len(rig.positions), dtype=np.float64))
    )
    deformed = np.zeros((len(rig.positions), 3), dtype=np.float64)
    for influence in range(4):
        bone_matrices = matrices[rig.bone_indices[:, influence]]
        transformed = np.einsum("nij,nj->ni", bone_matrices, positions4)[:, :3]
        deformed += transformed * rig.weights[:, influence, None]
    return deformed


def audit_pose(
    rig: DecodedWeightedRig,
    rotations: Mapping[str, Rotation],
    *,
    severe_ratio: float = 1.25,
    collapse_ratio: float = 0.10,
) -> PoseAudit:
    rest = rig.positions.astype(np.float64)
    posed = deform_positions(rig, rotations)
    triangles = rig.triangles.astype(np.int64)

    edges = np.concatenate(
        (triangles[:, (0, 1)], triangles[:, (1, 2)], triangles[:, (2, 0)]), axis=0
    )
    edges.sort(axis=1)
    edges = np.unique(edges, axis=0)
    rest_lengths = np.linalg.norm(rest[edges[:, 0]] - rest[edges[:, 1]], axis=1)
    posed_lengths = np.linalg.norm(posed[edges[:, 0]] - posed[edges[:, 1]], axis=1)
    valid = rest_lengths > 1.0e-8
    stretch = posed_lengths[valid] / rest_lengths[valid]
    compression = rest_lengths[valid] / np.maximum(posed_lengths[valid], 1.0e-8)
    severe = (stretch > severe_ratio) | (compression > severe_ratio)

    rest_a = rest[triangles[:, 1]] - rest[triangles[:, 0]]
    rest_b = rest[triangles[:, 2]] - rest[triangles[:, 0]]
    posed_a = posed[triangles[:, 1]] - posed[triangles[:, 0]]
    posed_b = posed[triangles[:, 2]] - posed[triangles[:, 0]]
    rest_area = np.linalg.norm(np.cross(rest_a, rest_b), axis=1)
    posed_area = np.linalg.norm(np.cross(posed_a, posed_b), axis=1)
    valid_area = rest_area > 1.0e-10
    collapsed = posed_area[valid_area] < rest_area[valid_area] * collapse_ratio

    return PoseAudit(
        max_edge_stretch_ratio=float(stretch.max(initial=1.0)),
        max_edge_compression_ratio=float(compression.max(initial=1.0)),
        severe_edge_fraction=float(severe.mean()) if severe.size else 0.0,
        collapsed_triangle_fraction=float(collapsed.mean()) if collapsed.size else 0.0,
    )


def audit_bone_sweeps(
    rig: DecodedWeightedRig, *, angle_degrees: float = 35.0
) -> BoneSweepAudit:
    """Return the worst isolated animation deformation in a conservative bone sweep."""
    angle = math.radians(angle_degrees)
    worst = BoneSweepAudit(rig.bone_names[0], "x", audit_pose(rig, {}))
    worst_score = 1.0
    for bone in rig.bone_names[1:]:
        for axis_index, axis_name in enumerate(("x", "y", "z")):
            rotation = [0.0, 0.0, 0.0]
            rotation[axis_index] = angle
            pose = audit_pose(rig, {bone: tuple(rotation)})
            score = max(pose.max_edge_stretch_ratio, pose.max_edge_compression_ratio)
            if score > worst_score:
                worst = BoneSweepAudit(bone, axis_name, pose)
                worst_score = score
    return worst


def audit_components(rig: DecodedWeightedRig) -> ComponentAudit:
    """Describe whether the source is naturally separable into rigid mesh islands."""
    labels, counts = _component_labels(rig)
    del labels
    return ComponentAudit(
        component_count=int(len(counts)),
        largest_vertex_fraction=float(counts.max() / len(rig.positions)),
    )


def _component_labels(rig: DecodedWeightedRig) -> Tuple[np.ndarray, np.ndarray]:
    parent = np.arange(len(rig.positions), dtype=np.int64)
    size = np.ones(len(rig.positions), dtype=np.int64)

    def find(value: int) -> int:
        while parent[value] != value:
            parent[value] = parent[parent[value]]
            value = int(parent[value])
        return value

    for triangle in rig.triangles:
        first = int(triangle[0])
        for second in (int(triangle[1]), int(triangle[2])):
            left, right = find(first), find(second)
            if left == right:
                continue
            if size[left] < size[right]:
                left, right = right, left
            parent[right] = left
            size[left] += size[right]
    roots = np.fromiter((find(index) for index in range(len(parent))), dtype=np.int64)
    _, labels, counts = np.unique(roots, return_inverse=True, return_counts=True)
    return labels, counts


def rigidify_component_weights(rig: DecodedWeightedRig) -> DecodedWeightedRig:
    """Assign each disconnected surface island to its dominant average bone.

    Voxel-style Tripo exports contain hundreds of disconnected rigid pieces. Keeping
    one bone per complete piece prevents a cube, face detail, or limb plate from
    being stretched across multiple heuristic coordinate zones.
    """
    labels, counts = _component_labels(rig)
    scores = np.zeros((len(counts), len(rig.bone_names)), dtype=np.float64)
    np.add.at(
        scores,
        (np.repeat(labels, 4), rig.bone_indices.reshape(-1)),
        rig.weights.reshape(-1),
    )
    component_bones = np.argmax(scores, axis=1).astype(np.uint8)
    average_scores = scores / counts[:, None]

    # A dominant-average assignment can leave a small articulated detail empty
    # (for example an ear whose voxels mostly inherited the head). Promote only
    # the nearest component that already belongs to the same hierarchy branch.
    # This retains complete rigid islands without stealing a tail piece for a leg
    # or a face plate for an unrelated hand merely to satisfy a bone-count check.
    children = {index: [] for index in range(len(rig.bone_names))}
    for child, parent in enumerate(rig.parents):
        if parent >= 0:
            children[parent].append(child)

    def lineage(bone: int) -> set[int]:
        related = {bone}
        parent = rig.parents[bone]
        while parent >= 0:
            related.add(parent)
            parent = rig.parents[parent]
        stack = list(children[bone])
        while stack:
            child = stack.pop()
            related.add(child)
            stack.extend(children[child])
        return related

    lower = rig.positions.min(axis=0).astype(np.float64)
    spans = np.maximum(np.ptp(rig.positions, axis=0).astype(np.float64), 1.0e-8)
    component_centres = np.zeros((len(counts), 3), dtype=np.float64)
    np.add.at(component_centres, labels, rig.positions.astype(np.float64))
    component_centres = (component_centres / counts[:, None] - lower) / spans
    pivot_units = (rig.pivots.astype(np.float64) - lower) / spans
    reserved: set[int] = set()
    visible = [
        index for index, name in enumerate(rig.bone_names)
        if name != "root" and "anchor" not in name
    ]
    for bone in visible:
        if bone in component_bones:
            continue
        related = lineage(bone)
        owner_counts = np.bincount(component_bones, minlength=len(rig.bone_names))
        candidates = [
            component for component in range(len(counts))
            if component not in reserved
            and average_scores[component, bone] > 0.0
            and int(component_bones[component]) in related
            and owner_counts[int(component_bones[component])] > 1
        ]
        if not candidates:
            continue
        chosen = min(
            candidates,
            key=lambda component: (
                float(np.linalg.norm(component_centres[component] - pivot_units[bone]))
                - 0.10 * float(average_scores[component, bone])
            ),
        )
        component_bones[chosen] = bone
        reserved.add(chosen)
    bone_indices = np.zeros_like(rig.bone_indices)
    weights = np.zeros_like(rig.weights)
    bone_indices[:, 0] = component_bones[labels]
    weights[:, 0] = 1.0
    return DecodedWeightedRig(
        bone_names=rig.bone_names,
        parents=rig.parents,
        pivots=rig.pivots.copy(),
        positions=rig.positions.copy(),
        uvs=rig.uvs.copy(),
        triangles=rig.triangles.copy(),
        bone_indices=bone_indices,
        weights=weights,
    )


def encode_decoded_rig(rig: DecodedWeightedRig, *, name: str) -> bytes:
    return encode_umskin1(WeightedRig(
        name=name,
        bone_names=rig.bone_names,
        parents=rig.parents,
        pivots=rig.pivots,
        positions=rig.positions,
        uvs=rig.uvs,
        triangles=rig.triangles,
        bone_indices=rig.bone_indices,
        weights=rig.weights,
        source_triangles=len(rig.triangles),
        weight_source="rigid_mesh_components",
    ))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("meshes", nargs="+", type=Path)
    parser.add_argument("--angle", type=float, default=35.0)
    parser.add_argument("--rigidify-in-place", action="store_true")
    args = parser.parse_args()
    for path in args.meshes:
        payload = path.read_bytes()
        rig = decode_umskin1(payload)
        if args.rigidify_in_place:
            rig = rigidify_component_weights(rig)
            path.write_bytes(encode_decoded_rig(rig, name=path.stem))
        result = audit_bone_sweeps(rig, angle_degrees=args.angle)
        components = audit_components(rig)
        print(json.dumps({
            "mesh": str(path),
            "bones": len(rig.bone_names),
            "vertices": len(rig.positions),
            "worst_bone": result.bone,
            "worst_axis": result.axis,
            **components.__dict__,
            **result.pose.__dict__,
        }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
