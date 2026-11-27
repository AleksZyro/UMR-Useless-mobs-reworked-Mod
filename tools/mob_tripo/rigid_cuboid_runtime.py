"""Convert reviewed rigid native Blockbench parts to a hard-weight UMSKIN1 rig.

Unlike a smooth skin, every source part belongs to exactly one bone. Rotating an
arm, leg, head, ear, or tail therefore cannot stretch or split its geometry.
"""

from __future__ import annotations

import argparse
import base64
import json
import math
from pathlib import Path
from typing import Callable, Mapping, Sequence
import uuid

import numpy as np

if __package__ in (None, ""):
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from tools.mob_tripo.weighted_runtime import WeightedRig, encode_umskin1


BoneClassifier = Callable[[tuple[float, float, float]], str]


ROOTED_HUSK_BONES: tuple[tuple[str, str | None, tuple[float, float, float]], ...] = (
    ("root", None, (0.0, 24.0, 0.0)),
    ("pelvis", "root", (0.0, 14.0, 0.0)),
    ("spine_lower", "pelvis", (0.0, 12.0, 0.0)),
    ("chest", "spine_lower", (0.0, 9.0, 0.0)),
    ("neck", "chest", (0.0, 6.0, 0.0)),
    ("head", "neck", (0.0, 5.0, 0.0)),
    ("upper_arm_left", "chest", (-3.0, 8.0, 0.0)),
    ("lower_arm_left", "upper_arm_left", (-4.0, 12.0, 0.0)),
    ("hand_left", "lower_arm_left", (-4.0, 16.0, 0.0)),
    ("upper_arm_right", "chest", (3.0, 8.0, 0.0)),
    ("lower_arm_right", "upper_arm_right", (4.0, 12.0, 0.0)),
    ("hand_right", "lower_arm_right", (4.0, 16.0, 0.0)),
    ("axe_anchor", "hand_right", (4.0, 16.0, -1.0)),
    ("thigh_left", "pelvis", (-1.5, 14.0, 0.0)),
    ("shin_left", "thigh_left", (-1.5, 19.0, 0.0)),
    ("foot_left", "shin_left", (-1.5, 23.0, -0.5)),
    ("thigh_right", "pelvis", (1.5, 14.0, 0.0)),
    ("shin_right", "thigh_right", (1.5, 19.0, 0.0)),
    ("foot_right", "shin_right", (1.5, 23.0, -0.5)),
)


def classify_rooted_husk(center: tuple[float, float, float]) -> str:
    """Assign one 1x1 source voxel to one anatomical rigid part."""
    x, y, _ = center
    runtime_y = 24.0 - y
    if y >= 18.0:
        return "head"
    if abs(x) >= 2.5 and y >= 8.0:
        side = "left" if x < 0.0 else "right"
        if runtime_y < 11.0:
            section = "upper_arm"
        elif runtime_y < 15.0:
            section = "lower_arm"
        else:
            section = "hand"
        return f"{section}_{side}"
    if y < 10.0:
        side = "left" if x < 0.0 else "right"
        if runtime_y < 18.0:
            section = "thigh"
        elif runtime_y < 22.0:
            section = "shin"
        else:
            section = "foot"
        return f"{section}_{side}"
    if y >= 16.5:
        return "neck"
    if y >= 13.0:
        return "chest"
    if y >= 11.0:
        return "spine_lower"
    return "pelvis"


def _runtime_position(point: Sequence[float]) -> tuple[float, float, float]:
    return float(point[0]), 24.0 - float(point[1]), float(point[2])


def _finite_vector(value, label: str) -> tuple[float, float, float]:
    if not isinstance(value, (list, tuple)) or len(value) != 3:
        raise ValueError(f"Cuboid {label} requires three finite coordinates")
    try:
        vector = tuple(float(component) for component in value)
    except (TypeError, ValueError) as error:
        raise ValueError(f"Cuboid {label} requires three finite coordinates") from error
    if not all(math.isfinite(component) for component in vector):
        raise ValueError(f"Cuboid {label} requires three finite coordinates")
    return vector


