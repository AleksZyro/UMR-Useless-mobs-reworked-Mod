"""Generate every UMR mob's own sounds (original, deterministic) and register them in sounds.json.

Owner brief (Andrin): Minecraft-like, but upgraded - never like hitting a metal plate or playing an
instrument. Vanilla mobs are short, slightly lo-fi, organic recordings (breaths, growls, hisses,
squelches, clicks, bone rattles, cloth, water, wood creaks). So every recipe here is built from organic
material only (tools/sounds/umr_sfx.py): rough glottal voices through formants, filtered noise, millisecond
ticks and rattles, stick-slip creaks, thuds, bubbles and squelches, and a short room. No pure tones, bells,
chords or long metallic resonances; tools/sounds/analyze_sound_tonality.py measures that for every file.

Per mob: bat = noisy squeaks + wing flutter; ocelot = breathy mew, hiss, purr; polar bear = growl, huff,
chuff; squids = wet swish, squish, jets, bubbles; giant squid = big wet whoosh, gurgle, deep groan;
axolotl = tiny wet squeaks; rooted husk = dry raspy groan + wood creak + sand; frost stray = dry bone
rattle + icy hiss + frost crunch; coral drowned = gurgling wet groan + water; allay = airy breathy chirps
+ wing flutter; spider = chittering clicks + hiss; endermite = scratchy chitter + hiss; void reaper =
whispery breath + cloth + void whoosh; living boss = deep bellow + bark creak; witch = cackling formant
voice + bubbling brew; slimes = squelch / splat (blue wetter, ender smeared, celestial with a starry fizz).
Every event has several variants (seeded), so repeated sounds do not repeat exactly.
Every file is finished the same way (umr_sfx.finish): DC removed, inaudible tail trimmed, faded at both
ends, and gained to the loudness target of its kind (ambient / hurt / death / ability) under a peak ceiling.

Usage: python tools/sounds/generate_umr_sounds.py [event_key ...]
       (writes sounds/entity/<mob>/<event>_<n>.ogg; with keys, only those events are regenerated)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from umr_sfx import (PEAK_CEILING, RATE, breath, bubbles, crackle, creak, creature_voice, curve,  # noqa: E402
                     decay, env, finish, fit, formant_filter, gurgle, highpass, lofi, loudness, lowpass, mix,
                     moving_band, n_samples, norm, place, rattle, reverb, rng, shaped, smooth_noise,
                     splash, squelch, swish, thud, tick, ticks, timeline, underwater, whoosh, white, write_ogg)

ROOT = Path(__file__).resolve().parents[2]
SOUNDS = ROOT / "src/main/resources/assets/usless_mobs/sounds"
SOUNDS_JSON = ROOT / "src/main/resources/assets/usless_mobs/sounds.json"


def jitter(v: int, spread: float = 0.08) -> float:
    return 1.0 + spread * math.sin(v * 2.39996 + 0.7)


# ---------------------------------------------------------------- shared organic layers
def voice(f0, formants, seed, **kw):
    """A rough creature voice (see umr_sfx.creature_voice) with UMR defaults: breathy, jittery, wandering."""
    opts = dict(breath=0.55, jitter=0.07, shimmer=0.3, wander=0.05)
    opts.update(kw)
    return creature_voice(f0, formants, seed, **opts)


def squeak(dur, f_start, f_peak, f_end, seed, breath=0.6, jitter_=0.08, bright=1.5):
    """A small animal squeak: a high, breathy, jittery voice (bat, axolotl, rabbit, allay chirp)."""
    f0 = curve([(0, f_start), (0.35, f_peak), (1, f_end)], dur)
    formants = [(f0 * bright, f0 * 0.9, 1.0), (f0 * bright * 2.1, f0 * 1.4, 0.35)]
    return voice(f0, formants, seed, breath=breath, jitter=jitter_, wander=0.06) * env(dur, 0.006, dur * 0.5)


def flutter(dur, seed, rate=14.0, centre=1400.0):
    """Wing or membrane beats: bursts of broad air noise at a slightly unsteady flap rate."""
    t = timeline(dur)
    r = rate * (1 + 0.08 * np.clip(smooth_noise(dur, seed + 1, 3.0), -2, 2))
    gate = np.clip(np.sin(2 * np.pi * np.cumsum(r) / RATE), 0, 1) ** 2
    air = shaped(dur, [(centre, centre * 0.7, 1.0), (centre * 2.5, centre * 1.2, 0.35)], seed)
    return air * gate * (0.8 + 0.2 * np.sin(2 * np.pi * 0.7 * t))


def hiss(dur, seed, centre=5000.0, width=2200.0):
    return shaped(dur, [(centre, width, 1.0), (centre * 1.5, width, 0.4)], seed)


def ice_crunch(dur, seed, at=0.0, size=1.0):
    """Frost and ice breaking: a dense bright crackle with a few sharp snaps, gone in a fraction of a second."""
    g = rng(seed)
    length = min(dur - at, 0.35 * size)
    e = decay(length, 14 / size, 0.001)
    grain = crackle(length, seed + 1, 1400, 4800, 2400, e) * e
    crunch = crackle(length, seed + 2, 500, 1600, 900, e) * e * 0.6
    snaps = ticks(length, list(np.sort(g.uniform(0, 0.06 * size, 3))), 4200, 2200, seed + 3, 420) * 1.1
    return place(dur, grain + crunch + snaps, at)


def wood_crack(dur, seed, at=0.0, size=1.0):
    """A branch or bark splitting: a quick cluster of dry knocks with a splintery crackle."""
    g = rng(seed)
    length = min(dur - at, 0.3 * size)
    e = decay(length, 18 / size, 0.001)
    knocks = ticks(length, list(np.sort(g.uniform(0, 0.05 * size, 4))), 1500, 900, seed + 1, 240)
    splinter = crackle(length, seed + 2, 900, 3000, 1600, e) * e * 0.6
    body = thud(length, seed + 3, 260, 25) * 0.45
    return place(dur, knocks + splinter + body, at)


def whisper(dur, seed, vowels=((700, 1200), (400, 2200), (600, 1000)), rate=3.0, brightness=2600.0):
    """Whispered syllables: breath noise through moving vowel formants, pulsing like speech."""
    f1 = curve([(i / (len(vowels) - 1), a) for i, (a, _b) in enumerate(vowels)], dur)
    f2 = curve([(i / (len(vowels) - 1), b) for i, (_a, b) in enumerate(vowels)], dur)
    src = highpass(white(dur, seed), 250, 2)
    w = formant_filter(src, [(f1, 220, 1.0), (f2, 320, 0.7), (brightness, 900, 0.35)])
    syll = 0.35 + 0.65 * np.clip(np.sin(2 * np.pi * rate * timeline(dur) + seed % 5), 0, 1) ** 1.5
    return norm(w) * syll


def void_air(dur, seed, lo=90.0, hi=400.0):
    """A hollow, dark rush of air - the void moving."""
    c = curve([(0, lo), (0.5, hi), (1, lo)], dur)
    return moving_band(dur, c, c * 1.0, seed)


# ---------------------------------------------------------------- living bat
def bat_ambient(v):  # a little bout of noisy squeaks and soft wing beats
    dur = 0.55
    out = np.zeros(n_samples(dur))
    for i, at in enumerate((0.02, 0.14, 0.24 + 0.02 * v)[: 2 + v % 2]):
        f = (3100 - 250 * i) * jitter(v)
        out += place(dur, squeak(0.06, f, f * 1.12, f * 0.7, 300 + 10 * v + i), at, 0.9 - 0.15 * i)
    wings = flutter(dur, 303 + v, 15, 1100) * env(dur, 0.05, 0.25) * 0.25
    return reverb(out + wings, 0.3, 0.22, 305 + v, 5000)


def bat_hurt(v):  # a sharp, rough shriek and a startled flap
    dur = 0.3
    shriek = squeak(0.18, 3300 * jitter(v), 3900, 2400, 310 + v, breath=0.55)
    wings = flutter(dur, 312 + v, 18, 1300) * decay(dur, 7) * 0.35
    return reverb(place(dur, shriek, 0.0) + wings, 0.25, 0.2, 311 + v, 6000)


def bat_death(v):  # a falling shriek, the wings stop, a soft little fall
    dur = 0.65
    shriek = squeak(0.32, 3500 * jitter(v), 3700, 1500, 320 + v, breath=0.6)
    wings = flutter(dur, 321 + v, curve([(0, 16), (1, 6)], dur).mean(), 1200) * curve([(0, 1), (0.6, 0.3), (1, 0)], dur) * 0.35
    fall = place(dur, thud(0.12, 323 + v, 500, 40), 0.5, 0.35)
    return reverb(place(dur, shriek, 0.0) + wings + fall, 0.35, 0.25, 322 + v, 5000)


def bat_bite(v):  # wing flutter as it swoops, then a snap of little teeth
    dur = 0.45
    wings = flutter(dur, 330 + v, 17, 1000) * env(dur, 0.02, 0.2) * 0.8
    teeth = ticks(dur, [0.28, 0.305, 0.33], 4300, 1800, 331 + v, 520)
    chitter = place(dur, squeak(0.05, 3600, 3900, 3000, 334 + v), 0.25, 0.5)
    return reverb(wings + teeth + chitter, 0.25, 0.2, 332 + v, 5000)


# ---------------------------------------------------------------- ocelot (cat)
def mew(dur, f_start, f_peak, f_end, seed, open_=1500.0, breath_=0.63, rough=0.0):
    """A cat's mew: rising and falling pitch while the mouth opens (m-e-ow), breathy and a little rough."""
    f0 = curve([(0, f_start), (0.35, f_peak), (1, f_end)], dur)
    f1 = curve([(0, open_ * 0.45), (0.4, open_), (1, open_ * 0.6)], dur)
    formants = [(f1, 650, 1.0), (f1 * 1.9, 1000, 0.5), (3900, 1400, 0.25)]
    return voice(f0, formants, seed, breath=breath_, jitter=0.1, shimmer=0.35, wander=0.07, rough=rough)


def ocelot_ambient(v):  # ocelots mew short and chirpy, sometimes with a soft trill
    dur = 0.42
    call = mew(dur, 520 * jitter(v), 760 * jitter(v), 430, 400 + v, rough=0.25 * (v % 2)) * env(dur, 0.03, 0.16)
    return reverb(call, 0.25, 0.16, 401 + v)


def ocelot_purr(v):  # a purr: the larynx flutters ~25 times a second on the in- and out-breath
    dur = 1.2
    t = timeline(dur)
    rumble = creak(dur, 410 + v, 25.0 * jitter(v, 0.05), [(220, 200, 1.0), (600, 400, 0.45), (1500, 800, 0.1)], 0.15)
    cycle = 0.45 + 0.55 * np.abs(np.sin(np.pi * 1.6 * t + 0.3))
    air = breath(dur, 411 + v, 500, 400) * cycle * 0.25
    return lofi((rumble * cycle + air) * env(dur, 0.15, 0.4), 5000, 1.3)


def ocelot_hurt(v):  # a short yowl with a hiss onset
    dur = 0.36
    yowl = mew(dur, 700 * jitter(v), 980, 520, 420 + v, open_=1800, breath_=0.6, rough=0.4) * env(dur, 0.01, 0.15)
    spit = hiss(dur, 421 + v, 5200, 2200) * decay(dur, 18) * 0.5
    return yowl + spit


def ocelot_death(v):  # a long, sinking mew that runs out of breath
    dur = 0.8
    wail = mew(dur, 640, 720 * jitter(v), 260, 430 + v, open_=1500, breath_=0.62) * env(dur, 0.02, 0.5)
    sigh = place(dur, breath(0.3, 432 + v, 700, 500), 0.5, 0.25)
    return reverb(wail + sigh, 0.35, 0.18, 431 + v)


def ocelot_pounce(v):  # hiss-snarl, the swipe of a paw and a soft landing
    dur = 0.45
    spit = hiss(dur, 440 + v, 4600, 2000) * env(dur, 0.005, 0.25) * 0.6
    snarl = voice(np.full(n_samples(dur), 150.0 * jitter(v)), [(900, 400, 1.0), (2000, 700, 0.5)], 441 + v,
                  breath=0.6, jitter=0.12, fry=0.3, rough=0.8) * env(dur, 0.02, 0.2) * 0.7
    paw = whoosh(0.18, 442 + v, 900, 2600, 0.6)
    land = thud(0.12, 443 + v, 350, 30)
    return spit + snarl + place(dur, paw, 0.12, 0.8) + place(dur, land, 0.32, 0.6)


# ---------------------------------------------------------------- polar bear
def huff(dur, seed, centre=380.0):
    """A big animal's forceful exhale through the nose."""
    return breath(dur, seed, centre, centre * 0.8) * decay(dur, 9 / dur, 0.008)


def bear_ambient(v):  # chuffs and a low, grumbling moan
    dur = 0.95
    out = place(dur, huff(0.18, 500 + v, 360), 0.0, 0.9) + place(dur, huff(0.16, 503 + v, 420), 0.22, 0.8)
    moan = voice(curve([(0, 95 * jitter(v)), (1, 80)], 0.5), [(400, 260, 1.0), (850, 400, 0.5), (1800, 700, 0.2)],
                 501 + v, breath=0.72, fry=0.65, rough=0.35, jitter=0.12, wander=0.14, tilt=-5) * env(0.5, 0.08, 0.25)
    out += place(dur, moan, 0.42, 0.9)
    return reverb(out, 0.35, 0.18, 502 + v, 2500)


def bear_hurt(v):  # a pained grunt that breaks into a growl
    dur = 0.45
    f0 = curve([(0, 150 * jitter(v)), (0.3, 190), (1, 110)], dur)
    grunt = voice(f0, [(600, 320, 1.0), (1300, 500, 0.6), (2400, 800, 0.2)], 510 + v, breath=0.68, fry=0.6, rough=0.5,
                  jitter=0.12, wander=0.12)
    return reverb(grunt * env(dur, 0.01, 0.2) + huff(dur, 512 + v, 500) * 0.35, 0.3, 0.18, 511 + v, 2500)


def bear_death(v):  # a long, sinking groan and a last breath
    dur = 1.15
    f0 = curve([(0, 160), (0.3, 140 * jitter(v)), (1, 60)], dur)
    groan = voice(f0, [(curve([(0, 650), (1, 350)], dur), 300, 1.0), (1200, 500, 0.4)], 520 + v,
                  breath=0.6, fry=0.45, rough=0.35, tilt=-5) * env(dur, 0.03, 0.55)
    last = place(dur, huff(0.3, 523 + v, 300), 0.82, 0.5)
    fall = place(dur, thud(0.3, 524 + v, 160, 10), 0.75, 0.6)
    return reverb(groan + last + fall, 0.5, 0.22, 521 + v, 2200)


def bear_charge(v):  # the roar before a charge, then heavy paws
    if v == 1:  # short version: the roar bursts out at once (peak at most 0.15 s, about 0.6 s long)
        dur = 0.5
        f0 = curve([(0, 150 * jitter(v)), (0.15, 175), (1, 105)], dur)
        roar = voice(f0, [(curve([(0, 800), (0.25, 900), (1, 550)], dur), 380, 1.0), (1700, 650, 0.6), (2800, 900, 0.2)],
                     530 + v, breath=0.6, fry=0.35, rough=0.7, jitter=0.1) * env(dur, 0.015, 0.3)
        roar = roar * curve([(0, 0.8), (0.2, 1.0), (1, 0.35)], dur)
        return reverb(roar, 0.12, 0.2, 531 + v, 3000)
    dur = 1.0
    f0 = curve([(0, 110 * jitter(v)), (0.2, 170), (0.7, 150), (1, 100)], 0.85)
    roar = voice(f0, [(curve([(0, 500), (0.3, 900), (1, 600)], 0.85), 380, 1.0), (1700, 650, 0.6), (2800, 900, 0.2)],
                 530 + v, breath=0.6, fry=0.35, rough=0.7, jitter=0.1) * env(0.85, 0.04, 0.35)
    steps = sum(place(dur, thud(0.15, 532 + v + k, 180, 20), 0.62 + 0.12 * k, 0.6) for k in range(3))
    return reverb(place(dur, roar, 0.0) + steps, 0.45, 0.22, 531 + v, 3000)


