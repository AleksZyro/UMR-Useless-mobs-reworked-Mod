"""Read-only, per-face GeoModel UV material diagnostics (not visual approval)."""

import argparse
import itertools
import json
import math
from pathlib import Path

from PIL import Image


def inspect(geometry, image):
    """Count texels touched by UV rectangles, not GPU fragments or mip samples.

    Colour thresholds are descriptive heuristics, never material truth.
    Shared regions can be intentional. No automatic repair is performed.
    """
    description = geometry["description"]
    size = (description["texture_width"], description["texture_height"])
    if image.size != size:
        raise ValueError(f"Texture dimensions {image.size} != declared {size}")
    pixels = image.convert("RGBA")
    regions = {}
    for bone in geometry["bones"]:
        name = bone["name"]
        if name in regions:
            raise ValueError(f"Duplicate bone: {name}")
        covered = set()
        for cube in bone.get("cubes", ()):
            faces = cube.get("uv")
            if not isinstance(faces, dict):
                raise ValueError(f"{name}: only explicit per-face UVs are supported")
            for face, mapping in faces.items():
                start, span = mapping["uv"], mapping["uv_size"]
                if len(start) != 2 or len(span) != 2:
                    raise ValueError(f"{name}.{face}: invalid UV dimensions")
                end = [start[i] + span[i] for i in range(2)]
                if not all(math.isfinite(v) and 0 <= v <= size[i]
                           for point in (start, end) for i, v in enumerate(point)):
                    raise ValueError(f"{name}.{face}: nonfinite or out-of-bounds UV")
                if 0 in span:
                    continue
                ranges = [range(math.floor(min(start[i], end[i])),
                                math.ceil(max(start[i], end[i]))) for i in range(2)]
                covered.update(itertools.product(*ranges))
        regions[name] = covered
    profiles = {}
    for name, region in regions.items():
        if not region:
            continue
        colours = [pixels.getpixel(point) for point in sorted(region)]
        visible = [p for p in colours if p[3] > 0]
        profiles[name] = {
            "sampled_pixels": len(region),
            "transparent_pixels": len(colours) - len(visible),
            "blue_dominant_pixels": sum(b > r and b > g for r, g, b, _ in visible),
            "gold_like_pixels": sum(r >= 120 and g >= 70 and r > g > b
                                    for r, g, b, _ in visible),
        }
    shared = []
    for first, second in itertools.combinations(sorted(regions), 2):
        count = len(regions[first] & regions[second])
        if count:
            shared.append({"bones": [first, second], "count": count})
    return {"atlas_size": list(size), "bones": profiles, "shared_pixels": shared,
            "sampling": "texels intersecting UV rectangles; no filtering/mip simulation",
            "colour_classification": "heuristic only", "visual_approval": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("geometry", type=Path)
    parser.add_argument("texture", type=Path)
    args = parser.parse_args()
    geometries = json.loads(args.geometry.read_text(encoding="utf-8"))["minecraft:geometry"]
    if len(geometries) != 1:
        parser.error("Expected exactly one geometry; nothing was silently skipped")
    with Image.open(args.texture) as image:
        print(json.dumps(inspect(geometries[0], image), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