def _cube_transform(element: dict, document: dict):
    rotation = _finite_vector(element.get("rotation", [0, 0, 0]), "rotation")
    if not any(rotation):
        return lambda point: tuple(point)
    if document.get("meta", {}).get("model_format") != "free":
        raise ValueError("Rotated cuboids currently require reviewed free-format ZYX semantics")
    origin = np.asarray(_finite_vector(element.get("origin"), "origin"))
    if (element.get("rescale") or element.get("inflate", 0) != 0
            or element.get("stretch", [1, 1, 1]) != [1, 1, 1]):
        raise ValueError("Rotated cuboid rescale/inflate/stretch is not supported")
    # Blockbench free-format cube preview: T(origin) Rz Ry Rx T(-origin).
    # Apply in author Y-up space BEFORE the runtime Y reflection/recentring.
    x, y, z = map(math.radians, rotation)
    cx, cy, cz = math.cos(x), math.cos(y), math.cos(z)
    sx, sy, sz = math.sin(x), math.sin(y), math.sin(z)
    rx = np.array(((1, 0, 0), (0, cx, -sx), (0, sx, cx)))
    ry = np.array(((cy, 0, sy), (0, 1, 0), (-sy, 0, cy)))
    rz = np.array(((cz, -sz, 0), (sz, cz, 0), (0, 0, 1)))
    matrix = rz @ ry @ rx
    return lambda point: tuple(origin + matrix @ (np.asarray(point) - origin))


def _face_corners(lower: Sequence[float], upper: Sequence[float]) -> Mapping[str, tuple[tuple[float, float, float], ...]]:
    x0, y0, z0 = map(float, lower)
    x1, y1, z1 = map(float, upper)
    return {
        "north": ((x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0)),
        "south": ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)),
        "east": ((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)),
        "west": ((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)),
        "up": ((x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)),
        "down": ((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)),
    }


