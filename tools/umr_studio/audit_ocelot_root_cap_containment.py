"""Measure upper-leg cap penetration into the closed torso, in rest space.

This is a nearest-surface signed-distance probe, not an animation or visual
approval. The torso is reconstructed from the actual candidate UMSKIN1 mesh.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector


ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "Modelle/Exports/umr-studio/ocelot"
HELPER = BASE / "v197-exact-root-union-probe-20261004/source/build_v197_exact_root_union_probe.py"
UPPER = ("front_upper_left", "front_upper_right", "hind_thigh_left", "hind_thigh_right")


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
    if not source.is_file():
        raise FileNotFoundError(source)
    spec = importlib.util.spec_from_file_location("root_cap_helper", HELPER)
    if spec is None or spec.loader is None:
        raise RuntimeError(HELPER)
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    helper.SOURCE = source
    bpy.ops.wm.read_factory_settings(use_empty=True)
    positions, owners, triangles = helper.read_mesh()
    body = helper.object_for("closed torso", helper.TORSO, positions, owners, triangles)
    if helper.topology(body)["components"] != 1 or helper.topology(body)["boundary_edges"]:
        raise ValueError("torso is not one closed component")
    report = {}
    for owner in UPPER:
        rows = {tuple(round(value, 5) for value in point) for point, name in zip(positions, owners) if name == owner}
        top_y = min(row[1] for row in rows)
        cap = sorted(row for row in rows if abs(row[1] - top_y) <= 1e-4)
        next_y = min(row[1] for row in rows if row[1] > top_y + 1e-4)
        if len(cap) != 8:
            raise ValueError(f"expected one eight-point cap: {owner} {len(cap)}")
        cases = {}
        for label, dy, lateral in (
            ("current", 0.0, 0.0),
            ("tuck_y09_x00", 0.9, 0.0),
            ("tuck_y09_x04", 0.9, 0.4),
            ("tuck_y09_x07", 0.9, 0.7),
        ):
            if top_y + dy >= next_y - 1e-4:
                continue
            direction = 1.0 if owner.endswith("_left") else -1.0
            distances = [signed_distance(body, (x + direction * lateral, y + dy, z)) for x, y, z in cap]
            cases[label] = {
                "signed_distances": [round(value, 5) for value in distances],
                "all_inside": all(value < -1e-4 for value in distances),
                "min_interior_margin": round(-max(distances), 5),
            }
        report[owner] = {"top_y": top_y, "next_section_y": next_y, "top_cap_vertices": len(cap), "cases": cases}
    output = candidate / "evidence/root-cap-containment.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps({
        "source": str(source.relative_to(ROOT)).replace("\\", "/"),
        "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "method": "Blender nearest outward torso surface; negative signed distance is interior",
        "coordinate_system": "UMSKIN1 X=lateral, Y=down, Z=back",
        "upper_legs": report,
        "limit": "Rest-space top cap only; no posed contact, surface continuity or Minecraft-client proof",
        "form_approved": False,
        "runtime_changed": False,
    }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({owner: {label: item["min_interior_margin"] for label, item in value["cases"].items()} for owner, value in report.items()}))


if __name__ == "__main__":
    main()
