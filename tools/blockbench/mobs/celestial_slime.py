"""Celestial Slime: violet night-sky jelly with star sparkles and glowing eyes."""
from __future__ import annotations

from mobs import _slime

NIGHT = ["#0b0418", "#25104a", "#47208a", "#7a45d1", "#c7a6ff"]

SPEC = {
    "name": "Celestial Slime", "name_de": "Himmelsschleim", "faction": "Celestial",
    "summary": "Violetter Sternenschleim: Glitzersterne im Gelee und leuchtende Augen; Ender-Teleport wie der Enderschleim.",
    "abilities": ["Teleportiert wie ein Enderschleim", "Sternenglitzer", "Leuchtende Augen"],
    "sounds": [],
    "bones": _slime.bones, "clips": _slime.clips, "scale": 1.0, "bounds": (4, 4),
    "materials": [("*", _slime.painter(NIGHT, "#170a33", "#ffe9a8", True, sparkle="#fff6c8"))],
}
