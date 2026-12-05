"""Collect every UMR mob for the Bestiarium showcase page.

Writes Modelle/Blockbench/bestiarium/ with data/mobs.json and per-mob assets
(geo, animation, texture, glowmask, own sounds). HP and hitbox are read from the Java
sources so the page shows the real values.

Usage: python tools/visual_qa/build_bestiary.py
"""
from __future__ import annotations

import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BB = ROOT / "Modelle" / "Blockbench"
OUT = BB / "bestiarium"
ASSETS = ROOT / "src/main/resources/assets/usless_mobs"
ENDERMITE = ROOT / "src/main/mobs/endermite"


def java_sources() -> dict[str, str]:
    files = list((ROOT / "src/main/java").rglob("*.java")) + list((ENDERMITE / "java").rglob("*.java"))
    return {f.stem: f.read_text(encoding="utf-8") for f in files}


SRC = java_sources()


# Entities whose size is not a literal in ModEntities (values from the verifier / state doc).
HITBOX_FALLBACK = {"corrupted_silverfish": [0.72, 0.50], "living_ocelot": [1.45, 0.90]}


def hitbox(entity_id: str) -> list[float] | None:
    if entity_id in HITBOX_FALLBACK:
        return HITBOX_FALLBACK[entity_id]
    for text in ((ROOT / "src/main/java/com/Momik/usless_mobs/registry/ModEntities.java").read_text(encoding="utf-8"),
                 (ENDERMITE / "java/net/mysith/registry/ModEntities.java").read_text(encoding="utf-8")):
        m = re.search(rf'register\("{entity_id}",[^;]*?\.sized\(([\d.]+)F,\s*([\d.]+)F\)', text, re.S)
        if m:
            return [float(m.group(1)), float(m.group(2))]
    return None


# Mobs that keep their vanilla base class's health (no MAX_HEALTH of their own).
VANILLA_HEALTH = {"HelpingAllayEntity": 20.0}


def health(entity_class: str) -> float | None:
    src = SRC.get(entity_class, "")
    m = re.search(r"Attributes\.MAX_HEALTH,\s*([\w.]+?)D?\)", src)
    if m:
        value = m.group(1)
        if re.fullmatch(r"[\d.]+", value):
            return float(value)
        const = re.search(r"" + re.escape(value) + r"\s*=\s*([\d.]+)D?\s*;", src)  # e.g. MAX_HEALTH = 180.0D
        if const:
            return float(const.group(1))
    return VANILLA_HEALTH.get(entity_class)


# entity id -> (asset id, entity class, base clip)
MOBS = {
    "web_cave_spider": ("web_cave_spider", "WebCaveSpiderEntity", "idle"),
    "living_squid": ("living_squid", "LivingSquidEntity", "idle"),
    "living_glow_squid": ("living_glow_squid", "LivingGlowSquidEntity", "idle"),
    "giant_squid": ("giant_squid", "GiantSquidEntity", "idle"),
    "giant_glow_squid": ("giant_glow_squid", "GiantGlowSquidEntity", "idle"),
    "octopus": ("octopus", "OctopusEntity", "idle"),
    "living_bat": ("living_bat", "LivingBatEntity", "idle"),
    "living_ocelot": ("living_ocelot", "LivingOcelotEntity", "idle"),
    "living_polar_bear": ("living_polar_bear", "LivingPolarBearEntity", "idle"),
    "living_axolotl": ("living_axolotl", "LivingAxolotlEntity", "idle"),
    "rooted_husk": ("rooted_husk", "RootedHuskEntity", "idle"),
    "frost_stray": ("frost_stray", "FrostStrayEntity", "idle"),
    "coral_drowned": ("coral_drowned", "CoralDrownedEntity", "idle"),
    "helping_allay": ("helping_allay", "HelpingAllayEntity", "idle"),
    "witch_boss": ("witch_boss", "WitchBossEntity", "idle"),
    "living_boss": ("living_boss", "LivingBossEntity", "idle"),
    "void_reaper": ("void_reaper", "VoidReaperEntity", "idle"),
    "soul_endermite": ("soul_endermite", "SoulEndermite", "idle"),
    "king_schleim": ("king_slime", "KingSlimeEntity", "idle"),
    "celestial_slime": ("celestial_slime", "CelestialSlimeEntity", "idle"),
}

