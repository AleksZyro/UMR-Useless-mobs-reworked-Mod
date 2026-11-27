"""Sweep four proximal leg bones through local-X angles against the torso.

Only cap containment is measured. This is not a full animation, collision or
surface-continuity proof. Each leg is rotated alone in the neutral body pose.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.umr_studio.audit_umskin1_independence import _bone_matrix, _mat_mul, _transform  # noqa: E402

BASE = ROOT / "Modelle/Exports/umr-studio/ocelot"
HELPER = BASE / "v197-exact-root-union-probe-20261004/source/build_v197_exact_root_union_probe.py"
IO_SOURCE = BASE / "native-v105-authored-loft-body-uv-20260924/source/build_v105_authored_loft_body_uv.py"
UPPER = ("front_upper_left", "front_upper_right", "hind_thigh_left", "hind_thigh_right")
ANGLES = list(range(-45, 46, 5))


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def signed_distance(body: bpy.types.Object, point: tuple[float, float, float]) -> float:
    hit, nearest, normal, _ = body.closest_point_on_mesh(Vector(point))
    if not hit:
        raise ValueError(f"no torso surface found near {point}")
    return (Vector(point) - nearest).dot(normal)


def pose_point(record: tuple, matrices: list, cap_offset_y: float = 0.0) -> tuple[float, float, float]:
    original = (float(record[0]), float(record[1]) + cap_offset_y, float(record[2]))
    output = [0.0, 0.0, 0.0]
    for index, weight in zip(record[5:9], record[9:13]):
        if weight <= 0.0:
            continue
        transformed = _transform(matrices[int(index)], original)
        for axis in range(3):
            output[axis] += float(weight) * transformed[axis]
    return tuple(output)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    candidate = (ROOT / args.candidate).resolve() if not args.candidate.is_absolute() else args.candidate.resolve()
    if candidate.parent != BASE.resolve():
        raise ValueError(f"candidate must be directly under {BASE}")
    source = candidate / "rig/ocelot.skinmesh"
    for path in (source, HELPER, IO_SOURCE):
        if not path.is_file():
            raise FileNotFoundError(path)
    io = load("umskin1_angle_io", IO_SOURCE)
    bones, names, records, triangles = io.reader.read_mesh(source)
    helper = load("umskin1_angle_torso", HELPER)
    helper.SOURCE = source
    bpy.ops.wm.read_factory_settings(use_empty=True)
    positions, owners, helper_triangles = helper.read_mesh()
    if len(positions) != len(records) or helper_triangles != triangles:
        raise ValueError("torso parser and UMSKIN1 parser disagree")
    torso = helper.object_for("sweep torso", helper.TORSO, positions, owners, helper_triangles)
    topo = helper.topology(torso)
    if topo["components"] != 1 or topo["boundary_edges"] or topo["nonmanifold_edges"]:
        raise ValueError(f"torso is not one closed manifold: {topo}")
    report = {}
    for owner in UPPER:
        top_y = min(float(record[1]) for record in records if names[int(record[5])] == owner)
        next_y = min(float(record[1]) for record in records if names[int(record[5])] == owner and float(record[1]) > top_y + 1e-4)
        cap_by_position = {}
        for record in records:
            if names[int(record[5])] == owner and abs(float(record[1]) - top_y) < 1e-4:
                key = tuple(round(float(value), 5) for value in record[:3])
                cap_by_position.setdefault(key, record)
        if len(cap_by_position) != 8:
            raise ValueError(f"expected eight cap positions for {owner}")
        hypothetical = {}
        offsets = (0.0, 0.4, 0.8, 1.2, 1.6) if owner.startswith("hind_") else (0.0,)
        offsets = tuple(value for value in offsets if top_y + value < next_y - 1e-4)
        for offset in offsets:
            steps = []
            for degrees in ANGLES:
                matrices = []
                for name, parent, pivot in bones:
                    angle = math.radians(degrees if name == owner else 0.0)
                    local = _bone_matrix(pivot, (angle, 0.0, 0.0))
                    matrices.append(local if parent < 0 else _mat_mul(matrices[parent], local))
                distances = [signed_distance(torso, pose_point(record, matrices, offset)) for record in cap_by_position.values()]
                steps.append({
                    "degrees": degrees,
                    "minimum_inside_margin": round(-max(distances), 5),
                    "outside_cap_points": sum(value >= -1e-4 for value in distances),
                })
            hypothetical[str(offset)] = {
                "all_steps_cap_inside": all(step["outside_cap_points"] == 0 for step in steps),
                "worst_inside_margin": min(step["minimum_inside_margin"] for step in steps),
                "worst_angle": min(steps, key=lambda step: step["minimum_inside_margin"])["degrees"],
            }
            if offset == 0.0:
                current_steps = steps
        report[owner] = {
            "rest_top_y": round(top_y, 5),
            "next_section_y": round(next_y, 5),
            "angle_steps": current_steps,
            "all_steps_cap_inside": hypothetical["0.0"]["all_steps_cap_inside"],
            "worst_inside_margin": hypothetical["0.0"]["worst_inside_margin"],
            "hypothetical_cap_y_tucks": hypothetical,
        }
    output = candidate / "evidence/root-angle-sweep.json"
    output.write_text(json.dumps({
        "source_mesh_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "method": "one proximal bone at a time, local-X -45 to +45 degrees in 5-degree steps, four stored weight channels",
        "torso": topo,
        "upper_legs": report,
        "limits": "No full joint-chain gait, moving-body contact, surface continuity, texture or Minecraft-client proof",
        "form_approved": False,
        "runtime_changed": False,
    }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({owner: {"all_inside": value["all_steps_cap_inside"], "worst_margin": value["worst_inside_margin"]} for owner, value in report.items()}))


if __name__ == "__main__":
    main()
