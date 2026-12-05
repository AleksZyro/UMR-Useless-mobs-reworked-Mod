"""Build the Arsenal viewer data: python tools/visual_qa/build_arsenal.py

Companion to build_bestiary.py for weapons, tools, armour and blocks. Everything comes from the mod itself:
- item/block models (Java JSON elements, item/generated sprites, GeckoLib geo for scythes and talismans),
- worn armour shapes parsed from the Java model classes (WornTruePathArmorModel, KingCrownWornModel) or the
  vanilla humanoid armour mesh for items without a custom model,
- the real in-game numbers from run-gametest/umr_item_stats.json (written by ItemStatsGameTests during
  ./gradlew runGameTestServer), names and tooltips from the de_de/en_us lang files.

Output: Modelle/Blockbench/arsenal/data/items.json and the referenced files in Modelle/Blockbench/arsenal/assets/.
The page itself is Modelle/Blockbench/arsenal/index.html (hand written, not generated).
"""
from __future__ import annotations

import json
import math
import re
import shutil
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
NS = "usless_mobs"
RES = [ROOT / "src/main/resources/assets" / NS, ROOT / "src/main/mobs/endermite/resources/assets" / NS]
JAVA = ROOT / "src/main/java/com/Momik/usless_mobs"
OUT = ROOT / "Modelle/Blockbench/arsenal"
STATS = ROOT / "run-gametest/umr_item_stats.json"

WEAPON_CLASSES = {"SlimeCoreSwordItem", "NetheriteSlimeCoreSwordItem", "UpgradedSlimeCoreSwordItem", "TruePathSwordItem",
                  "ScytheItem", "BalanceScytheItem", "VoidboundScytheItem", "CelestialScytheItem", "LivingScytheItem",
                  "TrueLivingAxeItem", "PathTalismanItem", "ShieldItem"}
TOOL_CLASSES = {"AxeItem", "PickaxeItem", "ShovelItem", "HoeItem"}
JEWELRY_CLASSES = {"PathCrownItem", "BearclawNecklaceItem", "AwakenedBearclawNecklaceItem"}
SLOT_ORDER = {"head": 0, "chest": 1, "legs": 2, "feet": 3}
GEO_ITEMS = {  # builtin/entity items -> GeckoLib model (ScytheModel / TalismanModel)
    **{s: (f"geo/{s}.geo.json", f"textures/item/{s}.png") for s in
       ("sith_scythe", "voidbound_scythe", "celestial_scythe", "living_scythe", "balance_scythe")},
    **{t: (f"geo/{t}.geo.json", f"textures/item/{t}_geo.png") for t in
       ("void_talisman", "celestial_talisman", "living_talisman")},
}


def find(rel: str) -> Path | None:
    for base in RES:
        p = base / rel
        if p.exists():
            return p
    return None


def load_json(rel: str) -> dict:
    p = find(rel)
    if p is None:
        raise FileNotFoundError(rel)
    return json.loads(p.read_text(encoding="utf-8"))


copied: dict[tuple, str] = {}
PROPOSAL_JAVA = None  # WornTruePathArmorModel.java written by build_true_path_worn.py --out-dir beside the proposal
PREFIX = ""   # "proposal__" while a proposal (candidate resources, not in the game yet) is being collected


def asset(rel: str) -> str | None:
    """Copy a mod resource into the arsenal assets and return its page path (None if missing)."""
    if (PREFIX, rel) in copied:
        return copied[(PREFIX, rel)]
    src = find(rel)
    if src is None:
        return None
    name = PREFIX + rel.replace("textures/", "").replace("/", "__")
    dst = OUT / "assets" / name
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dst)
    copied[(PREFIX, rel)] = "assets/" + name
    return copied[(PREFIX, rel)]


