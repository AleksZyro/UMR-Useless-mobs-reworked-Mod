import json
import math
import struct
from pathlib import Path

import pytest

from tools.mob_tripo.rigged_glb import (
    PreflightError,
    inspect_rigged_glb,
    load_verified_skin,
)


def _png_header(width: int = 64, height: int = 64) -> bytes:
    return (
        b"\x89PNG\r\n\x1a\n"
        + struct.pack(">I", 13)
        + b"IHDR"
        + struct.pack(">II", width, height)
        + b"\x08\x06\x00\x00\x00"
        + b"\x00\x00\x00\x00"
    )


def _write_glb(
    path: Path,
    *,
    with_skin: bool = True,
    cyclic_joints: bool = False,
    inverse_bind_count: int = 2,
    weights=((0.75, 0.25, 0.0, 0.0),) * 3,
    positions=((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0)),
    indices=(0, 1, 2),
    texture_size=(64, 64),
    clip_name="idle",
) -> Path:
    binary = bytearray()
    views = []
    accessors = []

    def add(data: bytes, component_type: int, count: int, accessor_type: str) -> int:
        while len(binary) % 4:
            binary.append(0)
        offset = len(binary)
        binary.extend(data)
        views.append({"buffer": 0, "byteOffset": offset, "byteLength": len(data)})
        accessors.append(
            {
                "bufferView": len(views) - 1,
                "componentType": component_type,
                "count": count,
                "type": accessor_type,
            }
        )
        return len(accessors) - 1

    position_accessor = add(
        b"".join(struct.pack("<3f", *position) for position in positions),
        5126,
        len(positions),
        "VEC3",
    )
    uv_accessor = add(
        struct.pack("<6f", 0.0, 0.0, 1.0, 0.0, 0.0, 1.0),
        5126,
        len(positions),
        "VEC2",
    )
    joints_accessor = add(bytes((0, 1, 0, 0) * len(positions)), 5121, len(positions), "VEC4")
    weights_accessor = add(
        b"".join(struct.pack("<4f", *weight) for weight in weights),
        5126,
        len(weights),
        "VEC4",
    )
    index_accessor = add(
        b"".join(struct.pack("<H", index) for index in indices),
        5123,
        len(indices),
        "SCALAR",
    )
    bind = tuple(float(index % 5 == 0) for index in range(16))
    bind_accessor = add(
        b"".join(struct.pack("<16f", *bind) for _ in range(inverse_bind_count)),
        5126,
        inverse_bind_count,
        "MAT4",
    )
    time_accessor = add(struct.pack("<2f", 0.0, 1.0), 5126, 2, "SCALAR")
    rotation_accessor = add(
        struct.pack("<8f", 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0),
        5126,
        2,
        "VEC4",
    )
    image = _png_header(*texture_size)
    while len(binary) % 4:
        binary.append(0)
    image_offset = len(binary)
    binary.extend(image)
    views.append({"buffer": 0, "byteOffset": image_offset, "byteLength": len(image)})

    nodes = [
        {"name": "root", "children": [1]},
        {"name": "head", "children": [0] if cyclic_joints else [2]},
        {"name": "surface", "mesh": 0},
    ]
    if with_skin:
        nodes[2]["skin"] = 0
    document = {
        "asset": {"version": "2.0"},
        "buffers": [{"byteLength": len(binary)}],
        "bufferViews": views,
        "accessors": accessors,
        "nodes": nodes,
        "meshes": [
            {
                "primitives": [
                    {
                        "attributes": {
                            "POSITION": position_accessor,
                            "TEXCOORD_0": uv_accessor,
                            "JOINTS_0": joints_accessor,
                            "WEIGHTS_0": weights_accessor,
                        },
                        "indices": index_accessor,
                        "mode": 4,
                    }
                ]
            }
        ],
        "images": [{"bufferView": len(views) - 1, "mimeType": "image/png"}],
        "textures": [{"source": 0}],
        "animations": [
            {
                "name": clip_name,
                "samplers": [{"input": time_accessor, "output": rotation_accessor}],
                "channels": [
                    {"sampler": 0, "target": {"node": 1, "path": "rotation"}}
                ],
            }
        ],
        "scenes": [{"nodes": [0]}],
        "scene": 0,
    }
    if with_skin:
        document["skins"] = [
            {
                "name": "mob_rig",
                "joints": [0, 1],
                "skeleton": 0,
                "inverseBindMatrices": bind_accessor,
            }
        ]
    json_chunk = json.dumps(document, separators=(",", ":")).encode("utf-8")
    json_chunk += b" " * (-len(json_chunk) % 4)
    binary += b"\x00" * (-len(binary) % 4)
    total = 12 + 8 + len(json_chunk) + 8 + len(binary)
    payload = (
        b"glTF"
        + struct.pack("<II", 2, total)
        + struct.pack("<I4s", len(json_chunk), b"JSON")
        + json_chunk
        + struct.pack("<I4s", len(binary), b"BIN\x00")
        + binary
    )
    path.write_bytes(payload)
    return path


