"""Dependency-free, fail-closed inspection of a Blockbench ``.bbmodel``."""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import math
from pathlib import Path
from typing import Any


PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


class BBModelError(ValueError):
    """The Blockbench document violates the local inspection contract."""


def _png_dimensions(payload: bytes) -> tuple[int, int]:
    if len(payload) < 24 or payload[:8] != PNG_SIGNATURE:
        raise BBModelError("embedded texture is not a PNG")
    return int.from_bytes(payload[16:20], "big"), int.from_bytes(payload[20:24], "big")


def _walk_outliner(nodes: Any) -> tuple[int, int]:
    if not isinstance(nodes, list):
        return 0, 0
    total = groups = 0
    for node in nodes:
        if isinstance(node, str):
            # Blockbench stores flat element references as UUID strings.
            total += 1
            continue
        if not isinstance(node, dict):
            raise BBModelError("outliner contains a non-object node")
        total += 1
        if isinstance(node.get("children"), list):
            groups += 1
            child_total, child_groups = _walk_outliner(node["children"])
            total += child_total
            groups += child_groups
    return total, groups


def inspect_bbmodel(payload: bytes) -> dict[str, Any]:
    try:
        document = json.loads(payload.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise BBModelError("invalid JSON document") from exc
    resolution = document.get("resolution")
    if not isinstance(resolution, dict):
        raise BBModelError("missing resolution")
    width, height = int(resolution.get("width", 0)), int(resolution.get("height", 0))
    if width <= 0 or height <= 0:
        raise BBModelError("invalid texture resolution")
    elements = document.get("elements")
    if not isinstance(elements, list) or not elements:
        raise BBModelError("missing elements")
    names: set[str] = set()
    owners: set[str] = set()
    uv_min = [float("inf"), float("inf")]
    uv_max = [float("-inf"), float("-inf")]
    for element in elements:
        if not isinstance(element, dict) or not isinstance(element.get("name"), str):
            raise BBModelError("element has no name")
        name = element["name"]
        if name in names:
            raise BBModelError(f"duplicate element: {name}")
        names.add(name)
        owner = element.get("rig_bone")
        if not isinstance(owner, str) or not owner:
            raise BBModelError(f"element has no rig_bone: {name}")
        owners.add(owner)
        low, high = element.get("from"), element.get("to")
        if not isinstance(low, list) or not isinstance(high, list) or len(low) != 3 or len(high) != 3:
            raise BBModelError(f"invalid bounds: {name}")
        if not all(math.isfinite(float(a)) and math.isfinite(float(b)) and a < b for a, b in zip(low, high)):
            raise BBModelError(f"invalid cuboid bounds: {name}")
        faces = element.get("faces")
        if not isinstance(faces, dict) or not faces:
            raise BBModelError(f"missing faces: {name}")
        for face in faces.values():
            uv = face.get("uv") if isinstance(face, dict) else None
            if not isinstance(uv, list) or len(uv) != 4:
                raise BBModelError(f"invalid face UV: {name}")
            for index, value in enumerate(uv):
                value = float(value)
                if not math.isfinite(value):
                    raise BBModelError(f"non-finite face UV: {name}")
                axis = index % 2
                limit = width if axis == 0 else height
                if not 0.0 <= value <= limit:
                    raise BBModelError(f"face UV outside texture: {name}")
                if value < uv_min[axis]:
                    uv_min[axis] = value
                if value > uv_max[axis]:
                    uv_max[axis] = value
    textures = document.get("textures")
    if not isinstance(textures, list) or len(textures) != 1:
        raise BBModelError("expected exactly one embedded texture")
    source = textures[0].get("source") if isinstance(textures[0], dict) else None
    if not isinstance(source, str) or "," not in source:
        raise BBModelError("texture has no data URI")
    try:
        embedded = base64.b64decode(source.split(",", 1)[1], validate=True)
    except (ValueError, base64.binascii.Error) as exc:
        raise BBModelError("invalid embedded texture") from exc
    texture_dimensions = _png_dimensions(embedded)
    if texture_dimensions != (width, height):
        raise BBModelError(f"texture dimensions {texture_dimensions} do not match resolution {(width, height)}")
    outliner_nodes, outliner_groups = _walk_outliner(document.get("outliner"))
    return {
        "format": "Blockbench bbmodel",
        "sha256": hashlib.sha256(payload).hexdigest(),
        "resolution": {"width": width, "height": height},
        "element_count": len(elements),
        "rig_bone_count": len(owners),
        "rig_bones": sorted(owners),
        "texture_count": len(textures),
        "texture_dimensions": {"width": texture_dimensions[0], "height": texture_dimensions[1]},
        "uv_bounds": {"min": uv_min, "max": uv_max},
        "outliner_nodes": outliner_nodes,
        "outliner_groups": outliner_groups,
        "animation_count": len(document.get("animations", [])) if isinstance(document.get("animations", []), list) else 0,
    }


def inspect_file(path: Path) -> dict[str, Any]:
    path = Path(path)
    result = inspect_bbmodel(path.read_bytes())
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
