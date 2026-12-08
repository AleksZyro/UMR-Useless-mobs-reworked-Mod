"""Canonical Base-UMR mob catalogue and registry comparison."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
CATALOG_PATH = Path(__file__).with_name("core_mob_catalog.json")
MAIN_REGISTRY = Path("src/main/java/com/Momik/usless_mobs/registry/ModEntities.java")
EMBEDDED_REGISTRY = Path("src/main/mobs/endermite/java/net/mysith/registry/ModEntities.java")

MAIN_PATTERN = re.compile(
    r'RegistryObject<EntityType<[^>]+>>\s+\w+\s*=\s*ENTITY_TYPES\.register\("([^"]+)"'
)
EMBEDDED_PATTERN = re.compile(r'ENTITIES\.register\("([^"]+)"')
NON_GAMEPLAY = {"slime_spike", "scythe_item", "water_shot", "web_net"}   # projectiles / item entities, not mobs
REQUIRED_KEYS = {"id", "source_set", "track", "base_role", "base_drops"}
TRACKS = {"slime", "land", "water", "utility", "endermite", "boss_candidate"}
BASE_ROLES = {"hostile", "passive", "utility", "boss_candidate"}
SOURCE_SETS = {"main", "embedded_endermite"}


def parse_registered_mobs(root: Path = ROOT) -> set[str]:
    main_source = (root / MAIN_REGISTRY).read_text(encoding="utf-8")
    embedded_source = (root / EMBEDDED_REGISTRY).read_text(encoding="utf-8")
    main = set(MAIN_PATTERN.findall(main_source))
    embedded = set(EMBEDDED_PATTERN.findall(embedded_source))
    return (main | embedded) - NON_GAMEPLAY


def _validate_entry(entry: Any, index: int) -> dict[str, Any]:
    if not isinstance(entry, dict):
        raise ValueError(f"catalogue entry {index} must be an object")
    keys = set(entry)
    if keys != REQUIRED_KEYS:
        missing = sorted(REQUIRED_KEYS - keys)
        extra = sorted(keys - REQUIRED_KEYS)
        raise ValueError(f"catalogue entry {index} keys mismatch: missing={missing} extra={extra}")
    if not isinstance(entry["id"], str) or not entry["id"]:
        raise ValueError(f"catalogue entry {index} has invalid id")
    if entry["track"] not in TRACKS:
        raise ValueError(f"catalogue entry {entry['id']} has unknown track {entry['track']}")
    if entry["base_role"] not in BASE_ROLES:
        raise ValueError(f"catalogue entry {entry['id']} has unknown base_role {entry['base_role']}")
    if entry["source_set"] not in SOURCE_SETS:
        raise ValueError(f"catalogue entry {entry['id']} has unknown source_set {entry['source_set']}")
    drops = entry["base_drops"]
    if not isinstance(drops, list) or not all(isinstance(drop, str) and drop for drop in drops):
        raise ValueError(f"catalogue entry {entry['id']} has invalid base_drops")
    if len(drops) != len(set(drops)):
        raise ValueError(f"catalogue entry {entry['id']} has duplicate base_drops")
    return {
        "id": entry["id"],
        "source_set": entry["source_set"],
        "track": entry["track"],
        "base_role": entry["base_role"],
        "base_drops": list(drops),
    }


def load_catalog(path: Path = CATALOG_PATH, root: Path = ROOT) -> list[dict[str, Any]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, list):
        raise ValueError("mob catalogue root must be an array")
    entries = [_validate_entry(entry, index) for index, entry in enumerate(payload)]
    ids = [entry["id"] for entry in entries]
    duplicates = sorted({entity_id for entity_id in ids if ids.count(entity_id) > 1})
    if duplicates:
        raise ValueError(f"duplicate catalogue ids: {duplicates}")
    registered = parse_registered_mobs(root)
    catalogued = set(ids)
    if catalogued != registered:
        raise ValueError(
            "catalogue/registry mismatch: "
            f"missing={sorted(registered - catalogued)} extra={sorted(catalogued - registered)}"
        )
    return entries