def test_accepts_rigged_glb_and_reports_skin_animation_texture_and_bounds(tmp_path: Path):
    report = inspect_rigged_glb(
        _write_glb(tmp_path / "valid.glb"),
        required_clips=("idle",),
    )

    assert report["format"] == "glTF 2.0 GLB"
    assert report["vertices"] == 3
    assert report["triangles"] == 1
    assert report["skin"]["joints"] == ["root", "head"]
    assert report["skin"]["parents"] == [-1, 0]
    assert report["skin"]["max_influences"] == 2
    assert report["animations"] == {"idle": {"channels": 1, "duration": 1.0}}
    assert report["textures"] == [{"mime_type": "image/png", "width": 64, "height": 64}]
    assert report["bounds"]["min"] == [0.0, 0.0, 0.0]
    assert report["bounds"]["max"] == [1.0, 1.0, 0.0]
    assert len(report["sha256"]) == 64


def test_loads_verified_skin_arrays_without_reclassifying_vertices(tmp_path: Path):
    skin = load_verified_skin(_write_glb(tmp_path / "skin.glb"))

    assert skin.bone_names == ("root", "head")
    assert skin.parents == (-1, 0)
    assert skin.positions.shape == (3, 3)
    assert skin.uvs.shape == (3, 2)
    assert skin.triangles.tolist() == [[0, 1, 2]]
    assert skin.bone_indices.tolist() == [[0, 1, 0, 0]] * 3
    assert skin.weights.tolist() == [[0.75, 0.25, 0.0, 0.0]] * 3
    assert skin.bind_positions.shape == (2, 3)


def test_rejects_missing_skin_and_cyclic_joint_hierarchy(tmp_path: Path):
    with pytest.raises(PreflightError, match="skin"):
        inspect_rigged_glb(_write_glb(tmp_path / "unrigged.glb", with_skin=False))
    with pytest.raises(PreflightError, match="cycle"):
        inspect_rigged_glb(_write_glb(tmp_path / "cycle.glb", cyclic_joints=True))


def test_rejects_missing_inverse_bind_matrix_for_a_joint(tmp_path: Path):
    with pytest.raises(PreflightError, match="inverse bind"):
        inspect_rigged_glb(
            _write_glb(tmp_path / "bind.glb", inverse_bind_count=1)
        )


def test_rejects_non_normalized_or_non_finite_vertex_data(tmp_path: Path):
    bad_weights = ((0.7, 0.2, 0.2, 0.0),) * 3
    with pytest.raises(PreflightError, match="normalized"):
        inspect_rigged_glb(_write_glb(tmp_path / "weights.glb", weights=bad_weights))
    bad_positions = ((math.nan, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0))
    with pytest.raises(PreflightError, match="finite"):
        inspect_rigged_glb(
            _write_glb(tmp_path / "positions.glb", positions=bad_positions)
        )


def test_rejects_missing_required_clip_large_texture_and_triangle_budget(tmp_path: Path):
    with pytest.raises(PreflightError, match="required animation"):
        inspect_rigged_glb(
            _write_glb(tmp_path / "clip.glb", clip_name="walk"),
            required_clips=("idle",),
        )
    with pytest.raises(PreflightError, match="texture"):
        inspect_rigged_glb(
            _write_glb(tmp_path / "texture.glb", texture_size=(8192, 8192)),
            max_texture_size=4096,
        )
    with pytest.raises(PreflightError, match="triangle budget"):
        inspect_rigged_glb(
            _write_glb(tmp_path / "triangles.glb", indices=(0, 1, 2, 0, 2, 1)),
            max_triangles=1,
        )
