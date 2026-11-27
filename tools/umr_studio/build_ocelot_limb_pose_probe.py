"""Bake one isolated multi-bone leg pose for local visual inspection.

Uses the stored hierarchy and four weights, but is not a Minecraft-client or
GeckoLib animation test. The baked mesh lives only inside candidate evidence.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import math
import shutil
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.umr_studio.audit_umskin1_independence import _bone_matrix, _mat_mul, _transform  # noqa: E402

BASE = ROOT / "Modelle/Exports/umr-studio/ocelot"
CANDIDATE = BASE / "native-v199-sectioned-limb-profile-20261004"
IO_SOURCE = BASE / "native-v105-authored-loft-body-uv-20260924/source/build_v105_authored_loft_body_uv.py"
ROTATIONS_DEGREES = {
    "front_upper_left": 27.0,
    "front_lower_left": -38.0,
    "hind_thigh_left": -23.0,
    "hind_shin_left": 34.0,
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


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", type=Path, default=CANDIDATE)
    args = parser.parse_args()
    candidate = (ROOT / args.candidate).resolve() if not args.candidate.is_absolute() else args.candidate.resolve()
    if candidate.parent != BASE.resolve():
        raise ValueError(f"candidate must be an immediate child of {BASE}: {candidate}")
    source = candidate / "rig/ocelot.skinmesh"
    texture = candidate / "surface/ocelot.png"
    output = candidate / "evidence/limb-pose-probe"
    for path in (source, texture, IO_SOURCE):
        if not path.is_file():
            raise FileNotFoundError(path)
    io = load_module("v105_io_limb_pose_probe", IO_SOURCE)
    bones, names, records, triangles = io.reader.read_mesh(source)
    if not set(ROTATIONS_DEGREES).issubset(names):
        raise ValueError("pose references missing leg bones")
    matrices = []
    for name, parent, pivot in bones:
        angle = math.radians(ROTATIONS_DEGREES.get(name, 0.0))
        local = _bone_matrix(pivot, (angle, 0.0, 0.0))
        matrices.append(local if parent < 0 else _mat_mul(matrices[parent], local))
    posed = []
    moved_by_owner = {}
    for record in records:
        row = list(record)
        original = tuple(float(value) for value in row[:3])
        transformed = [0.0, 0.0, 0.0]
        for index, weight in zip(row[5:9], row[9:13]):
            if weight <= 0.0:
                continue
            member = _transform(matrices[int(index)], original)
            for axis in range(3):
                transformed[axis] += float(weight) * member[axis]
        delta = math.dist(original, transformed)
        owner = names[int(row[5])]
        if delta > 1e-6:
            item = moved_by_owner.setdefault(owner, {"records": 0, "maximum_displacement": 0.0})
            item["records"] += 1
            item["maximum_displacement"] = max(item["maximum_displacement"], delta)
        row[:3] = transformed
        posed.append(row)
    if any(not owner.startswith(("front_", "hind_")) for owner in moved_by_owner):
        raise ValueError(f"pose moved non-leg owners: {moved_by_owner}")
    if not all(name in moved_by_owner for name in ROTATIONS_DEGREES):
        raise ValueError("one or more animated owners did not move")
    output_mesh = output / "rig/ocelot.skinmesh"
    output_mesh.parent.mkdir(parents=True, exist_ok=True)
    (output / "surface").mkdir(parents=True, exist_ok=True)
    io.writer.OCELOT_BONES = [(name, None if parent < 0 else bones[parent][0], pivot) for name, parent, pivot in bones]
    io.writer.write_mesh(output_mesh, posed, triangles)
    shutil.copy2(texture, output / "surface/ocelot.png")
    check_bones, check_names, check_records, check_triangles = io.reader.read_mesh(output_mesh)
    if check_bones != bones or check_names != names or len(check_records) != len(records) or check_triangles != triangles:
        raise ValueError("baked pose round-trip broke the format")
    report = {
        "source_mesh": str(source.relative_to(ROOT)).replace('\\', '/'),
        "source_sha256": sha256(source),
        "baked_mesh": str(output_mesh.relative_to(ROOT)).replace('\\', '/'),
        "baked_sha256": sha256(output_mesh),
        "rotation_axis": "local X", "degrees": ROTATIONS_DEGREES,
        "method": "hierarchical transforms, all four stored weights, neutral data baked into separate probe mesh",
        "moved_by_owner": moved_by_owner, "non_leg_owners_moved": False,
        "real_client_verified": False, "animation_clip_verified": False,
        "form_approved": False, "runtime_changed": False,
    }
    (candidate / "evidence/limb-pose-probe.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"moved_owners": moved_by_owner, "runtime_changed": False}))


if __name__ == "__main__":
    main()
