"""Audit a local UMSKIN1 candidate without Blender or external dependencies.

This is a static rig contract check, not a substitute for a moving Minecraft
client capture.  It verifies owner separation, one-hot ownership, hierarchy
subtrees and the effect of an isolated bone sweep on its own chain.
"""

from __future__ import annotations

import argparse
import json
import math
import struct
from pathlib import Path


MAGIC = b"UMSKIN1\0"
VERTEX_STRUCT = struct.Struct("<5f4B4f")


def _read(path: Path):
    view = memoryview(path.read_bytes())
    offset = 0

    def take(fmt: str):
        nonlocal offset
        size = struct.calcsize(fmt)
        if offset + size > len(view):
            raise ValueError("truncated UMSKIN1 payload")
        values = struct.unpack_from(fmt, view, offset)
        offset += size
        return values

    if bytes(view[: len(MAGIC)]) != MAGIC:
        raise ValueError("invalid UMSKIN1 magic")
    offset = len(MAGIC)
    bone_count = take("<H")[0]
    bones = []
    for _ in range(bone_count):
        name_length = take("<H")[0]
        name = bytes(view[offset : offset + name_length]).decode("utf-8")
        offset += name_length
        parent, px, py, pz = take("<h3f")
        bones.append({"name": name, "parent": int(parent), "pivot": (px, py, pz)})
    vertex_count = take("<I")[0]
    vertices = []
    for _ in range(vertex_count):
        values = take(VERTEX_STRUCT.format)
        vertices.append(
            {
                "position": tuple(float(value) for value in values[:3]),
                "bone_indices": tuple(int(value) for value in values[5:9]),
                "weights": tuple(float(value) for value in values[9:13]),
            }
        )
    triangle_count = take("<I")[0]
    triangles = [take("<3I") for _ in range(triangle_count)]
    if offset != len(view):
        raise ValueError("UMSKIN1 contains trailing bytes")
    return bones, vertices, triangles


def _mat_mul(left, right):
    return tuple(
        tuple(sum(left[row][k] * right[k][column] for k in range(4)) for column in range(4))
        for row in range(4)
    )


def _rotation_xyz(rx: float, ry: float, rz: float):
    sx, cx = math.sin(rx), math.cos(rx)
    sy, cy = math.sin(ry), math.cos(ry)
    sz, cz = math.sin(rz), math.cos(rz)
    rxm = ((1, 0, 0, 0), (0, cx, -sx, 0), (0, sx, cx, 0), (0, 0, 0, 1))
    rym = ((cy, 0, sy, 0), (0, 1, 0, 0), (-sy, 0, cy, 0), (0, 0, 0, 1))
    rzm = ((cz, -sz, 0, 0), (sz, cz, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))
    return _mat_mul(_mat_mul(rxm, rym), rzm)


def _translation(x: float, y: float, z: float):
    return ((1, 0, 0, x), (0, 1, 0, y), (0, 0, 1, z), (0, 0, 0, 1))


def _bone_matrix(pivot, rotation):
    x, y, z = pivot
    return _mat_mul(
        _mat_mul(_translation(x, y, z), _rotation_xyz(*rotation)),
        _translation(-x, -y, -z),
    )


def _transform(matrix, point):
    return tuple(
        sum(matrix[row][column] * (point + (1.0,))[column] for column in range(4))
        for row in range(3)
    )


def _subtree(bones, root):
    children = {index: [] for index in range(len(bones))}
    for index, bone in enumerate(bones):
        if bone["parent"] >= 0:
            children[bone["parent"]].append(index)
    result = {root}
    stack = [root]
    while stack:
        current = stack.pop()
        for child in children[current]:
            if child not in result:
                result.add(child)
                stack.append(child)
    return result


def _pose_vertices(bones, vertices, rotated_bone: int, angle: float):
    matrices = []
    for index, bone in enumerate(bones):
        local = _bone_matrix(bone["pivot"], (angle, 0.0, 0.0) if index == rotated_bone else (0.0, 0.0, 0.0))
        parent = bone["parent"]
        matrices.append(local if parent < 0 else _mat_mul(matrices[parent], local))
    return tuple(
        _transform(matrices[vertex["bone_indices"][0]], vertex["position"])
        for vertex in vertices
    )


def audit(path: Path, angle_degrees: float = 20.0):
    bones, vertices, triangles = _read(path)
    names = [bone["name"] for bone in bones]
    owners = {name: index for index, name in enumerate(names)}
    owner_rows = {
        name: [index for index, vertex in enumerate(vertices) if vertex["bone_indices"][0] == bone_index]
        for name, bone_index in owners.items()
    }
    one_hot = all(
        vertex["weights"][0] > 0.999999
        and all(weight < 0.000001 for weight in vertex["weights"][1:])
        for vertex in vertices
    )
    position_bounds = {}
    for name, rows in owner_rows.items():
        points = [vertices[row]["position"] for row in rows]
        position_bounds[name] = {
            "vertices": len(rows),
            "min": [min(point[axis] for point in points) for axis in range(3)] if points else None,
            "max": [max(point[axis] for point in points) for axis in range(3)] if points else None,
        }
        if points:
            ymin = position_bounds[name]["min"][1]
            ymax = position_bounds[name]["max"][1]
            bins = []
            for level in range(5):
                low = ymin + (ymax - ymin) * level / 5.0
                high = ymin + (ymax - ymin) * (level + 1) / 5.0
                band = [point for point in points if low <= point[1] <= high]
                bins.append({
                    "y_min": low,
                    "y_max": high,
                    "x_min": min((point[0] for point in band), default=None),
                    "x_max": max((point[0] for point in band), default=None),
                })
            position_bounds[name]["y_profile"] = bins
    rest = [vertex["position"] for vertex in vertices]
    angle = math.radians(angle_degrees)
    sweep = {}
    for name, index in owners.items():
        posed = _pose_vertices(bones, vertices, index, angle)
        chain = _subtree(bones, index)
        chain_rows = [row for owner_index, owner_name in enumerate(names) if owner_index in chain for row in owner_rows[owner_name]]
        outside_rows = [row for row in range(len(vertices)) if row not in set(chain_rows)]
        deltas = [math.sqrt(sum((posed[row][axis] - rest[row][axis]) ** 2 for axis in range(3))) for row in range(len(vertices))]
        sweep[name] = {
            "subtree": [names[item] for item in sorted(chain)],
            "subtree_vertices": len(chain_rows),
            "subtree_changed_vertices": sum(deltas[row] > 1.0e-6 for row in chain_rows),
            "outside_changed_vertices": sum(deltas[row] > 1.0e-6 for row in outside_rows),
            "max_displacement": max(deltas, default=0.0),
        }
    return {
        "format": "UMSKIN1",
        "path": str(path),
        "bones": len(bones),
        "vertices": len(vertices),
        "triangles": len(triangles),
        "one_hot": one_hot,
        "empty_owners": [name for name, rows in owner_rows.items() if not rows],
        "owner_bounds": position_bounds,
        "isolated_x20_sweep": sweep,
        "scope": "static owner and transform audit; real-client movement still required",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mesh", type=Path)
    parser.add_argument("--angle", type=float, default=20.0)
    args = parser.parse_args()
    print(json.dumps(audit(args.mesh, args.angle), indent=2, ensure_ascii=False))
