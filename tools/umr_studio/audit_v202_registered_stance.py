"""Evaluate an isolated native candidate against the locked v199 side registration."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.umr_studio import audit_ocelot_limb_silhouette_ab as baseline  # noqa: E402
from tools.umr_studio import audit_v199_leg_scanlines as scanline  # noqa: E402

BASE = ROOT / "Modelle/Exports/umr-studio/ocelot"
DEFAULT_CANDIDATE = BASE / "native-v202-registered-leg-stance-20261005"
BASELINE_IMAGE = BASE / "native-v199-sectioned-limb-profile-20261004/model/umskin1-sixview-clay/left.png"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", type=Path, default=DEFAULT_CANDIDATE)
    args = parser.parse_args()
    candidate = (ROOT / args.candidate).resolve() if not args.candidate.is_absolute() else args.candidate.resolve()
    if candidate.parent != BASE.resolve():
        raise ValueError(f"candidate must be directly under {BASE}")
    match = re.match(r"native-(v\d+)-", candidate.name)
    if not match:
        raise ValueError(f"native candidate version missing: {candidate}")
    current_key = match.group(1)
    images = {"v199": BASELINE_IMAGE, current_key: candidate / "model/umskin1-sixview-clay/left.png"}
    output = candidate / "evidence/locked-side-audit.json"
    reference = Image.open(baseline.REFERENCE).convert("L")
    reg = baseline.REGISTRATION
    scale = (reg["reference_head_max_x"] - reg["reference_tail_min_x"]) / (reg["v197_render_head_max_x"] - reg["v197_render_tail_min_x"])
    dx = reg["reference_tail_min_x"] - scale * reg["v197_render_tail_min_x"]
    dy = reg["reference_ground_y"] - scale * reg["v197_render_ground_y"]
    inverse = (1 / scale, 0, -dx / scale, 0, 1 / scale, -dy / scale)
    scores = {}
    rows = {}
    for name, path in images.items():
        rgba = Image.open(path).convert("RGBA")
        if rgba.size != (960, 640):
            raise ValueError("locked side-render dimensions changed")
        mask = rgba.getchannel("A").transform(reference.size, Image.Transform.AFFINE, inverse, resample=Image.Resampling.NEAREST)
        scores[name] = {
            "path": str(path.relative_to(ROOT)).replace('\\', '/'), "sha256": sha256(path),
            "regions": {region: baseline.score(reference, mask, box) for region, box in baseline.REGIONS.items()},
        }
        rows[name] = {}
        for region in ("front", "hind"):
            xmin, xmax = scanline.WINDOWS[region]
            edge_deltas = []
            for y in scanline.REGION_ROWS[region]:
                target = max(scanline.intervals(reference, y, xmin, xmax), key=lambda pair: pair[1] - pair[0], default=None)
                actual = max(scanline.intervals(mask, y, xmin, xmax), key=lambda pair: pair[1] - pair[0], default=None)
                edge_deltas.append({"y": y, "delta_left": actual[0] - target[0] if target and actual else None, "delta_right": actual[1] - target[1] if target and actual else None})
            rows[name][region] = edge_deltas
    report = {
        "reference_mask_sha256": sha256(baseline.REFERENCE),
        "locked_registration": {"scale": scale, "dx": dx, "dy": dy, "unchanged_from_v197_v199": True},
        "scores": scores, "scanlines": rows,
        f"iou_delta_{current_key}_minus_v199": {region: round(scores[current_key]["regions"][region]["iou"] - scores["v199"]["regions"][region]["iou"], 6) for region in baseline.REGIONS},
        "limits": "2D registered visible-side hypothesis only; no calibrated camera or pose, hidden depth, rig or client approval",
        "form_approved": False, "runtime_changed": False,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"candidate": candidate.name, "iou_delta": report[f"iou_delta_{current_key}_minus_v199"], "edge_deltas": rows[current_key]}))


if __name__ == "__main__":
    main()
