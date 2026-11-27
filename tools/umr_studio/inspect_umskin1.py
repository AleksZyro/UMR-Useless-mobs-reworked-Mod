"""Fail-closed, dependency-free inspector for the UMR UMSKIN1 format."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import struct
from pathlib import Path
from typing import Any


MAGIC = b"UMSKIN1\0"
MAX_BONES = 64
MAX_VERTICES = 2_000_000
MAX_TRIANGLES = 2_000_000
VERTEX_STRUCT = struct.Struct("<5f4B4f")


class UMSKINError(ValueError):
    """The binary does not satisfy the UMSKIN1 contract."""


def inspect_umskin1(payload: bytes) -> dict[str, Any]:
    view = memoryview(payload)
    if len(view) < len(MAGIC) + 2 or bytes(view[: len(MAGIC)]) != MAGIC:
        raise UMSKINError("invalid UMSKIN1 header")
    offset = len(MAGIC)

    def take(fmt: str) -> tuple[Any, ...]:
        nonlocal offset
        size = struct.calcsize(fmt)
        if offset + size > len(view):
            raise UMSKINError("truncated UMSKIN1 payload")
        values = struct.unpack_from(fmt, view, offset)
        offset += size
        return values

    bone_count = int(take("<H")[0])
    if not 0 < bone_count <= MAX_BONES:
        raise UMSKINError("invalid bone count")
    bones: list[dict[str, Any]] = []
    names: set[str] = set()
    for index in range(bone_count):
        name_length = int(take("<H")[0])
        if not 0 < name_length <= 128 or offset + name_length > len(view):
            raise UMSKINError("invalid bone name")
        name = bytes(view[offset : offset + name_length]).decode("utf-8")
        offset += name_length
        parent, pivot_x, pivot_y, pivot_z = take("<h3f")
        parent = int(parent)
        if name in names or parent >= index or parent < -1:
            raise UMSKINError("invalid bone hierarchy")
        if not all(math.isfinite(value) for value in (pivot_x, pivot_y, pivot_z)):
            raise UMSKINError("non-finite bone pivot")
        names.add(name)
        bones.append({"name": name, "parent": parent, "pivot": [pivot_x, pivot_y, pivot_z]})

    vertex_count = int(take("<I")[0])
    if not 0 < vertex_count <= MAX_VERTICES:
        raise UMSKINError("invalid vertex count")
    position_min = [float("inf")] * 3
    position_max = [float("-inf")] * 3
    uv_min = [float("inf")] * 2
    uv_max = [float("-inf")] * 2
    influence_counts: set[int] = set()
    for _ in range(vertex_count):
        values = take(VERTEX_STRUCT.format)
        positions = values[0:3]
        uvs = values[3:5]
        indices = values[5:9]
        weights = values[9:13]
        if any(index >= bone_count for index in indices):
            raise UMSKINError("vertex references an unknown bone")
        if not all(math.isfinite(value) for value in (*positions, *uvs, *weights)):
            raise UMSKINError("vertex contains non-finite data")
        if any(weight < 0.0 for weight in weights) or abs(sum(weights) - 1.0) > 0.0001:
            raise UMSKINError("vertex weights are not normalized")
        influence_counts.add(sum(weight > 0.0 for weight in weights))
        for axis in range(3):
            position_min[axis] = min(position_min[axis], positions[axis])
            position_max[axis] = max(position_max[axis], positions[axis])
        for axis in range(2):
            uv_min[axis] = min(uv_min[axis], uvs[axis])
            uv_max[axis] = max(uv_max[axis], uvs[axis])

    triangle_count = int(take("<I")[0])
    if not 0 < triangle_count <= MAX_TRIANGLES:
        raise UMSKINError("invalid triangle count")
    for _ in range(triangle_count):
        if any(int(index) >= vertex_count for index in take("<3I")):
            raise UMSKINError("triangle references an unknown vertex")
    if offset != len(view):
        raise UMSKINError("trailing bytes after UMSKIN1 payload")
    return {
        "format": "UMSKIN1",
        "sha256": hashlib.sha256(payload).hexdigest(),
        "bone_count": bone_count,
        "bones": bones,
        "vertex_count": vertex_count,
        "triangle_count": triangle_count,
        "position_bounds": {"min": position_min, "max": position_max},
        "uv_bounds": {"min": uv_min, "max": uv_max},
        "positive_influence_counts": sorted(influence_counts),
        "weights_normalized": True,
        "trailing_bytes": False,
    }


def inspect_file(path: Path) -> dict[str, Any]:
    path = Path(path)
    result = inspect_umskin1(path.read_bytes())
    result["path"] = str(path)
    result["bytes"] = path.stat().st_size
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    args = parser.parse_args()
    print(json.dumps(inspect_file(args.path), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