# ---------------------------------------------------------------- giant squid and squids (under water)
def deep_water(dur, seed, base=120.0):
    """Heavy water moving around a huge body: a broad, slowly swelling low rush (no droning tone)."""
    c = base * (1 + 0.35 * np.clip(smooth_noise(dur, seed + 1, 1.2), -2, 2))
    swell = 0.55 + 0.45 * np.clip(smooth_noise(dur, seed + 2, 1.5), -1, 1.5)
    return moving_band(dur, c, c * 1.1, seed) * swell


def wet_groan(dur, f_start, f_end, seed, formant=280.0):
    """A huge wet throat groaning under water: low rough voice, lots of breath, gurgling flutter."""
    f0 = curve([(0, f_start), (1, f_end)], dur)
    return voice(f0, [(formant, formant * 1.2, 1.0), (formant * 2.4, formant * 1.6, 0.4)], seed, breath=0.7,
                 fry=0.5, rough=0.5, jitter=0.12, wander=0.08, tilt=-6)


def giant_squid_ambient(v):  # the deep sea shifts around the beast, its body gurgles
    dur = 2.2
    body = deep_water(dur, 600 + v) * env(dur, 0.5, 0.9)
    gulp = gurgle(dur, 601 + v, 5, 150, 450) * curve([(0, 0), (0.4, 0.6), (0.7, 0.3), (1, 0)], dur) * 0.6
    flesh = creak(dur, 604 + v, 22, [(240, 180, 1.0), (600, 350, 0.4)]) * env(dur, 0.6, 0.8) * 0.3
    return reverb(underwater(body + gulp + flesh, 602 + v), 0.9, 0.4, 603 + v, 900)


def giant_squid_hurt(v):  # a burst of water and a deep, wet groan
    dur = 0.65
    groan = wet_groan(dur, 70 * jitter(v), 50, 610 + v) * env(dur, 0.02, 0.3)
    burst = splash(dur, 611 + v, 2.5) * decay(dur, 6) * 0.7
    pops = bubbles(dur, list(np.linspace(0.08, 0.45, 6) + 0.01 * v), 614 + v, 180, 500) * 0.5
    return reverb(underwater(groan + burst + pops, 612 + v), 0.7, 0.35, 613 + v, 800)


def giant_squid_death(v):  # the last groan sinks away, a cloud of bubbles rises
    dur = 1.1
    groan = wet_groan(dur, 64, 32, 620 + v, 240) * env(dur, 0.05, 0.6)
    g = rng(621 + v)
    rise = bubbles(dur, list(np.sort(g.uniform(0.15, 0.85, 16))), 621 + v, 200, 700) * 0.6
    rush = deep_water(dur, 624 + v, 90) * curve([(0, 0.3), (0.4, 0.8), (1, 0)], dur) * 0.8
    return reverb(underwater(groan + rise + rush, 622 + v), 0.45, 0.42, 623 + v, 800)


def giant_squid_ink(v):  # the mantle contracts and a cloud of ink jets out
    dur = 0.9
    pump = thud(0.3, 631 + v, 120, 10)
    jet = moving_band(dur, curve([(0, 250), (0.25, 700), (1, 300)], dur), 350, 630 + v) * env(dur, 0.02, 0.6)
    fizz = bubbles(dur, list(np.linspace(0.15, 0.6, 7) + 0.01 * v), 634 + v, 300, 900) * 0.4
    return reverb(underwater(jet + place(dur, pump, 0.0, 1.1) + fizz, 632 + v), 0.7, 0.32, 633 + v, 900)


def sucker_pops(dur, times, seed):
    """Suckers gripping and letting go: tiny wet squelches."""
    return sum(place(dur, squelch(0.07, seed + i, 900, 380, 0.6, 0.6), at, 0.8) for i, at in enumerate(times))


def giant_squid_grab(v):  # tentacles lash out, suckers grip
    dur = 0.8
    lash = whoosh(0.3, 640 + v, 300, 1100, 0.6)
    pops = sucker_pops(dur, list(np.linspace(0.3, 0.62, 6) + 0.01 * v), 641 + v)
    return reverb(underwater(place(dur, lash, 0.0) + pops * 1.2, 642 + v), 0.6, 0.32, 643 + v, 1000)


def giant_squid_current(v):  # a deep swell pulling the water
    dur = 1.6
    swell = deep_water(dur, 650 + v, 100) * env(dur, 0.6, 0.6)
    rush = whoosh(dur, 651 + v, 200, 650, 0.55) * 0.7
    return reverb(underwater(swell + rush, 652 + v), 1.0, 0.45, 653 + v, 800)


def giant_squid_dash(v):  # water parts as the body rams forward
    dur = 0.7
    rush = whoosh(dur, 660 + v, 300, 1300, 0.35)
    churn = gurgle(dur, 663 + v, 10, 200, 600) * curve([(0, 0), (0.4, 0.5), (1, 0)], dur) * 0.4
    return reverb(underwater(rush + churn, 661 + v), 0.5, 0.28, 662 + v, 1000)


def giant_squid_telegraph(v):  # a warning: the beast draws water in, a low wet gurgle swelling up
    dur = 0.55
    swell = curve([(0, 0.15), (0.7, 1.0), (1, 0)], dur)
    body = deep_water(dur, 670 + v, 95) * swell
    draw = moving_band(dur, curve([(0, 110), (0.7, 260), (1, 150)], dur), 160, 672 + v) * swell * 0.7
    throat = lowpass(gurgle(dur, 671 + v, 8, 120, 300, 0.5), 600) * swell * 0.45
    return reverb(underwater(body + draw + throat, 673 + v), 0.25, 0.25, 674 + v, 800)


def squid_ambient(v):  # a soft wet swish of the mantle, a bubble or two
    dur = 0.9
    swim = whoosh(dur, 700 + v, 200, 600, 0.35)
    pops = bubbles(dur, [0.45 + 0.05 * v, 0.62], 702 + v, 300, 800) * 0.4
    return underwater(swim + pops, 701 + v)


def squid_hurt(v):  # a squeezed, wet squish and a burst of bubbles
    dur = 0.35
    squish = squelch(0.25, 710 + v, 800, 300, 0.8)
    pops = bubbles(dur, [0.05, 0.1, 0.14], 711 + v, 300, 900) * 0.5
    return underwater(place(dur, squish, 0.0) + pops, 712 + v)


def squid_death(v):  # the body goes limp and sinks, the last bubbles rise
    dur = 0.9
    sink = moving_band(dur, curve([(0, 420), (1, 160)], dur), 250, 720 + v) * env(dur, 0.02, 0.6)
    pops = bubbles(dur, [0.2, 0.33, 0.5, 0.71], 721 + v, 300, 900) * 0.6
    return reverb(underwater(sink + pops, 722 + v), 0.5, 0.28, 723 + v, 900)


def squid_squirt(v):  # a jet of water from the siphon
    dur = 0.5
    jet = moving_band(dur, curve([(0, 300), (0.2, 800), (1, 350)], dur), 400, 730 + v) * env(dur, 0.005, 0.38)
    return underwater(jet, 731 + v)


def glow_fizz(dur, seed, density=500.0):
    """The glowing body's soft sparkle: a faint, bright effervescent fizz (no ringing)."""
    e = curve([(0, 0), (0.3, 1), (1, 0)], dur)
    return crackle(dur, seed, density, 5500, 2200, e) * e


def glow_squid_ambient(v):  # squid swish with a faint effervescent sparkle
    dur = 1.1
    swim = fit(squid_ambient(v), dur)
    return swim + 0.12 * glow_fizz(dur, 740 + v, 400)


# ---------------------------------------------------------------- axolotl
def axolotl_ambient(v):  # a soft little wet squeak and a bubble
    dur = 0.4
    sq = squeak(0.13, 1700 * jitter(v), 2100, 1500, 800 + v, breath=0.62, bright=1.4)
    pop = bubbles(dur, [0.26], 801 + v, 500, 900) * 0.6
    return underwater(place(dur, sq, 0.02) + pop, 802 + v) * 0.6 + place(dur, sq, 0.02) * 0.4


def axolotl_hurt(v):
    dur = 0.25
    return squeak(dur, 2400 * jitter(v), 2700, 1500, 810 + v, breath=0.6, bright=1.4)


def axolotl_death(v):  # a fading squeak and a few bubbles
    dur = 0.6
    sq = squeak(dur, 2200, 2300, 800, 820 + v, breath=0.62, bright=1.4)
    pops = bubbles(dur, [0.3, 0.42, 0.5], 821 + v, 400, 900) * 0.5
    return underwater(sq + pops, 822 + v) * 0.5 + sq * 0.5


def axolotl_bubble(v):  # a puffed bubble shot
    dur = 0.35
    puff = moving_band(dur, curve([(0, 300), (0.3, 900), (1, 400)], dur), 350, 830 + v) * decay(dur, 12, 0.004)
    pops = bubbles(dur, [0.02, 0.05, 0.09], 831 + v, 400 * jitter(v), 1100) * 0.8
    return underwater(puff + pops, 832 + v)


# ---------------------------------------------------------------- rooted husk (dry husk overgrown by roots)
def husk_groan(dur, f_start, f_end, seed, formant=500.0):
    """A dry, raspy throat: mostly breath and creaky fry, very little tone."""
    f0 = curve([(0, f_start), (1, f_end)], dur)
    return voice(f0, [(formant, 350, 1.0), (formant * 2.7, 700, 0.5), (3000, 1200, 0.2)], seed,
                 breath=0.7, fry=0.45, rough=0.35, jitter=0.1)


def sand(dur, seed, density=600.0):
    """Dry sand and husk flakes trickling."""
    return crackle(dur, seed, density, 3200, 1800) * (0.6 + 0.4 * np.clip(smooth_noise(dur, seed + 1, 8.0), -1, 1.5))


def husk_ambient(v):  # dry raspy groan over creaking roots
    dur = 1.1
    groan = husk_groan(dur, 105 * jitter(v), 90, 900 + v) * env(dur, 0.12, 0.4)
    roots = creak(dur, 901 + v, curve([(0, 30), (0.5, 55), (1, 35)], dur)) * env(dur, 0.2, 0.4) * 0.5
    return reverb(groan + roots + sand(dur, 903 + v) * 0.08, 0.4, 0.18, 902 + v, 2500)


def husk_hurt(v):  # a crack of dry wood and a rasping grunt
    dur = 0.4
    crack = wood_crack(dur, 910 + v, 0.0, 0.8)
    grunt = husk_groan(dur, 140 * jitter(v), 100, 911 + v, 600) * env(dur, 0.01, 0.2)
    return crack * 0.9 + grunt


def husk_death(v):  # the groan dries out, roots snap, the husk crumbles to sand
    dur = 1.3
    groan = husk_groan(dur, 120, 55, 920 + v) * env(dur, 0.03, 0.7)
    snaps = sum(wood_crack(dur, 921 + v + k, at, 0.6) for k, at in enumerate((0.35, 0.52, 0.66, 0.9)))
    crumble = sand(dur, 922 + v, 1500) * curve([(0, 0), (0.5, 0.2), (0.8, 0.7), (1, 0)], dur)
    return reverb(groan + snaps * 0.8 + crumble * 0.4, 0.45, 0.18, 923 + v, 2500)


def husk_swing(v):  # the axe swings through the air (played at swing start, also on a miss)
    dur = 0.4
    swing = whoosh(dur, 935 + v, 450 * jitter(v), 1400, 0.72)
    cloth = swish(dur, 936 + v, 2200, 0.65) * 0.25
    return reverb(swing + cloth + sand(dur, 937 + v, 400) * 0.05, 0.2, 0.15, 938 + v, 2500)


def husk_chop(v):  # the axe bites into wood and bone: a short crack at contact (only on a real hit)
    dur = 0.3
    bite = thud(dur, 931 + v, 240, 16) + wood_crack(dur, 932 + v, 0.0, 0.8) * 0.7
    return reverb(bite, 0.2, 0.15, 933 + v, 2500)


# ---------------------------------------------------------------- frost stray (bones and ice)
def icy_breath(dur, seed):
    """A cold, thin breath of wind through a skull."""
    c = 3800 * (1 + 0.25 * np.clip(smooth_noise(dur, seed + 1, 2.0), -2, 2))
    return moving_band(dur, c, 1800, seed)


def stray_ambient(v):  # rattling bones and an icy breath
    dur = 1.0
    bones = rattle(dur, 1001 + v, 7, 0.1, 0.5, 1900)
    wind = icy_breath(dur, 1000 + v) * env(dur, 0.3, 0.5) * 0.25
    frost = crackle(dur, 1003 + v, 120, 5200, 2000) * env(dur, 0.2, 0.4) * 0.15
    return reverb(bones + wind + frost, 0.4, 0.25, 1002 + v, 4000)


def stray_hurt(v):  # bones knock hard together, frost cracks off
    dur = 0.4
    bones = rattle(dur, 1010 + v, 6, 0.0, 0.1, 2100)
    return reverb(bones + ice_crunch(dur, 1011 + v, 0.0, 0.6) * 0.6, 0.3, 0.22, 1012 + v, 5000)


def stray_death(v):  # the bones fall apart, the frost crust shatters
    dur = 1.2
    shatter = ice_crunch(dur, 1020 + v, 0.04, 1.2) + ice_crunch(dur, 1021 + v, 0.14, 0.8) * 0.6
    fall = rattle(dur, 1022 + v, 18, 0.2, 0.75, 1700)
    skull = place(dur, thud(0.2, 1024 + v, 420, 25, 0.6), 0.85, 0.5)
    dust = crackle(dur, 1025 + v, 700, 4500, 2200, curve([(0, 1), (0.7, 0.5), (1, 0)], dur)) * 0.25
    wind = icy_breath(dur, 1026 + v) * curve([(0, 0.6), (0.6, 0.3), (1, 0)], dur) * 0.35
    return reverb(shatter + fall + skull + dust + wind, 0.5, 0.25, 1023 + v, 5000)


def stray_shoot(v):  # the bow snaps, the arrow hisses away with a breath of frost
    dur = 0.45
    snap = mix(tick(1800 * jitter(v), 1200, 1030 + v, 0.04, 200), 0.6 * tick(4200, 2000, 1032 + v, 0.03, 380))
    zip_ = whoosh(0.3, 1033 + v, 1500, 5000, 0.2) * 0.6
    frost = icy_breath(dur, 1034 + v) * decay(dur, 9) * 0.3
    return reverb(place(dur, snap, 0.0) + place(dur, zip_, 0.01) + frost, 0.25, 0.18, 1031 + v, 5000)


def stray_volley(v):  # cold gathers in a rising hiss, then a burst of ice
    dur = 1.4
    gather = moving_band(dur, curve([(0, 800), (0.8, 5000), (1, 3000)], dur), 1600, 1040 + v)
    gather *= curve([(0, 0), (0.8, 1), (0.85, 0.1), (1, 0)], dur)
    burst = ice_crunch(dur, 1041 + v, 1.12, 1.0) + ice_crunch(dur, 1042 + v, 1.18, 0.7) * 0.8
    return reverb(gather * 0.5 + burst, 0.5, 0.25, 1043 + v, 5000)


# ---------------------------------------------------------------- coral drowned
def drowned_groan(dur, f_start, f_end, seed):
    f0 = curve([(0, f_start), (1, f_end)], dur)
    return voice(f0, [(450, 300, 1.0), (1100, 500, 0.4), (2400, 900, 0.15)], seed, breath=0.6, fry=0.4,
                 rough=0.45, tilt=-5)


