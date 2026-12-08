from pathlib import Path
import zipfile

import pytest

from tools import verify_release_jar


def _write_jar(path: Path, entries: set[str], version: str = "1.0.0") -> None:
    with zipfile.ZipFile(path, "w") as archive:
        for entry in sorted(entries):
            payload = f'[[mods]]\nmodId = "usless_mobs"\nversion = "{version}"\n' if entry == "META-INF/mods.toml" else entry
            archive.writestr(entry, payload)


def test_complete_release_jar_passes(tmp_path):
    jar = tmp_path / "usless_mobs-1.0.0.jar"
    _write_jar(jar, verify_release_jar.required_entries())

    verify_release_jar.verify(jar, "1.0.0")


def test_release_contract_requires_slime_equipment_rules_class():
    assert (
        "com/Momik/usless_mobs/entity/SlimeEquipmentRules.class"
        in verify_release_jar.required_entries()
    )


def test_release_contract_requires_every_blockbench_mob_and_no_tripo_meshes():
    entries = verify_release_jar.required_entries()
    for mob in ("rooted_husk", "living_ocelot", "helping_allay", "frost_stray", "coral_drowned",
                "living_axolotl", "giant_squid", "giant_glow_squid", "octopus"):
        assert f"assets/usless_mobs/geo/{mob}.geo.json" in entries
        assert f"assets/usless_mobs/animations/{mob}.animation.json" in entries
        assert f"assets/usless_mobs/textures/entity/{mob}.png" in entries
    assert not any("/custom3d/" in entry for entry in entries)
    assert not any("ExactWeighted" in entry for entry in entries)


def test_release_contract_requires_the_repath_pack():
    assert "repath/pack.mcmeta" in verify_release_jar.required_entries()


def test_missing_mob_texture_fails_with_its_path(tmp_path):
    jar = tmp_path / "usless_mobs-1.0.0.jar"
    missing = "assets/usless_mobs/textures/entity/frost_stray.png"
    entries = verify_release_jar.required_entries() - {missing}
    _write_jar(jar, entries)

    with pytest.raises(ValueError, match="frost_stray.png"):
        verify_release_jar.verify(jar, "1.0.0")


def test_wrong_embedded_version_fails(tmp_path):
    jar = tmp_path / "usless_mobs-1.0.0.jar"
    _write_jar(jar, verify_release_jar.required_entries(), version="wrong")

    with pytest.raises(ValueError, match="version"):
        verify_release_jar.verify(jar, "1.0.0")


def test_missing_v06_runtime_asset_fails(tmp_path):
    jar = tmp_path / "missing-v06.jar"
    _write_jar(jar, verify_release_jar.required_entries() - {"assets/usless_mobs/geo/silverfish_v06.geo.json"})
    with pytest.raises(ValueError, match="silverfish_v06.geo.json"):
        verify_release_jar.verify(jar, "1.0.0")


@pytest.mark.parametrize("legacy", [
    "assets/usless_mobs/meshes/entity/corrupted_silverfish.mesh",
    "assets/usless_mobs/textures/entity/corrupted_silverfish.png",
])
def test_removed_tripo_mesh_cannot_ship_again(tmp_path, legacy):
    jar = tmp_path / "legacy-mesh.jar"
    _write_jar(jar, verify_release_jar.required_entries() | {legacy})
    with pytest.raises(ValueError, match="Removed Tripo mesh"):
        verify_release_jar.verify(jar, "1.0.0")


def test_development_driver_cannot_leak_into_jar(tmp_path):
    jar = tmp_path / "qa-leak.jar"
    _write_jar(jar, verify_release_jar.required_entries() | {"net/mysith/client/SilverfishClientQa.class"})
    with pytest.raises(ValueError, match="Development-only"):
        verify_release_jar.verify(jar, "1.0.0")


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
        verify_release_jar.verify(jar, "1.0.0")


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


def test_duplicate_archive_entry_fails(tmp_path):
    jar = tmp_path / "duplicate.jar"
    _write_jar(jar, verify_release_jar.required_entries())
    with zipfile.ZipFile(jar, "a") as archive:
        with pytest.warns(UserWarning, match="Duplicate name"):
            archive.writestr("META-INF/mods.toml", "duplicate")
    with pytest.raises(ValueError, match="duplicate entries"):
        verify_release_jar.verify(jar, "1.0.0")


def test_dependency_version_cannot_satisfy_mod_version(tmp_path):
    jar = tmp_path / "wrong-mod.jar"
    with zipfile.ZipFile(jar, "w") as archive:
        for entry in sorted(verify_release_jar.required_entries()):
            payload = entry
            if entry == "META-INF/mods.toml":
                payload = ('[[mods]]\nmodId = "usless_mobs"\nversion = "wrong"\n'
                           '[[dependencies.usless_mobs]]\nmodId = "forge"\nversion = "1.0.0"\n')
            archive.writestr(entry, payload)
    with pytest.raises(ValueError, match="expected version"):
        verify_release_jar.verify(jar, "1.0.0")
