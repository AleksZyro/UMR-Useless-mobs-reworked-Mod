"""Build a labelled, read-only form comparison for the UMR review gate.

The tool combines the approved reference with two already-existing candidate
renders. It never edits source images or runtime assets and never decides
``form_approved``. The output is a review aid, not a visual approval signal.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps


DEFAULT_INPUTS = {
    "reference": Path("Modelle/References/ocelot-native-v3/ocelot-anatomy-concept-v1.png"),
    "native_runtime": Path(
        "Modelle/Exports/umr-studio/ocelot/native-v2-e2e-20260920/model/ocelot_v2_contact_sheet.png"
    ),
    "glb_hypothesis": Path(
        "Modelle/Exports/umr-studio/ocelot/model-build-v2-throat-chest-20260920/after-whole.png"
    ),
}


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _tile(path: Path, label: str, width: int, height: int) -> Image.Image:
    with Image.open(path) as source:
        image = source.convert("RGBA")
    canvas = Image.new("RGBA", (width, height), (20, 23, 28, 255))
    body = ImageOps.contain(image, (width - 24, height - 64), method=Image.Resampling.LANCZOS)
    canvas.alpha_composite(body, ((width - body.width) // 2, 46 + (height - 64 - body.height) // 2))
    draw = ImageDraw.Draw(canvas)
    draw.rectangle((0, 0, width, 40), fill=(8, 10, 13, 255))
    draw.text((14, 12), label, fill=(245, 245, 245, 255))
    return canvas.convert("RGB")


def build_comparison(
    root: Path,
    output: Path,
    *,
    inputs: dict[str, Path] | None = None,
    labels: dict[str, str] | None = None,
    comparison: str = "reference-vs-native-runtime-vs-glb-hypothesis",
) -> dict:
    root = root.resolve()
    output = output.resolve()
    inputs = inputs or DEFAULT_INPUTS
    labels = labels or {
        "reference": "REFERENZ – unverändert",
        "native_runtime": "NATIVE RUNTIME-FORM – technisch integriert",
        "glb_hypothesis": "GLB-HYPOTHESE – Formprüfung, nicht Runtime",
    }
    records = []
    for label, relative in inputs.items():
        relative = Path(relative)
        path = (root / relative).resolve()
        path.relative_to(root)
        if not path.is_file():
            raise FileNotFoundError(path)
        with Image.open(path) as image:
            dimensions = {"width": image.width, "height": image.height}
        records.append({
            "id": label,
            "path": relative.as_posix(),
            "sha256": _sha256(path),
            "dimensions": dimensions,
        })

    tile_width, tile_height = 720, 500
    sheet = Image.new("RGB", (tile_width * 3, tile_height), (20, 23, 28))
    for index, record in enumerate(records):
        tile = _tile(root / record["path"], labels.get(record["id"], record["id"]), tile_width, tile_height)
        sheet.paste(tile, (index * tile_width, 0))

    output.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(output, format="PNG", optimize=True)
    metadata = {
        "schema": 1,
        "form_approved": False,
            "comparison": comparison,
        "sources": records,
        "output": output.relative_to(root).as_posix(),
        "notes": [
            "Sources are read-only inputs; no reference or runtime file is copied or modified.",
            "The sheet is evidence for a human form decision and is not an approval signal.",
        ],
    }
    metadata_path = output.with_suffix(".json")
    metadata_path.write_text(json.dumps(metadata, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return metadata


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--reference", type=Path, default=DEFAULT_INPUTS["reference"])
    parser.add_argument("--native-runtime", type=Path, default=DEFAULT_INPUTS["native_runtime"])
    parser.add_argument("--third-input", type=Path, default=DEFAULT_INPUTS["glb_hypothesis"])
    parser.add_argument("--native-id", default="native_runtime")
    parser.add_argument("--third-id", default="glb_hypothesis")
    parser.add_argument("--native-label", default="NATIVE RUNTIME-FORM – technisch integriert")
    parser.add_argument("--third-label", default="GLB-HYPOTHESE – Formprüfung, nicht Runtime")
    parser.add_argument("--comparison", default="reference-vs-native-runtime-vs-glb-hypothesis")
    args = parser.parse_args()
    metadata = build_comparison(
        args.root,
        args.output,
        inputs={
            "reference": args.reference,
            args.native_id: args.native_runtime,
            args.third_id: args.third_input,
        },
        labels={
            "reference": "REFERENZ – unverändert",
            args.native_id: args.native_label,
            args.third_id: args.third_label,
        },
        comparison=args.comparison,
    )
    print(json.dumps(metadata, ensure_ascii=False))


if __name__ == "__main__":
    main()