def drowned_ambient(v):  # a drowned throat full of water
    dur = 1.0
    groan = drowned_groan(dur, 115 * jitter(v), 95, 1100 + v) * env(dur, 0.1, 0.4)
    return underwater(groan, 1101 + v) * 0.7 + gurgle(dur, 1102 + v, 12, 250, 800) * 0.45 * env(dur, 0.1, 0.3)


def drowned_hurt(v):  # a choked grunt, a gurgle and the crunch of coral
    dur = 0.45
    grunt = drowned_groan(dur, 150 * jitter(v), 110, 1110 + v) * env(dur, 0.01, 0.25)
    coral = crackle(0.12, 1113 + v, 900, 2600, 1300, decay(0.12, 30)) * decay(0.12, 30)
    return underwater(grunt, 1111 + v) + place(dur, coral, 0.0, 0.3) + gurgle(dur, 1112 + v, 16) * 0.35


def drowned_death(v):  # a sinking, gargling groan and rising bubbles
    dur = 1.2
    groan = drowned_groan(dur, 120, 50, 1120 + v) * env(dur, 0.03, 0.7)
    gargle = gurgle(dur, 1122 + v, 9, 200, 700) * curve([(0, 0.3), (0.5, 1), (1, 0)], dur) * 0.7
    return reverb(underwater(groan, 1121 + v) + gargle, 0.6, 0.3, 1123 + v, 1200)


def drowned_surge(v):  # a wave pushed out by the coral
    dur = 1.1
    wave = whoosh(dur, 1130 + v, 250, 900, 0.4)
    churn = gurgle(dur, 1133 + v, 14, 300, 1000) * curve([(0, 0), (0.45, 0.6), (1, 0)], dur) * 0.4
    return reverb(underwater(wave + churn, 1131 + v) + wave * 0.3, 0.6, 0.32, 1132 + v, 1500)


def drowned_bolt(v):  # a jet of water flung through the sea
    dur = 0.5
    jet = moving_band(dur, curve([(0, 400), (0.2, 1200), (1, 600)], dur), 600, 1140 + v) * env(dur, 0.01, 0.35)
    spray = splash(dur, 1142 + v, 1.2) * decay(dur, 10) * 0.3
    return underwater(jet, 1141 + v) + 0.3 * jet + spray


# ---------------------------------------------------------------- helping allay (airy, breathy chirps)
def allay_chirp(dur, f_start, f_peak, f_end, seed, breath_=0.66):
    """A soft, airy little voice: high, mostly breath, with a sweet rising-falling contour."""
    f0 = curve([(0, f_start), (0.4, f_peak), (1, f_end)], dur)
    formants = [(f0 * 1.7, 900, 1.0), (f0 * 3.4, 1500, 0.35)]
    return voice(f0, formants, seed, breath=breath_, jitter=0.08, shimmer=0.3, wander=0.05) * env(dur, 0.02, dur * 0.5)


def allay_wings(dur, seed):
    return flutter(dur, seed, 22, 3600) * 0.18


def allay_song(contour, dur, seed, gap=0.12):
    """A few airy chirps one after another (each contour entry: start, peak, end Hz) over soft wings."""
    out = np.zeros(n_samples(dur))
    for i, (a, b, c) in enumerate(contour):
        out += place(dur, allay_chirp(0.14, a, b, c, seed + i), 0.02 + i * gap, 0.95 - 0.1 * i)
    return reverb(out + allay_wings(dur, seed + 9) * env(dur, 0.1, 0.3), 0.45, 0.28, seed + 10, 7000)


def sparkle(dur, seed, density=700.0, centre=6000.0):
    """A glittery, airy fizz (magic dust) instead of chimes."""
    e = curve([(0, 0), (0.2, 1), (1, 0)], dur)
    return crackle(dur, seed, density, centre, 2400, e) * e


def allay_ambient(v):
    base = 900 * jitter(v, 0.1)
    contour = [(base, base * 1.25, base * 1.1), (base * 1.1, base * 1.35, base * 0.95), (base, base * 1.2, base * 1.3)]
    return allay_song(contour[: 2 + v % 2], 0.9, 1200 + v)


def allay_reveal(v):  # an excited rising chirp and a puff of glitter
    dur = 1.0
    call = allay_song([(1000, 1300, 1250), (1100, 1500, 1600)], dur, 1210 + v, 0.09)
    lift = moving_band(dur, curve([(0, 1500), (0.6, 6500), (1, 5000)], dur), 1500, 1213 + v) * env(dur, 0.1, 0.4)
    return mix(call, lift * 0.2 + sparkle(dur, 1214 + v) * 0.25)


def allay_shield(v):  # a soft protective breath swells around, two calm chirps
    dur = 1.0
    swell = moving_band(dur, curve([(0, 400), (0.5, 1400), (1, 700)], dur), 700, 1220 + v) * env(dur, 0.25, 0.5)
    call = allay_song([(900, 1100, 1000), (950, 1150, 1050)], dur, 1222 + v, 0.18)
    return mix(call, swell * 0.4)


def allay_heal(v):  # a gentle rising sigh with a warm chirp and a light fizz
    dur = 1.2
    sigh = breath(dur, 1230 + v, 1800, 1200, inhale=True) * 0.35
    call = allay_song([(950, 1200, 1150), (1050, 1350, 1400)], dur, 1232 + v, 0.22)
    return mix(call, sigh + sparkle(dur, 1234 + v, 400) * 0.2)


def allay_return(v):  # chirps that settle downwards as it flies back
    return allay_song([(1300, 1400, 1150), (1150, 1250, 1000), (1000, 1100, 850)], 0.9, 1240 + v, 0.1)


def allay_bond(v):  # a happy, quickening trill of chirps
    contour = [(950, 1200, 1100), (1000, 1250, 1150), (1050, 1350, 1250), (1100, 1450, 1500)]
    dur = 1.3
    out = np.zeros(n_samples(dur))
    for i, (a, b, c) in enumerate(contour):
        out += place(dur, allay_chirp(0.12, a * jitter(v, 0.04), b, c, 1250 + v + i), 0.03 + 0.15 * i - 0.01 * i * i, 0.9)
    return reverb(out + allay_wings(dur, 1259 + v) * env(dur, 0.1, 0.3) + sparkle(dur, 1258 + v, 300) * 0.15,
                  0.45, 0.28, 1260 + v, 7000)


# ---------------------------------------------------------------- web cave spider
def chitter(dur, seed, start, count, gap=0.028, centre=3200.0):
    """Mandibles clicking in a quick burst."""
    g = rng(seed)
    times = [start + i * gap * g.uniform(0.75, 1.3) for i in range(count)]
    return ticks(dur, times, centre, centre * 0.5, seed, 480)


def spider_hiss(dur, seed, rate=6.0):
    """A breathy spider hiss, pulsing with its breathing."""
    pulse = 0.55 + 0.45 * np.clip(np.sin(2 * np.pi * rate * timeline(dur) + seed % 6), -0.2, 1)
    return moving_band(dur, 4800 * (1 + 0.15 * np.clip(smooth_noise(dur, seed + 1, 4), -2, 2)), 2200, seed) * pulse


def spider_ambient(v):  # mandible chitter and a dry, breathy hiss
    dur = 0.6
    h = spider_hiss(dur, 1300 + v) * env(dur, 0.05, 0.3) * 0.4
    return h + chitter(dur, 1301 + v, 0.05, 3 + v % 3) + chitter(dur, 1302 + v, 0.33, 3, 0.03, 2800) * 0.7


def spider_hurt(v):  # a sharp hiss and a clatter of mandibles
    dur = 0.3
    return spider_hiss(dur, 1310 + v, 10) * decay(dur, 12) + chitter(dur, 1311 + v, 0.0, 3, 0.022, 3000)


def spider_death(v):  # the hiss dies out, legs scrape and curl
    dur = 0.8
    h = spider_hiss(dur, 1320 + v, 4) * env(dur, 0.01, 0.6)
    scrape = crackle(dur, 1322 + v, 300, 2200, 1200, curve([(0, 0), (0.4, 1), (1, 0)], dur)) * 0.4
    return h + scrape + chitter(dur, 1321 + v, 0.1, 4, 0.07, 2600) * 0.8


def spider_cast(v):  # silk shot out with a fast zip
    dur = 0.45
    zip_ = crackle(dur, 1330 + v, 1600, 2800, 1300, curve([(0, 1), (1, 0)], dur)) * env(dur, 0.01, 0.3)
    air = whoosh(dur, 1331 + v, 1500, 4000, 0.25) * 0.5
    return zip_ + air


# ---------------------------------------------------------------- soul endermite
def mite_scratch(dur, seed, rate=18.0):
    """An insect's scratchy chitter: bursts of dense crackle at an unsteady rate, with a raspy edge."""
    t = timeline(dur)
    gate = np.clip(np.sin(2 * np.pi * rate * t * (1 + 0.15 * np.clip(smooth_noise(dur, seed + 1, 3), -2, 2))), 0, 1) ** 3
    return crackle(dur, seed, 2400, 4200, 2000) * gate + 0.3 * moving_band(dur, 3500, 1600, seed + 2) * gate


def mite_screech(v):  # a scratchy, skittering chitter with a raspy hiss
    dur = 0.45
    out = mite_scratch(dur, 1400 + v, 16 + 3 * (v % 2)) * env(dur, 0.01, 0.15)
    squeal = moving_band(0.12, curve([(0, 3200), (1, 4400)], 0.12), 1500, 1401 + v) * env(0.12, 0.01, 0.08)
    return reverb(out + place(dur, squeal, 0.18 + 0.03 * v, 0.6), 0.3, 0.25, 1402 + v, 6000)


def mite_hurt(v):
    dur = 0.25
    return mite_scratch(dur, 1410 + v, 24) * decay(dur, 9, 0.002) + hiss(dur, 1411 + v, 4500, 1800) * decay(dur, 16) * 0.5


def mite_death(v):  # the chitter slows and fades, a tiny squish
    dur = 0.6
    scratch = mite_scratch(dur, 1420 + v, curve([(0, 22), (1, 8)], dur).mean()) * env(dur, 0.005, 0.4)
    squish = place(dur, squelch(0.12, 1421 + v, 1400, 700, 0.3, 0.6), 0.3, 0.5)
    return reverb(scratch + squish, 0.35, 0.25, 1422 + v, 5000)


# ---------------------------------------------------------------- void reaper (whisper, cloth, void)
def reaper_ambient(v):  # a whispering breath, robes stirring, the void rushing behind
    dur = 1.6
    words = whisper(dur, 1500 + v, ((700, 1200), (400, 2200), (600, 900), (500, 1600)), 2.6) * env(dur, 0.3, 0.5) * 0.5
    robes = swish(dur, 1503 + v, 2200, 0.55) * 0.25
    void = void_air(dur, 1501 + v, 80, 300) * env(dur, 0.4, 0.6) * 0.5
    return reverb(words + robes + void, 0.8, 0.45, 1502 + v, 3000)


def reaper_hurt(v):  # its robes snap and a hollow, breathy gasp
    dur = 0.5
    cloth = swish(0.2, 1510 + v, 1800, 0.15)
    gasp = voice(curve([(0, 90 * jitter(v)), (1, 70)], dur), [(400, 300, 1.0), (1200, 600, 0.4)], 1511 + v,
                 breath=0.85, fry=0.4) * env(dur, 0.01, 0.3)
    return reverb(place(dur, cloth, 0.0, 0.8) + gasp, 0.45, 0.35, 1512 + v, 2500)


def reaper_death(v):  # a whispered exhale unravels into the void
    dur = 0.95
    exhale = whisper(dur, 1520 + v, ((800, 1300), (600, 1000), (400, 800)), 2.4, 2000) * env(dur, 0.03, 0.6) * 0.7
    rush = void_air(dur, 1521 + v, 60, 350) * curve([(0, 0), (0.35, 1), (1, 0)], dur)
    robes = swish(dur, 1523 + v, 1600, 0.2) * curve([(0, 1), (1, 0)], dur) * 0.35
    return reverb(exhale + rush * 0.6 + robes, 0.45, 0.4, 1522 + v, 2500)


def reaper_cleave(v):  # a heavy scythe swing cutting the air, the robes following
    dur = 0.6
    swing = whoosh(dur, 1530 + v, 600, 2600 * jitter(v), 0.45)
    edge = moving_band(dur, curve([(0, 3000), (0.45, 7000), (1, 3000)], dur), 1800, 1532 + v)
    edge *= curve([(0, 0), (0.42, 1), (0.52, 0.1), (1, 0)], dur)
    robes = swish(dur, 1533 + v, 1500, 0.6) * 0.4
    return reverb(swing + edge * 0.35 + robes, 0.45, 0.28, 1531 + v, 4000)


def reaper_rift(v):  # space tears open: a ripping crackle over a deep, hollow rush
    dur = 1.2
    rip = crackle(dur, 1540 + v, 1800, 1800, 1200, curve([(0, 0), (0.7, 1), (1, 0)], dur))
    tear = moving_band(dur, curve([(0, 300), (0.75, 2400), (1, 800)], dur), 900, 1542 + v) * curve([(0, 0), (0.7, 1), (1, 0)], dur)
    deep = void_air(dur, 1543 + v, 50, 180) * env(dur, 0.2, 0.5)
    return reverb(rip * 0.4 + tear * 0.6 + deep * 0.7, 0.9, 0.45, 1541 + v, 3000)


def reaper_mark(v):  # a death mark: a heavy, muffled heartbeat strikes at once, then a close whisper fades
    dur = 1.3
    beats = sum(place(dur, thud(0.3, 1551 + v + k, 90, 12, 0.1), at, g) for k, (at, g) in
                enumerate(((0.02, 1.0), (0.26, 0.7))))
    words = whisper(dur, 1550 + v, ((500, 900), (700, 1200), (400, 800)), 1.6, 1800) * curve([(0, 0.3), (0.15, 1), (1, 0)], dur) * 0.45
    pull = void_air(dur, 1553 + v, 50, 200) * curve([(0, 0.6), (0.2, 0.5), (1, 0)], dur) * 0.4
    return reverb(beats * 1.4 + words + pull, 0.6, 0.4, 1554 + v, 3000)


def reaper_snare(v):  # shadows creep in with a hiss, then snap shut
    dur = 0.8
    creep = void_air(dur, 1561 + v, 150, 600) * curve([(0, 0), (0.35, 1), (0.45, 0.2), (1, 0)], dur)
    snap = place(dur, swish(0.12, 1560 + v, 1500, 0.1) + thud(0.12, 1563 + v, 300, 30), 0.35)
    return reverb(creep * 0.6 + snap, 0.5, 0.32, 1562 + v, 3000)


def reaper_siphon(v):  # life drawn in: a long inhaling rush and a whisper
    dur = 1.5
    inhale = breath(dur, 1570 + v, 700, 600, inhale=True)
    words = whisper(dur, 1571 + v, ((400, 1800), (700, 1200)), 3.5) * curve([(0, 0), (0.85, 0.5), (1, 0)], dur)
    return reverb(inhale + words * 0.4, 0.8, 0.4, 1572 + v, 3000)


def reaper_step(v):  # vanishes in a puff of shadow and a flick of robes
    dur = 0.6
    puff = void_air(dur, 1580 + v, 120, 600) * curve([(0, 0), (0.15, 1), (0.5, 0.5), (1, 0)], dur)
    flick = swish(0.3, 1581 + v, 1800, 0.3)
    return reverb(puff + place(dur, flick, 0.0, 0.6), 0.5, 0.4, 1582 + v, 3000)


