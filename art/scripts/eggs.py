"""Two vehicles to hide in a city as easter eggs: a flying coupe with a clock ring round its tail, and an old ambulance somebody filled with odd
instruments (docs/assets/briefs/eggs.md).

Run through tools/build_site_assets.py, group "eggs". Winks at a kind of film car, not copies: own shapes, colors and gear, no names, badges or
plates. The front faces -Y.

Parts of the coupe (x across, y back, z up, m): hull 1.90 x 4.40, belly at 0.84, on two skids; canopy on its deck at 1.30; ring, 1.20 in radius
about (0, 1.30, 1.34), on two arms from the hull's sides; two drums, 0.24 in radius, in its tail at x = +-0.44, z = 1.16.
Parts of the ambulance: body 1.94 x 5.86, wheels 0.37 at y = -1.96 and 1.72; house on its belt at 0.96, roof at 1.86; rack on the roof, its floor at
1.95; on the rack, front to back: two beacons, listening horn and gauge box, tank and ladder side by side, hose reel, telescope.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import era_shapes as era
import fresh_lib as lib
from era_shapes import AMBER, BLACK, BOTTOM, CHROME, DARK, END, GLASS, LAMP, MIDDLE, PILLAR, REAR, SCREEN, SIDES, WHITE, WINDOW, both
from fresh_lib import Prop, block, lathe, rod, sweep

CYAN, VIOLET, COPPER, BRASS, STEEL, PANE = "glow_cyan", "glow_violet", "copper", "gold", "metal_dark", "screen"
CREAM, GREEN, WOOD, HOSE = "enamel_cream", "roof_green", "wood_light", "barn_red"
SEAM = 0.012

PIECES, piece = lib.registry()


def turn(radius, angle, middle):
    """A point on an upright circle across the car: `angle` from the top, clockwise seen from behind."""
    x, y, z = middle
    return (x + radius * sin(angle), y, z + radius * cos(angle))


# ===== The coupe that is early =======================================================================================
#        y     low   w     waist w, z    line w, z     deck w, z     middle
HULL = [(-2.20, 0.98, 0.56, 0.68, 1.03, 0.676, 1.065, 0.54, 1.09, 1.10), (-1.80, 0.87, 0.72, 0.88, 1.06, 0.876, 1.095, 0.68, 1.16, 1.18),
        (-0.75, 0.84, 0.76, 0.94, 1.12, 0.936, 1.155, 0.74, 1.29, 1.31), (1.20, 0.84, 0.76, 0.95, 1.16, 0.946, 1.195, 0.76, 1.38, 1.40),
        (2.20, 0.94, 0.72, 0.90, 1.18, 0.896, 1.215, 0.74, 1.40, 1.41)]
CANOPY = [(-1.00, 1.265, 0.66, 1.275, 0.62, 0.68, SCREEN), (-0.06, 1.66, 0.57, 1.74, 0.46, 0.71, WINDOW), (0.55, 1.68, 0.57, 1.77, 0.46, 0.71, PILLAR),
          (0.72, 1.67, 0.56, 1.75, 0.45, 0.71, SCREEN), (1.66, 1.385, 0.54, 1.395, 0.50, 0.60, END)]
RING, RING_AT, HOURS = 1.20, (0.0, 1.30, 1.34), 12
DRUM_X, DRUM_Z = 0.44, 1.16


def _ring():
    """Where the ring's bar runs."""
    return [turn(RING, 2 * pi * k / 24, RING_AT) for k in range(24)]


