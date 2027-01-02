"""Instruments for street musicians in the view from a window, far pieces: two drum kits, a keyboard, a double bass, a microphone, an amplifier, an open guitar case.

Run:  blender --python art/scripts/street_music.py
Sizes and parts are in docs/assets/briefs/street-music.md. The listeners are in front (-Y) and the player is behind (+Y). One mesh each, nothing moves.
"""

import sys
from math import cos, pi, radians, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_inlay as inlay
import fresh_lib as lib
from park_kit import BLUE, RED, SIDES, WHITE, box

PIECES, piece = lib.registry()
STEEL, BLACK, BRASS, SKIN, DARK = "metal_galv", "black", "gold", "paper", "office_dark"
WARM, VARNISH = "food_orange", "leather_brown"


def tripod(p, at, low, high, reach, turn=0.0):
    """A stand: an upright from `low` to `high` and three legs from a little above its lower end."""
    x, y = at
    lib.rod(p, STEEL, (x, y, low), (x, y, high), 0.013, n=4)
    for k in range(3):
        a = turn + 2 * pi * k / 3
        lib.rod(p, STEEL, (x, y, low + 0.22), (x + reach * cos(a), y + reach * sin(a), 0.007), 0.011, n=3)


def drum(p, colour, at, r, low, high):
    """A drum that stands upright: shell, a bright hoop at both ends, a pale skin."""
    x, y = at
    lib.lathe(p, colour, [(low + 0.02, r), (high - 0.03, r)], centre=at, n=10)
    for z in (low, high - 0.04):
        lib.lathe(p, STEEL, [(z, r + 0.012), (z + 0.035, r + 0.012)], centre=at, n=10)
    lib.lathe(p, SKIN, [(high - 0.01, r - 0.01), (high + 0.002, r - 0.01)], centre=(x, y), n=10)


def cymbal(p, at, r, tilt=0.0):
    """A cymbal that tips towards the player, with its bell and the wing nut that holds it."""
    x, y, z = at
    ring = [(q, 2 * pi * k / 10, h) for q, h in ((r, 0.0), (r * 0.3, 0.02), (r * 0.12, 0.035)) for k in range(10)]
    spots = [(x + q * cos(a), y + q * sin(a) * cos(tilt), z + h - q * sin(a) * sin(tilt)) for q, a, h in ring]
    low = [(a, b, c - 0.008) for a, b, c in spots[:10]]
    lib.skin(p, BRASS, [low, spots[:10], spots[10:20], spots[20:]])
    lib.rod(p, STEEL, (x, y, z - 0.05), (x, y, z + 0.06), 0.012, n=4)