# ---------------------------------------------------------------- living boss (bark colossus, stag-like bellow)
def bellow(dur, f0, seed, formant):
    """A huge creature's bellow: deep, rough, breathy, with a creaky fry - more growl than tone."""
    return voice(f0, [(formant, formant * 0.8, 1.0), (formant * 2.2, formant * 1.3, 0.5), (2200, 900, 0.15)], seed,
                 breath=0.62, fry=0.5, rough=0.55, jitter=0.11, wander=0.08, tilt=-5)


def bark_creak(dur, seed, rate):
    return creak(dur, seed, rate, [(260, 180, 1.0), (700, 400, 0.6), (1700, 900, 0.25)], 0.4)


def warden_ambient(v):  # deep creaking breath of a living tree
    dur = 2.0
    air = breath(dur, 1600 + v, 260, 220) * curve([(0, 0), (0.45, 1), (0.55, 0.6), (1, 0)], dur)
    wood = bark_creak(dur, 1601 + v, curve([(0, 18), (0.5, 40), (1, 22)], dur)) * env(dur, 0.4, 0.5)
    return reverb(air * 0.8 + wood * 0.7, 0.9, 0.38, 1602 + v, 1800)


def warden_hurt(v):  # bark cracks and a deep grunt
    dur = 0.6
    crack = wood_crack(dur, 1610 + v, 0.0, 1.3)
    grunt = bellow(dur, curve([(0, 70 * jitter(v)), (1, 55)], dur), 1611 + v, 300) * env(dur, 0.02, 0.3)
    return reverb(crack + grunt, 0.6, 0.32, 1612 + v, 1800)


def warden_death(v):  # the trunk splits at once, crashes down and groans out
    dur = 0.95
    split = bark_creak(dur, 1620 + v, curve([(0, 40), (0.15, 80), (0.2, 0)], dur)) * curve([(0, 0.6), (0.15, 1), (0.2, 0)], dur)
    cracks = sum(wood_crack(dur, 1624 + v + k, at, 1.4) for k, at in enumerate((0.04, 0.12, 0.2)))
    fall = place(dur, thud(0.6, 1621 + v, 120, 5, 0.4), 0.24, 1.4)
    groan = bellow(dur, curve([(0, 65), (1, 30)], dur), 1622 + v, 260) * env(dur, 0.05, 0.6) * 0.7
    return reverb(split + cracks + fall + groan, 0.4, 0.38, 1623 + v, 1600)


def warden_stomp(v):  # a root wave: a heavy footfall and the earth cracking
    dur = 1.0
    boom = thud(0.6, 1630 + v, 110, 6, 0.5)
    earth = crackle(dur, 1631 + v, 700, 900, 600, decay(dur, 5, 0.05)) * decay(dur, 5, 0.05)
    roots = wood_crack(dur, 1633 + v, 0.08, 1.0) * 0.5
    return reverb(place(dur, boom, 0.0, 1.3) + earth * 0.5 + roots, 0.8, 0.32, 1632 + v, 1500)


def warden_roar(v):  # a deep bellow with the whole body creaking
    dur = 1.6
    f0 = curve([(0, 60), (0.25, 85 * jitter(v)), (0.8, 75), (1, 50)], dur)
    roar = bellow(dur, f0, 1640 + v, curve([(0, 350), (0.3, 650), (1, 400)], dur)) * env(dur, 0.08, 0.6)
    if v == 1:  # played at pitch ~0.62: the bellow swells to its peak at ~0.4 s in the file (~0.65 s heard)
        roar = roar * curve([(0, 0.35), (0.25, 1.0), (0.5, 0.55), (1, 0.3)], dur)
    wood = bark_creak(dur, 1641 + v, 45) * env(dur, 0.2, 0.5) * 0.4
    return reverb(roar + wood, 0.9, 0.38, 1642 + v, 2000)


def warden_pulse(v):  # the green heart beats: two heavy, muffled thumps and a flow of sap
    dur = 1.0
    beat = lambda k: thud(0.25, 1650 + v + k, 80, 14, 0.15)  # noqa: E731
    sap = gurgle(dur, 1652 + v, 6, 150, 400) * env(dur, 0.1, 0.5) * 0.3
    return reverb(place(dur, beat(0), 0.0, 1.2) + place(dur, beat(1), 0.28, 0.9) + sap, 0.7, 0.32, 1651 + v)


# ---------------------------------------------------------------- witch boss
def cackle_syllable(dur, f0, seed, f1=750.0):
    """One 'heh' of a cackle: an aspirated onset, a short rough nasal vowel."""
    pitch = curve([(0, f0 * 1.08), (1, f0 * 0.9)], dur)
    vowel = voice(pitch, [(f1, 300, 1.0), (1900, 450, 0.6), (2800, 700, 0.3)], seed, breath=0.5, fry=0.2,
                  jitter=0.08) * env(dur, 0.008, dur * 0.6)
    h = shaped(dur, [(1800, 900, 1.0), (3000, 1200, 0.5)], seed + 1) * decay(dur, 45, 0.002) * 0.6
    return vowel + h


def witch_cackle(v):
    dur = 1.0
    out = np.zeros(n_samples(dur))
    for i in range(5):
        f0 = (420 - 25 * i) * jitter(v)
        out += place(dur, cackle_syllable(0.12, f0, 1700 + 10 * v + i, 780 - 30 * i), 0.05 + i * 0.15, 1.0 - 0.1 * i)
    return reverb(out, 0.4, 0.25, 1706 + v)


def witch_cast(v):  # a bubbling brew and a hissed incantation
    dur = 1.0
    brew = gurgle(dur, 1710 + v, 16, 300, 900) * env(dur, 0.05, 0.3) * 0.6
    words = whisper(dur, 1711 + v, ((700, 1800), (400, 2300), (750, 1200), (300, 2000)), 4.5, 3200) * env(dur, 0.1, 0.3)
    fizz = sparkle(dur, 1712 + v, 600, 5000) * 0.25
    return reverb(brew + words * 0.5 + fizz, 0.4, 0.28, 1713 + v)


def gulp(seed, size=1.0):
    """One wet swallow in a throat: a low, short squelch closing with a soft knock (no tone)."""
    dur = 0.13 * size
    throat = lowpass(squelch(dur, seed, 520 / size, 160 / size, 0.6, 0.2), 1600)
    knock = thud(dur, seed + 1, 150 / size, 24, 0.1) * 0.5
    return throat + knock


def witch_drink(v):  # she gulps the brew down: three wet swallows, the flask glugging and bubbling
    dur = 0.7
    g = rng(1745 + v)
    swallows = sum(place(dur, gulp(1740 + 10 * v + k, jitter(v + k, 0.1)), at, gain)
                   for k, (at, gain) in enumerate(((0.01, 1.0), (0.2 + 0.02 * v, 0.85), (0.4, 0.75))))
    glug = lowpass(gurgle(dur, 1746 + v, 12, 250, 700), 1400) * curve([(0, 0.2), (0.5, 0.6), (1, 0)], dur) * 0.35
    pops = bubbles(dur, list(np.sort(g.uniform(0.08, 0.6, 7))), 1747 + v, 450, 1100) * 0.3
    sigh = place(dur, breath(0.16, 1748 + v, 800, 600), 0.52, 0.18)
    return reverb(swallows + glug + pops + sigh, 0.12, 0.15, 1749 + v, 4000)


def witch_hurt(v):  # a short, rough 'ugh'
    dur = 0.35
    f0 = curve([(0, 380 * jitter(v)), (0.3, 470), (1, 330)], dur)
    return voice(f0, [(800, 300, 1.0), (1700, 450, 0.6), (2700, 700, 0.3)], 1720 + v, breath=0.55, fry=0.25,
                 jitter=0.09) * env(dur, 0.01, 0.18)


def witch_death(v):  # a long, falling, breaking wail
    dur = 1.1
    f0 = curve([(0, 420), (0.3, 450 * jitter(v)), (1, 180)], dur)
    voc = voice(f0, [(curve([(0, 900), (1, 550)], dur), 320, 1.0), (1800, 500, 0.5), (2800, 800, 0.2)], 1730 + v,
                breath=0.58, fry=0.35, jitter=0.1, rough=0.3) * env(dur, 0.02, 0.6)
    return reverb(voc, 0.5, 0.25, 1731 + v)


# ---------------------------------------------------------------- slime bosses (gel, crown, stars)
def gel_squelch(dur, seed, f_start=700.0, f_end=250.0, wet=1.0):
    """A wet gel squelch (umr_sfx.squelch) - the base of every slime sound."""
    return squelch(dur, seed, f_start, f_end, wet)


def suck(dur, seed, lo=250.0, hi=900.0):
    """Gel or air sucked in: a band rising while it swells (a reversed squelch)."""
    return moving_band(dur, curve([(0, lo), (1, hi)], dur), (lo + hi) * 0.3, seed) * curve([(0, 0), (0.85, 1), (1, 0)], dur)


def king_warp(v):  # the gel folds into itself and pops out elsewhere
    dur = 0.9
    fold = gel_squelch(0.45, 1800 + v, 700, 200)
    out = place(dur, fold, 0.0) + place(dur, suck(0.4, 1803 + v, 200, 800), 0.45, 0.8)
    return reverb(out, 0.45, 0.28, 1806 + v, 2500)


def king_shockwave(v):  # a royal slam sends a wave of force through the ground
    dur = 1.3
    boom = thud(0.7, 1810 + v, 110, 5, 0.5)
    wave = moving_band(dur, curve([(0, 900), (1, 250)], dur), 500, 1811 + v) * decay(dur, 3.5, 0.02)
    rubble = crackle(dur, 1814 + v, 500, 1100, 700, decay(dur, 4, 0.05)) * decay(dur, 4, 0.05)
    return reverb(place(dur, boom, 0.0, 1.3) + wave * 0.5 + rubble * 0.35 + place(dur, gel_squelch(0.5, 1812 + v), 0.0, 0.6),
                  0.8, 0.38, 1813 + v, 2000)


def gel_bellow(dur, f0, seed, formant):
    """A huge gel throat: a deep, rough bellow drowned in wet bubbling."""
    roar = bellow(dur, f0, seed, formant)
    wet = gurgle(dur, seed + 1, 18, 150, 500) * 0.4
    return roar + wet


def king_roar(v):  # a huge gel throat bellows
    dur = 1.4
    f0 = curve([(0, 55 * jitter(v)), (0.3, 75), (1, 45)], dur)
    return reverb(gel_bellow(dur, f0, 1820 + v, curve([(0, 300), (0.4, 520), (1, 300)], dur)) * env(dur, 0.06, 0.5),
                  0.9, 0.38, 1822 + v, 2000)


def king_summon(v):  # the gel boils as small slimes bud off with wet plops
    dur = 1.8
    boil = gurgle(dur, 1830 + v, 22, 200, 700) * env(dur, 0.3, 0.6) * 0.7
    buds = sum(place(dur, gel_squelch(0.25, 1834 + v + k, 900, 400, 0.8), at, 0.7)
               for k, at in enumerate((0.5, 0.85, 1.2 + 0.03 * v)))
    return reverb(boil + buds, 0.9, 0.4, 1835 + v, 3000)


def king_hum(v):  # the crown gathers power: the gel quivers and rumbles, energy crackles
    dur = 1.4
    rumble = deep_rumble(dur, 1840 + v) * env(dur, 0.3, 0.6)
    quiver = creak(dur, 1842 + v, 28, [(300, 250, 1.0), (800, 500, 0.4)]) * 0.35  # the gel trembling
    energy = crackle(dur, 1843 + v, 500, 3500, 1800, env(dur, 0.4, 0.5)) * env(dur, 0.4, 0.5) * 0.25
    return reverb(rumble + quiver * env(dur, 0.3, 0.6) + energy, 0.8, 0.38, 1844 + v, 4000)


def deep_rumble(dur, seed, base=90.0):
    c = base * (1 + 0.3 * np.clip(smooth_noise(dur, seed + 1, 2.0), -2, 2))
    return moving_band(dur, c, c * 1.2, seed)


def king_crown_crack(v):  # a gem of the crown cracks like hard ice
    dur = 0.9
    crack = ice_crunch(dur, 1850 + v, 0.0, 0.9)
    knock = place(dur, tick(1400 * jitter(v), 800, 1852 + v, 0.04, 200), 0.0, 0.8)
    return reverb(crack + knock, 0.5, 0.3, 1851 + v, 6000)


def king_slam(v):  # the king lands with a heavy splat
    dur = 0.8
    return reverb(place(dur, thud(0.4, 1860 + v, 120, 9, 0.4), 0.0, 1.3) + gel_squelch(dur, 1861 + v, 600, 180) * 0.8,
                  0.5, 0.28, 1862 + v, 2000)


def king_burst(v):  # an overfilled gel sac bursts
    dur = 0.9
    burst = splash(dur, 1870 + v, 1.6) * decay(dur, 7, 0.002)
    return reverb(burst + gel_squelch(dur, 1871 + v, 800, 180), 0.6, 0.32, 1872 + v, 2500)


def king_block(v):  # attacks sink into dense royal gel
    dur = 0.4
    return thud(dur, 1880 + v, 200 * jitter(v), 14, 0.3) + gel_squelch(dur, 1881 + v, 700, 300) * 0.5


def king_death(v):  # the king collapses in a wet splash, the crown clatters down
    dur = 0.85
    collapse = gel_squelch(0.7, 1890 + v, 600, 120)
    spill = splash(0.55, 1892 + v, 2.0) * 0.5
    crown = rattle(dur, 1893 + v, 5, 0.38, 0.25, 1700, 260) * 0.6
    return reverb(place(dur, collapse, 0.0, 1.2) + place(dur, spill, 0.03) + crown, 0.3, 0.38, 1891 + v, 2500)


def celestial_chime(v):  # a swirl of star dust: a rising airy shimmer of fizz
    dur = 1.0
    air = moving_band(dur, curve([(0, 2000), (0.5, 5500 * jitter(v)), (1, 4000)], dur), 1800, 1900 + v) * env(dur, 0.2, 0.5)
    return reverb(air * 0.4 + sparkle(dur, 1901 + v, 900, 6500) * 0.7, 0.6, 0.38, 1902 + v, 7000)


def celestial_starfall(v):  # a falling star rushes down and strikes in a burst of sparks
    dur = 1.3
    fall = moving_band(0.8, curve([(0, 5000 * jitter(v)), (1, 900)], 0.8), 1500, 1910 + v) * curve([(0, 0), (0.8, 1), (1, 0.2)], 0.8)
    hit = thud(0.5, 1911 + v, 180, 8, 0.6)
    sparks = sparkle(0.5, 1913 + v, 1500, 5500)
    return reverb(mix(place(dur, fall, 0.0, 0.5), place(dur, hit, 0.8, 1.2), place(dur, sparks, 0.8, 0.6)),
                  0.6, 0.36, 1912 + v, 5000)


def celestial_radiance(v):  # the slime flares: a warm airy swell full of star dust
    dur = 1.4
    swell = moving_band(dur, curve([(0, 500), (0.6, 2500), (1, 1200)], dur), 1200, 1920 + v) * env(dur, 0.5, 0.6)
    return reverb(swell * 0.5 + sparkle(dur, 1921 + v, 700, 6000) * 0.5 + deep_rumble(dur, 1922 + v, 120) * env(dur, 0.4, 0.6) * 0.3,
                  0.8, 0.42, 1923 + v, 6000)


def ender_slime_warp(v):  # gel blinks through space: squelch, then a sucking rush
    dur = 0.7
    return reverb(mix(gel_squelch(0.35, 1930 + v, 700, 260), place(dur, suck(0.3, 1932 + v, 200, 1500), 0.3, 0.7)),
                  0.6, 0.42, 1931 + v, 3000)


# ---------------------------------------------------------------- summons (root spirit, witch hound, decoy)
def leaves(dur, seed, density=900.0):
    """Leaves and twigs rustling."""
    return norm(crackle(dur, seed, density, 4200, 2200) * 0.6 + swish(dur, seed + 1, 3000, 0.5))