@piece("TimeCoupe")
def time_coupe():
    """A bare metal wedge that flies, with an upright ring of twelve lamps round its tail, like the face of a clock."""
    p = Prop("GV_TimeCoupe_01")

    def paint(_, k):
        if k == BOTTOM:
            return STEEL
        return CYAN if k in MIDDLE else CHROME
    era.body(p, HULL, paint, (CHROME, STEEL))
    era.cabin(p, CANOPY, 1.25, (CHROME, CHROME, PANE))
    era.screen_frame(p, CHROME, (-1.00, 0.63, 1.262), (-0.06, 0.47, 1.728), 0.018)
    sweep(p, STEEL, _ring(), 0.060, n=6, closed=True)
    for hour in range(HOURS):
        angle = 2 * pi * hour / HOURS
        inner, outer = (turn(RING + d, angle, RING_AT) for d in (-0.24 if hour % 3 == 0 else -0.14, 0.02))
        rod(p, CYAN, inner, outer, 0.042, n=4)
    for s in SIDES:
        rod(p, STEEL, (s * 0.84, 1.30, 1.17), (s * 1.19, 1.30, 1.17), 0.055, n=6)
        _drum(p, s)
        p.box("glow_white", (s * 0.44, -2.205, 1.055), (0.30, 0.05, 0.035))
        p.box(REAR, (s * 0.80, 2.205, 1.31), (0.09, 0.05, 0.10))
        for y in (-1.15, 0.45):                                            # lift plates under the belly
            lathe(p, CYAN, [(0.80, 0.17), (0.86, 0.20)], centre=(s * 0.45, y), n=8)
        _skid(p, s)
        sweep(p, COPPER, [(s * DRUM_X, 1.74, 1.37), (s * DRUM_X, 1.80, 1.435), (s * DRUM_X, 2.26, 1.455), (s * DRUM_X, 2.35, 1.36)], 0.030, n=5)      # from the deck over the tail into the drum
    block(p, BLACK, (-0.24, -2.215, 1.00), (0.24, -2.15, 1.05))
    return p


def _drum(p, s):
    """One of the two drums in the tail, wound with copper, lit at the end: where the trails of light start."""
    at = (s * DRUM_X, DRUM_Z)
    lathe(p, STEEL, [(2.10, 0.20), (2.20, 0.215), (2.52, 0.215), (2.58, 0.19)], centre=at, axis="y", n=10)
    lathe(p, VIOLET, [(2.54, 0.15), (2.60, 0.14)], centre=at, axis="y", n=10)
    for y in (2.26, 2.35, 2.44):
        lathe(p, COPPER, [(y - 0.022, 0.222), (y - 0.012, 0.240), (y + 0.012, 0.240), (y + 0.022, 0.222)], centre=at, axis="y", n=10)


def _skid(p, s):
    """A wide runner on two leaning struts."""
    bar = 0.055
    low = bar * cos(pi / 10)
    sweep(p, STEEL, [(s * 0.84, -1.62, 0.17), (s * 0.84, -1.40, low), (s * 0.84, 1.04, low)], bar, n=5)
    for y in (-1.05, 0.72):
        rod(p, STEEL, (s * 0.84, y, bar), (s * 0.56, y, 0.90), 0.048, n=5)


# ===== The ambulance with a second job ===============================================================================
#         y     low   w     waist w, z    shoulder w, z  deck w, z     middle
BODY = [(-2.86, 0.38, 0.84, 0.90, 0.66, 0.89, 0.93, 0.64, 0.91, 0.94), (-2.60, 0.28, 0.89, 0.95, 0.76, 0.94, 1.01, 0.74, 0.975, 1.01),
        (-1.20, 0.24, 0.90, 0.97, 0.79, 0.94, 1.01, 0.82, 1.01, 1.04), (1.30, 0.24, 0.90, 0.97, 0.79, 0.94, 1.01, 0.82, 1.005, 1.03),
        (2.10, 0.25, 0.90, 0.96, 0.78, 0.94, 1.08, 0.81, 0.99, 1.00), (2.86, 0.34, 0.88, 0.93, 0.74, 0.91, 1.20, 0.79, 0.97, 0.98),
        (3.00, 0.40, 0.84, 0.90, 0.72, 0.89, 1.17, 0.77, 0.93, 0.94)]
AXLES, WHEEL, ARCH, BELT = (-1.96, 1.72), 0.37, 0.765, 0.97
#         y    window z, w   roof z, w     belt w
HOUSE = [(-1.24, 1.015, 0.80, 1.03, 0.77, 0.80, SCREEN), (-0.80, 1.52, 0.73, 1.64, 0.62, 0.82, WINDOW), (-0.36, 1.60, 0.75, 1.80, 0.60, 0.82, WINDOW),
         (-0.02, 1.62, 0.76, 1.85, 0.60, 0.82, PILLAR), (0.12, 1.62, 0.76, 1.86, 0.60, 0.82, WINDOW), (1.16, 1.62, 0.76, 1.86, 0.60, 0.82, PILLAR),
         (1.30, 1.62, 0.76, 1.86, 0.60, 0.82, WINDOW), (2.30, 1.60, 0.75, 1.84, 0.60, 0.81, PILLAR), (2.46, 1.57, 0.74, 1.79, 0.59, 0.80, SCREEN),
         (2.78, 0.985, 0.77, 1.00, 0.75, 0.78, END)]
