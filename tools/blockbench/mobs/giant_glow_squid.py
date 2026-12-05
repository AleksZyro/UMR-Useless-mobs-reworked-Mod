"""Giant Glow Squid ("Riesen-Leuchtkalmar"), the bioluminescent deep-sea sibling of the giant squid.

Same rig, geometry and clips as giant_squid (Architeuthis build: bevelled mantle, rhomboid fins, ridged
eyes, beak, eight four-part arms and two feeding tentacles with hooked clubs), so every attack clip
(grab, ink = glow flash, attack = ram, hunt, hurt, death) keeps the timing GiantSquidEntity triggers.

Natural reference: deep-sea squids like Taningia danae (the largest bioluminescent squid, it blinds prey
with flashes from photophores on its arm tips) and Watasenia (firefly squid, glowing arm-tip lures).
Identity: dark deep-blue/teal skin (dorsal near-black, pale teal belly), turquoise photophore clusters on
back and flanks, one continuous light line plus a dotted photophore row along each flank, glowing sucker
rings, a cyan iris and bright lure tips on every arm and on both clubs (white-hot core, turquoise rings).
Everything that glows is in the glowmask; GiantGlowSquidEntity pulses the glow layer in game.
"""
from __future__ import annotations

from mobs import giant_squid as base
from mobs import _squid_paint
from mobs._squid_paint import _point

# Palette registered next to the other squids (kept here: the shared painter file stays untouched).
_squid_paint.PALETTES.setdefault("giant_glow_squid", dict(
    # 8-step ramp back -> belly: abyssal blue-black, deep teal flanks, pale sea-glass belly
    ramp=["#020b14", "#051624", "#082236", "#0c3046", "#124257", "#1b5a6a", "#2f7b84", "#55a1a2"],
    buccal="#2a8a8c", sucker="#9ffcef", sucker_rim="#4fd8d0", sucker_core="#051624",
    hook="#020b14", hook_tip="#9ffcef",
    iris=["#010810", "#62fff0", "#25c9d6", "#0c3046"], pupil="#010409", glint="#ffffff", glint2="#b8fff8",
    spot="#2ee8d8", spot2="#c6fff7", line="#3df2e2",
    glow=True))

LURE_CORE = "#f2fffd"   # white-hot centre of an arm-tip lure
LURE = "#5ff8ea"        # turquoise lure
LURE_RING = "#22c4c8"   # darker turquoise ring behind the lure
LURE_LEN = 2.0          # model pixels from the tip that glow


def _hexc(h: str):
    return _squid_paint.hexc(h)


def _is_lure_bone(name: str) -> bool:
    return (name.startswith("arm_") and name.endswith("_d")) or name.endswith("_club")


def lure_tips(painter, geo) -> None:
    """Glowing lures on every arm tip and on both club tips (Taningia/Watasenia arm-tip photophores):
    the -Z end cap glows white-hot in the middle, the last 2 model pixels of each side face carry a
    bright band and a darker ring, all emissive."""
    for bone in geo["minecraft:geometry"][0]["bones"]:
        name = bone["name"]
        if not _is_lure_bone(name):
            continue
        for cube in bone.get("cubes", []):
            (x0, y0, z0), (sx, sy, sz) = cube["origin"], cube["size"]
            lo, hi = (x0, y0, z0), (x0 + sx, y0 + sy, z0 + sz)
            for face, uv in cube["uv"].items():
                (u0, v0), (w, h) = uv["uv"], uv["uv_size"]
                w, h = int(abs(w)), int(abs(h))
                if face == "south":
                    continue  # the joint end stays skin
                for j in range(h):
                    for i in range(w):
                        if face == "north":
                            edge = i in (0, w - 1) or j in (0, h - 1)
                            col = LURE if edge and w > 1 and h > 1 else LURE_CORE
                        else:
                            px, py, pz = _point(face, i, j, w, h, lo, hi)
                            depth = pz - z0
                            if depth >= LURE_LEN:
                                continue
                            col = LURE if depth < LURE_LEN * 0.55 else LURE_RING
                        rgba = _hexc(col)
                        painter.img.putpixel((int(u0) + i, int(v0) + j), rgba)
                        painter.glow.putpixel((int(u0) + i, int(v0) + j), rgba)


def dashed_flank_lines(painter, geo) -> None:
    """Break the continuous flank light line of the shared glow painter into photophore dashes
    (6 texels lit, 3 dark), so the flank reads as a row of light organs rather than a neon tube."""
    pal = _squid_paint.PALETTES["giant_glow_squid"]
    line, skin = _hexc(pal["line"]), _hexc(pal["ramp"][3])
    for bone in geo["minecraft:geometry"][0]["bones"]:
        if not (bone["name"] == "body" or bone["name"].startswith("mantle")):
            continue
        for cube in bone.get("cubes", []):
            for face in ("west", "east"):
                uv = cube["uv"].get(face)
                if not uv:
                    continue
                (u0, v0), (w, h) = uv["uv"], uv["uv_size"]
                for j in range(int(abs(h))):
                    for i in range(int(abs(w))):
                        xy = (int(u0) + i, int(v0) + j)
                        if painter.img.getpixel(xy)[:3] == line[:3] and (i // 3) % 3 == 2:
                            painter.img.putpixel(xy, skin)
                            painter.glow.putpixel(xy, (0, 0, 0, 0))


def details(painter, geo) -> None:
    dashed_flank_lines(painter, geo)
    lure_tips(painter, geo)


SPEC = {
    "name": "Giant Glow Squid", "name_de": "Riesen-Leuchtkalmar", "faction": "Living", "boss": True, "density": 2,
    "summary": "Leuchtender Riesenkalmar der Tiefsee und der grossen Unterwasserhöhlen: dunkel blaugrün mit "
               "türkisen Leuchtpunkten und Lockleuchten an den Armspitzen. Gleicher Bosskampf in drei Phasen wie der "
               "Riesenkalmar, aber mit Licht statt Tinte.",
    "abilities": ["Boss-Bewegung und drei Phasen wie der Riesenkalmar; Phasenwechsel mit blendender Lichtschockwelle",
                  "Lichtblitz: leuchtende Tinte, Leuchten, kurze Blindheit und Dunkelheit (Ankündigung)",
                  "Lockleuchten: wer den Kalmar ansieht, wird verlangsamt und herangezogen (wegschauen hilft)",
                  "Leuchtminen: leuchtende Kugeln, die bei Annäherung aufblitzen",
                  "Fangschuss mit Schnabelbiss, Tentakelschlag, Tentakelfeger, Strudel, Durchbruch, Rammstoss",
                  "Mahlstrom unter 12 % Leben; pulsierende Photophoren, in der Raserei flackernd"],
    "sounds": [], "triggers": ["lure", "mines", "slam", "sweep", "vortex", "breach", "grab", "crush", "roar", "ink"],
    "bones": base.bones, "clips": base.clips, "scale": 1.6, "bounds": (12, 5),
    "materials": base.squid_materials("giant_glow_squid"),
    "details": details,
}
