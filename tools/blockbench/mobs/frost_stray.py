"""Frost Stray: a vanilla stray turned into a frost revenant - an articulated skeleton under a frozen cloak.

Hitbox 1.10 x 1.95. Ranged: bow shot ("attack") and a charged ice volley ("volley").
Build (faces -Z, model left = +X), 32 px tall like the vanilla stray, every part a real bone:
* skull: cranium under a hood, brow ridge over the glowing pale-blue eye sockets, cheekbones that
  frame the nasal cavity, an upper tooth row and a separate hinged jaw (mandible + rami, teeth);
* spine: pelvis (iliac wings, sacrum, pubic bar), lumbar vertebrae, thoracic column; a ribcage of
  separate rib bars (three hoops, the lowest one tapered) with a sternum and collarbones, open in
  between so light falls through; a neck vertebra carries the skull;
* arms: shoulder knob, humerus, elbow knob, radius and ulna side by side, a bony hand (palm,
  fingers, thumb) on the left, a fist round the bow grip on the right;
* legs: femur, knee knob, tibia and fibula, ankle knob, foot with two toes;
* clothing as geometry: a hood that overhangs the face (top, sides, back, a brim lip, a gathered
  point), shoulder yokes, an open cloak (back panel and two front panels that swing on their own,
  held at the throat by an ice clasp), sleeves with a loose rag on the back, thigh wraps; icicles
  hang from the hood, the cloak hems, the sleeves and the wraps;
* frost: a crown of seven ice spikes on the hood, crystal clusters on the shoulders, three shards
  breaking out of the cloak along the spine, crystals on the elbows and knees.
Bow (approved, unchanged in shape): D-shaped self bow (grip, two-segment limbs with recurved frozen
tips, string) in the right fist; the stave lies along Z through the hand, so with the arm raised it
stands upright, string towards the archer.
Texture: vanilla texel density (1 texel per model pixel), painted deliberately, no per-texel noise:
bone in five tones (lit tops, joint ends, dark gaps, a few cracks), crisp ice, cloak cloth with lit
shoulders, fold shadows, AO under the yokes, rime and ragged hems. "_raid" (Kristallbrecher) uses
the same UVs: glacier-blue cloth with ice plates grown onto it and brighter eyes.
"""
from __future__ import annotations

import math as _m
from types import SimpleNamespace

from surface import hexc as _c, texels as _texels
from umr_mob import Bone, clip, cycle, kf, mirror, to_geo_hd, wave


# ---------------------------------------------------------------------------------------- model
def K(kind: str, x: float, y: float, z: float, sx: int, sy: int, sz: int) -> tuple:
    """A cube tagged with the material kind it is painted with (the tag rides along in the cube
    tuple and is read back into ``KINDS`` once all bones exist)."""
    return ((x, y, z), (sx, sy, sz), 0, kind)


KINDS: dict = {}


def _spike(name: str, cx: float, cz: float, base: tuple[int, int], tip: int, tilt: tuple[float, float]) -> Bone:
    """Ice spike standing on the hood top (y 33): a 2x2 (or 2x1) foot and a 1x1 point."""
    bw, bd = base
    cubes = [K("crown", cx - bw / 2, 33, cz - bd / 2, bw, 2, bd)]
    if tip:
        cubes.append(K("crown", cx - 0.5, 35, cz - 0.5, 1, tip, 1))
    return Bone(name, "ice_crown", (cx, 33.25, cz), rotation=(tilt[0], 0, tilt[1]), cubes=cubes)


def _shard(name: str, y: float, cx: float, tip: int) -> Bone:
    """Ice shard growing from the spine, breaking out through the back of the cloak, leaning back."""
    cubes = [K("ice", cx - 1, y - 1, 2.5, 2, 2, 2)]
    if tip:
        cubes.append(K("ice", cx - 0.5, y + 1, 3, 1, tip, 1))
    return Bone(name, "cloak_back", (cx, y, 3), rotation=(-28, 0, 0), cubes=cubes)


def _ribs() -> list:
    cubes = []
    for y, wide in ((21, True), (19, True), (17, False)):
        for s in (1, -1):
            def bx(x0, w, *rest):
                return x0 if s > 0 else -(x0 + w)
            if wide:   # front bar to the sternum, side bar, back bar to the spine
                cubes += [K("rib_front", bx(1, 2), y, -2, 2, 1, 1), K("rib_side", bx(3, 1), y, -2, 1, 1, 4),
                          K("rib_back", bx(1, 2), y, 1, 2, 1, 1)]
            else:      # lowest hoop tapers in towards the waist
                cubes += [K("rib_front", bx(1, 1), y, -2, 1, 1, 1), K("rib_side", bx(2, 1), y, -2, 1, 1, 4),
                          K("rib_back", bx(1, 1), y, 1, 1, 1, 1)]
    return cubes


