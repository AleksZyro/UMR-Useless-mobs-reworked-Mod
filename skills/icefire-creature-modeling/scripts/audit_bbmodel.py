"""Read-only structural audit; no aesthetic, editor, animation or FPS approval."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path


def vector(value, field):
    if not isinstance(value, list) or len(value) != 3 or any(
        isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) for v in value
    ):
        raise ValueError(f"Invalid finite vector: {field}")
    return value


def audit(document):
    if not isinstance(document, dict):
        raise ValueError("Model must be an object")
    width = document["resolution"]["width"]
    height = document["resolution"]["height"]
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v <= 0 for v in (width, height)):
        raise ValueError("Invalid texture dimensions")
    textures = document.get("textures", [])
    if not isinstance(textures, list) or not textures or any(not isinstance(texture, dict) or not texture for texture in textures):
        raise ValueError("Missing texture inventory")
    elements = {}
    quads = nondegenerate = solids = planes = 0
    face_axes = {"north": (0, 1), "south": (0, 1), "east": (2, 1), "west": (2, 1), "up": (0, 2), "down": (0, 2)}
    for cube in document.get("elements", []):
        if cube.get("type") != "cube":
            raise ValueError("Unsupported geometry: this audit handles cuboids only")
        identifier = cube["uuid"]
        if not isinstance(identifier, str) or not identifier:
            raise ValueError("Element UUID must be a nonempty string")
        if identifier in elements:
            raise ValueError("Duplicate element UUID")
        lower, upper = vector(cube["from"], "from"), vector(cube["to"], "to")
        sizes = [b - a for a, b in zip(lower, upper)]
        if any(v < 0 for v in sizes) or sizes.count(0) > 1:
            raise ValueError("Inverted bounds or line/point geometry")
        vector(cube.get("rotation", [0, 0, 0]), "rotation")
        vector(cube.get("origin", [0, 0, 0]), "origin")
        # This skill's proven explicit-UV exporter rejects inflation. Do not
        # report raw dimensions as effective geometry for an unsupported cube.
        inflate = cube.get("inflate", 0)
        if isinstance(inflate, bool) or not isinstance(inflate, (int, float)) or not math.isfinite(inflate) or inflate != 0:
            raise ValueError("Unsupported inflation: use explicit final cube bounds")
        if cube.get("box_uv") or cube.get("rescale"):
            raise ValueError("Unsupported box UV or rescaled rotation")
        solids += 0 not in sizes
        planes += sizes.count(0) == 1
        for direction, face in cube.get("faces", {}).items():
            if direction not in face_axes:
                raise ValueError("Unknown cube face")
            uv = face.get("uv")
            if not isinstance(uv, list) or len(uv) != 4 or any(
                isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) for v in uv
            ):
                raise ValueError("Invalid face UV")
            if any(not 0 <= value <= (width if index % 2 == 0 else height) for index, value in enumerate(uv)):
                raise ValueError("UV outside atlas")
            if face.get("texture") is not None:
                texture = face["texture"]
                if isinstance(texture, bool) or not isinstance(texture, int) or not 0 <= texture < len(textures):
                    raise ValueError("Face refers to a missing texture index")
                quads += 1
                a, b = face_axes[direction]
                nondegenerate += sizes[a] > 0 and sizes[b] > 0
        elements[identifier] = cube
    if not elements:
        raise ValueError("Empty model")
    names, group_ids, owners, max_depth = set(), {}, {}, 0

    def walk(nodes, parent=None, depth=0):
        nonlocal max_depth
        if not isinstance(nodes, list):
            raise ValueError("Invalid outliner")
        for node in nodes:
            if isinstance(node, str):
                if parent is None or node not in elements or node in owners:
                    raise ValueError("Unowned, missing or multiply owned geometry")
                declared = elements[node].get("rig_bone")
                if declared is not None and declared != parent:
                    raise ValueError("rig_bone disagrees with outliner ownership")
                owners[node] = parent
            elif isinstance(node, dict):
                if any(not isinstance(node.get(key), str) or not node[key] for key in ("name", "uuid")):
                    raise ValueError("Bone name/UUID must be nonempty strings")
                if node["name"] in names or node["uuid"] in group_ids:
                    raise ValueError("Duplicate bone name/UUID")
                names.add(node["name"])
                group_ids[node["uuid"]] = node["name"]
                vector(node["origin"], "bone pivot")
                vector(node.get("rotation", [0, 0, 0]), "bone rotation")
                max_depth = max(max_depth, depth)
                walk(node.get("children", []), node["name"], depth + 1)
            else:
                raise ValueError("Invalid outliner entry")
    walk(document.get("outliner", []))
    if set(owners) != set(elements):
        raise ValueError("Missing outliner owner")
    animation_names = set()
    animations = document.get("animations", [])
    if not isinstance(animations, list):
        raise ValueError("Animations must be an array")
    for animation in animations:
        if not isinstance(animation, dict) or not isinstance(animation.get("name"), str) or not animation["name"]:
            raise ValueError("Animation needs a nonempty string name")
        if animation["name"] in animation_names:
            raise ValueError("Duplicate animation name")
        animation_names.add(animation["name"])
        length = animation["length"]
        if not isinstance(length, (int, float)) or isinstance(length, bool) or not math.isfinite(length) or length <= 0:
            raise ValueError("Invalid animation length")
        animators = animation.get("animators", {})
        if not isinstance(animators, dict):
            raise ValueError("Animators must be an object")
        for identifier, animator in animators.items():
            if not isinstance(animator, dict):
                raise ValueError("Animator must be an object")
            if identifier not in group_ids or animator.get("name") != group_ids[identifier]:
                raise ValueError("Animator UUID/name does not match its bone")
            keys = animator.get("keyframes", [])
            if not isinstance(keys, list):
                raise ValueError("Keyframes must be an array")
            for key in keys:
                if not isinstance(key, dict):
                    raise ValueError("Keyframe must be an object")
                time = key["time"]
                if not isinstance(time, (int, float)) or isinstance(time, bool) or not math.isfinite(time) or not 0 <= time <= length:
                    raise ValueError("Invalid keyframe time")
                if key.get("channel") not in ("rotation", "position", "scale"):
                    raise ValueError("Unsupported animation channel")
                points = key.get("data_points", [])
                if not isinstance(points, list) or len(points) != 1:
                    raise ValueError("Expected one numeric keyframe vector")
                for point in points:
                    vector([point.get(axis) for axis in "xyz"], "numeric keyframe")
    return {"solid_cuboids": solids, "planes": planes, "authored_face_quads": quads,
            "nondegenerate_quads": nondegenerate, "triangle_equivalent": 2 * nondegenerate,
            "bones": len(names), "hierarchy_depth": max_depth, "atlas": [width, height],
            "clips": sorted(animation_names), "technical_inventory_only": True,
            "visual_approved": False, "runtime_verified": False, "performance_measured": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    data = args.source.read_bytes()
    result = audit(json.loads(data))
    result.update(path=str(args.source.resolve()), source_sha256=hashlib.sha256(data).hexdigest())
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
