from pathlib import Path
import re

from tools.umr_core.slime_equipment_sim import (
    BASE_ARMOR_CHANCE,
    BASE_WEAPON_CHANCE,
    EQUIPMENT_DROP_CHANCE,
    simulate,
)


ROOT = Path(__file__).resolve().parents[3]
JAVA_RULES = ROOT / "src/main/java/com/Momik/usless_mobs/entity/SlimeEquipmentRules.java"


def test_simulator_constants_match_java_rules():
    source = JAVA_RULES.read_text(encoding="utf-8")
    for name, expected in (
        ("BASE_WEAPON_CHANCE", BASE_WEAPON_CHANCE),
        ("BASE_ARMOR_CHANCE", BASE_ARMOR_CHANCE),
        ("EQUIPMENT_DROP_CHANCE", EQUIPMENT_DROP_CHANCE),
    ):
        match = re.search(rf"{name}\s*=\s*([0-9.]+)F", source)
        assert match, name
        assert float(match.group(1)) == expected


def test_gold_enchant_rate_exceeds_diamond_because_of_enchantability():
    report = simulate(seed=90641, spawns_per_case=100_000)
    assert report["gold_weapon"]["enchanted_rate"] > report["diamond_weapon"]["enchanted_rate"]


def test_no_forbidden_material_or_weapon_is_generated():
    report = simulate(seed=90641, spawns_per_case=100_000)
    assert not ({"netherite", "wood", "stone"} & set(report["materials"]))
    assert set(report["weapon_types"]) == {"sword", "axe", "hoe"}


def test_equipment_is_special_not_common():
    report = simulate(seed=90641, spawns_per_case=100_000)
    assert report["ordinary_size_3"]["any_equipment_rate"] < 0.30
    assert report["golden_max"]["full_set_rate"] < 0.01
