"""Strict preflight validation for externally generated rigged GLB candidates."""

from __future__ import annotations

import base64
from dataclasses import dataclass
import hashlib
import json
import math
from pathlib import Path
import struct
from typing import Any, Mapping, Sequence

import numpy as np


class PreflightError(ValueError):
    """Raised when a GLB candidate is unsafe to promote into the UMR pipeline."""


@dataclass(frozen=True)
class VerifiedSkin:
    """Geometry and authored skinning extracted after strict GLB validation."""

    bone_names: tuple[str, ...]
    parents: tuple[int, ...]
    bind_positions: np.ndarray
    positions: np.ndarray
    uvs: np.ndarray
    triangles: np.ndarray
    bone_indices: np.ndarray
    weights: np.ndarray


_COMPONENTS = {
    5120: ("b", 1),
    5121: ("B", 1),
    5122: ("h", 2),
    5123: ("H", 2),
    5125: ("I", 4),
    5126: ("f", 4),
}
_WIDTHS = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def _load_glb(path: Path) -> tuple[dict[str, Any], bytes, bytes]:
    payload = Path(path).read_bytes()
    if len(payload) < 20 or payload[:4] != b"glTF":
        raise PreflightError("candidate is not a binary glTF file")
    version, declared_length = struct.unpack_from("<II", payload, 4)
    if version != 2 or declared_length != len(payload):
        raise PreflightError("candidate must be a complete glTF 2.0 GLB")
    offset = 12
    document = None
    binary = b""
    while offset < len(payload):
        if offset + 8 > len(payload):
            raise PreflightError("GLB chunk header is truncated")
        length, chunk_type = struct.unpack_from("<I4s", payload, offset)
        offset += 8
        if offset + length > len(payload):
            raise PreflightError("GLB chunk is truncated")
        chunk = payload[offset : offset + length]
        offset += length
        if chunk_type == b"JSON":
            try:
                document = json.loads(chunk.rstrip(b" \x00").decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                raise PreflightError("GLB JSON chunk is invalid") from exc
        elif chunk_type == b"BIN\x00":
            binary = chunk
    if not isinstance(document, dict):
        raise PreflightError("GLB has no JSON document")
    buffers = document.get("buffers", [])
    if len(buffers) != 1 or buffers[0].get("uri") is not None:
        raise PreflightError("GLB must contain exactly one embedded binary buffer")
    if int(buffers[0].get("byteLength", -1)) > len(binary):
        raise PreflightError("embedded binary buffer is shorter than declared")
    return document, binary, payload


def _normalized(value: int, component_type: int) -> float:
    if component_type == 5120:
        return max(float(value) / 127.0, -1.0)
    if component_type == 5121:
        return float(value) / 255.0
    if component_type == 5122:
        return max(float(value) / 32767.0, -1.0)
    if component_type == 5123:
        return float(value) / 65535.0
    return float(value)


def _accessor(document: Mapping[str, Any], binary: bytes, index: int) -> list[tuple[float, ...]]:
    accessors = document.get("accessors", [])
    views = document.get("bufferViews", [])
    if not isinstance(index, int) or not 0 <= index < len(accessors):
        raise PreflightError("accessor reference is invalid")
    accessor = accessors[index]
    if "sparse" in accessor:
        raise PreflightError("sparse accessors are not accepted by the UMR preflight")
    view_index = accessor.get("bufferView")
    if not isinstance(view_index, int) or not 0 <= view_index < len(views):
        raise PreflightError("accessor has no valid buffer view")
    component_type = accessor.get("componentType")
    accessor_type = accessor.get("type")
    if component_type not in _COMPONENTS or accessor_type not in _WIDTHS:
        raise PreflightError("accessor component or shape is unsupported")
    count = accessor.get("count")
    if not isinstance(count, int) or count <= 0:
        raise PreflightError("accessor count must be positive")
    code, component_size = _COMPONENTS[component_type]
    width = _WIDTHS[accessor_type]
    packed_size = component_size * width
    view = views[view_index]
    stride = int(view.get("byteStride", packed_size))
    if stride < packed_size:
        raise PreflightError("accessor stride is smaller than its packed value")
    start = int(view.get("byteOffset", 0)) + int(accessor.get("byteOffset", 0))
    view_end = int(view.get("byteOffset", 0)) + int(view.get("byteLength", 0))
    end = start + (count - 1) * stride + packed_size
    if start < 0 or end > view_end or end > len(binary):
        raise PreflightError("accessor extends beyond its buffer view")
    unpacker = struct.Struct("<" + code * width)
    normalize = bool(accessor.get("normalized", False)) and component_type != 5126
    result = []
    for row in range(count):
        values = unpacker.unpack_from(binary, start + row * stride)
        if normalize:
            values = tuple(_normalized(value, component_type) for value in values)
        result.append(tuple(float(value) for value in values))
    return result


def _parents_and_cycles(nodes: Sequence[Mapping[str, Any]]) -> list[int]:
    parents = [-1] * len(nodes)
    for parent, node in enumerate(nodes):
        for child in node.get("children", []):
            if not isinstance(child, int) or not 0 <= child < len(nodes):
                raise PreflightError("joint hierarchy references an invalid node")
            if parents[child] != -1:
                raise PreflightError("joint hierarchy gives one node multiple parents")
            parents[child] = parent
    state = [0] * len(nodes)

    def visit(node: int) -> None:
        if state[node] == 1:
            raise PreflightError("joint hierarchy contains a cycle")
        if state[node] == 2:
            return
        state[node] = 1
        for child in nodes[node].get("children", []):
            visit(child)
        state[node] = 2

    for node in range(len(nodes)):
        visit(node)
    return parents


def _image_bytes(document: Mapping[str, Any], binary: bytes, image: Mapping[str, Any]) -> bytes:
    if isinstance(image.get("bufferView"), int):
        views = document.get("bufferViews", [])
        index = image["bufferView"]
        if not 0 <= index < len(views):
            raise PreflightError("texture buffer view is invalid")
        view = views[index]
        start = int(view.get("byteOffset", 0))
        end = start + int(view.get("byteLength", 0))
        if start < 0 or end > len(binary):
            raise PreflightError("texture extends beyond the binary buffer")
        return binary[start:end]
    uri = image.get("uri")
    if isinstance(uri, str) and uri.startswith("data:") and ";base64," in uri:
        try:
            return base64.b64decode(uri.split(",", 1)[1], validate=True)
        except ValueError as exc:
            raise PreflightError("embedded texture data is invalid") from exc
    raise PreflightError("all candidate textures must be embedded")


def _image_size(data: bytes, mime_type: str) -> tuple[int, int]:
    if mime_type == "image/png" and len(data) >= 24 and data[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack_from(">II", data, 16)
    if mime_type in {"image/jpeg", "image/jpg"} and data[:2] == b"\xff\xd8":
        offset = 2
        while offset + 9 <= len(data):
            if data[offset] != 0xFF:
                offset += 1
                continue
            marker = data[offset + 1]
            if marker in {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}:
                height, width = struct.unpack_from(">HH", data, offset + 5)
                return width, height
            if marker in {0xD8, 0xD9}:
                offset += 2
                continue
            length = struct.unpack_from(">H", data, offset + 2)[0]
            if length < 2:
                break
            offset += 2 + length
    raise PreflightError("texture header is unsupported or damaged")


def _finite(rows: Sequence[Sequence[float]], label: str) -> None:
    if not all(math.isfinite(value) for row in rows for value in row):
        raise PreflightError(f"{label} must contain only finite values")


def inspect_rigged_glb(
    path: Path,
    *,
    max_triangles: int = 110_000,
    max_texture_size: int = 4096,
    required_clips: Sequence[str] = (),
) -> dict:
    path = Path(path)
    if max_triangles <= 0 or max_texture_size <= 0:
        raise ValueError("preflight limits must be positive")
    document, binary, payload = _load_glb(path)
    nodes = document.get("nodes", [])
    if not isinstance(nodes, list) or not nodes:
        raise PreflightError("candidate has no node hierarchy")
    node_parents = _parents_and_cycles(nodes)
    skins = document.get("skins", [])
    if not isinstance(skins, list) or len(skins) != 1:
        raise PreflightError("candidate must contain exactly one skin")
    skin = skins[0]
    joints = skin.get("joints", [])
    if not isinstance(joints, list) or not joints:
        raise PreflightError("skin has no joints")
    if len(set(joints)) != len(joints) or any(
        not isinstance(joint, int) or not 0 <= joint < len(nodes) for joint in joints
    ):
        raise PreflightError("skin joint list is invalid")
    bind_index = skin.get("inverseBindMatrices")
    if not isinstance(bind_index, int):
        raise PreflightError("skin has no inverse bind matrices")
    bind_matrices = _accessor(document, binary, bind_index)
    if len(bind_matrices) != len(joints) or any(len(row) != 16 for row in bind_matrices):
        raise PreflightError("inverse bind matrix count does not match the joints")
    _finite(bind_matrices, "inverse bind matrices")
    joint_lookup = {node: index for index, node in enumerate(joints)}
    joint_parents = []
    for joint in joints:
        parent = node_parents[joint]
        while parent != -1 and parent not in joint_lookup:
            parent = node_parents[parent]
        joint_parents.append(-1 if parent == -1 else joint_lookup[parent])

    meshes = document.get("meshes", [])
    if not isinstance(meshes, list) or not meshes:
        raise PreflightError("candidate has no mesh")
    skinned_meshes = {
        node.get("mesh")
        for node in nodes
        if node.get("skin") == 0 and isinstance(node.get("mesh"), int)
    }
    if not skinned_meshes:
        raise PreflightError("candidate mesh is not attached to its skin")
    positions_all: list[tuple[float, ...]] = []
    vertex_count = 0
    triangle_count = 0
    max_influences = 0
    for mesh_index in sorted(skinned_meshes):
        if not 0 <= mesh_index < len(meshes):
            raise PreflightError("skinned node references an invalid mesh")
        for primitive in meshes[mesh_index].get("primitives", []):
            if primitive.get("mode", 4) != 4:
                raise PreflightError("only triangle primitives are accepted")
            attributes = primitive.get("attributes", {})
            missing = {"POSITION", "JOINTS_0", "WEIGHTS_0"} - attributes.keys()
            if missing:
                raise PreflightError(f"skinned primitive is missing {sorted(missing)[0]}")
            positions = _accessor(document, binary, attributes["POSITION"])
            joint_rows = _accessor(document, binary, attributes["JOINTS_0"])
            weight_rows = _accessor(document, binary, attributes["WEIGHTS_0"])
            if not positions or any(len(row) != 3 for row in positions):
                raise PreflightError("POSITION accessor must be a non-empty VEC3")
            if len(joint_rows) != len(positions) or len(weight_rows) != len(positions):
                raise PreflightError("skin attribute counts do not match POSITION")
            if any(len(row) != 4 for row in joint_rows + weight_rows):
                raise PreflightError("UMR accepts exactly four skin influence slots")
            _finite(positions, "vertex positions")
            _finite(weight_rows, "vertex weights")
            for joint_row, weight_row in zip(joint_rows, weight_rows):
                if any(value < 0.0 for value in weight_row):
                    raise PreflightError("vertex weights cannot be negative")
                if abs(sum(weight_row) - 1.0) > 1.0e-4:
                    raise PreflightError("vertex weights are not normalized")
                if any(int(joint) != joint or not 0 <= int(joint) < len(joints) for joint in joint_row):
                    raise PreflightError("vertex references an unknown skin joint")
                max_influences = max(max_influences, sum(weight > 1.0e-8 for weight in weight_row))
            indices = (
                _accessor(document, binary, primitive["indices"])
                if "indices" in primitive
                else [(float(index),) for index in range(len(positions))]
            )
            if any(len(row) != 1 or int(row[0]) != row[0] for row in indices):
                raise PreflightError("triangle indices must be integral scalars")
            flat_indices = [int(row[0]) for row in indices]
            if len(flat_indices) % 3:
                raise PreflightError("triangle index count is not divisible by three")
            if any(index < 0 or index >= len(positions) for index in flat_indices):
                raise PreflightError("triangle references an unknown vertex")
            vertex_count += len(positions)
            triangle_count += len(flat_indices) // 3
            positions_all.extend(positions)
    if triangle_count > max_triangles:
        raise PreflightError(
            f"triangle budget exceeded: {triangle_count} > {max_triangles}"
        )

    texture_reports = []
    for image in document.get("images", []):
        mime_type = image.get("mimeType")
        if not isinstance(mime_type, str):
            raise PreflightError("embedded texture has no MIME type")
        width, height = _image_size(_image_bytes(document, binary, image), mime_type)
        if width <= 0 or height <= 0 or max(width, height) > max_texture_size:
            raise PreflightError(
                f"texture resolution exceeds limit: {width}x{height}"
            )
        texture_reports.append(
            {"mime_type": mime_type, "width": width, "height": height}
        )
    if not texture_reports:
        raise PreflightError("candidate has no embedded texture")

    animation_reports = {}
    for animation_index, animation in enumerate(document.get("animations", [])):
        name = animation.get("name") or f"animation_{animation_index}"
        samplers = animation.get("samplers", [])
        channels = animation.get("channels", [])
        if not channels:
            raise PreflightError(f"animation {name!r} has no channels")
        duration = 0.0
        for channel in channels:
            sampler_index = channel.get("sampler")
            target = channel.get("target", {})
            if not isinstance(sampler_index, int) or not 0 <= sampler_index < len(samplers):
                raise PreflightError(f"animation {name!r} has an invalid sampler")
            if target.get("node") not in joints:
                raise PreflightError(f"animation {name!r} targets a non-joint node")
            if target.get("path") not in {"translation", "rotation", "scale"}:
                raise PreflightError(f"animation {name!r} has an unsupported target")
            sampler = samplers[sampler_index]
            times = _accessor(document, binary, sampler.get("input"))
            values = _accessor(document, binary, sampler.get("output"))
            _finite(times, f"animation {name!r} times")
            _finite(values, f"animation {name!r} values")
            if len(times) != len(values) or any(len(row) != 1 for row in times):
                raise PreflightError(f"animation {name!r} sample counts do not match")
            timeline = [row[0] for row in times]
            if any(right < left for left, right in zip(timeline, timeline[1:])):
                raise PreflightError(f"animation {name!r} time is not monotonic")
            duration = max(duration, timeline[-1] - timeline[0])
        if name in animation_reports:
            raise PreflightError(f"duplicate animation clip name: {name}")
        animation_reports[name] = {"channels": len(channels), "duration": duration}
    missing_clips = sorted(set(required_clips) - animation_reports.keys())
    if missing_clips:
        raise PreflightError(f"required animation clip is missing: {missing_clips[0]}")

    mins = [min(row[axis] for row in positions_all) for axis in range(3)]
    maxs = [max(row[axis] for row in positions_all) for axis in range(3)]
    if any(high <= low for low, high in zip(mins, maxs)):
        # Flat meshes are valid on one axis, but a fully collapsed candidate is not.
        if sum(high > low for low, high in zip(mins, maxs)) < 2:
            raise PreflightError("candidate bounds are degenerate")
    return {
        "format": "glTF 2.0 GLB",
        "sha256": hashlib.sha256(payload).hexdigest(),
        "vertices": vertex_count,
        "triangles": triangle_count,
        "bounds": {
            "min": [float(value) for value in mins],
            "max": [float(value) for value in maxs],
            "span": [float(high - low) for low, high in zip(mins, maxs)],
        },
        "skin": {
            "name": skin.get("name") or "skin_0",
            "joints": [nodes[joint].get("name") or f"joint_{joint}" for joint in joints],
            "parents": joint_parents,
            "max_influences": max_influences,
        },
        "textures": texture_reports,
        "animations": animation_reports,
    }


def load_verified_skin(
    path: Path,
    *,
    max_triangles: int = 110_000,
    max_texture_size: int = 4096,
    required_clips: Sequence[str] = (),
) -> VerifiedSkin:
    """Return authored skin data only after the candidate passes every preflight gate."""

    report = inspect_rigged_glb(
        path,
        max_triangles=max_triangles,
        max_texture_size=max_texture_size,
        required_clips=required_clips,
    )
    document, binary, _ = _load_glb(Path(path))
    skin = document["skins"][0]
    joints = skin["joints"]
    bind_rows = np.asarray(
        _accessor(document, binary, skin["inverseBindMatrices"]), dtype=np.float64
    )
    bind_positions = np.empty((len(joints), 3), dtype=np.float64)
    for index, inverse_bind in enumerate(bind_rows):
        matrix = inverse_bind.reshape((4, 4), order="F")
        try:
            bind_positions[index] = np.linalg.inv(matrix)[:3, 3]
        except np.linalg.LinAlgError as exc:
            raise PreflightError("inverse bind matrix is singular") from exc
    _finite(bind_positions, "bind positions")

    positions_parts = []
    uv_parts = []
    triangle_parts = []
    joint_parts = []
    weight_parts = []
    vertex_offset = 0
    skinned_meshes = sorted(
        {
            node["mesh"]
            for node in document["nodes"]
            if node.get("skin") == 0 and isinstance(node.get("mesh"), int)
        }
    )
    for mesh_index in skinned_meshes:
        for primitive in document["meshes"][mesh_index].get("primitives", []):
            attributes = primitive["attributes"]
            if "TEXCOORD_0" not in attributes:
                raise PreflightError("skinned primitive has no TEXCOORD_0 UV accessor")
            positions = np.asarray(
                _accessor(document, binary, attributes["POSITION"]), dtype=np.float64
            )
            uvs = np.asarray(
                _accessor(document, binary, attributes["TEXCOORD_0"]), dtype=np.float64
            )
            joint_indices = np.asarray(
                _accessor(document, binary, attributes["JOINTS_0"]), dtype=np.float64
            )
            weights = np.asarray(
                _accessor(document, binary, attributes["WEIGHTS_0"]), dtype=np.float64
            )
            if uvs.shape != (len(positions), 2):
                raise PreflightError("TEXCOORD_0 count does not match POSITION")
            indices = (
                np.asarray(
                    _accessor(document, binary, primitive["indices"]),
                    dtype=np.int64,
                ).reshape(-1)
                if "indices" in primitive
                else np.arange(len(positions), dtype=np.int64)
            )
            positions_parts.append(positions)
            uv_parts.append(uvs)
            joint_parts.append(joint_indices.astype(np.uint8))
            weight_parts.append(weights.astype(np.float32))
            triangle_parts.append(indices.reshape((-1, 3)) + vertex_offset)
            vertex_offset += len(positions)

    return VerifiedSkin(
        bone_names=tuple(report["skin"]["joints"]),
        parents=tuple(report["skin"]["parents"]),
        bind_positions=bind_positions.astype(np.float32),
        positions=np.concatenate(positions_parts).astype(np.float32),
        uvs=np.concatenate(uv_parts).astype(np.float32),
        triangles=np.concatenate(triangle_parts).astype(np.int32),
        bone_indices=np.concatenate(joint_parts).astype(np.uint8),
        weights=np.concatenate(weight_parts).astype(np.float32),
    )


def load_animation_clips(path: Path) -> dict[str, dict[str, Any]]:
    """Extract linear/step animation channels from a candidate that passed preflight."""

    inspect_rigged_glb(path)
    document, binary, _ = _load_glb(Path(path))
    nodes = document["nodes"]
    clips: dict[str, dict[str, Any]] = {}
    for animation_index, animation in enumerate(document.get("animations", [])):
        name = animation.get("name") or f"animation_{animation_index}"
        if name in clips:
            raise PreflightError(f"duplicate animation clip name: {name}")
        samplers = animation.get("samplers", [])
        channels = []
        for channel in animation.get("channels", []):
            sampler = samplers[channel["sampler"]]
            interpolation = sampler.get("interpolation", "LINEAR")
            if interpolation not in {"LINEAR", "STEP"}:
                raise PreflightError(
                    f"animation {name!r} uses unsupported {interpolation} interpolation"
                )
            node_index = channel["target"]["node"]
            bone_name = nodes[node_index].get("name")
            if not isinstance(bone_name, str) or not bone_name:
                raise PreflightError(f"animation {name!r} targets an unnamed bone")
            times = [row[0] for row in _accessor(document, binary, sampler["input"])]
            values = [list(row) for row in _accessor(document, binary, sampler["output"])]
            channels.append(
                {
                    "bone": bone_name,
                    "path": channel["target"]["path"],
                    "interpolation": interpolation.lower(),
                    "times": times,
                    "values": values,
                }
            )
        clips[name] = {"name": name, "channels": channels}
    return clips