@piece("DrumKit")
def drum_kit():
    """A small drum kit: bass drum with its skin to the listeners, one tom on it, floor tom, snare drum, hi-hat, a cymbal, a stool and two pedals. For a right-handed
    player, who looks to the front: the hi-hat and snare drum on the left, floor tom and cymbal on the right."""
    p = lib.Prop("GR_BuskerDrumKitFar_01")
    r, mid = 0.27, 0.285
    lib.lathe(p, RED, [(-0.36, r), (0.02, r)], centre=(0.0, mid), axis="y", n=12, phase=pi / 12)
    for a, b in ((-0.40, -0.35), (0.01, 0.06)):
        lib.lathe(p, BLACK, [(a, r + 0.015), (b, r + 0.015)], centre=(0.0, mid), axis="y", n=12, phase=pi / 12)
    for a, b in ((-0.408, -0.39), (0.05, 0.066)):
        lib.lathe(p, SKIN, [(a, r - 0.02), (b, r - 0.02)], centre=(0.0, mid), axis="y", n=12, phase=pi / 12)
    for s in SIDES:
        lib.rod(p, STEEL, (s * 0.2, -0.25, 0.14), (s * 0.4, -0.42, 0.01), 0.013, n=4)
    box(p, STEEL, (-0.05, 0.05), (0.06, 0.34), (0.0, 0.03))
    lib.rod(p, STEEL, (0.0, 0.09, 0.02), (0.0, 0.09, 0.28), 0.012, n=4)
    lib.rod(p, STEEL, (0.0, -0.12, mid + r - 0.02), (0.0, -0.12, 0.66), 0.018, n=5)          # the tom on its post
    drum(p, RED, (0.0, -0.12), 0.16, 0.63, 0.84)
    drum(p, RED, (-0.52, 0.25), 0.2, 0.2, 0.62)
    for k in range(3):
        a = 2 * pi * k / 3 + 0.4
        lib.rod(p, STEEL, (-0.52 + 0.21 * cos(a), 0.25 + 0.21 * sin(a), 0.0), (-0.52 + 0.21 * cos(a), 0.25 + 0.21 * sin(a), 0.45), 0.011, n=3)
    tripod(p, (0.36, 0.34), 0.06, 0.5, 0.22, pi - 0.3)
    drum(p, WHITE, (0.36, 0.34), 0.178, 0.48, 0.64)
    tripod(p, (0.72, 0.12), 0.04, 0.96, 0.24, pi - 1.0)
    cymbal(p, (0.72, 0.12, 0.88), 0.18)
    box(p, STEEL, (0.68, 0.76), (0.16, 0.42), (0.0, 0.03))
    lib.lathe(p, BRASS, [(0.845, 0.06), (0.872, 0.18)], centre=(0.72, 0.12), n=10)
    tripod(p, (-0.62, -0.22), 0.05, 1.16, 0.28, pi - 0.2)
    cymbal(p, (-0.62, -0.22, 1.16), 0.23, radians(14))
    tripod(p, (0.08, 0.8), 0.04, 0.46, 0.22, 0.5)
    lib.lathe(p, BLACK, [(0.44, 0.15), (0.47, 0.17), (0.53, 0.16)], centre=(0.08, 0.8), n=8)
    return p


@piece("StandUpDrums")
def stand_up_drums():
    """Drums for someone who stands: a tall drum on three legs, a snare drum at its side, a cowbell, and a cymbal on an arm."""
    p = lib.Prop("GR_BuskerStandUpDrumsFar_01")
    drum(p, BLUE, (0.0, 0.0), 0.205, 0.28, 0.92)
    for k in range(3):
        a = 2 * pi * k / 3 - pi / 2
        lib.rod(p, STEEL, (0.2 * cos(a), 0.2 * sin(a), 0.6), (0.3 * cos(a), 0.3 * sin(a), 0.0021), 0.013, n=4)
    for z in (0.5, 0.7):
        lib.lathe(p, WHITE, [(z, 0.21), (z + 0.03, 0.21)], n=10)
    lib.rod(p, STEEL, (-0.18, 0.0, 0.78), (-0.42, 0.0, 0.8), 0.014, n=4)
    drum(p, BLUE, (-0.45, 0.02), 0.15, 0.78, 0.92)
    lib.sweep(p, STEEL, [(0.19, -0.05, 0.6), (0.32, -0.08, 0.66), (0.32, -0.08, 1.24)], 0.013, n=4)
    cymbal(p, (0.32, -0.08, 1.22), 0.21, radians(10))
    lib.rod(p, STEEL, (0.0, -0.2, 0.82), (0.0, -0.28, 0.98), 0.011, n=3)
    lib.skin(p, DARK, [[(x * q, -0.28 + y * q, z) for x, y in ((-0.05, -0.03), (0.05, -0.03), (0.05, 0.03), (-0.05, 0.03))] for q, z in ((1.0, 0.9), (0.7, 1.02))])
    return p


