"""Inventory local 1.20.1 recipes and their explicit recipe-book unlocks.

Read-only with respect to src/main/resources. Reports possible circular
advancement requirements without pretending to test the Minecraft client.
"""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
NAMESPACE = "usless_mobs"
DATA = ROOT / "src/main/resources/data" / NAMESPACE
RECIPES = DATA / "recipes"
ADVANCEMENTS = DATA / "advancements"
OUTPUT = ROOT / "docs/evidence/umr-recipe-unlock-audit-20261005.json"


def read_json(path: Path) -> dict:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"expected JSON object: {path}")
    return value


def recipe_id(path: Path) -> str:
    return f"{NAMESPACE}:{path.relative_to(RECIPES).with_suffix('').as_posix()}"


def advancement_id(path: Path) -> str:
    return f"{NAMESPACE}:{path.relative_to(ADVANCEMENTS).with_suffix('').as_posix()}"


def circular_unlock(advancement: dict, recipe: str) -> bool:
    criteria = advancement.get("criteria", {})
    if not isinstance(criteria, dict):
        return False
    circular_names = {
        name for name, criterion in criteria.items()
        if isinstance(criterion, dict)
        and criterion.get("trigger") == "minecraft:recipe_unlocked"
        and criterion.get("conditions", {}).get("recipe") == recipe
    }
    requirements = advancement.get("requirements", [])
    return bool(circular_names and isinstance(requirements, list) and any(
        isinstance(group, list) and group and set(group) <= circular_names
        for group in requirements
    ))


def main() -> None:
    recipes = {recipe_id(path): (path, read_json(path)) for path in sorted(RECIPES.rglob("*.json"))}
    reward_sources = defaultdict(list)
    for path in sorted(ADVANCEMENTS.rglob("*.json")):
        advancement = read_json(path)
        for recipe in advancement.get("rewards", {}).get("recipes", []):
            reward_sources[recipe].append((path, advancement))
    rows = []
    for identifier, (path, recipe) in recipes.items():
        sources = reward_sources.get(identifier, [])
        rows.append({
            "recipe": identifier,
            "path": path.relative_to(ROOT).as_posix(),
            "type": recipe.get("type", "missing"),
            "reward_advancements": [advancement_id(source) for source, _ in sources],
            "possible_circular_unlock": any(circular_unlock(advancement, identifier) for _, advancement in sources),
        })
    report = {
        "minecraft": "1.20.1", "loader": "Forge",
        "recipe_json_count": len(recipes),
        "recipe_types": dict(Counter(row["type"] for row in rows)),
        "recipes_with_explicit_reward_advancement": sum(bool(row["reward_advancements"]) for row in rows),
        "recipes_without_explicit_reward_advancement": sum(not row["reward_advancements"] for row in rows),
        "possible_circular_unlock_count": sum(row["possible_circular_unlock"] for row in rows),
        "possible_circular_unlock_ids": [row["recipe"] for row in rows if row["possible_circular_unlock"]],
        "orphan_reward_references": sorted(set(reward_sources) - set(recipes)),
        "rows": rows,
        "limitation": "Static JSON audit. Other code or game conditions may unlock recipes; real 1.20.1 client must verify behavior.",
        "runtime_changed": False,
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({key: report[key] for key in ("recipe_json_count", "recipe_types", "recipes_with_explicit_reward_advancement", "recipes_without_explicit_reward_advancement", "possible_circular_unlock_count", "possible_circular_unlock_ids", "orphan_reward_references", "runtime_changed")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
