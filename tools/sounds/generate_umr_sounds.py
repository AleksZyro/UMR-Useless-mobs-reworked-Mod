"""Generate every UMR mob's own sounds (original, deterministic) and register them in sounds.json.

Each recipe follows the natural model (Andrin: sounds like nature, own effects, no vanilla stand-ins):
bat social calls and wing flutter, ocelot chirp-meow and hiss, polar bear chuffs and roar, squid
water pressure and sucker pops, axolotl squeaks, root creaks, bone rattle and splintering ice,
coral gurgles, allay chimes, spider hiss and silk, mite screech, void whispers, warden wood groans.
Every event has several variants (seeded), so repeated sounds do not repeat exactly.
Every file is finished the same way (umr_sfx.finish): DC removed, inaudible tail trimmed, faded at both
ends, and gained to the loudness target of its kind (ambient / hurt / death / ability) under a peak ceiling.

Usage: python tools/sounds/generate_umr_sounds.py   (writes sounds/entity/<mob>/<event>_<n>.ogg)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from umr_sfx import (PEAK_CEILING, RATE, chirp, clicks, curve, decay, env, highpass, loudness,  # noqa: E402
                     lowpass, mix, n_samples, place, reverb, save, shaped, timeline, tone, underwater, voice,
                     white)

ROOT = Path(__file__).resolve().parents[2]
SOUNDS = ROOT / "src/main/resources/assets/usless_mobs/sounds"
SOUNDS_JSON = ROOT / "src/main/resources/assets/usless_mobs/sounds.json"


def jitter(v: int, spread: float = 0.08) -> float:
    return 1.0 + spread * math.sin(v * 2.39996 + 0.7)


# ---------------------------------------------------------------- living bat (microbat)
def bat_ambient(v):  # audible social calls: short downward FM squeaks in a little bout
    dur = 0.55
    out = np.zeros(int(dur * RATE))
    for i, at in enumerate((0.02, 0.13, 0.22 + 0.02 * v)):
        f0 = (5200 - 300 * i) * jitter(v)
        sq = chirp(f0, f0 * 0.55, 0.05, 0.6) * decay(0.05, 40, 0.002)
        out += place(dur, sq, at, 0.9 - 0.2 * i)
    return reverb(out, 0.35, 0.3, 300 + v, 5000)


def bat_hurt(v):
    dur = 0.28
    f = curve([(0, 6200 * jitter(v)), (0.3, 7200), (1, 3800)], dur)
    sq = voice(f / 3, [(f, 1400, 1.0)], 310 + v, jitter=0.03, harmonics=4) * env(dur, 0.005, 0.12)
    return reverb(sq, 0.25, 0.2, 311 + v, 6000)


def bat_death(v):
    dur = 0.6
    f = curve([(0, 6800), (0.5, 4200), (1, 1800)], dur)
    sq = voice(f / 3, [(f, 1600, 1.0)], 320 + v, jitter=0.05, harmonics=4) * env(dur, 0.005, 0.35)
    flap = shaped(dur, [(900, 500, 1.0)], 321 + v) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 14 * timeline(dur)))) * decay(dur, 5)
    return reverb(sq + 0.25 * flap, 0.4, 0.3, 322 + v, 5000)


def bat_bite(v):  # wing flutter as it swoops, then a sharp chitter
    dur = 0.45
    t = timeline(dur)
    flutter = shaped(dur, [(700, 450, 1.0), (2200, 900, 0.4)], 330 + v)
    flutter *= np.clip(np.sin(2 * np.pi * 16 * t), 0, 1) ** 2 * env(dur, 0.02, 0.2)
    chit = clicks(dur, [0.28, 0.31, 0.34], 6000, 331 + v, 0.012, 300)
    return reverb(0.7 * flutter + chit, 0.3, 0.25, 332 + v, 5000)


# ---------------------------------------------------------------- ocelot
def ocelot_ambient(v):  # ocelots meow short and chirpy, sometimes a soft trill
    dur = 0.42
    f0 = curve([(0, 520 * jitter(v)), (0.35, 760 * jitter(v)), (1, 430)], dur)
    a = curve([(0, 700), (0.4, 1500), (1, 900)], dur)
    voc = voice(f0, [(a, 260, 1.0), (2600, 500, 0.5), (3900, 700, 0.25)], 400 + v, jitter=0.02, breath=0.05)
    return reverb(voc * env(dur, 0.03, 0.16), 0.3, 0.18, 401 + v)


def ocelot_purr(v):
    dur = 1.2
    t = timeline(dur)
    pulses = 0.5 + 0.5 * np.sin(2 * np.pi * 24 * t)
    rumble = voice(np.full(len(t), 26.0), [(220, 120, 1.0), (600, 200, 0.4)], 410 + v, jitter=0.04, harmonics=30)
    return rumble * pulses * env(dur, 0.15, 0.4)


def ocelot_hurt(v):  # a short yowl with a hiss onset
    dur = 0.36
    f0 = curve([(0, 700 * jitter(v)), (0.25, 980), (1, 520)], dur)
    voc = voice(f0, [(1700, 400, 1.0), (3000, 600, 0.6)], 420 + v, jitter=0.04, breath=0.2)
    hiss = shaped(dur, [(5000, 1800, 1.0)], 421 + v) * decay(dur, 18) * 0.5
    return voc * env(dur, 0.01, 0.15) + hiss


def ocelot_death(v):
    dur = 0.8
    f0 = curve([(0, 640), (0.3, 720), (1, 260)], dur)
    voc = voice(f0, [(curve([(0, 1500), (1, 700)], dur), 380, 1.0), (2600, 600, 0.4)], 430 + v, jitter=0.05, breath=0.15)
    return reverb(voc * env(dur, 0.02, 0.5), 0.4, 0.2, 431 + v)


def ocelot_pounce(v):  # hiss-snarl and the swipe of a paw
    dur = 0.4
    hiss = shaped(dur, [(4200, 1600, 1.0), (7000, 1500, 0.6)], 440 + v) * env(dur, 0.005, 0.25)
    snarl = voice(np.full(int(dur * RATE), 140.0 * jitter(v)), [(900, 300, 1.0), (2000, 500, 0.5)], 441 + v,
                  jitter=0.08, breath=0.3) * env(dur, 0.02, 0.2) * 0.6
    swipe = shaped(dur, [(1500, 1200, 1.0)], 442 + v) * place(dur, decay(0.12, 25), 0.18)
    return hiss * 0.6 + snarl + swipe * 0.7


# ---------------------------------------------------------------- polar bear
def bear_ambient(v):  # chuffs and a low moan
    dur = 0.9
    out = np.zeros(int(dur * RATE))
    for at in (0.0, 0.22):
        chuff = shaped(0.18, [(350, 200, 1.0), (900, 400, 0.4)], 500 + v + int(at * 10)) * decay(0.18, 16, 0.01)
        out += place(dur, chuff, at, 0.8)
    moan = voice(curve([(0, 95 * jitter(v)), (1, 80)], 0.5), [(400, 150, 1.0), (850, 250, 0.5)], 501 + v, jitter=0.03,
                 tilt=1.6) * env(0.5, 0.08, 0.25)
    out += place(dur, moan, 0.4, 0.8)
    return reverb(out, 0.4, 0.2, 502 + v, 2500)


def bear_hurt(v):
    dur = 0.45
    f0 = curve([(0, 150 * jitter(v)), (0.3, 190), (1, 110)], dur)
    voc = voice(f0, [(600, 220, 1.0), (1300, 350, 0.6)], 510 + v, jitter=0.06, breath=0.35, tilt=1.3)
    return reverb(voc * env(dur, 0.01, 0.2), 0.3, 0.2, 511 + v, 2500)


def bear_death(v):
    dur = 1.1
    f0 = curve([(0, 160), (0.3, 140), (1, 60)], dur)
    voc = voice(f0, [(curve([(0, 650), (1, 350)], dur), 200, 1.0), (1200, 300, 0.4)], 520 + v, jitter=0.06, breath=0.3,
                tilt=1.4)
    return reverb(voc * env(dur, 0.03, 0.6), 0.6, 0.25, 521 + v, 2200)


def bear_charge(v):  # the roar before a charge
    dur = 0.9
    f0 = curve([(0, 110 * jitter(v)), (0.2, 170), (0.8, 150), (1, 100)], dur)
    voc = voice(f0, [(curve([(0, 500), (0.3, 900), (1, 600)], dur), 280, 1.0), (1700, 450, 0.6)], 530 + v,
                jitter=0.1, breath=0.5, tilt=1.1)
    return reverb(voc * env(dur, 0.04, 0.35), 0.5, 0.25, 531 + v, 3000)


# ---------------------------------------------------------------- giant squid and squids (under water)
def squid_pressure(dur, seed, base=60.0):
    t = timeline(dur)
    rumble = shaped(dur, [(base, 25, 1.0), (base * 2.2, 50, 0.5)], seed)
    swell = 0.6 + 0.4 * np.sin(2 * np.pi * 0.9 * t + seed)
    return rumble * swell


def giant_squid_ambient(v):
    dur = 2.2
    body = squid_pressure(dur, 600 + v) * env(dur, 0.5, 0.9)
    gurgle = shaped(dur, [(380, 160, 1.0)], 601 + v) * (np.sin(2 * np.pi * 5 * timeline(dur)) > 0.85) * 0.4
    return reverb(underwater(body + gurgle, 602 + v), 1.2, 0.45, 603 + v, 900)


def giant_squid_hurt(v):
    dur = 0.6
    groan = voice(curve([(0, 70 * jitter(v)), (1, 50)], dur), [(260, 120, 1.0)], 610 + v, jitter=0.08, tilt=2.0)
    burst = shaped(dur, [(500, 300, 1.0)], 611 + v) * decay(dur, 9)
    return reverb(underwater(groan * env(dur, 0.02, 0.3) + burst * 0.6, 612 + v), 0.9, 0.4, 613 + v, 800)


def giant_squid_death(v):
    dur = 2.0
    groan = voice(curve([(0, 64), (1, 32)], dur), [(curve([(0, 300), (1, 150)], dur), 120, 1.0)], 620 + v, jitter=0.1,
                  tilt=2.2) * env(dur, 0.05, 1.2)
    bubbles = clicks(dur, list(np.linspace(0.3, 1.8, 14)), 700, 621 + v, 0.04, 60) * 0.5
    return reverb(underwater(groan + bubbles, 622 + v), 1.4, 0.5, 623 + v, 800)


def giant_squid_ink(v):  # mantle contraction and a jet of water
    dur = 0.9
    jet = shaped(dur, [(260, 180, 1.0), (900, 400, 0.4)], 630 + v) * env(dur, 0.01, 0.6)
    thump = voice(curve([(0, 55), (1, 40)], 0.3), [(140, 60, 1.0)], 631 + v, tilt=2.5) * decay(0.3, 10)
    return reverb(underwater(jet + place(dur, thump, 0.0, 1.2), 632 + v), 0.9, 0.35, 633 + v, 900)


def giant_squid_grab(v):  # tentacles lash out, suckers grip
    dur = 0.8
    lash = shaped(dur, [(700, 500, 1.0)], 640 + v) * place(dur, decay(0.25, 14, 0.02), 0.0)
    pops = clicks(dur, list(np.linspace(0.3, 0.62, 7) + 0.01 * v), 420, 641 + v, 0.03, 120)
    return reverb(underwater(lash + pops * 1.3, 642 + v), 0.7, 0.35, 643 + v, 1000)


def giant_squid_current(v):  # a deep swell pulling the water
    dur = 1.6
    swell = squid_pressure(dur, 650 + v, 45) * env(dur, 0.6, 0.6)
    rush = shaped(dur, [(400, 300, 1.0)], 651 + v) * env(dur, 0.8, 0.5) * 0.6
    return reverb(underwater(swell + rush, 652 + v), 1.4, 0.5, 653 + v, 800)


def giant_squid_dash(v):  # water parts as the body rams forward
    dur = 0.7
    rush = shaped(dur, [(500, 400, 1.0), (1200, 600, 0.5)], 660 + v) * curve([(0, 0), (0.35, 1), (1, 0)], dur)
    return reverb(underwater(rush, 661 + v), 0.6, 0.3, 662 + v, 1000)


def squid_ambient(v):
    dur = 0.9
    swish = shaped(dur, [(300, 200, 1.0)], 700 + v) * curve([(0, 0), (0.3, 1), (0.6, 0.3), (1, 0)], dur)
    return underwater(swish, 701 + v)


def squid_hurt(v):
    dur = 0.35
    pop = shaped(dur, [(500, 250, 1.0)], 710 + v) * decay(dur, 14)
    return underwater(pop + 0.3 * clicks(dur, [0.05, 0.11], 600, 711 + v, 0.03, 90), 712 + v)


def squid_death(v):
    dur = 0.9
    sink = shaped(dur, [(curve([(0, 420), (1, 160)], dur).mean(), 200, 1.0)], 720 + v) * env(dur, 0.02, 0.6)
    bubbles = clicks(dur, [0.2, 0.33, 0.5, 0.71], 650, 721 + v, 0.035, 70) * 0.6
    return reverb(underwater(sink + bubbles, 722 + v), 0.6, 0.3, 723 + v, 900)


def squid_squirt(v):
    dur = 0.5
    jet = shaped(dur, [(350, 220, 1.0), (1100, 500, 0.35)], 730 + v) * env(dur, 0.005, 0.38)
    return underwater(jet, 731 + v)


def glow_squid_ambient(v):  # squid swish with a faint glassy shimmer
    dur = 1.1
    base = squid_ambient(v)
    pad = np.zeros(int(dur * RATE))
    pad[:len(base)] += base[:len(pad)]
    shimmer = sum(tone(f * jitter(v, 0.02), dur, [(1, 0.3, 2.5)]) for f in (1318.5, 1975.5, 2637.0))
    return pad + 0.12 * shimmer * env(dur, 0.2, 0.5)


# ---------------------------------------------------------------- axolotl
def axolotl_ambient(v):  # soft little squeaks and a bubble
    dur = 0.4
    f = curve([(0, 1800 * jitter(v)), (0.5, 2300), (1, 1600)], 0.14)
    sq = voice(f / 2, [(f, 500, 1.0)], 800 + v, jitter=0.02, harmonics=4) * env(0.14, 0.01, 0.06)
    bub = clicks(dur, [0.25], 900, 801 + v, 0.03, 80)
    return underwater(place(dur, sq, 0.02) + 0.6 * bub, 802 + v) * 0.6 + place(dur, sq, 0.02) * 0.4


def axolotl_hurt(v):
    dur = 0.25
    f = curve([(0, 2600 * jitter(v)), (1, 1500)], dur)
    return voice(f / 2, [(f, 600, 1.0)], 810 + v, jitter=0.04, harmonics=4) * env(dur, 0.005, 0.12)


def axolotl_death(v):
    dur = 0.6
    f = curve([(0, 2200), (1, 700)], dur)
    sq = voice(f / 2, [(f, 600, 1.0)], 820 + v, jitter=0.05, harmonics=4) * env(dur, 0.01, 0.4)
    return underwater(sq + 0.4 * clicks(dur, [0.3, 0.45], 800, 821 + v, 0.03, 70), 822 + v) * 0.5 + sq * 0.5


def axolotl_bubble(v):  # a puffed bubble shot
    dur = 0.35
    pop = chirp(300 * jitter(v), 900, 0.12) * decay(0.12, 25)
    return underwater(place(dur, pop, 0.0) + 0.5 * shaped(dur, [(700, 400, 1.0)], 830 + v) * decay(dur, 12), 831 + v)


# ---------------------------------------------------------------- rooted husk (dry husk overgrown by roots)
def wood_creak(dur, seed, f=90.0):
    """Creaking wood: a slow stick-slip pulse train through woody resonances."""
    t = timeline(dur)
    rate = curve([(0, f * 0.7), (0.5, f), (1, f * 0.8)], dur)
    pulses = np.sin(2 * np.pi * np.cumsum(rate) / RATE)
    train = np.maximum(pulses, 0) ** 8
    body = shaped(dur, [(420, 120, 1.0), (1100, 260, 0.6), (2300, 500, 0.3)], seed)
    return train * body


def husk_ambient(v):  # dry raspy groan over creaking roots
    dur = 1.1
    groan = voice(curve([(0, 105 * jitter(v)), (1, 90)], dur), [(500, 180, 1.0), (1400, 350, 0.5)], 900 + v,
                  jitter=0.06, breath=0.6, tilt=1.2) * env(dur, 0.12, 0.4)
    return reverb(groan + 0.6 * wood_creak(dur, 901 + v), 0.5, 0.2, 902 + v, 2500)


def husk_hurt(v):
    dur = 0.4
    crack = shaped(dur, [(1800, 900, 1.0), (4000, 1500, 0.5)], 910 + v) * decay(dur, 30, 0.001)
    grunt = voice(curve([(0, 140 * jitter(v)), (1, 100)], dur), [(600, 200, 1.0)], 911 + v, jitter=0.07,
                  breath=0.5) * env(dur, 0.01, 0.2)
    return crack * 0.8 + grunt


def husk_death(v):
    dur = 1.3
    groan = voice(curve([(0, 120), (1, 55)], dur), [(curve([(0, 600), (1, 350)], dur), 180, 1.0)], 920 + v, jitter=0.08,
                  breath=0.6) * env(dur, 0.03, 0.7)
    snaps = clicks(dur, [0.35, 0.5, 0.62, 0.9, 1.05], 1500, 921 + v, 0.02, 160) * 1.2
    crumble = shaped(dur, [(800, 600, 1.0)], 922 + v) * curve([(0, 0), (0.5, 0.2), (0.8, 0.6), (1, 0)], dur)
    return reverb(groan + snaps + crumble * 0.5, 0.6, 0.2, 923 + v, 2500)


def husk_chop(v):  # heavy axe swing: whoosh, then the bite of stone into wood
    dur = 0.7
    whoosh = shaped(dur, [(600, 500, 1.0), (1400, 700, 0.4)], 930 + v) * curve([(0, 0), (0.45, 1), (0.55, 0.2), (1, 0)], dur)
    thud = voice(curve([(0, 90), (1, 60)], 0.25), [(200, 80, 1.0)], 931 + v, tilt=2.0) * decay(0.25, 18)
    crack = shaped(0.2, [(2200, 1200, 1.0)], 932 + v) * decay(0.2, 35)
    return reverb(whoosh * 0.7 + place(dur, thud, 0.38, 1.2) + place(dur, crack, 0.38, 0.6), 0.4, 0.2, 933 + v, 2500)


# ---------------------------------------------------------------- frost stray (bones and ice)
def bone_rattle(dur, seed, count=6, start=0.0, spread=0.25):
    g = np.random.default_rng(seed)
    times = sorted(start + g.uniform(0, spread) for _ in range(count))
    out = np.zeros(int(dur * RATE))
    for at in times:
        f = g.uniform(1600, 2800)
        out += place(dur, tone(f, 0.05, [(1, 1, 90), (2.76, 0.5, 120), (5.4, 0.25, 160)]), at, g.uniform(0.5, 1.0))
    return out


def ice_crack(dur, seed, at=0.0):
    g = np.random.default_rng(seed)
    out = np.zeros(int(dur * RATE))
    for i in range(5):
        f = g.uniform(3500, 7500)
        out += place(dur, tone(f, 0.08, [(1, 1, 60), (1.5, 0.6, 80), (2.7, 0.3, 110)]), at + i * 0.012, 0.7)
    out += place(dur, shaped(0.12, [(5000, 2500, 1.0)], seed + 1) * decay(0.12, 40), at, 0.8)
    return out


def stray_ambient(v):  # rattling bones and an icy breath of wind
    dur = 1.0
    wind = shaped(dur, [(curve([(0, 700), (1, 1100)], dur).mean(), 500, 1.0)], 1000 + v) * env(dur, 0.3, 0.5) * 0.35
    return reverb(bone_rattle(dur, 1001 + v, 7, 0.1, 0.5) + wind, 0.6, 0.3, 1002 + v, 4000)


def stray_hurt(v):
    dur = 0.4
    return reverb(bone_rattle(dur, 1010 + v, 5, 0.0, 0.08) + ice_crack(dur, 1011 + v, 0.0) * 0.6, 0.35, 0.25, 1012 + v, 5000)


def stray_death(v):  # bones fall apart, the ice crown shatters
    dur = 1.2
    shatter = ice_crack(dur, 1020 + v, 0.05) + ice_crack(dur, 1021 + v, 0.12) * 0.7
    fall = bone_rattle(dur, 1022 + v, 12, 0.25, 0.7)
    return reverb(shatter + fall, 0.7, 0.3, 1023 + v, 5000)


def stray_shoot(v):  # bowstring twang with an icy hiss
    dur = 0.45
    twang = tone(curve([(0, 220 * jitter(v)), (1, 205)], dur), dur, [(1, 1, 9), (2, 0.5, 12), (3, 0.35, 16), (4, 0.2, 20)])
    hiss = shaped(dur, [(6000, 2000, 1.0)], 1030 + v) * decay(dur, 10) * 0.35
    return reverb(twang * decay(dur, 6, 0.002) + hiss, 0.3, 0.2, 1031 + v, 5000)


def stray_volley(v):  # cold gathering, then a burst of ice
    dur = 1.4
    gather = shaped(dur, [(curve([(0, 600), (1, 2400)], dur).mean(), 900, 1.0)], 1040 + v) * curve([(0, 0), (0.8, 1), (0.85, 0.1), (1, 0)], dur)
    burst = ice_crack(dur, 1041 + v, 1.15) + ice_crack(dur, 1042 + v, 1.2) * 0.8
    return reverb(gather * 0.5 + burst, 0.8, 0.3, 1043 + v, 5000)


# ---------------------------------------------------------------- coral drowned
def gurgle(dur, seed, rate=9.0):
    t = timeline(dur)
    g = np.random.default_rng(seed)
    gate = (np.sin(2 * np.pi * rate * t + g.uniform(0, 6)) > 0.3).astype(float)
    return shaped(dur, [(320, 140, 1.0), (750, 260, 0.5)], seed) * lowpass(gate, 40, 2)


def drowned_ambient(v):  # a drowned throat full of water
    dur = 1.0
    groan = voice(curve([(0, 115 * jitter(v)), (1, 95)], dur), [(450, 160, 1.0), (1100, 300, 0.4)], 1100 + v,
                  jitter=0.08, breath=0.4) * env(dur, 0.1, 0.4)
    return underwater(groan, 1101 + v) * 0.7 + gurgle(dur, 1102 + v) * 0.6


def drowned_hurt(v):
    dur = 0.45
    grunt = voice(curve([(0, 150 * jitter(v)), (1, 110)], dur), [(520, 180, 1.0)], 1110 + v, jitter=0.08,
                  breath=0.5) * env(dur, 0.01, 0.25)
    coral = tone(2900 * jitter(v), 0.12, [(1, 1, 40), (2.3, 0.5, 60)])
    return underwater(grunt, 1111 + v) + place(dur, coral, 0.0, 0.25) + gurgle(dur, 1112 + v, 14) * 0.4


def drowned_death(v):
    dur = 1.2
    groan = voice(curve([(0, 120), (1, 50)], dur), [(450, 160, 1.0)], 1120 + v, jitter=0.1, breath=0.5) * env(dur, 0.03, 0.7)
    return reverb(underwater(groan, 1121 + v) + gurgle(dur, 1122 + v, 6) * 0.8, 0.8, 0.35, 1123 + v, 1200)


def drowned_surge(v):  # a wave pushed out by the coral
    dur = 1.1
    wave = shaped(dur, [(300, 250, 1.0), (900, 500, 0.5)], 1130 + v) * curve([(0, 0), (0.4, 1), (1, 0)], dur)
    return reverb(underwater(wave, 1131 + v) + wave * 0.3, 0.8, 0.35, 1132 + v, 1500)


def drowned_bolt(v):  # a jet of water flung through the sea
    dur = 0.5
    jet = shaped(dur, [(700, 400, 1.0)], 1140 + v) * env(dur, 0.01, 0.35)
    return underwater(jet, 1141 + v) + 0.3 * jet


# ---------------------------------------------------------------- helping allay (bell-like song)
BELL = [(1, 1.0, 3.0), (2.0, 0.45, 4.5), (2.76, 0.3, 6.0), (5.4, 0.15, 9.0)]


def allay_notes(notes, dur, seed, gap=0.11, decay_mul=1.0):
    out = np.zeros(int(dur * RATE))
    for i, f in enumerate(notes):
        out += place(dur, tone(f, dur - i * gap, [(r, g, d * decay_mul) for r, g, d in BELL]), i * gap, 0.9 - 0.08 * i)
    return reverb(out, 0.9, 0.35, seed, 7000)


def allay_ambient(v):
    scale = [880.0, 987.8, 1174.7, 1318.5, 1568.0]
    notes = [scale[(v + i * 2) % 5] for i in range(3)]
    return allay_notes(notes, 0.9, 1200 + v)


def allay_reveal(v):
    return allay_notes([1174.7, 1568.0, 2349.3], 1.0, 1210 + v, 0.07)


def allay_shield(v):
    dur = 1.0
    hum = sum(tone(f, dur, [(1, 0.5, 1.5)]) for f in (587.3, 880.0)) * env(dur, 0.15, 0.5)
    return mix(allay_notes([880.0, 1174.7], dur, 1220 + v, 0.15), 0.4 * hum)


def allay_heal(v):
    return allay_notes([1046.5, 1318.5, 1568.0, 2093.0], 1.2, 1230 + v, 0.1, 0.7)


def allay_return(v):
    return allay_notes([1568.0, 1174.7, 880.0], 0.9, 1240 + v, 0.08)


def allay_bond(v):
    return allay_notes([880.0, 1108.7, 1318.5, 1760.0], 1.3, 1250 + v, 0.13, 0.6)


# ---------------------------------------------------------------- web cave spider
def spider_ambient(v):  # mandible clicks and a dry hiss
    dur = 0.6
    hiss = shaped(dur, [(5500, 2000, 1.0)], 1300 + v) * env(dur, 0.05, 0.3) * 0.4
    return hiss + clicks(dur, [0.05, 0.09, 0.3 + 0.02 * v, 0.34], 3200, 1301 + v, 0.008, 700)


def spider_hurt(v):
    dur = 0.3
    return shaped(dur, [(4500, 1800, 1.0)], 1310 + v) * decay(dur, 12) + clicks(dur, [0.0, 0.03], 2800, 1311 + v)


def spider_death(v):
    dur = 0.8
    hiss = shaped(dur, [(curve([(0, 5000), (1, 2500)], dur).mean(), 1800, 1.0)], 1320 + v) * env(dur, 0.01, 0.6)
    return hiss + clicks(dur, [0.1, 0.25, 0.45], 2400, 1321 + v) * 0.8


def spider_cast(v):  # silk shot out with a zip
    dur = 0.45
    zip_ = shaped(dur, [(2500, 1200, 1.0)], 1330 + v) * (0.5 + 0.5 * np.sin(2 * np.pi * 70 * timeline(dur))) * env(dur, 0.01, 0.3)
    return zip_


# ---------------------------------------------------------------- soul endermite
def mite_screech(v):  # glitchy high chirps
    dur = 0.45
    out = np.zeros(int(dur * RATE))
    for i in range(4):
        f = (3200 + 500 * ((i + v) % 3)) * jitter(v)
        out += place(dur, chirp(f, f * 1.4, 0.05) * decay(0.05, 30), 0.03 + i * 0.09, 0.8)
    return reverb(out, 0.4, 0.3, 1400 + v, 6000)


def mite_hurt(v):
    dur = 0.25
    return chirp(4200 * jitter(v), 2600, dur) * env(dur, 0.005, 0.15) + clicks(dur, [0.0, 0.02], 5000, 1410 + v)


def mite_death(v):
    dur = 0.6
    return reverb(chirp(4000, 900, dur, 0.5) * env(dur, 0.005, 0.4), 0.5, 0.3, 1420 + v, 5000)


# ---------------------------------------------------------------- void reaper
def void_breath(dur, seed):
    return shaped(dur, [(curve([(0, 300), (1, 700)], dur).mean(), 260, 1.0), (1800, 500, 0.3)], seed)


def reaper_ambient(v):  # whispering void breath
    dur = 1.6
    whisper = shaped(dur, [(2600, 900, 1.0), (4200, 1200, 0.6)], 1500 + v) * (0.5 + 0.5 * np.sin(2 * np.pi * 3.1 * timeline(dur))) ** 2
    return reverb(void_breath(dur, 1501 + v) * env(dur, 0.4, 0.6) * 0.6 + whisper * 0.25 * env(dur, 0.2, 0.5), 1.2, 0.5, 1502 + v, 3000)


def reaper_hurt(v):
    dur = 0.5
    cloth = shaped(dur, [(1200, 800, 1.0)], 1510 + v) * decay(dur, 14)
    hollow = voice(curve([(0, 90 * jitter(v)), (1, 70)], dur), [(400, 140, 1.0)], 1511 + v, tilt=1.8) * env(dur, 0.01, 0.3)
    return reverb(cloth * 0.6 + hollow, 0.6, 0.4, 1512 + v, 2500)


def reaper_death(v):  # unravels into the void
    dur = 1.8
    down = voice(curve([(0, 120), (1, 30)], dur), [(curve([(0, 600), (1, 200)], dur), 200, 1.0)], 1520 + v, tilt=1.8) * env(dur, 0.05, 1.1)
    rush = void_breath(dur, 1521 + v) * curve([(0, 0), (0.6, 1), (1, 0)], dur)
    return reverb(down + rush * 0.6, 1.5, 0.5, 1522 + v, 2500)


def reaper_cleave(v):  # a heavy scythe swing
    dur = 0.6
    whoosh = shaped(dur, [(800, 700, 1.0), (2500, 1200, 0.3)], 1530 + v) * curve([(0, 0), (0.4, 1), (0.6, 0.2), (1, 0)], dur)
    ring = tone(curve([(0, 1900 * jitter(v)), (1, 1800)], dur), dur, [(1, 0.4, 7), (2.4, 0.2, 10)])
    return reverb(whoosh + place(dur, ring, 0.3, 0.3), 0.6, 0.3, 1531 + v, 4000)


def reaper_rift(v):  # space tears open
    dur = 1.2
    tear = shaped(dur, [(curve([(0, 200), (1, 1600)], dur).mean(), 800, 1.0)], 1540 + v) * curve([(0, 0), (0.7, 1), (1, 0)], dur)
    drone = sum(tone(f, dur, [(1, 0.4, 1.2)]) for f in (55.0, 82.4))
    return reverb(tear * 0.8 + drone * env(dur, 0.2, 0.5), 1.2, 0.5, 1541 + v, 3000)


def reaper_mark(v):  # a death knell
    dur = 2.0
    knell = tone(196.0, dur, [(1, 1, 1.2), (2.4, 0.6, 1.6), (3.0, 0.4, 2.0), (4.2, 0.3, 2.6), (5.4, 0.2, 3.2)])
    return reverb(knell, 1.8, 0.5, 1550 + v, 3000)


def reaper_snare(v):
    dur = 0.8
    snap = shaped(dur, [(1500, 900, 1.0)], 1560 + v) * place(dur, decay(0.2, 20), 0.35)
    creep = void_breath(dur, 1561 + v) * curve([(0, 0), (0.35, 1), (0.45, 0.2), (1, 0)], dur)
    return reverb(creep * 0.6 + snap, 0.7, 0.35, 1562 + v, 3000)


def reaper_siphon(v):  # life drawn in, an inhaling rush
    dur = 1.5
    inhale = void_breath(dur, 1570 + v) * curve([(0, 0), (0.85, 1), (1, 0)], dur)
    whisper = shaped(dur, [(3000, 900, 1.0)], 1571 + v) * curve([(0, 0), (0.85, 0.5), (1, 0)], dur)
    return reverb(inhale + whisper * 0.4, 1.0, 0.45, 1572 + v, 3000)


def reaper_step(v):  # vanishes in a puff of shadow
    dur = 0.6
    puff = void_breath(dur, 1580 + v) * decay(dur, 7, 0.02)
    return reverb(puff + place(dur, chirp(900, 200, 0.2) * decay(0.2, 12), 0.0, 0.3), 0.7, 0.45, 1581 + v, 3000)


# ---------------------------------------------------------------- living warden (bark colossus)
def warden_ambient(v):  # deep creaking breath of a living tree
    dur = 2.0
    breath = shaped(dur, [(140, 70, 1.0), (380, 150, 0.4)], 1600 + v) * curve([(0, 0), (0.45, 1), (0.55, 0.6), (1, 0)], dur)
    return reverb(breath * 0.8 + wood_creak(dur, 1601 + v, 45) * 0.9, 1.4, 0.4, 1602 + v, 1800)


def warden_hurt(v):
    dur = 0.6
    crack = shaped(dur, [(900, 500, 1.0), (2200, 900, 0.5)], 1610 + v) * decay(dur, 16, 0.002)
    groan = voice(curve([(0, 70 * jitter(v)), (1, 55)], dur), [(300, 120, 1.0)], 1611 + v, tilt=2.0, breath=0.4) * env(dur, 0.02, 0.3)
    return reverb(crack + groan, 0.9, 0.35, 1612 + v, 1800)


def warden_death(v):  # the great trunk splits and falls
    dur = 2.5
    split = clicks(dur, list(np.linspace(0.1, 1.1, 16)), 900, 1620 + v, 0.03, 70) * 1.2
    fall = shaped(dur, [(120, 80, 1.0)], 1621 + v) * place(dur, decay(1.0, 3.5, 0.02), 1.3)
    groan = voice(curve([(0, 65), (1, 30)], dur), [(250, 110, 1.0)], 1622 + v, tilt=2.2) * env(dur, 0.1, 1.5)
    return reverb(split + fall * 1.4 + groan * 0.8, 1.8, 0.45, 1623 + v, 1600)


def warden_stomp(v):  # a root wave: heavy footfall and earth cracking
    dur = 1.0
    boom = voice(curve([(0, 55), (1, 35)], 0.6), [(110, 50, 1.0)], 1630 + v, tilt=2.5) * decay(0.6, 6)
    crack = shaped(dur, [(700, 500, 1.0)], 1631 + v) * place(dur, decay(0.5, 6), 0.08)
    return reverb(place(dur, boom, 0.0, 1.3) + crack * 0.6, 1.2, 0.35, 1632 + v, 1500)


def warden_roar(v):
    dur = 1.6
    f0 = curve([(0, 60), (0.25, 85), (0.8, 75), (1, 50)], dur)
    roar = voice(f0, [(curve([(0, 350), (0.3, 650), (1, 400)], dur), 200, 1.0), (1100, 300, 0.5)], 1640 + v,
                 jitter=0.1, breath=0.6, tilt=1.4)
    return reverb(roar * env(dur, 0.08, 0.6) + wood_creak(dur, 1641 + v, 60) * 0.5, 1.4, 0.4, 1642 + v, 2000)


def warden_pulse(v):  # the green heart beats
    dur = 1.0
    beat = lambda: voice(np.full(int(0.25 * RATE), 48.0), [(120, 50, 1.0)], 1650 + v, tilt=2.5) * decay(0.25, 12)
    glow = sum(tone(f, dur, [(1, 0.25, 2.5)]) for f in (392.0, 587.3))
    return reverb(place(dur, beat(), 0.0, 1.2) + place(dur, beat(), 0.28, 0.9) + glow * env(dur, 0.1, 0.5), 1.0, 0.35, 1651 + v)


# ---------------------------------------------------------------- witch boss
def witch_cackle(v):
    dur = 1.0
    out = np.zeros(int(dur * RATE))
    for i in range(5):
        f0 = curve([(0, (430 - 25 * i) * jitter(v)), (1, (380 - 25 * i))], 0.12)
        syl = voice(f0, [(1100, 300, 1.0), (2500, 500, 0.5)], 1700 + v + i, jitter=0.04, breath=0.3) * env(0.12, 0.01, 0.06)
        out += place(dur, syl, 0.05 + i * 0.15, 1.0 - 0.1 * i)
    return reverb(out, 0.6, 0.3, 1706 + v)


def witch_cast(v):  # a bubbling brew becomes a spell
    dur = 1.0
    bubbles = clicks(dur, list(np.linspace(0.05, 0.7, 12) + 0.01 * v), 700, 1710 + v, 0.03, 60)
    chime = allay_notes([659.3, 830.6, 987.8], dur, 1711 + v, 0.09) * 0.5
    return mix(bubbles, chime)


def witch_hurt(v):
    dur = 0.35
    f0 = curve([(0, 380 * jitter(v)), (0.3, 470), (1, 330)], dur)
    return voice(f0, [(1000, 280, 1.0), (2400, 500, 0.5)], 1720 + v, jitter=0.05, breath=0.3) * env(dur, 0.01, 0.18)


def witch_death(v):
    dur = 1.1
    f0 = curve([(0, 420), (0.3, 450), (1, 180)], dur)
    voc = voice(f0, [(curve([(0, 1100), (1, 600)], dur), 300, 1.0)], 1730 + v, jitter=0.07, breath=0.35) * env(dur, 0.02, 0.6)
    return reverb(voc, 0.8, 0.3, 1731 + v)



# ---------------------------------------------------------------- slime bosses (gel, crown, stars)
def gel_squelch(dur, seed, f_start=220.0, f_end=90.0, wet=1.0):
    """A wet gel squelch: a resonance that sinks while the gel settles, with little bubbles."""
    body = shaped(dur, [(f_start, f_start * 0.4, 1.0), (f_start * 2.3, f_start * 0.6, 0.4)], seed)
    sink = voice(curve([(0, f_start / 2), (1, f_end / 2)], dur), [(curve([(0, f_start), (1, f_end)], dur), 80, 1.0)],
                 seed + 1, jitter=0.05, tilt=2.2)
    pops = clicks(dur, [dur * 0.35, dur * 0.55, dur * 0.7], 500, seed + 2, 0.03, 90) * 0.5 * wet
    return (body * 0.6 + sink) * decay(dur, 4.0 / dur, 0.01) + pops


def king_warp(v):  # the gel folds into itself and pops out elsewhere
    dur = 0.9
    fold = gel_squelch(0.45, 1800 + v, 300, 80)
    out = place(dur, fold, 0.0) + place(dur, gel_squelch(0.4, 1803 + v, 120, 260)[::-1].copy(), 0.45, 0.8)
    return reverb(out, 0.6, 0.3, 1806 + v, 2500)


def king_shockwave(v):  # a royal slam sends a ring of force through the ground
    dur = 1.3
    boom = voice(curve([(0, 70), (1, 35)], 0.7), [(140, 60, 1.0)], 1810 + v, tilt=2.5) * decay(0.7, 5)
    ring = shaped(dur, [(curve([(0, 900), (1, 300)], dur).mean(), 500, 1.0)], 1811 + v) * decay(dur, 3.5, 0.02)
    return reverb(place(dur, boom, 0.0, 1.3) + ring * 0.5 + place(dur, gel_squelch(0.5, 1812 + v), 0.0, 0.6), 1.2, 0.4, 1813 + v, 2000)


def king_roar(v):  # a huge gel throat bellows
    dur = 1.4
    f0 = curve([(0, 55 * jitter(v)), (0.3, 75), (1, 45)], dur)
    bellow = voice(f0, [(curve([(0, 300), (0.4, 520), (1, 300)], dur), 160, 1.0), (900, 260, 0.5)], 1820 + v,
                   jitter=0.1, breath=0.4, tilt=1.6) * env(dur, 0.06, 0.5)
    gurgle = shaped(dur, [(260, 120, 1.0)], 1821 + v) * (np.sin(2 * np.pi * 11 * timeline(dur)) > 0.4) * 0.35
    return reverb(bellow + gurgle, 1.2, 0.4, 1822 + v, 2000)


def king_summon(v):  # a choir hum over boiling gel as minions bud off
    dur = 1.8
    choir = sum(voice(np.full(int(dur * RATE), f), [(700, 200, 1.0), (1100, 250, 0.5)], 1830 + v + k, jitter=0.02, tilt=1.4)
                for k, f in enumerate((130.8, 164.8, 196.0))) * env(dur, 0.4, 0.6)
    boil = clicks(dur, list(np.linspace(0.2, 1.6, 18)), 420, 1834 + v, 0.03, 70) * 0.7
    return reverb(choir * 0.5 + boil, 1.4, 0.45, 1835 + v, 3000)


def king_hum(v):  # the crown hums with gathered power
    dur = 1.4
    return reverb(sum(tone(f, dur, [(1, 0.4, 0.8), (2, 0.15, 1.5)]) for f in (220.0, 329.6, 440.0)) * env(dur, 0.3, 0.6),
                  1.0, 0.4, 1840 + v, 4000)


def king_crown_crack(v):  # a gem of the crown cracks
    dur = 0.9
    crack = sum(place(dur, tone(f, 0.3, [(1, 1, 18), (2.7, 0.5, 30)]), 0.01 * k, 0.7)
                for k, f in enumerate((1900 * jitter(v), 2600, 3400, 4700)))
    grit = shaped(dur, [(5000, 2200, 1.0)], 1850 + v) * decay(dur, 14)
    return reverb(crack + grit * 0.6, 0.9, 0.35, 1851 + v, 6000)


def king_slam(v):  # the king lands
    dur = 0.8
    thud = voice(curve([(0, 60), (1, 40)], 0.4), [(120, 50, 1.0)], 1860 + v, tilt=2.5) * decay(0.4, 9)
    return reverb(place(dur, thud, 0.0, 1.3) + gel_squelch(dur, 1861 + v, 180, 70) * 0.8, 0.8, 0.3, 1862 + v, 2000)


def king_burst(v):  # an overfilled gel sac bursts
    dur = 0.9
    burst = shaped(dur, [(400, 300, 1.0), (1200, 600, 0.5)], 1870 + v) * decay(dur, 9, 0.002)
    return reverb(burst + gel_squelch(dur, 1871 + v, 260, 60), 0.9, 0.35, 1872 + v, 2500)


def king_block(v):  # attacks sink into dense royal gel
    dur = 0.4
    thunk = voice(curve([(0, 110 * jitter(v)), (1, 70)], dur), [(240, 90, 1.0)], 1880 + v, tilt=2.2) * decay(dur, 14)
    return thunk + gel_squelch(dur, 1881 + v, 300, 150) * 0.5


def king_death(v):  # the king collapses in a great wet splash, the crown rings out
    dur = 2.2
    collapse = gel_squelch(1.4, 1890 + v, 200, 45)
    crown = tone(523.3, dur, [(1, 0.5, 1.5), (2.76, 0.25, 2.5), (5.4, 0.12, 4)])
    return reverb(place(dur, collapse, 0.0, 1.2) + place(dur, crown, 0.5, 0.35), 1.6, 0.45, 1891 + v, 2500)


def celestial_chime(v):  # a cluster of star chimes
    notes = [(1318.5, 1760.0, 2637.0), (1174.7, 1568.0, 2349.3)][v % 2]
    return allay_notes(list(notes), 1.0, 1900 + v, 0.06, 0.8)


def celestial_starfall(v):  # a falling star whistles in and strikes
    dur = 1.3
    whistle = chirp(2600 * jitter(v), 700, 0.8, 0.8) * curve([(0, 0), (0.8, 1), (1, 0.2)], 0.8) * 0.4
    hit = shaped(0.5, [(500, 400, 1.0), (2500, 1500, 0.5)], 1910 + v) * decay(0.5, 8, 0.002)
    sparkle = allay_notes([2093.0, 2637.0, 3136.0], 0.6, 1911 + v, 0.04, 1.5) * 0.4
    return reverb(mix(place(dur, whistle, 0.0), place(dur, hit, 0.8, 1.2), place(dur, sparkle[:int(0.5 * RATE)], 0.82)),
                  1.0, 0.4, 1912 + v, 5000)


def celestial_radiance(v):  # the slime flares with starlight
    dur = 1.4
    swell = sum(tone(f, dur, [(1, 0.35, 0.6), (2, 0.12, 1.2)]) for f in (523.3, 659.3, 784.0, 1046.5)) * env(dur, 0.5, 0.6)
    return reverb(swell, 1.2, 0.45, 1920 + v, 6000)


def ender_slime_warp(v):  # gel blinks through space with a purple hum
    dur = 0.7
    hum = sum(tone(f * jitter(v, 0.03), dur, [(1, 0.4, 3), (1.5, 0.2, 4)]) for f in (180.0, 270.0))
    return reverb(mix(gel_squelch(0.35, 1930 + v, 260, 100), place(dur, hum * decay(dur, 4), 0.1, 0.5)), 0.8, 0.45, 1931 + v, 3000)


# ---------------------------------------------------------------- summons (root spirit, witch hound, decoy)
def spirit_ambient(v):  # a whispering little creak of living wood
    dur = 0.9
    creak = wood_creak(dur, 1950 + v, 140) * env(dur, 0.1, 0.3)
    whisper = shaped(dur, [(3200, 900, 1.0)], 1951 + v) * (0.5 + 0.5 * np.sin(2 * np.pi * 4.3 * timeline(dur))) ** 2 * 0.25
    return reverb(creak + whisper * env(dur, 0.2, 0.4), 0.6, 0.35, 1952 + v, 4000)


def spirit_hurt(v):
    dur = 0.3
    return shaped(dur, [(1800, 900, 1.0), (4200, 1500, 0.5)], 1960 + v) * decay(dur, 25, 0.001) +         clicks(dur, [0.0, 0.02], 1600, 1961 + v, 0.02, 200)


def spirit_death(v):  # it crumbles into leaves
    dur = 0.9
    crumble = shaped(dur, [(1100, 700, 1.0)], 1970 + v) * curve([(0, 1), (1, 0)], dur)
    leaves = shaped(dur, [(5000, 2000, 1.0)], 1971 + v) * env(dur, 0.05, 0.6) * 0.4
    return reverb(crumble + leaves + clicks(dur, [0.05, 0.2, 0.35], 1400, 1972 + v), 0.6, 0.3, 1973 + v, 4000)


def spirit_charge(v):  # rushing through the air with a creak
    dur = 0.6
    rush = shaped(dur, [(900, 700, 1.0)], 1980 + v) * curve([(0, 0), (0.6, 1), (1, 0)], dur)
    return reverb(rush * 0.7 + wood_creak(dur, 1981 + v, 220) * 0.6, 0.5, 0.3, 1982 + v, 4000)


def hound_ambient(v):  # a low growl through bared teeth (wolf)
    dur = 1.0
    t = timeline(dur)
    growl = voice(np.full(len(t), 85.0 * jitter(v)), [(500, 180, 1.0), (1100, 300, 0.4)], 1990 + v, jitter=0.12,
                  breath=0.6, tilt=1.3)
    rattle = 0.65 + 0.35 * np.sin(2 * np.pi * 27 * t)
    return growl * rattle * env(dur, 0.12, 0.3)


def hound_hurt(v):  # a sharp yelp
    dur = 0.3
    f0 = curve([(0, 700 * jitter(v)), (0.2, 900), (1, 450)], dur)
    return voice(f0, [(1600, 450, 1.0), (2800, 600, 0.4)], 2000 + v, jitter=0.03, breath=0.1) * env(dur, 0.005, 0.15)


def hound_death(v):  # a falling whine
    dur = 0.9
    f0 = curve([(0, 650), (0.3, 700), (1, 260)], dur)
    voc = voice(f0, [(curve([(0, 1400), (1, 700)], dur), 400, 1.0)], 2010 + v, jitter=0.05, breath=0.2) * env(dur, 0.02, 0.6)
    return reverb(voc, 0.5, 0.2, 2011 + v)


def decoy_ambient(v):  # a soft rabbit squeak that shimmers like an illusion
    dur = 0.5
    f = curve([(0, 2600 * jitter(v)), (1, 2100)], 0.12)
    sq = voice(f / 2, [(f, 500, 1.0)], 2020 + v, jitter=0.02, harmonics=4) * env(0.12, 0.01, 0.06)
    shimmer = sum(tone(fr, dur, [(1, 0.25, 6)]) for fr in (1760.0, 2217.5, 2637.0))
    return reverb(mix(place(dur, sq, 0.0, 0.8), shimmer * 0.3), 0.5, 0.4, 2021 + v, 6000)


def decoy_death(v):  # the illusion pops
    dur = 0.6
    pop = chirp(400 * jitter(v), 1600, 0.08) * decay(0.08, 30)
    sparkle = allay_notes([2349.3, 3136.0], 0.5, 2030 + v, 0.03, 2.0) * 0.5
    return mix(place(dur, pop, 0.0), place(dur, sparkle[:int(0.5 * RATE)], 0.04))


# ---------------------------------------------------------------- slime voices (replace the vanilla slime sounds)
# King: heavy and royal. Blue: light and watery. Ender: warpy (detuned, wobbling). Celestial: chiming gel.
def king_hurt(v):  # dense royal gel shudders with a deep grunt
    dur = 0.6
    grunt = voice(curve([(0, 78 * jitter(v)), (0.3, 92), (1, 58)], dur), [(260, 110, 1.0), (620, 200, 0.4)], 3000 + v,
                  jitter=0.08, breath=0.3, tilt=1.8) * env(dur, 0.01, 0.3)
    return reverb(grunt + gel_squelch(dur, 3001 + v, 210, 80) * 0.7, 0.7, 0.3, 3002 + v, 2200)


def king_squish(v):  # the heavy body settles with a thick squelch
    dur = 0.55
    thud = voice(curve([(0, 62 * jitter(v)), (1, 44)], 0.3), [(130, 55, 1.0)], 3010 + v, tilt=2.5) * decay(0.3, 12)
    return reverb(place(dur, thud, 0.0, 0.8) + gel_squelch(dur, 3011 + v, 190 * jitter(v), 70), 0.6, 0.3, 3012 + v, 2200)


def king_jump(v):  # the gel gathers and stretches upward
    dur = 0.6
    stretch = gel_squelch(0.45, 3020 + v, 90, 230 * jitter(v))[::-1].copy()
    lift = shaped(dur, [(300, 200, 1.0)], 3021 + v) * curve([(0, 0), (0.6, 1), (1, 0)], dur) * 0.35
    return reverb(place(dur, stretch, 0.0) + lift, 0.6, 0.3, 3022 + v, 2200)


def king_attack(v):  # a heavy slap of royal gel
    dur = 0.5
    slap = shaped(dur, [(600, 400, 1.0), (1500, 700, 0.4)], 3030 + v) * decay(dur, 18, 0.002)
    thunk = voice(curve([(0, 95 * jitter(v)), (1, 60)], 0.3), [(200, 80, 1.0)], 3031 + v, tilt=2.2) * decay(0.3, 12)
    return reverb(slap * 0.7 + place(dur, thunk, 0.0) + gel_squelch(dur, 3032 + v, 240, 110) * 0.4, 0.5, 0.25, 3033 + v, 2500)


def king_absorb(v):  # a small slime is gulped down into the king
    dur = 0.8
    gulp = voice(curve([(0, 140 * jitter(v)), (1, 60)], 0.35), [(curve([(0, 420), (1, 160)], 0.35), 120, 1.0)], 3040 + v,
                 tilt=2.0) * env(0.35, 0.02, 0.2)
    suck = shaped(dur, [(500, 300, 1.0)], 3041 + v) * curve([(0, 0), (0.35, 1), (0.5, 0)], dur) * 0.4
    return reverb(suck + place(dur, gulp, 0.32) + place(dur, gel_squelch(0.4, 3042 + v, 160, 60), 0.4, 0.6),
                  0.7, 0.3, 3043 + v, 2200)


def king_herald(v):  # far away the king bellows and its crown rings: the king is coming
    dur = 2.2
    f0 = curve([(0, 48 * jitter(v)), (0.4, 62), (1, 40)], dur)
    bellow = voice(f0, [(280, 140, 1.0), (700, 220, 0.4)], 3050 + v, jitter=0.08, breath=0.3, tilt=1.8) * env(dur, 0.3, 0.9)
    crown = tone(392.0 * jitter(v, 0.02), dur, [(1, 0.5, 1.2), (2.76, 0.2, 2.0), (5.4, 0.08, 3.5)])
    return reverb(lowpass(bellow, 1400) + place(dur, crown, 0.5, 0.3), 1.6, 0.55, 3051 + v, 1800)


def blue_hurt(v):  # a light watery bloop
    dur = 0.3
    bloop = chirp(520 * jitter(v), 300, 0.16, 0.7) * decay(0.16, 16, 0.004)
    return reverb(place(dur, bloop, 0.0) + gel_squelch(dur, 3100 + v, 420, 220, 0.6) * 0.5, 0.35, 0.25, 3101 + v, 5000)


def blue_death(v):  # the gel runs out like spilled water
    dur = 0.9
    spill = shaped(dur, [(900, 500, 1.0), (2400, 900, 0.4)], 3110 + v) * curve([(0, 0), (0.1, 1), (1, 0)], dur)
    drips = clicks(dur, [0.25, 0.42, 0.55 + 0.03 * v, 0.7], 1300, 3111 + v, 0.03, 90) * 0.7
    return reverb(spill * 0.5 + drips + place(dur, gel_squelch(0.4, 3112 + v, 380, 160), 0.0, 0.6), 0.6, 0.3, 3113 + v, 5000)


def blue_squish(v):  # a light wet plop
    return reverb(gel_squelch(0.25, 3120 + v, 360 * jitter(v), 180, 0.7), 0.3, 0.2, 3121 + v, 5000)


def blue_jump(v):  # a bright bloop as it springs
    dur = 0.3
    bloop = chirp(280 * jitter(v), 620, 0.14, 0.6) * decay(0.14, 14, 0.004)
    return reverb(place(dur, bloop, 0.0) + place(dur, gel_squelch(0.2, 3130 + v, 300, 380, 0.4), 0.0, 0.4),
                  0.3, 0.2, 3131 + v, 5000)


def blue_attack(v):  # a splashy slap
    dur = 0.35
    slap = shaped(dur, [(1100, 700, 1.0), (2800, 1200, 0.4)], 3140 + v) * decay(dur, 22, 0.002)
    return reverb(slap + gel_squelch(dur, 3141 + v, 400, 200) * 0.5, 0.3, 0.2, 3142 + v, 5000)


def blue_spit(v):  # a gel spike is flicked out
    dur = 0.3
    flick = chirp(700 * jitter(v), 1500, 0.08) * decay(0.08, 30, 0.002)
    return reverb(place(dur, flick, 0.0) + place(dur, gel_squelch(0.2, 3150 + v, 450, 300, 0.5), 0.0, 0.5),
                  0.3, 0.2, 3151 + v, 5000)


def ender_voice(dur, seed, f_start, f_end):
    """Gel squelch smeared through space: two detuned copies drift apart, with a purple hum."""
    a = gel_squelch(dur, seed, f_start, f_end)
    b = gel_squelch(dur, seed + 3, f_start * 1.06, f_end * 0.94)
    t = timeline(dur)
    hum = tone(curve([(0, f_start * 0.8), (1, f_end * 0.8)], dur), dur, [(1, 0.35, 3), (1.5, 0.15, 4)])
    return (a + b * 0.7) * (1 + 0.3 * np.sin(2 * np.pi * 7 * t)) + hum * 0.6 * env(dur, 0.02, dur * 0.6)


def ender_hurt(v):
    return reverb(ender_voice(0.4, 3200 + v, 320 * jitter(v), 150), 0.6, 0.4, 3201 + v, 3000)


def ender_death(v):
    dur = 1.1
    blink = tone(curve([(0, 900), (1, 200)], 0.5), 0.5, [(1, 0.4, 5)])
    return reverb(ender_voice(dur, 3210 + v, 300 * jitter(v), 70) + place(dur, blink, 0.5, 0.5), 1.0, 0.5, 3211 + v, 3000)


def ender_squish(v):
    return reverb(ender_voice(0.3, 3220 + v, 260 * jitter(v), 120), 0.4, 0.35, 3221 + v, 3000)


def ender_jump(v):
    return reverb(ender_voice(0.3, 3230 + v, 140, 300 * jitter(v)), 0.4, 0.35, 3231 + v, 3000)


def ender_attack(v):
    dur = 0.4
    slap = shaped(dur, [(700, 400, 1.0)], 3240 + v) * decay(dur, 18, 0.002)
    return reverb(slap * 0.6 + ender_voice(dur, 3241 + v, 300 * jitter(v), 160), 0.5, 0.35, 3242 + v, 3000)


def celestial_voice(dur, seed, f_start, f_end, notes):
    """Starry gel: a soft squelch under a few bell notes."""
    chime = allay_notes(notes, dur, seed + 5, 0.05, 1.6)[:n_samples(dur)]
    return gel_squelch(dur, seed, f_start, f_end) * 0.7 + chime * 0.6


def celestial_hurt(v):
    return reverb(celestial_voice(0.4, 3300 + v, 330, 160, [1568.0 * jitter(v, 0.02), 1480.0]), 0.6, 0.35, 3301 + v, 6000)


def celestial_death(v):
    dur = 1.3
    fall = allay_notes([2093.0, 1568.0, 1318.5 * jitter(v, 0.02), 1046.5], dur, 3310 + v, 0.14, 0.7)[:n_samples(dur)]
    return reverb(gel_squelch(dur, 3311 + v, 280, 70) * 0.8 + fall * 0.6, 1.0, 0.45, 3312 + v, 6000)


def celestial_squish(v):
    return reverb(celestial_voice(0.3, 3320 + v, 300 * jitter(v), 140, [2349.3]), 0.4, 0.3, 3321 + v, 6000)


def celestial_jump(v):
    return reverb(celestial_voice(0.3, 3330 + v, 150, 320 * jitter(v), [1760.0, 2637.0]), 0.4, 0.3, 3331 + v, 6000)


def celestial_attack(v):
    dur = 0.4
    slap = shaped(dur, [(900, 500, 1.0)], 3340 + v) * decay(dur, 20, 0.002)
    return reverb(slap * 0.6 + celestial_voice(dur, 3341 + v, 320 * jitter(v), 170, [2637.0, 3136.0]), 0.5, 0.3, 3342 + v, 6000)


# ---------------------------------------------------------------- allay, octopus, witch boss, water shot, reworked mobs
def allay_hurt(v):  # a bell that is struck too hard and wavers
    dur = 0.5
    t = timeline(dur)
    ting = tone(1318.5 * jitter(v, 0.03) * (1 + 0.02 * np.sin(2 * np.pi * 9 * t)), dur, [(1, 1, 7), (2.76, 0.4, 12)])
    return reverb(ting + allay_notes([1244.5], dur, 3400 + v, 0.0, 2.0)[:n_samples(dur)] * 0.4, 0.6, 0.3, 3401 + v, 7000)


def allay_death(v):  # the song falls apart, note by note
    return allay_notes([1568.0, 1318.5, 1046.5 * jitter(v, 0.02), 784.0], 1.4, 3410 + v, 0.16, 0.6)


def octopus_hurt(v):  # a squeezed, startled body: sucker pops and a pressure groan
    dur = 0.4
    groan = voice(curve([(0, 120 * jitter(v)), (1, 80)], dur), [(320, 140, 1.0)], 3500 + v, jitter=0.08, tilt=2.0)
    pops = clicks(dur, [0.03, 0.09 + 0.01 * v, 0.16], 520, 3501 + v, 0.03, 110)
    return reverb(underwater(groan * env(dur, 0.01, 0.2) + pops * 0.8, 3502 + v), 0.4, 0.3, 3503 + v, 1000)


def octopus_death(v):  # the arms go slack, the last bubbles rise
    dur = 1.1
    sigh = voice(curve([(0, 100 * jitter(v)), (1, 45)], dur), [(curve([(0, 340), (1, 160)], dur), 130, 1.0)], 3510 + v,
                 jitter=0.1, tilt=2.2) * env(dur, 0.03, 0.7)
    bubbles = clicks(dur, list(np.linspace(0.3, 0.95, 7) + 0.01 * v), 760, 3511 + v, 0.035, 70) * 0.6
    return reverb(underwater(sigh + bubbles, 3512 + v), 0.8, 0.35, 3513 + v, 900)


def octopus_squirt(v):  # a short jet from the siphon
    dur = 0.45
    jet = shaped(dur, [(300 * jitter(v), 200, 1.0), (950, 450, 0.3)], 3520 + v) * env(dur, 0.005, 0.32)
    return underwater(jet, 3521 + v)


def witch_throw(v):  # a flask whirls through the air, the brew sloshing inside
    dur = 0.5
    swish = shaped(dur, [(1200 * jitter(v), 800, 1.0)], 3600 + v) * curve([(0, 0), (0.35, 1), (1, 0)], dur)
    slosh = shaped(dur, [(400, 200, 1.0)], 3601 + v) * (np.sin(2 * np.pi * 8 * timeline(dur)) > 0.5) * 0.3
    return reverb(swish * 0.6 + lowpass(slosh, 900), 0.4, 0.25, 3602 + v, 5000)


def witch_brew_break(v):  # the flask shatters and the brew fizzes out
    dur = 0.9
    glass = sum(place(dur, tone(f, 0.25, [(1, 1, 22), (2.4, 0.5, 35)]), 0.004 * k, 0.5)
                for k, f in enumerate((2400 * jitter(v), 3300, 4500, 5900)))
    fizz = shaped(dur, [(5200, 2500, 1.0)], 3610 + v) * decay(dur, 5, 0.03) * 0.5
    bubbles = clicks(dur, list(np.linspace(0.1, 0.75, 9) + 0.01 * v), 650, 3611 + v, 0.03, 70) * 0.5
    return reverb(glass + fizz + bubbles, 0.6, 0.3, 3612 + v, 6000)


def witch_dodge(v):  # a puff of smoke and an illusion shimmering into place
    dur = 0.7
    puff = shaped(dur, [(600, 500, 1.0)], 3620 + v) * decay(dur, 10, 0.005)
    shimmer = allay_notes([1760.0 * jitter(v, 0.02), 2217.5, 2637.0], dur, 3621 + v, 0.04, 1.8)[:n_samples(dur)] * 0.4
    return reverb(puff + shimmer, 0.5, 0.35, 3622 + v, 6000)


def water_shot_splash(v):  # a ball of water bursts on impact
    dur = 0.6
    burst = shaped(dur, [(900 * jitter(v), 600, 1.0), (2500, 1200, 0.5)], 3700 + v) * decay(dur, 9, 0.003)
    drops = clicks(dur, list(np.array([0.12, 0.2, 0.28, 0.37]) + 0.01 * v), 1400, 3701 + v, 0.025, 110) * 0.6
    return reverb(burst + drops, 0.4, 0.25, 3702 + v, 5000)


def axolotl_heal(v):  # soothing bubbles and a soft rising chirp
    dur = 0.8
    bubbles = clicks(dur, list(np.linspace(0.05, 0.55, 8) + 0.01 * v), 900, 3800 + v, 0.03, 80)
    f = curve([(0, 1500 * jitter(v)), (1, 2100)], 0.2)
    rise = voice(f / 2, [(f, 500, 1.0)], 3801 + v, jitter=0.02, harmonics=4) * env(0.2, 0.02, 0.1)
    return underwater(bubbles * 0.6 + place(dur, rise, 0.4), 3802 + v) * 0.6 + place(dur, rise, 0.4) * 0.4


def glow_squid_feed(v):  # a happy glassy shimmer from the glowing body
    dur = 1.0
    notes = allay_notes([987.8 * jitter(v, 0.02), 1318.5, 1975.5], dur, 3900 + v, 0.08, 1.2)[:n_samples(dur)]
    swish = np.zeros(n_samples(dur))
    base = squid_ambient(v)[:len(swish)]
    swish[:len(base)] = base
    return underwater(notes, 3901 + v) * 0.5 + notes * 0.5 + swish * 0.4


def glow_squid_flash(v):  # a bright burst of light: a glassy whoomph and a ringing flare
    dur = 1.0
    whoomph = shaped(dur, [(300, 200, 1.0), (900, 400, 0.4)], 3910 + v) * decay(dur, 8, 0.004)
    flare = sum(tone(f * jitter(v, 0.02), dur, [(1, 0.4, 4), (2, 0.15, 7)]) for f in (1318.5, 1975.5, 2637.0, 3951.1))
    return reverb(underwater(whoomph, 3911 + v) + flare * 0.5, 0.7, 0.35, 3912 + v, 6000)


# ---------------------------------------------------------------- registry: key -> (category, recipe, variants)
RECIPES = {
    "living_bat_ambient": ("neutral", bat_ambient, 3), "living_bat_hurt": ("neutral", bat_hurt, 2),
    "living_bat_death": ("neutral", bat_death, 1), "living_bat_bite": ("hostile", bat_bite, 2),
    "living_ocelot_ambient": ("neutral", ocelot_ambient, 3), "living_ocelot_purr": ("neutral", ocelot_purr, 1),
    "living_ocelot_hurt": ("neutral", ocelot_hurt, 2), "living_ocelot_death": ("neutral", ocelot_death, 1),
    "living_ocelot_pounce": ("neutral", ocelot_pounce, 2),
    "polar_bear_ambient": ("neutral", bear_ambient, 3), "polar_bear_hurt": ("neutral", bear_hurt, 2),
    "polar_bear_death": ("neutral", bear_death, 1), "polar_bear_charge": ("neutral", bear_charge, 2),
    "giant_squid_ambient": ("hostile", giant_squid_ambient, 2), "giant_squid_hurt": ("hostile", giant_squid_hurt, 2),
    "giant_squid_death": ("hostile", giant_squid_death, 1), "giant_squid_ink": ("hostile", giant_squid_ink, 1),
    "giant_squid_grab": ("hostile", giant_squid_grab, 2), "giant_squid_current": ("hostile", giant_squid_current, 1),
    "giant_squid_dash": ("hostile", giant_squid_dash, 1),
    "living_squid_ambient": ("neutral", squid_ambient, 2), "living_squid_hurt": ("neutral", squid_hurt, 2),
    "living_squid_death": ("neutral", squid_death, 1), "living_squid_squirt": ("neutral", squid_squirt, 1),
    "living_glow_squid_ambient": ("neutral", glow_squid_ambient, 2),
    "living_axolotl_ambient": ("neutral", axolotl_ambient, 3), "living_axolotl_hurt": ("neutral", axolotl_hurt, 2),
    "living_axolotl_death": ("neutral", axolotl_death, 1), "living_axolotl_bubble": ("neutral", axolotl_bubble, 2),
    "rooted_husk_ambient": ("hostile", husk_ambient, 3), "rooted_husk_hurt": ("hostile", husk_hurt, 2),
    "rooted_husk_death": ("hostile", husk_death, 1), "rooted_husk_chop": ("hostile", husk_chop, 2),
    "frost_stray_ambient": ("hostile", stray_ambient, 3), "frost_stray_hurt": ("hostile", stray_hurt, 2),
    "frost_stray_death": ("hostile", stray_death, 1), "frost_stray_shoot": ("hostile", stray_shoot, 2),
    "frost_stray_volley": ("hostile", stray_volley, 1),
    "coral_drowned_ambient": ("hostile", drowned_ambient, 3), "coral_drowned_hurt": ("hostile", drowned_hurt, 2),
    "coral_drowned_death": ("hostile", drowned_death, 1), "coral_drowned_surge": ("hostile", drowned_surge, 1),
    "coral_drowned_bolt": ("hostile", drowned_bolt, 2),
    "helping_allay_ambient": ("neutral", allay_ambient, 3), "helping_allay_reveal": ("neutral", allay_reveal, 1),
    "helping_allay_shield": ("neutral", allay_shield, 1), "helping_allay_heal": ("neutral", allay_heal, 1),
    "helping_allay_return": ("neutral", allay_return, 1), "helping_allay_bond": ("neutral", allay_bond, 1),
    "web_cave_spider_ambient": ("hostile", spider_ambient, 3), "web_cave_spider_hurt": ("hostile", spider_hurt, 2),
    "web_cave_spider_death": ("hostile", spider_death, 2), "web_cave_spider_cast": ("hostile", spider_cast, 2),
    "soul_endermite_screech": ("hostile", mite_screech, 2), "soul_endermite_hurt": ("hostile", mite_hurt, 2),
    "soul_endermite_death": ("hostile", mite_death, 1),
    "void_reaper_ambient": ("hostile", reaper_ambient, 2), "void_reaper_hurt": ("hostile", reaper_hurt, 2),
    "void_reaper_death": ("hostile", reaper_death, 1), "void_reaper_cleave": ("hostile", reaper_cleave, 2),
    "void_reaper_rift": ("hostile", reaper_rift, 1), "void_reaper_mark": ("hostile", reaper_mark, 1),
    "void_reaper_snare": ("hostile", reaper_snare, 1), "void_reaper_siphon": ("hostile", reaper_siphon, 1),
    "void_reaper_step": ("hostile", reaper_step, 1),
    "living_boss_ambient": ("hostile", warden_ambient, 2), "living_boss_hurt": ("hostile", warden_hurt, 2),
    "living_boss_death": ("hostile", warden_death, 1), "living_boss_stomp": ("hostile", warden_stomp, 1),
    "living_boss_roar": ("hostile", warden_roar, 1), "living_boss_pulse": ("hostile", warden_pulse, 1),
    "witch_boss_cackle": ("hostile", witch_cackle, 2), "witch_boss_cast": ("hostile", witch_cast, 1),
    "witch_boss_hurt": ("hostile", witch_hurt, 2), "witch_boss_death": ("hostile", witch_death, 1),
    "king_slime_warp": ("hostile", king_warp, 2), "king_slime_shockwave": ("hostile", king_shockwave, 2),
    "king_slime_roar": ("hostile", king_roar, 2), "king_slime_summon": ("hostile", king_summon, 1),
    "king_slime_hum": ("hostile", king_hum, 1), "king_slime_crown_crack": ("hostile", king_crown_crack, 1),
    "king_slime_slam": ("hostile", king_slam, 2), "king_slime_burst": ("hostile", king_burst, 2),
    "king_slime_block": ("hostile", king_block, 2), "king_slime_death": ("hostile", king_death, 1),
    "celestial_slime_chime": ("hostile", celestial_chime, 2), "celestial_slime_starfall": ("hostile", celestial_starfall, 2),
    "celestial_slime_radiance": ("hostile", celestial_radiance, 1), "ender_slime_warp": ("hostile", ender_slime_warp, 2),
    "root_spirit_ambient": ("hostile", spirit_ambient, 3), "root_spirit_hurt": ("hostile", spirit_hurt, 2),
    "root_spirit_death": ("hostile", spirit_death, 2), "root_spirit_charge": ("hostile", spirit_charge, 2),
    "witch_hound_ambient": ("hostile", hound_ambient, 3), "witch_hound_hurt": ("hostile", hound_hurt, 2),
    "witch_hound_death": ("hostile", hound_death, 2),
    "witch_decoy_ambient": ("neutral", decoy_ambient, 3), "witch_decoy_death": ("neutral", decoy_death, 2),
    # own slime voices instead of the vanilla slime sounds
    "king_slime_hurt": ("hostile", king_hurt, 2), "king_slime_squish": ("hostile", king_squish, 3),
    "king_slime_jump": ("hostile", king_jump, 2), "king_slime_attack": ("hostile", king_attack, 2),
    "king_slime_absorb": ("hostile", king_absorb, 2), "king_slime_herald": ("hostile", king_herald, 2),
    "blue_slime_hurt": ("hostile", blue_hurt, 2), "blue_slime_death": ("hostile", blue_death, 2),
    "blue_slime_squish": ("hostile", blue_squish, 3), "blue_slime_jump": ("hostile", blue_jump, 2),
    "blue_slime_attack": ("hostile", blue_attack, 2), "blue_slime_spit": ("hostile", blue_spit, 2),
    "ender_slime_hurt": ("hostile", ender_hurt, 2), "ender_slime_death": ("hostile", ender_death, 2),
    "ender_slime_squish": ("hostile", ender_squish, 3), "ender_slime_jump": ("hostile", ender_jump, 2),
    "ender_slime_attack": ("hostile", ender_attack, 2),
    "celestial_slime_hurt": ("hostile", celestial_hurt, 2), "celestial_slime_death": ("hostile", celestial_death, 2),
    "celestial_slime_squish": ("hostile", celestial_squish, 3), "celestial_slime_jump": ("hostile", celestial_jump, 2),
    "celestial_slime_attack": ("hostile", celestial_attack, 2),
    # own voices and abilities instead of vanilla stand-ins
    "helping_allay_hurt": ("neutral", allay_hurt, 2), "helping_allay_death": ("neutral", allay_death, 2),
    "octopus_hurt": ("hostile", octopus_hurt, 2), "octopus_death": ("hostile", octopus_death, 2),
    "octopus_squirt": ("hostile", octopus_squirt, 2),
    "witch_boss_throw": ("hostile", witch_throw, 2), "witch_boss_brew_break": ("hostile", witch_brew_break, 2),
    "witch_boss_dodge": ("hostile", witch_dodge, 2),
    "water_shot_splash": ("hostile", water_shot_splash, 3),
    "living_axolotl_heal": ("neutral", axolotl_heal, 2),
    "living_glow_squid_feed": ("neutral", glow_squid_feed, 2), "living_glow_squid_flash": ("neutral", glow_squid_flash, 2),
}


def folder_and_event(key: str) -> tuple[str, str]:
    for mob in ("living_glow_squid", "living_squid", "living_bat", "living_ocelot", "living_axolotl", "polar_bear",
                "giant_squid", "rooted_husk", "frost_stray", "coral_drowned", "helping_allay", "web_cave_spider",
                "soul_endermite", "void_reaper", "living_boss", "witch_boss", "king_slime", "celestial_slime",
                "ender_slime", "root_spirit", "witch_hound", "witch_decoy", "blue_slime", "octopus", "water_shot"):
        if key.startswith(mob + "_"):
            return mob, key[len(mob) + 1:]
    raise KeyError(key)


# Integrated loudness targets (approximate LUFS) per kind of sound, so a mob's voice is as loud as the
# others of its kind. Ambient calls repeat often and sit a little lower; hurt/death are the feedback
# sounds. Sounds whose peaks would pass the -1.5 dBFS ceiling stay quieter than the target instead of
# being limited (no added distortion); the generator reports them.
LOUDNESS_TARGETS = {"ambient": -18.0, "hurt": -17.0, "death": -17.0, "ability": -18.0}
AMBIENT_EVENTS = ("ambient", "screech", "cackle")  # events the entities return from getAmbientSound


def loudness_kind(event: str) -> str:
    if event in AMBIENT_EVENTS:
        return "ambient"
    return event if event in ("hurt", "death") else "ability"


def main() -> int:
    data = json.loads(SOUNDS_JSON.read_text(encoding="utf-8"))
    for key, (category, recipe, variants) in RECIPES.items():
        mob, event = folder_and_event(key)
        kind = loudness_kind(event)
        target = LOUDNESS_TARGETS[kind]
        entries = []
        levels = []
        for v in range(1, max(2, variants) + 1):  # never the exact same sound twice in a row
            path = SOUNDS / "entity" / mob / f"{event}_{v}.ogg"
            out = save(path, recipe(v), target)
            level = loudness(out)
            levels.append(f"{level:.1f}" + ("*" if level < target - 0.5 else ""))
            entries.append({"name": f"usless_mobs:entity/{mob}/{event}_{v}"})
        data[key] = {"category": category, "subtitle": f"subtitles.usless_mobs.{key}", "sounds": entries}
        print(f"UMR_SOUND {key} variants={max(2, variants)} kind={kind} target={target:.0f} "
              f"lufs={','.join(levels)}")
    print(f"UMR_SOUND_LEVELS * = held below target by the {20 * math.log10(PEAK_CEILING):.1f} dBFS peak ceiling")
    SOUNDS_JSON.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