def bones() -> list[Bone]:
    core = [
        Bone("root", None, (0, 0, 0)),
        Bone("hips", "root", (0, 12, 0), cubes=[
            K("pelvis", 1, 11.5, -1, 2, 2, 2), K("pelvis", -3, 11.5, -1, 2, 2, 2),   # iliac wings
            K("sacrum", -1, 11, 0, 2, 2, 1), K("pubis", -1, 11.5, -1, 2, 1, 1)]),
        Bone("spine", "hips", (0, 13, 1), cubes=[
            K("spine_core", -0.5, 13, 0.5, 1, 4, 1), K("vert", -1, 14, 0, 2, 1, 2), K("vert", -1, 16, 0, 2, 1, 2)]),
        Bone("chest", "spine", (0, 17, 1), cubes=[
            K("column", -1, 17, 0, 2, 7, 2), K("sternum", -1, 17, -2, 2, 6, 1),
            K("clavicle", 1, 23, -2, 2, 1, 1), K("clavicle", -3, 23, -2, 2, 1, 1),
            K("neck", -0.5, 24, 0.5, 1, 2, 1),
            K("yoke", 3, 23, -3.5, 4, 1, 6), K("yoke", -7, 23, -3.5, 4, 1, 6),       # cloak over the shoulders
            K("clasp", -2, 22.5, -3.5, 4, 1, 1), K("gem", -1, 22, -4, 2, 2, 1),      # frozen clasp at the throat
        ] + _ribs()),
        Bone("head", "chest", (0, 25, 0.5), cubes=[
            K("cranium", -4, 26, -4, 8, 5, 6), K("brow", -4, 29, -5, 8, 1, 1),
            K("cheek", 2, 26, -5, 2, 1, 1), K("cheek", -4, 26, -5, 2, 1, 1),
            K("maxilla", -3, 25, -4.5, 6, 1, 4)]),
        Bone("jaw", "head", (0, 25.5, -1), cubes=[
            K("mandible", -3, 24, -4.5, 6, 1, 4), K("ramus", 3, 24, -1.5, 1, 2, 1), K("ramus", -4, 24, -1.5, 1, 2, 1)]),
        # hood: real cloth hugging the skull. A narrow crown (8 wide) over 10-wide sides, the back
        # stepping down in four ledges (crown -> upper step -> lower step -> cowl) instead of a flat
        # wall, a cowl that flares over the shoulders, a brim overhanging the face, and the gathered
        # point hanging over the cowl on its own bone; icicles at the front corners of the cowl.
        Bone("hood", "head", (0, 32, 0), cubes=[
            K("hood_top", -4, 32, -5, 8, 1, 6),
            K("hood_side", 4, 27, -6, 1, 5, 7), K("hood_side", -5, 27, -6, 1, 5, 7),
            K("hood_side", 4, 27, 1, 1, 3, 2), K("hood_side", -5, 27, 1, 1, 3, 2),
            K("hood_step", -5, 30, 1, 10, 2, 2), K("hood_step", -5, 27, 3, 10, 3, 2),
            K("hood_flare", 4, 25, -5, 2, 2, 9), K("hood_flare", -6, 25, -5, 2, 2, 9), K("hood_flare", -4, 25, 4, 8, 2, 2),
            K("hood_lip", -4, 31, -7, 8, 2, 2),
            # heavy folds standing out of the lower sides and back, resting on the cowl
            K("hood_fold", 5, 27, -3, 1, 4, 1), K("hood_fold", 5, 27, 0, 1, 3, 1),
            K("hood_fold", -6, 27, -3, 1, 4, 1), K("hood_fold", -6, 27, 0, 1, 3, 1),
            K("hood_fold", -4, 27, 5, 1, 2, 1), K("hood_fold", 3, 27, 5, 1, 2, 1),
            K("icicle", 5, 23, -5, 1, 2, 1), K("icicle", -6, 23, -5, 1, 2, 1)]),
        Bone("hood_tip", "hood", (0, 30, 5.5), cubes=[K("hood_tip", -1, 27, 5, 2, 3, 1), K("hood_tip", -0.5, 25, 6, 1, 2, 1)]),
        Bone("ice_crown", "hood", (0, 33.25, 0)),
        _spike("ice_crown_front", 0, -3.5, (2, 2), 4, (14, 0)),
        _spike("ice_crown_front_left", 2.5, -3, (2, 2), 2, (12, 16)),
        _spike("ice_crown_front_right", -2.5, -3, (2, 2), 2, (12, -16)),
        _spike("ice_crown_left", 3, -0.2, (2, 1), 2, (0, 22)),
        _spike("ice_crown_right", -3, -0.2, (2, 1), 2, (0, -22)),
        _spike("ice_crown_back_left", 1.5, 0.2, (1, 2), 1, (-16, 8)),
        _spike("ice_crown_back_right", -1.5, 0.2, (1, 2), 1, (-16, -8)),
        Bone("cloak_back", "chest", (0, 23.5, 2.5), cubes=[
            K("cloak_back", -5, 8.5, 2, 10, 15, 1),
            K("icicle", -4, 6.5, 2, 1, 2, 1), K("icicle", 0, 5.5, 2, 1, 3, 1), K("icicle", 4, 6.5, 2, 1, 2, 1)]),
        _shard("frost_spine_1", 21, 0, 3),
        _shard("frost_spine_2", 18.5, 0.5, 2),
        _shard("frost_spine_3", 16, -0.5, 1),
    ]
    left = [
        Bone("cloak_front_left", "chest", (3, 23.5, -2.5), cubes=[
            K("cloak_front", 2, 10.5, -3, 2, 13, 1), K("icicle", 2, 8.5, -3, 1, 2, 1)]),
        Bone("frost_shoulder_left", "chest", (7, 24, 0), rotation=(0, 0, 18), cubes=[
            K("ice", 6, 24, -1, 2, 2, 2), K("ice", 6.5, 26, -0.5, 1, 2, 1), K("ice", 6, 24, 1, 1, 1, 1)]),
        Bone("arm_left", "chest", (5.5, 22.5, 0), cubes=[
            K("knob", 4.5, 21.5, -1, 2, 2, 2), K("shaft", 5, 17.5, -0.5, 1, 4, 1),
            K("sleeve", 4, 17, -1.5, 3, 6, 3), K("icicle", 6, 15, -1, 1, 2, 1)]),
        Bone("sleeve_rag_left", "arm_left", (5.5, 17, 1.5), cubes=[K("sleeve_rag", 4.5, 14, 1.5, 2, 3, 0)]),
        Bone("arm_left_lower", "arm_left", (5.5, 17, 0), cubes=[
            K("knob", 4.5, 16.5, -1, 2, 1, 2), K("shaft_front", 4.5, 13.5, -1, 1, 3, 1), K("shaft_back", 5.5, 13.5, 0, 1, 3, 1)]),
        Bone("frost_elbow_left", "arm_left_lower", (6, 16, 1), rotation=(-20, 0, 0), cubes=[K("ice", 5.5, 14.5, 1, 1, 2, 1)]),
        Bone("hand_left", "arm_left_lower", (5.5, 13.5, 0), cubes=[
            K("palm", 5, 11.5, -1, 1, 2, 2), K("finger", 5, 9.5, -1, 1, 2, 1), K("finger", 5, 8.5, 0, 1, 3, 1),
            K("thumb", 4, 11, -1, 1, 1, 1)]),
        Bone("leg_left", "hips", (2, 12, 0), cubes=[
            K("shaft", 1.5, 7, -0.5, 1, 5, 1), K("rag", 0.5, 7.5, -1.5, 3, 3, 3), K("icicle", 2.5, 5.5, -1.5, 1, 2, 1)]),
        Bone("leg_left_lower", "leg_left", (2, 6.5, 0), cubes=[
            K("knob", 1, 6, -1, 2, 1, 2), K("shaft_front", 1, 2, -1, 1, 4, 1), K("shaft_back", 2, 2, 0, 1, 4, 1)]),
        Bone("frost_knee_left", "leg_left_lower", (2, 6, -1.5), cubes=[K("ice", 1.5, 4.5, -2, 1, 2, 1)]),
        Bone("foot_left", "leg_left_lower", (2, 2, 0), cubes=[
            K("knob", 1, 1, -1, 2, 1, 2), K("foot", 1, 0, -2, 2, 1, 3), K("toe", 1, 0, -4, 1, 1, 2), K("toe", 2, 0, -3, 1, 1, 1)]),
    ]
    right = mirror([b for b in left if b.name != "hand_left"])
    # The right hand is a fist closed round the bow grip (the left one stays open to draw the string).
    right.append(Bone("hand_right", "arm_right_lower", (-5.5, 13.5, 0), cubes=[
        K("fist", -6.5, 11.5, -1, 2, 2, 2), K("thumb", -4.5, 12, -1.5, 1, 1, 1)]))
    # The approved bow, moved into the new fist: grip centre (-5.5, 12, 0); the stave lies along Z
    # through the hand, so with the arm raised level it stands upright, string towards the archer.
    bow = [
        Bone("bow", "hand_right", (-5.5, 12, 0), cubes=[K("bow", -6, 11, -1.5, 1, 2, 3)]),
        Bone("bow_upper", "bow", (-5.5, 12, -1.5), rotation=(-8, 0, 0), cubes=[K("bow", -6, 11.5, -5.5, 1, 1, 4)]),
        Bone("bow_upper_tip", "bow_upper", (-5.5, 12, -5.5), rotation=(-22, 0, 0), cubes=[
            K("bow", -6, 11.5, -8.5, 1, 1, 3), K("bow", -6, 12.5, -8.5, 1, 1, 1)]),
        Bone("bow_lower", "bow", (-5.5, 12, 1.5), rotation=(8, 0, 0), cubes=[K("bow", -6, 11.5, 1.5, 1, 1, 4)]),
        Bone("bow_lower_tip", "bow_lower", (-5.5, 12, 5.5), rotation=(22, 0, 0), cubes=[
            K("bow", -6, 11.5, 5.5, 1, 1, 3), K("bow", -6, 12.5, 7.5, 1, 1, 1)]),
        # the string in two halves hinged at the nocks, so the draw hand can pull it into a V
        Bone("bow_string", "bow", (-5.6, 14.1, 0)),
        Bone("bow_string_upper", "bow_string", (-5.6, 14.1, -7.5), cubes=[K("bow", -5.6, 13.6, -7.5, 0, 1, 7.5)]),
        Bone("bow_string_lower", "bow_string", (-5.6, 14.1, 7.5), cubes=[K("bow", -5.6, 13.6, 0, 0, 1, 7.5)]),
    ]
    out = core + left + right + bow
    KINDS.clear()
    for b in out:
        for c in b.cubes:
            KINDS[(b.name, tuple(round(v, 3) for v in c[0]), tuple(c[1]))] = c[3] if len(c) > 3 else "?"
    return out


# the face (skull front and jaw front) at 2 texels per pixel: sockets, nasal cavity and single teeth
FACE_DENSITY = {"head:north": 2, "jaw:north": 2}


def post_geo(geo: dict) -> None:
    """Vanilla texel density: per-face UVs at 1 texel per model pixel (the build only switches to
    per-face UVs for density > 1, the surface painter needs them)."""
    hd = to_geo_hd(bones(), "geometry.frost_stray", 1, bounds=(2, 3), sizes=(64, 128, 256), face_density=FACE_DENSITY)
    geo.clear()
    geo.update(hd)


# ---------------------------------------------------------------------------------------- clips
# death heap: skull rotation/offset (in the slumped ribcage's frame), arm and cloak end poses
HX, HY, HZ, PH = 30, 30, 80, [2, -1.7, -1]
AL, AR, CB = [-40, 0, -84], [-38, 0, 88], -10


