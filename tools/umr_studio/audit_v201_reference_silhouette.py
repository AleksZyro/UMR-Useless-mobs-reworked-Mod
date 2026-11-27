"""Score the local-relax probe with exactly v199's locked side registration."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.umr_studio import audit_ocelot_limb_silhouette_ab as baseline  # noqa: E402

BASE = ROOT / "Modelle/Exports/umr-studio/ocelot"
OUTPUT = BASE / "native-v201-local-root-relax-probe-20261004/evidence/v201-locked-side-score.json"
IMAGES = {
    "v199_sectioned_baseline": BASE / "native-v199-sectioned-limb-profile-20261004/model/umskin1-sixview-clay/left.png",
    "v201_local_relax": BASE / "native-v201-local-root-relax-probe-20261004/evidence/v201-left-silhouette.png",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    reference = Image.open(baseline.REFERENCE).convert("L")
    reg = baseline.REGISTRATION
    scale = (reg["reference_head_max_x"] - reg["reference_tail_min_x"]) / (reg["v197_render_head_max_x"] - reg["v197_render_tail_min_x"])
    dx = reg["reference_tail_min_x"] - scale * reg["v197_render_tail_min_x"]
    dy = reg["reference_ground_y"] - scale * reg["v197_render_ground_y"]
    inverse = (1 / scale, 0, -dx / scale, 0, 1 / scale, -dy / scale)
    candidates = {}
    for label, path in IMAGES.items():
        rgba = Image.open(path).convert("RGBA")
        if rgba.size != (960, 640):
            raise ValueError(f"camera dimensions changed: {path}")
        mask = rgba.getchannel("A").transform(reference.size, Image.Transform.AFFINE, inverse, resample=Image.Resampling.NEAREST)
        candidates[label] = {
            "path": str(path.relative_to(ROOT)).replace('\\', '/'), "sha256": sha256(path),
            "regions": {name: baseline.score(reference, mask, box) for name, box in baseline.REGIONS.items()},
        }
    report = {
        "reference_mask_sha256": sha256(baseline.REFERENCE),
        "registration_source": "tools/umr_studio/audit_ocelot_limb_silhouette_ab.py",
        "registration_unchanged": True, "scale": scale, "dx": dx, "dy": dy,
        "camera_calibrated": False, "pose_consistent": False,
        "candidates": candidates,
        "iou_delta_v201_minus_v199": {
            region: round(candidates["v201_local_relax"]["regions"][region]["iou"] - candidates["v199_sectioned_baseline"]["regions"][region]["iou"], 6)
            for region in baseline.REGIONS
        },
        "form_approved": False, "runtime_changed": False,
    }
    OUTPUT.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report["iou_delta_v201_minus_v199"]))


if __name__ == "__main__":
    main()
