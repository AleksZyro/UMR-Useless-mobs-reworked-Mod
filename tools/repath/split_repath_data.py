"""Move UMR Repath data (recipes, advancements, path structures, lore loot modifiers) into the
built-in optional data pack under src/main/resources/repath/. Same rules as
com.Momik.usless_mobs.repath.RepathContent (keep both in sync; tools/tests/test_repath_split.py checks).

Usage: python tools/repath/split_repath_data.py [--apply]   (dry run without --apply)
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MAIN = ROOT / "src/main/resources/data"
PACK = ROOT / "src/main/resources/repath/data"
JAVA = ROOT / "src/main/java/com/Momik/usless_mobs/repath/RepathContent.java"


def _java_list(name: str) -> list[str]:
    src = JAVA.read_text(encoding="utf-8")
    start = src.index(name)
    body = src[src.index("(", start) + 1: src.index(");", start)]
    return [s.strip().strip('"') for s in body.replace("\n", " ").split(",") if s.strip()]


PREFIXES = _java_list("PREFIXES = List.of")
EXACT = set(_java_list("EXACT = Set.of"))
ENTITIES = set(_java_list("ENTITIES = Set.of"))


def is_repath(item_id: str) -> bool:
    ns, _, path = item_id.partition(":")
    if ns != "usless_mobs":
        return False
    return path in EXACT or path in ENTITIES or any(path.startswith(p) for p in PREFIXES)


def recipe_result(data: dict) -> str | None:
    res = data.get("result")
    if isinstance(res, str):
        return res
    if isinstance(res, dict):
        return res.get("item") or res.get("id")
    return None


ADVANCEMENT_ROOTS = {"usless_mobs:root", "usless_mobs:summon_king_slime"}


def advancement_is_repath(path: Path, data: dict, moved: set[str]) -> bool:
    rel = path.relative_to(MAIN / "usless_mobs/advancements").with_suffix("").as_posix()
    aid = f"usless_mobs:{rel}"
    if aid in ADVANCEMENT_ROOTS or rel.startswith("allegiance/"):
        return True
    if data.get("parent") in moved:
        return True
    reward = data.get("rewards", {}).get("recipes", [])
    return bool(reward) and all(r in moved for r in reward)


def plan() -> list[tuple[Path, Path]]:
    moves: list[tuple[Path, Path]] = []
    moved_ids: set[str] = set()
    for f in sorted((MAIN / "usless_mobs/recipes").rglob("*.json")):
        if is_repath(recipe_result(json.loads(f.read_text(encoding="utf-8"))) or ""):
            moves.append((f, PACK / f.relative_to(MAIN)))
            moved_ids.add("usless_mobs:" + f.relative_to(MAIN / "usless_mobs/recipes").with_suffix("").as_posix())
    adv = sorted((MAIN / "usless_mobs/advancements").rglob("*.json"))
    changed = True
    while changed:  # parents first: repeat until the moved set is stable
        changed = False
        for f in adv:
            rel = "usless_mobs:" + f.relative_to(MAIN / "usless_mobs/advancements").with_suffix("").as_posix()
            if rel in moved_ids:
                continue
            if advancement_is_repath(f, json.loads(f.read_text(encoding="utf-8")), moved_ids):
                moved_ids.add(rel)
                moves.append((f, PACK / f.relative_to(MAIN)))
                changed = True
    for name in ("celestial_spire_modifier", "living_grove_modifier", "void_shrine_modifier"):
        f = MAIN / f"usless_mobs/forge/biome_modifier/{name}.json"
        moves.append((f, PACK / f.relative_to(MAIN)))
    for name in ("ancient_city_books", "codex_books", "end_ship_books", "library_books"):
        f = MAIN / f"usless_mobs/loot_modifiers/{name}.json"
        moves.append((f, PACK / f.relative_to(MAIN)))
    moves.append((MAIN / "forge/loot_modifiers/global_loot_modifiers.json",
                  PACK / "forge/loot_modifiers/global_loot_modifiers.json"))
    return [(a, b) for a, b in moves if a.exists()]


def main() -> int:
    moves = plan()
    for a, b in moves:
        print(f"{a.relative_to(ROOT).as_posix()} -> {b.relative_to(ROOT).as_posix()}")
    print(f"{len(moves)} files")
    if "--apply" in sys.argv:
        for a, b in moves:
            b.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(a), str(b))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
