"""Styleguide gate for a UMR GeckoLib model (geo.json) and its texture.

Checks the binding rules from docs/UMR_BLOCKBENCH_NEUAUFBAU_PLAN.md:

* rig first: bones * 2 >= cubes (guideline, reported as warning)
* no cube dimension between 0 and 1 px (0 = deliberate plane is allowed)
* bone names snake_case; every ``_left`` bone has a ``_right`` partner
* texture power of two, 64-256 px (bosses up to 512)
* luminance spread p5-p95 >= 130 on opaque pixels (>= 100 when a _glowmask carries the accents)

Usage: python tools/blockbench/asset_gate.py MODEL.geo.json [--texture PNG] [--boss] [--json]
Exit code 0 = pass, 1 = at least one rule failed.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

MIN_CONTRAST = 130
MIN_CONTRAST_WITH_GLOW = 100
NAME = re.compile(r"^[a-z][a-z0-9_]*$")


def check_geometry(geo: dict) -> tuple[dict, list[str]]:
    desc = geo["minecraft:geometry"][0]
    bones = desc.get("bones", [])
    cubes = [(b["name"], c) for b in bones for c in b.get("cubes", [])]
    problems: list[str] = []
    warnings: list[str] = []
    if len(bones) * 2 < len(cubes):
        warnings.append(f"rig: {len(bones)} bones for {len(cubes)} cubes (guideline bones*2 >= cubes)")
    tiny = [f"{name}{c['size']}" for name, c in cubes if any(0 < abs(v) < 1 for v in c["size"])]
    if tiny:
        problems.append(f"subpixel: {len(tiny)} cubes with a side between 0 and 1 px, e.g. {tiny[:3]}")
    names = {b["name"] for b in bones}
    bad = sorted(n for n in names if not NAME.match(n))
    if bad:
        problems.append(f"names: not snake_case: {bad[:5]}")
    unpaired = sorted(n for n in names if "_left" in n and n.replace("_left", "_right") not in names)
    if unpaired:
        problems.append(f"names: _left without _right partner: {unpaired[:5]}")
    stats = {
        "bones": len(bones),
        "cubes": len(cubes),
        "texture_size": [desc["description"].get("texture_width"), desc["description"].get("texture_height")],
        "warnings": warnings,
    }
    return stats, problems


def check_texture(path: Path, boss: bool, max_size: int | None = None, min_contrast: float | None = None) -> tuple[dict, list[str]]:
    from PIL import Image

    problems: list[str] = []
    im = Image.open(path).convert("RGBA")
    w, h = im.size
    limit = max_size or (512 if boss else 256)
    for side in (w, h):
        if side & (side - 1) or not 16 <= side <= limit:
            problems.append(f"texture: {w}x{h} must be powers of two up to {limit} px")
            break
    if max(w, h) < 64:
        problems.append(f"texture: {w}x{h} is below the 64 px minimum")
    lum = sorted(
        0.2126 * r + 0.7152 * g + 0.0722 * b for r, g, b, a in (im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata()) if a > 20
    )
    contrast = None
    # Styleguide: dark creatures may carry their accents in an emissive _glowmask.
    has_glow = path.with_name(path.stem + "_glowmask.png").exists()
    minimum = min_contrast if min_contrast is not None else (MIN_CONTRAST_WITH_GLOW if has_glow else MIN_CONTRAST)
    if len(lum) >= 8:
        contrast = round(lum[int(len(lum) * 0.95)] - lum[int(len(lum) * 0.05)], 1)
        if contrast < minimum:
            problems.append(f"contrast: p5-p95 = {contrast} < {minimum} (muddy; push values or use a _glowmask)")
    else:
        problems.append("texture: fewer than 8 opaque pixels")
    return {"texture": [w, h], "contrast": contrast}, problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("model", type=Path)
    parser.add_argument("--texture", type=Path)
    parser.add_argument("--boss", action="store_true", help="allow textures up to 512 px")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--max-size", type=int, help="HD per-face textures: allow up to this size")
    parser.add_argument("--min-contrast", type=float,
                        help="documented exception for naturally low-contrast creatures (white bear, snow)")
    args = parser.parse_args(argv)

    stats, problems = check_geometry(json.loads(args.model.read_text(encoding="utf-8")))
    if args.texture:
        tex_stats, tex_problems = check_texture(args.texture, args.boss, args.max_size, args.min_contrast)
        stats.update(tex_stats)
        problems += tex_problems
    result = {"model": str(args.model), "pass": not problems, **stats, "problems": problems}
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(("PASS " if result["pass"] else "FAIL ") + args.model.name + " " +
              " ".join(f"{k}={v}" for k, v in stats.items() if k != "warnings"))
        for p in problems:
            print("  - " + p)
        for w in stats["warnings"]:
            print("  ! " + w)
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
