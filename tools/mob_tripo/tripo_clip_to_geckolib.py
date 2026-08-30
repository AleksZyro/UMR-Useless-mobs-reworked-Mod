"""Convert validated generator animation channels into GeckoLib animation JSON."""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

from tools.mob_tripo.rigged_glb import PreflightError, load_animation_clips


class ClipConversionError(ValueError):
    """Raised when an animation or attachment contract is unsafe to export."""


def _finite_vector(value: Any, width: int, label: str) -> list[float]:
    if not isinstance(value, Sequence) or isinstance(value, (str, bytes)) or len(value) != width:
        raise ClipConversionError(f"{label} must contain exactly {width} values")
    result = [float(component) for component in value]
    if not all(math.isfinite(component) for component in result):
        raise ClipConversionError(f"{label} must contain only finite values")
    return result


def quaternion_to_euler_xyz_degrees(quaternion: Sequence[float]) -> list[float]:
    """Convert an XYZW glTF quaternion to normalized XYZ Euler degrees."""

    x, y, z, w = _finite_vector(quaternion, 4, "quaternion")
    length = math.sqrt(x * x + y * y + z * z + w * w)
    if length <= 1.0e-12:
        raise ClipConversionError("quaternion length must be positive")
    x, y, z, w = (component / length for component in (x, y, z, w))
    roll = math.atan2(2.0 * (w * x + y * z), 1.0 - 2.0 * (x * x + y * y))
    pitch_term = 2.0 * (w * y - z * x)
    pitch = math.copysign(math.pi / 2.0, pitch_term) if abs(pitch_term) >= 1.0 else math.asin(pitch_term)
    yaw = math.atan2(2.0 * (w * z + x * y), 1.0 - 2.0 * (y * y + z * z))
    result = [math.degrees(roll), math.degrees(pitch), math.degrees(yaw)]
    return [0.0 if abs(value) < 1.0e-10 else value for value in result]


def _time_key(value: float) -> str:
    rounded = round(value, 6)
    if rounded == 0.0:
        rounded = 0.0
    text = f"{rounded:.6f}".rstrip("0").rstrip(".")
    return text + ".0" if "." not in text else text


def convert_clip(
    clip: Mapping[str, Any],
    *,
    bone_mapping: Mapping[str, str],
    target_bones: Iterable[str],
    animation_name: str | None = None,
    time_scale: float = 1.0,
    loop: bool = True,
    root_bone: str = "root",
) -> dict[str, Any]:
    """Convert normalized glTF-style channels into one GeckoLib animation."""

    if not math.isfinite(time_scale) or time_scale <= 0.0:
        raise ClipConversionError("time_scale must be finite and positive")
    channels = clip.get("channels")
    if not isinstance(channels, list) or not channels:
        raise ClipConversionError("clip must contain at least one channel")
    targets = set(target_bones)
    if not targets:
        raise ClipConversionError("target_bones cannot be empty")
    output_name = animation_name or str(clip.get("name") or "animation.umr.unnamed")
    bones: dict[str, dict[str, dict[str, dict[str, list[float]]]]] = {}
    duration = 0.0
    path_names = {"translation": "position", "rotation": "rotation", "scale": "scale"}
    for index, channel in enumerate(channels):
        if not isinstance(channel, Mapping):
            raise ClipConversionError(f"channel {index} must be an object")
        source_bone = channel.get("bone")
        if source_bone not in bone_mapping:
            raise ClipConversionError(f"missing bone mapping for {source_bone!r}")
        target_bone = bone_mapping[source_bone]
        if target_bone not in targets:
            raise ClipConversionError(f"mapped target bone does not exist: {target_bone}")
        source_path = channel.get("path")
        if source_path not in path_names:
            raise ClipConversionError(f"unsupported channel path: {source_path!r}")
        times = channel.get("times")
        values = channel.get("values")
        if not isinstance(times, list) or not isinstance(values, list) or len(times) != len(values) or not times:
            raise ClipConversionError(f"channel {index} sample count does not match")
        numeric_times = [float(time) for time in times]
        if not all(math.isfinite(time) and time >= 0.0 for time in numeric_times):
            raise ClipConversionError(f"channel {index} times must be finite and nonnegative")
        if any(right <= left for left, right in zip(numeric_times, numeric_times[1:])):
            raise ClipConversionError(f"channel {index} times must be strictly increasing")
        output_path = path_names[source_path]
        keyframes = bones.setdefault(target_bone, {}).setdefault(output_path, {})
        for time, value in zip(numeric_times, values):
            scaled_time = time * time_scale
            key = _time_key(scaled_time)
            if key in keyframes:
                raise ClipConversionError(
                    f"duplicate {output_path} keyframe for {target_bone} at {key}"
                )
            if source_path == "rotation":
                vector = quaternion_to_euler_xyz_degrees(value)
            else:
                vector = _finite_vector(value, 3, f"channel {index} {source_path}")
                if source_path == "translation" and target_bone == root_bone:
                    vector = [0.0, vector[1], 0.0]
            keyframes[key] = {"vector": vector}
            duration = max(duration, scaled_time)
    return {
        "format_version": "1.8.0",
        "animations": {
            output_name: {
                "loop": bool(loop),
                "animation_length": round(duration, 6),
                "bones": bones,
            }
        },
    }


