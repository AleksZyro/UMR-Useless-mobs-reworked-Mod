"""Deterministic weighted-rig specifications for approved exact Tripo mobs."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Mapping, Optional, Tuple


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
