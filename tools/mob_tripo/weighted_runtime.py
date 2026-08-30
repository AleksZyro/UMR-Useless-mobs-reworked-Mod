"""Deterministic weighted-rig specifications for approved exact Tripo mobs."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from functools import lru_cache
import hashlib
import json
import math
import os
from pathlib import Path
import struct
import sys
import tempfile
from typing import Mapping, Optional, Sequence, Tuple

import numpy as np

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from tools.corrupted_silverfish_v5.tripo_voxel import load_glb
from tools.mob_tripo.exact_runtime import transform_positions
from tools.mob_tripo.rigged_glb import VerifiedSkin, load_verified_skin


PROJECT_ROOT = Path(__file__).resolve().parents[2]
MAGIC = b"UMSKIN1\0"
MAX_BONES = 64
MAX_VERTICES = 2_000_000
MAX_TRIANGLES = 2_000_000
VERTEX_STRUCT = struct.Struct("<5f4B4f")


@dataclass(frozen=True)
class BoneSpec:
    """One bone with a pivot expressed in normalized model bounds."""

    name: str
    parent: Optional[str]
    pivot: Tuple[float, float, float]


@dataclass(frozen=True)
class RigSpec:
    source: Path
    front_axis: str
    fit_axis: int
    fit_span: float
    bones: Tuple[BoneSpec, ...]
    rigged_source: Optional[Path] = None
    allow_heuristic_fallback: bool = False

    def __post_init__(self) -> None:
        known = set()
        for bone in self.bones:
            if not bone.name or bone.name in known:
                raise ValueError(f"Invalid or duplicate bone name: {bone.name!r}")
            if bone.parent is not None and bone.parent not in known:
                raise ValueError(
                    f"Parent {bone.parent!r} must precede child {bone.name!r}"
                )
            if len(bone.pivot) != 3 or not all(0.0 <= value <= 1.0 for value in bone.pivot):
                raise ValueError(f"Normalized pivot is outside model bounds: {bone.name}")
            known.add(bone.name)


@dataclass(frozen=True)
class WeightedRig:
    name: str
    bone_names: Tuple[str, ...]
    parents: Tuple[int, ...]
    pivots: np.ndarray
    positions: np.ndarray
    uvs: np.ndarray
    triangles: np.ndarray
    bone_indices: np.ndarray
    weights: np.ndarray
    source_triangles: int
    weight_source: str = "heuristic_legacy"


@dataclass(frozen=True)
class DecodedWeightedRig:
    bone_names: Tuple[str, ...]
    parents: Tuple[int, ...]
    pivots: np.ndarray
    positions: np.ndarray
    uvs: np.ndarray
    triangles: np.ndarray
    bone_indices: np.ndarray
    weights: np.ndarray


def _smoothstep(values: np.ndarray) -> np.ndarray:
    clipped = np.clip(values, 0.0, 1.0)
    return clipped * clipped * (3.0 - 2.0 * clipped)


def _assign_hard(raw: np.ndarray, rows: np.ndarray, bone: int) -> None:
    raw[rows] = 0.0
    raw[rows, bone] = 1.0


def _assign_chain(
    raw: np.ndarray,
    rows: np.ndarray,
    coordinate: np.ndarray,
    bone_indices: Sequence[int],
    centers: Sequence[float],
) -> None:
    if len(bone_indices) != len(centers) or len(centers) < 2:
        raise ValueError("A weighted chain requires matching bones and at least two centers")
    if any(right <= left for left, right in zip(centers, centers[1:])):
        raise ValueError("Weighted-chain centers must be strictly increasing")
    values = coordinate[rows]
    raw[rows] = 0.0
    raw[rows[values <= centers[0]], bone_indices[0]] = 1.0
    raw[rows[values >= centers[-1]], bone_indices[-1]] = 1.0
    for index in range(len(centers) - 1):
        left = centers[index]
        right = centers[index + 1]
        interval = (values > left) & (values < right)
        interval_rows = rows[interval]
        blend = _smoothstep((values[interval] - left) / (right - left))
        raw[interval_rows, bone_indices[index]] = 1.0 - blend
        raw[interval_rows, bone_indices[index + 1]] = blend


def _normalize_top_four(raw: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    if raw.ndim != 2 or raw.shape[1] > 255:
        raise ValueError("Raw weights must be an NxB array with at most 255 bones")
    order = np.argsort(raw, axis=1, kind="stable")[:, -4:][:, ::-1]
    weights = np.take_along_axis(raw, order, axis=1)
    totals = weights.sum(axis=1, keepdims=True)
    if np.any(totals <= 0.0):
        raise ValueError("Every vertex must receive at least one bone influence")
    weights /= totals
    return order.astype(np.uint8), weights.astype(np.float32)


def _weld_weight_vectors(
    source_positions: np.ndarray,
    bone_indices: np.ndarray,
    weights: np.ndarray,
) -> None:
    quantized = np.rint(source_positions * 1_000_000.0).astype(np.int64)
    _, first, inverse = np.unique(
        quantized, axis=0, return_index=True, return_inverse=True
    )
    bone_indices[:] = bone_indices[first[inverse]]
    weights[:] = weights[first[inverse]]


def _runtime_pivots(spec: RigSpec, positions: np.ndarray) -> np.ndarray:
    lower = positions.min(axis=0)
    upper = positions.max(axis=0)
    spans = upper - lower
    result = np.empty((len(spec.bones), 3), dtype=np.float32)
    for bone_index, bone in enumerate(spec.bones):
        result[bone_index] = (
            lower[0] + bone.pivot[0] * spans[0],
            upper[1] - bone.pivot[1] * spans[1],
            lower[2] + bone.pivot[2] * spans[2],
        )
    return result


def _parent_indices(spec: RigSpec) -> Tuple[int, ...]:
    indices = {bone.name: index for index, bone in enumerate(spec.bones)}
    return tuple(-1 if bone.parent is None else indices[bone.parent] for bone in spec.bones)


def encode_umskin1(rig: WeightedRig) -> bytes:
    bone_count = len(rig.bone_names)
    vertex_count = len(rig.positions)
    triangle_count = len(rig.triangles)
    if not 0 < bone_count <= MAX_BONES:
        raise ValueError("Weighted rig bone count is outside the supported range")
    if not 0 < vertex_count <= MAX_VERTICES:
        raise ValueError("Weighted rig vertex count is outside the supported range")
    if not 0 < triangle_count <= MAX_TRIANGLES:
        raise ValueError("Weighted rig triangle count is outside the supported range")
    payload = bytearray(MAGIC)
    payload.extend(struct.pack("<H", bone_count))
    for index, name in enumerate(rig.bone_names):
        encoded = name.encode("utf-8")
        if not encoded or len(encoded) > 128:
            raise ValueError(f"Invalid weighted bone name: {name!r}")
        payload.extend(struct.pack("<H", len(encoded)))
        payload.extend(encoded)
        payload.extend(struct.pack("<h3f", rig.parents[index], *rig.pivots[index]))
    payload.extend(struct.pack("<I", vertex_count))
    for vertex in range(vertex_count):
        values = (
            *rig.positions[vertex],
            *rig.uvs[vertex],
            *rig.bone_indices[vertex],
            *rig.weights[vertex],
        )
        if not all(math.isfinite(float(value)) for value in values):
            raise ValueError("Weighted runtime vertex contains a non-finite value")
        payload.extend(VERTEX_STRUCT.pack(*values))
    payload.extend(struct.pack("<I", triangle_count))
    for triangle in rig.triangles:
        payload.extend(struct.pack("<3I", *(int(vertex) for vertex in triangle)))
    return bytes(payload)


def decode_umskin1(payload: bytes) -> DecodedWeightedRig:
    view = memoryview(payload)
    if len(view) < len(MAGIC) + 2 or bytes(view[: len(MAGIC)]) != MAGIC:
        raise ValueError("Weighted runtime mesh has an invalid header")
    offset = len(MAGIC)

    def take(fmt: str) -> Tuple[object, ...]:
        nonlocal offset
        size = struct.calcsize(fmt)
        if offset + size > len(view):
            raise ValueError("Weighted runtime mesh is truncated")
        values = struct.unpack_from(fmt, view, offset)
        offset += size
        return values

    bone_count = int(take("<H")[0])
    if not 0 < bone_count <= MAX_BONES:
        raise ValueError("Weighted runtime mesh has an invalid bone count")
    names = []
    parents = []
    pivots = np.empty((bone_count, 3), dtype=np.float32)
    for bone in range(bone_count):
        name_length = int(take("<H")[0])
        if not 0 < name_length <= 128 or offset + name_length > len(view):
            raise ValueError("Weighted runtime mesh has an invalid bone name")
        name = bytes(view[offset : offset + name_length]).decode("utf-8")
        offset += name_length
        parent, pivot_x, pivot_y, pivot_z = take("<h3f")
        if name in names or int(parent) >= bone or int(parent) < -1:
            raise ValueError("Weighted runtime mesh has an invalid bone hierarchy")
        if not all(math.isfinite(value) for value in (pivot_x, pivot_y, pivot_z)):
            raise ValueError("Weighted runtime mesh has a non-finite pivot")
        names.append(name)
        parents.append(int(parent))
        pivots[bone] = (pivot_x, pivot_y, pivot_z)
    vertex_count = int(take("<I")[0])
    if not 0 < vertex_count <= MAX_VERTICES:
        raise ValueError("Weighted runtime mesh has an invalid vertex count")
    positions = np.empty((vertex_count, 3), dtype=np.float32)
    uvs = np.empty((vertex_count, 2), dtype=np.float32)
    bone_indices = np.empty((vertex_count, 4), dtype=np.uint8)
    weights = np.empty((vertex_count, 4), dtype=np.float32)
    for vertex in range(vertex_count):
        values = take(VERTEX_STRUCT.format)
        positions[vertex] = values[0:3]
        uvs[vertex] = values[3:5]
        bone_indices[vertex] = values[5:9]
        weights[vertex] = values[9:13]
        if np.any(bone_indices[vertex] >= bone_count):
            raise ValueError("Weighted runtime vertex references an unknown bone")
        if not np.isfinite(positions[vertex]).all() or not np.isfinite(uvs[vertex]).all():
            raise ValueError("Weighted runtime vertex contains non-finite geometry")
        if not np.isfinite(weights[vertex]).all() or np.any(weights[vertex] < 0.0):
            raise ValueError("Weighted runtime vertex contains invalid weights")
        if abs(float(weights[vertex].sum()) - 1.0) > 0.0001:
            raise ValueError("Weighted runtime vertex weights are not normalized")
    triangle_count = int(take("<I")[0])
    if not 0 < triangle_count <= MAX_TRIANGLES:
        raise ValueError("Weighted runtime mesh has an invalid triangle count")
    triangles = np.empty((triangle_count, 3), dtype=np.int32)
    for triangle in range(triangle_count):
        values = take("<3I")
        if any(int(vertex) >= vertex_count for vertex in values):
            raise ValueError("Weighted runtime triangle references an unknown vertex")
        triangles[triangle] = values
    if offset != len(view):
        raise ValueError("Weighted runtime mesh contains trailing bytes")
    return DecodedWeightedRig(
        bone_names=tuple(names),
        parents=tuple(parents),
        pivots=pivots,
        positions=positions,
        uvs=uvs,
        triangles=triangles,
        bone_indices=bone_indices,
        weights=weights,
    )


def build_report(rig: WeightedRig) -> dict:
    return {
        "mob": rig.name,
        "format": "UMSKIN1",
        "weight_source": rig.weight_source,
        "bones": list(rig.bone_names),
        "vertices": len(rig.positions),
        "source_triangles": rig.source_triangles,
        "output_triangles": len(rig.triangles),
        "discarded_triangles": rig.source_triangles - len(rig.triangles),
        "uv_sha256": hashlib.sha256(rig.uvs.tobytes()).hexdigest(),
        "weights_sha256": hashlib.sha256(rig.weights.tobytes()).hexdigest(),
        "skeleton_sha256": hashlib.sha256(
            "\n".join(
                f"{name}:{parent}:{','.join(map(str, rig.pivots[index]))}"
                for index, (name, parent) in enumerate(zip(rig.bone_names, rig.parents))
            ).encode("utf-8")
        ).hexdigest(),
    }


def _atomic_write(path: Path, payload: bytes) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary_name = tempfile.mkstemp(
        prefix=f".{path.name}.", suffix=".tmp", dir=path.parent
    )
    temporary = Path(temporary_name)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def export_weighted(name: str, mesh_path: Path, report_path: Path) -> dict:
    rig = build_weighted_rig(name)
    report = build_report(rig)
    _atomic_write(Path(mesh_path), encode_umskin1(rig))
    _atomic_write(
        Path(report_path),
        (json.dumps(report, indent=2, sort_keys=True) + "\n").encode("utf-8"),
    )
    return report


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mob", choices=tuple(RIG_SPECS))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        report = export_weighted(args.mob, args.output, args.report)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"WEIGHTED_RUNTIME_EXPORT_FAILED: {exc}\n")
    print(
        "WEIGHTED_RUNTIME_EXPORT_PASS "
        f"MOB={args.mob} BONES={len(report['bones'])} "
        f"TRIANGLES={report['output_triangles']} OUTPUT={args.output}"
    )
    return 0


def _husk_raw_weights(units: np.ndarray, names: Tuple[str, ...]) -> np.ndarray:
    index = {name: position for position, name in enumerate(names)}
    raw = np.zeros((len(units), len(names)), dtype=np.float64)
    x = units[:, 0] - 0.5
    y = units[:, 1]
    arm = (np.abs(x) > 0.20) & (y > 0.32) & (y < 0.77)
    leg = (~arm) & (np.abs(x) > 0.035) & (y < 0.44)
    body = ~(arm | leg)

    _assign_chain(
        raw,
        np.flatnonzero(body),
        y,
        [index[name] for name in ("pelvis", "spine_lower", "chest", "neck", "head")],
        (0.38, 0.48, 0.67, 0.76, 0.82),
    )
    # The approved voxel head has a clear lower edge at normalized Y=.76.
    # Keep it rigid instead of blending thousands of face vertices into the
    # neck; otherwise head tracking visibly stretches the jaw and collar.
    _assign_hard(raw, np.flatnonzero(body & (y >= 0.76)), index["head"])

    for side, side_mask in (("left", x < 0.0), ("right", x >= 0.0)):
        arm_rows = np.flatnonzero(arm & side_mask)
        hand_rows = arm_rows[y[arm_rows] <= 0.42]
        articulated_arm_rows = arm_rows[y[arm_rows] > 0.42]
        _assign_hard(raw, hand_rows, index[f"hand_{side}"])
        _assign_chain(
            raw,
            articulated_arm_rows,
            y,
            [index[f"lower_arm_{side}"], index[f"upper_arm_{side}"], index["chest"]],
            (0.46, 0.62, 0.76),
        )

        leg_rows = np.flatnonzero(leg & side_mask)
        foot_rows = leg_rows[y[leg_rows] <= 0.10]
        articulated_leg_rows = leg_rows[y[leg_rows] > 0.10]
        _assign_hard(raw, foot_rows, index[f"foot_{side}"])
        _assign_chain(
            raw,
            articulated_leg_rows,
            y,
            [index[f"shin_{side}"], index[f"thigh_{side}"], index["pelvis"]],
            (0.18, 0.34, 0.46),
        )
    return raw


def _ocelot_raw_weights(units: np.ndarray, names: Tuple[str, ...]) -> np.ndarray:
    index = {name: position for position, name in enumerate(names)}
    raw = np.zeros((len(units), len(names)), dtype=np.float64)
    x = units[:, 0] - 0.5
    y = units[:, 1]
    z = units[:, 2]
    ear = (y > 0.74) & (z < 0.31) & (np.abs(x) > 0.05)
    # The approved ocelot source starts its lower muzzle near normalized Z=.20;
    # the former Z<.18 cut selected no vertices and left the jaw bone inert.
    # Keep this central and below the eyes so the jaw can open without pulling
    # cheeks, ears, front legs, or the neck along with it.
    jaw = (
        (~ear)
        & (np.abs(x) < 0.25)
        & (z > 0.19)
        & (z < 0.35)
        & (y > 0.34)
        & (y < 0.52)
    )
    leg = (~ear) & (~jaw) & (y < 0.46) & (np.abs(x) > 0.12)
    tail = (~ear) & (~jaw) & (~leg) & (z > 0.72) & (y > 0.25)
    body = ~(ear | jaw | leg | tail)

    _assign_chain(
        raw,
        np.flatnonzero(body),
        z,
        [index[name] for name in ("head", "neck", "chest", "spine_mid", "pelvis")],
        (0.16, 0.23, 0.35, 0.52, 0.68),
    )
    _assign_hard(raw, np.flatnonzero(jaw), index["jaw"])
    _assign_hard(raw, np.flatnonzero(ear & (x < 0.0)), index["ear_left"])
    _assign_hard(raw, np.flatnonzero(ear & (x >= 0.0)), index["ear_right"])
    _assign_chain(
        raw,
        np.flatnonzero(tail),
        z,
        [index[name] for name in ("pelvis", "tail_base", "tail_mid", "tail_tip")],
        (0.68, 0.78, 0.88, 0.97),
    )

    for side, side_mask in (("left", x < 0.0), ("right", x >= 0.0)):
        for station, station_mask, chain, centers in (
            (
                "front",
                z < 0.50,
                (f"front_lower_{side}", f"front_upper_{side}", "chest"),
                (0.18, 0.36, 0.50),
            ),
            (
                "hind",
                z >= 0.50,
                (f"hind_shin_{side}", f"hind_thigh_{side}", "pelvis"),
                (0.18, 0.36, 0.50),
            ),
        ):
            rows = np.flatnonzero(leg & side_mask & station_mask)
            paw_name = f"{station}_paw_{side}"
            paw_rows = rows[y[rows] <= 0.12]
            articulated_rows = rows[y[rows] > 0.12]
            _assign_hard(raw, paw_rows, index[paw_name])
            _assign_chain(
                raw,
                articulated_rows,
                y,
                [index[name] for name in chain],
                centers,
            )
    return raw


def _transform_bind_positions(
    source_positions: np.ndarray,
    bind_positions: np.ndarray,
    spec: RigSpec,
) -> np.ndarray:
    source = np.asarray(source_positions, dtype=np.float64)
    bind = np.asarray(bind_positions, dtype=np.float64)
    source_lower = source.min(axis=0)
    source_upper = source.max(axis=0)
    source_span = float((source_upper - source_lower)[spec.fit_axis])
    if source_span <= 0.0:
        raise ValueError("Verified skin source has zero size on its fit axis")
    scale = spec.fit_span / source_span
    result = bind * scale
    result[:, 0] -= (source_lower[0] + source_upper[0]) * scale / 2.0
    result[:, 2] -= (source_lower[2] + source_upper[2]) * scale / 2.0
    result[:, 1] -= source_lower[1] * scale
    result[:, 1] = 24.0 - result[:, 1]
    if not np.isfinite(result).all():
        raise ValueError("Verified skin produced non-finite runtime pivots")
    return result.astype(np.float32)


def _build_from_verified_skin(name: str, spec: RigSpec, skin: VerifiedSkin) -> WeightedRig:
    expected_names = tuple(bone.name for bone in spec.bones)
    if skin.bone_names != expected_names:
        raise ValueError(
            f"Verified skin bones for {name} do not match the approved contract"
        )
    expected_parents = _parent_indices(spec)
    if skin.parents != expected_parents:
        raise ValueError(
            f"Verified skin hierarchy for {name} does not match the approved contract"
        )
    source_positions = np.asarray(skin.positions, dtype=np.float64)
    positions = transform_positions(
        source_positions,
        longest_span=None,
        fit_axis=spec.fit_axis,
        fit_span=spec.fit_span,
    ).astype(np.float32)
    return WeightedRig(
        name=name,
        bone_names=skin.bone_names,
        parents=skin.parents,
        pivots=_transform_bind_positions(source_positions, skin.bind_positions, spec),
        positions=positions,
        uvs=np.asarray(skin.uvs, dtype=np.float32),
        triangles=np.asarray(skin.triangles, dtype=np.int32),
        bone_indices=np.asarray(skin.bone_indices, dtype=np.uint8),
        weights=np.asarray(skin.weights, dtype=np.float32),
        source_triangles=len(skin.triangles),
        weight_source="verified_glb_skin",
    )


@lru_cache(maxsize=32)
def build_weighted_rig(name: str) -> WeightedRig:
    try:
        spec = RIG_SPECS[name]
    except KeyError as exc:
        raise ValueError(f"Unknown weighted Tripo mob: {name}") from exc
    if spec.rigged_source is not None:
        skin = load_verified_skin(PROJECT_ROOT / spec.rigged_source)
        return _build_from_verified_skin(name, spec, skin)
    if not spec.allow_heuristic_fallback:
        raise ValueError(
            f"Verified skin is missing and heuristic fallback is not approved for {name}"
        )
    mesh = load_glb(PROJECT_ROOT / spec.source)
    source_positions = np.asarray(mesh.positions, dtype=np.float64)
    lower = source_positions.min(axis=0)
    spans = source_positions.max(axis=0) - lower
    if np.any(spans <= 0.0):
        raise ValueError("Weighted mesh must have non-zero bounds on every axis")
    units = (source_positions - lower) / spans
    names = tuple(bone.name for bone in spec.bones)
    if name == "rooted_husk":
        raw = _husk_raw_weights(units, names)
    elif name == "ocelot":
        raw = _ocelot_raw_weights(units, names)
    else:
        raise ValueError(f"Missing weighted classifier for {name}")
    bone_indices, weights = _normalize_top_four(raw)
    _weld_weight_vectors(source_positions, bone_indices, weights)
    positions = transform_positions(
        source_positions,
        longest_span=None,
        fit_axis=spec.fit_axis,
        fit_span=spec.fit_span,
    ).astype(np.float32)
    uvs = np.asarray(mesh.uvs, dtype=np.float32)
    triangles = np.asarray(mesh.triangles, dtype=np.int32)
    if uvs.shape != (len(positions), 2):
        raise ValueError("Weighted mesh UV count does not match its positions")
    if triangles.ndim != 2 or triangles.shape[1] != 3 or not len(triangles):
        raise ValueError("Weighted mesh triangles must be a non-empty Nx3 array")
    if triangles.min() < 0 or triangles.max() >= len(positions):
        raise ValueError("Weighted mesh contains an invalid vertex index")
    return WeightedRig(
        name=name,
        bone_names=names,
        parents=_parent_indices(spec),
        pivots=_runtime_pivots(spec, positions),
        positions=positions,
        uvs=uvs,
        triangles=triangles,
        bone_indices=bone_indices,
        weights=weights,
        source_triangles=len(triangles),
        weight_source="heuristic_legacy",
    )


def _bone(
    name: str,
    parent: Optional[str],
    x: float,
    y: float,
    z: float,
) -> BoneSpec:
    return BoneSpec(name, parent, (x, y, z))


ROOTED_HUSK_BONES = (
    _bone("root", None, 0.50, 0.00, 0.50),
    _bone("pelvis", "root", 0.50, 0.38, 0.50),
    _bone("spine_lower", "pelvis", 0.50, 0.48, 0.50),
    _bone("chest", "spine_lower", 0.50, 0.67, 0.50),
    _bone("neck", "chest", 0.50, 0.78, 0.50),
    _bone("head", "neck", 0.50, 0.80, 0.50),
    _bone("upper_arm_left", "chest", 0.30, 0.72, 0.50),
    _bone("lower_arm_left", "upper_arm_left", 0.23, 0.54, 0.50),
    _bone("hand_left", "lower_arm_left", 0.23, 0.40, 0.50),
    _bone("upper_arm_right", "chest", 0.70, 0.72, 0.50),
    _bone("lower_arm_right", "upper_arm_right", 0.77, 0.54, 0.50),
    _bone("hand_right", "lower_arm_right", 0.77, 0.40, 0.50),
    _bone("axe_anchor", "hand_right", 0.77, 0.36, 0.43),
    _bone("thigh_left", "pelvis", 0.43, 0.38, 0.50),
    _bone("shin_left", "thigh_left", 0.43, 0.22, 0.50),
    _bone("foot_left", "shin_left", 0.43, 0.05, 0.44),
    _bone("thigh_right", "pelvis", 0.57, 0.38, 0.50),
    _bone("shin_right", "thigh_right", 0.57, 0.22, 0.50),
    _bone("foot_right", "shin_right", 0.57, 0.05, 0.44),
)


OCELOT_BONES = (
    _bone("root", None, 0.50, 0.00, 0.50),
    _bone("pelvis", "root", 0.50, 0.48, 0.68),
    _bone("spine_mid", "pelvis", 0.50, 0.58, 0.52),
    _bone("chest", "spine_mid", 0.50, 0.62, 0.35),
    _bone("neck", "chest", 0.50, 0.67, 0.23),
    _bone("head", "neck", 0.50, 0.68, 0.16),
    _bone("jaw", "head", 0.50, 0.60, 0.08),
    _bone("ear_left", "head", 0.38, 0.82, 0.17),
    _bone("ear_right", "head", 0.62, 0.82, 0.17),
    _bone("front_upper_left", "chest", 0.35, 0.51, 0.33),
    _bone("front_lower_left", "front_upper_left", 0.35, 0.29, 0.33),
    _bone("front_paw_left", "front_lower_left", 0.35, 0.08, 0.28),
    _bone("front_upper_right", "chest", 0.65, 0.51, 0.33),
    _bone("front_lower_right", "front_upper_right", 0.65, 0.29, 0.33),
    _bone("front_paw_right", "front_lower_right", 0.65, 0.08, 0.28),
    _bone("hind_thigh_left", "pelvis", 0.35, 0.50, 0.69),
    _bone("hind_shin_left", "hind_thigh_left", 0.35, 0.28, 0.69),
    _bone("hind_paw_left", "hind_shin_left", 0.35, 0.08, 0.63),
    _bone("hind_thigh_right", "pelvis", 0.65, 0.50, 0.69),
    _bone("hind_shin_right", "hind_thigh_right", 0.65, 0.28, 0.69),
    _bone("hind_paw_right", "hind_shin_right", 0.65, 0.08, 0.63),
    _bone("tail_base", "pelvis", 0.50, 0.62, 0.78),
    _bone("tail_mid", "tail_base", 0.50, 0.56, 0.88),
    _bone("tail_tip", "tail_mid", 0.50, 0.50, 0.97),
)


RIG_SPECS: Mapping[str, RigSpec] = {
    "rooted_husk": RigSpec(
        source=Path(
            "Modelle/Exports/rooted_husk_v1/tripo_export/"
            "rooted_husk_tripo_retopo50k_textured_4k_20260821.glb"
        ),
        front_axis="-Z",
        fit_axis=1,
        fit_span=31.2,
        bones=ROOTED_HUSK_BONES,
        allow_heuristic_fallback=True,
    ),
    "ocelot": RigSpec(
        source=Path(
            "Modelle/Exports/ocelot_v1/source/ocelot_runtime_optimized_4k.glb"
        ),
        front_axis="-Z",
        fit_axis=2,
        fit_span=23.2,
        bones=OCELOT_BONES,
        allow_heuristic_fallback=True,
    ),
}


if __name__ == "__main__":
    raise SystemExit(main())
