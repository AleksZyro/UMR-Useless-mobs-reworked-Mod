"""King Slime (king_schleim): royal-blue jelly king; keeps the original crown bone verbatim
(per-face UVs 60..64 used by KingSlimeCrownUv + crown_band.png).
"""
from __future__ import annotations

from umr_mob import SHEET_TWEAKS, sheet_mat

SHEET_TWEAKS["king_slime"] = {"autocontrast": 3.0}  # jelly study is soft; spread it

import json
from pathlib import Path

from umr_mob import kf
from mobs import _slime

ROYAL = ["#050b2e", "#0d1f66", "#1e3fae", "#3a6be0", "#86b4ff"]
CROWN = Path(__file__).resolve().parents[3] / "Modelle" / "Blockbench" / "king_slime" / "crown_bone.json"


def post_geo(geo: dict) -> None:
    """Append the crown (own texture king_slime_crown.png, built by tools/blockbench/king_slime_crown.py)."""
    geo["minecraft:geometry"][0]["bones"].append(json.loads(CROWN.read_text(encoding="utf-8")))


def clips() -> dict:
    c = _slime.clips()
    c["death"]["bones"]["crown"] = {"position": kf({0: [0, 0, 0], 0.7: [0, -6, 0], 1.0: [0, -10, 0]}),
                                    "rotation": kf({0: [0, 0, 0], 1.0: [0, 0, 35]})}
    c["jump"]["bones"]["crown"] = {"position": kf({0: [0, 0, 0], 0.1: [0, -3, 0], 0.25: [0, 3, 0], 0.5: [0, 0, 0]})}
    return c


SPEC = {
    "locked": "Andrins freigegebene Schleim-Kunst (Grafiken/entity) ist die Laufzeit; nur auf ausdrücklichen Wunsch ersetzen",
    "name": "King Slime", "name_de": "Königsschleim", "faction": "Slime", "boss": True,
    "summary": "Königsblauer Riesenschleim mit Goldkrone; springt wuchtig und teilt sich in kleinere Schleime.",
    "abilities": ["Wuchtige Sprünge", "Teilt sich beim Tod", "Krone als Beute (Curios)"],
    "sounds": [], "texture_name": "king_slime_geo",
    "density": 2, "bones": _slime.bones, "clips": clips, "post_geo": post_geo, "verbatim_bones": ["crown"], "scale": 1.0, "bounds": (8, 8),
    "materials": [("*", sheet_mat("king_slime", {"up": 0, "down": 2, "north": 3, "*": 1}, fit=(3,), fit_faces=("north",)))],
}
