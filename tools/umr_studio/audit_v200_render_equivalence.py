"""Compare the locked v199/v200 clay renders without re-fitting camera or light."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from PIL import Image, ImageChops


ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "Modelle/Exports/umr-studio/ocelot"
BEFORE = BASE / "native-v199-sectioned-limb-profile-20261004/model/umskin1-quarter-clay.png"
AFTER = BASE / "native-v200-sectioned-root-union-probe-20261004/evidence/v200-locked-quarter-root-union.png"
OUTPUT = BASE / "native-v200-sectioned-root-union-probe-20261004/evidence/v200-locked-render-difference.json"
REGIONS = {
    "whole": (0, 0, 1280, 800),
    "front_root": (300, 150, 600, 460),
    "hind_root": (580, 225, 900, 560),
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    before = Image.open(BEFORE).convert("RGB")
    after = Image.open(AFTER).convert("RGB")
    if before.size != after.size or before.size != (1280, 800):
        raise ValueError("locked camera image dimensions changed")
    report = {
        "method": "per-pixel maximum absolute RGB-channel difference, locked camera/material/lights",
        "before": {"path": str(BEFORE.relative_to(ROOT)).replace('\\', '/'), "sha256": sha256(BEFORE)},
        "after": {"path": str(AFTER.relative_to(ROOT)).replace('\\', '/'), "sha256": sha256(AFTER)},
        "regions": {}, "same_visible_form_at_8_levels": False,
        "topology_equivalence_not_implied": True,
        "form_approved": False, "runtime_changed": False,
    }
    for name, box in REGIONS.items():
        difference = ImageChops.difference(before.crop(box), after.crop(box))
        pixels = difference.get_flattened_data() if hasattr(difference, "get_flattened_data") else difference.getdata()
        maxima = [max(pixel) for pixel in pixels]
        report["regions"][name] = {
            "box": box, "pixels": len(maxima),
            "maximum_channel_difference": max(maxima),
            "pixels_gt_8": sum(value > 8 for value in maxima),
            "pixels_gt_1": sum(value > 1 for value in maxima),
        }
    report["same_visible_form_at_8_levels"] = all(item["pixels_gt_8"] == 0 for item in report["regions"].values())
    OUTPUT.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({name: item["pixels_gt_8"] for name, item in report["regions"].items()}))


if __name__ == "__main__":
    main()