DOORS = (-1.08, 0.05, 1.23)
BEACON_Y, RACK_Y, RACK_X, RACK_Z = -0.20, (0.02, 2.24), 0.56, 1.95


@piece("OddAmbulance")
def odd_ambulance():
    """A long ambulance of the 1950s, cream and green, with a rack of homemade instruments on its roof."""
    p = Prop("GV_OddAmbulance_01")
    edges = [y + d for y in DOORS for d in (-SEAM / 2, SEAM / 2)]

    def paint(y, k):
        if k == BOTTOM:
            return DARK
        if any(abs(y - at) < SEAM / 2 for at in DOORS) and k in (*era.LOWER, *MIDDLE):
            return BLACK
        return GREEN if k in MIDDLE else CREAM
    era.body(p, era.with_cuts(era.with_arches(BODY, AXLES, WHEEL, ARCH), edges), paint, (CREAM, CREAM))
    era.cabin(p, HOUSE, BELT, (CREAM, CREAM, GLASS))
    for low, high in ((HOUSE[0], HOUSE[1]), (HOUSE[-1], HOUSE[-2])):
        era.screen_frame(p, CREAM, (low[0], low[4], low[3] - 0.005), (high[0], high[4], high[3] - 0.012))
    era.wheels(p, AXLES, WHEEL, 0.945, 0.20, (ARCH, ARCH))
    _front(p)
    _back(p)
    era.mirrors(p, 0.90, -0.98, 0.99)
    for s in SIDES:
        for y in (-0.06, 1.12):
            p.box(CHROME, (s * 0.955, y - 0.06, 0.925), (0.030, 0.15, 0.022))
    _rack(p)
    _gear(p)
    return p


def _front(p):
    p.box(BLACK, (0, -2.86, 0.70), (1.00, 0.05, 0.26))
    sweep(p, CHROME, [(0.51, -2.885, 0.57), (0.51, -2.885, 0.84), (-0.51, -2.885, 0.84), (-0.51, -2.885, 0.57)], 0.022, n=4, closed=True)
    for x in (-0.34, -0.17, 0.0, 0.17, 0.34):                               # upright bars
        sweep(p, CHROME, [(x, -2.888, 0.57), (x, -2.888, 0.84)], 0.014, n=4)
    for s in SIDES:
        era.round_lamp(p, LAMP, (s * 0.735, -2.895, 0.79), 0.105, 0.09)
        p.box(AMBER, (s * 0.735, -2.87, 0.61), (0.15, 0.05, 0.05))
        rod(p, STEEL, (s * 0.55, -2.70, 0.45), (s * 0.55, -2.94, 0.47), 0.03, n=4)
    sweep(p, CHROME, both([(0.965, -2.55, 0.47), (0.93, -2.84, 0.47), (0.70, -2.94, 0.47), (0.0, -2.98, 0.47)]), 0.072, n=4)
    rod(p, CHROME, (0.0, -2.25, 1.00), (0.0, -2.25, 1.12), 0.045, n=6)     # a siren on a foot, its mouth to the front
    lathe(p, CHROME, [(-2.46, 0.085), (-2.44, 0.115), (-2.28, 0.110), (-2.12, 0.070), (-2.06, 0.020)], centre=(0.0, 1.17), axis="y", n=10)
    lathe(p, REAR, [(-2.475, 0.060), (-2.45, 0.080)], centre=(0.0, 1.17), axis="y", n=10)


def _back(p):
    for s in SIDES:
        lathe(p, CHROME, [(2.95, 0.082), (3.025, 0.082)], centre=(s * 0.815, 1.02), axis="y", n=8)
        lathe(p, REAR, [(3.01, 0.066), (3.06, 0.058), (3.13, 0.014)], centre=(s * 0.815, 1.02), axis="y", n=8)
        era.round_lamp(p, WHITE, (s * 0.805, 3.015, 0.80), 0.050, -0.06)
        rod(p, STEEL, (s * 0.55, 2.85, 0.48), (s * 0.55, 3.09, 0.49), 0.03, n=4)
    sweep(p, CHROME, both([(0.965, 2.67, 0.49), (0.93, 2.99, 0.49), (0.70, 3.10, 0.49), (0.0, 3.13, 0.49)]), 0.072, n=4)
    p.box(CHROME, (0, 3.00, 0.84), (0.24, 0.05, 0.03))