def clips() -> dict:
    # ---- idle: breathing ribcage, the skull looks round, the jaw chatters in two bursts, the
    # cloak panels and sleeve rags sway after the body, the bow hangs in the loose right hand.
    L = 6.0
    chatter = {0: [0, 0, 0], 1.2: [0, 0, 0], 1.28: [9, 0, 0], 1.36: [2, 0, 0], 1.44: [8, 0, 0], 1.52: [1, 0, 0],
               1.6: [7, 0, 0], 1.7: [0, 0, 0], 4.1: [0, 0, 0], 4.18: [8, 0, 0], 4.26: [1, 0, 0], 4.34: [7, 0, 0],
               4.44: [0, 0, 0], L: [0, 0, 0]}
    idle = {
        "chest": {"rotation": cycle(L / 2, 8, lambda ph: [2 + 1.5 * wave(ph), 0, 0])},
        "spine": {"rotation": cycle(L / 2, 8, lambda ph: [1 + 0.8 * wave(ph, 0.1), 0, 0])},
        "head": {"rotation": cycle(L, 12, lambda ph: [-3 + 2 * wave(2 * ph, 0.3), 16 * wave(ph), 3 * wave(ph, 0.6)])},
        "jaw": {"rotation": kf(chatter)},
        "arm_left": {"rotation": cycle(L / 2, 8, lambda ph: [-3 - 2 * wave(ph), 0, 4 + 1.5 * wave(ph)])},
        "arm_left_lower": {"rotation": cycle(L / 2, 8, lambda ph: [-10 - 3 * wave(ph, 0.1), 0, 0])},
        "hand_left": {"rotation": cycle(L / 2, 8, lambda ph: [6 + 3 * wave(ph, 0.2), 0, -4])},
        "arm_right": {"rotation": cycle(L / 2, 8, lambda ph: [-8 + 2 * wave(ph), 0, -3])},
        "arm_right_lower": {"rotation": cycle(L / 2, 8, lambda ph: [-14 - 2 * wave(ph, 0.1), 0, 0])},
        "leg_left": {"rotation": cycle(L / 2, 8, lambda ph: [-3, 0, -1])},
        "leg_left_lower": {"rotation": cycle(L / 2, 8, lambda ph: [5 + 1 * wave(ph), 0, 0])},
        "leg_right": {"rotation": cycle(L / 2, 8, lambda ph: [-1, 0, 1])},
        "leg_right_lower": {"rotation": cycle(L / 2, 8, lambda ph: [3 + 1 * wave(ph), 0, 0])},
        "foot_left": {"rotation": cycle(L / 2, 8, lambda ph: [-2, 0, 0])},
        "cloak_back": {"rotation": cycle(L / 2, 8, lambda ph: [4 + 2.5 * wave(ph, 0.2), 0, 1.5 * wave(ph, 0.45)])},
        "cloak_front_left": {"rotation": cycle(L / 2, 8, lambda ph: [-4 - 2 * (1 + wave(ph, 0.25)), 0, -1 - wave(ph, 0.4)])},
        "cloak_front_right": {"rotation": cycle(L / 2, 8, lambda ph: [-4 - 2 * (1 + wave(ph, 0.35)), 0, 1 + wave(ph, 0.5)])},
        "sleeve_rag_left": {"rotation": cycle(L / 2, 8, lambda ph: [8 + 6 * wave(ph, 0.3), 0, 0])},
        "sleeve_rag_right": {"rotation": cycle(L / 2, 8, lambda ph: [8 + 6 * wave(ph, 0.4), 0, 0])},
        "ice_crown": {"scale": cycle(L / 2, 6, lambda ph: [1, 1 + 0.04 * wave(ph), 1])},
        "hood_tip": {"rotation": cycle(L, 12, lambda ph: [3 + 2 * wave(2 * ph, 0.4), 0, -6 * wave(ph, 0.1)])},
    }

    # ---- walk: a loose skeleton gait. The knee folds in the swing phase, the foot rolls heel to
    # toe, the hips twist and drop to the swing side while the ribcage counter-rotates, the arms
    # swing opposite with a lagging forearm and a flopping hand, the jaw rattles on every step and
    # the cloak trails behind with the front panels kicked forward by the knees.
    P = 1.2
    k = lambda ph, off=0.0: max(0.0, _m.sin(2 * _m.pi * (ph - 0.25 + off)))     # swing phase 0.25..0.75
    walk = {
        "leg_left": {"rotation": cycle(P, 12, lambda ph: [26 * wave(ph), 0, -1.5])},
        "leg_right": {"rotation": cycle(P, 12, lambda ph: [-26 * wave(ph), 0, 1.5])},
        "leg_left_lower": {"rotation": cycle(P, 12, lambda ph: [6 + 40 * k(ph), 0, 0])},
        "leg_right_lower": {"rotation": cycle(P, 12, lambda ph: [6 + 40 * k(ph, 0.5), 0, 0])},
        "foot_left": {"rotation": cycle(P, 12, lambda ph: [12 * wave(ph, 0.05) - 10 * k(ph), 0, 0])},
        "foot_right": {"rotation": cycle(P, 12, lambda ph: [-12 * wave(ph, 0.05) - 10 * k(ph, 0.5), 0, 0])},
        "hips": {"rotation": cycle(P, 12, lambda ph: [0, -6 * wave(ph), 3 * wave(ph)])},
        "spine": {"rotation": cycle(P, 12, lambda ph: [3, 4 * wave(ph), -1.5 * wave(ph, 0.05)])},
        "chest": {"rotation": cycle(P, 12, lambda ph: [2 + 1.5 * wave(2 * ph, 0.1), 6 * wave(ph), -2 * wave(ph, 0.1)])},
        "head": {"rotation": cycle(P, 12, lambda ph: [-2 + 3 * wave(2 * ph, 0.2), -7 * wave(ph), 2 * wave(ph, 0.15)])},
        "jaw": {"rotation": cycle(P, 12, lambda ph: [2 + 4 * max(0.0, wave(2 * ph, 0.1)), 0, 0])},
        "root": {"position": cycle(P, 12, lambda ph: [0, 0.7 * abs(wave(ph, 0.25)) - 0.6, 0])},
        "arm_left": {"rotation": cycle(P, 12, lambda ph: [-22 * wave(ph), 0, 4])},
        "arm_left_lower": {"rotation": cycle(P, 12, lambda ph: [-10 - 10 * wave(ph, -0.08), 0, 0])},
        "hand_left": {"rotation": cycle(P, 12, lambda ph: [10 * wave(ph, -0.2), 0, -4])},
        "arm_right": {"rotation": cycle(P, 12, lambda ph: [-10 + 10 * wave(ph), 0, -3])},
        "arm_right_lower": {"rotation": cycle(P, 12, lambda ph: [-16 + 6 * wave(ph, -0.08), 0, 0])},
        "cloak_back": {"rotation": cycle(P, 12, lambda ph: [16 + 5 * wave(2 * ph, 0.15), 0, 3 * wave(ph, 0.1)])},
        "cloak_front_left": {"rotation": cycle(P, 12, lambda ph: [-5 - 12 * max(0.0, -wave(ph, -0.05)), 0, -1])},
        "cloak_front_right": {"rotation": cycle(P, 12, lambda ph: [-5 - 12 * max(0.0, wave(ph, -0.05)), 0, 1])},
        "sleeve_rag_left": {"rotation": cycle(P, 12, lambda ph: [14 + 8 * wave(2 * ph, 0.2), 0, 0])},
        "sleeve_rag_right": {"rotation": cycle(P, 12, lambda ph: [14 + 8 * wave(2 * ph, 0.3), 0, 0])},
        "hood_tip": {"rotation": cycle(P, 12, lambda ph: [8 + 5 * wave(2 * ph, 0.25), 0, 6 * wave(ph, 0.2)])},
    }

    # ---- attack: bow shot. Turn side-on and raise the bow arm level (the bow stands upright), the
    # left fingers hook the string (0.3 s) and pull it back to the chin while the limbs bend and the
    # string folds into a V (0.68 s, poses solved so the finger hook sits on the string centre); on
    # release the string snaps forward past rest and quivers, the draw hand flies back open past the
    # cheek, the bow arm kicks up, the jaw drops, the cloak flaps, then everything settles.
    T = (0.3, 0.68, 0.74, 0.86, 1.0)    # nock, full draw, release, recoil peak, settle

    def shot(a, b, c, d):
        return {"rotation": kf({0: [0, 0, 0], T[0]: a, T[1]: b, T[2]: c, T[3]: d, T[4]: [0, 0, 0]})}
    attack = {
        "arm_right": shot([-90, 3.5, 0], [-89.5, 11, 0], [-92, 11, 0], [-102, 9, 0]),
        "arm_right_lower": shot([0, 0, 0], [0, 0, 0], [0, 0, 0], [-8, 0, 0]),
        "arm_left": shot([-49, 33, 51], [-42, 35, 57], [-38, 46, 62], [-30, 34, 40]),
        "arm_left_lower": shot([-0.6, 0, 15], [3.5, -2.8, 36], [4, 0, 58], [0, 0, 24]),
        "hand_left": shot([10, 0, 0], [10, 0, 0], [-25, 0, 0], [-12, 0, 0]),
        "chest": shot([0, -14, 0], [-3, -18, 0], [-3, -18, 0], [-7, -14, 0]),
        "spine": shot([0, -4, 0], [0, -8, 0], [0, -8, 0], [-2, -5, 0]),
        "head": shot([-2, 16, 0], [-3, 24, 2], [-3, 24, 2], [-6, 18, 0]),
        "jaw": shot([0, 0, 0], [0, 0, 0], [9, 0, 0], [4, 0, 0]),
        "bow_upper": shot([-4, 0, 0], [-15, 0, 0], [6, 0, 0], [-2, 0, 0]),
        "bow_lower": shot([4, 0, 0], [15, 0, 0], [-6, 0, 0], [2, 0, 0]),
        "bow_upper_tip": shot([-2, 0, 0], [-8, 0, 0], [5, 0, 0], [0, 0, 0]),
        "bow_lower_tip": shot([2, 0, 0], [8, 0, 0], [-5, 0, 0], [0, 0, 0]),
        "bow_string_upper": shot([8, 0, 0], [42, 0, 0], [-10, 0, 0], [4, 0, 0]),
        "bow_string_lower": shot([-8, 0, 0], [-42, 0, 0], [10, 0, 0], [-4, 0, 0]),
        "cloak_back": shot([4, 0, 4], [6, 0, 6], [12, 0, 2], [18, 0, -2]),
        "cloak_front_left": shot([-4, 0, -2], [-6, 0, -3], [-10, 0, -1], [-14, 0, 0]),
        "cloak_front_right": shot([-4, 0, 2], [-6, 0, 3], [-10, 0, 1], [-14, 0, 0]),
        "leg_left": shot([-10, 0, -3], [-12, 0, -3], [-12, 0, -3], [-10, 0, -3]),
        "leg_left_lower": shot([8, 0, 0], [10, 0, 0], [10, 0, 0], [8, 0, 0]),
        "leg_right": shot([8, 0, 3], [10, 0, 3], [10, 0, 3], [8, 0, 3]),
        "leg_right_lower": shot([4, 0, 0], [6, 0, 0], [6, 0, 0], [8, 0, 0]),
        "sleeve_rag_left": shot([20, 0, 0], [24, 0, 0], [40, 0, 0], [10, 0, 0]),
        "sleeve_rag_right": shot([24, 0, 0], [26, 0, 0], [30, 0, 0], [20, 0, 0]),
    }

    # ---- volley: gather the cold with both arms raised to the sky (the crown flares, the jaw
    # gapes), then thrust both arms forward, crouching into it; the cloak billows.
    vt = {0: None, 0.5: None, 1.2: None, 1.4: None, 1.7: None}

    def v(*poses):
        return {"rotation": kf(dict(zip(vt, [[0, 0, 0], *poses, [0, 0, 0]])))}
    volley = {
        "arm_left": v([-168, 0, -14], [-174, 0, -18], [-92, 0, -6]),
        "arm_right": v([-168, 0, 14], [-174, 0, 18], [-92, 0, 6]),
        "arm_left_lower": v([-12, 0, 0], [-6, 0, 0], [0, 0, 0]),
        "arm_right_lower": v([-12, 0, 0], [-6, 0, 0], [0, 0, 0]),
        "hand_left": v([-20, 0, 0], [-30, 0, 0], [-40, 0, 0]),
        "chest": v([-10, 0, 0], [-12, 0, 0], [10, 0, 0]),
        "head": v([-20, 0, 0], [-24, 0, 0], [8, 0, 0]),
        "jaw": v([10, 0, 0], [18, 0, 0], [12, 0, 0]),
        "cloak_back": v([8, 0, 0], [14, 0, 0], [32, 0, 0]),
        "cloak_front_left": v([-8, 0, -6], [-12, 0, -8], [-4, 0, -2]),
        "cloak_front_right": v([-8, 0, 6], [-12, 0, 8], [-4, 0, 2]),
        "leg_left": v([0, 0, 0], [0, 0, 0], [-16, 0, -2]),
        "leg_left_lower": v([0, 0, 0], [0, 0, 0], [24, 0, 0]),
        "leg_right": v([0, 0, 0], [0, 0, 0], [-10, 0, 2]),
        "leg_right_lower": v([0, 0, 0], [0, 0, 0], [20, 0, 0]),
        "foot_left": v([0, 0, 0], [0, 0, 0], [-8, 0, 0]),
        "foot_right": v([0, 0, 0], [0, 0, 0], [-10, 0, 0]),
    }
    volley["ice_crown"] = {"scale": kf({0: [1, 1, 1], 0.5: [1.15, 1.35, 1.15], 1.2: [1.2, 1.5, 1.2], 1.35: [0.9, 0.8, 0.9], 1.5: [1, 1, 1]})}
    volley["root"] = {"position": kf({0: [0, 0, 0], 0.5: [0, 1, 0], 1.2: [0, 1.5, 0], 1.4: [0, -0.3, 0], 1.7: [0, 0, 0]})}

    # ---- hurt: the hit knocks the ribcage back, every loose bone rattles a beat behind it.
    def rattle(a, s=1.0):
        return {"rotation": kf({0: [0, 0, 0], 0.06: [a[0] * s, a[1] * s, a[2] * s], 0.13: [-a[0] * 0.6 * s, -a[1] * 0.6 * s, -a[2] * 0.6 * s],
                                0.2: [a[0] * 0.35 * s, a[1] * 0.35 * s, a[2] * 0.35 * s], 0.3: [0, 0, 0]})}
    hurt = {"chest": rattle([-10, 10, 4]), "head": rattle([-12, -8, 6]), "jaw": rattle([14, 0, 0]),
            "spine": rattle([-4, 4, -3]), "hips": rattle([0, 0, 3]),
            "arm_left": rattle([-12, 0, -10]), "arm_right": rattle([-8, 0, 8]),
            "arm_left_lower": rattle([-16, 0, 0]), "arm_right_lower": rattle([-10, 0, 0]),
            "hand_left": rattle([20, 0, 0]), "leg_left_lower": rattle([10, 0, 0]),
            "cloak_back": rattle([14, 0, 4]), "cloak_front_left": rattle([-10, 0, -4]),
            "cloak_front_right": rattle([-10, 0, 4]), "sleeve_rag_left": rattle([24, 0, 0]),
            "sleeve_rag_right": rattle([24, 0, 0]), "hood_tip": rattle([18, 0, 8])}

    # ---- death: the bones lose their hold. The skull jerks back with the jaw dropping, the knees
    # buckle and splay, the pelvis drops to the ground, the ribcage folds forward over the legs, the
    # skull tumbles off the neck and rolls onto its side in front of the heap, the arms clatter down
    # beside it and the frozen cloak settles over the pile.
    D = 1.0

    def d(points, pos=None):
        out = {"rotation": kf(points)}
        if pos:
            out["position"] = kf(pos)
        return out
    death = {
        "root": {"position": kf({0: [0, 0, 0], 0.25: [0, -1, 0], 0.6: [0, -9.4, 0], 0.7: [0, -8.8, 0], D: [0, -9, 0]})},
        "leg_left": d({0: [0, 0, 0], 0.25: [-20, 0, -6], 0.6: [-84, 0, -30], 0.72: [-80, 0, -32], D: [-82, 0, -32]}),
        "leg_left_lower": d({0: [0, 0, 0], 0.25: [34, 0, 0], 0.6: [24, 0, 0], 0.72: [14, 0, 0], D: [16, 0, 0]}),
        "foot_left": d({0: [0, 0, 0], 0.6: [-20, 0, 0], D: [-24, 0, 10]}),
        "leg_right": d({0: [0, 0, 0], 0.25: [-16, 0, 6], 0.6: [-82, 0, 24], 0.72: [-78, 0, 26], D: [-80, 0, 26]}),
        "leg_right_lower": d({0: [0, 0, 0], 0.25: [30, 0, 0], 0.6: [30, 0, 0], 0.72: [20, 0, 0], D: [22, 0, 0]}),
        "foot_right": d({0: [0, 0, 0], 0.6: [-20, 0, 0], D: [-24, 0, -10]}),
        "hips": d({0: [0, 0, 0], 0.6: [-6, 0, 0], D: [-8, 0, 0]}),
        "spine": d({0: [0, 0, 0], 0.4: [10, 0, 4], 0.7: [28, 0, 6], D: [30, 0, 6]}),
        "chest": d({0: [0, 0, 0], 0.15: [-10, 0, 0], 0.5: [16, 0, -6], 0.78: [42, 0, -10], 0.86: [38, 0, -10], D: [40, 0, -10]}),
        "head": d({0: [0, 0, 0], 0.15: [-26, 0, 0], 0.45: [-10, 0, 12], 0.75: [HX, HY, HZ], 0.85: [HX - 4, HY, HZ - 4], D: [HX - 2, HY, HZ - 2]},
                  {0: [0, 0, 0], 0.45: [0, 0, 0], 0.75: PH, D: PH}),
        "jaw": d({0: [0, 0, 0], 0.15: [26, 0, 0], 0.5: [14, 0, 6], 0.8: [24, 0, 10], D: [22, 0, 10]}),
        "arm_left": d({0: [0, 0, 0], 0.2: [-20, 0, -24], 0.6: [AL[0] * 0.6, 0, AL[2] * 0.6], 0.8: AL, 0.9: [AL[0] + 4, 0, AL[2] + 4], D: AL}),
        "arm_left_lower": d({0: [0, 0, 0], 0.4: [-20, 0, 0], 0.8: [-30, 0, 10], D: [-28, 0, 10]}),
        "hand_left": d({0: [0, 0, 0], 0.8: [30, 0, 10], D: [28, 0, 10]}),
        "arm_right": d({0: [0, 0, 0], 0.2: [-16, 0, 20], 0.6: [AR[0] * 0.6, 0, AR[2] * 0.6], 0.8: AR, 0.9: [AR[0] + 4, 0, AR[2] - 4], D: AR}),
        "arm_right_lower": d({0: [0, 0, 0], 0.4: [-16, 0, 0], 0.8: [-26, 0, -10], D: [-24, 0, -10]}),
        "cloak_back": d({0: [0, 0, 0], 0.4: [14, 0, 0], 0.7: [CB + 10, 0, 4], 0.84: [CB - 6, 0, 4], D: [CB, 0, 4]}),
        "cloak_front_left": d({0: [0, 0, 0], 0.4: [-20, 0, -8], 0.8: [8, 0, -20], D: [10, 0, -20]}),
        "cloak_front_right": d({0: [0, 0, 0], 0.4: [-20, 0, 8], 0.8: [8, 0, 20], D: [10, 0, 20]}),
        "ice_crown": {"position": kf({0: [0, 0, 0], 0.5: [0, 1.5, -1], D: [0, -0.5, -1.5]}),
                      "rotation": kf({0: [0, 0, 0], D: [20, 0, 14]})},
    }
    return {"idle": clip(L, idle, loop=True), "walk": clip(P, walk, loop=True), "attack": clip(1.0, attack),
            "volley": clip(1.7, volley), "hurt": clip(0.3, hurt), "death": clip(D, death, loop="hold_on_last_frame")}


