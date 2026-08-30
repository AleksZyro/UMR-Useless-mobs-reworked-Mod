from __future__ import annotations

import argparse
from pathlib import Path
import sys
from typing import Mapping

from PIL import Image, ImageStat

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from tools.armor_graphics.prepare_tripo_multiview import _remove_connected_background


OCELOT_BOXES = {
    "front": (60, 90, 315, 570),
    "left": (380, 90, 1245, 570),
    "back": (60, 600, 315, 1120),
    "right": (335, 635, 1245, 1095),
}


def prepare_explicit_views(
    source: Path,
    output_dir: Path,
    boxes: Mapping[str, tuple[int, int, int, int]],
    *,
    canvas_size: int = 1024,
    padding: int = 48,
) -> dict[str, Path]:
    """Extract unevenly arranged views while preserving one shared subject scale."""
    if canvas_size <= padding * 2:
        raise ValueError("canvas must be larger than twice the padding")

    with Image.open(source) as opened:
        sheet = opened.convert("RGBA")

    subjects: dict[str, Image.Image] = {}
    for name, box in boxes.items():
        left, top, right, bottom = box
        if left < 0 or top < 0 or right > sheet.width or bottom > sheet.height or right <= left or bottom <= top:
            raise ValueError(f"invalid crop for {name}: {box}")
        isolated = _remove_connected_background(sheet.crop(box))
        alpha_box = isolated.getchannel("A").getbbox()
        if alpha_box is None:
            raise ValueError(f"view {name} contains no visible subject")
        subjects[name] = isolated.crop(alpha_box)

    return _write_normalized_subjects(
        subjects,
        output_dir,
        canvas_size=canvas_size,
        padding=padding,
    )


def _write_normalized_subjects(
    subjects: Mapping[str, Image.Image],
    output_dir: Path,
    *,
    canvas_size: int,
    padding: int,
) -> dict[str, Path]:
    if not subjects:
        raise ValueError("at least one visible subject is required")
    usable = canvas_size - padding * 2
    scale = min(
        usable / max(subject.width for subject in subjects.values()),
        usable / max(subject.height for subject in subjects.values()),
    )
    output_dir.mkdir(parents=True, exist_ok=True)
    outputs: dict[str, Path] = {}
    for name, subject in subjects.items():
        size = (max(1, round(subject.width * scale)), max(1, round(subject.height * scale)))
        resized = subject.resize(size, Image.Resampling.LANCZOS)
        canvas = Image.new("RGBA", (canvas_size, canvas_size), (0, 0, 0, 0))
        canvas.alpha_composite(resized, ((canvas_size - resized.width) // 2, (canvas_size - resized.height) // 2))
        target = output_dir / f"{name}.png"
        canvas.save(target, format="PNG", optimize=True)
        outputs[name] = target
    return outputs


def normalize_individual_views(
    inputs: Mapping[str, Path],
    output_dir: Path,
    *,
    canvas_size: int = 1024,
    padding: int = 48,
) -> dict[str, Path]:
    """Remove each view background and place all subjects on one shared scale."""
    if canvas_size <= padding * 2:
        raise ValueError("canvas must be larger than twice the padding")
    subjects: dict[str, Image.Image] = {}
    for name, path in inputs.items():
        with Image.open(path) as opened:
            isolated = _remove_connected_background(opened.convert("RGBA"))
        alpha_box = isolated.getchannel("A").getbbox()
        if alpha_box is None:
            raise ValueError(f"view {name} contains no visible subject")
        subjects[name] = isolated.crop(alpha_box)
    return _write_normalized_subjects(
        subjects,
        output_dir,
        canvas_size=canvas_size,
        padding=padding,
    )


def normalize_studio_views(
    inputs: Mapping[str, Path],
    output_dir: Path,
    *,
    canvas_size: int = 1024,
    padding: int = 24,
    mirror_from: Mapping[str, str] | None = None,
) -> dict[str, Path]:
    """Normalize complete studio renders without attempting destructive masking.

    All source canvases use one scale factor. A damaged opposite-side render can
    be replaced with a mirrored complete view, which is safer than uploading a
    reference with cropped anatomy.
    """
    if not inputs:
        raise ValueError("at least one studio view is required")
    if canvas_size <= padding * 2:
        raise ValueError("canvas must be larger than twice the padding")
    mirror_from = dict(mirror_from or {})
    unknown_sources = set(mirror_from.values()) - set(inputs)
    if unknown_sources:
        raise ValueError(f"unknown mirror sources: {sorted(unknown_sources)}")

    images: dict[str, Image.Image] = {}
    for name, path in inputs.items():
        source_name = mirror_from.get(name, name)
        with Image.open(inputs[source_name]) as opened:
            image = opened.convert("RGBA")
        if name in mirror_from:
            image = image.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        images[name] = image

    usable = canvas_size - padding * 2
    scale = min(
        usable / max(image.width for image in images.values()),
        usable / max(image.height for image in images.values()),
    )
    output_dir.mkdir(parents=True, exist_ok=True)
    outputs: dict[str, Path] = {}
    for name, image in images.items():
        size = (max(1, round(image.width * scale)), max(1, round(image.height * scale)))
        resized = image.resize(size, Image.Resampling.LANCZOS)
        corner_patch = image.crop((0, 0, max(1, min(16, image.width)), max(1, min(16, image.height))))
        mean = tuple(round(value) for value in ImageStat.Stat(corner_patch.convert("RGB")).mean)
        canvas = Image.new("RGBA", (canvas_size, canvas_size), (*mean, 255))
        canvas.alpha_composite(resized, ((canvas_size - resized.width) // 2, (canvas_size - resized.height) // 2))
        target = output_dir / f"{name}.png"
        canvas.save(target, format="PNG", optimize=True)
        outputs[name] = target
    return outputs


def main() -> int:
    parser = argparse.ArgumentParser(description="Prepare the uneven Ocelot 2x2 concept sheet for Tripo Multi-View.")
    parser.add_argument("source", type=Path)
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args()
    outputs = prepare_explicit_views(args.source, args.output_dir, OCELOT_BOXES)
    print("TRIPO_VIEWS_READY " + " ".join(f"{name}={path}" for name, path in outputs.items()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
