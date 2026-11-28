import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
RECIPES = ROOT / "src/main/resources/repath/data/usless_mobs/recipes"  # path gear lives in the Repath pack


def test_every_living_tool_has_a_survival_smithing_path():
    contracts = {
        "living_axe": "minecraft:netherite_axe",
        "living_pickaxe": "minecraft:netherite_pickaxe",
        "living_shovel": "minecraft:netherite_shovel",
        "living_hoe": "minecraft:netherite_hoe",
        "living_shield": "minecraft:shield",
    }

    for item_id, base_item in contracts.items():
        path = RECIPES / f"{item_id}_smithing.json"
        assert path.is_file(), (item_id, "missing survival recipe")
        recipe = json.loads(path.read_text(encoding="utf-8"))
        assert recipe == {
            "type": "minecraft:smithing_transform",
            "template": {"item": "usless_mobs:true_living_template"},
            "base": {"item": base_item},
            "addition": {"item": "usless_mobs:awakened_living_crystal"},
            "result": {"item": f"usless_mobs:{item_id}"},
        }


def test_true_living_axe_builds_on_the_reachable_living_axe():
    recipe = json.loads(
        (RECIPES / "true_living_axe_smithing.json").read_text(encoding="utf-8")
    )
    assert recipe["base"] == {"item": "usless_mobs:living_axe"}
    assert recipe["addition"] == {"item": "usless_mobs:living_core"}