# ---------------------------------------------------------------------------------------- texture
BONE = ["#3f5262", "#6f8898", "#9fb6c4", "#c8dae3", "#eaf5f9"]   # crack, shade, mid, base, lit
HOLLOW = "#16212b"                                               # sockets, nose cavity, mouth
ICE = ["#1d4a73", "#3479b0", "#62bde6", "#aee6f8", "#effcff"]    # deep, shade, cyan core, light, top
RIME = ["#9cc6d3", "#d6eff6"]                                    # frost crust on cloth and bone
WOOD = ["#4a4352", "#6e6679", "#968fa3"]                         # frost-silvered bow wood
LEATHER = ["#1c1a20", "#2e2934", "#4a4152"]
STRING = "#e6f2f6"

PALETTES = {
    False: {"cloth": ["#141d23", "#202e36", "#2c3e47", "#3a515a", "#4b656d", "#627f86"],
            "eye": ["#2a86c8", "#74d0ff", "#e4faff"], "plates": False},
    # Kristallbrecher (Living-Raid): glacier-blue rags studded with ice plates, white-hot eyes
    True: {"cloth": ["#0f2234", "#183552", "#21476c", "#2d5b85", "#3d73a0", "#5590bd"],
           "eye": ["#74d0ff", "#c8f2ff", "#ffffff"], "plates": True},
}

