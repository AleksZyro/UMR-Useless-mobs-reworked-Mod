"""Merge two reviewed local ocelot part studies into an isolated native source.

This is deliberately a small, deterministic authoring operation.  It never
reads a GLB and never calls a generator: one reviewed construction supplies
the body silhouette while a second reviewed construction supplies only named
facial detail parts.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path


FACIAL_DETAIL_PARTS = {
    "eye_near", "sclera_near", "iris_near", "pupil_near", "eye_glint_near",
    "eye_far", "sclera_far", "iris_far", "pupil_far", "eye_glint_far",
    "cheek_near", "cheek_far", "nose", "philtrum", "mouth_line",
    "ear_inner_near", "ear_inner_far",
}


def merge(base_path: Path, detail_path: Path, output_path: Path,
          replace_names: set[str] | None = None) -> None:
    base = json.loads(base_path.read_text(encoding="utf-8"))
    detail = json.loads(detail_path.read_text(encoding="utf-8"))
    if not isinstance(base, list) or not isinstance(detail, list):
        raise ValueError("both sources must be a JSON list of native parts")
    base_by_name = {str(part["name"]): part for part in base}
    detail_by_name = {str(part["name"]): part for part in detail}
    replace_names = replace_names or FACIAL_DETAIL_PARTS
    missing = sorted(replace_names - detail_by_name.keys())
    if missing:
        raise ValueError(f"detail source is missing mapped parts: {missing}")
    missing_base = sorted({str(part["name"]) for part in base} - detail_by_name.keys())
    # The base construction must be complete enough for the native converter;
    # parts not explicitly selected below remain untouched from that base.
    if missing_base:
        raise ValueError(f"detail source cannot be compared: {missing_base}")
    merged = [detail_by_name[name] if name in replace_names else part
              for name, part in ((str(item["name"]), item) for item in base)]
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(merged, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--detail", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument(
        "--replace",
        help="comma-separated part names to take from --detail (default: facial details)",
    )
    args = parser.parse_args()
    replace_names = (set(filter(None, args.replace.split(",")))
                     if args.replace else None)
    merge(args.base, args.detail, args.output, replace_names)
    print("NATIVE_REFERENCE_PARTS_MERGED", args.output)


if __name__ == "__main__":
    main()