def texture(ref: str) -> dict | None:
    """'usless_mobs:item/x' -> {src, frames} (frames > 1 for animated .mcmeta strips). Vanilla refs -> None."""
    ns, _, path = ref.partition(":") if ":" in ref else ("minecraft", "", ref)
    if ns != NS:
        return None
    rel = f"textures/{path}.png"
    src = asset(rel)
    if src is None:
        return None
    w, h = Image.open(find(rel)).size
    frames = h // w if find(rel + ".mcmeta") and h > w else 1
    return {"src": src, "w": w, "h": h, "frames": frames}


# ---------- item / block models ----------
def cube(frm, to, tex, faces=("north", "south", "east", "west", "up", "down")):
    return {"from": frm, "to": to, "faces": {f: {"texture": tex} for f in faces}}


def flatten_composite(model: dict) -> dict:
    """forge:composite -> one element list; children with render_type ...:end_portal are marked portal=True."""
    if model.get("loader") != "forge:composite":
        return model
    out = {k: v for k, v in model.items() if k not in ("loader", "children")}
    out["textures"] = dict(model.get("textures", {}))
    out["elements"] = []
    children = model["children"].values() if isinstance(model["children"], dict) else model["children"]
    for child in children:
        for k, v in child.get("textures", {}).items():
            out["textures"].setdefault(k, v)
        portal = str(child.get("render_type", "")).endswith("end_portal")
        for el in child.get("elements", []):
            out["elements"].append({**el, "portal": True} if portal else el)
    return out


def resolve_model(ref: str) -> dict:
    """Follow the parent chain; return {kind, elements?, textures, layers?, display, texture_size?}."""
    textures: dict[str, str] = {}
    display: dict = {}
    elements = None
    ref = ref if ":" in ref else "minecraft:" + ref
    while True:
        ns, path = ref.split(":", 1)
        if ns == NS:
            data = flatten_composite(load_json(f"models/{path}.json"))
            for k, v in data.get("textures", {}).items():
                textures.setdefault(k, v)
            for k, v in data.get("display", {}).items():
                display.setdefault(k, v)
            if data.get("loader") == "forge:separate_transforms":
                base = flatten_composite(data["base"])
                for k, v in base.get("textures", {}).items():
                    textures.setdefault(k, v)
                for k, v in base.get("display", {}).items():
                    display.setdefault(k, v)
                out = {"kind": "elements", "elements": base["elements"], "textures": textures, "display": display}
                gui = data.get("perspectives", {}).get("gui")
                if gui:
                    out["gui"] = gui.get("textures", {}).get("layer0")
                return out
            if elements is None and "elements" in data:
                elements = data["elements"]
            parent = data.get("parent")
            if parent is None:
                return {"kind": "elements", "elements": elements or [], "textures": textures, "display": display}
            ref = parent if ":" in parent else "minecraft:" + parent
            if ref == "minecraft:builtin/entity" or parent == "builtin/entity":
                return {"kind": "geo", "textures": textures, "display": display}
            continue
        # vanilla parents: only the shapes are rebuilt, vanilla textures are never shipped
        if elements is not None:
            return {"kind": "elements", "elements": elements, "textures": textures, "display": display}
        if path in ("item/generated", "item/handheld", "item/handheld_rod"):
            layers = [textures[f"layer{i}"] for i in range(5) if f"layer{i}" in textures]
            return {"kind": "generated", "layers": layers, "textures": textures, "display": display}
        if path == "block/cube_all":
            return {"kind": "elements", "elements": [cube([0, 0, 0], [16, 16, 16], "#all")], "textures": textures, "display": display}
        if path == "block/slime_block":  # vanilla: inner core plus translucent outer shell, both #texture
            return {"kind": "elements", "translucent": True, "textures": textures, "display": display,
                    "elements": [cube([3, 3, 3], [13, 13, 13], "#texture"), cube([0, 0, 0], [16, 16, 16], "#texture")]}
        raise ValueError(f"unsupported parent {ref}")


def resolve_tex(textures: dict, key: str, depth=0) -> str | None:
    v = textures.get(key.lstrip("#"))
    if v is None or depth > 8:
        return None
    return resolve_tex(textures, v, depth + 1) if v.startswith("#") else v