_FACE = {(0, 0, -1): "north", (0, 0, 1): "south", (1, 0, 0): "west", (-1, 0, 0): "east",
         (0, 1, 0): "up", (0, -1, 0): "down"}


def _ctx(bone: str, cube: dict, tx: int, ty: int, p, n, pal: dict) -> SimpleNamespace:
    face = _FACE[tuple(n)]
    uv = cube["uv"][face]
    i, j = tx - int(uv["uv"][0]), ty - int(uv["uv"][1])
    w, h = int(uv["uv_size"][0]), int(uv["uv_size"][1])
    kind = KINDS.get((bone, tuple(round(v, 3) for v in cube["origin"]), tuple(cube["size"])), "?")
    left = ("_left" in bone) if ("_left" in bone or "_right" in bone) else (cube["origin"][0] + cube["size"][0] / 2) >= 0
    if bone.startswith("bow"):
        left = False
    outer = face in ("west", "east") and ((face == "west") == left)
    return SimpleNamespace(bone=bone, kind=kind, face=face, i=i, j=j, w=w, h=h, x=_m.floor(p[0]), y=_m.floor(p[1]),
                           z=_m.floor(p[2]), px=p[0], py=p[1], pz=p[2], left=left, outer=outer,
                           side=face in ("west", "east"), size=tuple(cube["size"]), origin=tuple(cube["origin"]),
                           pal=pal, cloth=pal["cloth"])


def _b(t: int):
    return _c(BONE[max(0, min(4, t))])


def _cl(c, t: int):
    return _c(c.cloth[max(0, min(5, t))])


# ---- ice
def _ice(c, glow: bool = False):
    """Crisp ice: light top edge, cyan core on the lit faces, darker blue shade on the far faces."""
    if c.face == "up":
        return (_c(ICE[4]), glow)
    if c.face == "down":
        return _c(ICE[1])
    lit = c.face == "north" or c.outer
    if c.j == 0:
        return (_c(ICE[4] if lit else ICE[3]), glow)
    if c.j == c.h - 1 and c.h > 2:
        return _c(ICE[1] if lit else ICE[0])
    if lit:
        return _c(ICE[3] if c.i == 0 and c.w > 1 else ICE[2])
    return _c(ICE[2] if c.i == 0 and c.w > 1 else ICE[1])


def _icicle(c):
    """Hanging icicle: frozen light where it grows out of the cloth, cyan body, dark-blue point."""
    if c.face == "up":
        return _c(ICE[3])
    if c.face == "down":
        return _c(ICE[0])
    lit = c.face == "north" or c.outer
    if c.j == 0:
        return _c(ICE[4] if lit else ICE[3])
    if c.j == c.h - 1:
        return _c(ICE[1] if lit else ICE[0])
    return _c(ICE[2] if lit else ICE[1])


# ---- bone
def _base(c) -> int:
    """Light from above: tops lit, the front and the outer side base, inner side and back mid,
    undersides in shade."""
    f = c.face
    if f == "up":
        return 4
    if f == "down":
        return 1
    if f == "north" or c.outer:
        return 3
    return 2


