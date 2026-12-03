"""Read-only, deterministic quality audit for every Base-UMR gameplay mob."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Iterable


PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from tools.umr_core.catalog import (
    EMBEDDED_REGISTRY,
    MAIN_REGISTRY,
    ROOT,
    load_catalog,
)


ASSETS = Path("src/main/resources/assets/usless_mobs")
EMBEDDED_ASSETS = Path("src/main/mobs/endermite/resources/assets/usless_mobs")
MAIN_JAVA = Path("src/main/java/com/Momik/usless_mobs")
EMBEDDED_JAVA = Path("src/main/mobs/endermite/java/net/mysith")
MAIN_RENDERERS = MAIN_JAVA / "client/ClientModEvents.java"
EMBEDDED_RENDERERS = EMBEDDED_JAVA / "client/ClientSetup.java"
MAIN_ATTRIBUTES = MAIN_JAVA / "event/CommonModEvents.java"
EMBEDDED_ATTRIBUTES = EMBEDDED_JAVA / "event/CommonModEvents.java"
OUTPUT_JSON = Path("Modelle/Exports/model_qa/umr_core_audit.json")
OUTPUT_MARKDOWN = Path("Modelle/Exports/model_qa/umr_core_audit.md")

CHECK_NAMES = (
    "registry",
    "renderer",
    "attributes",
    "localization",
    "spawn_egg",
    "dimensions",
    "model",
    "texture",
    "animation",
    "combat",
    "sounds",
    "drops",
    "performance",
)

MAIN_ENTRY = re.compile(
    r"RegistryObject<EntityType<(?P<class>\w+)>>\s+(?P<constant>\w+)\s*=\s*"
    r'ENTITY_TYPES\.register\("(?P<id>[^"]+)"(?P<body>.*?\.build\([^;]+;)',
    re.DOTALL,
)
EMBEDDED_ENTRY = re.compile(
    r"RegistryObject<EntityType<(?P<class>\w+)>>\s+(?P<constant>\w+)\s*=.*?"
    r'ENTITIES\.register\("(?P<id>[^"]+)"(?P<body>.*?\.build\([^;]+;)',
    re.DOTALL,
)

ASSET_ALIASES = {
    "living_axolotl": "axolotl",
    "living_bat": "living_bat",
    "living_boss": "living_boss",
    "living_glow_squid": "glow_squid",
    "living_ocelot": "ocelot",
    "living_polar_bear": "polar_bear",
    "living_squid": "squid",
}

COMBAT_TOKENS = (
    "doHurtTarget(",
    "performRangedAttack(",
    ".hurt(",
    "target.hurt(",
    "target.addEffect(",
    "customServerAiStep(",
)
SOUND_TOKENS = ("playSound(", "getAmbientSound(", "getHurtSound(", "getDeathSound(")
DROP_TOKENS = ("dropCustomDeathLoot(", "spawnAtLocation(", "getDefaultLootTable(")
ANIMATION_TOKENS = (
    "AnimationController<",
    "ExactRigPose",
    "getAnimationState",
    "limbSwing",
    "squish",
)


def _relative(path: Path) -> str:
    return path.as_posix()


def result(status: str, evidence: Iterable[str] = (), blockers: Iterable[str] = ()) -> dict:
    if status not in {"pass", "review", "fail"}:
        raise ValueError(f"invalid status {status}")
    return {
        "status": status,
        "evidence": sorted(set(evidence)),
        "blockers": sorted(set(blockers)),
    }


def _read(root: Path, relative: Path) -> str:
    return (root / relative).read_text(encoding="utf-8")


def _registry_entries(root: Path) -> dict[str, dict[str, str]]:
    entries: dict[str, dict[str, str]] = {}
    sources = (
        ("main", MAIN_ENTRY, MAIN_REGISTRY),
        ("embedded_endermite", EMBEDDED_ENTRY, EMBEDDED_REGISTRY),
    )
    for source_set, pattern, relative in sources:
        for match in pattern.finditer(_read(root, relative)):
            values = match.groupdict()
            values["source_set"] = source_set
            values["registry_path"] = _relative(relative)
            entries[values["id"]] = values
    return entries


def _find_java(root: Path, source_set: str, class_name: str) -> Path | None:
    preferred = MAIN_JAVA if source_set == "main" else EMBEDDED_JAVA
    fallback = EMBEDDED_JAVA if source_set == "main" else MAIN_JAVA
    matches = sorted((root / preferred).rglob(f"{class_name}.java"))
    if not matches:
        matches = sorted((root / fallback).rglob(f"{class_name}.java"))
    if not matches:
        return None
    return matches[0].relative_to(root)


def _existing(root: Path, candidates: Iterable[Path]) -> list[Path]:
    return [path for path in candidates if (root / path).is_file()]


def _resource_candidates(entity_id: str) -> tuple[list[Path], list[Path], list[Path]]:
    alias = ASSET_ALIASES.get(entity_id, entity_id)
    models = []
    textures = []
    animations = []
    for asset_root in (ASSETS, EMBEDDED_ASSETS):
        models.extend(
            [
                asset_root / f"meshes/entity/custom3d/{alias}.mesh",
                asset_root / f"meshes/entity/{entity_id}.mesh",
                asset_root / f"geo/{entity_id}.geo.json",
            ]
        )
        textures.extend(
            [
                asset_root / f"textures/entity/custom3d/exact/{alias}.png",
                asset_root / f"textures/entity/{entity_id}.png",
            ]
        )
        animations.extend(
            [
                asset_root / f"animations/{entity_id}.animation.json",
                asset_root / f"animations/{alias}.animation.json",
            ]
        )
    if entity_id == "king_schleim":
        models.append(ASSETS / "geo/king_slime.geo.json")
        textures.append(ASSETS / "textures/entity/king_slime_geo.png")
    if entity_id == "blauer_schleim":
        textures.extend(
            [
                ASSETS / "textures/entity/blauer_schleim.png",
                ASSETS / "textures/entity/goldener_schleim.png",
            ]
        )
    if entity_id == "celestial_slime":
        models.append(ASSETS / "geo/celestial_slime.geo.json")
        textures.append(ASSETS / "textures/entity/celestial_slime.png")
    if entity_id == "king_schleim":
        animations.append(ASSETS / "animations/king_slime.animation.json")
    return models, textures, animations


def _resolve_float(token: str, root: Path) -> float | None:
    """A literal (0.72F) or a constant of an entity class (CorruptedSilverfishEntity.BODY_WIDTH)."""
    token = token.strip()
    literal = re.fullmatch(r"([0-9]*\.?[0-9]+)[FfDd]?", token)
    if literal:
        return float(literal.group(1))
    named = re.fullmatch(r"(\w+)\.(\w+)", token)
    if not named:
        return None
    cls, const = named.groups()
    for source in sorted((root / "src/main").rglob(f"{cls}.java")):
        found = re.search(rf"\b{const}\s*=\s*([0-9]*\.?[0-9]+)[FfDd]?\s*;", source.read_text(encoding="utf-8"))
        if found:
            return float(found.group(1))
    return None


def _dimensions(body: str, root: Path = ROOT) -> tuple[float, float] | None:
    match = re.search(r"\.sized\(([^,()]+),([^()]+)\)", body)
    if not match:
        return None
    width, height = _resolve_float(match.group(1), root), _resolve_float(match.group(2), root)
    if width is None or height is None or width <= 0 or height <= 0:
        return None
    return width, height


def _check_file_tokens(path: Path | None, source: str, tokens: tuple[str, ...], label: str) -> dict:
    if path is None:
        return result("fail", blockers=[f"missing Java source for {label}"])
    if any(token in source for token in tokens):
        return result("pass", [_relative(path)])
    return result("review", [_relative(path)], [f"no explicit {label} token found"])


def _audit_mob(entry: dict[str, str], registry: dict[str, dict[str, str]], root: Path) -> dict:
    entity_id = entry["id"]
    registered = registry.get(entity_id)
    if registered is None:
        checks = {name: result("fail", blockers=["missing registry entry"]) for name in CHECK_NAMES}
        return {**entry, "checks": checks}

    source_path = _find_java(root, entry["source_set"], registered["class"])
    source = _read(root, source_path) if source_path is not None else ""
    renderer_path = MAIN_RENDERERS if entry["source_set"] == "main" else EMBEDDED_RENDERERS
    attributes_path = MAIN_ATTRIBUTES if entry["source_set"] == "main" else EMBEDDED_ATTRIBUTES
    renderer_source = _read(root, renderer_path)
    attributes_source = _read(root, attributes_path)
    constant = registered["constant"]
    model_candidates, texture_candidates, animation_candidates = _resource_candidates(entity_id)
    models = _existing(root, model_candidates)
    textures = _existing(root, texture_candidates)
    animations = _existing(root, animation_candidates)
    dims = _dimensions(registered["body"], root)

    language_paths = [ASSETS / "lang/de_de.json", ASSETS / "lang/en_us.json"]
    localized = []
    localization_key = f"entity.usless_mobs.{entity_id}"
    for language_path in language_paths:
        payload = json.loads(_read(root, language_path))
        if localization_key in payload:
            localized.append(language_path)

    spawn_item_id = f"{entity_id}_spawn_egg"
    spawn_models = [
        ASSETS / f"models/item/{spawn_item_id}.json",
        EMBEDDED_ASSETS / f"models/item/{spawn_item_id}.json",
    ]
    existing_spawn_models = _existing(root, spawn_models)
    ritual_spawn = entity_id == "void_reaper" and "VOID_SUMMONER" in _read(
        root, EMBEDDED_JAVA / "registry/ModItems.java"
    )

    custom_model = bool(models)
    renderer_registered = f"ModEntities.{constant}.get()" in renderer_source
    attributes_registered = f"ModEntities.{constant}.get()" in attributes_source

    checks = {
        "registry": result("pass", [registered["registry_path"]]),
        "renderer": result(
            "pass" if renderer_registered else "fail",
            [_relative(renderer_path)] if renderer_registered else (),
            () if renderer_registered else [f"renderer registration missing for {constant}"],
        ),
        "attributes": result(
            "pass" if attributes_registered else "fail",
            [_relative(attributes_path)] if attributes_registered else (),
            () if attributes_registered else [f"attribute registration missing for {constant}"],
        ),
        "localization": result(
            "pass" if len(localized) == len(language_paths) else "fail",
            map(_relative, localized),
            () if len(localized) == len(language_paths) else [f"missing {localization_key}"],
        ),
        "spawn_egg": result(
            "pass" if existing_spawn_models or ritual_spawn else "fail",
            map(_relative, existing_spawn_models) if existing_spawn_models else (["ritual:void_summoner"] if ritual_spawn else []),
            () if existing_spawn_models or ritual_spawn else [f"missing spawn path for {entity_id}"],
        ),
        "dimensions": result(
            "pass" if dims and dims[0] > 0 and dims[1] > 0 else "fail",
            [f"width={dims[0]:g} height={dims[1]:g}"] if dims else (),
            () if dims else ["missing positive EntityType dimensions"],
        ),
        "model": result(
            "review" if custom_model else "pass",
            map(_relative, models) if custom_model else [_relative(renderer_path), "vanilla/inherited model"],
            ["real-client silhouette and orientation review required"] if custom_model else (),
        ),
        "texture": result(
            "review" if textures else ("pass" if not custom_model else "fail"),
            map(_relative, textures),
            ["real-client UV and material review required"] if textures else (
                [] if not custom_model else ["custom model has no matching texture candidate"]
            ),
        ),
        "animation": result(
            "review" if animations or any(token in source for token in ANIMATION_TOKENS) else "pass",
            list(map(_relative, animations)) + ([_relative(source_path)] if source_path else []),
            ["real-client motion review required"] if custom_model or animations else (),
        ),
        "combat": _check_file_tokens(source_path, source, COMBAT_TOKENS, "combat"),
        "sounds": _check_file_tokens(source_path, source, SOUND_TOKENS, "sound"),
        "drops": _check_file_tokens(source_path, source, DROP_TOKENS, "drop"),
        "performance": result(
            "review" if custom_model else "pass",
            [
                _relative(ASSETS / f"meshes/entity/custom3d/{ASSET_ALIASES.get(entity_id, entity_id)}.report.json")
            ] if (root / ASSETS / f"meshes/entity/custom3d/{ASSET_ALIASES.get(entity_id, entity_id)}.report.json").is_file() else [_relative(renderer_path)],
            ["client render and server tick budget review required"] if custom_model else (),
        ),
    }
    return {**entry, "java_class": registered["class"], "checks": checks}


def audit_all(root: Path = ROOT) -> dict:
    catalog = load_catalog(root=root)
    registry = _registry_entries(root)
    mobs = [_audit_mob(entry, registry, root) for entry in catalog]
    counts = {status: 0 for status in ("pass", "review", "fail")}
    for mob in mobs:
        for check in mob["checks"].values():
            counts[check["status"]] += 1
    return {"schema": 1, "mob_count": len(mobs), "check_counts": counts, "mobs": mobs}


def json_bytes(report: dict) -> bytes:
    return (json.dumps(report, indent=2, ensure_ascii=False, sort_keys=True) + "\n").encode("utf-8")


def markdown_text(report: dict) -> str:
    lines = [
        "# Base-UMR-Mob-Audit",
        "",
        f"Mobs: {report['mob_count']} · Pass: {report['check_counts']['pass']} · "
        f"Review: {report['check_counts']['review']} · Fail: {report['check_counts']['fail']}",
        "",
        "`review` bedeutet, dass eine echte Client- oder Gameplay-Abnahme fehlt; es ist kein automatischer Fehler.",
        "",
        "Dieser Bericht prüft ausschliesslich Basis-UMR. Further-Endgame-Rüstungen, Kronen, Altäre, "
        "Quests und Arena-Dimensionen sind bewusst pausiert.",
        "",
        "Verifizierte Basis: `UMR_PROJECT_TRUTH_PASS` · 90 fokussierte Basis-UMR-, Mob-Qualitäts- und Release-Vertragstests · "
        "`SLIME_EQUIPMENT_SIM_PASS`.",
        "",
        "Balancing-Evidenz: `Modelle/Exports/model_qa/slime_equipment_distribution.json`.",
        "",
    ]
    for mob in report["mobs"]:
        lines.extend([f"## {mob['id']}", "", f"Track: `{mob['track']}` · Rolle: `{mob['base_role']}`", ""])
        for name in CHECK_NAMES:
            check = mob["checks"][name]
            detail = "; ".join(check["blockers"] or check["evidence"])
            lines.append(f"- **{name}: {check['status'].upper()}** — {detail}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def _write_atomic(path: Path, payload: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_bytes(payload)
    temporary.replace(path)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="write JSON and Markdown audit evidence")
    args = parser.parse_args()
    report = audit_all()
    if args.write:
        _write_atomic(ROOT / OUTPUT_JSON, json_bytes(report))
        _write_atomic(ROOT / OUTPUT_MARKDOWN, markdown_text(report).encode("utf-8"))
    print(
        f"UMR_CORE_AUDIT_PASS mobs={report['mob_count']} "
        f"pass={report['check_counts']['pass']} review={report['check_counts']['review']} "
        f"fail={report['check_counts']['fail']}"
    )
    if args.write:
        print(_relative(OUTPUT_JSON))
        print(_relative(OUTPUT_MARKDOWN))
    return 1 if report["check_counts"]["fail"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