EXTRA_META = {
    "web_cave_spider": {
        "name": "Webbed Cave Spider", "name_de": "Netz-Höhlenspinne", "faction": "Living",
        "summary": "Höhlenspinne mit eingesponnenem Hinterleib: verschiesst lähmende Netze und legt Netzfallen unter ihre Beute.",
        "abilities": ["Netzschuss: Langsamkeit IV, Schwäche, Abbaulähmung", "Netzfalle als Wolke am Boden",
                      "Giftbiss der Höhlenspinne", "Wird schneller, wenn sie an Wänden hängt"],
        "triggers": ["web_cast"]},
    "corrupted_silverfish": {
        "name": "Corrupted Silverfish", "name_de": "Verderbter Silberfisch", "faction": "Void",
        "summary": "Kristallverseuchter Silberfisch-Boss mit Rückenstacheln: springt Ziele an, entlädt Kristall-Novas und flieht durch Wände.",
        "abilities": ["Kristallsprung (Lunge)", "Kristall-Nova", "Ausbruch aus Engstellen (Escape)", "Eigene Kristallpartikel"],
        "triggers": []},
}

VANILLA_SOUNDS = {
    "web_cave_spider": "entity.spider.* + block.wool.place", "living_polar_bear": "entity.polar_bear.*",
    "living_bat": "entity.bat.*", "rooted_husk": "entity.husk.*", "frost_stray": "entity.stray.* + entity.skeleton.shoot",
    "coral_drowned": "entity.drowned.*_water + item.trident.riptide", "helping_allay": "block.amethyst_block.* + block.beacon.*",
}


def copy(src: Path, name: str) -> str | None:
    if not src.exists():
        return None
    (OUT / "assets").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, OUT / "assets" / name)
    return f"assets/{name}"


def vanilla_slime_geo(identifier: str) -> dict:
    """Vanilla SlimeModel + SlimeOuterLayer as Bedrock geometry (64x32)."""
    return {"format_version": "1.12.0", "minecraft:geometry": [{
        "description": {"identifier": identifier, "texture_width": 64, "texture_height": 32},
        "bones": [{"name": "root", "pivot": [0, 0, 0]},
                  {"name": "inner", "parent": "root", "pivot": [0, 0, 0], "cubes": [
                      {"origin": [-3, 1, -3], "size": [6, 6, 6], "uv": [0, 16]},
                      {"origin": [-3.3, 4, -3.5], "size": [2, 2, 2], "uv": [32, 0]},
                      {"origin": [1.3, 4, -3.5], "size": [2, 2, 2], "uv": [32, 4]},
                      {"origin": [0, 2, -3.5], "size": [1, 1, 1], "uv": [32, 8]}]},
                  {"name": "outer", "parent": "root", "pivot": [0, 0, 0], "cubes": [
                      {"origin": [-4, 0, -4], "size": [8, 8, 8], "uv": [0, 0]}]}]}]}


