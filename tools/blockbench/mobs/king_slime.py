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


WEIGHT = 1.3  # the big king settles slower and overshoots less


def post_geo(geo: dict) -> None:
    """Append the crown (own texture king_slime_crown.png, built by tools/blockbench/king_slime_crown.py)."""
    geo["minecraft:geometry"][0]["bones"].append(json.loads(CROWN.read_text(encoding="utf-8")))


def _sample(keys: dict, t: float) -> list[float]:
    return _slime._at({float(k): v for k, v in keys.items()}, t)


def _crown(body: dict, lag: list | None = None, spin: list | None = None) -> dict:
    """The crown is a child of the jelly body (runtime geometry). Counter-scale it key by key so the gold
    stays rigid while the jelly squashes; it still rides the top face and follows the body's tilt.
    ``lag``: eased world-space offset (overlap: the heavy crown trails the jelly), divided by the body
    scale because a child's translation is scaled by its parent. ``spin``: Y only - a tilt under a
    non-uniform parent scale would shear the crown."""
    lag_k = _slime.track(lag) if lag else {}
    spin_k = _slime.track(spin) if spin else {}
    times = sorted({float(t) for t in body["scale"]} | set(lag_k) | set(spin_k))
    sc, pos, rot = {}, {}, {}
    for t in times:
        s = _sample(body["scale"], t)
        sc[t] = [1 / v for v in s]
        d = _slime._at(lag_k, t) if lag_k else [0, 0, 0]
        pos[t] = [d[i] / s[i] for i in range(3)]
        rot[t] = [0, (_slime._at(spin_k, t)[0] if spin_k else 0), 0]
    out = {"scale": kf(sc)}
    if lag_k:
        out["position"] = kf(pos)
    if spin_k:
        out["rotation"] = kf(rot)
    return out


def clips() -> dict:
    c = _slime.clips(WEIGHT, pivot=7, puddle=1.5)
    b = lambda n: c[n]["bones"]["body"]
    c["idle"]["bones"]["crown"] = _crown(b("idle"))
    # the heavy crown lags behind the launch (sinks into the top), floats a hair at the apex
    c["jump"]["bones"]["crown"] = _crown(b("jump"), lag=[(0, [0, -0.5, 0]), (0.1, [0, -0.9, 0], "out"),
                                                       (0.28, [0, 0.5, 0]), (0.44, [0, 0.1, 0]), (0.6, [0, -0.5, 0])])
    L = c["land"]["animation_length"] / 0.6
    c["land"]["bones"]["crown"] = _crown(b("land"), lag=[(0, [0, 0, 0]), (0.09 * L, [0, 0.8, 0], "out"),
                                                        (0.17 * L, [0, -0.8, 0], "in"), (0.28 * L, [0, 0.4, 0], "out"),
                                                        (0.42 * L, [0, 0, 0]), (0.6 * L, [0, 0, 0])])
    # death: the crown rides the sagging jelly, hops off the splat with a quarter turn, lands off-centre
    # flat on the puddle
    c["death"]["bones"]["crown"] = _crown(b("death"),
                                          lag=[(0, [0, 0, 0]), (0.5, [0, 0, 0]), (0.62, [0.5, 0.3, 0], "out"),
                                               (0.7, [1.4, 0.4, 0], "in"), (0.8, [2.2, 2.0, 0], "out"),
                                               (0.9, [2.7, 0.2, 0], "in"), (1.0, [2.8, 0.4, 0], "out")],
                                          spin=[(0, [0]), (0.55, [0]), (0.8, [28], "out"), (0.9, [36]), (1.0, [38], "out")])
    return c


SPEC = {
    "locked": "Andrins freigegebene Schleim-Kunst (Grafiken/entity) ist die Laufzeit; nur auf ausdrücklichen Wunsch ersetzen",
    "name": "King Slime", "name_de": "Königsschleim", "faction": "Slime", "boss": True,
    "summary": "Königsblauer Riesenschleim mit Goldkrone; springt wuchtig und teilt sich in kleinere Schleime.",
    "abilities": ["Wuchtige Sprünge", "Teilt sich beim Tod", "Krone als Beute (Curios)"],
    "sounds": [], "texture_name": "king_slime_geo",
    "density": 2, "bones": _slime.bones, "clips": clips, "post_geo": post_geo, "verbatim_bones": ["crown"], "install_animation_when_locked": True, "scale": 1.0, "bounds": (8, 8),
    "materials": [("*", sheet_mat("king_slime", {"up": 0, "down": 2, "north": 3, "*": 1}, fit=(3,), fit_faces=("north",)))],
}
