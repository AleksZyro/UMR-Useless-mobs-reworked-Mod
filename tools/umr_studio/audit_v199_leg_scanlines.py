"""Lock side-reference foreground intervals for a direct v199 contour bridge.

The windows can include adjacent body/tail pixels and are not a semantic
segmentation. They constrain visible exterior edges only, not hidden depth.
"""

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
MODEL = BASE / "native-v199-sectioned-limb-profile-20261004/model/umskin1-sixview-clay/left.png"
OUTPUT = BASE / "native-v199-sectioned-limb-profile-20261004/evidence/side-leg-scanline-ledger.json"
WINDOWS = {"hind": (250, 375), "front": (475, 610), "body": (250, 700)}
REGION_ROWS = {
    "hind": (175, 190, 205, 220, 235, 250, 265, 275),
    "front": (175, 190, 205, 220, 235, 250, 265, 275),
    "body": (85, 100, 115, 130, 145, 160),
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def intervals(image: Image.Image, y: int, xmin: int, xmax: int) -> list[list[int]]:
    spans = []
    left = None
    for x in range(xmin, xmax + 1):
        filled = x < xmax and image.getpixel((x, y)) > 128
        if filled and left is None:
            left = x
        elif not filled and left is not None:
            if x - left >= 3:
                spans.append([left, x - 1])
            left = None
    return spans


def main() -> None:
    ref = Image.open(baseline.REFERENCE).convert("L")
    rgba = Image.open(MODEL).convert("RGBA")
    reg = baseline.REGISTRATION
    scale = (reg["reference_head_max_x"] - reg["reference_tail_min_x"]) / (reg["v197_render_head_max_x"] - reg["v197_render_tail_min_x"])
    dx = reg["reference_tail_min_x"] - scale * reg["v197_render_tail_min_x"]
    dy = reg["reference_ground_y"] - scale * reg["v197_render_ground_y"]
    inverse = (1 / scale, 0, -dx / scale, 0, 1 / scale, -dy / scale)
    model = rgba.getchannel("A").transform(ref.size, Image.Transform.AFFINE, inverse, resample=Image.Resampling.NEAREST)
    rows = {}
    for region, (xmin, xmax) in WINDOWS.items():
        items = []
        for y in REGION_ROWS[region]:
            target = intervals(ref, y, xmin, xmax)
            actual = intervals(model, y, xmin, xmax)
            target_longest = max(target, key=lambda pair: pair[1] - pair[0], default=None)
            actual_longest = max(actual, key=lambda pair: pair[1] - pair[0], default=None)
            items.append({
                "sheet_crop_y": y, "window_x": [xmin, xmax],
                "reference_intervals": target, "v199_intervals": actual,
                "reference_longest": target_longest, "v199_longest": actual_longest,
                "edge_delta_v199_minus_reference": [actual_longest[0] - target_longest[0], actual_longest[1] - target_longest[1]] if target_longest and actual_longest else None,
            })
        rows[region] = items
    report = {
        "reference_mask_sha256": sha256(baseline.REFERENCE),
        "model_render_sha256": sha256(MODEL),
        "registration": {"scale": scale, "dx": dx, "dy": dy, "locked": True},
        "sheet_crop": [375, 535, 710, 330], "windows": WINDOWS, "rows": rows,
        "limitations": ["Unsegmented foreground intervals; a body or tail may share a window with a leg.", "Reference camera and pose are provisional; side edges do not determine hidden 3D depth."],
        "form_approved": False, "runtime_changed": False,
    }
    OUTPUT.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({region: [(item["sheet_crop_y"], item["edge_delta_v199_minus_reference"]) for item in items] for region, items in rows.items()}))


if __name__ == "__main__":
    main()
