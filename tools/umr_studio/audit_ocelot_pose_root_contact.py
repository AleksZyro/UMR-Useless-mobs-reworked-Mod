"""Audit proximal leg contact in one baked, explicitly non-client test pose."""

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


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read(helper, source: Path):
    helper.SOURCE = source
    return helper.read_mesh()


def closest_signed(body: bpy.types.Object, point: tuple[float, float, float]) -> float:
    hit, location, normal, _ = body.closest_point_on_mesh(Vector(point))
    if not hit:
        raise ValueError(f"no torso surface found for {point}")
    return (Vector(point) - location).dot(normal)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    candidate = (ROOT / args.candidate).resolve() if not args.candidate.is_absolute() else args.candidate.resolve()
    if candidate.parent != BASE.resolve():
        raise ValueError(f"candidate must be directly under {BASE}")
    rest = candidate / "rig/ocelot.skinmesh"
    pose = candidate / "evidence/limb-pose-probe/rig/ocelot.skinmesh"
    for path in (rest, pose, HELPER):
        if not path.is_file():
            raise FileNotFoundError(path)
    helper = load("umskin1_contact_helper", HELPER)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rest_points, rest_owners, rest_triangles = read(helper, rest)
    pose_points, pose_owners, pose_triangles = read(helper, pose)
    if len(rest_points) != len(pose_points) or rest_owners != pose_owners or rest_triangles != pose_triangles:
        raise ValueError("baked pose changed owner order or topology")
    torso = helper.object_for("posed torso", helper.TORSO, pose_points, pose_owners, pose_triangles)
    torso_topology = helper.topology(torso)
    if torso_topology["components"] != 1 or torso_topology["boundary_edges"]:
        raise ValueError("torso is not a closed component")
    report = {}
    for owner in UPPER:
        top_y = min(point[1] for point, name in zip(rest_points, rest_owners) if name == owner)
        cap_indices = [index for index, (point, name) in enumerate(zip(rest_points, rest_owners)) if name == owner and abs(point[1] - top_y) < 1e-4]
        cap_points = {tuple(round(value, 5) for value in pose_points[index]) for index in cap_indices}
        if len(cap_points) != 8:
            raise ValueError(f"posed cap is not eight unique points: {owner} {len(cap_points)}")
        signed = [closest_signed(torso, point) for point in cap_points]
        leg = helper.object_for(f"posed {owner}", {owner}, pose_points, pose_owners, pose_triangles)
        leg_topology = helper.topology(leg)
        body = helper.object_for(f"torso for {owner}", helper.TORSO, pose_points, pose_owners, pose_triangles)
        before_volume = helper.topology(body)["signed_volume"]
        modifier = body.modifiers.new("Manifold pose-contact audit", "BOOLEAN")
        modifier.operation = "UNION"
        modifier.solver = "MANIFOLD"
        modifier.object = leg
        bpy.ops.object.select_all(action="DESELECT")
        body.select_set(True)
        bpy.context.view_layer.objects.active = body
        bpy.ops.object.modifier_apply(modifier=modifier.name)
        joined = helper.topology(body)
        report[owner] = {
            "rest_top_y": round(top_y, 5),
            "posed_top_cap_signed_distances": [round(value, 5) for value in sorted(signed)],
            "all_top_cap_inside_posed_torso": all(value < -1e-4 for value in signed),
            "top_cap_interior_margin": round(-max(signed), 5),
            "leg_topology": leg_topology,
            "after_rest_torso_plus_posed_leg_union": joined,
            "union_connected": joined["components"] == 1 and joined["boundary_edges"] == 0 and joined["nonmanifold_edges"] == 0,
            "volume_gain": round(joined["signed_volume"] - before_volume, 5),
        }
        bpy.data.objects.remove(body, do_unlink=True)
        bpy.data.objects.remove(leg, do_unlink=True)
    output = candidate / "evidence/limb-pose-probe/root-contact.json"
    output.write_text(json.dumps({
        "rest_mesh_sha256": hashlib.sha256(rest.read_bytes()).hexdigest(),
        "posed_mesh_sha256": hashlib.sha256(pose.read_bytes()).hexdigest(),
        "method": "posed top-cap nearest torso surface and per-leg Manifold union, diagnostic only",
        "rotation_probe": "left front upper +27 degrees, left front lower -38, left hind thigh -23, left hind shin +34 around local X",
        "upper_legs": report,
        "limits": "One synthetic pose; no gait sweep, client, animation clip, UV seam or performance approval",
        "form_approved": False,
        "runtime_changed": False,
    }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({owner: {"cap_margin": result["top_cap_interior_margin"], "union_connected": result["union_connected"], "volume_gain": result["volume_gain"]} for owner, result in report.items()}))


if __name__ == "__main__":
    main()
