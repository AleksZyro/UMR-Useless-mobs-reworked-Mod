"""Seeded distribution mirror for Base-UMR slime equipment rules."""

from __future__ import annotations

import argparse
from functools import lru_cache
import json
from pathlib import Path
import random
from typing import Any, Dict, List, Optional, Tuple


ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "Modelle/Exports/model_qa/slime_equipment_distribution.json"

BASE_WEAPON_CHANCE = 0.08
BASE_ARMOR_CHANCE = 0.12
EQUIPMENT_DROP_CHANCE = 0.085

DIFFICULTIES = {"easy": 0.25, "normal": 0.50, "hard": 1.00}
SLOT_FACTORS = (1.00, 0.65, 0.45, 0.30)
WEAPON_TYPES = ("sword", "axe", "hoe")
ENCHANTABILITY = {
    "leather": 15,
    "chainmail": 12,
    "iron": 14,
    "gold": 22,
    "diamond": 10,
}


def _rate(count: int, total: int) -> float:
    return round(count / total, 6) if total else 0.0


def _weapon(rng: random.Random, golden: bool) -> Tuple[str, str]:
    weapon_type = WEAPON_TYPES[rng.randrange(3)]
    if not golden:
        return "iron", weapon_type
    return ("diamond" if rng.random() < 0.22 else "gold"), weapon_type


def _armor(rng: random.Random, golden: bool, size: int) -> str:
    roll = rng.random()
    if golden:
        diamond_chance = 0.32 if size >= 5 else 0.22 if size == 4 else 0.12
        return "diamond" if roll < diamond_chance else "gold"
    if size <= 3 and roll < 0.34:
        return "leather"
    if roll < (0.76 if size <= 3 else 0.48):
        return "chainmail"
    return "iron"


def _enchanted(rng: random.Random, material: str, special: float) -> bool:
    enchantability = ENCHANTABILITY[material]
    chance = min(0.34, max(0.0, 0.03 + enchantability / 100.0 + special * 0.08))
    return enchantability > 0 and rng.random() < chance


@lru_cache(maxsize=8)
def simulate(seed: int, spawns_per_case: int) -> Dict[str, Any]:
    if spawns_per_case <= 0:
        raise ValueError("spawns_per_case must be positive")

    rng = random.Random(seed)
    cases: Dict[str, Dict[str, Any]] = {}
    material_counts = {name: 0 for name in ENCHANTABILITY}
    weapon_type_counts = {name: 0 for name in WEAPON_TYPES}
    weapon_enchants = {
        "gold": {"total": 0, "enchanted": 0},
        "diamond": {"total": 0, "enchanted": 0},
    }

    for golden in (False, True):
        variant = "golden" if golden else "ordinary"
        for size in range(3, 7):
            for difficulty, special in DIFFICULTIES.items():
                any_equipment = 0
                full_set = 0
                equipped_slots = 0
                enchanted_items = 0

                size_factor = 1.0 + (size - 3) * 0.12
                difficulty_factor = 0.65 + special
                variant_factor = 1.20 if golden else 1.0
                armor_difficulty = 0.35 + special * 0.75

                for _ in range(spawns_per_case):
                    spawn_slots = 0
                    armor_slots = 0

                    if rng.random() < BASE_WEAPON_CHANCE * size_factor * difficulty_factor:
                        material, weapon_type = _weapon(rng, golden)
                        material_counts[material] += 1
                        weapon_type_counts[weapon_type] += 1
                        spawn_slots += 1
                        is_enchanted = _enchanted(rng, material, special)
                        enchanted_items += int(is_enchanted)
                        if material in weapon_enchants:
                            weapon_enchants[material]["total"] += 1
                            weapon_enchants[material]["enchanted"] += int(is_enchanted)

                    for slot_factor in SLOT_FACTORS:
                        chance = (BASE_ARMOR_CHANCE * size_factor * armor_difficulty
                                  * slot_factor * variant_factor)
                        if rng.random() >= chance:
                            continue
                        material = _armor(rng, golden, size)
                        material_counts[material] += 1
                        spawn_slots += 1
                        armor_slots += 1
                        enchanted_items += int(_enchanted(rng, material, special))

                    any_equipment += int(spawn_slots > 0)
                    full_set += int(armor_slots == 4)
                    equipped_slots += spawn_slots

                key = f"{variant}_size_{size}_{difficulty}"
                cases[key] = {
                    "spawns": spawns_per_case,
                    "any_equipment": any_equipment,
                    "any_equipment_rate": _rate(any_equipment, spawns_per_case),
                    "full_set": full_set,
                    "full_set_rate": _rate(full_set, spawns_per_case),
                    "equipped_slots": equipped_slots,
                    "equipped_slots_per_spawn": _rate(equipped_slots, spawns_per_case),
                    "enchanted_items": enchanted_items,
                }

    def weapon_summary(material: str) -> Dict[str, Any]:
        counts = weapon_enchants[material]
        return {
            "total": counts["total"],
            "enchanted": counts["enchanted"],
            "enchanted_rate": _rate(counts["enchanted"], counts["total"]),
        }

    report: Dict[str, Any] = {
        "schema": 1,
        "seed": seed,
        "spawns_per_case": spawns_per_case,
        "constants": {
            "base_weapon_chance": BASE_WEAPON_CHANCE,
            "base_armor_chance": BASE_ARMOR_CHANCE,
            "equipment_drop_chance": EQUIPMENT_DROP_CHANCE,
        },
        "materials": sorted(name for name, count in material_counts.items() if count),
        "material_counts": material_counts,
        "weapon_types": sorted(name for name, count in weapon_type_counts.items() if count),
        "weapon_type_counts": weapon_type_counts,
        "gold_weapon": weapon_summary("gold"),
        "diamond_weapon": weapon_summary("diamond"),
        "ordinary_size_3": cases["ordinary_size_3_normal"],
        "golden_max": cases["golden_size_6_hard"],
        "cases": cases,
    }
    return report


def write_report(report: Dict[str, Any], output: Path = OUTPUT) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(report, indent=2, sort_keys=True) + "\n"
    temporary = output.with_suffix(output.suffix + ".tmp")
    temporary.write_text(payload, encoding="utf-8")
    temporary.replace(output)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=90641)
    parser.add_argument("--spawns-per-case", type=int, default=100_000)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args(argv)

    report = simulate(args.seed, args.spawns_per_case)
    if args.write:
        write_report(report)
    print(
        "SLIME_EQUIPMENT_SIM_PASS "
        f"cases={len(report['cases'])} spawns_per_case={args.spawns_per_case}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
