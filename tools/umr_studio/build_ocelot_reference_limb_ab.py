"""Isolated A/B: replace only v197 leg shells with locally authored reference profiles.

This is a form experiment, not a promotion path. The six-view sheet is an
uncalibrated rendered concept; hidden depth and covered joints remain inferred.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import math
import shutil
import sys
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
BASE = ROOT / "Modelle/Exports/umr-studio/ocelot"
REFERENCE = ROOT / "Modelle/References/ocelot-six-views-v1/ocelot-six-views.png"
SOURCE = BASE / "native-v197-weighted-torso-seams-20261004/rig/ocelot.skinmesh"
TEXTURE = BASE / "native-v197-weighted-torso-seams-20261004/surface/ocelot.png"
V104_SCRIPT = BASE / "native-v104-authored-loft-hybrid-20260924/source/build_v104_authored_loft_hybrid.py"
METHODS = {
    "traced": ("native-v198-traced-limb-profile-20261004", "ocelot_reference_profiles"),
    "sections": ("native-v199-sectioned-limb-profile-20261004", "ocelot_longitudinal_limbs"),
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def signed_area(points: list[tuple[float, float]]) -> float:
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1])) / 2


def triangulate_cap(face: list[int], vertices: list[list[float]]) -> list[list[int]]:
    """Ear-clip a planar cap; old fan triangulation can leak through concavity."""
    points3 = [vertices[index] for index in face]
    spans = [max(point[axis] for point in points3) - min(point[axis] for point in points3) for axis in range(3)]
    drop = min(range(3), key=lambda axis: spans[axis])
    axes = [axis for axis in range(3) if axis != drop]
    points = [(point[axes[0]], point[axes[1]]) for point in points3]
    orientation = 1 if signed_area(points) > 0 else -1
    if abs(signed_area(points)) < 1e-10:
        raise ValueError("zero-area cap")
    remaining = list(range(len(face)))
    triangles: list[list[int]] = []
    while len(remaining) > 3:
        found = False
        for position in range(len(remaining)):
            a, b, c = (remaining[(position - 1) % len(remaining)],
                       remaining[position], remaining[(position + 1) % len(remaining)])
            pa, pb, pc = points[a], points[b], points[c]
            cross = (pb[0] - pa[0]) * (pc[1] - pa[1]) - (pb[1] - pa[1]) * (pc[0] - pa[0])
            if cross * orientation <= 1e-10:
                continue
            def inside(p: tuple[float, float]) -> bool:
                tests = [
                    (pb[0] - pa[0]) * (p[1] - pa[1]) - (pb[1] - pa[1]) * (p[0] - pa[0]),
                    (pc[0] - pb[0]) * (p[1] - pb[1]) - (pc[1] - pb[1]) * (p[0] - pb[0]),
                    (pa[0] - pc[0]) * (p[1] - pc[1]) - (pa[1] - pc[1]) * (p[0] - pc[0]),
                ]
                return all(value * orientation >= -1e-10 for value in tests)
            if any(inside(points[item]) for item in remaining if item not in (a, b, c)):
                continue
            triangles.append([face[a], face[b], face[c]])
            del remaining[position]
            found = True
            break
        if not found:
            raise ValueError("cap is self-intersecting or has unresolved collinear vertices")
    triangles.append([face[index] for index in remaining])
    return triangles


def prepare_parts(parts: list[dict]) -> tuple[list[dict], int]:
    prepared = []
    caps = 0
    for original in parts:
        if not original["name"].startswith(("front_", "hind_")):
            continue
        part = dict(original)
        faces = []
        for face in original["faces"]:
            if len(face) > 4:
                faces.extend(triangulate_cap(face, original["vertices"]))
                caps += 1
            else:
                faces.append(face)
        part["faces"] = faces
        prepared.append(part)
    if len(prepared) != 12:
        raise ValueError(f"expected 12 complete leg shells; got {len(prepared)}")
    return prepared, caps


def mesh_stats(records: list[list[float]], triangles: list[tuple[int, int, int]], names: list[str]) -> dict:
    by_owner = defaultdict(list)
    for triangle in triangles:
        owner = names[int(records[triangle[0]][5])]
        by_owner[owner].append(triangle)
    report = {}
    for owner, faces in by_owner.items():
        if not owner.startswith(("front_", "hind_")):
            continue
        edges = Counter()
        degenerate = 0
        xs, ys, zs = [], [], []
        for face in faces:
            points = [tuple(float(value) for value in records[index][:3]) for index in face]
            for x, y, z in points:
                xs.append(x); ys.append(y); zs.append(z)
            a = tuple(points[1][axis] - points[0][axis] for axis in range(3))
            b = tuple(points[2][axis] - points[0][axis] for axis in range(3))
            cross = (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
            if math.sqrt(sum(value * value for value in cross)) < 1e-8:
                degenerate += 1
            keys = [tuple(round(value, 4) for value in point) for point in points]
            for start, end in zip(keys, keys[1:] + keys[:1]):
                edges[tuple(sorted((start, end)))] += 1
        report[owner] = {
            "triangles": len(faces), "degenerate_triangles": degenerate,
            "boundary_edges": sum(count == 1 for count in edges.values()),
            "nonmanifold_edges": sum(count > 2 for count in edges.values()),
            "bounds_xyz": [[min(xs), max(xs)], [min(ys), max(ys)], [min(zs), max(zs)]],
        }
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("method", choices=METHODS)
    args = parser.parse_args()
    candidate_name, module_name = METHODS[args.method]
    candidate = BASE / candidate_name
    manifest = candidate / "manifest.json"
    for path in (SOURCE, TEXTURE, REFERENCE, V104_SCRIPT, manifest):
        if not path.is_file():
            raise FileNotFoundError(path)
    from tools.free_mesh import ocelot_longitudinal_limbs, ocelot_reference_profiles
    module = ocelot_reference_profiles if args.method == "traced" else ocelot_longitudinal_limbs
    source_parts = module.build_parts()
    parts, cap_count = prepare_parts(source_parts)
    v104 = load_module("v104_limb_ab", V104_SCRIPT)
    bones, names, baseline_records, baseline_triangles = v104.reader.read_mesh(SOURCE)
    v104.old_geometry.build_parts = lambda: parts
    part_bones, new_records, new_triangles, _ = v104.build_mesh()
    if part_bones != bones:
        raise ValueError("leg construction would change bone names, hierarchy or pivots")
    leg_owners = {name for name in names if name.startswith(("front_", "hind_"))}
    retained: list[list[float]] = []
    for triangle in baseline_triangles:
        owner = names[int(baseline_records[triangle[0]][5])]
        if owner not in leg_owners:
            retained.extend([list(baseline_records[index]) for index in triangle])
    if len(retained) % 3:
        raise ValueError("baseline triangle packing changed")
    out_records = retained + new_records
    out_triangles = [(index, index + 1, index + 2) for index in range(0, len(out_records), 3)]
    stats = mesh_stats(out_records, out_triangles, names)
    if set(stats) != leg_owners:
        raise ValueError("some leg owners are absent")
    failures = {owner: item for owner, item in stats.items() if item["degenerate_triangles"] or item["boundary_edges"] or item["nonmanifold_edges"]}
    if failures:
        raise ValueError(f"leg topology not closed: {failures}")
    v104.writer.OCELOT_BONES = [(name, None if parent < 0 else bones[parent][0], pivot) for name, parent, pivot in bones]
    target = candidate / "rig/ocelot.skinmesh"
    target.parent.mkdir(parents=True, exist_ok=True)
    (candidate / "surface").mkdir(parents=True, exist_ok=True)
    (candidate / "source").mkdir(parents=True, exist_ok=True)
    v104.writer.write_mesh(target, out_records, out_triangles)
    shutil.copy2(TEXTURE, candidate / "surface/ocelot.png")
    check_bones, check_names, check_records, check_triangles = v104.reader.read_mesh(target)
    if check_bones != bones or check_names != names or len(check_records) != len(out_records) or check_triangles != out_triangles:
        raise ValueError("UMSKIN1 round-trip failed")
    report = {
        "candidate": candidate_name, "method": args.method,
        "reference": str(REFERENCE.relative_to(ROOT)).replace('\\', '/'),
        "reference_sha256": sha256(REFERENCE),
        "reference_view": "RECHTS", "reference_cameras_verified": False,
        "visible_leg_contour_source": str(Path(module.__file__).relative_to(ROOT)).replace('\\', '/'),
        "visible_leg_contour_source_sha256": sha256(Path(module.__file__)),
        "hidden_leg_depth_inferred": True, "covered_joint_roots_inferred": True,
        "source_mesh_sha256": sha256(SOURCE), "output_mesh_sha256": sha256(target),
        "texture_sha256": sha256(TEXTURE), "body_head_tail_records_preserved": True,
        "bone_pivots_preserved": True, "source_cap_faces_ear_clipped": cap_count,
        "leg_owner_topology": stats, "vertices": len(check_records),
        "triangles": len(check_triangles), "form_approved": False,
        "client_verified": False, "runtime_changed": False,
    }
    (candidate / "source/geometry_spec.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"candidate": candidate_name, "vertices": len(check_records), "triangles": len(check_triangles), "closed_leg_owners": len(stats), "ear_clipped_caps": cap_count, "runtime_changed": False}))


if __name__ == "__main__":
    main()
