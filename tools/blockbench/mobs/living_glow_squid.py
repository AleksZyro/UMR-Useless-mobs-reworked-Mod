"""Living Glow Squid (vanilla-plus pass, 29.11.2026): the vanilla glow squid - exact SquidModel
(12x16x12 body block, eight 2x18x2 tentacles) with the vanilla glow_squid.png; its bright spots
and stripes go into the glowmask, so they shine like the vanilla glow squid.
Mobliste: drops the glow ink that makes the "Leuchtfackeln".
"""
from __future__ import annotations

from mobs import _vanilla_squid as base

SPEC = {
    "name": "Living Glow Squid", "name_de": "Lebendiger Leuchttintenfisch", "faction": "Living", "density": 1,
    "post_geo": base.post_geo,
    "summary": "Leuchttintenfisch wie aus dem Vanilla-Spiel: türkiser Körperblock mit leuchtenden Flecken, acht Tentakel, pulsiert beim Schwimmen.",
    "abilities": ["Leuchtende Flecken im Dunkeln", "Rückstoss-Schwimmen mit Tentakelschlag", "Droppt Leuchttinte für Leuchtfackeln"],
    "sounds": [],
    "bones": base.bones, "clips": base.clips, "scale": 0.55, "bounds": (3, 3),
    "materials": [("*", base.material("living_glow_squid"))],
}
