"""Verify that a production UMR JAR contains every mandatory runtime asset."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys
import tomllib
import zipfile


ROOT = Path(__file__).resolve().parents[1]
# Every mob renders a Blockbench cuboid model (GeckoLib) since the Tripo/Exact-Mesh pipeline was removed
# (docs/UMR_ACTIVE_PROJECT_STATE.md). Each needs its geometry, animation and texture in the JAR.
BLOCKBENCH_MOBS = {
    "coral_drowned",
    "frost_stray",
    "giant_glow_squid",
    "giant_squid",
    "helping_allay",
    "living_axolotl",
    "living_bat",
    "living_boss",
    "living_glow_squid",
    "living_ocelot",
    "living_polar_bear",
    "living_squid",
    "octopus",
    "rooted_husk",
    "web_cave_spider",
    "witch_boss",
}
# Glow masks the renderers load unconditionally.
GLOWMASK_MOBS = {
    "web_cave_spider",
}
SILVERFISH_SOUND_VARIANTS = {
    "ambient": 3, "hurt": 2, "attack": 2, "escape": 1, "death": 1,
    "step": 3, "charge": 1, "lunge": 1, "nova": 1, "panic": 1,
}
SILVERFISH_PARTICLES = ("shard", "spark", "rune", "pulse")
# Development-only client drivers may ship (they are inert in production); test-only code may not.
FORBIDDEN_MARKERS = ("SilverfishClientQa", "GameTests.class")
# The Tripo exact meshes and their 4K textures were removed (30.11.2026); none may ship again.
FORBIDDEN_PREFIXES = (
    "assets/usless_mobs/meshes/",
    "assets/usless_mobs/textures/entity/corrupted_silverfish.png",
    "assets/usless_mobs/geo/corrupted_silverfish.geo.json",
    "assets/usless_mobs/animations/corrupted_silverfish.animation.json",
)


def required_entries() -> set[str]:
    entries = {
        "META-INF/mods.toml",
        "usless_mobs.mixins.json",
        "repath/pack.mcmeta",
        "com/Momik/usless_mobs/Usless_mobs.class",
        "com/Momik/usless_mobs/entity/SlimeEquipmentRules.class",
        "com/Momik/usless_mobs/repath/RepathPack.class",
        "assets/usless_mobs/lang/en_us.json",
        "assets/usless_mobs/lang/de_de.json",
        "assets/usless_mobs/sounds.json",
        "assets/usless_mobs/geo/silverfish_v06.geo.json",
        "assets/usless_mobs/geo/silverfish_v07.geo.json",
        "assets/usless_mobs/animations/silverfish_v06.animation.json",
        "assets/usless_mobs/animations/silverfish_v08.animation.json",
        "assets/usless_mobs/textures/entity/silverfish_v06.png",
        "net/mysith/client/CorruptedSilverfishCuboidRenderer.class",
        "net/mysith/silverfish/CorruptedSilverfishAttackGoal.class",
        "net/mysith/client/particle/SilverfishCrystalParticle.class",
    }
    for mob in BLOCKBENCH_MOBS:
        entries.add(f"assets/usless_mobs/geo/{mob}.geo.json")
        entries.add(f"assets/usless_mobs/animations/{mob}.animation.json")
        entries.add(f"assets/usless_mobs/textures/entity/{mob}.png")
    for mob in GLOWMASK_MOBS:
        entries.add(f"assets/usless_mobs/textures/entity/{mob}_glowmask.png")
    for sound, count in SILVERFISH_SOUND_VARIANTS.items():
        for variant in range(1, count + 1):
            entries.add(f"assets/usless_mobs/sounds/entity/corrupted_silverfish/{sound}_{variant}.ogg")
    for particle in SILVERFISH_PARTICLES:
        entries.add(f"assets/usless_mobs/particles/silverfish_{particle}.json")
        for frame in range(4):
            entries.add(f"assets/usless_mobs/textures/particle/silverfish_{particle}_{frame}.png")
    return entries


def project_version() -> str:
    for line in (ROOT / "gradle.properties").read_text(encoding="utf-8").splitlines():
        if line.startswith("mod_version="):
            return line.split("=", 1)[1].strip()
    raise ValueError("gradle.properties has no mod_version")


def verify(jar_path: Path, expected_version: str) -> None:
    if not jar_path.is_file():
        raise ValueError(f"Release JAR does not exist: {jar_path}")

    with zipfile.ZipFile(jar_path) as archive:
        damaged = archive.testzip()
        if damaged is not None:
            raise ValueError(f"Release JAR has a damaged entry: {damaged}")

        entries = archive.namelist()
        names = set(entries)
        if len(entries) != len(names):
            raise ValueError("Release JAR contains duplicate entries")
        missing = sorted(required_entries() - names)
        if missing:
            raise ValueError("Release JAR is missing required entries:\n" + "\n".join(missing))
        if any(marker in name for marker in FORBIDDEN_MARKERS for name in names):
            raise ValueError("Development-only Silverfish QA or GameTests leaked into release JAR")
        legacy = sorted(name for name in names if name.startswith(FORBIDDEN_PREFIXES))
        if legacy:
            raise ValueError("Removed Tripo mesh assets leaked into release JAR:\n" + "\n".join(legacy))

        metadata = archive.read("META-INF/mods.toml").decode("utf-8")
        parsed = tomllib.loads(metadata)
        mods = parsed.get("mods", [])
        versions = [mod.get("version") for mod in mods
                    if mod.get("modId") == "usless_mobs"]
        if versions != [expected_version]:
            raise ValueError(f"Release JAR metadata does not contain expected version {expected_version}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("jar", type=Path, help="Production JAR to verify")
    parser.add_argument("--version", default=project_version(), help="Expected embedded mod version")
    args = parser.parse_args(argv)
    try:
        verify(args.jar, args.version)
    except (ValueError, zipfile.BadZipFile) as error:
        print(f"UMR_RELEASE_JAR_FAIL: {error}", file=sys.stderr)
        return 1
    print(
        f"UMR_RELEASE_JAR_PASS jar={args.jar.name} "
        f"blockbench_mobs={len(BLOCKBENCH_MOBS)} required_entries={len(required_entries())}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
