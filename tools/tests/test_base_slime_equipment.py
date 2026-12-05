from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[2]
RULES = ROOT / "src/main/java/com/Momik/usless_mobs/entity/SlimeEquipmentRules.java"
SLIME = ROOT / "src/main/java/com/Momik/usless_mobs/entity/BlueSlimeEntity.java"


def _source(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _method(source: str, name: str) -> str:
    match = re.search(rf"\b{name}\s*\([^)]*\)\s*\{{", source)
    assert match, f"missing method {name}"
    depth = 1
    index = match.end()
    while index < len(source) and depth:
        depth += (source[index] == "{") - (source[index] == "}")
        index += 1
    assert depth == 0, f"unterminated method {name}"
    return source[match.start():index]


def test_blue_slime_delegates_equipment_to_one_rules_class():
    slime = _source(SLIME)
    assert "SlimeEquipmentRules.equip(this, level.getRandom(), difficulty);" in slime
    assert "private void rollEquipment" not in slime


def test_ordinary_and_golden_material_pools_are_distinct():
    rules = _source(RULES)
    ordinary = _method(rules, "ordinaryArmor")
    golden = _method(rules, "goldenArmor")

    for material in ("LEATHER_", "CHAINMAIL_", "IRON_"):
        assert material in ordinary
    for material in ("GOLDEN_", "DIAMOND_"):
        assert material not in ordinary

    for material in ("GOLDEN_", "DIAMOND_"):
        assert material in golden
    for material in ("LEATHER_", "CHAINMAIL_", "IRON_", "NETHERITE_"):
        assert material not in golden

    assert "NETHERITE_" not in rules


def test_weapon_pool_contains_only_swords_axes_and_hoes():
    weapon = _method(_source(RULES), "pickWeapon")
    for weapon_type in ("_SWORD", "_AXE", "_HOE"):
        assert weapon_type in weapon
    for forbidden in ("_PICKAXE", "_SHOVEL"):
        assert forbidden not in weapon


def test_enchantment_roll_uses_item_enchantability_and_local_difficulty():
    enchant = _method(_source(RULES), "enchantMaybe")
    assert "stack.getEnchantmentValue()" in enchant
    assert "difficulty.getSpecialMultiplier()" in enchant
    assert "EnchantmentHelper.enchantItem" in enchant


def test_equipment_is_rare_and_does_not_flood_drops():
    rules = _source(RULES)
    assert "BASE_WEAPON_CHANCE = 0.08F" in rules
    assert "BASE_ARMOR_CHANCE = 0.12F" in rules
    assert "EQUIPMENT_DROP_CHANCE = 0.085F" in rules
    assert "0.40F" not in rules
    assert "0.50F" not in rules
