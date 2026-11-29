"""Living Squid (vanilla-plus pass, 29.11.2026): the vanilla squid (exact SquidModel: 12x16x12
body block, eight 2x18x2 tentacles round its underside) with the vanilla squid.png layout,
recoloured a touch deeper blue with lighter ovals (_vanilla_squid.LIVING_SQUID).
Passive; hovers upright, swims mantle first with the vanilla tentacle stroke, inks and flees.
"""
from __future__ import annotations

from mobs import _vanilla_squid as base

SPEC = {
    "name": "Living Squid", "name_de": "Lebendiger Tintenfisch", "faction": "Living", "density": 1,
    "post_geo": base.post_geo,
    "summary": "Friedlicher Tintenfisch im vertrauten Minecraft-Look: blauer Körperblock, acht Tentakel, schwimmt mit kräftigen Tentakelschlägen und flieht mit einer Tintenwolke.",
    "abilities": ["Friedlich", "Rückstoss-Schwimmen mit Tentakelschlag", "Tintenwolke", "Flieht bei Treffern"],
    "sounds": [],
    "bones": base.bones, "clips": base.clips, "scale": 0.7, "bounds": (3, 3),
    "materials": [("*", base.material("living_squid"))],
}