def spirit_ambient(v):  # a whispering little creak of living wood and a rustle of leaves
    dur = 0.9
    wood = creak(dur, 1950 + v, 90 * jitter(v), [(700, 400, 1.0), (1800, 900, 0.5)]) * env(dur, 0.1, 0.3) * 0.7
    words = whisper(dur, 1951 + v, ((500, 2400), (700, 1500)), 4.3, 3600) * env(dur, 0.2, 0.4) * 0.25
    rustle = leaves(dur, 1953 + v, 500) * env(dur, 0.2, 0.4) * 0.2
    return reverb(wood + words + rustle, 0.4, 0.3, 1952 + v, 4000)


def spirit_hurt(v):  # a twig snaps, leaves shiver
    dur = 0.3
    return wood_crack(dur, 1960 + v, 0.0, 0.5) + leaves(dur, 1961 + v) * decay(dur, 14) * 0.4


def spirit_death(v):  # it crumbles into leaves
    dur = 0.9
    crumble = moving_band(dur, 1100, 700, 1970 + v) * curve([(0, 1), (1, 0)], dur)
    rustle = leaves(dur, 1971 + v, 1400) * env(dur, 0.05, 0.6) * 0.5
    snaps = sum(wood_crack(dur, 1972 + v + k, at, 0.4) for k, at in enumerate((0.05, 0.2, 0.35)))
    return reverb(crumble * 0.6 + rustle + snaps * 0.6, 0.4, 0.28, 1973 + v, 4000)


def spirit_charge(v):  # rushing through the air with a creak and a rustle
    dur = 0.6
    rush = whoosh(dur, 1980 + v, 500, 1500, 0.6)
    wood = creak(dur, 1981 + v, 140, [(800, 450, 1.0), (2000, 1000, 0.4)]) * 0.4
    return reverb(rush * 0.7 + wood + leaves(dur, 1983 + v, 600) * 0.2, 0.35, 0.28, 1982 + v, 4000)


def hound_ambient(v):  # a low growl through bared teeth (wolf)
    dur = 1.0
    growl = voice(np.full(n_samples(dur), 85.0 * jitter(v)), [(500, 280, 1.0), (1100, 450, 0.45), (2300, 800, 0.15)],
                  1990 + v, breath=0.55, fry=0.35, rough=0.75, jitter=0.1, tilt=-4)
    return growl * env(dur, 0.12, 0.3)


def hound_hurt(v):  # a sharp yelp
    dur = 0.3
    f0 = curve([(0, 700 * jitter(v)), (0.2, 900), (1, 450)], dur)
    return voice(f0, [(1500, 500, 1.0), (2800, 800, 0.4)], 2000 + v, breath=0.55, jitter=0.09) * env(dur, 0.005, 0.15)


def hound_death(v):  # a falling whine that breaks into breath
    dur = 0.9
    f0 = curve([(0, 650), (0.3, 700 * jitter(v)), (1, 260)], dur)
    voc = voice(f0, [(curve([(0, 1400), (1, 700)], dur), 500, 1.0), (2600, 800, 0.35)], 2010 + v, breath=0.6,
                jitter=0.09, fry=0.2) * env(dur, 0.02, 0.6)
    return reverb(voc, 0.35, 0.18, 2011 + v)


def decoy_ambient(v):  # a soft rabbit squeak that fizzes like an illusion
    dur = 0.5
    sq = squeak(0.12, 2400 * jitter(v), 2600, 2000, 2020 + v, breath=0.6)
    return reverb(mix(place(dur, sq, 0.0, 0.8), sparkle(dur, 2021 + v, 500, 5500) * 0.3), 0.4, 0.35, 2022 + v, 6000)


def decoy_death(v):  # the illusion pops into a puff of glitter
    dur = 0.6
    pop = place(dur, mix(tick(900 * jitter(v), 600, 2030 + v, 0.04, 150), thud(0.08, 2031 + v, 400, 40, 0.2) * 0.6), 0.0)
    puff = moving_band(dur, curve([(0, 600), (0.3, 2500), (1, 1500)], dur), 900, 2032 + v) * decay(dur, 9, 0.005)
    return mix(pop, puff * 0.5 + sparkle(dur, 2033 + v, 900, 6000) * 0.4)


# ---------------------------------------------------------------- slime voices (replace the vanilla slime sounds)
# King: heavy and royal. Blue: light and watery. Ender: smeared through space. Celestial: gel with star dust.
def king_hurt(v):  # dense royal gel shudders with a deep grunt
    dur = 0.6
    grunt = bellow(dur, curve([(0, 78 * jitter(v)), (0.3, 92), (1, 58)], dur), 3000 + v, 260) * env(dur, 0.01, 0.3)
    return reverb(grunt + gel_squelch(dur, 3001 + v, 650, 200) * 0.7, 0.5, 0.28, 3002 + v, 2200)


def king_squish(v):  # the heavy body settles with a thick squelch
    dur = 0.55
    return reverb(place(dur, thud(0.3, 3010 + v, 110 * jitter(v), 12, 0.2), 0.0, 0.8) + gel_squelch(dur, 3011 + v, 600 * jitter(v), 180),
                  0.45, 0.28, 3012 + v, 2200)


def king_jump(v):  # a short whoosh as the gel stretches up and peels off (~0.45 s heard at pitch 0.8)
    dur = 0.3
    air = whoosh(dur, 3023 + v, 250, 900 * jitter(v), 0.55)
    stretch = suck(0.26, 3020 + v, 180, 650 * jitter(v))
    peel = gel_squelch(0.12, 3021 + v, 900, 500, 0.5) * 0.4
    return reverb(air * 0.8 + place(dur, stretch, 0.0, 0.7) + place(dur, peel, 0.17), 0.12, 0.2, 3022 + v, 2200)


def king_attack(v):  # a heavy slap of royal gel
    dur = 0.5
    slap = splash(dur, 3030 + v, 1.5) * decay(dur, 18, 0.002)
    thunk = thud(0.3, 3031 + v, 160 * jitter(v), 12, 0.3)
    return reverb(slap * 0.6 + place(dur, thunk, 0.0) + gel_squelch(dur, 3032 + v, 700, 260) * 0.5, 0.4, 0.24, 3033 + v, 2500)


def king_absorb(v):  # a small slime is gulped down into the king
    dur = 0.8
    pull = suck(dur, 3041 + v, 250, 700) * curve([(0, 1), (0.45, 1), (0.5, 0), (1, 0)], dur) * 0.5
    gulp = voice(curve([(0, 140 * jitter(v)), (1, 60)], 0.3), [(curve([(0, 420), (1, 160)], 0.3), 250, 1.0)], 3040 + v,
                 breath=0.6, fry=0.5) * env(0.3, 0.02, 0.2)
    return reverb(pull + place(dur, gulp, 0.32) + place(dur, gel_squelch(0.4, 3042 + v, 500, 150), 0.4, 0.6),
                  0.5, 0.28, 3043 + v, 2200)


def king_herald(v):  # far away the king bellows and the ground trembles: the king is coming
    dur = 2.2
    f0 = curve([(0, 48 * jitter(v)), (0.4, 62), (1, 40)], dur)
    far = lowpass(bellow(dur, f0, 3050 + v, 280), 1200) * env(dur, 0.3, 0.9)
    tremble = deep_rumble(dur, 3052 + v, 70) * env(dur, 0.6, 0.9) * 0.6
    splats = sum(place(dur, lowpass(thud(0.4, 3053 + v + k, 120, 8, 0.3), 600), at, 0.5) for k, at in enumerate((0.9, 1.5)))
    return reverb(far + tremble + splats, 1.2, 0.5, 3051 + v, 1800)


def blue_hurt(v):  # a light, watery squish
    dur = 0.3
    return reverb(gel_squelch(dur, 3100 + v, 1100 * jitter(v), 500, 1.2) + splash(dur, 3102 + v, 0.8) * decay(dur, 25) * 0.25,
                  0.3, 0.22, 3101 + v, 5000)


def blue_death(v):  # the gel runs out like spilled water
    dur = 0.9
    spill = moving_band(dur, curve([(0, 1400), (1, 700)], dur), 900, 3110 + v) * curve([(0, 0), (0.1, 1), (1, 0)], dur)
    drips = ticks(dur, [0.25, 0.42, 0.55 + 0.03 * v, 0.7], 2400, 1200, 3111 + v, 260) * 0.5
    pops = bubbles(dur, [0.3, 0.5, 0.62], 3114 + v, 500, 1200) * 0.5
    return reverb(spill * 0.5 + drips + pops + place(dur, gel_squelch(0.4, 3112 + v, 1000, 400), 0.0, 0.6), 0.45, 0.28, 3113 + v, 5000)


def blue_squish(v):  # a light wet plop
    return reverb(gel_squelch(0.25, 3120 + v, 1000 * jitter(v), 450, 1.0), 0.25, 0.2, 3121 + v, 5000)


def blue_jump(v):  # a springy wet pull as it leaves the ground
    dur = 0.3
    return reverb(place(dur, suck(0.16, 3130 + v, 400, 1200 * jitter(v)), 0.0) + place(dur, gel_squelch(0.15, 3131 + v, 1200, 700, 0.5), 0.12, 0.5),
                  0.25, 0.2, 3132 + v, 5000)


def blue_attack(v):  # a splashy slap
    dur = 0.35
    slap = splash(dur, 3140 + v, 0.9) * decay(dur, 22, 0.002)
    return reverb(slap + gel_squelch(dur, 3141 + v, 1000, 450) * 0.5, 0.25, 0.2, 3142 + v, 5000)


def blue_spit(v):  # a gel spike is flicked out
    dur = 0.3
    flick = whoosh(0.12, 3150 + v, 1200 * jitter(v), 3500, 0.3)
    return reverb(place(dur, flick, 0.0) + place(dur, gel_squelch(0.2, 3151 + v, 1300, 700, 0.5), 0.0, 0.5),
                  0.25, 0.2, 3152 + v, 5000)


def ender_voice(dur, seed, f_start, f_end):
    """Gel smeared through space: two squelches drifting apart, with a hollow sucking rush."""
    a = gel_squelch(dur, seed, f_start, f_end)
    b = gel_squelch(dur, seed + 3, f_start * 1.12, f_end * 0.88)
    rush = suck(dur, seed + 5, 150, 900) * 0.4
    return a + b * 0.6 + rush[::-1].copy()


def ender_hurt(v):
    return reverb(ender_voice(0.4, 3200 + v, 800 * jitter(v), 300), 0.45, 0.38, 3201 + v, 3000)


def ender_death(v):
    dur = 1.1
    blink = suck(0.5, 3212 + v, 300, 1800)
    return reverb(ender_voice(dur, 3210 + v, 700 * jitter(v), 150) + place(dur, blink, 0.5, 0.5), 0.7, 0.45, 3211 + v, 3000)


def ender_squish(v):
    return reverb(ender_voice(0.3, 3220 + v, 650 * jitter(v), 250), 0.35, 0.32, 3221 + v, 3000)


def ender_jump(v):
    dur = 0.3
    return reverb(suck(dur, 3230 + v, 250, 900 * jitter(v)) + gel_squelch(dur, 3232 + v, 900, 400, 0.5) * 0.4,
                  0.35, 0.32, 3231 + v, 3000)


def ender_attack(v):
    dur = 0.4
    slap = splash(dur, 3240 + v, 1.2) * decay(dur, 18, 0.002)
    return reverb(slap * 0.5 + ender_voice(dur, 3241 + v, 750 * jitter(v), 320), 0.4, 0.32, 3242 + v, 3000)


def celestial_voice(dur, seed, f_start, f_end, dust=0.5):
    """Starry gel: a soft squelch with a breath of star-dust fizz."""
    return gel_squelch(dur, seed, f_start, f_end) * 0.8 + sparkle(dur, seed + 5, 900, 6000) * dust


def celestial_hurt(v):
    return reverb(celestial_voice(0.4, 3300 + v, 900 * jitter(v), 350), 0.45, 0.32, 3301 + v, 6000)


def celestial_death(v):
    dur = 0.8
    fade = moving_band(dur, curve([(0, 5000), (1, 1500)], dur), 1600, 3310 + v) * curve([(0, 0), (0.2, 1), (1, 0)], dur)
    return reverb(gel_squelch(dur, 3311 + v, 700, 150) * 0.8 + fade * 0.3 + sparkle(dur, 3313 + v, 700, 5500) * 0.5,
                  0.3, 0.4, 3312 + v, 6000)


def celestial_squish(v):
    return reverb(celestial_voice(0.3, 3320 + v, 800 * jitter(v), 300, 0.4), 0.3, 0.28, 3321 + v, 6000)


def celestial_jump(v):
    dur = 0.33
    return reverb(suck(dur, 3330 + v, 300, 1000 * jitter(v)) + sparkle(dur, 3332 + v, 900, 6000) * 0.4, 0.14, 0.25, 3331 + v, 6000)


def celestial_attack(v):
    dur = 0.4
    slap = splash(dur, 3340 + v, 1.1) * decay(dur, 20, 0.002)
    return reverb(slap * 0.5 + celestial_voice(dur, 3341 + v, 850 * jitter(v), 380), 0.4, 0.28, 3342 + v, 6000)


# ---------------------------------------------------------------- allay, octopus, witch boss, water shot, reworked mobs
def allay_hurt(v):  # a startled, breaking squeak and a jolt of the wings
    dur = 0.5
    yelp = allay_chirp(0.2, 1400 * jitter(v, 0.05), 1700, 1100, 3400 + v, 0.6)
    jolt = flutter(dur, 3402 + v, 26, 3200) * decay(dur, 8) * 0.3
    return reverb(place(dur, yelp, 0.0) + jolt, 0.35, 0.28, 3401 + v, 7000)


def allay_death(v):  # the little voice fades out chirp by chirp, the wings go still
    dur = 1.4
    out = np.zeros(n_samples(dur))
    for i, (a, b, c) in enumerate(((1300, 1400, 1100), (1150, 1250, 950), (1000, 1050 * jitter(v, 0.04), 800), (850, 900, 600))):
        out += place(dur, allay_chirp(0.16, a, b, c, 3410 + v + i, 0.7), 0.02 + i * 0.18, 0.9 - 0.18 * i)
    wings = flutter(dur, 3415 + v, 18, 3000) * curve([(0, 0.25), (1, 0)], dur)
    return reverb(out + wings * 0.6, 0.5, 0.3, 3416 + v, 7000)


def octopus_hurt(v):  # a squeezed, startled body: sucker pops and a pressure groan
    dur = 0.4
    groan = wet_groan(dur, 120 * jitter(v), 80, 3500 + v, 340) * env(dur, 0.01, 0.2)
    pops = sucker_pops(dur, [0.03, 0.09 + 0.01 * v, 0.16], 3501 + v)
    return reverb(underwater(groan + pops * 0.9, 3502 + v), 0.35, 0.28, 3503 + v, 1000)


def octopus_death(v):  # the arms go slack, the last bubbles rise (variant 1 a little shorter)
    dur = 1.0 if v == 1 else 1.1
    sigh = wet_groan(dur, 100 * jitter(v), 45, 3510 + v, 300) * env(dur, 0.03, 0.6 if v == 1 else 0.7)
    pops = bubbles(dur, list(np.linspace(0.3, 0.95, 7) * dur / 1.1 + 0.01 * v), 3511 + v, 300, 900) * 0.6
    return reverb(underwater(sigh + pops, 3512 + v), 0.4 if v == 1 else 0.6, 0.32, 3513 + v, 900)


def octopus_squirt(v):  # a short jet from the siphon
    dur = 0.45
    jet = moving_band(dur, curve([(0, 300 * jitter(v)), (0.2, 850), (1, 350)], dur), 380, 3520 + v) * env(dur, 0.005, 0.32)
    return underwater(jet, 3521 + v)