def _limb(c):
    k, f = c.kind, c.face
    t = _base(c)
    if k == "knob":                                          # joint knob: rimed top, lit front
        if f == "up":
            return _c(RIME[1]) if c.i == 0 and c.j == 0 else _b(4)
        return _b(t if c.h > 1 and c.j == 0 else t - (0 if f != "south" else 0))
    if k == "shaft":                                         # humerus / femur: lit head, shaft, crack
        if f in ("up", "down"):
            return _b(t)
        if c.j == 0:
            return _b(t + 1)
        if c.j == c.h - 1:
            return _b(t - 1)
        if c.outer and c.j == 2 and c.left:
            return _b(0)
        return _b(t)
    if k == "shaft_front":                                   # radius / tibia: the crest catches the light
        if f == "north":
            return _b(4 if 0 < c.j < c.h - 1 else 3)
        if f in ("up", "down"):
            return _b(t)
        if c.j == c.h - 1:
            return _b(t - 1)
        return _b(t)
    if k == "shaft_back":                                    # ulna / fibula: set back, in its shadow
        if f in ("up", "down"):
            return _b(t - 1)
        if f == "north":
            return _b(1)                                     # facing the other bone across the gap
        return _b(t - 1 if c.j == c.h - 1 else t)
    if k == "palm":
        return _b(t if f != "down" else 1)
    if k == "finger":                                        # knuckle line, darker towards the tip
        if f in ("up", "down"):
            return _b(t)
        if c.j == 0:
            return _b(1)
        return _b(t if c.j < c.h - 1 else t + 1)
    if k == "thumb":
        return _b(t)
    if k == "fist":                                          # curled fingers: knuckles and gaps
        if f == "north":
            if c.j == 0:
                return _b(4 if c.i % 2 == 0 else 2)
            return _b(2 if c.i % 2 == 0 else 1)
        if f == "up":
            return _b(4 if c.j < 1 else 3)
        if f == "down":
            return _b(1)
        return _b(t if c.j == 0 else t - 1)
    if k == "foot":
        if f == "up":
            return _b(3 if c.j < 2 else 2)                   # metatarsals catch the light in front
        return _b(t - 1 if f != "north" else 3)
    if k == "toe":
        if f == "up":
            return _b(4 if c.j == 0 else 3)
        return _b(t)
    return _b(t)


def _trunk(c):
    k, f, x, y = c.kind, c.face, c.x, c.y
    t = _base(c)
    if k in ("pelvis", "pubis"):
        if f == "up":
            return _b(4 if c.j == 0 or c.j == c.h - 1 else 3)     # rim of the iliac crest
        if f == "north":
            return _b(3 if c.j == 0 else 2)
        if f == "down":
            return _b(1)
        return _b(2)
    if k == "sacrum":                                        # sacral holes in a row
        if f == "south":
            return _b(0) if c.i == 1 and c.j == 0 else _b(2)
        return _b(t - 1)
    if k == "spine_core":
        return _b(1)
    if k == "vert":
        if f == "south":
            return _b(3)
        return _b(t if f != "north" else 2)
    if k == "column":                                        # thoracic vertebrae and discs
        if f in ("up", "down"):
            return _b(t)
        seg = (y % 2 == 0)
        if f == "north":                                     # inside the ribcage, in shadow
            return _b(2 if seg else 1)
        if f == "south":
            return _b(3 if seg else 1)
        return _b(2 if seg else 1)
    if k == "sternum":
        if f == "north":
            if c.j == 0:
                return _b(4)                                 # manubrium
            if c.j == c.h - 1:
                return _b(2 if c.i == 0 else 3)              # xiphoid tip
            return _b(4 if (y % 2 == 1) else 3) if c.i == 1 else _b(3 if (y % 2 == 1) else 2)
        if f == "south":
            return _b(1)
        return _b(t)
    if k in ("rib_front", "rib_side", "rib_back", "clavicle"):
        if f == "up":
            if k == "rib_side" and c.j == 0 and y == 21:
                return _c(RIME[1])
            return _b(4)
        if f == "down":
            return _b(1)
        if k == "clavicle":
            return _b(4 if f == "north" else 2)
        if k == "rib_front":
            if f == "north":                                 # brighter where the rib bends round
                outer_end = (c.i == c.w - 1) if c.left else (c.i == 0)
                if outer_end and y == 19:
                    return _c(RIME[1])
                return _b(4 if outer_end else 3)
            return _b(2)
        if k == "rib_side":
            if c.side and c.outer:                           # front half lit, back half shade
                front = c.i < 2 if c.face == "west" else c.i >= c.w - 2
                if y == 17 and not front:
                    return _c(RIME[0])
                return _b(3 if front else 2)
            if f == "north":
                return _b(3)
            return _b(1)
        return _b(2 if f == "south" else 1)                 # back bars
    if k == "neck":
        return _b(2 if f != "down" else 1)
    return _b(t)


def _face2(c):
    """Skull front at 2 texels per pixel (X2/Y2 = half-pixel grid, a2 counted from the centre)."""
    k = c.kind
    X2, Y2 = _m.floor(c.px * 2), _m.floor(c.py * 2)
    a2 = X2 if X2 >= 0 else -X2 - 1
    eye = c.pal["eye"]
    if k == "cranium":
        if 54 <= Y2 <= 57 and 1 <= a2 <= 5:                  # eye socket, rounded corners
            if (a2 in (1, 5)) and Y2 in (54, 57):
                return _b(1)
            if Y2 in (55, 56) and a2 in (2, 3):              # the cold light deep in the socket
                return (_c({(2, 56): eye[2], (3, 56): eye[1], (2, 55): eye[1], (3, 55): eye[0]}[(a2, Y2)]), True)
            if (a2, Y2) == (4, 56):
                return (_c(eye[0]), True)                    # faint glow spilling to the outer rim
            return _c(HOLLOW)
        if 54 <= Y2 <= 57:
            if a2 == 0:
                return _b(3 if Y2 >= 56 else 2)              # bridge of the nose
            return _b(2 if a2 == 6 else 1)                   # temples in the hood's shadow
        if Y2 in (52, 53):                                   # nasal cavity: narrow top, wider bottom
            if a2 == 0 or (Y2 == 52 and a2 == 1):
                return _c(HOLLOW)
            if Y2 == 53 and a2 == 1:
                return _b(1)
            return _b(2 if a2 < 4 else 1)
        if Y2 >= 62:
            return _b(1)
        if (X2, Y2) in ((1, 61), (2, 60)):
            return _b(0)                                     # frost crack running up from the brow
        return _b(2)                                         # forehead in the shadow of the brim
    if k == "brow":
        if (X2, Y2) in ((1, 59), (2, 58)):
            return _b(0)
        if Y2 == 58:
            return _b(4 if 1 <= a2 <= 5 else 3)              # lit lower edge over the sockets
        return _b(3 if a2 else 2)
    if k == "cheek":
        if Y2 == 53:
            return _b(4 if a2 < 6 else 3)
        return _b(3 if a2 < 6 else 2)
    if k == "maxilla":                                       # upper teeth, one missing
        n = X2 + 6                                           # 0..11 from the right corner
        if n in (0, 11):
            return _b(2 if Y2 == 51 else 1)
        if n in (7, 8):
            return _c(HOLLOW) if Y2 == 50 else _b(1)        # gap of a lost tooth
        if n in (3, 6, 9):
            return _b(1) if Y2 == 51 else _c(HOLLOW)        # dark seams between the teeth
        return _b(4 if Y2 == 51 else 3)
    if k == "mandible":
        n = X2 + 6
        if Y2 == 49:                                         # lower teeth
            if n in (0, 11):
                return _b(2)
            return _c(HOLLOW) if n in (2, 5, 8) else _b(3)
        return _b(3 if n in (5, 6) else 2)                   # jaw bone, chin lit
    if k == "ramus":
        return _b(2)
    return _b(2)


def _skull(c):
    k, f, x = c.kind, c.face, c.x
    ax = x if x >= 0 else -x - 1                             # 0..3 from the centre outwards
    if f == "north" and c.bone in ("head", "jaw"):
        return _face2(c)
    if k == "cranium":
        return _b(1 if f == "down" else 2)
    if k == "brow":
        if f == "down":
            return _c(HOLLOW) if ax in (1, 2) else _b(1)
        return _b(2)
    if k == "cheek":
        return _b({"up": 3, "down": 1}.get(f, 2))
    if k == "maxilla":                                       # dark palate behind the teeth
        if f == "down":
            return _b(3) if c.j == 0 and ax < 3 else _c(HOLLOW)
        return _b(2 if f != "south" else 1)
    if k == "mandible":
        if f == "up":
            return _b(3) if c.j == 0 and ax < 3 else _c(HOLLOW)
        if f == "down":
            return _b(2 if ax == 0 and c.j < 2 else 1)       # chin catches a little light
        return _b(2)
    if k == "ramus":
        return _b(2 if f in ("west", "east") else 1)
    return _b(2)


