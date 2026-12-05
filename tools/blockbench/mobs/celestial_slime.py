"""Celestial Slime: violet night-sky jelly with star sparkles and glowing eyes.

Locked art: only the clips are installed. They are authored for the runtime geometry (body pivot on the
bottom face, pivot=0), not for the toolkit preview cube from _slime.bones."""
from __future__ import annotations

from umr_mob import SHEET_TWEAKS, sheet_mat

SHEET_TWEAKS["celestial_slime"] = {"autocontrast": 5.0}  # jelly study is soft; spread it

from mobs import _slime

NIGHT = ["#0b0418", "#25104a", "#47208a", "#7a45d1", "#c7a6ff"]

SPEC = {
    "locked": "Andrins freigegebene Schleim-Kunst (Grafiken/entity) ist die Laufzeit; nur auf ausdrücklichen Wunsch ersetzen",
    "name": "Celestial Slime", "name_de": "Himmelsschleim", "faction": "Celestial",
    "summary": "Violetter Sternenschleim: Glitzersterne im Gelee und leuchtende Augen; Ender-Teleport wie der Enderschleim.",
    "abilities": ["Teleportiert wie ein Enderschleim", "Sternenglitzer", "Leuchtende Augen"],
    "sounds": [],
    "density": 2, "bones": _slime.bones, "clips": lambda: _slime.clips(1.0, pivot=0), "install_animation_when_locked": True, "scale": 1.0, "bounds": (4, 4),
    "materials": [("*", sheet_mat("celestial_slime", {"up": 0, "down": 2, "north": 3, "*": 1}, fit=(3,), glow=(3,), fit_faces=("north",)))],
}