@piece("Keyboard")
def keyboard():
    """An electric piano on a crossed stand, its 36 white and 25 black keys on the player's side, and a sheet of music on its rest."""
    p = lib.Prop("GR_BuskerKeyboardFar_01")
    half, low, top = 0.5, 0.86, 0.95
    lib.skin(p, "shoe_black", [[(x, y, z) for y, z in ((-0.17, low), (0.16, low), (0.16, top - 0.03), (0.0, top - 0.03), (-0.02, top), (-0.17, top))] for x in (-half, half)])
    wide = 2 * (half - 0.04) / 36
    marks = []
    for k in range(36):
        if k < 35 and k % 7 not in (2, 6):                                                # no black key between E and F, and B and C
            at = half - 0.04 - wide * (k + 1)
            marks.append((BLACK, inlay.rect(at - wide * 0.3, 0.0, at + wide * 0.3, 0.085)))
    keys = inlay.plane((0.0, 0.01, top - 0.015), (1, 0, 0), (0, 1, 0))
    inlay.slab(p, WHITE, inlay.rect(-half + 0.04, 0.0, half - 0.04, 0.14), keys, 0.02, marks)
    for s in SIDES:                                                            # the stand: an X from the front and the back, with feet across
        y = s * 0.11
        lib.rod(p, STEEL, (-0.33, y, 0.03), (0.3, y, low + 0.01), 0.016, n=4)
        lib.rod(p, STEEL, (0.33, y * 0.72, 0.03), (-0.3, y * 0.72, low + 0.01), 0.016, n=4)
        lib.rod(p, BLACK, (s * 0.33, -0.24, 0.0145), (s * 0.33, 0.24, 0.0145), 0.02, n=4)
        lib.rod(p, BLACK, (s * 0.3, -0.16, low - 0.012), (s * 0.3, 0.15, low - 0.012), 0.018, n=4)
    lib.rod(p, STEEL, (0.0, -0.13, 0.45), (0.0, 0.13, 0.45), 0.02, n=5)
    lib.skin(p, DARK, [[(x, y, z) for y, z in ((-0.14, top - 0.01), (-0.12, top - 0.01), (-0.17, top + 0.22), (-0.18, top + 0.22))] for x in (-0.22, 0.22)])
    lib.skin(p, "paper", [[(x, y, z) for y, z in ((-0.126, top + 0.01), (-0.112, top + 0.01), (-0.162, top + 0.235), (-0.176, top + 0.235))] for x in (-0.2, 0.19)])
    return p


BASS = ((0.0, 0.18), (0.05, 0.28), (0.2, 0.34), (0.36, 0.31), (0.47, 0.21), (0.56, 0.186), (0.66, 0.2), (0.78, 0.255), (0.9, 0.25), (1.0, 0.16), (1.09, 0.05))    # height on the body, half its width
SOUND = ((-0.02, 0.44), (0.0, 0.44), (0.025, 0.56), (0.04, 0.67), (0.02, 0.67), (0.0, 0.56))                                                                     # a sound hole, across and up