def main() -> None:
    if OUT.exists():
        shutil.rmtree(OUT / "assets", ignore_errors=True)
    OUT.mkdir(parents=True, exist_ok=True)
    mobs = []
    for entity_id, (asset, cls, base) in MOBS.items():
        meta_path = BB / asset / f"{asset}.meta.json"
        meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
        meta.update(EXTRA_META.get(entity_id, {}))
        tex = "king_slime_geo" if asset == "king_slime" else asset
        anim_path = ASSETS / "animations" / f"{asset}.animation.json"
        clips = sorted(k.rsplit(".", 1)[1] for k in json.loads(anim_path.read_text(encoding="utf-8"))["animations"])
        render_scale = meta.get("scale", 1.0)
        if asset == "web_cave_spider":
            render_scale = 0.7
        mobs.append({
            "id": entity_id, "asset": asset, "name": meta.get("name", entity_id), "name_de": meta.get("name_de", ""),
            "faction": meta.get("faction", "Living"), "summary": meta.get("summary", ""),
            "abilities": meta.get("abilities", []), "triggers": meta.get("triggers", []),
            "clips": clips, "base": base, "walk": next((c for c in ("walk", "float_walk", "move", "jump") if c in clips), None),
            "scale": render_scale, "hp": health(cls), "hitbox": hitbox(entity_id),
            "geo": copy(ASSETS / "geo" / f"{asset}.geo.json", f"{asset}.geo.json"),
            "anim": copy(anim_path, f"{asset}.animation.json"),
            "texture": copy(ASSETS / "textures/entity" / f"{tex}.png", f"{tex}.png"),
            "glow": copy(ASSETS / "textures/entity" / f"{tex}_glowmask.png", f"{tex}_glowmask.png"),
            "crown": copy(ASSETS / "textures/entity/king_slime_crown.png", "king_slime_crown.png") if asset == "king_slime" else None,
            "crown_size": 256 if asset == "king_slime" else None,
            "sounds": [], "vanilla_sounds": VANILLA_SOUNDS.get(entity_id),
        })
    # Corrupted Silverfish (approved V07 geometry, V08 animation, V06 texture)
    em = ENDERMITE / "resources/assets/usless_mobs"
    sf = {"id": "corrupted_silverfish", "asset": "corrupted_silverfish", **EXTRA_META["corrupted_silverfish"],
          "base": "idle", "walk": "walk", "scale": 0.9, "hp": health("CorruptedSilverfishEntity"),
          "hitbox": hitbox("corrupted_silverfish"),
          "geo": copy(em / "geo/silverfish_v07.geo.json", "corrupted_silverfish.geo.json"),
          "anim": copy(em / "animations/silverfish_v08.animation.json", "corrupted_silverfish.animation.json"),
          "texture": copy(em / "textures/entity/silverfish_v06.png", "corrupted_silverfish.png"),
          "glow": None, "crown": None, "sounds": [], "vanilla_sounds": None}
    sf["clips"] = sorted(k.rsplit(".", 1)[1] for k in json.loads((OUT / sf["anim"]).read_text(encoding="utf-8"))["animations"])
    mobs.insert(0, sf)
    # Vanilla-renderer slimes: synthesised vanilla layout
    for entity_id, name, name_de, faction, summary in (
            ("blauer_schleim", "Blue Slime", "Blauer Schleim", "Slime", "Türkiser Schleim; seltene Goldvariante (Goldener Schleim) trägt Ausrüstung."),
            ("goldener_schleim", "Golden Slime", "Goldener Schleim", "Slime", "Seltene Goldvariante des blauen Schleims (6 %): leuchtende Aura, droppt goldene Schleimbälle und Goldnuggets, trägt Ausrüstung."),
            ("ender_schleim", "Ender Slime", "Enderschleim", "Void", "Violetter Schleim, der sich wie ein Enderman wegteleportiert.")):
        geo_name = f"{entity_id}.geo.json"  # the golden slime is a variant entity of blauer_schleim
        (OUT / "assets").mkdir(parents=True, exist_ok=True)
        (OUT / "assets" / geo_name).write_text(json.dumps(vanilla_slime_geo(f"geometry.{entity_id}")), encoding="utf-8")
        mobs.append({"id": entity_id, "asset": entity_id, "name": name, "name_de": name_de, "faction": faction,
                     "summary": summary, "abilities": ["Springt und teilt sich beim Tod", "Vanilla-Slime-Renderer, neue Textur"],
                     "triggers": [], "clips": [], "base": None, "walk": None, "scale": 2.0,
                     "hp": None, "hitbox": hitbox("blauer_schleim" if entity_id == "goldener_schleim" else entity_id), "geo": f"assets/{geo_name}", "anim": None,
                     "texture": copy(ASSETS / "textures/entity" / f"{entity_id}.png", f"{entity_id}.png"),
                     "glow": None, "crown": None, "sounds": [], "vanilla_sounds": "entity.slime.*",
                     "variant_texture": copy(ASSETS / "textures/entity/goldener_schleim.png", "goldener_schleim.png") if entity_id == "blauer_schleim" else None})
    sound_folder = {"ender_schleim": "ender_slime", "king_schleim": "king_slime", "living_polar_bear": "polar_bear",
                    "giant_glow_squid": "giant_squid"}  # re-pitched giant squid files (sounds.json)  # bestiary id -> sounds/entity/<folder>
    for mob in mobs:
        folder = ASSETS / "sounds/entity" / sound_folder.get(mob["id"], mob["id"])
        # every own sound event of the mob (first variant), so Andrin can listen to all of them here
        for src in sorted(folder.glob("*_1.ogg")) if folder.is_dir() else []:
            snd = src.stem
            rel = copy(src, f"{mob['id']}_{snd}.ogg")
            if rel:
                mob["sounds"].append({"label": snd.rsplit("_", 1)[0], "file": rel})
    (OUT / "data").mkdir(exist_ok=True)
    (OUT / "data/mobs.json").write_text(json.dumps(mobs, indent=1, ensure_ascii=False), encoding="utf-8")
    size = sum(f.stat().st_size for f in (OUT / "assets").iterdir())
    print(f"{len(mobs)} mobs, {len(list((OUT / 'assets').iterdir()))} files, {size // 1024} KB")
    for m in mobs:
        print(f"  {m['id']:22} hp={m['hp']} hitbox={m['hitbox']} clips={len(m['clips'])} sounds={len(m['sounds'])}")


if __name__ == "__main__":
    main()
