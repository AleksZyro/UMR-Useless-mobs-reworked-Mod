"""Verify that a production UMR JAR contains every mandatory runtime asset."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys
import zipfile


ROOT = Path(__file__).resolve().parents[1]
EXACT_MOBS = {
    "axolotl",
    "coral_drowned",
    "frost_stray",
    "glow_squid",
    "helping_allay",
    "living_bat",
    "living_boss",
    "ocelot",
    "octopus",
    "polar_bear",
    "rooted_husk",
    "squid",
    "witch_boss",
}
WEIGHTED_MOBS = {
    "axolotl",
    "coral_drowned",
    "frost_stray",
    "helping_allay",
    "ocelot",
    "rooted_husk",
}
# Rebuilt as Blockbench cuboid models (GeckoLib); see docs/UMR_BLOCKBENCH_NEUAUFBAU_PLAN.md.
GECKO_CUBOID_MOBS = {
    "web_cave_spider",
}
SILVERFISH_SOUND_VARIANTS = {
    "ambient": 3, "hurt": 2, "attack": 2, "escape": 1, "death": 1,
    "step": 3, "charge": 1, "lunge": 1, "nova": 1, "panic": 1,
}
SILVERFISH_PARTICLES = ("shard", "spark", "rune", "pulse")


def required_entries() -> set[str]:
    entries = {
        "META-INF/mods.toml",
        "usless_mobs.mixins.json",
        "com/Momik/usless_mobs/Usless_mobs.class",
        "com/Momik/usless_mobs/client/ExactMobMesh.class",
        "com/Momik/usless_mobs/client/ExactWeightedMobMesh.class",
        "com/Momik/usless_mobs/client/ExactWeightedRig.class",
        "com/Momik/usless_mobs/client/ExactWeightedRigPose.class",
        "com/Momik/usless_mobs/entity/SlimeEquipmentRules.class",
        "assets/usless_mobs/geo/corrupted_silverfish.geo.json",
        "assets/usless_mobs/animations/corrupted_silverfish.animation.json",
        "assets/usless_mobs/meshes/entity/corrupted_silverfish.mesh",
        "assets/usless_mobs/textures/entity/corrupted_silverfish.png",
        "assets/usless_mobs/geo/silverfish_v06.geo.json",
        "assets/usless_mobs/geo/silverfish_v07.geo.json",
        "assets/usless_mobs/animations/silverfish_v06.animation.json",
        "assets/usless_mobs/animations/silverfish_v08.animation.json",
        "assets/usless_mobs/textures/entity/silverfish_v06.png",
        "net/mysith/client/CorruptedSilverfishCuboidRenderer.class",
        "net/mysith/silverfish/CorruptedSilverfishAttackGoal.class",
        "net/mysith/client/particle/SilverfishCrystalParticle.class",
    }
    for mob in EXACT_MOBS:
        entries.add(f"assets/usless_mobs/meshes/entity/custom3d/{mob}.mesh")
        entries.add(f"assets/usless_mobs/textures/entity/custom3d/exact/{mob}.png")
    for mob in GECKO_CUBOID_MOBS:
        entries.add(f"assets/usless_mobs/geo/{mob}.geo.json")
        entries.add(f"assets/usless_mobs/animations/{mob}.animation.json")
        entries.add(f"assets/usless_mobs/textures/entity/{mob}.png")
        entries.add(f"assets/usless_mobs/textures/entity/{mob}_glowmask.png")
    for mob in WEIGHTED_MOBS:
        entries.add(f"assets/usless_mobs/meshes/entity/custom3d/weighted/{mob}.skinmesh")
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

        names = set(archive.namelist())
        missing = sorted(required_entries() - names)
        if missing:
            raise ValueError("Release JAR is missing required entries:\n" + "\n".join(missing))
        if any("SilverfishClientQa" in name or name.endswith("GameTests.class") for name in names):
            raise ValueError("Development-only Silverfish QA or GameTests leaked into release JAR")

        metadata = archive.read("META-INF/mods.toml").decode("utf-8")
        version_line = f'version = "{expected_version}"'
        if version_line not in metadata:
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
        f"exact_mobs={len(EXACT_MOBS)} weighted_mobs={len(WEIGHTED_MOBS)} "
        f"required_entries={len(required_entries())}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