def model_payload(m: dict) -> dict:
    if m["kind"] == "generated":
        layers = [texture(t) for t in m["layers"]]
        return {"kind": "generated", "layers": [l for l in layers if l]}
    if m["kind"] == "elements":
        texmap = {}
        for el in m["elements"]:
            for face in el.get("faces", {}).values():
                key = face.get("texture", "")
                if key and key not in texmap:
                    ref = resolve_tex(m["textures"], key)
                    texmap[key] = texture(ref) if ref else None
        return {"kind": "elements", "elements": m["elements"], "textures": texmap, "translucent": m.get("translucent", False)}
    raise ValueError(m["kind"])


def geo_payload(item_id: str) -> dict:
    geo_rel, tex_rel = GEO_ITEMS[item_id]
    glow = tex_rel.replace(".png", "_glowmask.png")
    return {"kind": "geo", "geo": asset(geo_rel), "texture": asset(tex_rel), "glow": asset(glow) if find(glow) else None}


# ---------- worn armour (parsed from the Java model classes) ----------
NUM = re.compile(r"^-?\d+(\.\d+)?$")


def jnum(s: str) -> float:
    s = s.strip().replace("F", "").replace("f", "").replace("D", "").replace("(float)", "")
    s = s.replace("Math.PI", str(math.pi))
    if not re.fullmatch(r"[0-9eE.+\-*/() ]+", s):
        raise ValueError(f"not a numeric expression: {s!r}")
    return float(eval(s, {"__builtins__": {}}))  # arithmetic only, checked above


def split_args(s: str) -> list[str]:
    out, depth, cur = [], 0, ""
    for ch in s:
        if ch == "," and depth == 0:
            out.append(cur)
            cur = ""
            continue
        depth += ch == "("
        depth -= ch == ")"
        cur += ch
    out.append(cur)
    return [a.strip() for a in out if a.strip()]


def calls(chain: str):
    """Yield (name, argstring) for '.name(args)' in a builder chain, args may nest parentheses."""
    i = 0
    while True:
        m = re.compile(r"\.(\w+)\(").search(chain, i)
        if not m:
            return
        depth, j = 1, m.end()
        while depth:
            depth += {"(": 1, ")": -1}.get(chain[j], 0)
            j += 1
        yield m.group(1), chain[m.end():j - 1]
        i = j


def method_body(src: str, name: str) -> str:
    start = src.index(f"void {name}(PartDefinition root)")
    depth, i = 0, src.index("{", start)
    for j in range(i, len(src)):
        depth += {"{": 1, "}": -1}.get(src[j], 0)
        if depth == 0:
            return src[i + 1:j]
    raise ValueError(name)


def parse_parts(src: str, name: str) -> list[dict]:
    groups = []
    body = re.sub(r"//[^\n]*", "", method_body(src, name))
    for stmt in body.split(";"):
        m = re.search(r'root\.getChild\("(\w+)"\)\.addOrReplaceChild\("(\w+)",\s*CubeListBuilder\.create\(\)(.*),\s*PartPose\.(\w+)(\((.*)\))?\s*\)\s*$',
                      stmt.strip(), re.S)
        if not m:
            if "addOrReplaceChild" in stmt:
                raise ValueError(f"unparsed statement in {name}: {stmt.strip()[:160]}")
            continue
        base, child, chain, pose_kind, _, pose_args = m.groups()
        cubes, u, v, mirror = [], 0, 0, False
        for call, args in calls(chain):
            a = split_args(args)
            if call == "texOffs":
                u, v = int(jnum(a[0])), int(jnum(a[1]))
            elif call == "mirror":
                mirror = not a or a[0] == "true"
            elif call == "addBox":
                inf = 0.0
                if len(a) == 7:
                    dm = re.search(r"CubeDeformation\(([^)]*)\)", a[6])
                    inf = jnum(dm.group(1)) if dm else 0.0
                cubes.append({"uv": [u, v], "box": [jnum(x) for x in a[:6]], "inflate": inf, "mirror": mirror})
            else:
                raise ValueError(f"unknown builder call {call} in {name}")
        p = [jnum(x) for x in split_args(pose_args or "")]
        pose = {"ZERO": [0] * 6, "offset": p + [0, 0, 0], "offsetAndRotation": p, "rotation": [0, 0, 0] + p}[pose_kind]
        groups.append({"part": base, "name": child, "pose": pose, "cubes": cubes})
    return groups


