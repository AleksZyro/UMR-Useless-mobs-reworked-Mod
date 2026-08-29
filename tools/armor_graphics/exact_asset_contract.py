"""Validate that equipment GLBs contain usable original UVs and texture data."""

from __future__ import annotations

from dataclasses import asdict, dataclass
import argparse
import hashlib
import json
from pathlib import Path
import struct
from typing import Sequence

import numpy as np

from tools.corrupted_silverfish_v5.tripo_voxel import load_glb


GLB_MAGIC = 0x46546C67
JSON_CHUNK = 0x4E4F534A


@dataclass(frozen=True)
class SourceReport:
    sha256: str
    has_positions: bool
    has_normals: bool
    has_texcoord_0: bool
    image_count: int
    texture_width: int
    texture_height: int
    errors: tuple[str, ...]

    @property
    def accepted(self) -> bool:
        return not self.errors

    def to_json(self) -> str:
        payload = asdict(self)
        payload["accepted"] = self.accepted
        return json.dumps(payload, indent=2, sort_keys=True) + "\n"


def _document(payload: bytes, path: Path) -> dict:
    if len(payload) < 20:
        raise ValueError(f"GLB file is too short: {path}")
    magic, version, declared_length = struct.unpack_from("<III", payload, 0)
    if magic != GLB_MAGIC or version != 2 or declared_length != len(payload):
        raise ValueError(f"Invalid GLB 2.0 header: {path}")
    offset = 12
    while offset + 8 <= len(payload):
        chunk_length, chunk_type = struct.unpack_from("<II", payload, offset)
        offset += 8
        end = offset + chunk_length
        if end > len(payload):
            raise ValueError(f"Truncated GLB chunk: {path}")
        if chunk_type == JSON_CHUNK:
            text = payload[offset:end].decode("utf-8").rstrip(" \t\r\n\0")
            return json.loads(text)
        offset = end
    raise ValueError(f"GLB contains no JSON chunk: {path}")


def inspect_glb(path: Path) -> SourceReport:
    path = Path(path)
    payload = path.read_bytes()
    digest = hashlib.sha256(payload).hexdigest()
    try:
        document = _document(payload, path)
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        return SourceReport(digest, False, False, False, 0, 0, 0, (str(exc),))

    primitives = [
        primitive
        for mesh in document.get("meshes", [])
        for primitive in mesh.get("primitives", [])
    ]
    attributes = [primitive.get("attributes", {}) for primitive in primitives]
    has_positions = bool(attributes) and all("POSITION" in item for item in attributes)
    has_normals = bool(attributes) and all("NORMAL" in item for item in attributes)
    has_texcoord_0 = bool(attributes) and all("TEXCOORD_0" in item for item in attributes)
    image_count = len(document.get("images", []))
    errors: list[str] = []
    if not has_positions:
        errors.append("Every mesh primitive requires POSITION")
    if not has_normals:
        errors.append("Every mesh primitive requires NORMAL")
    if not has_texcoord_0:
        errors.append("Every mesh primitive requires TEXCOORD_0")
    if not primitives or any(primitive.get("mode", 4) != 4 or "indices" not in primitive for primitive in primitives):
        errors.append("Every mesh primitive must use indexed triangles")
    if image_count < 1:
        errors.append("An embedded base-colour image is required")

    texture_width = 0
    texture_height = 0
    if has_positions and has_normals and has_texcoord_0 and image_count:
        try:
            mesh = load_glb(path)
            texture_width, texture_height = mesh.base_colour.size
            if not np.isfinite(mesh.positions).all():
                errors.append("Mesh positions must be finite")
            if not np.isfinite(mesh.uvs).all():
                errors.append("Texture UVs must be finite")
            elif float(mesh.uvs.min(initial=0.0)) < 0.0 or float(mesh.uvs.max(initial=1.0)) > 1.0:
                errors.append("Texture UVs must stay within [0, 1]")
            if texture_width < 1024 or texture_height < 1024:
                errors.append("Base-colour texture must be at least 1024x1024")
        except (KeyError, IndexError, TypeError, ValueError, RuntimeError) as exc:
            errors.append(f"Textured GLB decode failed: {exc}")

    return SourceReport(
        digest,
        has_positions,
        has_normals,
        has_texcoord_0,
        image_count,
        texture_width,
        texture_height,
        tuple(errors),
    )


def require_textured_source(path: Path) -> SourceReport:
    report = inspect_glb(path)
    if not report.accepted:
        raise ValueError(f"Rejected exact source {path}: {', '.join(report.errors)}")
    return report


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("glb", type=Path)
    parser.add_argument("--contract", type=Path)
    args = parser.parse_args(argv)
    report = require_textured_source(args.glb)
    if args.contract is not None:
        args.contract.parent.mkdir(parents=True, exist_ok=True)
        args.contract.write_text(report.to_json(), encoding="utf-8")
    print(
        "EXACT_SOURCE_PASS"
        f" SHA256={report.sha256}"
        f" TEXTURE={report.texture_width}x{report.texture_height}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