def witch_throw(v):  # a flask whirls through the air, the brew sloshing inside
    dur = 0.5
    swing = whoosh(dur, 3600 + v, 600, 1800 * jitter(v), 0.35)
    slosh = gurgle(dur, 3601 + v, 14, 300, 800) * 0.3
    return reverb(swing * 0.6 + lowpass(slosh, 1200), 0.3, 0.22, 3602 + v, 5000)


def witch_brew_break(v):  # the flask bursts (a dry, bright crunch, no ringing glass) and the brew fizzes
    dur = 0.9
    g = rng(3613 + v)
    crunch = crackle(0.2, 3613 + v, 3000, 5500, 2600, decay(0.2, 22, 0.0005)) * decay(0.2, 22, 0.0005)
    shards = ticks(dur, list(np.sort(g.uniform(0.0, 0.25, 6))), 5000, 2200, 3614 + v, 480) * 0.6
    wet = splash(dur, 3615 + v, 1.0) * decay(dur, 8) * 0.5
    fizz = shaped(dur, [(5200, 2500, 1.0)], 3610 + v) * decay(dur, 5, 0.03) * 0.35
    pops = bubbles(dur, list(np.linspace(0.1, 0.75, 9) + 0.01 * v), 3611 + v, 500, 1200) * 0.45
    return reverb(place(dur, crunch, 0.0) + shards + wet + fizz + pops, 0.4, 0.28, 3612 + v, 6000)


def witch_dodge(v):  # a puff of smoke and a quick little snicker
    dur = 0.7
    puff = moving_band(dur, curve([(0, 400), (0.2, 1200), (1, 600)], dur), 600, 3620 + v) * decay(dur, 9, 0.005)
    snicker = place(dur, cackle_syllable(0.09, 460 * jitter(v), 3621 + v), 0.25, 0.5) + place(dur, cackle_syllable(0.09, 430, 3623 + v), 0.37, 0.4)
    return reverb(puff + snicker + sparkle(dur, 3625 + v, 500, 5000) * 0.2, 0.35, 0.3, 3622 + v, 6000)


def water_shot_splash(v):  # a ball of water bursts on impact
    dur = 0.6
    return reverb(splash(dur, 3700 + v, 1.0 * jitter(v)), 0.3, 0.22, 3702 + v, 5000)


def axolotl_heal(v):  # soothing bubbles and a soft rising squeak
    dur = 0.8
    pops = bubbles(dur, list(np.linspace(0.05, 0.55, 8) + 0.01 * v), 3800 + v, 400, 1000)
    rise = squeak(0.2, 1500 * jitter(v), 1800, 2100, 3801 + v, breath=0.62, bright=1.4)
    return underwater(pops * 0.6 + place(dur, rise, 0.4), 3802 + v) * 0.6 + place(dur, rise, 0.4) * 0.4


def glow_squid_feed(v):  # a happy wet burble and a fizz of light
    dur = 1.0
    burble = gurgle(dur, 3900 + v, 18, 400, 1100) * env(dur, 0.05, 0.4) * 0.6
    swim = fit(squid_ambient(v), dur) * 0.4
    return underwater(burble, 3901 + v) * 0.6 + swim + glow_fizz(dur, 3902 + v, 700) * 0.25


def glow_squid_flash(v):  # a burst of light: a soft underwater whoomph and a bright effervescent fizz
    dur = 1.0
    whoomph = moving_band(dur, curve([(0, 200), (0.1, 900), (1, 300)], dur), 400, 3910 + v) * decay(dur, 8, 0.004)
    fizz = glow_fizz(dur, 3911 + v, 1400) * 0.5
    return reverb(underwater(whoomph, 3912 + v) + fizz, 0.5, 0.32, 3913 + v, 6000)


# ---------------------------------------------------------------- witch boss fight (01.12.2026): phases and new abilities
def witch_phase(v):  # phase change: a gathering hiss, then a frantic rising cackle over a cauldron boiling over
    dur = 2.2
    out = np.zeros(n_samples(dur))
    out += place(dur, breath(0.55, 4000 + v, 900, 800, inhale=True) * 0.7, 0.0)
    for i in range(9):
        f0 = (380 + 22 * i) * jitter(v + i)
        at = 0.55 + i * 0.13 - 0.004 * i * i
        out += place(dur, cackle_syllable(0.11, f0, 4010 + 10 * v + i, 760 + 20 * i), at, 1.0 - 0.05 * i)
    boil = gurgle(dur, 4002 + v, 26, 220, 700) * curve([(0, 0), (0.25, 0.2), (0.32, 1.0), (0.8, 0.5), (1, 0)], dur) * 0.55
    burst = place(dur, whoosh(0.7, 4003 + v, 300, 1500, 0.2), 0.5, 0.6)
    return reverb(out + boil + burst, 0.7, 0.32, 4004 + v, 5000)


def witch_barrage(v):  # telegraph of the volley: flasks sloshing in her fists, robes rustle, a hissed breath in
    dur = 0.9
    slosh = lowpass(gurgle(dur, 4020 + v, 18, 300, 900), 1500) * curve([(0, 0.2), (0.6, 1), (1, 0.2)], dur) * 0.6
    cloth = swish(dur, 4021 + v, 2600, 0.5) * 0.35
    hiss_in = place(dur, breath(0.5, 4022 + v, 2600, 1500, inhale=True), 0.35, 0.6)
    snicker = place(dur, cackle_syllable(0.08, 470 * jitter(v), 4023 + v), 0.12, 0.35)
    return reverb(slosh + cloth + hiss_in + snicker, 0.35, 0.25, 4024 + v, 5000)


def witch_cauldron(v):  # cauldron rain telegraph: a huge brew boiling up overhead, steam hissing
    dur = 1.6
    boil = gurgle(dur, 4030 + v, 30, 160, 520) * curve([(0, 0.1), (0.7, 1), (1, 0.6)], dur)
    deep = moving_band(dur, curve([(0, 120), (1, 220)], dur), 160, 4031 + v) * curve([(0, 0), (0.5, 0.8), (1, 0.4)], dur)
    steam = shaped(dur, [(4200, 2200, 1.0)], 4032 + v) * curve([(0, 0), (0.6, 0.15), (1, 0.45)], dur)
    return reverb(boil * 0.7 + deep * 0.5 + steam * 0.4, 0.6, 0.3, 4033 + v, 4000)


def witch_rain(v):  # the brews fall: an airy falling whoosh with sloshing flasks
    dur = 0.9
    fall = moving_band(dur, curve([(0, 2600), (0.7, 700), (1, 500)], dur), 900, 4040 + v) * curve([(0, 0), (0.25, 1), (1, 0)], dur)
    slosh = lowpass(gurgle(dur, 4041 + v, 20, 300, 900), 1400) * 0.35
    return reverb(fall * 0.7 + slosh, 0.4, 0.25, 4042 + v, 5000)


def witch_hex(v):  # the hex circle: a whispered chant, dry runes burning into the ground
    dur = 1.4
    chant = whisper(dur, 4050 + v, ((650, 1100), (380, 2100), (700, 1300), (320, 1900)), 5.0, 2400) * env(dur, 0.08, 0.35)
    burn = crackle(dur, 4051 + v, 500, 2600, 1400, curve([(0, 0.2), (0.7, 1), (1, 0.3)], dur)) \
        * curve([(0, 0.1), (0.8, 0.6), (1, 0)], dur)
    low = breath(dur, 4052 + v, 300, 200) * 0.4
    return reverb(chant * 0.8 + burn * 0.25 + low, 0.6, 0.32, 4053 + v, 3500)


def witch_polymorph(v):  # a nasal 'hm-hm' snicker and a swirl of fizzing sparkle
    dur = 0.8
    hm = place(dur, cackle_syllable(0.1, 360 * jitter(v), 4060 + v, 500), 0.05, 0.7) \
        + place(dur, cackle_syllable(0.1, 340 * jitter(v), 4061 + v, 480), 0.2, 0.6)
    swirl = moving_band(dur, curve([(0, 900), (0.5, 3200), (1, 1500)], dur), 1200, 4062 + v) * curve([(0, 0), (0.6, 1), (1, 0)], dur)
    fizz = sparkle(dur, 4063 + v, 900, 5500) * 0.3
    return reverb(hm + swirl * 0.4 + fizz, 0.4, 0.28, 4064 + v, 6000)


def witch_drain(v):  # life drain: a long rasping inhale through teeth, wet sucking pulls twice a second
    dur = 2.6
    inhale = breath(dur, 4070 + v, 1600, 1400, inhale=True) * 0.8
    rasp = shaped(dur, [(3200, 1800, 1.0)], 4071 + v) * (0.5 + 0.5 * np.clip(smooth_noise(dur, 4072 + v, 30.0), -1, 1.5)) * 0.25
    pulls = sum(place(dur, squelch(0.2, 4073 + v + k, 600, 220, 0.8), 0.45 + 0.5 * k, 0.7) for k in range(4))
    return reverb(inhale + rasp + pulls, 0.6, 0.3, 4074 + v, 3500)


def witch_roots(v):  # root prison telegraph: earth cracking open, wood creaking up from below
    dur = 1.2
    earth = crackle(dur, 4080 + v, 600, 900, 600, curve([(0, 0.2), (1, 1)], dur)) * curve([(0, 0.2), (0.9, 1), (1, 0.6)], dur)
    creaks = creak(dur, 4081 + v, curve([(0, 14), (1, 40)], dur), [(380, 200, 1.0), (900, 500, 0.5)]) \
        * curve([(0, 0), (0.4, 0.6), (1, 1)], dur)
    rumble = moving_band(dur, 110, 120, 4082 + v) * 0.5
    return reverb(earth * 0.4 + creaks * 0.6 + rumble, 0.5, 0.3, 4083 + v, 2500)


def witch_roots_snap(v):  # the thorns snap shut: a burst of wood cracks and a leafy rustle
    dur = 0.7
    cracks = wood_crack(dur, 4090 + v, 0.0, 1.3) + wood_crack(dur, 4091 + v, 0.06, 0.9) * 0.7
    rustle = swish(dur, 4092 + v, 1800, 0.15) * 0.4
    thump = place(dur, thud(0.4, 4093 + v, 140, 10, 0.4), 0.0, 0.8)
    return reverb(cracks + rustle + thump, 0.4, 0.28, 4094 + v, 3000)


def witch_mirror(v):  # mirror images: a smeared swirl of air and a doubled snicker
    dur = 1.0
    swirl = moving_band(dur, curve([(0, 500), (0.45, 2200), (1, 700)], dur), 900, 4100 + v) * curve([(0, 0), (0.5, 1), (1, 0)], dur)
    a = place(dur, cackle_syllable(0.1, 450 * jitter(v), 4101 + v), 0.48, 0.6)
    b = place(dur, cackle_syllable(0.1, 470 * jitter(v), 4102 + v), 0.52, 0.45)
    c = place(dur, cackle_syllable(0.1, 430 * jitter(v), 4103 + v), 0.66, 0.4)
    return reverb(swirl * 0.6 + a + b + c, 0.6, 0.35, 4104 + v, 5000)


def witch_ritual(v):  # the ritual of life: a low breathy chant, slow heartbeat thumps, a rising wind
    dur = 3.0
    chant = whisper(dur, 4110 + v, ((500, 900), (350, 1700), (600, 1100)), 2.2, 1800) * env(dur, 0.3, 0.6)
    beats = sum(place(dur, thud(0.35, 4111 + v + k, 120, 12, 0.3), at, 0.9)
                for k, at in enumerate((0.1, 0.38, 1.1, 1.38, 2.1, 2.38)))
    wind = moving_band(dur, curve([(0, 300), (1, 900)], dur), 500, 4112 + v) * curve([(0, 0), (1, 0.7)], dur)
    return reverb(chant * 0.7 + beats * 0.8 + wind * 0.45, 0.9, 0.35, 4113 + v, 3000)


def witch_nova(v):  # the life nova: a deep whoomph, a crackling burst of sap and a shriek of triumph
    dur = 1.4
    boom = thud(0.9, 4120 + v, 100, 5, 0.6)
    blast = moving_band(dur, curve([(0, 300), (0.08, 2400), (1, 400)], dur), 1600, 4121 + v) * decay(dur, 4, 0.004)
    sap = crackle(dur, 4122 + v, 900, 1500, 900, decay(dur, 5, 0.01)) * decay(dur, 5, 0.01) * 0.5
    shriek = place(dur, cackle_syllable(0.3, 520 * jitter(v), 4123 + v, 900), 0.12, 0.6)
    return reverb(place(dur, boom, 0.0, 1.2) + blast * 0.7 + sap + shriek, 0.9, 0.35, 4124 + v, 3000)


def witch_shriek(v):  # ritual broken / channel interrupted: a shrill, breaking shriek
    dur = 0.9
    f0 = curve([(0, 560 * jitter(v)), (0.2, 720), (1, 300)], dur)
    voc = voice(f0, [(curve([(0, 1100), (1, 700)], dur), 380, 1.0), (2300, 600, 0.6), (3300, 900, 0.3)], 4130 + v,
                breath=0.6, fry=0.3, jitter=0.12, rough=0.35) * env(dur, 0.01, 0.5)
    return reverb(voc, 0.5, 0.28, 4131 + v, 5000)


# ---------------------------------------------------------------- giant squid boss fight (GiantSquidEntity)
def giant_squid_roar(v):  # phase change: a huge wet throat bellows under water while the mantle swells
    dur = 1.5
    f0 = curve([(0, 58 * jitter(v)), (1, 38)], dur)
    groan = voice(f0, [(260, 320, 1.0), (620, 420, 0.4)], 6800 + v, breath=0.9, fry=0.7, rough=0.85, jitter=0.2,
                  wander=0.12, tilt=-6) * env(dur, 0.25, 0.45) * 0.7  # very rough and breathy: a roar, not a note
    swell = deep_water(dur, 6801 + v, 85) * curve([(0, 0.2), (0.75, 1.0), (1, 0.1)], dur)
    churn = lowpass(gurgle(dur, 6802 + v, 9, 110, 320, 0.6), 700) * curve([(0, 0), (0.5, 0.5), (1, 0.2)], dur)
    return reverb(underwater(groan + swell * 0.8 + churn * 0.5, 6803 + v), 0.9, 0.45, 6804 + v, 800)


def giant_squid_slam(v):  # the tentacles crash down: a deep body blow, a burst of water and sinking bubbles
    dur = 1.0
    blow = place(dur, thud(0.45, 6810 + v, 140, 8, 0.4), 0.0, 1.2)
    burst = splash(dur, 6811 + v, 2.8) * decay(dur, 5) * 0.8
    g = rng(6812 + v)
    pops = bubbles(dur, list(np.sort(g.uniform(0.1, 0.8, 10))), 6812 + v, 200, 600) * 0.5
    return reverb(underwater(blow + burst + pops, 6813 + v), 0.8, 0.4, 6814 + v, 800)


def giant_squid_vortex(v):  # a whirlpool winds up: deep water swirling round, a rushing churn that swells
    dur = 3.0
    swirl = deep_water(dur, 6820 + v, 110) * (0.6 + 0.4 * np.sin(2 * np.pi * 1.3 * timeline(dur)) ** 2)
    rush = whoosh(dur, 6821 + v, 180, 700, 0.5) * 0.7
    churn = gurgle(dur, 6822 + v, 12, 180, 520) * curve([(0, 0), (0.3, 0.6), (1, 0.2)], dur) * 0.5
    return reverb(underwater((swirl + rush + churn) * env(dur, 0.6, 0.8), 6823 + v), 1.0, 0.45, 6824 + v, 800)