def humanoid_base(deform: float) -> list[dict]:
    """HumanoidModel.createMesh(new CubeDeformation(deform), 0): the parts every armour model starts from."""
    def g(part, uv, box, inf, mirror=False):
        return {"part": part, "name": part, "pose": [0] * 6, "cubes": [{"uv": uv, "box": box, "inflate": inf, "mirror": mirror}]}
    return [g("head", [0, 0], [-4, -8, -4, 8, 8, 8], deform), g("hat", [32, 0], [-4, -8, -4, 8, 8, 8], deform + 0.5),
            g("body", [16, 16], [-4, 0, -2, 8, 12, 4], deform), g("right_arm", [40, 16], [-3, -2, -2, 4, 12, 4], deform),
            g("left_arm", [40, 16], [-1, -2, -2, 4, 12, 4], deform, True), g("right_leg", [0, 16], [-2, 0, -2, 4, 12, 4], deform),
            g("left_leg", [0, 16], [-2, 0, -2, 4, 12, 4], deform, True)]


VISIBLE = {"head": ["head", "hat"], "chest": ["body", "right_arm", "left_arm"], "legs": ["body", "right_leg", "left_leg"],
           "feet": ["right_leg", "left_leg"], "crown": ["head"], "crown_hat": ["head", "hat"]}
TRUE_METHODS = {
    "true_void": {"head": "addVoidHelmetDetails", "chest": "addVoidCrystalKnightDetails", "legs": "addVoidLegDetails", "feet": "addVoidBootDetails"},
    "true_celestial": {s: f"addCelestial{n}Details" for s, n in (("head", "Helmet"), ("chest", "Chest"), ("legs", "Leg"), ("feet", "Boot"))},
    "true_living": {s: f"addLiving{n}Details" for s, n in (("head", "Helmet"), ("chest", "Chest"), ("legs", "Leg"), ("feet", "Boot"))},
    "true_balance": {s: f"addBalance{n}Details" for s, n in (("head", "Helmet"), ("chest", "Chest"), ("legs", "Leg"), ("feet", "Boot"))},
}
VANILLA_WORN = {"living_crystal_helmet": "living_crystal_layer_1", "void_crystal_helmet": "void_crystal_layer_1",
                "living_root_boots": "living_root_layer_1", "schleimreaktor_brustpanzer": "schleimreaktor_layer_1",
                "corrupted_crystal_leggings": "corrupted_crystal_layer_2"}