def _cube_face_uvs(face_name: str, face: dict, width: float, height: float):
    """Match Blockbench setShape/updateUV without changing vertex ordering.

    The preview uses a different spatial order for each cube face. A single
    rectangle order for every face mirrors/rotates the material on the mesh.
    Keep image-top-origin V here; Blockbench's Three preview uses 1 - V.
    """
    rectangle = face.get('uv')
    if not isinstance(rectangle, list) or len(rectangle) != 4:
        raise ValueError('Every rendered cuboid face requires a four-value UV rectangle')
    u0, v0, u1, v1 = map(float, rectangle)
    if not all(math.isfinite(v) for v in (u0, v0, u1, v1)):
        raise ValueError('Cuboid face UVs must be finite')
    rotation = face.get('rotation', 0)
    if rotation not in (0, 90, 180, 270):
        raise ValueError('Cuboid face UV rotation must be 0, 90, 180 or 270')
    preview = [(u0/width, v0/height), (u1/width, v0/height),
               (u0/width, v1/height), (u1/width, v1/height)]
    for _ in range(int(rotation)//90):
        preview = [preview[2], preview[0], preview[3], preview[1]]
    order = {'north': (3, 1, 0, 2), 'east': (3, 1, 0, 2),
             'south': (2, 3, 1, 0), 'west': (2, 3, 1, 0),
             'up': (0, 2, 3, 1), 'down': (2, 3, 1, 0)}[face_name]
    return tuple(preview[i] for i in order)


def _native_mesh_triangles(element: dict, document: dict):
    """Deliberately narrow native mesh contract, not a general Tripo importer.

    Installed Blockbench 5.1.6 MeshPreviewController uses local vertex positions
    directly. Require identity transforms and authored triangles so there is no
    ambiguous quad sorting, deformation, or hidden pivot-space conversion.
    """
    if document.get('meta', {}).get('model_format') != 'free':
        raise ValueError('Native mesh requires free format')
    if (any(_finite_vector(element.get('origin', [0, 0, 0]), 'mesh origin'))
            or any(_finite_vector(element.get('rotation', [0, 0, 0]), 'mesh rotation'))
            or element.get('weights') or element.get('vertex_weights')
            or element.get('inflate', 0) or element.get('rescale')
            or element.get('stretch', [1, 1, 1]) != [1, 1, 1]
            or element.get('shading', 'flat') != 'flat'):
        raise ValueError('Native mesh requires identity rest transform and rigid ownership')
    if not element.get('rig_bone'):
        raise ValueError('Native mesh requires one explicit whole-part rig_bone')
    vertices = {key: _finite_vector(value, 'mesh vertex')
                for key, value in element.get('vertices', {}).items()}
    result = []
    for face in element.get('faces', {}).values():
        keys = face.get('vertices', [])
        if len(keys) != 3 or len(set(keys)) != 3 or any(k not in vertices for k in keys):
            raise ValueError('Native mesh faces must be explicit three-vertex triangles')
        if face.get('texture') != 0:
            raise ValueError('Native mesh faces require the single texture at index zero')
        points = [vertices[key] for key in keys]
        p = np.asarray(points)
        if np.linalg.norm(np.cross(p[1]-p[0], p[2]-p[0])) <= 1e-10:
            raise ValueError('Native mesh contains a degenerate triangle')
        uv = [face.get('uv', {}).get(key) for key in keys]
        if any(not isinstance(pair, (list, tuple)) or len(pair) != 2
               or any(not isinstance(v, (float, int)) or not math.isfinite(v) for v in pair) for pair in uv):
            raise ValueError('Native mesh requires finite per-vertex UV pairs')
        result.append((points, uv))
    if not result:
        raise ValueError('Native mesh contains no triangles')
    return result


def load_rigid_cuboid_bbmodel(
    path: Path,
    name: str,
    bones: Sequence[tuple[str, str | None, tuple[float, float, float]]],
    classifier: BoneClassifier,
    *,
    horizontal_scale: float = 1.0,
    vertical_scale: float = 1.0,
) -> WeightedRig:
    document = json.loads(Path(path).read_text(encoding="utf-8"))
    width = float(document.get("resolution", {}).get("width", 0))
    height = float(document.get("resolution", {}).get("height", 0))
    if width <= 0.0 or height <= 0.0:
        raise ValueError("Cuboid model requires a positive texture resolution")

    bone_names = tuple(bone[0] for bone in bones)
    if len(set(bone_names)) != len(bone_names):
        raise ValueError("Rigid bone names must be unique")
    indices = {bone_name: index for index, bone_name in enumerate(bone_names)}
    parents = tuple(-1 if parent is None else indices[parent] for _, parent, _ in bones)
    pivots = np.asarray([pivot for _, _, pivot in bones], dtype=np.float32)

    positions: list[tuple[float, float, float]] = []
    uvs: list[tuple[float, float]] = []
    triangles: list[tuple[int, int, int]] = []
    owners: list[int] = []
    face_count = 0
    for element in document.get("elements", []):
        if element.get('type') == 'mesh':
            faces = _native_mesh_triangles(element, document)
            owner_name = element['rig_bone']
            if owner_name not in indices:
                raise ValueError(f'Unknown native mesh bone: {owner_name}')
            for points, face_uvs in faces:
                start = len(positions)
                positions.extend(_runtime_position(point) for point in points)
                uvs.extend((uv[0]/width, uv[1]/height) for uv in face_uvs)
                owners.extend([indices[owner_name]] * 3)
                triangles.append((start, start+1, start+2))
                face_count += 1
            continue
        if element.get("type") != "cube":
            continue
        lower = _finite_vector(element.get("from"), "from")
        upper = _finite_vector(element.get("to"), "to")
        transform = _cube_transform(element, document)
        center = transform(tuple((lower[axis] + upper[axis]) * 0.5 for axis in range(3)))
        owner_name = str(element.get("rig_bone") or classifier(center))
        if owner_name not in indices:
            raise ValueError(f"Classifier returned unknown bone: {owner_name}")
        owner = indices[owner_name]
        corners = _face_corners(lower, upper)
        for face_name, corner_points in corners.items():
            face = element.get("faces", {}).get(face_name)
            if not face or face.get("texture") is None:
                continue
            face_uvs = _cube_face_uvs(face_name, face, width, height)
            start = len(positions)
            positions.extend(_runtime_position(transform(point)) for point in corner_points)
            uvs.extend(face_uvs)
            owners.extend((owner, owner, owner, owner))
            triangles.extend(((start, start + 1, start + 2), (start, start + 2, start + 3)))
            face_count += 1
    if not face_count:
        raise ValueError("Cuboid model contains no rendered faces")

    position_array = np.asarray(positions, dtype=np.float32)
    centering_positions = position_array
    center_bones = document.get("umr_center_bones")
    if center_bones is not None:
        if (not isinstance(center_bones, list) or not center_bones
                or any(not isinstance(bone, str) or bone not in indices for bone in center_bones)):
            raise ValueError("umr_center_bones requires a nonempty list of known bones")
        center_indices = {indices[bone] for bone in center_bones}
        centering_positions = position_array[[owner in center_indices for owner in owners]]
        if not len(centering_positions):
            raise ValueError("umr_center_bones must own rendered geometry")
    center_x = float((centering_positions[:, 0].min() + centering_positions[:, 0].max()) * 0.5)
    center_z = float((centering_positions[:, 2].min() + centering_positions[:, 2].max()) * 0.5)
    position_array[:, 0] = (position_array[:, 0] - center_x) * horizontal_scale
    position_array[:, 2] = (position_array[:, 2] - center_z) * horizontal_scale
    position_array[:, 1] = 24.0 - (24.0 - position_array[:, 1]) * vertical_scale
    # Pivots (including empty item anchors) share the geometry's coordinate frame.
    # Recentering vertices alone changes every joint's effective rotation centre.
    pivots[:, 0] = (pivots[:, 0] - center_x) * horizontal_scale
    pivots[:, 2] = (pivots[:, 2] - center_z) * horizontal_scale
    pivots[:, 1] = 24.0 - (24.0 - pivots[:, 1]) * vertical_scale

    bone_indices = np.zeros((len(positions), 4), dtype=np.uint8)
    bone_indices[:, 0] = np.asarray(owners, dtype=np.uint8)
    weights = np.zeros((len(positions), 4), dtype=np.float32)
    weights[:, 0] = 1.0
    return WeightedRig(
        name=name,
        bone_names=bone_names,
        parents=parents,
        pivots=pivots,
        positions=position_array,
        uvs=np.asarray(uvs, dtype=np.float32),
        triangles=np.asarray(triangles, dtype=np.uint32),
        bone_indices=bone_indices,
        weights=weights,
        source_triangles=len(triangles),
        weight_source=("reviewed_rigid_native_parts" if any(e.get('type') == 'mesh' for e in document.get('elements', []))
                       else "reviewed_rigid_cuboids"),
    )


def embedded_texture(document_path: Path) -> bytes:
    document = json.loads(Path(document_path).read_text(encoding="utf-8"))
    textures = document.get("textures", [])
    if len(textures) != 1:
        raise ValueError("Rigid pilot requires exactly one embedded texture")
    source = str(textures[0].get("source", ""))
    prefix = "data:image/png;base64,"
    if not source.startswith(prefix):
        raise ValueError("Rigid pilot texture must be an embedded PNG")
    return base64.b64decode(source[len(prefix):], validate=True)


def build_grouped_bbmodel(
    source_path: Path,
    output_path: Path,
    bones: Sequence[tuple[str, str | None, tuple[float, float, float]]],
    classifier: BoneClassifier,
    *,
    project_name: str = "rooted_husk Minecraft Native Rigid Rig QA",
) -> None:
    """Write a review project whose outliner mirrors the runtime hierarchy."""
    document = json.loads(Path(source_path).read_text(encoding="utf-8"))
    namespace = uuid.UUID("04254dcb-77b7-459f-9ef6-3bcd2ce337a4")
    groups: dict[str, dict] = {}
    for name, _, runtime_pivot in bones:
        groups[name] = {
            "name": name,
            "origin": [runtime_pivot[0], 24.0 - runtime_pivot[1], runtime_pivot[2]],
            "uuid": str(uuid.uuid5(namespace, f"rigid:{name}")),
            "children": [],
        }
    roots: list[dict] = []
    for name, parent, _ in bones:
        if parent is None:
            roots.append(groups[name])
        else:
            groups[parent]["children"].append(groups[name])
    if len(roots) != 1:
        raise ValueError("Grouped Blockbench model requires exactly one root")
    for element in document.get("elements", []):
        if element.get('type') == 'mesh':
            _native_mesh_triangles(element, document)
            owner = element['rig_bone']
            if owner not in groups:
                raise ValueError(f'Unknown native mesh bone: {owner}')
            groups[owner]['children'].append(element['uuid'])
            continue
        if element.get("type") != "cube":
            continue
        lower = _finite_vector(element.get("from"), "from")
        upper = _finite_vector(element.get("to"), "to")
        transform = _cube_transform(element, document)
        center = transform(tuple((lower[axis] + upper[axis]) * 0.5 for axis in range(3)))
        owner_name = str(element.get("rig_bone") or classifier(center))
        groups[owner_name]["children"].append(element["uuid"])
    document["name"] = project_name
    document["outliner"] = roots
    document["animations"] = []
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    Path(output_path).write_text(json.dumps(document, separators=(",", ":")), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("texture_output", type=Path)
    parser.add_argument("--qa-output", type=Path)
    args = parser.parse_args()
    rig = load_rigid_cuboid_bbmodel(
        args.source, "rooted_husk", ROOTED_HUSK_BONES, classify_rooted_husk,
        horizontal_scale=1.2, vertical_scale=1.3,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.texture_output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(encode_umskin1(rig))
    args.texture_output.write_bytes(embedded_texture(args.source))
    if args.qa_output is not None:
        build_grouped_bbmodel(
            args.source, args.qa_output, ROOTED_HUSK_BONES, classify_rooted_husk
        )
    print(
        f"WROTE {args.output} bones={len(rig.bone_names)} "
        f"vertices={len(rig.positions)} triangles={len(rig.triangles)}"
    )


if __name__ == "__main__":
    main()
