"""Fail-closed verifier for the active UMR Corrupted Silverfish runtime assets."""

from __future__ import annotations

import argparse
import hashlib
import json
import struct
import subprocess
import sys
from pathlib import Path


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
EXPECTED_TEXTURE = (256, 128)
# The former Tripo exact mesh (101,723 triangles, 4096 x 4096 texture) was removed on 30.11.2026 on Andrin's
# request. It must not come back as a runtime resource; it stays recoverable from git history.
REMOVED_LEGACY = (
    "geo/corrupted_silverfish.geo.json",
    "meshes/entity/corrupted_silverfish.mesh",
    "animations/corrupted_silverfish.animation.json",
    "textures/entity/corrupted_silverfish.png",
)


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


def png_dimensions(payload: bytes) -> tuple[int, int]:
    if len(payload) < 24 or payload[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("Textur ist keine gültige PNG-Datei")
    return struct.unpack(">II", payload[16:24])


def verify(root: Path) -> int:
    root = root.resolve()
    leftovers = [relative for relative in REMOVED_LEGACY if (root / ASSET_ROOT / relative).exists()]
    if leftovers:
        return fail("entferntes Tripo-Mesh ist wieder als Laufzeitressource vorhanden: " + ", ".join(leftovers))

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
    try:
        texture = png_dimensions((root / ASSET_ROOT / "textures/entity/silverfish_v06.png").read_bytes())
    except ValueError as exc:
        return fail(str(exc))
    if texture != EXPECTED_TEXTURE:
        return fail(f"V06 texture size changed: {texture}")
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
    try:
        active = json.loads(active_path.read_text(encoding="utf-8"))
        active_bones = active["minecraft:geometry"][0]["bones"]
    except (KeyError, IndexError, TypeError, json.JSONDecodeError) as exc:
        return fail(f"V07 geometry is not readable: {exc}")
    if len(active_bones) != 23 or count_cubes(active_bones) != 69:
        return fail("V07 geometry signature changed")
    print("UMR_PROJECT_TRUTH_PASS "
          f"branch={read_branch(root)} active=V08 geometry=V07 bones=23 cubes=69 quads=414 triangles=828 texture=256x128 scale=0.90 body_width=0.72 body_height=0.50 death_ticks=44 walk_speed=3.0 "
          "legacy_tripo_mesh=removed client_visual_approval=separate")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    return verify(parser.parse_args().root)


if __name__ == "__main__":
    raise SystemExit(main())
