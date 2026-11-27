"""Measure where each proximal leg ring protrudes beyond the torso shell."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import sys
from collections import defaultdict
from pathlib import Path

import bpy
from mathutils import Vector


ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "Modelle/Exports/umr-studio/ocelot"
HELPER = BASE / "v197-exact-root-union-probe-20261004/source/build_v197_exact_root_union_probe.py"
UPPER = ("front_upper_left", "front_upper_right", "hind_thigh_left", "hind_thigh_right")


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
        raise ValueError(f"no torso surface near {point}")
    return (Vector(point) - nearest).dot(normal)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    candidate = (ROOT / args.candidate).resolve() if not args.candidate.is_absolute() else args.candidate.resolve()
    if candidate.parent != BASE.resolve():
        raise ValueError(f"candidate must be directly under {BASE}")
    source = candidate / "rig/ocelot.skinmesh"
    helper = load("ring_exposure_helper", HELPER)
    helper.SOURCE = source
    bpy.ops.wm.read_factory_settings(use_empty=True)
    positions, owners, triangles = helper.read_mesh()
    body = helper.object_for("closed torso", helper.TORSO, positions, owners, triangles)
    topology = helper.topology(body)
    if topology["components"] != 1 or topology["boundary_edges"] or topology["nonmanifold_edges"]:
        raise ValueError(f"torso is not closed: {topology}")
    results = {}
    for owner in UPPER:
        rings = defaultdict(set)
        for point, name in zip(positions, owners):
            if name == owner:
                rings[round(point[1], 4)].add(tuple(round(value, 5) for value in point))
        records = []
        for y, points in sorted(rings.items()):
            distances = [(point, signed_distance(body, point)) for point in sorted(points)]
            entry = {
                "ring_y": y,
                "points": len(points),
                "outside_points": sum(distance > 1e-4 for _, distance in distances),
                "maximum_exterior_distance": round(max(distance for _, distance in distances), 5),
                "point_distances": [
                    {"xyz": list(point), "signed_distance": round(distance, 5)}
                    for point, distance in distances
                ],
            }
            if owner.startswith("front_") and 9.8 <= y <= 12.7:
                entry["hypothetical_z_inset"] = {}
                for dz in (0.4, 0.7, 1.0, 1.3):
                    trial = [signed_distance(body, (point[0], point[1], point[2] + dz)) for point in points]
                    entry["hypothetical_z_inset"][str(dz)] = {
                        "outside_points": sum(distance > 1e-4 for distance in trial),
                        "maximum_exterior_distance": round(max(trial), 5),
                    }
            records.append(entry)
        results[owner] = records
    output = candidate / "evidence/root-ring-exposure.json"
    output.write_text(json.dumps({
        "source_mesh_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "method": "nearest signed distance from each unique upper-leg ring point to actual closed torso",
        "positive_distance": "point protrudes outside torso",
        "upper_legs": results,
        "limits": "Ring vertices only, rest pose, not full surface intersection, movement or reference approval",
        "form_approved": False,
        "runtime_changed": False,
    }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({owner: [(ring["ring_y"], ring["outside_points"], ring["maximum_exterior_distance"]) for ring in records] for owner, records in results.items()}))


if __name__ == "__main__":
    main()
