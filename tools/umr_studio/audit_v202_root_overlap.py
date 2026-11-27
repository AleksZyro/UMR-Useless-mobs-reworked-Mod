"""Check that v202's moved upper legs still intersect their torso shell."""

from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path

import bpy


ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "Modelle/Exports/umr-studio/ocelot"
SOURCE = BASE / "native-v202-registered-leg-stance-20261005/rig/ocelot.skinmesh"
HELPER = BASE / "v197-exact-root-union-probe-20261004/source/build_v197_exact_root_union_probe.py"
OUTPUT = BASE / "native-v202-registered-leg-stance-20261005/evidence/root-overlap-audit.json"


def main() -> None:
    spec = importlib.util.spec_from_file_location("v197_root_helpers_v202", HELPER)
    if spec is None or spec.loader is None:
        raise RuntimeError(HELPER)
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    helper.SOURCE = SOURCE
    bpy.ops.wm.read_factory_settings(use_empty=True)
    positions, owners, triangles = helper.read_mesh()
    body = helper.object_for("v202 torso", helper.TORSO, positions, owners, triangles)
    baseline = helper.topology(body)
    records = {}
    for name in helper.UPPER:
        leg = helper.object_for(name, {name}, positions, owners, triangles)
        leg_before = helper.topology(leg)
        modifier = body.modifiers.new(f"contact audit {name}", "BOOLEAN")
        modifier.operation = "UNION"
        modifier.solver = "MANIFOLD"
        modifier.object = leg
        bpy.ops.object.select_all(action="DESELECT")
        body.select_set(True)
        bpy.context.view_layer.objects.active = body
        bpy.ops.object.modifier_apply(modifier=modifier.name)
        after = helper.topology(body)
        bpy.data.objects.remove(leg, do_unlink=True)
        records[name] = {
            "input": leg_before, "after_union": after,
            "connected": after["components"] == 1 and after["boundary_edges"] == 0 and after["nonmanifold_edges"] == 0,
            "volume_gain": round(after["signed_volume"] - baseline["signed_volume"], 5),
        }
        baseline = after
    report = {
        "source": str(SOURCE.relative_to(ROOT)).replace('\\', '/'),
        "source_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        "method": "Manifold union solely as rest-contact/intersection audit, not form construction",
        "legs": records,
        "all_four_contact_at_rest": all(item["connected"] and item["volume_gain"] > 0.1 for item in records.values()),
        "pose_contact_verified": False, "uv_or_weights_transferred": False,
        "form_approved": False, "runtime_changed": False,
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({name: {"connected": item["connected"], "volume_gain": item["volume_gain"]} for name, item in records.items()}))


if __name__ == "__main__":
    main()
