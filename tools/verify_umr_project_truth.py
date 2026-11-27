"""Fail-closed verifier for the active UMR Corrupted Silverfish runtime assets."""

from __future__ import annotations

import argparse
import hashlib
import json
import struct
import subprocess
import sys
from pathlib import Path


EXPECTED_BONES = 8
EXPECTED_CUBES = 0
EXPECTED_REGIONS = (
    "body",
    "leg_front_left",
    "leg_front_right",
    "leg_middle_left",
    "leg_middle_right",
    "leg_rear_left",
    "leg_rear_right",
)
EXPECTED_TRIANGLES = 101_723
EXPECTED_TEXTURE = (4096, 4096)
MAGIC = b"CSMESH1\0"
ASSET_ROOT = Path("src/main/mobs/endermite/resources/assets/usless_mobs")
V06_HASHES = {
    "geo/silverfish_v06.geo.json": "eae8c73c35c82a2f2d46efa680ff711af0e2e654f83349e8cc79c8c7b72945b3",
    "textures/entity/silverfish_v06.png": "49cb47e45cd747b4c76e45135db24a116dd7f31ce13096a889d64fa0fe3ea487",
    "animations/silverfish_v06.animation.json": "7b88c2d52c8dac69ee2c53f759ebd3cbdc61fbcd2568be73734a10eb8cbf1116",
}
V07_GEO = "geo/silverfish_v07.geo.json"
V07_GEO_HASH = "4308ee11b2e25b899f83dbf11108322d98d95dcb15b4194df9ad18c59d9416bc"
V08_ANIMATION = "animations/silverfish_v08.animation.json"
V08_ANIMATION_HASH = "a83abe7d442cfb784bd3ba27c21d1be184782fcbc311f698ac7d3cd6c99ea561"


def fail(message: str) -> int:
    print(f"UMR_PROJECT_TRUTH_FAIL: {message}", file=sys.stderr)
    return 1


def read_branch(root: Path) -> str:
    result = subprocess.run(
        ["git", "-C", str(root), "branch", "--show-current"],
        text=True,
        capture_output=True,
        check=False,
    )
    return result.stdout.strip() if result.returncode == 0 else "unknown"


def count_cubes(value: object) -> int:
    if isinstance(value, dict):
        return len(value.get("cubes", [])) + sum(count_cubes(item) for item in value.values())
    if isinstance(value, list):
        return sum(count_cubes(item) for item in value)
    return 0


def decode_mesh_header(payload: bytes) -> tuple[tuple[str, ...], int]:
    if len(payload) < 12 or payload[:8] != MAGIC:
        raise ValueError("ungültiger Mesh-Header")
    offset = 8

    def take(fmt: str) -> tuple[object, ...]:
        nonlocal offset
        size = struct.calcsize(fmt)
        if offset + size > len(payload):
            raise ValueError("abgeschnittenes Laufzeit-Mesh")
        values = struct.unpack_from(fmt, payload, offset)
        offset += size
        return values

    region_count = int(take("<I")[0])
    regions: list[str] = []
    triangles = 0
    for _ in range(region_count):
        name_length = int(take("<H")[0])
        if offset + name_length > len(payload):
            raise ValueError("abgeschnittener Regionenname")
        name = payload[offset : offset + name_length].decode("utf-8")
        offset += name_length
        face_count = int(take("<I")[0])
        regions.append(name)
        triangles += face_count
        byte_count = face_count * 3 * 5 * 4
        if offset + byte_count > len(payload):
            raise ValueError("abgeschnittene Dreiecksdaten")
        offset += byte_count
    if offset != len(payload):
        raise ValueError("unerwartete Daten nach dem Mesh")
    return tuple(regions), triangles


