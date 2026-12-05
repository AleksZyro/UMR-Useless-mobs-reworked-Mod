from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
REGISTRIES = (
    ROOT / "src/main/java/com/Momik/usless_mobs/registry/ModItems.java",
    ROOT / "src/main/mobs/endermite/java/net/mysith/registry/ModItems.java",
)
DATA_ROOTS = (
    ROOT / "src/main/resources/data/usless_mobs",
    ROOT / "src/main/mobs/endermite/resources/data/usless_mobs",
    ROOT / "src/main/resources/repath/data/usless_mobs",  # UMR Repath pack (selectable per world)
)
JAVA_ROOTS = (ROOT / "src/main/java", ROOT / "src/main/mobs")

REGISTER_PATTERN = re.compile(
    r"RegistryObject<Item>\s+(\w+)\s*=\s*ITEMS\.register\(\s*\"([^\"]+)\"",
    re.MULTILINE,
)
ITEM_REFERENCE_PATTERN = re.compile(r"ModItems\.(\w+)")


def registry_items() -> tuple[set[str], dict[str, str]]:
    item_ids: set[str] = set()
    constants: dict[str, str] = {}
    for registry in REGISTRIES:
        source = registry.read_text(encoding="utf-8")
        for constant, item_id in REGISTER_PATTERN.findall(source):
            item_ids.add(item_id)
            constants[constant] = item_id
    return item_ids, constants


def namespaced_item(value: object) -> str | None:
    if isinstance(value, str) and value.startswith("usless_mobs:"):
        return value.removeprefix("usless_mobs:")
    if isinstance(value, dict):
        return namespaced_item(value.get("item") or value.get("id"))
    return None


def recipe_edges() -> dict[str, set[str]]:
    edges: dict[str, set[str]] = defaultdict(set)
    for data_root in DATA_ROOTS:
        for path in (data_root / "recipes").rglob("*.json"):
            recipe = json.loads(path.read_text(encoding="utf-8"))
            result = namespaced_item(recipe.get("result"))
            if result is None:
                continue
            edges[result]
            candidates: list[object] = []
            candidates.extend(recipe.get("key", {}).values())
            candidates.extend(recipe.get("ingredients", []))
            for field in ("template", "base", "addition", "ingredient"):
                if field in recipe:
                    candidates.append(recipe[field])
            for candidate in candidates:
                if isinstance(candidate, list):
                    for option in candidate:
                        if item_id := namespaced_item(option):
                            edges[result].add(item_id)
                elif item_id := namespaced_item(candidate):
                    edges[result].add(item_id)
    return edges


def direct_acquisitions(constants: dict[str, str]) -> set[str]:
    acquired: set[str] = set()

    for data_root in DATA_ROOTS:
        for path in (data_root / "loot_tables").rglob("*.json"):
            loot = path.read_text(encoding="utf-8")
            acquired.update(re.findall(r'\"name\"\s*:\s*\"usless_mobs:([^\"]+)\"', loot))

    for java_root in JAVA_ROOTS:
        for path in java_root.rglob("*.java"):
            source = path.read_text(encoding="utf-8")
            is_acquisition_source = any(marker in source for marker in (
                "spawnAtLocation",
                "ItemStack reward",
                "ItemStack awakened",
                "trueTemplateItem",
                "trueTemplateFor",
            ))
            if not is_acquisition_source:
                continue
            for constant in ITEM_REFERENCE_PATTERN.findall(source):
                if constant in constants:
                    acquired.add(constants[constant])
    return acquired


def test_every_non_creative_registered_item_has_a_survival_acquisition_path():
    registered, constants = registry_items()
    required = {item_id for item_id in registered if not item_id.endswith("_spawn_egg")}
    reachable = direct_acquisitions(constants)
    edges = recipe_edges()

    changed = True
    while changed:
        changed = False
        for result, ingredients in edges.items():
            if result in reachable:
                continue
            if all(ingredient in reachable for ingredient in ingredients):
                reachable.add(result)
                changed = True

    assert required <= reachable, sorted(required - reachable)
