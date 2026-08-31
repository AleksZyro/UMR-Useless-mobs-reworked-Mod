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
        "web_cave_spider",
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
