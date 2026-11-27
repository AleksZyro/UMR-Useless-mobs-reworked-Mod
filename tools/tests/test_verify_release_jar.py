from pathlib import Path
import zipfile

import pytest

from tools import verify_release_jar


def _write_jar(path: Path, entries: set[str], version: str = "1.0.0-alpha.3") -> None:
    with zipfile.ZipFile(path, "w") as archive:
        for entry in sorted(entries):
            payload = f'version = "{version}"' if entry == "META-INF/mods.toml" else entry
            archive.writestr(entry, payload)


def test_complete_release_jar_passes(tmp_path):
    jar = tmp_path / "usless_mobs-1.0.0-alpha.3.jar"
    _write_jar(jar, verify_release_jar.required_entries())

    verify_release_jar.verify(jar, "1.0.0-alpha.3")


def test_release_contract_requires_slime_equipment_rules_class():
    assert (
        "com/Momik/usless_mobs/entity/SlimeEquipmentRules.class"
        in verify_release_jar.required_entries()
    )


def test_release_contract_requires_every_weighted_runtime_mesh_and_loader_class():
    entries = verify_release_jar.required_entries()
    for mob in (
        "rooted_husk",
        "ocelot",
        "helping_allay",
        "frost_stray",
        "coral_drowned",
        "axolotl",
    ):
        assert f"assets/usless_mobs/meshes/entity/custom3d/weighted/{mob}.skinmesh" in entries
    for class_name in ("ExactWeightedMobMesh", "ExactWeightedRig", "ExactWeightedRigPose"):
        assert f"com/Momik/usless_mobs/client/{class_name}.class" in entries


def test_missing_exact_texture_fails_with_its_path(tmp_path):
    jar = tmp_path / "usless_mobs-1.0.0-alpha.3.jar"
    missing = "assets/usless_mobs/textures/entity/custom3d/exact/frost_stray.png"
    entries = verify_release_jar.required_entries() - {missing}
    _write_jar(jar, entries)

    with pytest.raises(ValueError, match="frost_stray.png"):
        verify_release_jar.verify(jar, "1.0.0-alpha.3")


def test_wrong_embedded_version_fails(tmp_path):
    jar = tmp_path / "usless_mobs-1.0.0-alpha.3.jar"
    _write_jar(jar, verify_release_jar.required_entries(), version="wrong")

    with pytest.raises(ValueError, match="version"):
        verify_release_jar.verify(jar, "1.0.0-alpha.3")


def test_missing_v06_runtime_asset_fails(tmp_path):
    jar = tmp_path / "missing-v06.jar"
    _write_jar(jar, verify_release_jar.required_entries() - {"assets/usless_mobs/geo/silverfish_v06.geo.json"})
    with pytest.raises(ValueError, match="silverfish_v06.geo.json"):
        verify_release_jar.verify(jar, "1.0.0-alpha.3")


def test_development_driver_cannot_leak_into_jar(tmp_path):
    jar = tmp_path / "qa-leak.jar"
    _write_jar(jar, verify_release_jar.required_entries() | {"net/mysith/client/SilverfishClientQa.class"})
    with pytest.raises(ValueError, match="Development-only"):
        verify_release_jar.verify(jar, "1.0.0-alpha.3")


@pytest.mark.parametrize("missing", [
    "assets/usless_mobs/sounds/entity/corrupted_silverfish/step_3.ogg",
    "assets/usless_mobs/particles/silverfish_pulse.json",
    "assets/usless_mobs/textures/particle/silverfish_pulse_3.png",
    "net/mysith/client/particle/SilverfishCrystalParticle.class",
])
def test_missing_custom_silverfish_effect_fails(tmp_path, missing):
    jar = tmp_path / "missing-custom-effect.jar"
    _write_jar(jar, verify_release_jar.required_entries() - {missing})
    with pytest.raises(ValueError, match="missing required entries"):
        verify_release_jar.verify(jar, "1.0.0-alpha.3")


def test_release_contract_requires_blockbench_cuboid_spider_assets():
    entries = verify_release_jar.required_entries()
    for path in (
        "assets/usless_mobs/geo/web_cave_spider.geo.json",
        "assets/usless_mobs/animations/web_cave_spider.animation.json",
        "assets/usless_mobs/textures/entity/web_cave_spider.png",
        "assets/usless_mobs/textures/entity/web_cave_spider_glowmask.png",
    ):
        assert path in entries
    assert "assets/usless_mobs/meshes/entity/custom3d/weighted/web_cave_spider.skinmesh" not in entries
