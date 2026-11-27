"""Measure v199 rest-space torso rings and four proximal leg rings.

These are geometric bounds, not a calibrated camera or a proof of interior
containment. They locate where an authored bridge/weight field must be built.
"""

from __future__ import annotations

import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.umr_studio.audit_umskin1_independence import _read  # noqa: E402

SOURCE = ROOT / "Modelle/Exports/umr-studio/ocelot/native-v199-sectioned-limb-profile-20261004/rig/ocelot.skinmesh"
OUTPUT = ROOT / "Modelle/Exports/umr-studio/ocelot/native-v199-sectioned-limb-profile-20261004/evidence/root-section-ledger.json"
TORSO = {"pelvis", "spine_mid", "chest"}
UPPER = ("front_upper_left", "front_upper_right", "hind_thigh_left", "hind_thigh_right")


def bounds(values: list[tuple[float, float, float]]) -> dict:
    return {axis: [round(min(row[index] for row in values), 4), round(max(row[index] for row in values), 4)] for index, axis in enumerate("xyz")}


def body_at(rings: list[dict], z: float) -> dict:
    for left, right in zip(rings, rings[1:]):
        if left["z"] <= z <= right["z"]:
            factor = (z - left["z"]) / (right["z"] - left["z"])
            return {
                "z": z,
                "roof_y_linear": round(left["bounds"]["y"][0] + factor * (right["bounds"]["y"][0] - left["bounds"]["y"][0]), 4),
                "left_x_linear": round(left["bounds"]["x"][0] + factor * (right["bounds"]["x"][0] - left["bounds"]["x"][0]), 4),
                "right_x_linear": round(left["bounds"]["x"][1] + factor * (right["bounds"]["x"][1] - left["bounds"]["x"][1]), 4),
                "method": "linear interpolation of ring extrema; not a surface hit test",
            }
    raise ValueError(f"root longitudinal value outside torso: {z}")


def main() -> None:
    bones, vertices, _ = _read(SOURCE)
    names = [bone["name"] for bone in bones]
    points = defaultdict(set)
    for vertex in vertices:
        owner = names[vertex["bone_indices"][0]]
        if owner in TORSO or owner in UPPER:
            points[owner].add(tuple(round(value, 4) for value in vertex["position"]))
    torso_by_z = defaultdict(set)
    for owner in TORSO:
        for point in points[owner]:
            torso_by_z[round(point[2], 2)].add(point)
    rings = [{"z": z, "vertices": len(rows), "bounds": bounds(list(rows))} for z, rows in sorted(torso_by_z.items())]
    limbs = {}
    for name in UPPER:
        by_y = defaultdict(set)
        for point in points[name]:
            by_y[round(point[1], 2)].add(point)
        sections = [{"y": y, "vertices": len(rows), "bounds": bounds(list(rows))} for y, rows in sorted(by_y.items())]
        top = sections[0]
        z_mid = sum(top["bounds"]["z"]) / 2
        roof = body_at(rings, z_mid)
        limbs[name] = {
            "pivot_xyz": [round(value, 4) for value in bones[names.index(name)]["pivot"]],
            "sections": sections,
            "top_ring_to_torso": {
                "top_ring_y": top["y"], "longitudinal_midpoint": z_mid,
                "body_envelope_at_midpoint": roof,
                "apex_above_body_roof_model_units": round(roof["roof_y_linear"] - top["y"], 4),
                "ring_x_inside_interpolated_body_extrema": top["bounds"]["x"][0] >= roof["left_x_linear"] and top["bounds"]["x"][1] <= roof["right_x_linear"],
            },
        }
    result = {
        "source": str(SOURCE.relative_to(ROOT)).replace('\\', '/'),
        "source_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        "coordinates": "UMSKIN1 X=lateral, Y=down, Z=back; rest space",
        "torso_rings": rings, "upper_leg_sections": limbs,
        "limits": ["Ring-extrema interpolation is not a surface intersection or calibrated image measurement.", "Animation and 3D weight behaviour must be tested separately."],
        "form_approved": False, "runtime_changed": False,
    }
    OUTPUT.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({name: data["top_ring_to_torso"] for name, data in limbs.items()}))


if __name__ == "__main__":
    main()
