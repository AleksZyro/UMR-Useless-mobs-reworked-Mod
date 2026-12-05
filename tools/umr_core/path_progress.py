"""Reachability of every path item (Void, Celestial, Living, Balance): for each registered item of the paths, where
does a player get it? Crafting / smithing recipes (main data and the built-in UMR Repath pack), loot tables and loot
modifiers, and Java code that hands it out (boss drops, altars, quests, conversions).

    python tools/umr_core/path_progress.py            # prints the table, exit 1 if an item has no source
    python tools/umr_core/path_progress.py --write    # also writes docs/UMR_PFADE_UEBERSICHT.md (table part)
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REGISTRIES = (ROOT / "src/main/java/com/Momik/usless_mobs/registry/ModItems.java",
              ROOT / "src/main/mobs/endermite/java/net/mysith/registry/ModItems.java")
RES = (ROOT / "src/main/resources", ROOT / "src/main/mobs/endermite/resources")
JAVA = (ROOT / "src/main/java", ROOT / "src/main/mobs/endermite/java")
SKIP_JAVA = ("/registry/", "/client/", "/compat/jei/", "/gametest/")

PATHS = (
    ("Void", ("void", "voidbound", "true_void", "dark_crystal", "corrupt", "soul_", "royal_void", "awakened_void")),
    ("Celestial", ("celestial", "true_celestial", "royal_celestial", "god_king", "awakened_celestial")),
    ("Living", ("living", "true_living", "royal_living", "nature_crystal", "awakened_living")),
    ("Balance", ("balance", "armor_of_balance", "true_crown", "royal_balance")),
)
NOT_OBTAINABLE_BY_DESIGN = ("_spawn_egg",)   # creative / commands only, like vanilla spawn eggs


def registered() -> dict[str, str]:
    """item id -> registry constant."""
    out = {}
    for path in REGISTRIES:
        src = path.read_text(encoding="utf-8")
        for const, item in re.findall(r"RegistryObject<Item>\s+([A-Z0-9_]+)\s*=\s*(?:ITEMS\.register|registerBlockItem)\(\s*\"([a-z0-9_]+)\"", src):
            out[item] = const
    return out


def block_ids() -> dict[str, str]:
    """block registry constant -> block id (block items share the id)."""
    src = (ROOT / "src/main/java/com/Momik/usless_mobs/registry/ModBlocks.java").read_text(encoding="utf-8")
    return {c: i for c, i in re.findall(r"RegistryObject<Block>\s+([A-Z0-9_]+)\s*=\s*BLOCKS\.register\(\s*\"([a-z0-9_]+)\"", src)}


def path_of(item: str) -> str | None:
    for name, prefixes in PATHS:
        if any(item.startswith(p) for p in prefixes):
            return name
    return None


def recipe_sources() -> dict[str, list[str]]:
    found: dict[str, list[str]] = {}
    for res in RES:
        for f in res.rglob("recipes/*.json"):
            try:
                data = json.loads(f.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                continue
            result = data.get("result")
            item = result if isinstance(result, str) else (result or {}).get("item")
            if item and item.startswith("usless_mobs:"):
                kind = "Schmiedetisch" if "smithing" in data.get("type", "") else "Rezept"
                pack = " (Repath)" if "/repath/" in f.as_posix() else ""
                found.setdefault(item.split(":", 1)[1], []).append(f"{kind}{pack}: {f.stem}")
    return found


def loot_sources() -> dict[str, list[str]]:
    found: dict[str, list[str]] = {}
    for res in RES:
        for f in list(res.rglob("loot_tables/**/*.json")) + list(res.rglob("loot_modifiers/*.json")):
            text = f.read_text(encoding="utf-8")
            for item in set(re.findall(r"usless_mobs:([a-z0-9_]+)", text)):
                found.setdefault(item, []).append(f"Loot: {f.stem}")
    return found


def code_sources(consts: dict[str, str]) -> dict[str, list[str]]:
    by_const = {c: i for i, c in consts.items()}
    blocks = block_ids()
    found: dict[str, list[str]] = {}
    for root in JAVA:
        for f in root.rglob("*.java"):
            posix = f.as_posix()
            if any(s in posix for s in SKIP_JAVA):
                continue
            text = f.read_text(encoding="utf-8")
            # handed out directly, or returned by a reward helper (e.g. the allegiance altar's path crown / templates)
            hand_out = r"new ItemStack\(\s*(?:[\w.]*\.)?ModItems\.([A-Z0-9_]+)|return\s+(?:[\w.]*\.)?ModItems\.([A-Z0-9_]+)\.get\(\)"
            for const in set(c for pair in re.findall(hand_out, text) for c in pair if c):
                if const in by_const:
                    found.setdefault(by_const[const], []).append(f"Code: {f.stem}")
            for const in set(re.findall(r"ModBlocks\.([A-Z0-9_]+)\.get\(\)\.defaultBlockState|placeAltar\([^;]*ModBlocks\.([A-Z0-9_]+)", text)):
                for c in const:
                    if c and blocks.get(c) in consts:
                        found.setdefault(blocks[c], []).append(f"Code (Block in der Welt): {f.stem}")
    return found


def recipe_ingredients() -> dict[str, set[str]]:
    """recipe result -> mod items used as ingredients (smithing: template, base, addition)."""
    found: dict[str, set[str]] = {}
    for res in RES:
        for f in res.rglob("recipes/*.json"):
            try:
                data = json.loads(f.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                continue
            result = data.get("result")
            item = result if isinstance(result, str) else (result or {}).get("item")
            if not item or not item.startswith("usless_mobs:"):
                continue
            body = {k: v for k, v in data.items() if k != "result"}
            used = set(re.findall(r"usless_mobs:([a-z0-9_]+)", json.dumps(body)))
            found.setdefault(item.split(":", 1)[1], set()).update(used)
    return found


def report() -> tuple[list[tuple[str, str, list[str]]], list[str]]:
    consts = registered()
    sources: dict[str, list[str]] = {}
    for part in (recipe_sources(), loot_sources(), code_sources(consts)):
        for item, where in part.items():
            sources.setdefault(item, []).extend(where)
    rows, missing = [], []
    for item in sorted(consts):
        path = path_of(item)
        if path is None:
            continue
        where = sorted(set(sources.get(item, [])))
        rows.append((path, item, where))
        if not where and not item.endswith(NOT_OBTAINABLE_BY_DESIGN):
            missing.append(item)
    # ingredient closure: every mod ingredient of a path recipe must itself be obtainable
    ingredients = recipe_ingredients()
    for item in sorted(consts):
        if path_of(item) is None:
            continue
        for need in sorted(ingredients.get(item, ())):
            if need in consts and not sources.get(need) and not need.endswith(NOT_OBTAINABLE_BY_DESIGN):
                missing.append(f"{need} (Zutat von {item})")
        order = {name: i for i, (name, _) in enumerate(PATHS)}
    rows.sort(key=lambda r: (order[r[0]], r[1]))
    return rows, missing


def markdown(rows, missing) -> str:
    lines = ["| Pfad | Item | Woher |", "|---|---|---|"]
    for path, item, where in rows:
        lines.append(f"| {path} | `{item}` | {'; '.join(where) if where else '**keine Quelle**'} |")
    lines.append("")
    lines.append(f"Items ohne Quelle (ohne Spawn-Eier): {', '.join(missing) if missing else 'keine'}")
    return "\n".join(lines)


def main() -> int:
    rows, missing = report()
    print(markdown(rows, missing))
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
