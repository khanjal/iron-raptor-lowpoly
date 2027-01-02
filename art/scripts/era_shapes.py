"""Bodies, cabins and wheels shared by the street vehicles of other times (era_fifties.py, era_neon.py; docs/assets/briefs/era-street.md).

A body is a skin through cross-sections from front (-Y) to back. Each model is drawn once and built twice: near, with turning wheels and
trim, and far (`far=True`), one mesh of at most 500 triangles. Windows are solid: nothing is behind them.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_inlay as inlay
import holiday_lib as hol
from fresh_lib import lathe, sweep
from mathutils import Vector

GLASS, TYRE, DARK, CHROME, BLACK, WHITE = "glass", "rubber", "office_dark", "metal_galv", "black", "enamel_white"
LAMP, REAR, AMBER = "glow_warm", "glow_red", "glow_amber"
SCREEN, WINDOW, PILLAR, END = "slanted screen", "window", "pillar", "end"      # what follows a cabin's section
SIDES = (1, -1)                       # the model's left first
BOTTOM, LOW_R, MID_R, TOP_R, DECK_R, DECK_L, TOP_L, MID_L, LOW_L = range(9)       # the faces between two sections of a body
LOWER, MIDDLE, UPPER, DECK = (LOW_R, LOW_L), (MID_R, MID_L), (TOP_R, TOP_L), (DECK_R, DECK_L)
ARCH = ((-1.24, 0.0), (-1.05, 0.62), (-0.48, 1.0), (0.48, 1.0), (1.05, 0.62), (1.24, 0.0))      # share of the wheel's radius along, share of the way up


def letter(side):
    return "L" if side > 0 else "R"


# ===== Bodies =======================================================================================================
def ring(s):
    """The nine corners of a section (y, low, half-width there, then half-width and height of the waist, the shoulder and the deck's edge, and
    the height of the middle line)."""
    y, low, w_low, w_mid, mid, w_top, top, w_deck, deck, crown = s
    return [(w_low, y, low), (-w_low, y, low), (-w_mid, y, mid), (-w_top, y, top), (-w_deck, y, deck), (0.0, y, crown), (w_deck, y, deck),
            (w_top, y, top), (w_mid, y, mid)]


def between(stations, y):
    """The section at `y` of a body given by its stations."""
    for a, b in zip(stations, stations[1:]):
        if a[0] <= y <= b[0]:
            t = (y - a[0]) / (b[0] - a[0])
            return tuple(p + (q - p) * t for p, q in zip(a, b))
    raise ValueError(f"no section at {y}")


def with_arches(stations, axles, radius, top):
    """The stations with the openings for the wheels cut into the underside: `top` is the height of the opening."""
    extra = []
    for axle in axles:
        for along, up in ARCH:
            s = list(between(stations, axle + along * radius))
            s[1] += (top - s[1]) * up
            s[2] += (s[3] - s[2]) * up
            extra.append(tuple(s))
    clear = [s for s in stations if all(abs(s[0] - axle) > ARCH[-1][0] * radius + 0.02 for axle in axles)]
    return sorted(clear + extra)


def with_cuts(stations, ys):
    """The stations with more of them at `ys`, where a color or a seam begins."""
    have = [s[0] for s in stations]
    return sorted([*stations, *(between(stations, y) for y in ys if all(abs(y - h) > 1e-4 for h in have))])


def body(p, stations, paint, caps):
    """paint(y, k) is the color of a face: y is the middle of its band, k one of BOTTOM to LOW_L."""
    rings = [ring(s) for s in stations]
    middle = [(a[0] + b[0]) / 2 for a, b in zip(stations, stations[1:])]
    inlay.shell(p, rings, lambda band, k: paint(middle[band], k), caps)


def far_body(p, stations, paint, caps):
    """The same body without its middle line: eight faces a band."""
    rings = [[q for i, q in enumerate(ring(s)) if i != 5] for s in stations]
    middle = [(a[0] + b[0]) / 2 for a, b in zip(stations, stations[1:])]
    inlay.shell(p, rings, lambda band, k: paint(middle[band], k if k < DECK_L else k + 1), (None, None))
    for colour, row, step in ((caps[0], rings[0], -1), (caps[1], rings[-1], 1)):
        inlay.face(p, colour, row[::step])


# ===== Cabins =======================================================================================================
def cabin(p, stations, belt, colours):
    """A cabin on the belt line. stations = (y, height and half-width over the windows, the same of the roof, half-width at the belt, what
    follows: SCREEN, WINDOW, PILLAR, or END at the last one). colours = (roof, post, glass)."""
    roof, post, glass = colours
    rings = [[(w0, y, belt), (-w0, y, belt), (-w1, y, z1), (-w2, y, z2), (w2, y, z2), (w1, y, z1)] for y, z1, w1, z2, w2, w0, _ in stations]
    kinds = [s[-1] for s in stations]

    def paint(band, k):
        if k == 0:
            return DARK
        if kinds[band] == SCREEN:
            return glass
        if k in (1, 5):
            return post if kinds[band] == PILLAR else glass
        return roof
    inlay.shell(p, rings, paint, (None, None))
    for row, step, colour in ((rings[0], -1, glass), (rings[-1], 1, glass if kinds[-2] == SCREEN else roof)):
        inlay.face(p, colour, row[::step])


def screen_frame(p, colour, low, high, radius=0.020):
    """The pillars beside a screen and the bar over it: low and high are its (y, half-width, height) below and above."""
    (y0, w0, z0), (y1, w1, z1) = low, high
    sweep(p, colour, [(w0, y0, z0), (w1, y1, z1), (-w1, y1, z1), (-w0, y0, z0)], radius, n=4)


# ===== Wheels =======================================================================================================
def circle(x, y, z, radius, n):
    reach = radius / cos(pi / n)                                           # to the corners, so that a flat side is on the road
    return [Vector((x, y + reach * cos(2 * pi * (k + 0.5) / n - pi / 2), z + reach * sin(2 * pi * (k + 0.5) / n - pi / 2))) for k in range(n)]


def turned_wheel(p, side, at, profile, n):
    """A wheel from (distance in from its outer face, radius, color of what follows) rows, from the back over the tread to the hub."""
    x, y, z = at
    rings = [circle(x - side * deep, y, z, r, n) for deep, r, _ in profile]
    hues = [colour for *_, colour in profile]
    if side < 0:
        rings = [row[::-1] for row in rings]
    inlay.shell(p, rings, lambda band, k: hues[band], (hues[0], hues[-1]))


def plain_wheel(p, side, at, radius, width, wall, hub, n=7):
    """A wheel of 38 triangles for far off."""
    x, y, z = at
    rings = [circle(x - side * deep, y, z, r, n) for deep, r in ((width, radius), (0.0, radius), (0.0, radius * 0.60))]
    if side < 0:
        rings = [row[::-1] for row in rings]
    inlay.shell(p, rings, lambda band, k: TYRE if band == 0 else wall)
    inlay.face(p, TYRE, rings[0][::-1])
    inlay.face(p, hub, rings[-1])


def white_wall(radius, width, hub=CHROME):
    """A tire with a white side wall round a hub cap."""
    return [(width, radius * 0.80, TYRE), (width, radius, TYRE), (0.018, radius, TYRE), (0.0, radius * 0.90, WHITE), (0.004, radius * 0.64, TYRE),
            (0.012, radius * 0.56, hub), (-0.018, radius * 0.24, hub)]


def far_wheels(p, axles, radius, outer, width, colours=(WHITE, CHROME)):
    """Four plain wheels for far off; colours = (side wall, hub)."""
    for y in axles:
        for side in SIDES:
            plain_wheel(p, side, (side * outer, y, radius), radius, width, *colours)


def wheels(p, axles, radius, outer, width, roofs, profile=None, n=12):
    """Four wheels, their outer faces at `outer` from the middle: parts that turn on an axle under the body, whose arches are as high as
    `roofs`."""
    for role, y, roof in zip("FR", axles, roofs):
        for side in SIDES:
            with p.part(f"Wheel_{role}{letter(side)}", pivot=(side * (outer - width / 2), y, radius), kind="spin", axis="x", limit=360.0):
                turned_wheel(p, side, (side * outer, y, radius), profile or white_wall(radius, width), n)
        lathe(p, "metal_dark", [(-outer + width * 0.6, 0.045), (outer - width * 0.6, 0.045)], centre=(y, radius), axis="x", n=6)
        half, reach = outer - width - 0.06, radius * 1.15                   # a dark box between the wheels, as inner fenders close the arch
        p.box("metal_dark", (0, y, (radius + roof) / 2), (2 * half, 2 * reach, roof + 0.06 - radius))


# ===== Trim =========================================================================================================
def round_lamp(p, colour, at, radius, deep, rim=CHROME, n=8):
    """A lamp in a bright ring, facing -Y (`deep` above 0) or +Y (below)."""
    x, y, z = at
    lathe(p, rim, [(y + deep, radius * 1.22), (y, radius * 1.22)], centre=(x, z), axis="y", n=n)
    lathe(p, colour, [(y + deep * 0.3, radius), (y - deep * 0.2, radius * 0.96), (y - deep * 0.45, radius * 0.5)], centre=(x, z), axis="y", n=n)


def both(points):
    """A bar's left half, from its end to the middle, and the right half after it."""
    return list(points) + [(-x, y, z) for x, y, z in reversed(points) if abs(x) > 1e-6]


def mirrors(p, x, y, z, colour=CHROME):
    for side in SIDES:
        sweep(p, colour, [(side * x, y, z), (side * (x + 0.07), y, z + 0.10)], 0.010, n=3)
        p.box(colour, (side * (x + 0.09), y, z + 0.125), (0.11, 0.035, 0.075))


def light(p, part, at, colour, reach, intensity=0.05):
    """The marker of a light in a part of kind "lamp": faint for trim, 1.0 for what lights a street."""
    p.emit("light", part, pos=at, colour=colour, range=reach, intensity=intensity, flicker=False, when="on", shape="point", part=part, shine=hol.SHINE)
    p.trait("power", "blackout")