def worn_payload(item_id: str, slot: str | None) -> dict | None:
    worn_java = JAVA / "client/WornTruePathArmorModel.java"
    if PREFIX and PROPOSAL_JAVA is not None and PROPOSAL_JAVA.exists():   # proposal geometry from the armour generator
        worn_java = PROPOSAL_JAVA
    worn_src = worn_java.read_text(encoding="utf-8")
    crown_src = (JAVA / "client/KingCrownWornModel.java").read_text(encoding="utf-8")

    rels = []

    def declared(src):   # UV size of the Java model; the PNG may be painted at a higher density (HD)
        m = re.search(r"LayerDefinition\.create\(mesh, (\d+), (\d+)\)", src)
        return (int(m.group(1)), int(m.group(2))) if m else None

    def tex(name, uv=None):
        rel = f"textures/models/armor/{name}.png"
        glow = f"textures/models/armor/{name}_glow.png"
        rels.extend([rel, glow])
        if find(rel) is None:
            return None, None
        w, h = uv or Image.open(find(rel)).size
        return {"src": asset(rel), "w": w, "h": h}, (asset(glow) if find(glow) else None)

    m = re.match(r"(true_void|true_celestial|true_living)_(helmet|chestplate|leggings|boots)$", item_id) or \
        re.match(r"(armor_of_balance)_(helmet|chestplate|leggings|boots)$", item_id)
    if m:
        key = "true_balance" if m.group(1) == "armor_of_balance" else m.group(1)
        layer = "_layer_2" if slot == "legs" else "_layer_1"
        name = "true_void_chestplate_layer_1" if item_id == "true_void_chestplate" else key + layer
        t, glow = tex(name, declared(worn_src))
        return {"_rels": rels, "texture": t, "glow": glow, "visible": VISIBLE[slot], "model": "WornTruePathArmorModel",
                "groups": humanoid_base(0.0) + parse_parts(worn_src, TRUE_METHODS[key][slot])}
    if item_id in ("true_crown", "royal_balance_crown"):
        t, glow = tex("true_balance_layer_1", declared(worn_src))
        return {"_rels": rels, "texture": t, "glow": glow, "visible": VISIBLE["crown_hat"], "model": "WornTruePathArmorModel (Krone)",
                "groups": humanoid_base(0.0) + parse_parts(worn_src, "addBalancedCrown")}
    if item_id in ("king_slime_krone", "netherite_kings_krone", "royal_void_crown", "royal_celestial_crown", "royal_living_crown"):
        t, glow = tex(item_id + "_worn", declared(crown_src))
        if t is None:
            return None
        how = "Curios-Kopfslot" if item_id.startswith("royal_") else "Helm"
        return {"_rels": rels, "texture": t, "glow": glow, "visible": VISIBLE["crown"], "model": f"KingCrownWornModel ({how})",
                "groups": parse_parts(crown_src, "addCrown")}
    if item_id in VANILLA_WORN:
        t, glow = tex(VANILLA_WORN[item_id], (64, 32))
        inner = slot == "legs"
        return {"_rels": rels, "texture": t, "glow": glow, "visible": VISIBLE[slot], "model": "Vanilla-Rüstungsmodell",
                "groups": humanoid_base(0.5 if inner else 1.0)}
    return None


# ---------- names, sets, stats ----------
def strip_codes(s: str) -> str:
    return re.sub("§.", "", s).strip()


def tooltip_lines(lang: dict, item_id: str, block: bool) -> list[str]:
    prefix = f"{'block' if block else 'item'}.{NS}.{item_id}."
    keys = [k for k in lang if k.startswith(prefix) and re.search(r"\.(tooltip|desc|lore)[\w.]*$", k[len(prefix) - 1:])]
    m = re.match(r"(true_void|true_celestial|true_living)_(helmet|chestplate|leggings|boots)$", item_id)
    if m:
        keys += [f"item.{NS}.true_path.{m.group(1)}.{s}" for s in ("tooltip", "set_bonus") if f"item.{NS}.true_path.{m.group(1)}.{s}" in lang]
    return [strip_codes(lang[k]) for k in sorted(set(keys), key=keys.index) if lang[k].strip() and "%s" not in lang[k]]


def set_of(item_id: str) -> str:
    rules = [("Balance", ("balance", "true_crown")), ("Leere", ("void", "sith")), ("Himmel", ("celestial", "god_king")),
             ("Leben", ("living", "root", "nature", "bear")), ("Verderbnis", ("corrupt",)), ("Schleim", ("schleim", "slime", "krone"))]
    for name, keys in rules:
        if any(k in item_id for k in keys):
            return name
    return "Andere"


ATTR_DE = {"minecraft:generic.attack_damage": "Angriffsschaden", "minecraft:generic.attack_speed": "Angriffstempo",
           "minecraft:generic.armor": "Rüstung", "minecraft:generic.armor_toughness": "Rüstungshärte",
           "minecraft:generic.knockback_resistance": "Rückstossresistenz", "minecraft:generic.max_health": "Max. Leben",
           "minecraft:generic.movement_speed": "Tempo", "forge:entity_reach": "Angriffsreichweite",
           "forge:block_reach": "Blockreichweite", "minecraft:generic.luck": "Glück", "forge:swim_speed": "Schwimmtempo"}


