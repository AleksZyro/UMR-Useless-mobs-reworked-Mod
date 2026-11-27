"""Locked provisional side-mask A/B for native v197/v198/v199.

Registration uses the unchanged tail/head extrema and ground row of v197,
then applies the same similarity transform to all three renders. It does not
claim a calibrated camera, pose match, 3D reconstruction, or form approval.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw


ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "Modelle/Exports/umr-studio/ocelot"
REFERENCE = BASE / "reference-registration-20261004/evidence/reference-mask-right-threshold35.png"
OUTPUT = BASE / "native-v199-sectioned-limb-profile-20261004/evidence/locked-side-mask-ab.json"
CANDIDATES = {
    "v197_old_authored_limbs": "native-v197-weighted-torso-seams-20261004",
    "v198_traced_contour": "native-v198-traced-limb-profile-20261004",
    "v199_section_loft": "native-v199-sectioned-limb-profile-20261004",
}
REGISTRATION = {
    "reference_tail_min_x": 33,
    "reference_head_max_x": 688,
    "reference_ground_y": 279,
    "v197_render_tail_min_x": 95,
    "v197_render_head_max_x": 865,
    "v197_render_ground_y": 466,
}
REGIONS = {
    "whole": (0, 0, 710, 330),
    "hind_leg": (235, 60, 375, 290),
    "front_leg": (465, 45, 605, 290),
    "lower_body_and_legs": (200, 135, 620, 290),
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def score(reference: Image.Image, candidate: Image.Image, box: tuple[int, int, int, int]) -> dict:
    ref = reference.crop(box).point(lambda value: 255 if value > 128 else 0)
    pred = candidate.crop(box).point(lambda value: 255 if value > 128 else 0)
    intersection = ImageChops.multiply(ref, pred)
    union = ImageChops.lighter(ref, pred)
    overlap = intersection.histogram()[255]
    union_count = union.histogram()[255]
    ref_count = ref.histogram()[255]
    pred_count = pred.histogram()[255]
    return {
        "iou": round(overlap / union_count, 6) if union_count else None,
        "reference_pixels": ref_count,
        "candidate_pixels": pred_count,
        "intersection_pixels": overlap,
        "union_pixels": union_count,
        "false_positive_pixels": pred_count - overlap,
        "false_negative_pixels": ref_count - overlap,
    }


def main() -> None:
    reference = Image.open(REFERENCE).convert("L")
    if reference.size != (710, 330):
        raise ValueError("reference mask bounds changed")
    reg = REGISTRATION
    scale = (reg["reference_head_max_x"] - reg["reference_tail_min_x"]) / (reg["v197_render_head_max_x"] - reg["v197_render_tail_min_x"])
    dx = reg["reference_tail_min_x"] - scale * reg["v197_render_tail_min_x"]
    dy = reg["reference_ground_y"] - scale * reg["v197_render_ground_y"]
    inverse = (1 / scale, 0, -dx / scale, 0, 1 / scale, -dy / scale)
    candidates = {}
    overlay = Image.new("RGB", (710 * len(CANDIDATES), 360), (20, 20, 20))
    for label, candidate in CANDIDATES.items():
        path = BASE / candidate / "model/umskin1-sixview-clay/left.png"
        rgba = Image.open(path).convert("RGBA")
        if rgba.size != (960, 640):
            raise ValueError(f"unexpected render dimensions: {path}")
        model_mask = rgba.getchannel("A").transform(reference.size, Image.Transform.AFFINE, inverse, resample=Image.Resampling.NEAREST)
        candidates[label] = {
            "path": str(path.relative_to(ROOT)).replace('\\', '/'),
            "sha256": sha256(path),
            "regions": {name: score(reference, model_mask, box) for name, box in REGIONS.items()},
        }
        ref_binary = reference.point(lambda value: 255 if value > 128 else 0)
        pred_binary = model_mask.point(lambda value: 255 if value > 128 else 0)
        tile = Image.new("RGB", reference.size, (20, 20, 20))
        tile.paste((42, 143, 209), (0, 0, *reference.size), pred_binary)
        tile.paste((225, 76, 64), (0, 0, *reference.size), ref_binary)
        tile.paste((242, 242, 242), (0, 0, *reference.size), ImageChops.multiply(ref_binary, pred_binary))
        x = list(CANDIDATES).index(label) * 710
        overlay.paste(tile, (x, 30))
        ImageDraw.Draw(overlay).text((x + 8, 8), label, fill=(255, 255, 255))
    report = {
        "method": "same v197 tail/head/ground locked similarity transform for all variants",
        "reference": str(REFERENCE.relative_to(ROOT)).replace('\\', '/'),
        "reference_sha256": sha256(REFERENCE),
        "registration_landmarks": reg,
        "scale": scale, "dx": dx, "dy": dy,
        "camera_calibrated": False, "reference_pose_consistent": False,
        "regions": REGIONS, "candidates": candidates,
        "interpretation_limit": "2D visible-side silhouette only; hidden depth, UV, animation and client unchanged/unchecked",
        "form_approved": False, "runtime_changed": False,
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    overlay.save(OUTPUT.with_suffix(".png"), format="PNG", optimize=True)
    print(json.dumps({name: {region: data["regions"][region]["iou"] for region in REGIONS} for name, data in candidates.items()}))


if __name__ == "__main__":
    main()