@piece("DoubleBass")
def double_bass():
    """A double bass upright in a low stand, its front to the listeners: body with waist and sound holes, neck, fingerboard, bridge, tailpiece, four strings, scroll and pegs."""
    p = lib.Prop("GR_BuskerDoubleBassFar_01")
    foot, thick, y = 0.14, 0.21, -0.105
    bridge, nut = foot + 0.555, foot + 1.59                                    # 1.035 m of string between them
    outline = [(-w, z) for z, w in BASS[::-1]] + [(w, z) for z, w in BASS]
    front = inlay.plane((0.0, y, foot), (1, 0, 0), (0, 0, 1))
    holes = [(BLACK, [(s * (0.11 + x), z) for x, z in SOUND][::s]) for s in SIDES]
    inlay.slab(p, WARM, lib.counter_clockwise(outline), front, thick, holes, back_colour=VARNISH)
    lib.rod(p, STEEL, (0.0, 0.0, 0.0), (0.0, 0.0, foot + 0.02), 0.012, n=4)

    def tapered(colour, rows):
        """A bar through rows of height, half its width, and how far its front and back lie before the body's front."""
        lib.skin(p, colour, [[(x, d, z) for x, d in ((-w, y - a), (w, y - a), (w, y - b), (-w, y - b))] for z, w, a, b in rows])
    tapered(VARNISH, ((foot + 1.02, 0.034, 0.043, -0.125), (foot + 1.15, 0.03, 0.036, -0.035), (nut, 0.022, 0.016, -0.02)))
    tapered(BLACK, ((bridge + 0.2, 0.045, 0.075, 0.05), (nut, 0.026, 0.035, 0.012)))
    tapered(VARNISH, ((nut - 0.02, 0.024, 0.03, -0.02), (nut + 0.13, 0.024, 0.01, -0.05), (nut + 0.18, 0.024, 0.03, -0.03), (nut + 0.205, 0.024, 0.07, 0.03)))
    for k in range(2):
        z = nut + 0.045 + 0.05 * k
        lib.rod(p, BRASS, (-0.07, y + 0.01 + 0.015 * k, z), (0.07, y + 0.01 + 0.015 * k, z), 0.009, n=3)
    box(p, "wood_light", (-0.07, 0.07), (y - 0.085, y + 0.005), (bridge - 0.02, bridge))
    tapered(BLACK, ((foot + 0.07, 0.025, 0.012, -0.003), (foot + 0.36, 0.045, 0.06, 0.045)))
    for k in range(4):
        q = (k - 1.5) / 1.5
        lib.sweep(p, STEEL, [(q * 0.03, y - 0.055, foot + 0.35), (q * 0.04, y - 0.088, bridge), (q * 0.014, y - 0.036, nut - 0.005)], 0.0035, n=3)
    for s in SIDES:                                                            # the stand: two arms that hold the body, feet to the front and back
        lib.sweep(p, DARK, [(s * 0.3, -0.24, 0.0105), (s * 0.3, 0.17, 0.0105), (s * 0.34, 0.12, 0.34), (s * 0.36, -0.13, 0.36)], 0.014, n=4)
    lib.rod(p, DARK, (-0.3, 0.17, 0.0105), (0.3, 0.17, 0.0105), 0.014, n=4)
    lib.rod(p, DARK, (-0.33, 0.12, 0.3), (0.33, 0.12, 0.3), 0.016, n=4)
    return p


@piece("Microphone")
def microphone():
    """A microphone on a stand with a short arm towards the singer, a cable down the pole and along the ground."""
    p = lib.Prop("GR_BuskerMicrophoneFar_01")
    lib.lathe(p, BLACK, [(0.0, 0.14), (0.025, 0.14), (0.05, 0.04)], n=9)
    lib.rod(p, STEEL, (0, 0, 0.03), (0, 0, 1.42), 0.014, n=5)
    lib.rod(p, BLACK, (0, 0, 0.9), (0, 0, 1.0), 0.024, n=5)
    lib.rod(p, BLACK, (0, -0.03, 1.4), (0, 0.1, 1.49), 0.02, n=5)
    lib.rod(p, DARK, (0, 0.06, 1.462), (0, 0.16, 1.532), 0.022, n=6)
    lib.sweep(p, STEEL, [(0, 0.15, 1.525), (0, 0.17, 1.539), (0, 0.205, 1.563), (0, 0.22, 1.574)], [0.024, 0.036, 0.036, 0.018], n=7)
    lib.sweep(p, BLACK, [(0, -0.02, 1.41), (0.03, -0.05, 1.3), (0.02, 0.02, 0.7), (0.035, 0.03, 0.05), (0.2, 0.05, 0.012), (0.42, -0.12, 0.012)], 0.008, n=3)
    return p