def giant_squid_crush(v):  # the beak crunches: a hard wet crack and a squeeze
    dur = 0.6
    crack = crackle(0.18, 6830 + v, 2200, 1800, 1200) * decay(0.18, 20, 0.001)
    snap = thud(0.25, 6831 + v, 260, 16, 0.6)
    squeeze = squelch(0.35, 6832 + v, 600, 180, 1.0)
    return reverb(underwater(place(dur, crack, 0.0, 0.9) + place(dur, snap, 0.0, 1.0) + place(dur, squeeze, 0.06, 0.7), 6833 + v),
                  0.4, 0.3, 6834 + v, 1200)


def giant_squid_sweep(v):  # the whole arm crown lashes sideways through the water
    dur = 0.85
    lash = whoosh(dur, 6840 + v, 220, 1000 * jitter(v), 0.3)
    drag = moving_band(dur, curve([(0, 180), (0.3, 600), (1, 220)], dur), 260, 6841 + v) * env(dur, 0.04, 0.5) * 0.6
    pops = sucker_pops(dur, list(np.linspace(0.25, 0.55, 5) + 0.01 * v), 6842 + v) * 0.6
    return reverb(underwater(lash + drag + pops, 6843 + v), 0.6, 0.32, 6844 + v, 1000)


def giant_squid_abyss(v):  # ink pumped out in heavy jets, then a murky cloud that hangs and gurgles
    dur = 1.8
    jets = sum(place(dur, moving_band(0.5, curve([(0, 220), (0.3, 620), (1, 260)], 0.5), 300, 6850 + v + k)
                     * env(0.5, 0.01, 0.35), at, g) for k, (at, g) in enumerate(((0.0, 1.0), (0.42, 0.8))))
    murk = deep_water(dur, 6853 + v, 70) * curve([(0, 0), (0.3, 0.8), (1, 0)], dur)
    gulp = lowpass(gurgle(dur, 6854 + v, 6, 100, 280, 0.5), 600) * curve([(0, 0), (0.5, 0.6), (1, 0)], dur)
    return reverb(underwater(jets + murk * 0.8 + gulp * 0.5, 6855 + v), 1.0, 0.45, 6856 + v, 700)


def giant_squid_breach(v):  # a body rockets up through the water and bursts through the surface
    dur = 1.2
    rise = whoosh(0.6, 6860 + v, 200, 900, 0.8)
    burst = splash(0.7, 6861 + v, 3.0) * decay(0.7, 4)
    g = rng(6862 + v)
    pops = bubbles(dur, list(np.sort(g.uniform(0.0, 0.5, 8))), 6862 + v, 250, 800) * 0.4
    return reverb(underwater(place(dur, rise, 0.0) + pops, 6863 + v) + place(dur, burst, 0.45, 0.8), 0.6, 0.3, 6864 + v, 2500)


def giant_squid_flop(v):  # stranded: a heavy wet body slaps on the ground
    dur = 0.45
    slap = splash(dur, 6870 + v, 1.4) * decay(dur, 14, 0.002)
    body = thud(0.3, 6871 + v, 200, 14, 0.3)
    return reverb(slap * 0.7 + place(dur, body, 0.0, 0.9) + squelch(dur, 6872 + v, 500 * jitter(v), 200, 1.0) * 0.5, 0.3, 0.22, 6873 + v, 3000)


def giant_glow_squid_lure(v):  # the arm-tip lights pulse: a soft breathing swell with a bright fizz
    dur = 2.0
    breath_ = moving_band(dur, curve([(0, 300), (0.5, 700), (1, 350)], dur), 400, 6880 + v)
    pulse = 0.55 + 0.45 * np.sin(2 * np.pi * 1.6 * timeline(dur)) ** 2
    fizz = glow_fizz(dur, 6881 + v, 900) * pulse * 0.5
    return reverb(underwater(breath_ * pulse * env(dur, 0.4, 0.6), 6882 + v) + fizz, 0.8, 0.4, 6883 + v, 6000)


def giant_glow_squid_mine(v):  # a light orb bursts: a muffled whoomph and a bright crackle of fizz
    dur = 0.7
    whoomph = moving_band(dur, curve([(0, 180), (0.08, 800), (1, 250)], dur), 380, 6890 + v) * decay(dur, 9, 0.004)
    fizz = glow_fizz(dur, 6891 + v, 1800) * decay(dur, 5, 0.01) * 0.6
    return reverb(underwater(whoomph, 6892 + v) + fizz, 0.45, 0.32, 6893 + v, 6000)


# ---------------------------------------------------------------- registry: key -> (category, recipe, variants)
# ---------------------------------------------------------------- weapons (survival update, 08.12.2026)
# Every weapon has its own swing (Item#onEntitySwing, also on a miss) and its own hit (a real melee hit),
# built from the weapon's material: the slime blades squelch, the netherite blade sizzles with embers, the
# void blades suck the air in and tear, the celestial ones trail fine sparks, the living ones rustle and
# creak like wood, the balanced ones carry a low and a bright layer at once, and the scythes reap in a long
# arc (the Sith Scythe whispers). No ringing blade, no clang: air, gel, wood, sparks, breath.
def _blade_air(dur, seed, lo, hi, peak=0.45, edge=0.35):  # a blade cutting the air, with a hiss on the edge
    cut = whoosh(dur, seed, lo=lo, hi=hi, peak=peak)
    hiss_ = highpass(white(dur, seed + 1), 5000, 2) * curve([(0, 0), (peak, edge), (min(1, peak + 0.25), 0), (1, 0)], dur)
    return cut + hiss_


def _heavy_air(dur, seed, lo, hi, peak=0.5):  # an axe head pulled through the air: low and full
    return whoosh(dur, seed, lo=lo, hi=hi, peak=peak) + 0.45 * whoosh(dur, seed + 1, lo=lo * 0.5, hi=hi * 0.35, peak=peak + 0.05)


def _reap_air(dur, seed, lo, hi):  # a scythe's long, wide arc: the air swells, sweeps across and dies away
    c = curve([(0, lo), (0.35, hi * 0.6), (0.55, hi), (1, lo * 0.7)], dur)
    e = curve([(0, 0), (0.3, 0.45), (0.55, 1), (0.75, 0.35), (1, 0)], dur)
    return moving_band(dur, c, c * 0.7, seed) * e


def _slice(dur, seed, at, bright=5500.0, size=1.0):  # the cut through the target: a short, falling slash of noise
    d = 0.09 * size
    t = timeline(d)
    s = moving_band(d, bright * (0.3 + 0.7 * np.exp(-t * 40 / size)), bright * 0.5, seed) * decay(d, 30 / size, 0.001)
    return place(dur, s, at)


def _sparks(dur, seed, density, centre=6500.0, start=0.0, end=1.0):  # fine bright sparks (crackle, no tone)
    shape = curve([(0, 0), (start, 0), (min(1, start + 0.06), 1), (end, 0), (1, 0)], dur)
    return crackle(dur, seed, density, centre=centre, width=centre * 0.38) * shape


def _flare(dur, seed, lo, hi):  # a soft airy flare of light right on impact: body under the sparks, no tone
    return breath(dur, seed, hi, lo) * curve([(0, 0), (0.03, 1), (0.35, 0.35), (1, 0)], dur)


def _void_suck(dur, seed, lo=110.0, hi=700.0, until=0.6):  # air sucked in towards a point, then gone
    c = curve([(0, lo), (until, hi), (1, lo)], dur)
    e = curve([(0, 0), (until, 1), (min(1, until + 0.08), 0), (1, 0)], dur)
    return moving_band(dur, c, c * 0.9, seed) * e


def _rustle(dur, seed, start=0.1, peak=0.4, cutoff=2800):  # leaves or grass brushed through
    return swish(dur, seed, cutoff=cutoff, peak=peak) * curve([(0, 0), (start, 0.3), (1, 1)], dur)


def _drips(dur, seed, times, lo=300.0, hi=800.0):
    return bubbles(dur, list(times), seed, lo, hi, (0.3, 0.6))


def _sizzle(dur, seed, at=0.0):  # steam off hot gel: a short hiss with fine crackle
    d = dur - at
    hs = highpass(white(d, seed), 3500, 2) * decay(d, 7.0, 0.004)
    cr = crackle(d, seed + 1, 220, centre=4200, width=1800) * decay(d, 6.0, 0.003)
    return place(dur, norm(hs + 0.6 * cr), at)


# blades
def weapon_schleimkern_schwert_swing(v):  # a light, quick cut that flicks a few wet drops off the gel blade
    dur = 0.34
    air = _blade_air(dur, 1000 + v, 520 * jitter(v), 2300 * jitter(v), 0.42)
    flick = place(dur, squelch(0.12, 1003 + v, 1100, 500, wet=0.4, sticky=0.2), 0.16, 0.25)
    return air + flick + 0.5 * _drips(dur, 1005 + v, (0.22, 0.27))


def weapon_schleimkern_schwert_hit(v):  # a springy wet slap
    return squelch(0.4, 1010 + v, f_start=950 * jitter(v), f_end=320, wet=1.0, sticky=0.3)


def weapon_netherite_slime_core_sword_swing(v):  # a darker, weightier cut trailing a few glowing embers
    dur = 0.4
    air = _blade_air(dur, 1020 + v, 380 * jitter(v), 1700 * jitter(v), 0.45, edge=0.25)
    embers = crackle(dur, 1023 + v, 70, centre=2600, width=1200) * curve([(0, 0), (0.45, 0), (0.55, 0.5), (1, 0)], dur)
    return air + 0.6 * embers


def weapon_netherite_slime_core_sword_hit(v):  # a dense, dull blow into hot gel that hisses off as steam
    dur = 0.55
    knock = place(dur, thud(0.22, 1030 + v, 240 * jitter(v), 20, 0.5), 0.0)
    slap = place(dur, squelch(0.25, 1032 + v, 700, 260, wet=0.5, sticky=0.5), 0.0, 0.6)
    return knock + slap + 0.45 * _sizzle(dur, 1034 + v, 0.04)


def weapon_void_slime_core_sword_swing(v):  # the fallen blade pulls the air in behind its edge
    dur = 0.4
    air = _blade_air(dur, 1040 + v, 450 * jitter(v), 1900 * jitter(v), 0.5, edge=0.2)
    return air + 0.6 * _void_suck(dur, 1042 + v, 120, 600 * jitter(v), 0.5)


def weapon_void_slime_core_sword_hit(v):  # a small tear in the void: a sucked-in rush and a hollow knock
    dur = 0.5
    rush = _void_suck(dur, 1050 + v, 140, 1000 * jitter(v), 0.2)
    knock = place(dur, thud(0.22, 1052 + v, 150, 16, 0.4), 0.16, 0.8)
    return reverb(rush + knock, 0.3, 0.25, 1054 + v, 2500)


def weapon_true_void_sword_swing(v):  # a deep, long draw of air into the blade, then a hollow puff
    dur = 0.55
    suck = _void_suck(dur, 1060 + v, 90, 520 * jitter(v), 0.62)
    puff = place(dur, void_air(0.2, 1062 + v, 70, 260) * decay(0.2, 14, 0.004), 0.34, 0.7)
    edge = highpass(white(dur, 1064 + v), 4500, 2) * curve([(0, 0), (0.5, 0.2), (0.65, 0), (1, 0)], dur)
    return reverb(suck + puff + edge, 0.4, 0.25, 1066 + v, 2200)


def weapon_true_void_sword_hit(v):  # space rips: a crackling tear over a deep rush and a heavy, hollow knock
    dur = 0.75
    rip = crackle(dur, 1070 + v, 400, centre=1800, width=1100) * curve([(0, 0), (0.02, 1), (0.25, 0.2), (1, 0)], dur)
    rush = void_air(dur, 1072 + v, 80, 450 * jitter(v)) * curve([(0, 1), (0.3, 0.8), (1, 0)], dur)
    knock = place(dur, thud(0.3, 1074 + v, 120, 12, 0.3), 0.05, 1.0)
    return reverb(0.5 * rip + 0.7 * rush + knock, 0.5, 0.3, 1076 + v, 1800)


def weapon_celestial_slime_core_sword_swing(v):  # a bright, airy cut that leaves a short trail of starlight
    dur = 0.38
    air = _blade_air(dur, 1080 + v, 700 * jitter(v), 3000 * jitter(v), 0.4, edge=0.3)
    return air + 0.35 * _sparks(dur, 1082 + v, 60, 7000, 0.42, 0.95)


def weapon_celestial_slime_core_sword_hit(v):  # starlight bursting: an airy cut and a spray of fine sparks
    dur = 0.55
    cut = _slice(dur, 1090 + v, 0.0, 6000, 1.2)
    sparks = _sparks(dur, 1092 + v, 260, 6500, 0.02, 0.9)
    return reverb(cut + 0.9 * _flare(dur, 1095 + v, 1800, 3200) + 0.7 * sparks, 0.3, 0.3, 1094 + v, 7000)


def weapon_true_celestial_sword_swing(v):  # a wide, shining sweep: a soft rising breath and a long sparkling trail
    dur = 0.55
    air = _blade_air(dur, 1100 + v, 800 * jitter(v), 3400 * jitter(v), 0.38, edge=0.3)
    glow = breath(dur, 1102 + v, 2400, 1500, inhale=True) * curve([(0, 0), (0.4, 1), (0.5, 0), (1, 0)], dur)
    return reverb(air + 0.3 * glow + 0.5 * _sparks(dur, 1104 + v, 110, 7500, 0.35, 1.0), 0.35, 0.25, 1106 + v, 8000)


def weapon_true_celestial_sword_hit(v):  # a burst of light: a bright slash, a big spray of sparks, an airy bloom
    dur = 0.8
    cut = _slice(dur, 1110 + v, 0.0, 6500, 1.3)
    bloom = breath(dur, 1112 + v, 3000, 2200) * curve([(0, 0), (0.04, 1), (0.6, 0.3), (1, 0)], dur)
    sparks = _sparks(dur, 1114 + v, 380, 7000, 0.02, 0.85)
    return reverb(cut + 1.0 * bloom + 0.8 * sparks, 0.45, 0.35, 1116 + v, 8000)


def weapon_balance_slime_core_sword_swing(v):  # two airs at once: a low one falling, a bright one rising
    dur = 0.4
    low = whoosh(dur, 1120 + v, lo=500, hi=250 * jitter(v), peak=0.45)
    high = _blade_air(dur, 1122 + v, 900 * jitter(v), 3200, 0.45, edge=0.25)
    return 0.8 * low + high + 0.2 * _sparks(dur, 1124 + v, 40, 6500, 0.45, 0.9)


def weapon_balance_slime_core_sword_hit(v):  # light and shadow: a deep knock under a short spray of sparks
    dur = 0.6
    low = place(dur, thud(0.25, 1130 + v, 160, 16, 0.5), 0.0, 0.9)
    return reverb(low + 0.5 * _sparks(dur, 1132 + v, 60, 5500, 0.03, 0.6) + 0.4 * _slice(dur, 1134 + v, 0.0, 4500),
                  0.35, 0.3, 1136 + v, 4000)


# axes
def weapon_true_living_axe_swing(v):  # a heavy living haft: deep air, its leaves thrashing, the wood creaking
    dur = 0.6
    air = _heavy_air(dur, 1140 + v, 170 * jitter(v), 800 * jitter(v))
    leaves = _rustle(dur, 1142 + v, 0.1, 0.5, 2600)
    wood = creak(dur, 1144 + v, curve([(0, 25), (0.5, 60), (1, 20)], dur)) * curve([(0, 0), (0.3, 0.6), (0.6, 0), (1, 0)], dur)
    return air + 0.45 * leaves + 0.18 * wood


def weapon_true_living_axe_hit(v):  # a living blade bites in: a heavy wood crack, a creak and a shower of leaves
    dur = 0.7
    knock = place(dur, thud(0.25, 1150 + v, 300 * jitter(v), 20, 0.9), 0.0)
    crack = place(dur, wood_crack(0.2, 1152 + v, 0.0, 1.2), 0.0, 0.6)
    leaves = _rustle(dur, 1154 + v, 0.05, 0.2, 2800) * curve([(0, 0), (0.1, 1), (1, 0)], dur)
    wood = creak(dur, 1156 + v, 30) * curve([(0, 0), (0.1, 0.5), (0.5, 0), (1, 0)], dur)
    return knock + crack + 0.4 * leaves + 0.15 * wood