# ---- cloth
def _plate(c, cells) -> object:
    """Raid ice plates: 2x2 facets (light top-left, dark bottom-right) at fixed face cells."""
    if not c.pal["plates"]:
        return None
    for (kind, face, i0, j0) in cells:
        if kind == c.kind and face == c.face:
            di, dj = c.i - i0, c.j - j0
            if 0 <= di <= 1 and 0 <= dj <= 1:
                return _c(ICE[(4, 3, 2, 1)[dj * 2 + di]])
    return None


PLATES = [("cloak_back", "south", 2, 3), ("cloak_back", "south", 6, 8), ("hood_side", "west", 6, 1),
          ("hood_side", "east", 3, 1), ("sleeve", "west", 1, 1), ("sleeve", "east", 0, 1),
          ("cloak_front", "north", 0, 4), ("hood_step", "south", 3, 0), ("hood_flare", "south", 2, 0), ("rag", "north", 1, 0)]


def _tone_down(y: int, top: int, hem: int, base: int = 4) -> int:
    """Hanging cloth: lit just under the top, one step darker per few rows, darkest at the hem."""
    if y >= top - 1:
        return base + 1
    if y <= hem + 1:
        return base - 2
    return base if y >= top - 5 else base - 1


# lowest opaque row per column of the cloak back (x -5..4): ragged hem with three icicle columns
BACK_HEM = {-5: 11, -4: 8, -3: 10, -2: 12, -1: 9, 0: 8, 1: 11, 2: 13, 3: 10, 4: 8}
BACK_HOLES = {(-3, 15), (2, 17), (2, 16)}
BACK_FOLDS = (-3, 1, 3)
FRONT_HEM = [10, 12]         # cloak front panel, from the opening outwards (icicle under the inner column)


def _cloak_back(c):
    f, x, y = c.face, c.x, c.y
    if f == "down":
        return None
    if f == "up":
        return _cl(c, 4)
    if f in ("north", "south"):
        hem = BACK_HEM.get(x, 8)
        if y < hem or (x, y) in BACK_HOLES:
            return None
        if f == "north":                                    # inside of the cloak
            return _cl(c, 1 if y < 21 else 2)
        plate = _plate(c, PLATES)
        if plate:
            return plate
        if y == hem:
            return _c(RIME[0]) if BACK_HEM[x] in (8,) else _cl(c, 1)
        if (x, y - 1) in BACK_HOLES or (x, y + 1) in BACK_HOLES:
            return _cl(c, 1)                                 # torn edges round the holes
        t = _tone_down(y, 23, hem)
        if y <= 21:
            if x in BACK_FOLDS:
                t -= 1                                       # fold shadow
            elif x - 1 in BACK_FOLDS:
                t += 1                                       # lit crest next to it
        if y == 23 and x in (-4, 0, 3):
            return _c(RIME[1])
        return _cl(c, t)
    edge_x = 4 if f == "west" else -5                        # side edge follows the edge column's hem
    if y < BACK_HEM[edge_x]:
        return None
    return _cl(c, 2 if y < 20 else 3)


def _cloak_front(c):
    f, y = c.face, c.y
    if f == "down":
        return None
    if f == "up":
        return _cl(c, 4)
    # column counted from the opening (inner edge) outwards
    col = (c.x - 2) if c.left else (-3 - c.x)
    if f in ("north", "south"):
        hem = FRONT_HEM[max(0, min(1, col))]
        if y < hem:
            return None
        if f == "south":
            return _cl(c, 1)
        plate = _plate(c, PLATES)
        if plate:
            return plate
        if y == hem:
            return _c(RIME[0]) if col == 0 else _cl(c, 1)
        if y >= 22:
            return _cl(c, 5 if col == 1 else 4)
        t = _tone_down(y, 23, hem)
        return _cl(c, t - 1 if col == 1 and y < 19 else t)  # a fold down the outer column
    inner = (f == "east") == c.left                          # the edge along the opening
    if y < FRONT_HEM[0 if inner else 1]:
        return None
    if inner:                                                # frost-rimed trim along the opening
        return _c(RIME[1]) if y in (22, 18, 14) else _c(RIME[0]) if y % 4 == 0 else _cl(c, 4)
    return _cl(c, 2)


def _yoke(c):
    f = c.face
    if f == "up":                                            # frost settled on the shoulder
        if (c.i, c.j) in ((0, 1), (1, 2), (3, 4), (2, 0)):
            return _c(RIME[1])
        if (c.i, c.j) in ((0, 3), (2, 5), (3, 1)):
            return _c(RIME[0])
        return _cl(c, 5)
    if f == "down":
        return _cl(c, 1)
    if f == "north":
        return _cl(c, 4)
    if c.side:
        return _cl(c, 4 if c.outer else 2)
    return _cl(c, 3)


SLEEVE_HEM = {"north": [17, 18, 17], "outer": [18, 17, 19], "south": [17, 19, 18], "inner": [19, 18, 19]}


def _sleeve(c):
    f, y = c.face, c.y
    if f == "down":
        return None                                          # open sleeve
    if f == "up":
        return _cl(c, 2)
    role = "outer" if c.outer else ("inner" if c.side else f)
    col = c.i if c.left or role in ("outer", "inner") else c.w - 1 - c.i
    hem = SLEEVE_HEM[role][min(col, 2)]
    if y < hem:
        return None
    plate = _plate(c, PLATES)
    if plate:
        return plate
    if y == 22:
        return _cl(c, 2)                                     # AO under the yoke
    if y == hem:
        return _c(RIME[0]) if (role, col) in (("outer", 1), ("north", 0)) else _cl(c, 1)
    t = {"outer": 4, "north": 4, "south": 3, "inner": 2}[role]
    if role in ("outer", "north") and col == 1 and y < 21:
        t -= 1                                               # fold
    return _cl(c, t)


def _sleeve_rag(c):
    col = c.i if c.face == "north" else c.w - 1 - c.i
    hem = (14, 15)[col % 2]
    if c.y < hem:
        return None
    return _cl(c, 2 if c.face == "south" else 1) if c.y > hem else _cl(c, 1)


RAG_HEM = {"north": [8, 8, 9], "outer": [8, 9, 8], "south": [9, 8, 8], "inner": [9, 8, 9]}


def _rag(c):
    f, y = c.face, c.y
    if f == "down":
        return None
    if f == "up":
        return _cl(c, 1)
    role = "outer" if c.outer else ("inner" if c.side else f)
    col = min(c.i, 2)
    hem = RAG_HEM[role][col]
    if y < hem:
        return None
    plate = _plate(c, PLATES)
    if plate:
        return plate
    if y == 10:
        return _cl(c, 1)                                     # shadow under the cloak and the pelvis
    if y == hem:
        return _cl(c, 0)
    band = (y + col) % 3 == 0                                # wrapped strips running round the thigh
    t = {"outer": 4, "north": 3, "south": 2, "inner": 1}[role]
    return _cl(c, t - 1 if band else t)