def stat_rows(stats: dict) -> list[list[str]]:
    rows = []
    for slot, mods in stats.get("modifiers", {}).items():
        sums: dict[tuple, float] = {}
        for mod in mods:
            key = (mod["attribute"], mod["operation"])
            sums[key] = sums.get(key, 0.0) + mod["amount"]
        for (attr, op), amount in sums.items():
            label = ATTR_DE.get(attr, attr.split(":")[-1].replace("generic.", "").replace("_", " "))
            if attr == "minecraft:generic.attack_damage" and op == "ADDITION":
                value = f"{1 + amount:g}"
            elif attr == "minecraft:generic.attack_speed" and op == "ADDITION":
                value = f"{4 + amount:.2f}".rstrip("0").rstrip(".")
            elif attr == "minecraft:generic.knockback_resistance":
                value = f"{amount * 10:g}" if amount else ""
            elif op == "ADDITION":
                value = (f"+{amount:g}" if amount > 0 else f"{amount:g}") if amount else ""
            else:
                value = f"{amount * 100:+g} %"
            if attr == "minecraft:generic.max_health" and amount:
                value += " (♥ " + f"{amount / 2:g}" + ")"
            if value:
                rows.append([label, value])
    if stats.get("durability"):
        rows.append(["Haltbarkeit", str(stats["durability"])])
    return rows


def category(item_id: str, st: dict) -> str | None:
    if st["block"]:
        return "bloecke"
    if st["class"] in WEAPON_CLASSES:
        return "waffen"
    if st["class"] in TOOL_CLASSES:
        return "werkzeuge"
    if st.get("armorSlot") or st["class"] in JEWELRY_CLASSES:
        return "ruestung"
    return None


TYPE_DE = {"ShieldItem": "Schild", "PathTalismanItem": "Talisman", "TrueLivingAxeItem": "Kampfaxt", "AxeItem": "Axt",
           "PickaxeItem": "Spitzhacke", "ShovelItem": "Schaufel", "HoeItem": "Hacke", "PathCrownItem": "Krone (Curios)",
           "BearclawNecklaceItem": "Halskette (Curios)", "AwakenedBearclawNecklaceItem": "Halskette (Curios)"}
SLOT_DE = {"head": "Helm", "chest": "Brustpanzer", "legs": "Hose", "feet": "Stiefel"}


def type_de(st: dict, item_id: str) -> str:
    if "Scythe" in st["class"]:
        return "Sense"
    if "Sword" in st["class"]:
        return "Schwert"
    if st.get("armorSlot"):
        return "Krone (Helmslot)" if ("krone" in item_id or "crown" in item_id) else SLOT_DE[st["armorSlot"]]
    if st["block"]:
        return "Block"
    return TYPE_DE.get(st["class"], st["class"])


def item_payload(item_id: str, st: dict):
    if item_id in GEO_ITEMS:
        return geo_payload(item_id), None
    ref = f"{NS}:{'block' if st['block'] else 'item'}/{item_id}"
    if st["block"]:
        state = load_json(f"blockstates/{item_id}.json")
        ref = next(iter(state["variants"].values()))["model"]
    resolved = resolve_model(ref)
    return model_payload(resolved), (texture(resolved["gui"]) if resolved.get("gui") else None)


def proposal_files(item_id: str) -> list[str]:
    rels = [f"models/item/{item_id}.json"]
    if item_id in GEO_ITEMS:
        rels += list(GEO_ITEMS[item_id])
    else:
        rels.append(f"textures/item/{item_id}_3d.png")
        rels.append(f"textures/item/{item_id}.png")   # shields, tools and icons paint straight from it
    return rels


