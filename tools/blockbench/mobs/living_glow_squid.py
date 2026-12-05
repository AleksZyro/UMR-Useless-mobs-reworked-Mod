"""Living Glow Squid (V2 rules, docs/UMR_V2_PLAN.md): the vanilla glow squid's teal colours on the
real squid build shared with the giant and living squid (0.55x); like the vanilla glow
squid it has eight equal, evenly fanned arms and no long feeding tentacles (giant_squid.common_bones). Natural reference: firefly and
glowing squids carry rows of photophores; here the chromatophore dots, the sucker rows and the arm
tips glow (glowmask) while the body stays vanilla teal. Hitbox 1.60 x 0.90.
Mobliste: drops the glow ink that makes the "Leuchtfackeln".
"""
from __future__ import annotations

from mobs import giant_squid as base

SPEC = {
    "name": "Living Glow Squid", "name_de": "Lebendiger Leuchttintenfisch", "faction": "Living", "density": 1, "post_geo": base.density_one_geo,
    "summary": "Vanilla-Leuchttintenfisch im echten Kalmar-Körperbau: Leuchtpunkte (Photophoren) entlang Mantel und Saugnapfreihen, pulsiert beim Schwimmen.",
    "abilities": ["Leuchtpunkte (Photophoren) im Dunkeln", "Rückstoss-Schwimmen mit Mantelpuls", "Droppt Leuchttinte für Leuchtfackeln"],
    "sounds": [],
    "bones": base.common_bones, "clips": base.common_clips, "scale": 0.55, "bounds": (4, 2),
    "materials": base.squid_materials("living_glow_squid"),
}
