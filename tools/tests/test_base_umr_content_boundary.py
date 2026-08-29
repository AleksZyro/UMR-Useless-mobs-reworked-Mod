from pathlib import Path

from tools.umr_core.catalog import ROOT, load_catalog


ENDGAME_ONLY = {
    "true_void_helmet",
    "true_celestial_helmet",
    "true_living_helmet",
    "armor_of_balance_helmet",
    "royal_void_crown",
    "royal_celestial_crown",
    "royal_living_crown",
    "royal_balance_crown",
    "void_vitality_template",
    "celestial_vitality_template",
    "balance_upgrade_template",
    "true_void_template",
    "true_celestial_template",
    "true_living_template",
    "void_talisman",
    "celestial_talisman",
    "living_talisman",
}


def test_base_catalogue_declares_no_endgame_item_dependency():
    for mob in load_catalog():
        assert "base_drops" in mob, mob["id"]
        assert isinstance(mob["base_drops"], list), mob["id"]
        assert set(mob["base_drops"]).isdisjoint(ENDGAME_ONLY), mob["id"]


def test_audit_has_no_runtime_further_endgame_switch_yet():
    roots = (
        ROOT / "src/main/java/com/Momik/usless_mobs",
        ROOT / "src/main/mobs/endermite/java/net/mysith",
    )
    sources = "\n".join(
        path.read_text(encoding="utf-8")
        for java_root in roots
        for path in sorted(java_root.rglob("*.java"))
    )
    assert "FurtherEndgameSavedData" not in sources
    assert "FurtherEndgameMode" not in sources