def main() -> None:
    global PREFIX, PROPOSAL_JAVA
    proposal_root = None
    if "--proposal" in sys.argv:   # candidate resources (same layout as assets/usless_mobs) shown as "Vorschlag"
        proposal_root = Path(sys.argv[sys.argv.index("--proposal") + 1])
        PROPOSAL_JAVA = proposal_root / "WornTruePathArmorModel.java"
    if not STATS.exists():
        sys.exit(f"{STATS} fehlt: zuerst ./gradlew runGameTestServer --offline ausführen (ItemStatsGameTests).")
    stats = json.loads(STATS.read_text(encoding="utf-8"))
    lang_de = json.loads(find("lang/de_de.json").read_text(encoding="utf-8"))
    lang_en = json.loads(find("lang/en_us.json").read_text(encoding="utf-8"))
    if (OUT / "assets").exists():
        shutil.rmtree(OUT / "assets")
    (OUT / "data").mkdir(parents=True, exist_ok=True)
    items = []
    for item_id, st in sorted(stats.items()):
        cat = category(item_id, st)
        if cat is None:
            continue
        key = f"{'block' if st['block'] else 'item'}.{NS}.{item_id}"
        model, icon_model = item_payload(item_id, st)
        proposal = None
        if proposal_root is not None and not st["block"]:
            changed = [r for r in proposal_files(item_id) if (proposal_root / r).exists() and find(r) is not None
                       and (proposal_root / r).read_bytes() != find(r).read_bytes()]
            if changed:
                RES.insert(0, proposal_root)
                PREFIX = "proposal__"
                try:
                    proposal, _ = item_payload(item_id, st)
                finally:
                    RES.pop(0)
                    PREFIX = ""
        entry = {
            "id": item_id, "category": cat, "set": set_of(item_id), "type": type_de(st, item_id),
            "name_de": strip_codes(lang_de.get(key, item_id)), "name_en": strip_codes(lang_en.get(key, item_id)),
            "rarity": st["rarity"], "fireResistant": st["fireResistant"], "slot": st.get("armorSlot"),
            "stats": stat_rows(st), "tooltip": tooltip_lines(lang_de, item_id, st["block"]), "model": model,
            "sprite": icon_model,
        }
        if proposal:
            entry["proposal"] = proposal
        if cat == "ruestung":
            entry["worn"] = worn_payload(item_id, st.get("armorSlot"))
            worn_tex = [g for g in (entry["worn"] or {}).get("_rels", [])]
            if proposal_root is not None and entry["worn"] and any(
                    (proposal_root / r).exists() and find(r) is not None
                    and (proposal_root / r).read_bytes() != find(r).read_bytes() for r in worn_tex):
                RES.insert(0, proposal_root)
                PREFIX = "proposal__"
                try:
                    entry["proposal_worn"] = worn_payload(item_id, st.get("armorSlot"))
                finally:
                    RES.pop(0)
                    PREFIX = ""
            if entry["worn"]:
                entry["worn"].pop("_rels", None)
                if entry.get("proposal_worn"):
                    entry["proposal_worn"].pop("_rels", None)
        items.append(entry)
    order = {"waffen": 0, "werkzeuge": 1, "ruestung": 2, "bloecke": 3}
    set_order = ["Schleim", "Balance", "Leere", "Himmel", "Leben", "Verderbnis", "Andere"]
    items.sort(key=lambda e: (order[e["category"]], set_order.index(e["set"]), SLOT_ORDER.get(e["slot"] or "", 9), e["type"], e["name_de"]))
    (OUT / "data/items.json").write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")
    counts = {c: sum(e["category"] == c for e in items) for c in order}
    print(f"arsenal: {len(items)} entries {counts}, {len(copied)} asset files, "
          f"{sum('proposal' in e for e in items)} proposals")
    for e in items:
        worn = e.get("worn")
        extra = f" worn={worn['model']} groups={len(worn['groups'])}" if worn else (" worn=-" if e["category"] == "ruestung" else "")
        print(f"  {e['category']:9} {e['set']:10} {e['id']:30} {e['model']['kind']:9}{extra}")


if __name__ == "__main__":
    main()