def _rack(p):
    """Two rails on feet with slats across, and two beacons before it."""
    for s in SIDES:
        rod(p, CHROME, (s * RACK_X, RACK_Y[0], RACK_Z), (s * RACK_X, RACK_Y[1], RACK_Z), 0.022, n=5)
        for y in (0.14, 1.13, 2.12):
            rod(p, CHROME, (s * RACK_X, y, 1.80), (s * RACK_X, y, RACK_Z), 0.018, n=4)
        lathe(p, CHROME, [(1.80, 0.085), (1.88, 0.085)], centre=(s * 0.40, BEACON_Y), n=8)
        lathe(p, AMBER, [(1.87, 0.070), (1.98, 0.065), (2.02, 0.030)], centre=(s * 0.40, BEACON_Y), n=8)
    for k in range(7):
        y = RACK_Y[0] + 0.06 + k * (RACK_Y[1] - RACK_Y[0] - 0.12) / 6
        rod(p, CHROME, (-RACK_X, y, RACK_Z), (RACK_X, y, RACK_Z), 0.016, n=4)


def _gear(p):
    """What is tied to the rack."""
    floor = RACK_Z
    block(p, WOOD, (0.06, 0.10, floor), (0.50, 0.52, floor + 0.26), cut=0.02)                   # gauge box with a brass listening horn
    for x in (0.18, 0.38):
        lathe(p, WHITE, [(0.085, 0.07), (0.115, 0.07)], centre=(x, floor + 0.15), axis="y", n=8)
    sweep(p, BRASS, [(-0.24, 0.43, floor - 0.01), (-0.24, 0.43, floor + 0.22), (-0.24, 0.36, floor + 0.34), (-0.24, 0.16, floor + 0.36)], [0.035, 0.035, 0.045, 0.07], n=7)
    lathe(p, BRASS, [(-0.09, 0.25), (-0.06, 0.24), (0.04, 0.13), (0.20, 0.06)], centre=(-0.24, floor + 0.36), axis="y", n=10)
    lathe(p, BLACK, [(-0.096, 0.215), (-0.07, 0.215)], centre=(-0.24, floor + 0.36), axis="y", n=10)      # the dark of its mouth
    lathe(p, COPPER, [(0.66, 0.06), (0.72, 0.15), (1.52, 0.15), (1.58, 0.06)], centre=(0.30, floor + 0.14), axis="y", n=8)      # tank
    for y in (0.86, 1.38):
        lathe(p, STEEL, [(y - 0.03, 0.158), (y + 0.03, 0.158)], centre=(0.30, floor + 0.14), axis="y", n=8)
    sweep(p, HOSE, [(0.30, 1.54, floor + 0.14), (0.28, 1.68, floor + 0.20), (0.24, 1.88, floor + 0.17)], 0.028, n=5)
    for x in (-0.46, -0.14):                                                # ladder
        rod(p, WOOD, (x, 0.62, floor + 0.025), (x, 2.38, floor + 0.025), 0.030, n=4)
    for k in range(6):
        y = 0.76 + 0.30 * k
        rod(p, WOOD, (-0.46, y, floor + 0.025), (-0.14, y, floor + 0.025), 0.018, n=4)
    for x in (0.07, 0.43):                                                  # hose reel, its cheeks between two slats
        lathe(p, STEEL, [(x - 0.015, 0.21), (x + 0.015, 0.21)], centre=(2.005, floor + 0.128), axis="x", n=10)
    turns = [(0.08 + 0.0425 * k, 0.175 if k % 2 else 0.140) for k in range(9)]
    lathe(p, HOSE, turns, centre=(2.005, floor + 0.128), axis="x", n=9)
    rod(p, STEEL, (-0.30, 1.83, floor - 0.01), (-0.30, 1.83, floor + 0.34), 0.030, n=6)                 # telescope on a post
    rod(p, WHITE, (-0.30, 2.13, floor + 0.26), (-0.30, 1.55, floor + 0.48), 0.060, n=8)
    rod(p, BRASS, (-0.30, 1.61, floor + 0.457), (-0.30, 1.49, floor + 0.503), 0.074, n=8)
    rod(p, STEEL, (0.50, 2.18, RACK_Z), (0.52, 2.30, RACK_Z + 0.95), 0.009, n=3)                 # aerial
    lathe(p, AMBER, [(RACK_Z + 0.92, 0.010), (RACK_Z + 0.95, 0.030), (RACK_Z + 0.98, 0.010)], centre=(0.52, 2.30), n=6)


if __name__ == "__main__":
    lib.run(PIECES, "Vehicles/Eggs")
