"""Reject unapproved shared-position seams between animated Blockbench mesh bones."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any


def _pair(value: str) -> tuple[str, str]:
    names = tuple(part.strip() for part in value.split(":", 1))
    if len(names) != 2 or not all(names) or names[0] == names[1]:
        raise argparse.ArgumentTypeError("seam must be BONE_A:BONE_B")
    return tuple(sorted(names))


def _owners(document: dict[str, Any]) -> dict[str, str]:
    result: dict[str, str] = {}
    names_by_uuid = {
        record["uuid"]: record["name"]
        for collection in ("groups", "elements")
        for record in document.get(collection, [])
        if isinstance(record, dict)
        and isinstance(record.get("uuid"), str)
        and isinstance(record.get("name"), str)
    }

    def visit(node: Any, owner: str | None = None) -> None:
        if isinstance(node, str):
            if owner is not None:
                if node in result:
                    raise ValueError(f"element has multiple owners: {node}")
                result[node] = owner
            return
        if not isinstance(node, dict):
            raise ValueError("invalid outliner group")
        group = node.get("name") or names_by_uuid.get(node.get("uuid"))
        if not isinstance(group, str):
            raise ValueError("invalid outliner group")
        for child in node.get("children", []):
            visit(child, group)

    for root in document.get("outliner", []):
        visit(root)
    return result


def _validate_weighted_mesh(
    mesh: dict[str, Any],
    bones: list[dict[str, Any]],
) -> None:
    prefix = mesh["uuid"][:6] + ":"
    positions: dict[tuple[float, float, float], tuple[tuple[str, float], ...]] = {}
    known_vertices = set(mesh.get("vertices", {}))

    for bone in bones:
        for key, weight in bone.get("vertex_weights", {}).items():
            if not isinstance(key, str) or not key.startswith(prefix):
                continue
            vertex_id = key[len(prefix):]
            if vertex_id not in known_vertices:
                raise ValueError(f"armature weight references missing vertex: {vertex_id}")
            if not isinstance(weight, (int, float)) or isinstance(weight, bool) or not math.isfinite(weight) or weight < 0:
                raise ValueError(f"invalid armature weight for vertex: {vertex_id}")

    for vertex_id, raw_position in mesh.get("vertices", {}).items():
        if len(raw_position) != 3 or not all(
            isinstance(value, (int, float))
            and not isinstance(value, bool)
            and math.isfinite(value)
            for value in raw_position
        ):
            raise ValueError(f"invalid vertex in {mesh.get('name')}")
        key = prefix + vertex_id
        vector = tuple(sorted(
            (bone["name"], float(bone.get("vertex_weights", {}).get(key, 0.0)))
            for bone in bones
            if bone.get("vertex_weights", {}).get(key, 0.0)
        ))
        if not vector or not math.isclose(sum(weight for _, weight in vector), 1.0, abs_tol=1e-5):
            raise ValueError(f"vertex {vertex_id} does not have normalized armature weights")
        position = tuple(round(float(value), 6) for value in raw_position)
        previous = positions.setdefault(position, vector)
        if previous != vector:
            raise ValueError(f"coincident vertices at {position} have mismatched armature weights")


def _validate_armature_pivots(
    mesh: dict[str, Any],
    bones: list[dict[str, Any]],
) -> None:
    by_id = {
        bone["uuid"]: bone
        for bone in bones
        if isinstance(bone.get("uuid"), str)
    }
    if not by_id:
        raise ValueError("weighted mesh has no armature bones")

    absolute_origins: dict[str, tuple[float, float, float]] = {}
    parents: dict[str, str] = {}
    for bone_id, bone in by_id.items():
        raw = bone.get("origin")
        if not isinstance(raw, list) or len(raw) != 3 or not all(
            isinstance(value, (int, float))
            and not isinstance(value, bool)
            and math.isfinite(value)
            for value in raw
        ):
            raise ValueError(f"armature bone has invalid origin: {bone.get('name')}")
        # Blockbench stores every armature bone origin in model space, including
        # nested children. The hierarchy controls inherited transforms; it does
        # not turn child origins into parent-relative coordinates.
        absolute_origins[bone_id] = tuple(float(value) for value in raw)
        for child in bone.get("children", []):
            if child not in by_id:
                continue
            if child in parents:
                raise ValueError(f"armature bone has multiple parents: {by_id[child].get('name')}")
            parents[child] = bone_id

    validated: set[str] = set()
    visiting: set[str] = set()

    def validate_hierarchy(bone_id: str) -> None:
        if bone_id in validated:
            return
        if bone_id in visiting:
            raise ValueError("armature bone hierarchy contains a cycle")
        visiting.add(bone_id)
        parent_id = parents.get(bone_id)
        if parent_id is not None:
            validate_hierarchy(parent_id)
        visiting.remove(bone_id)
        validated.add(bone_id)

    mesh_positions = [tuple(float(value) for value in raw) for raw in mesh.get("vertices", {}).values()]
    if not mesh_positions:
        raise ValueError("weighted mesh has no vertices")
    lower = tuple(min(position[axis] for position in mesh_positions) for axis in range(3))
    upper = tuple(max(position[axis] for position in mesh_positions) for axis in range(3))
    largest_span = max(upper[axis] - lower[axis] for axis in range(3))
    margin = largest_span * 0.35 + 0.5
    for bone_id, bone in by_id.items():
        validate_hierarchy(bone_id)
        pivot = absolute_origins[bone_id]
        if any(
            pivot[axis] < lower[axis] - margin or pivot[axis] > upper[axis] + margin
            for axis in range(3)
        ):
            raise ValueError(f"armature bone pivot outside mesh bounds: {bone.get('name')}")


def audit(path: Path, allowed: set[tuple[str, str]]) -> tuple[list[tuple[str, str, int]], int]:
    document = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(document, dict) or not isinstance(document.get("elements"), list):
        raise ValueError("expected a Blockbench model with an elements list")
    owners = _owners(document)
    elements = [element for element in document.get("elements", []) if isinstance(element, dict)]
    meshes_by_id = {
        element["uuid"]: element for element in elements
        if element.get("type") == "mesh" and isinstance(element.get("uuid"), str)
    }
    if not meshes_by_id:
        raise ValueError("model contains no mesh elements with UUIDs")
    bones = [element for element in elements if element.get("type") == "armature_bone"]
    weighted_mesh_ids = {
        child
        for armature in elements if armature.get("type") == "armature"
        for child in armature.get("children", [])
        if isinstance(child, str) and child in meshes_by_id
    }
    positions: dict[str, set[tuple[float, float, float]]] = {}
    face_count = 0
    for element in elements:
        if element.get("type") != "mesh":
            continue
        if element.get("uuid") in weighted_mesh_ids:
            _validate_weighted_mesh(element, bones)
            _validate_armature_pivots(element, bones)
            face_count += len(element.get("faces", {}))
            continue
        owner = owners.get(element.get("uuid"))
        if owner is None:
            raise ValueError(f"mesh has no owning bone: {element.get('name')}")
        bucket = positions.setdefault(owner, set())
        for raw in element.get("vertices", {}).values():
            if len(raw) != 3 or not all(
                isinstance(value, (int, float))
                and not isinstance(value, bool)
                and math.isfinite(value)
                for value in raw
            ):
                raise ValueError(f"invalid vertex in {element.get('name')}")
            bucket.add(tuple(round(float(value), 6) for value in raw))
        face_count += len(element.get("faces", {}))

    seams = []
    bones = sorted(positions)
    for index, left in enumerate(bones):
        for right in bones[index + 1:]:
            shared = len(positions[left] & positions[right])
            if shared:
                seams.append((left, right, shared))
    if face_count == 0:
        raise ValueError("model contains no mesh faces")
    unsafe = [seam for seam in seams if tuple(sorted(seam[:2])) not in allowed]
    return unsafe, face_count


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    parser.add_argument("--allow-seam", action="append", default=[], type=_pair)
    args = parser.parse_args()
    try:
        unsafe, faces = audit(args.model, set(args.allow_seam))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
        parser.exit(1, f"RIG_AUDIT_FAILED: {exc}\n")
    if unsafe:
        details = ", ".join(f"{left}:{right}={count}" for left, right, count in unsafe)
        parser.exit(1, f"RIG_AUDIT_FAILED: unapproved animated seams: {details}\n")
    print(f"RIG_AUDIT_PASS BONES=COHESIVE FACES={faces} APPROVED_SEAMS={len(args.allow_seam)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