def _hood(c):
    k, f, x, y, z = c.kind, c.face, c.x, c.y, c.z
    if k == "hood_top":
        if f == "up":
            if z == 0 and x in (-4, 3):
                return _cl(c, 2)                             # top-back corners fall away into shadow
            if z == 0:
                return _cl(c, 3)
            if (x, z) in ((-4, -5), (3, -4), (2, -1), (-4, -2)):
                return _c(RIME[1])
            if (x, z) in ((-3, -5), (2, -5), (-1, -1), (3, -2)):
                return _c(RIME[0])
            if x in (-1, 0) and z > -5:
                return _cl(c, 4)                             # seam along the crown of the hood
            return _cl(c, 5)
        if f == "down":
            return _cl(c, 0)
        if f == "south":
            return _cl(c, 2 if x in (-4, 3) else 3)
        return _cl(c, 4)
    if k == "hood_lip":
        if f == "north":
            if c.j == 0:
                return _c(RIME[1]) if x in (-3, 1, 3) else _c(RIME[0]) if x in (-5, -1) else _cl(c, 5)
            if x in (-3, 2):
                return None                                  # torn brim edge
            return _cl(c, 3 if x in (-2, 0, 4) else 4)
        if f == "up":
            return _c(RIME[0]) if x % 3 == 0 else _cl(c, 5)
        if f == "down":
            return _cl(c, 0)
        if f == "south":
            return _cl(c, 1)
        return _cl(c, 4)
    if k == "hood_side":
        if f == "up":
            return _cl(c, 4)
        if f == "down":
            return _cl(c, 1)
        if f == "north":                                     # front edge framing the face
            return _cl(c, 4 if y >= 30 else 3)
        if f == "south":
            return _cl(c, 2)
        if not c.outer:                                      # inside of the hood, in deep shadow
            return _cl(c, 0 if z < -4 else 1)
        zz = z + 6                                           # 0 front .. 8 back
        plate = _plate(c, PLATES)
        if plate:
            return plate
        if zz >= 7:                                          # back part under the steps: in shade
            return _cl(c, 2 if zz == 8 or y == 27 else 3)
        if y == 31:
            return _c(RIME[1]) if zz in (1, 5) else _cl(c, 5)
        if zz in (3, 6) and y <= 30:
            return _cl(c, 2)                                 # folds hanging straight down
        if zz in (2, 5) and y <= 30:
            return _cl(c, 5)                                 # their lit crests
        return _cl(c, 4 if y >= 29 else 3)
    if k == "hood_step":                                     # the back of the hood falling in ledges
        upper = c.size[1] == 2
        if f == "up":
            if x in (-5, 4):
                return _cl(c, 2)                             # corners round off into shadow
            if (x + 2 * c.j) % 5 == 0:
                return _c(RIME[0] if upper else RIME[1])
            return _cl(c, 4 if upper else 3)
        if f == "down":
            return _cl(c, 1)
        if f == "north":
            return _cl(c, 1)
        if c.side:
            return _cl(c, 3 if c.j == 0 else 2)
        plate = _plate(c, PLATES)
        if plate:
            return plate
        if x in (-5, 4):
            return _cl(c, 1)                                 # the sides turn away
        if x in (-3, 0, 2):
            return _cl(c, 2)                                 # vertical fold columns
        if x in (-2, 1, 3):
            return _cl(c, 4 if c.j == 0 else 3)              # their lit crests
        return _cl(c, 4 if c.j == 0 else 3)
    if k == "hood_flare":                                    # cowl over the shoulders: ledge, folds, hem
        if f == "up":
            return _c(RIME[1]) if (c.i + c.j) % 4 == 0 else _c(RIME[0]) if (c.i + c.j) % 4 == 2 else _cl(c, 4)
        if f == "down":
            return _cl(c, 0)
        inner = (c.side and not c.outer) or (f == "north" and c.size[2] == 2)
        if inner:
            return _cl(c, 0)
        if y == 25:                                          # ragged frozen hem
            u = c.i
            if u % 5 == 3:
                return None
            return _c(RIME[0]) if u % 5 == 1 else _cl(c, 1)
        u = c.i
        if u % 4 == 2:
            return _cl(c, 2)
        return _cl(c, 4 if f in ("north", "south") and c.size[2] == 9 else 3)
    if k == "hood_fold":                                     # fold ridge: lit crest, shaded flanks
        if f == "up":
            return _c(RIME[0])
        if f == "down":
            return _cl(c, 1)
        if c.outer or f == "south" and c.size[1] == 2:
            return _cl(c, 4 if c.j == 0 else 3)
        if f == "north":
            return _cl(c, 3 if c.j == 0 else 2)
        return _cl(c, 1)
    if k == "hood_tip":                                      # gathered point hanging over the cowl
        if f == "up":
            return _cl(c, 4)
        if f == "down":
            return _c(RIME[1]) if c.size[0] == 1 else _cl(c, 1)
        if c.size[0] == 1:
            return _c(RIME[0]) if c.j == 1 else _cl(c, 2)
        if f == "south":
            return _cl(c, 4 if c.j == 0 else 3) if c.i == 0 else _cl(c, 2)
        return _cl(c, 3 if c.j == 0 else 2)
    return _cl(c, 3)


# ---- ice details
def _clasp(c, gem: bool):
    if gem:
        if c.face == "north":
            return (_c(ICE[(4, 3, 3, 2)[c.j * 2 + c.i]]), True)
        return _ice(c, glow=c.face == "up")
    return _ice(c)


# ---- bow
def _bow(c):
    f = c.face
    if c.bone.startswith("bow_string"):
        return _c(STRING)
    if c.bone == "bow":                                      # leather-wrapped grip, raised band
        if f == "down":
            return _c(LEATHER[0])
        if f == "up":
            return _c(LEATHER[2])
        return _c(LEATHER[2] if c.z == 0 and c.side or f in ("north", "south") and c.j == 0 else LEATHER[1])
    az = abs(c.pz)
    if c.bone.endswith("_tip") and (az >= 7 or c.size == (1, 1, 1)):
        return _ice(c)                                       # frozen recurved tips and nocks
    if f == "up":
        return _c(WOOD[2])                                   # belly towards the string, lit
    if f in ("down", "north", "south"):
        return _c(WOOD[0])
    if c.bone.endswith("_tip") and az < 6.6:
        return _c(WOOD[0])                                   # joint between the limb segments
    return _c(WOOD[1])


# ---- dispatch
LIMB = {"knob", "shaft", "shaft_front", "shaft_back", "palm", "finger", "thumb", "fist", "foot", "toe"}
TRUNK = {"pelvis", "pubis", "sacrum", "spine_core", "vert", "column", "sternum", "rib_front", "rib_side",
         "rib_back", "clavicle", "neck"}
SKULL = {"cranium", "brow", "cheek", "maxilla", "mandible", "ramus"}


def _paint(c):
    k = c.kind
    if c.bone.startswith("bow"):
        return _bow(c)
    if k == "crown":
        return _ice(c, glow=True)
    if k == "ice":
        return _ice(c)
    if k == "icicle":
        return _icicle(c)
    if k in ("clasp", "gem"):
        return _clasp(c, k == "gem")
    if k in LIMB:
        return _limb(c)
    if k in TRUNK:
        return _trunk(c)
    if k in SKULL:
        return _skull(c)
    if k.startswith("hood"):
        return _hood(c)
    return {"cloak_back": _cloak_back, "cloak_front": _cloak_front, "yoke": _yoke, "sleeve": _sleeve,
            "sleeve_rag": _sleeve_rag, "rag": _rag}.get(k, lambda c: None)(c)


def _material(raid: bool):
    pal = PALETTES[raid]

    def material(p, cube, name):
        if not KINDS:
            bones()
        for tx, ty, point, normal in _texels(cube):
            out = _paint(_ctx(name, cube, tx, ty, point, normal, pal))
            colour, glow = out if isinstance(out, tuple) and len(out) == 2 and not isinstance(out[0], int) else (out, False)
            if colour is None:
                continue
            p.img.putpixel((tx, ty), colour)
            if glow:
                p.glow.putpixel((tx, ty), colour)
    return material


SPEC = {
    "name": "Frost Stray", "name_de": "Frost-Eiswanderer", "faction": "Living",
    "summary": "Zum Frost-Wiedergänger gewordener Streuner: ein ganzes, bereiftes Skelett mit klappernder Kinnlade, einzelnen Rippenbögen, Elle und Speiche, knöchernen Händen und Füssen, darüber eine offene, gefrorene Kutte mit überhängender Kapuze, schwingenden Mantelbahnen und Eiszapfen an jedem Saum. Eiskristalle wachsen aus Schultern, Gelenken und Wirbelsäule, eine Krone aus Eisstacheln sitzt auf der Kapuze, die Augenhöhlen leuchten blassblau. Spannt den Bogen seitlich stehend bis ans Kinn und bricht im Tod zu einem Knochenhaufen unter dem Mantel zusammen.",
    "abilities": ["Eisbogen-Schuss mit Verlangsamung", "Aufgeladene Eissalve", "Leuchtende Eiskrone"],
    "sounds": ["frost_stray/ambient", "frost_stray/hurt", "frost_stray/death", "frost_stray/volley"],
    "triggers": ["volley"],
    "density": 1, "post_geo": post_geo, "bones": bones, "clips": clips, "scale": 1.0, "bounds": (2, 3),
    "materials": [("*", _material(False))],
    "texture_variants": {"_raid": [("*", _material(True))]},
}