def png_dimensions(payload: bytes) -> tuple[int, int]:
    if len(payload) < 24 or payload[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("Textur ist keine gültige PNG-Datei")
    return struct.unpack(">II", payload[16:24])


def verify(root: Path) -> int:
    root = root.resolve()
    geo_path = root / ASSET_ROOT / "geo/corrupted_silverfish.geo.json"
    mesh_path = root / ASSET_ROOT / "meshes/entity/corrupted_silverfish.mesh"
    animation_path = root / ASSET_ROOT / "animations/corrupted_silverfish.animation.json"
    texture_path = root / ASSET_ROOT / "textures/entity/corrupted_silverfish.png"
    missing = [path for path in (geo_path, mesh_path, animation_path, texture_path) if not path.is_file()]
    if missing:
        return fail("aktive Laufzeitressourcen fehlen: " + ", ".join(str(path) for path in missing))

    try:
        geo = json.loads(geo_path.read_text(encoding="utf-8"))
        geometry = geo["minecraft:geometry"][0]
        bones = geometry["bones"]
        bone_count = len(bones)
        cube_count = count_cubes(bones)
        regions, triangles = decode_mesh_header(mesh_path.read_bytes())
        texture = png_dimensions(texture_path.read_bytes())
        json.loads(animation_path.read_text(encoding="utf-8"))
    except (KeyError, IndexError, TypeError, ValueError, json.JSONDecodeError) as exc:
        return fail(f"Laufzeitressourcen sind nicht lesbar: {exc}")

    facts = {
        "bones": bone_count,
        "cubes": cube_count,
        "regions": regions,
        "triangles": triangles,
        "texture": texture,
    }
    expected = {
        "bones": EXPECTED_BONES,
        "cubes": EXPECTED_CUBES,
        "regions": EXPECTED_REGIONS,
        "triangles": EXPECTED_TRIANGLES,
        "texture": EXPECTED_TEXTURE,
    }
    if facts != expected:
        return fail(f"Laufzeitsignatur hat sich geändert; zuerst prüfen und Projektdokument aktualisieren: {facts}")

    # Preserve the legacy asset contract above, but verify the actual new renderer binding too.
    client = root / "src/main/mobs/endermite/java/net/mysith/client"
    factory = (client / "CorruptedSilverfishRenderer.java").read_text(encoding="utf-8")
    active_renderer = (client / "CorruptedSilverfishCuboidRenderer.java").read_text(encoding="utf-8")
    if "return new CorruptedSilverfishCuboidRenderer(context);" not in factory:
        return fail("V06 renderer factory binding changed")
    for relative, expected_hash in V06_HASHES.items():
        path = root / ASSET_ROOT / relative
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != expected_hash:
            return fail(f"V06 pinned runtime asset changed: {relative}")
        if relative.startswith("textures/") and f'"{relative}"' not in active_renderer:
            return fail(f"V06 renderer no longer binds {relative}")
    v08_animation = root / ASSET_ROOT / V08_ANIMATION
    if not v08_animation.is_file() or hashlib.sha256(v08_animation.read_bytes()).hexdigest() != V08_ANIMATION_HASH:
        return fail("V08 pinned death animation changed")
    if f'"{V08_ANIMATION}"' not in active_renderer:
        return fail("V08 death animation renderer binding changed")
    active_path = root / ASSET_ROOT / V07_GEO
    if not active_path.is_file() or hashlib.sha256(active_path.read_bytes()).hexdigest() != V07_GEO_HASH:
        return fail("V07 pinned backplate geometry changed")
    if f'"{V07_GEO}"' not in active_renderer or "this.withScale(CorruptedSilverfishEntity.MODEL_SCALE);" not in active_renderer:
        return fail("V07 geometry/scale renderer binding changed")
    entity = (root / "src/main/mobs/endermite/java/net/mysith/silverfish/CorruptedSilverfishEntity.java").read_text(encoding="utf-8")
    for contract in ("MODEL_SCALE = 0.90F", "BODY_WIDTH = 0.72F", "BODY_HEIGHT = 0.50F", "double half = BODY_WIDTH / 2.0D",
                     "PART_WIDTH = 0.38F", "PART_HEIGHT = 0.32F", "PART_FRONT_OFFSET = 0.50D", "PART_REAR_OFFSET = 0.50D",
                     "DEATH_REMOVAL_TICKS = 44", "WALK_ANIMATION_SPEED = 3.0D"):
        if contract not in entity:
            return fail(f"V08 hitbox/death/gait contract changed: {contract}")
    active = json.loads(active_path.read_text(encoding="utf-8"))
    active_bones = active["minecraft:geometry"][0]["bones"]
    if len(active_bones) != 23 or count_cubes(active_bones) != 69:
        return fail("V07 geometry signature changed")
    print("UMR_PROJECT_TRUTH_PASS "
          f"branch={read_branch(root)} active=V08 geometry=V07 bones=23 cubes=69 quads=414 triangles=828 texture=256x128 scale=0.90 body_width=0.72 body_height=0.50 death_ticks=44 walk_speed=3.0 "
          f"legacy_preserved={triangles}_triangles client_visual_approval=separate")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    return verify(parser.parse_args().root)


if __name__ == "__main__":
    raise SystemExit(main())
