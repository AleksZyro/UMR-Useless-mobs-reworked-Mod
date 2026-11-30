"""Collect every UMR item model for the local item gallery (Modelle/Blockbench/item_gallery).

The gallery page (index.html, three.js) renders each item the way Minecraft 1.20.1 does:
GUI icon, third person in Steve's right hand, first person, ground, item frame, head (crowns),
and armor worn on Steve (vanilla humanoid armor UVs or the custom WornTruePathArmorModel cubes).

This script resolves the item model JSON (parent chains incl. item/template/* and vanilla parents
from the Minecraft client-extra.jar in the Gradle cache), texture variables, spawn egg tints,
GeckoLib geo items (scythes, talismans) and the worn armor definitions from the Java sources, then
writes data/items.json plus copies of every referenced texture into tex/<namespace>/...

Usage:
    python tools/visual_qa/build_item_gallery.py [--out DIR]

Nothing in src/ is changed. The output folder (except index.html) is generated and git-ignored.
Vanilla textures (Steve, spawn egg, vanilla armor) are copied only into the ignored tex/minecraft/.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NS = "usless_mobs"
DEFAULT_OUT = ROOT / "Modelle" / "Blockbench" / "item_gallery"
PAGE = DEFAULT_OUT / "index.html"
# Same order as build.gradle sourceSets.main.resources.srcDirs
RES_ROOTS = [ROOT / p for p in ("src/main/resources", "src/main/common/resources", "src/main/mobs/endermite/resources",
                                "src/main/mobs/slime/resources", "src/generated/resources")]
JAVA_ROOTS = [ROOT / p for p in ("src/main/java", "src/main/common/java", "src/main/mobs/endermite/java",
                                 "src/main/mobs/slime/java")]
WORN_MODEL_JAVA = ROOT / "src/main/java/com/Momik/usless_mobs/client/WornTruePathArmorModel.java"
KING_CROWN_JAVA = ROOT / "src/main/java/com/Momik/usless_mobs/client/KingCrownWornModel.java"

# Vanilla parents used when the Minecraft jar is not available (values from 1.20.1 client-extra.jar).
VANILLA_FALLBACK = {
    "minecraft:item/generated": {"parent": "builtin/generated", "gui_light": "front", "display": {
        "ground": {"rotation": [0, 0, 0], "translation": [0, 2, 0], "scale": [0.5, 0.5, 0.5]},
        "head": {"rotation": [0, 180, 0], "translation": [0, 13, 7], "scale": [1, 1, 1]},
        "thirdperson_righthand": {"rotation": [0, 0, 0], "translation": [0, 3, 1], "scale": [0.55, 0.55, 0.55]},
        "firstperson_righthand": {"rotation": [0, -90, 25], "translation": [1.13, 3.2, 1.13], "scale": [0.68, 0.68, 0.68]},
        "fixed": {"rotation": [0, 180, 0], "scale": [1, 1, 1]}}},
    "minecraft:item/handheld": {"parent": "item/generated", "display": {
        "thirdperson_righthand": {"rotation": [0, -90, 55], "translation": [0, 4.0, 0.5], "scale": [0.85, 0.85, 0.85]},
        "thirdperson_lefthand": {"rotation": [0, 90, -55], "translation": [0, 4.0, 0.5], "scale": [0.85, 0.85, 0.85]},
        "firstperson_righthand": {"rotation": [0, -90, 25], "translation": [1.13, 3.2, 1.13], "scale": [0.68, 0.68, 0.68]},
        "firstperson_lefthand": {"rotation": [0, 90, -25], "translation": [1.13, 3.2, 1.13], "scale": [0.68, 0.68, 0.68]}}},
    "minecraft:item/handheld_rod": {"parent": "item/handheld", "display": {
        "thirdperson_righthand": {"rotation": [0, 90, 55], "translation": [0, 4.0, 2.5], "scale": [0.85, 0.85, 0.85]},
        "thirdperson_lefthand": {"rotation": [0, -90, -55], "translation": [0, 4.0, 2.5], "scale": [0.85, 0.85, 0.85]},
        "firstperson_righthand": {"rotation": [0, 90, 25], "translation": [0, 1.6, 0.8], "scale": [0.68, 0.68, 0.68]},
        "firstperson_lefthand": {"rotation": [0, -90, -25], "translation": [0, 1.6, 0.8], "scale": [0.68, 0.68, 0.68]}}},
    "minecraft:item/template_spawn_egg": {"parent": "item/generated",
                                          "textures": {"layer0": "item/spawn_egg", "layer1": "item/spawn_egg_overlay"}},
    "minecraft:block/block": {"gui_light": "side", "display": {
        "gui": {"rotation": [30, 225, 0], "translation": [0, 0, 0], "scale": [0.625, 0.625, 0.625]},
        "ground": {"rotation": [0, 0, 0], "translation": [0, 3, 0], "scale": [0.25, 0.25, 0.25]},
        "fixed": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [0.5, 0.5, 0.5]},
        "thirdperson_righthand": {"rotation": [75, 45, 0], "translation": [0, 2.5, 0], "scale": [0.375, 0.375, 0.375]},
        "firstperson_righthand": {"rotation": [0, 45, 0], "translation": [0, 0, 0], "scale": [0.40, 0.40, 0.40]},
        "firstperson_lefthand": {"rotation": [0, 225, 0], "translation": [0, 0, 0], "scale": [0.40, 0.40, 0.40]}}},
    "minecraft:block/cube": {"parent": "block/block", "elements": [{"from": [0, 0, 0], "to": [16, 16, 16], "faces": {
        "down": {"texture": "#down", "cullface": "down"}, "up": {"texture": "#up", "cullface": "up"},
        "north": {"texture": "#north", "cullface": "north"}, "south": {"texture": "#south", "cullface": "south"},
        "west": {"texture": "#west", "cullface": "west"}, "east": {"texture": "#east", "cullface": "east"}}}]},
    "minecraft:block/cube_all": {"parent": "block/cube", "textures": {
        "particle": "#all", "down": "#all", "up": "#all", "north": "#all", "east": "#all", "south": "#all", "west": "#all"}},
}
DISPLAY_KEYS = ["gui", "thirdperson_righthand", "thirdperson_lefthand", "firstperson_righthand", "firstperson_lefthand",
                "ground", "fixed", "head"]
VANILLA_EXTRA_TEXTURES = ["entity/player/wide/steve", "models/armor/diamond_layer_1", "models/armor/diamond_layer_2",
                          "models/armor/gold_layer_1", "models/armor/netherite_layer_1", "item/diamond_sword",
                          "block/item_frame", "block/birch_planks"]


def find_client_jar() -> Path | None:
    env = os.environ.get("UMR_MC_CLIENT_EXTRA")
    if env and Path(env).exists():
        return Path(env)
    p = Path.home() / ".gradle/caches/forge_gradle/minecraft_repo/versions/1.20.1/client-extra.jar"
    return p if p.exists() else None


def norm_id(ref: str, default_ns: str = "minecraft") -> tuple[str, str]:
    ns, _, path = ref.partition(":") if ":" in ref else (default_ns, "", ref)
    return ns, path


class Assets:
    def __init__(self) -> None:
        jar = find_client_jar()
        self.jar = zipfile.ZipFile(jar) if jar else None
        self.jar_path = jar

    def _mod_file(self, ns: str, rel: str) -> Path | None:
        for root in RES_ROOTS:
            p = root / "assets" / ns / rel
            if p.exists():
                return p
        return None

    def read(self, ns: str, rel: str) -> bytes | None:
        p = self._mod_file(ns, rel)
        if p:
            return p.read_bytes()
        if ns == "minecraft" and self.jar:
            try:
                return self.jar.read(f"assets/minecraft/{rel}")
            except KeyError:
                return None
        return None

    def source(self, ns: str, rel: str) -> str | None:
        p = self._mod_file(ns, rel)
        if p:
            return p.relative_to(ROOT).as_posix()
        if ns == "minecraft" and self.jar and f"assets/minecraft/{rel}" in self.jar.namelist():
            return f"client-extra.jar!/assets/minecraft/{rel}"
        return None

    def model(self, ref: str) -> dict | None:
        ns, path = norm_id(ref)
        key = f"{ns}:{path}"
        raw = self.read(ns, f"models/{path}.json")
        if raw is not None:
            return json.loads(raw.decode("utf-8"))
        return VANILLA_FALLBACK.get(key)


# ---------------------------------------------------------------- textures
class TextureStore:
    def __init__(self, assets: Assets, out: Path) -> None:
        self.assets, self.out, self.tex = assets, out, {}

    def add(self, ref: str) -> str:
        ns, path = norm_id(ref)
        key = f"{ns}:{path}"
        if key in self.tex:
            return key
        rel = f"textures/{path}.png"
        raw = self.assets.read(ns, rel)
        entry: dict = {"key": key, "missing": raw is None, "source": self.assets.source(ns, rel)}
        if raw is not None:
            dest = self.out / "tex" / ns / f"{path}.png"
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(raw)
            entry["url"] = f"tex/{ns}/{path}.png"
            entry.update(texture_stats(dest))
            meta = self.assets.read(ns, rel + ".mcmeta")
            if meta is not None:
                try:
                    anim = json.loads(meta.decode("utf-8")).get("animation")
                except ValueError:
                    anim = None
                if anim is not None:
                    fw = anim.get("width", entry["w"])
                    fh = anim.get("height", fw)
                    entry["frames"] = max(1, entry["h"] // max(1, fh))
                    entry["frame_h"] = fh
        self.tex[key] = entry
        return key


def texture_stats(path: Path) -> dict:
    try:
        from PIL import Image
    except ImportError:  # pragma: no cover - Pillow is part of the toolchain
        return {"w": 0, "h": 0}
    im = Image.open(path).convert("RGBA")
    w, h = im.size
    px = list(im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata())
    opaque = [p for p in px if p[3] >= 128]
    semi = sum(1 for p in px if 0 < p[3] < 255)
    magenta = sum(1 for p in opaque if p[0] > 200 and p[1] < 60 and p[2] > 200)
    black = sum(1 for p in opaque if p[0] < 12 and p[1] < 12 and p[2] < 12)
    colors = len({p[:3] for p in opaque})
    bbox = im.getchannel("A").point(lambda a: 255 if a >= 128 else 0).getbbox()
    return {"w": w, "h": h, "opaque": len(opaque), "semi_alpha": semi, "magenta": magenta, "black": black,
            "colors": colors, "bbox": list(bbox) if bbox else None}


# ---------------------------------------------------------------- model resolution
def resolve_model(assets: Assets, ref: str) -> dict:
    chain, textures, display, elements, gui_light, builtin, overrides = [], {}, {}, None, None, None, None
    render_type, cur, seen = None, ref, set()
    while cur:
        ns, path = norm_id(cur)
        key = f"{ns}:{path}"
        if key in seen:
            break
        seen.add(key)
        if path.startswith("builtin/"):
            chain.append(key)
            builtin = path.split("/", 1)[1]
            break
        data = assets.model(cur)
        if data is None:
            chain.append(key + " (MISSING)")
            builtin = "missing_parent"
            break
        src = assets.source(ns, f"models/{path}.json") or ("fallback" if key in VANILLA_FALLBACK else None)
        chain.append(key + ("" if src and "jar" not in src else " [vanilla]"))
        for k, v in (data.get("textures") or {}).items():
            textures.setdefault(k, v)
        for k, v in (data.get("display") or {}).items():
            if k not in display:
                display[k] = dict(v, source=key)
        if elements is None and data.get("elements"):
            elements = data["elements"]
        if gui_light is None and data.get("gui_light"):
            gui_light = data["gui_light"]
        if overrides is None and data.get("overrides"):
            overrides = data["overrides"]
        if render_type is None and data.get("render_type"):
            render_type = data["render_type"]
        parent = data.get("parent")
        cur = parent if parent else None
        if parent and ":" not in parent:
            cur = f"minecraft:{parent}" if not parent.startswith("builtin/") else parent
    return {"chain": chain, "textures": textures, "display": display, "elements": elements,
            "gui_light": gui_light or "side", "builtin": builtin, "overrides": overrides, "render_type": render_type}


def resolve_texvar(textures: dict, name: str) -> str | None:
    seen = set()
    while name and name.startswith("#"):
        if name in seen:
            return None
        seen.add(name)
        name = textures.get(name[1:])
    return name


# ---------------------------------------------------------------- java facts
def java_sources() -> dict[str, str]:
    out = {}
    for root in JAVA_ROOTS:
        for f in root.rglob("*.java"):
            text = f.read_text(encoding="utf-8", errors="ignore")
            out[f.stem] = out[f.stem] + "\n" + text if f.stem in out else text  # two ModItems.java exist
    return out


def registrations(src: dict[str, str]) -> dict[str, dict]:
    regs = {}
    for cls, text in src.items():
        for m in re.finditer(r'ITEMS\.register\(\s*"([a-z0-9_]+)"\s*,\s*\(\)\s*->\s*new\s+([\w.]+)\s*(?:<[^>]*>)?\s*\(', text):
            start = m.end()
            depth, i = 1, start
            while i < len(text) and depth:
                depth += {"(": 1, ")": -1}.get(text[i], 0)
                i += 1
            regs[m.group(1)] = {"class": m.group(2).split(".")[-1], "args": " ".join(text[start:i - 1].split()),
                                "file": cls}
        for m in re.finditer(r'(?:registerBlockItem|registerItem)\(\s*"([a-z0-9_]+)"', text):
            regs.setdefault(m.group(1), {"class": "BlockItem", "args": "", "file": cls})
    return regs


def spawn_egg_colors(regs: dict) -> dict[str, list[int]]:
    out = {}
    for item, r in regs.items():
        if "SpawnEgg" in r["class"]:
            cols = re.findall(r"0x([0-9A-Fa-f]{6})", r["args"])
            if len(cols) >= 2:
                out[item] = [int(cols[0], 16), int(cols[1], 16)]
    return out


ARMOR_TYPES = {"HELMET": "head", "CHESTPLATE": "chest", "LEGGINGS": "legs", "BOOTS": "feet"}


def armor_defs(src: dict[str, str], regs: dict) -> dict[str, dict]:
    """item id -> worn armor definition (slot, texture, model)."""
    out = {}
    for item, r in regs.items():
        cls, args = r["class"], r["args"]
        text = src.get(cls, "")
        if not re.search(r"extends\s+ArmorItem\b", text):
            continue
        tm = re.search(r"Type\.(HELMET|CHESTPLATE|LEGGINGS|BOOTS)", args) or re.search(
            r"super\(\s*ArmorMaterials\.\w+\s*,\s*(?:ArmorItem\.)?Type\.(HELMET|CHESTPLATE|LEGGINGS|BOOTS)", text)
        mat = re.search(r"super\(\s*ArmorMaterials\.(\w+)", text)
        atype = tm.group(1) if tm else "HELMET"
        path = (re.search(r"Path\.(VOID|CELESTIAL|LIVING|BALANCED)", args) or [None, None])[1]
        layer = 2 if atype == "LEGGINGS" else 1
        entry = {"type": atype, "slot": ARMOR_TYPES[atype], "class": cls, "material": mat.group(1).lower() if mat else None,
                 "layer": layer, "model": "vanilla", "model_key": None}
        # worn texture from getArmorTexture()
        gm = re.search(r"getArmorTexture\([^)]*\)\s*\{(.*?)\n    \}", text, re.S)
        tex = None
        if gm:
            body = gm.group(1)
            if cls == "TruePathArmorItem":
                key = {"VOID": "true_void", "CELESTIAL": "true_celestial", "LIVING": "true_living"}[path]
                tex = f"{NS}:models/armor/{key}_layer_{layer}"
                if path == "VOID" and atype == "CHESTPLATE" and "true_void_chestplate_layer_1" in body:
                    tex = f"{NS}:models/armor/true_void_chestplate_layer_1"
            else:
                lits = re.findall(r'textures/models/armor/([\w]+?)(?:\.png|")', body)
                if '" + layer' in body or "+ layer" in body:
                    base = re.search(r'textures/models/armor/(\w+)"\s*\+\s*layer', body)
                    if base:
                        tex = f"{NS}:models/armor/{base.group(1)}_layer_{layer}"
                elif lits:
                    tex = f"{NS}:models/armor/{lits[0]}"
        if tex is None:
            vanilla_mat = {"gold": "gold", "netherite": "netherite", "diamond": "diamond", "iron": "iron",
                           "chain": "chainmail", "leather": "leather", "turtle": "turtle"}.get(entry["material"] or "", "iron")
            tex = f"minecraft:models/armor/{vanilla_mat}_layer_{layer}"
            entry["vanilla_texture"] = True
        entry["texture"] = tex
        if "WornTruePathArmorModel.create(" in text and cls == "TruePathArmorItem":
            entry["model"], entry["model_key"] = "worn", f"create:{path}:{atype}"
        elif "WornTruePathArmorModel.createBalancedCrown(" in text:
            entry["model"], entry["model_key"] = "worn", "crown"
        elif "WornTruePathArmorModel.createBalanced(" in text:
            entry["model"], entry["model_key"] = "worn", f"balanced:{atype}"
        elif "KingCrownWornModel.create(" in text:
            entry["model"], entry["model_key"] = "worn", "king_crown"
        out[item] = entry
    return out


# ---- tiny interpreter for WornTruePathArmorModel.java (only the constructs used there)
def _num(expr: str) -> float:
    e = expr.strip().replace("(float)", "").replace("Math.PI", "3.141592653589793")
    e = re.sub(r"(?<=[\d.])[Ff]\b", "", e)
    e = re.sub(r"(?<=[\d.])[Dd]\b", "", e)
    if not re.fullmatch(r"[\d.\s+\-*/()eE]+", e):
        raise ValueError(f"unsupported number expression: {expr}")
    return float(eval(e, {"__builtins__": {}}, {}))  # noqa: S307 - digits and operators only


def _split_args(s: str) -> list[str]:
    out, depth, cur = [], 0, ""
    for ch in s:
        if ch == "," and depth == 0:
            out.append(cur)
            cur = ""
            continue
        depth += {"(": 1, ")": -1}.get(ch, 0)
        cur += ch
    if cur.strip():
        out.append(cur)
    return [a.strip() for a in out]


def _match_paren(s: str, i: int) -> int:
    depth = 0
    for j in range(i, len(s)):
        if s[j] == "(":
            depth += 1
        elif s[j] == ")":
            depth -= 1
            if depth == 0:
                return j
    raise ValueError("unbalanced")


def _match_brace(s: str, i: int) -> int:
    depth = 0
    for j in range(i, len(s)):
        if s[j] == "{":
            depth += 1
        elif s[j] == "}":
            depth -= 1
            if depth == 0:
                return j
    raise ValueError("unbalanced")


class WornModelInterpreter:
    def __init__(self, java: str) -> None:
        self.methods = {}
        for m in re.finditer(r"(?:public|private)\s+static\s+[\w<>?]+\s+(\w+)\(([^)]*)\)\s*\{", java):
            body_end = _match_brace(java, m.end() - 1)
            params = [p.split()[-1] for p in m.group(2).split(",") if p.strip()]
            self.methods[m.group(1)] = (params, java[m.end():body_end])

    def run(self, method: str, **env) -> dict:
        self.model = {"grow": 0.0, "tex": [64, 32], "children": []}
        params, body = self.methods[method]
        self._exec(body, dict(env))
        return self.model

    def _value(self, expr: str, env: dict):
        expr = expr.strip()
        m = re.fullmatch(r"(?:TruePathArmorItem\.)?Path\.(\w+)", expr) or re.fullmatch(r"(?:ArmorItem\.)?Type\.(\w+)", expr)
        if m:
            return m.group(1)
        if expr in env:
            return env[expr]
        return expr

    def _cond(self, cond: str, env: dict) -> bool:
        def repl(m):
            return repr(self._value(m.group(0), env))
        py = re.sub(r"(?:TruePathArmorItem\.)?Path\.\w+|(?:ArmorItem\.)?Type\.\w+|\b(?:path|type)\b", repl, cond)
        py = py.replace("&&", " and ").replace("||", " or ").replace("!=", " != ").replace("!", " not ").replace(" not  = ", " != ")
        return bool(eval(py, {"__builtins__": {}}, {}))  # noqa: S307 - generated from literals only

    def _exec(self, body: str, env: dict) -> bool:
        i, n = 0, len(body)
        while i < n:
            while i < n and body[i] in " \t\r\n":
                i += 1
            if i >= n:
                break
            if body.startswith("//", i):
                i = body.find("\n", i) + 1 or n
                continue
            if re.match(r"if\s*\(", body[i:]):
                taken = False
                while True:
                    p0 = body.index("(", i)
                    p1 = _match_paren(body, p0)
                    cond = body[p0 + 1:p1]
                    b0 = body.index("{", p1)
                    b1 = _match_brace(body, b0)
                    if not taken and self._cond(cond, env):
                        taken = True
                        if self._exec(body[b0 + 1:b1], env):
                            return True
                    i = b1 + 1
                    rest = body[i:]
                    m_elif = re.match(r"\s*else\s+if\s*\(", rest)
                    m_else = re.match(r"\s*else\s*\{", rest)
                    if m_elif:
                        i = body.index("if", i + m_elif.start() + rest[m_elif.start():].index("else") + 4)
                        continue
                    if m_else:
                        b0 = body.index("{", i)
                        b1 = _match_brace(body, b0)
                        if not taken and self._exec(body[b0 + 1:b1], env):
                            return True
                        i = b1 + 1
                    break
                continue
            # plain statement up to ';' at depth 0
            depth, j = 0, i
            while j < n:
                ch = body[j]
                depth += {"(": 1, ")": -1}.get(ch, 0)
                if ch == ";" and depth == 0:
                    break
                j += 1
            stmt = " ".join(body[i:j].split())
            i = j + 1
            if self._stmt(stmt, env):
                return True
        return False

    def _stmt(self, stmt: str, env: dict) -> bool:
        if stmt.startswith("return") and "LayerDefinition.create" not in stmt:
            return True
        m = re.search(r"HumanoidModel\.createMesh\(\s*new CubeDeformation\(([^)]*)\)\s*,\s*([^)]*)\)", stmt)
        if m:
            self.model["grow"] = _num(m.group(1))
            return False
        if "LayerDefinition.create" in stmt:
            m = re.search(r"LayerDefinition\.create\(\s*\w+\s*,\s*(\d+)\s*,\s*(\d+)\)", stmt)
            if m:
                self.model["tex"] = [int(m.group(1)), int(m.group(2))]
            return True
        m = re.fullmatch(r"(\w+)\((.*)\)", stmt)
        if m and m.group(1) in self.methods:
            params, body = self.methods[m.group(1)]
            args = _split_args(m.group(2))
            sub = dict(env)
            for p, a in zip(params, args):
                if p != "root":
                    sub[p] = self._value(a, env)
            self._exec(body, sub)
            return False
        m = re.match(r'root((?:\.getChild\("\w+"\))+)\.addOrReplaceChild\(\s*"(\w+)"\s*,(.*)\)$', stmt)
        if m:
            parents = re.findall(r'getChild\("(\w+)"\)', m.group(1))
            rest = m.group(3)
            pm = re.search(r"PartPose\.(\w+)(?:\(([^)]*)\))?\s*$", rest)
            pose = {"offset": [0, 0, 0], "rot": [0, 0, 0]}
            if pm:
                args = [_num(a) for a in _split_args(pm.group(2) or "")]
                if pm.group(1) == "offset":
                    pose["offset"] = args
                elif pm.group(1) == "rotation":
                    pose["rot"] = args
                elif pm.group(1) == "offsetAndRotation":
                    pose["offset"], pose["rot"] = args[:3], args[3:]
            cubes, tex_u, tex_v, mirror = [], 0, 0, False
            for cm in re.finditer(r"\.(texOffs|addBox|mirror)\(", rest):
                p1 = _match_paren(rest, cm.end() - 1)
                a = _split_args(rest[cm.end():p1])
                if cm.group(1) == "texOffs":
                    tex_u, tex_v = int(_num(a[0])), int(_num(a[1]))
                elif cm.group(1) == "mirror":
                    mirror = not a or a[0] == "true"
                else:
                    box = [_num(x) for x in a[:6]]
                    grow = 0.0
                    if len(a) > 6:
                        g = re.search(r"CubeDeformation\(([^)]*)\)", a[6])
                        grow = _num(g.group(1)) if g else _num(a[6])
                    cubes.append({"uv": [tex_u, tex_v], "box": box, "grow": grow, "mirror": mirror})
            children = self.model["children"]
            children[:] = [c for c in children if not (c["parent"] == parents and c["name"] == m.group(2))]
            children.append({"parent": parents, "name": m.group(2), "pose": pose, "cubes": cubes})
            return False
        return False


def worn_models(armor: dict) -> dict:
    if not WORN_MODEL_JAVA.exists():
        return {}
    interp = WornModelInterpreter(WORN_MODEL_JAVA.read_text(encoding="utf-8"))
    out = {}
    for item, a in armor.items():
        key = a.get("model_key")
        if not key or key in out:
            continue
        if key == "king_crown":
            m = WornModelInterpreter(KING_CROWN_JAVA.read_text(encoding="utf-8")).run("create")
        elif key == "crown":
            m = interp.run("createBalancedCrown")
        elif key.startswith("balanced:"):
            m = interp.run("createBalanced", type=key.split(":")[1])
        else:
            _, path, atype = key.split(":")
            m = interp.run("create", path=path, type=atype)
        out[key] = m
    return out


# ---------------------------------------------------------------- classification
SET_RULES = [
    ("Spawn Eggs", lambda i: i.endswith("_spawn_egg")),
    ("Compasses", lambda i: "kompass" in i or "compass" in i),
    ("True Path", lambda i: i.startswith("true_")),
    ("Balance", lambda i: "balance" in i),
    ("Voidbound / Void", lambda i: i.startswith("voidbound_") or i.startswith("void_") or i.startswith("dark_")
     or i == "awakened_void_crystal"),
    ("Celestial", lambda i: "celestial" in i or i == "god_king"),
    ("Living", lambda i: i.startswith("living_") or i in ("awakened_living_crystal", "nature_crystal")),
    ("Crowns", lambda i: "krone" in i or "crown" in i or i.endswith("_king")),
    ("Slime", lambda i: "schleim" in i or "slime" in i),
    ("Sith / Soul", lambda i: i.startswith("sith_") or i.startswith("soul_")
     or i.startswith("helping_")),
    ("Corrupted Silverfish", lambda i: i.startswith("corrupt") or i.startswith("silver_") or i.startswith("infested_")),
]


def item_set(item: str) -> str:
    for name, rule in SET_RULES:
        if rule(item):
            return name
    return "Mob Drops & Misc"


def tool_kind(item: str) -> str | None:
    for k in ("pickaxe", "shovel", "hoe", "axe", "sword", "schwert", "scythe", "shield", "talisman", "fishing_rod"):
        if k in item:
            return k
    return None


# ---------------------------------------------------------------- main
def item_model_files() -> dict[str, Path]:
    out = {}
    for root in RES_ROOTS:
        d = root / "assets" / NS / "models" / "item"
        if d.exists():
            for f in sorted(d.glob("*.json")):
                out.setdefault(f.stem, f)
    return out


def build(out: Path) -> dict:
    assets = Assets()
    if out.exists():
        for sub in ("tex", "data"):
            shutil.rmtree(out / sub, ignore_errors=True)
    out.mkdir(parents=True, exist_ok=True)
    store = TextureStore(assets, out)
    src = java_sources()
    regs = registrations(src)
    eggs = spawn_egg_colors(regs)
    armor = armor_defs(src, regs)
    worn = worn_models(armor)
    files = item_model_files()
    frame_of = {}
    items = []
    all_java = "\n".join(src.values())
    for item, f in files.items():
        res = resolve_model(assets, f"{NS}:item/{item}")
        flags = []
        rec = {"id": item, "set": item_set(item), "tool": tool_kind(item), "file": f.relative_to(ROOT).as_posix(),
               "registered": item in regs, "class": regs.get(item, {}).get("class"), "chain": res["chain"],
               "gui_light": res["gui_light"], "display": res["display"], "render_type": res["render_type"]}
        if res["overrides"]:
            rec["overrides"] = res["overrides"]
            for o in res["overrides"]:
                frame_of[norm_id(o.get("model", ""))[1].split("/")[-1]] = item
        tex_vars = {}
        for k in res["textures"]:
            ref = resolve_texvar(res["textures"], "#" + k)
            if ref:
                tex_vars[k] = store.add(ref)
        rec["textures"] = tex_vars
        if res["builtin"] == "generated":
            layers = []
            for li in range(5):
                ref = resolve_texvar(res["textures"], f"#layer{li}")
                if not ref:
                    break
                layers.append(store.add(ref))
            rec["kind"] = "generated"
            rec["layers"] = layers
            if item in eggs:
                rec["tints"] = eggs[item]
            elif item.endswith("_spawn_egg"):
                flags.append("spawn egg without parsed colours (renders untinted)")
            if not layers:
                flags.append("item/generated without layer0")
        elif res["builtin"] == "entity":
            geo_path = f"geo/{item}.geo.json"
            geo_raw = assets.read(NS, geo_path)
            tex_ref = None
            for cand in (f"{NS}:item/{item}_geo", f"{NS}:item/{item}"):
                if assets.read(NS, f"textures/{norm_id(cand)[1]}.png") is not None:
                    tex_ref = cand
                    break
            if geo_raw is not None and tex_ref and f"geo/{item}.geo.json" in all_java:
                dest = out / "tex" / NS / geo_path
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(geo_raw)
                tk = store.add(tex_ref)
                glow_ref = tex_ref + "_glowmask"
                glow = store.add(glow_ref) if assets.read(NS, f"textures/{norm_id(glow_ref)[1]}.png") is not None else None
                rec.update(kind="geo", geo=f"tex/{NS}/{geo_path}", geo_texture=tk, geo_glow=glow,
                           geo_source=assets.source(NS, geo_path))
            else:
                rec["kind"] = "builtin_missing"
                flags.append("builtin/entity without a known GeckoLib renderer/geo (renders nothing / particle only)")
        elif res["builtin"] == "missing_parent":
            rec["kind"] = "missing"
            flags.append("parent model missing: " + res["chain"][-1])
        elif res["elements"]:
            rec["kind"] = "elements"
            els = []
            for e in res["elements"]:
                faces = {}
                for fname, face in (e.get("faces") or {}).items():
                    ref = resolve_texvar(res["textures"], face.get("texture", ""))
                    fk = store.add(ref) if ref else None
                    if fk is None:
                        flags.append(f"face texture {face.get('texture')} unresolved (magenta in game)")
                    faces[fname] = {"uv": face.get("uv"), "rotation": face.get("rotation", 0), "tex": fk,
                                    "tintindex": face.get("tintindex", -1)}
                els.append({"from": e["from"], "to": e["to"], "rotation": e.get("rotation"), "faces": faces,
                            "shade": e.get("shade", True), "name": e.get("name")})
            rec["elements"] = els
        else:
            rec["kind"] = "missing"
            flags.append("model has neither elements nor a generated/builtin parent")
        for k in ("thirdperson_righthand", "firstperson_righthand", "gui", "ground", "fixed"):
            if k not in res["display"] and rec["kind"] in ("elements", "geo"):
                flags.append(f"no '{k}' display transform (identity in game)")
        if rec["kind"] in ("elements", "geo") and res["display"] and all(
                v.get("source", "").startswith("minecraft:") for v in res["display"].values()) and rec["kind"] == "elements" \
                and not res["chain"][0].startswith("minecraft"):
            pass
        for tk in set(tex_vars.values()) | set(rec.get("layers", [])):
            t = store.tex.get(tk, {})
            if t.get("missing"):
                flags.append(f"texture missing: {tk} (magenta/black in game)")
        if item in armor:
            a = dict(armor[item])
            ns, _, rel = armor[item]["texture"].partition(":")
            if assets._mod_file(ns, f"textures/{rel}_glow.png") is not None:  # emissive pass (WornArmorGlowLayer)
                a["glow"] = store.add(f"{armor[item]['texture']}_glow")
            a["texture"] = store.add(a["texture"])
            rec["armor"] = a
            if store.tex[a["texture"]].get("missing"):
                flags.append(f"worn armor texture missing: {a['texture']}")
        if not rec["registered"] and item not in frame_of:
            flags.append("model file is not used by any registered item")
        rec["flags"] = flags
        items.append(rec)
    for rec in items:
        if rec["id"] in frame_of:
            rec["frame_of"] = frame_of[rec["id"]]
    # vanilla diamond sword / pickaxe as size reference for the hand views
    references = []
    for ref_id in ("diamond_sword", "diamond_pickaxe"):
        res = resolve_model(assets, f"minecraft:item/{ref_id}")
        layer = resolve_texvar(res["textures"], "#layer0")
        if res["builtin"] == "generated" and layer:
            references.append({"id": f"minecraft:{ref_id}", "kind": "generated", "layers": [store.add(layer)],
                               "display": res["display"], "gui_light": res["gui_light"], "chain": res["chain"]})
    # crowns drawn by the Curios renderer (KingSlimeCrownCurioRenderer) on the head bone
    consts = {}
    for m in re.finditer(r'RegistryObject<Item>\s+(\w+)\s*=\s*ITEMS\.register\(\s*"([a-z0-9_]+)"', all_java):
        consts[m.group(1)] = m.group(2)
    curio_render = sorted({consts[c] for c in re.findall(
        r"CuriosRendererRegistry\.register\([\w.]*ModItems\.(\w+)\.get\(\)", all_java) if c in consts})
    path_crown_render = {consts[c] for c in re.findall(
        r"CuriosRendererRegistry\.register\([\w.]*ModItems\.(\w+)\.get\(\)\s*,\s*PathCrownCurioRenderer::new", all_java)
        if c in consts}
    curio_items = sorted({consts[c] for c in re.findall(r"ModItems\.(\w+)\.get\(\)", src.get("CuriosCompat", ""))
                          if c in consts} | {r["id"] for r in items if r.get("class") == "PathCrownItem"})
    for rec in items:
        if rec["id"] in curio_items:
            rec["curio"] = {"renderer": rec["id"] in curio_render}
            if rec["id"] in path_crown_render:  # PathCrownCurioRenderer: KingCrownWornModel + <id>_worn.png
                rec["curio"]["worn"] = {"model": "worn", "model_key": "king_crown", "slot": "head",
                                        "texture": store.add(f"{NS}:models/armor/{rec['id']}_worn")}
            if not rec["id"] in curio_render and rec["id"] not in armor:
                rec["flags"].append("curio item without a CuriosRendererRegistry renderer: invisible when worn")
    vanilla = {}
    for v in VANILLA_EXTRA_TEXTURES + ["item/spawn_egg", "item/spawn_egg_overlay"]:
        vanilla[v] = store.add(f"minecraft:{v}")
    data = {"generated_by": "tools/visual_qa/build_item_gallery.py", "minecraft": "1.20.1",
            "client_jar": str(assets.jar_path) if assets.jar_path else None,
            "resource_roots": [r.relative_to(ROOT).as_posix() for r in RES_ROOTS if r.exists()],
            "items": items, "references": references, "textures": store.tex, "worn_models": worn, "vanilla": vanilla,
            "sets": sorted({r["set"] for r in items})}
    (out / "data").mkdir(parents=True, exist_ok=True)
    (out / "data" / "items.json").write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    (out / "data" / "items.js").write_text("window.UMR_ITEMS = " + json.dumps(data, ensure_ascii=False) + ";\n",
                                           encoding="utf-8")
    if out.resolve() != DEFAULT_OUT.resolve() and PAGE.exists():
        shutil.copyfile(PAGE, out / "index.html")
    return data


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = ap.parse_args(argv)
    data = build(args.out)
    n_flags = sum(len(i["flags"]) for i in data["items"])
    kinds = {}
    for i in data["items"]:
        kinds[i["kind"]] = kinds.get(i["kind"], 0) + 1
    print(f"item gallery: {len(data['items'])} item models, kinds={kinds}, textures={len(data['textures'])}, "
          f"worn models={len(data['worn_models'])}, flags={n_flags} -> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