def convert_glb_clip(
    path: Path,
    *,
    clip_name: str,
    bone_mapping: Mapping[str, str],
    target_bones: Iterable[str],
    animation_name: str | None = None,
    time_scale: float = 1.0,
    loop: bool = True,
    root_bone: str = "root",
) -> dict[str, Any]:
    """Read one validated GLB clip and convert it into GeckoLib JSON."""

    try:
        clips = load_animation_clips(path)
    except (OSError, PreflightError) as exc:
        raise ClipConversionError(f"GLB clip cannot be loaded: {exc}") from exc
    if clip_name not in clips:
        raise ClipConversionError(f"GLB clip does not exist: {clip_name}")
    return convert_clip(
        clips[clip_name],
        bone_mapping=bone_mapping,
        target_bones=target_bones,
        animation_name=animation_name,
        time_scale=time_scale,
        loop=loop,
        root_bone=root_bone,
    )


def load_attachment_contracts(path: Path) -> dict[str, Any]:
    """Load and validate stable UMR bone attachments used by renderers and attacks."""

    try:
        document = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ClipConversionError(f"attachment contract cannot be read: {path}") from exc
    if not isinstance(document, dict) or document.get("schema_version") != 1:
        raise ClipConversionError("attachment schema_version must be 1")
    contracts = document.get("contracts")
    if not isinstance(contracts, dict) or not contracts:
        raise ClipConversionError("attachment contracts must be a non-empty object")
    allowed_kinds = {
        "held_item",
        "hand",
        "bite",
        "particle_origin",
        "projectile_origin",
    }
    for mob_id, contract in contracts.items():
        if not isinstance(mob_id, str) or not mob_id or not isinstance(contract, dict):
            raise ClipConversionError("attachment contract has an invalid mob id")
        attachments = contract.get("attachments")
        if not isinstance(attachments, list) or not attachments:
            raise ClipConversionError(f"{mob_id} attachments must be a non-empty list")
        seen = set()
        for index, attachment in enumerate(attachments):
            if not isinstance(attachment, dict):
                raise ClipConversionError(f"{mob_id} attachment {index} must be an object")
            attachment_id = attachment.get("id")
            if not isinstance(attachment_id, str) or not attachment_id:
                raise ClipConversionError(f"{mob_id} attachment {index} has no id")
            if attachment_id in seen:
                raise ClipConversionError(f"{mob_id} has duplicate attachment id: {attachment_id}")
            seen.add(attachment_id)
            if attachment.get("kind") not in allowed_kinds:
                raise ClipConversionError(f"{mob_id}.{attachment_id} has an invalid kind")
            if not isinstance(attachment.get("bone"), str) or not attachment["bone"]:
                raise ClipConversionError(f"{mob_id}.{attachment_id} has no bone")
            parent = attachment.get("parent")
            if parent is not None and (not isinstance(parent, str) or not parent):
                raise ClipConversionError(f"{mob_id}.{attachment_id} has an invalid parent")
            _finite_vector(attachment.get("translation"), 3, f"{mob_id}.{attachment_id} translation")
            _finite_vector(attachment.get("rotation"), 3, f"{mob_id}.{attachment_id} rotation")
    return document


def validate_attachment_hierarchies(
    document: Mapping[str, Any],
    hierarchies: Mapping[str, Mapping[str, str | None]],
) -> None:
    """Cross-check attachment bones and parents against authored rig hierarchies.

    ``load_attachment_contracts`` validates the JSON shape. This second pass is
    deliberately separate because not every contract is migrated to a weighted
    rig yet. Callers provide the authoritative hierarchies that are available;
    every supplied mob must have a matching contract.
    """

    contracts = document.get("contracts")
    if not isinstance(contracts, Mapping):
        raise ClipConversionError("attachment contracts must be an object")
    for mob_id, hierarchy in hierarchies.items():
        contract = contracts.get(mob_id)
        if not isinstance(contract, Mapping):
            raise ClipConversionError(f"missing attachment contract for rig: {mob_id}")
        attachments = contract.get("attachments")
        if not isinstance(attachments, list):
            raise ClipConversionError(f"{mob_id} attachments must be a list")
        for attachment in attachments:
            if not isinstance(attachment, Mapping):
                raise ClipConversionError(f"{mob_id} attachment must be an object")
            attachment_id = attachment.get("id", "<unknown>")
            bone = attachment.get("bone")
            if bone not in hierarchy:
                raise ClipConversionError(
                    f"{mob_id}.{attachment_id} references missing bone: {bone}"
                )
            expected_parent = attachment.get("parent")
            actual_parent = hierarchy[bone]
            if actual_parent != expected_parent:
                raise ClipConversionError(
                    f"{mob_id}.{attachment_id} parent mismatch for {bone}: "
                    f"contract={expected_parent!r}, rig={actual_parent!r}"
                )
