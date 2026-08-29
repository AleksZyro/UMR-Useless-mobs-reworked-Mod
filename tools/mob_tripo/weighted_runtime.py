"""Deterministic weighted-rig specifications for approved exact Tripo mobs."""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Mapping, Optional, Sequence, Tuple

import numpy as np

from tools.corrupted_silverfish_v5.tripo_voxel import load_glb
from tools.mob_tripo.exact_runtime import transform_positions


PROJECT_ROOT = Path(__file__).resolve().parents[2]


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
    positions: np.ndarray
    uvs: np.ndarray
    triangles: np.ndarray
    bone_indices: np.ndarray
    weights: np.ndarray
    source_triangles: int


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
    jaw = (~ear) & (z < 0.18) & (y < 0.60) & (y > 0.35)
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


@lru_cache(maxsize=2)
def build_weighted_rig(name: str) -> WeightedRig:
    try:
        spec = RIG_SPECS[name]
    except KeyError as exc:
        raise ValueError(f"Unknown weighted Tripo mob: {name}") from exc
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
        positions=positions,
        uvs=uvs,
        triangles=triangles,
        bone_indices=bone_indices,
        weights=weights,
        source_triangles=len(triangles),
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
            "rooted_husk_tripo_textured_4k_20260821.glb"
        ),
        front_axis="-Z",
        fit_axis=1,
        fit_span=31.2,
        bones=ROOTED_HUSK_BONES,
    ),
    "ocelot": RigSpec(
        source=Path(
            "Modelle/Exports/ocelot_v1/source/ocelot_runtime_optimized_4k.glb"
        ),
        front_axis="-Z",
        fit_axis=2,
        fit_span=23.2,
        bones=OCELOT_BONES,
    ),
}