def weapon_voidbound_axe_swing(v):  # a heavy pull of air dragged into the void behind the axe head
    dur = 0.6
    return _heavy_air(dur, 1160 + v, 160 * jitter(v), 750 * jitter(v)) + 0.55 * _void_suck(dur, 1162 + v, 90, 450, 0.55)


def weapon_voidbound_axe_hit(v):  # a deep, hollow chop and the rush of a small rift closing
    dur = 0.65
    knock = place(dur, thud(0.3, 1170 + v, 130, 13, 0.5), 0.0)
    rush = void_air(dur, 1172 + v, 90, 380 * jitter(v)) * curve([(0, 0), (0.08, 1), (0.6, 0.3), (1, 0)], dur)
    return reverb(knock + 0.6 * rush, 0.4, 0.25, 1174 + v, 2000)


def weapon_celestial_axe_swing(v):  # a heavy, bright arc: full air with starlight streaming off the head
    dur = 0.6
    return _heavy_air(dur, 1180 + v, 260 * jitter(v), 1200 * jitter(v)) + 0.35 * _sparks(dur, 1182 + v, 70, 7000, 0.45, 1.0)


def weapon_celestial_axe_hit(v):  # a heavy blow that bursts into a spray of sparks
    dur = 0.65
    knock = place(dur, thud(0.25, 1190 + v, 220, 18, 0.6), 0.0)
    flare = 0.5 * _flare(dur, 1195 + v, 1500, 2800)
    return reverb(knock + flare + 0.7 * _sparks(dur, 1192 + v, 300, 6500, 0.02, 0.8), 0.35, 0.3, 1194 + v, 7000)


def weapon_living_axe_swing(v):  # a solid wooden axe pulled round, its leaves brushing the air
    dur = 0.55
    return _heavy_air(dur, 1200 + v, 190 * jitter(v), 850 * jitter(v)) + 0.3 * _rustle(dur, 1202 + v, 0.2, 0.55, 3000)


def weapon_living_axe_hit(v):  # wood into wood: a solid knock and a rustle
    dur = 0.45
    knock = thud(0.2, 1210 + v, 320 * jitter(v), 22, 0.8)
    return place(dur, knock, 0.0) + 0.5 * _rustle(dur, 1212 + v, 0.05, 0.15, 3000) * curve([(0, 0), (0.15, 1), (1, 0)], dur)


def weapon_balance_axe_swing(v):  # a heavy arc with a low and a bright air side by side
    dur = 0.6
    return _heavy_air(dur, 1220 + v, 180 * jitter(v), 700 * jitter(v)) + 0.6 * _blade_air(dur, 1222 + v, 1200, 3600, 0.55, 0.2)


def weapon_balance_axe_hit(v):  # a deep chop, then a short bright spray and a darker rush at once
    dur = 0.65
    knock = place(dur, thud(0.28, 1230 + v, 170, 15, 0.6), 0.0)
    rush = void_air(dur, 1232 + v, 100, 350) * curve([(0, 0), (0.06, 1), (0.5, 0), (1, 0)], dur)
    return reverb(knock + 0.4 * rush + 0.45 * _sparks(dur, 1234 + v, 70, 6000, 0.03, 0.6), 0.35, 0.3, 1236 + v, 4000)


# scythes
def weapon_sith_scythe_swing(v):  # a long reaping arc, the robes flicking and a whisper riding on it
    dur = 0.7
    air = _reap_air(dur, 1240 + v, 200 * jitter(v), 1300 * jitter(v))
    robes = swish(dur, 1242 + v, cutoff=2200, peak=0.6) * 0.3
    hush = whisper(dur, 1244 + v, rate=4.0, brightness=2400) * curve([(0, 0), (0.4, 0.6), (0.7, 0.2), (1, 0)], dur)
    return air + robes + 0.35 * hush


def weapon_sith_scythe_hit(v):  # the blade reaps through: a clean slash, a soul-cold gasp of air and a whisper
    dur = 0.7
    cut = _slice(dur, 1250 + v, 0.0, 5000, 1.3)
    gasp = breath(dur, 1252 + v, 900, 700, inhale=True) * curve([(0, 0), (0.05, 0), (0.35, 1), (0.5, 0), (1, 0)], dur)
    hush = whisper(dur, 1254 + v, rate=3.0, brightness=2200) * curve([(0, 0), (0.3, 0), (0.45, 0.8), (1, 0)], dur)
    return reverb(cut + 0.5 * gasp + 0.35 * hush, 0.45, 0.3, 1256 + v, 3000)


def weapon_voidbound_scythe_swing(v):  # a long arc that drags the darkness behind it
    dur = 0.7
    return _reap_air(dur, 1260 + v, 150 * jitter(v), 1000 * jitter(v)) + 0.7 * _void_suck(dur, 1262 + v, 80, 420, 0.62)


def weapon_voidbound_scythe_hit(v):  # a slash that opens the void: a cut, a tearing crackle and a deep rush
    dur = 0.75
    cut = _slice(dur, 1270 + v, 0.0, 4200, 1.3)
    rip = crackle(dur, 1272 + v, 300, centre=1600, width=1000) * curve([(0, 0), (0.04, 1), (0.3, 0), (1, 0)], dur)
    rush = void_air(dur, 1274 + v, 70, 400 * jitter(v)) * curve([(0, 0), (0.1, 1), (1, 0)], dur)
    return reverb(cut + 0.4 * rip + 0.7 * rush, 0.5, 0.3, 1276 + v, 1800)


def weapon_balance_scythe_swing(v):  # a long arc in two layers: a low and a bright air crossing
    dur = 0.7
    low = _reap_air(dur, 1280 + v, 140, 600 * jitter(v))
    high = _reap_air(dur, 1282 + v, 900, 3200 * jitter(v))
    return 0.8 * low + 0.6 * high + 0.2 * _sparks(dur, 1284 + v, 40, 6500, 0.5, 0.95)


def weapon_balance_scythe_hit(v):  # a clean reaping cut with a deep knock and a short bright spray
    dur = 0.65
    cut = _slice(dur, 1290 + v, 0.0, 4800, 1.2)
    knock = place(dur, thud(0.25, 1292 + v, 150, 16, 0.4), 0.02, 0.7)
    return reverb(cut + knock + 0.45 * _sparks(dur, 1294 + v, 70, 6000, 0.04, 0.6), 0.4, 0.3, 1296 + v, 4000)


def weapon_celestial_scythe_swing(v):  # a long, shining arc that leaves a stream of starlight
    dur = 0.75
    air = _reap_air(dur, 1300 + v, 400 * jitter(v), 2200 * jitter(v))
    return reverb(air + 0.5 * _sparks(dur, 1302 + v, 100, 7500, 0.45, 1.0), 0.35, 0.25, 1304 + v, 8000)


def weapon_celestial_scythe_hit(v):  # a reaping cut that bursts into light: slash, sparks and an airy bloom
    dur = 0.75
    cut = _slice(dur, 1310 + v, 0.0, 6500, 1.3)
    bloom = breath(dur, 1312 + v, 2800, 2000) * curve([(0, 0), (0.04, 1), (0.5, 0.25), (1, 0)], dur)
    return reverb(cut + 0.7 * bloom + 0.75 * _sparks(dur, 1314 + v, 340, 7000, 0.03, 0.8), 0.45, 0.35, 1316 + v, 8000)


def weapon_living_scythe_swing(v):  # mowing: a long arc through tall grass, the stalks hissing off the blade
    dur = 0.7
    air = _reap_air(dur, 1320 + v, 220 * jitter(v), 1200 * jitter(v))
    grass = crackle(dur, 1322 + v, 500, centre=3800, width=1800) * curve([(0, 0), (0.35, 0), (0.5, 1), (0.8, 0.2), (1, 0)], dur)
    return air + 0.3 * grass + 0.25 * _rustle(dur, 1324 + v, 0.4, 0.6, 3200)


def weapon_living_scythe_hit(v):  # a living blade reaps: a cut, the crunch of stalks and a woody creak
    dur = 0.6
    cut = _slice(dur, 1330 + v, 0.0, 4500, 1.1)
    stalks = crackle(dur, 1332 + v, 700, centre=3200, width=1600) * curve([(0, 0), (0.02, 1), (0.25, 0), (1, 0)], dur)
    knock = place(dur, thud(0.2, 1334 + v, 280, 22, 0.6), 0.0, 0.6)
    wood = creak(dur, 1336 + v, 35) * curve([(0, 0), (0.08, 0.5), (0.4, 0), (1, 0)], dur)
    return cut + 0.45 * stalks + knock + 0.15 * wood


WEAPONS = ("schleimkern_schwert", "netherite_slime_core_sword", "void_slime_core_sword", "true_void_sword",
           "celestial_slime_core_sword", "true_celestial_sword", "balance_slime_core_sword", "true_living_axe",
           "voidbound_axe", "celestial_axe", "living_axe", "balance_axe", "sith_scythe", "voidbound_scythe",
           "balance_scythe", "celestial_scythe", "living_scythe")
WEAPON_RECIPES = {f"weapon_{w}_{action}": ("player", globals()[f"weapon_{w}_{action}"], 3 if action == "swing" else 2)
                  for w in WEAPONS for action in ("swing", "hit")}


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
    "giant_squid_dash": ("hostile", giant_squid_dash, 1), "giant_squid_telegraph": ("hostile", giant_squid_telegraph, 2),
    "living_squid_ambient": ("neutral", squid_ambient, 2), "living_squid_hurt": ("neutral", squid_hurt, 2),
    "living_squid_death": ("neutral", squid_death, 1), "living_squid_squirt": ("neutral", squid_squirt, 1),
    "living_glow_squid_ambient": ("neutral", glow_squid_ambient, 2),
    "living_axolotl_ambient": ("neutral", axolotl_ambient, 3), "living_axolotl_hurt": ("neutral", axolotl_hurt, 2),
    "living_axolotl_death": ("neutral", axolotl_death, 1), "living_axolotl_bubble": ("neutral", axolotl_bubble, 2),
    "rooted_husk_ambient": ("hostile", husk_ambient, 3), "rooted_husk_hurt": ("hostile", husk_hurt, 2),
    "rooted_husk_death": ("hostile", husk_death, 1), "rooted_husk_chop": ("hostile", husk_chop, 2),
    "rooted_husk_swing": ("hostile", husk_swing, 2),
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
    "witch_boss_dodge": ("hostile", witch_dodge, 2), "witch_boss_drink": ("hostile", witch_drink, 2),
    "witch_boss_phase": ("hostile", witch_phase, 2), "witch_boss_barrage": ("hostile", witch_barrage, 2),
    "witch_boss_cauldron": ("hostile", witch_cauldron, 2), "witch_boss_rain": ("hostile", witch_rain, 2),
    "witch_boss_hex": ("hostile", witch_hex, 2), "witch_boss_polymorph": ("hostile", witch_polymorph, 2),
    "witch_boss_drain": ("hostile", witch_drain, 2), "witch_boss_roots": ("hostile", witch_roots, 2),
    "witch_boss_roots_snap": ("hostile", witch_roots_snap, 2), "witch_boss_mirror": ("hostile", witch_mirror, 2),
    "witch_boss_ritual": ("hostile", witch_ritual, 2), "witch_boss_nova": ("hostile", witch_nova, 2),
    "witch_boss_shriek": ("hostile", witch_shriek, 2),
    "water_shot_splash": ("hostile", water_shot_splash, 3),
    "living_axolotl_heal": ("neutral", axolotl_heal, 2),
    "living_glow_squid_feed": ("neutral", glow_squid_feed, 2), "living_glow_squid_flash": ("neutral", glow_squid_flash, 2),
    # giant squid boss fight: roar (phase change), new attacks, stranded flop; the glow squid's light attacks
    "giant_squid_roar": ("hostile", giant_squid_roar, 2), "giant_squid_slam": ("hostile", giant_squid_slam, 2),
    "giant_squid_vortex": ("hostile", giant_squid_vortex, 1), "giant_squid_crush": ("hostile", giant_squid_crush, 2),
    "giant_squid_sweep": ("hostile", giant_squid_sweep, 2), "giant_squid_abyss": ("hostile", giant_squid_abyss, 1),
    "giant_squid_breach": ("hostile", giant_squid_breach, 2), "giant_squid_flop": ("hostile", giant_squid_flop, 3),
    "giant_glow_squid_lure": ("hostile", giant_glow_squid_lure, 1), "giant_glow_squid_mine": ("hostile", giant_glow_squid_mine, 2),
}


RECIPES.update(WEAPON_RECIPES)


def folder_and_event(key: str) -> tuple[str, str]:
    for mob in ("living_glow_squid", "giant_glow_squid", "living_squid", "living_bat", "living_ocelot", "living_axolotl", "polar_bear",
                "giant_squid", "rooted_husk", "frost_stray", "coral_drowned", "helping_allay", "web_cave_spider",
                "soul_endermite", "void_reaper", "living_boss", "witch_boss", "king_slime", "celestial_slime",
                "ender_slime", "root_spirit", "witch_hound", "witch_decoy", "blue_slime", "octopus", "water_shot", "weapon"):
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


GRIT_DRIVES = (0.0, 1.5, 2.5, 4.0)  # soft saturation steps for very spiky sounds (clicks, rattles, cracks)


def render(recipe, v: int, target: float) -> tuple[np.ndarray, float]:
    """Render and finish one variant. Clicky material (bone knocks, ice, twigs) has a high crest factor and
    would stay far under its loudness target below the peak ceiling; such a sound is given a little
    vanilla-like grit (a soft tanh saturation of the source, umr_sfx.lofi) in steps until it is within
    2 LU of its target. Voices and smooth sounds reach their target at drive 0 and stay untouched."""
    raw = recipe(v)
    for drive in GRIT_DRIVES:
        x = finish(raw if drive == 0 else lofi(raw, 14_000, drive), target)
        if loudness(x) >= target - 2.0:
            break
    return x, drive


def main(only: list[str] | None = None) -> int:
    """Regenerate every event, or only the event keys given on the command line (e.g. void_reaper_mark)."""
    data = json.loads(SOUNDS_JSON.read_text(encoding="utf-8"))
    unknown = set(only or ()) - set(RECIPES)
    if unknown:
        raise SystemExit(f"unknown sound keys: {sorted(unknown)}")
    for key, (category, recipe, variants) in RECIPES.items():
        if only and key not in only:
            continue
        mob, event = folder_and_event(key)
        kind = loudness_kind(event)
        target = LOUDNESS_TARGETS[kind]
        entries = []
        levels = []
        for v in range(1, max(2, variants) + 1):  # never the exact same sound twice in a row
            path = SOUNDS / "entity" / mob / f"{event}_{v}.ogg"
            finished, drive = render(recipe, v, target)
            out = write_ogg(path, finished)
            level = loudness(out)
            levels.append(f"{level:.1f}" + ("*" if level < target - 0.5 else "") + (f"g{drive:g}" if drive else ""))
            entries.append({"name": f"usless_mobs:entity/{mob}/{event}_{v}"})
        data[key] = {"category": category, "subtitle": f"subtitles.usless_mobs.{key}", "sounds": entries}
        print(f"UMR_SOUND {key} variants={max(2, variants)} kind={kind} target={target:.0f} "
              f"lufs={','.join(levels)}")
    print(f"UMR_SOUND_LEVELS * = held below target by the {20 * math.log10(PEAK_CEILING):.1f} dBFS peak ceiling, "
          f"gN = soft grit drive N")
    SOUNDS_JSON.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:] or None))
