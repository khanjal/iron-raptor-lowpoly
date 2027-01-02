"""Boats of a neon future: a ferry on foils, a barge that steers itself, a junk with lit sails and a water taxi, near and far (docs/assets/briefs/boats.md).

Run through tools/build_site_assets.py, group "boats_neon". Own designs, from no film or game. The front faces -Y, the water is at 0."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
from boat_kit import both_sides, end_windows, house, hull, lamps_of_way, side_windows, slanted_pane
from traffic_kit import SIDES, block, pair, picture, rod, strip, sweep

PIECES, _piece = lib.registry()
CYAN, VIOLET, AMBER, WARM, RED_LIGHT = "glow_cyan", "glow_violet", "glow_amber", "glow_warm", "glow_red"
SHELL, GREY, WHITE, STEEL, PANE, RED, ORANGE, TEAL, WOOD, PURPLE = ("alien_dark", "office_grey", "enamel_white", "metal_dark", "screen", "cloth_red", "basket_orange", "trailer_teal",
                                                                    "wood_dark", "alien_violet")


def _edge(p, far, colour, rows, drop=0.10, out=0.02, radius=0.045):
    """A line of light round a hull, just under its edge. rows as for `hull`."""
    sweep(p, colour, both_sides([(x + out, y, h - drop) for y, x, h in rows]), radius, n=3 if far else 4)


@pair(PIECES, "FoilFerry", "GV_FoilFerry_Neon")
def foil_ferry(p, far):
    """A ferry that stands out of the water on foils: a slim body with one long window, two legs in front and two behind."""
    body = [(-10.8, 0.7, 0.35, 2.45), (-9.2, 1.9, 0.10, 2.70), (-6.5, 2.7, 0.0, 2.9), (8.6, 2.8, 0.0, 2.95), (10.6, 2.4, 0.30, 2.85)]
    lib.skin(p, WHITE, [[(w * 0.62, y, 1.55 + lift), (w, y, 2.2 + lift * 0.5), (w, y, top), (-w, y, top), (-w, y, 2.2 + lift * 0.5), (-w * 0.62, y, 1.55 + lift)] for y, w, lift, top in body])
    cabin = [(-8.6, 1.7, 2.66, 1.6, 2.72), (-6.0, 2.3, 2.80, 1.9, 4.50), (7.2, 2.4, 2.90, 2.0, 4.70), (8.8, 2.3, 2.90, 1.9, 3.4)]
    lib.skin(p, WHITE, [[(w0, y, z0), (-w0, y, z0), (-w1, y, z1), (w1, y, z1)] for y, w0, z0, w1, z1 in cabin])
    side_windows(p, far, WHITE, (-5.6, 5.5), (3.15, 4.20), 4, 0.20, PANE)
    slanted_pane(p, (1.42, -8.1, 3.062), (1.68, -6.25, 4.329))
    _edge(p, far, CYAN, [(y, w, top) for y, w, _, top in body], 0.16)
    for s in SIDES:
        for y, x in ((-6.2, 1.5), (7.0, 1.7)):
            lib.skin(p, STEEL, [[(s * x - 0.09, y + a, z), (s * x + 0.09, y + a, z), (s * x + 0.09, y + b, z), (s * x - 0.09, y + b, z)] for z, a, b in ((0.0, 0.20, 0.95), (1.80, -0.35, 0.95))])
    for y in (-6.0, 7.2):                                                       # the foils, just under the surface's edge
        block(p, STEEL, (-2.6, y, 0.0), (2.6, y + 0.75, 0.10))
    lamps_of_way(p, 1.72, -5.7, 4.55, 0.14)
    block(p, WARM, (-0.5, -10.85, 2.15), (0.5, -10.70, 2.25))
    block(p, RED_LIGHT, (-1.8, 10.5, 2.55), (1.8, 10.66, 2.65))
    block(p, SHELL, (-1.2, 1.0, 4.55), (1.2, 5.0, 4.86), cut=0.0 if far else 0.06)
    if far:
        return p
    for s in SIDES:
        rod(p, STEEL, (s * 1.0, 5.6, 4.6), (s * 1.0, 6.1, 5.5), 0.04, n=4)
    rod(p, STEEL, (-1.0, 6.1, 5.5), (1.0, 6.1, 5.5), 0.04, n=4)
    picture(p, WHITE, SHELL, strip(5.95, 6.80, 3.0, 4.28))                      # a door on each side
    block(p, CYAN, (-1.0, 3.0, 4.85), (1.0, 3.08, 4.90))
    return p


@pair(PIECES, "NeonBarge", "GV_Barge_Neon")
def barge(p, far):
    """A barge without a crew: lit boxes on a flat hull, a mast of sensors in front, two engine pods behind."""
    rows = [(-22.0, 1.8, 2.1), (-19.0, 4.4, 1.9), (-15.0, 5.0, 1.8), (20.0, 5.0, 1.8), (22.0, 4.4, 1.9)]
    hull(p, (SHELL, GREY, SHELL), rows, flare=0.10)
    _edge(p, far, CYAN, rows, 0.22, 0.03, 0.07)
    lamps_of_way(p, 3.9, -18.2, 1.97, 0.22)
    boxes = ((-13.4, -4.6, 2, TEAL, VIOLET), (-13.4, 0.1, 1, ORANGE, AMBER), (-3.0, -4.6, 1, PURPLE, CYAN), (-3.0, 0.1, 2, "siding_grey", CYAN), (7.4, -4.6, 2, ORANGE, AMBER), (7.4, 0.1, 2, TEAL, VIOLET))
    for y, x, high, colour, light in boxes:
        block(p, colour, (x, y, 1.78), (x + 4.5, y + 9.8, 1.78 + 2.7 * high), cut=0.0 if far else 0.12)
        for level in range(high):
            z = 1.78 + 2.7 * level + 1.9
            picture(p, colour, light, strip(y + 0.8, y + 9.0, z, z + 0.22))
    rod(p, STEEL, (0, -18.0, 1.8), (0, -18.0, 7.2), 0.14, n=4 if far else 6)
    block(p, SHELL, (-0.6, -18.4, 7.1), (0.6, -17.6, 7.7))
    block(p, WARM, (-0.45, -18.46, 7.3), (0.45, -18.38, 7.5))
    for s in SIDES:
        block(p, SHELL, (s * 2.8 - 1.1, 18.4, 1.78), (s * 2.8 + 1.1, 21.0, 3.3), cut=0.0 if far else 0.2)
        block(p, RED_LIGHT, (s * 2.8 - 0.8, 20.95, 2.6), (s * 2.8 + 0.8, 21.06, 2.75))
    if far:
        return p
    for z in (4.0, 5.4):
        rod(p, STEEL, (-0.8, -18.0, z), (0.8, -18.0, z), 0.05, n=4)
    for s in SIDES:
        for y in (-16.4, 17.4):
            rod(p, STEEL, (s * 4.2, y, 1.75), (s * 4.2, y, 2.4), 0.18, n=6)
        sweep(p, STEEL, [(s * 0.05, -17.95, 6.9), (s * 2.4, -14.6, 1.8)], 0.03, n=3)
    return p


def _sail(p, far, y, foot, tall, wide, x=0.0):
    """A fan of a sail on a mast: panels between battens, each batten a line of light. y = the mast."""
    rod(p, WOOD, (x, y, 1.3), (x, y, foot + tall + 0.5), 0.13, n=4 if far else 6)
    count = 4 if far else 6
    edge = [(y - wide * 0.24 * (1 - 0.25 * t), y + wide * 0.76 * (1 - 0.45 * t * t), foot + tall * t + 0.10 * tall * t) for t in [k / count for k in range(count + 1)]]
    fall = tall * 0.12
    ring = [(a, z - fall * t) for (a, b, z), t in zip(edge, [k / count for k in range(count + 1)])] + [(b, z) for a, b, z in reversed(edge)]
    lib.prism(p, RED, ring, x - 0.045, x + 0.045, plane="x")
    for k, (a, b, z) in enumerate(edge):
        rod(p, AMBER, (x, a - 0.1, z - fall * k / count), (x, b + 0.1, z), 0.085, n=4)


@pair(PIECES, "NeonJunk", "GV_Junk_Neon")
def junk(p, far):
    """A junk: a high stern, three sails like fans whose battens glow, lanterns, a cabin with lit windows. It is a place to eat."""
    rows = [(-10.5, 1.1, 2.9), (-9.0, 2.0, 2.35), (-5.0, 2.8, 1.8), (3.0, 3.0, 1.7), (7.5, 2.7, 2.1), (10.5, 2.3, 2.9)]
    hull(p, (SHELL, WOOD, "wood_light"), rows, flare=0.22, rail=0.55)
    _edge(p, far, VIOLET, [(y, x, h + 0.5) for y, x, h in rows], 0.35, 0.03, 0.06)
    house(p, WOOD, 2.0, (4.4, 9.6), (1.9, 4.7), RED, 0.35)
    side_windows(p, far, WOOD, (4.8, 9.2), (3.55, 4.30), 4, 0.25, WARM)
    end_windows(p, far, WOOD, 1.6, (3.55, 4.30), 3, "b", glass=WARM)
    lamps_of_way(p, 1.92, -8.95, 2.94, 0.15)
    _sail(p, far, -6.8, 3.4, 5.0, 3.6)
    _sail(p, far, -0.6, 3.6, 8.6, 6.0)
    _sail(p, far, 7.4, 5.9, 4.0, 3.0)
    if far:
        return p
    block(p, SHELL, (-0.5, 4.34, 1.75), (0.5, 4.44, 3.9))                       # the door of the cabin
    for s in SIDES:
        for y in (-3.6, -1.2, 1.2, 3.4):
            rod(p, WOOD, (s * 2.56, y, 1.65), (s * 2.56, y, 3.5), 0.05, n=4)
            lib.lathe(p, AMBER, [(3.45, 0.06), (3.52, 0.17), (3.80, 0.17), (3.88, 0.06)], centre=(s * 2.56, y), n=6)
        for y in (-2.6, 0.9):                                                   # tables on the deck
            block(p, "wood_light", (s * 1.5 - 0.5, y, 2.35), (s * 1.5 + 0.5, y + 1.2, 2.43))
            rod(p, WOOD, (s * 1.5, y + 0.6, 1.7), (s * 1.5, y + 0.6, 2.36), 0.07, n=4)
    return p


@pair(PIECES, "NeonWaterTaxi", "GV_WaterTaxi_Neon")
def water_taxi(p, far):
    """A water taxi: a wedge with a glass canopy over four seats, two floats at its sides, a lit sign."""
    lib.skin(p, "paint_yellow", [[(w * 0.7, y, z0), (w, y, z1), (w * 0.9, y, z2), (-w * 0.9, y, z2), (-w, y, z1), (-w * 0.7, y, z0)]
                                 for y, w, z0, z1, z2 in ((-3.9, 0.35, 0.50, 0.70, 0.82), (-2.6, 0.95, 0.0, 0.62, 1.05), (2.6, 1.15, 0.0, 0.66, 1.15), (3.6, 0.95, 0.15, 0.70, 1.05))])
    canopy = [(-2.5, 0.80, 1.00, 0.72, 1.06), (-1.2, 0.92, 1.06, 0.64, 2.00), (1.5, 0.98, 1.08, 0.68, 2.06), (2.5, 0.90, 1.08, 0.80, 1.16)]
    lib.skin(p, PANE, [[(w0, y, z0), (-w0, y, z0), (-w1, y, z1), (w1, y, z1)] for y, w0, z0, w1, z1 in canopy])
    block(p, "paint_yellow", (-0.70, -0.9, 1.98), (0.70, 1.4, 2.12), cut=0.0 if far else 0.04)
    for s in SIDES:
        lib.tube(p, SHELL, "y", [(-3.0, 0.06, 0.06, s * 1.55, 0.32), (-2.2, 0.30, 0.24, s * 1.55, 0.24), (2.6, 0.30, 0.24, s * 1.55, 0.24), (3.2, 0.16, 0.14, s * 1.55, 0.30)], n=6 if far else 8, phase=0.0)
        for y in (-1.5, 1.7):
            rod(p, STEEL, (s * 0.85, y, 0.72), (s * 1.50, y, 0.38), 0.08, n=4)
        rod(p, VIOLET, (s * 1.11, -2.2, 0.66), (s * 1.16, 2.5, 0.70), 0.03, n=3)
    lamps_of_way(p, 0.6, -2.58, 1.08, 0.08)
    block(p, AMBER, (-0.40, 0.0, 2.10), (0.40, 0.18, 2.32))
    block(p, WARM, (-0.28, -3.93, 0.66), (0.28, -3.80, 0.74))
    block(p, RED_LIGHT, (-0.65, 3.50, 0.84), (0.65, 3.64, 0.91))
    if far:
        return p
    sweep(p, "paint_yellow", [(0.92, -1.22, 1.06), (0.65, -1.20, 2.01), (-0.65, -1.20, 2.01), (-0.92, -1.22, 1.06)], 0.03, n=4)
    lib.lathe(p, CYAN, [(3.55, 0.13), (3.72, 0.12)], centre=(0, 0.50), axis="y", n=8)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Vehicles/Boats")