@piece("Amplifier")
def amplifier():
    """A small amplifier that leans back a little on its stand: a cloth front with a pale edge, a strip with six knobs and a lamp, a handle, and its cable."""
    p = lib.Prop("GR_BuskerAmplifierFar_01")
    lean, half = 0.2, 0.26

    def at(x, y, z):
        return (x, y * cos(lean) + z * sin(lean) - 0.05, 0.06 - y * sin(lean) + z * cos(lean) + 0.02)
    lib.skin(p, BLACK, [[at(x, y, z) for y, z in ((-0.12, 0.0), (0.12, 0.0), (0.12, 0.45), (-0.12, 0.45))] for x in (-half, half)])
    place = inlay.plane(at(0.0, -0.13, 0.0), (1, 0, 0), (0.0, sin(lean), cos(lean)))
    inlay.slab(p, WHITE, inlay.rect(-0.24, 0.02, 0.24, 0.35), place, 0.02, [("denim", inlay.rect(-0.225, 0.035, 0.225, 0.335))])
    inlay.slab(p, STEEL, inlay.rect(-0.24, 0.37, 0.24, 0.43), place, 0.02, [(RED, inlay.rect(0.2, 0.39, 0.22, 0.41))])
    for k in range(6):
        x = -0.2 + 0.06 * k
        lib.rod(p, BLACK, at(x, -0.125, 0.4), at(x, -0.15, 0.4), 0.015, n=5)
    lib.sweep(p, DARK, [at(-0.1, 0.0, 0.445), at(-0.09, 0.0, 0.49), at(0.09, 0.0, 0.49), at(0.1, 0.0, 0.445)], 0.013, n=4)
    for s in SIDES:
        x = s * 0.2
        lib.sweep(p, STEEL, [(x, -0.24, 0.0105), (x, 0.22, 0.0105), (x, 0.139, 0.35)], 0.014, n=4)
        lib.rod(p, STEEL, (x, 0.055, 0.0105), (x, 0.055, 0.07), 0.014, n=4)
        lib.rod(p, STEEL, (x, -0.2, 0.0105), (x, -0.16, 0.13), 0.014, n=4)
    lib.sweep(p, BLACK, [(0.1, 0.05, 0.22), (0.12, 0.22, 0.05), (0.2, 0.3, 0.012), (0.46, 0.36, 0.012)], 0.008, n=3)
    return p


CASE = ((-0.5, 0.17), (-0.36, 0.22), (-0.12, 0.215), (0.02, 0.15), (0.2, 0.09), (0.55, 0.08))      # along the case, half its width


@piece("GuitarCase")
def guitar_case():
    """An open guitar case on the ground, its red lining to the listeners, with coins and a few notes in it; the lid leans back on its hinge."""
    p = lib.Prop("GR_BuskerGuitarCaseFar_01")
    outline = lib.counter_clockwise([(x, w) for x, w in CASE] + [(x, -w) for x, w in CASE[::-1]])
    inner = lib.inset(outline, 0.02)
    lib.frame(p, BLACK, outline, inner, 0.0, 0.11)
    lib.prism(p, RED, lib.inset(outline, 0.01), 0.005, 0.03)
    tip, back, high = radians(105), 0.225, 0.11
    lid = inlay.plane((0.0, back, high), (1, 0, 0), (0.0, -cos(tip), sin(tip)))
    shift = [(x, w + 0.22) for x, w in outline]
    inlay.slab(p, BLACK, shift, lid, 0.05, [(RED, lib.inset(shift, 0.025))])
    for x in (-0.3, -0.16):
        box(p, BRASS, (x - 0.03, x + 0.03), (back - 0.025, back + 0.02), (0.08, 0.125))
    for k in range(9):
        a, q = k * 2.4, 0.04 + 0.013 * k
        x, y = -0.3 + 1.3 * q * cos(a), q * sin(a)
        lib.lathe(p, BRASS if k % 2 else STEEL, [(0.025, 0.016), (0.036, 0.016)], centre=(x, y), n=5)
    for x, y, t in ((-0.12, 0.05, 0.4), (-0.22, -0.12, -0.5), (0.04, 0.0, 0.1)):
        lib.skin(p, "pear_green", [[(x + u * cos(t) - v * sin(t), y + u * sin(t) + v * cos(t), z) for u, v in ((-0.065, -0.03), (0.065, -0.03), (0.065, 0.03), (-0.065, 0.03))] for z in (0.027, 0.04)])
    return p


if __name__ == "__main__":
    lib.run(PIECES, "City")
