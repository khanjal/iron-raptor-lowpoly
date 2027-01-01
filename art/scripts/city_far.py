"""Traffic, boats and an airliner for the view out of a high window: models of a few hundred triangles at most, seen from 30 m and more.

Run:  blender --python art/scripts/city_far.py
Sizes and parts are in docs/assets/briefs/city-view.md. Each road model with a near one (sedan, taxi, van, pickup) keeps its outline and its
average colour (tests/farlod.py); the bus, the box truck, the boats and the airliner are only made for far off. One mesh each, nothing moves.
Windows are solid dark swatches: nothing is behind them. The boats are cut off at the waterline, which is at the origin's height.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_inlay as inlay
import fresh_lib as lib
from fresh_lib import Prop
from mathutils import Vector

PIECES, piece = lib.registry()
GLASS, PANE, TYRE, DARK, TRIM, WHITE = "screen", "glass", "rubber", "office_dark", "metal_galv", "enamel_white"
LAMP, REAR = "glow_warm", "glow_red"
SUNK = 0.03                          # how far a cabin or a wheel's hub goes into what carries it
HUB = 0.42                           # a hub's share of its wheel
BOTTOM, RIGHT, TOP, LEFT = range(4)  # the sides of a section, as `section` lists its corners


def section(y, low, high, half_low, half_high=None):
    """A four-cornered cross-section at `y`, in the order that makes `hull` look outward from front (-Y) to back."""
    half_high = half_low if half_high is None else half_high
    return [(half_low, y, low), (-half_low, y, low), (-half_high, y, high), (half_high, y, high)]


def hull(p, sections, paint, caps):
    """A closed body through sections from front to back. paint(band, side) is a colour; side is TOP, LEFT, BOTTOM or RIGHT."""
    inlay.shell(p, sections, paint, caps)


def wheels(p, axles, radius, outer, width, hub=TRIM):
    """Eight-sided wheels on both sides of each axle, their outer faces at `outer` from the middle, with a hub in the face."""
    reach = radius / cos(pi / 8)                                           # to the corners, so that a flat side is on the road
    for y in axles:
        for side in (-1, 1):
            rim = [(side * outer, y + reach * cos(pi * (k + 0.5) / 4), radius + reach * sin(pi * (k + 0.5) / 4)) for k in range(8)]
            core = [Vector((x, y + (b - y) * HUB, radius + (c - radius) * HUB)) for x, b, c in rim]
            back = [Vector((x - side * width, b, c)) for x, b, c in rim]
            rings = [back, rim, core] if side > 0 else [back[::-1], rim[::-1], core[::-1]]
            inlay.shell(p, rings, lambda band, k: TYRE, (TYRE, hub))


def lamps(p, colour, y, z, half, size):
    """A pair of lamps, 2 cm proud of the body at `y`."""
    for side in (-1, 1):
        p.box(colour, (side * half, y, z), (size[0], 0.04, size[1]))


def cabin(p, colour, stations, belt, glass=PANE):
    """A cabin standing on the belt line. stations = (y, roof height, half-width at the belt, half-width at the roof, what follows it):
    "glass" a slanted screen and its sides, "window" side windows under the roof, "post" a pillar."""
    rings = [section(y, belt - SUNK, top, low, high) for y, top, low, high, _ in stations]
    kinds = [kind for *_, kind in stations]

    def paint(band, side):
        if side == BOTTOM:
            return DARK
        if side == TOP:
            return glass if kinds[band] == "glass" else colour
        return "black" if kinds[band] == "post" else glass
    hull(p, rings, paint, (colour, colour))


def car(name, colour, trim):
    """The sedan's body and cabin, shared by the sedan and the taxi; `trim` is the stripe along the doors, or None."""
    p = Prop(name)
    low = ((-2.42, 0.34, 0.62, 0.90), (-2.20, 0.22, 0.66, 0.92), (-1.20, 0.17, 0.68, 0.93), (1.30, 0.17, 0.68, 0.93), (2.20, 0.24, 0.68, 0.92),
           (2.44, 0.34, 0.66, 0.90))
    hull(p, [section(y, z0, z1, w) for y, z0, z1, w in low], lambda band, side: DARK if side == BOTTOM else colour, (colour, colour))
    high = ((-2.40, 0.90, 0.89), (-0.85, 0.985, 0.92), (1.45, 0.985, 0.92), (2.36, 0.97, 0.89))
    waist = trim or colour
    hull(p, [section(y, 0.645, z, w) for y, z, w in high], lambda band, side: waist if band == 1 and side in (LEFT, RIGHT) else colour,
         (colour, colour))
    cabin(p, colour, ((-0.93, 1.02, 0.84, 0.82, "glass"), (-0.42, 1.46, 0.84, 0.72, "window"), (0.16, 1.50, 0.85, 0.72, "post"),
                      (0.28, 1.50, 0.85, 0.72, "window"), (0.96, 1.48, 0.84, 0.71, "glass"), (1.50, 1.02, 0.83, 0.80, "glass")), 0.985)
    for side in (-1, 1):                                                   # black sills between the wheels
        p.box("black", (side * 0.90, 0, 0.255), (0.08, 1.96, 0.25))
    for y in (-2.43, 2.43):
        p.box(TRIM, (0, y, 0.45), (1.84, 0.10, 0.15))
    p.box("black", (0, -2.405, 0.76), (0.72, 0.04, 0.16))
    lamps(p, LAMP, -2.405, 0.76, 0.68, (0.34, 0.13))
    lamps(p, REAR, 2.372, 0.80, 0.68, (0.34, 0.13))
    wheels(p, (-1.43, 1.38), 0.35, 0.945, 0.24)
    return p


@piece("SedanFar_01")
def sedan():
    return car("GV_SedanFar_01", "truck_blue", None)


@piece("TaxiFar_01")
def taxi():
    p = car("GV_TaxiFar_01", "paint_yellow", None)
    p.box("label_white", (0, 0.22, 1.60), (0.56, 0.24, 0.24), taper=0.8)
    for side in (-1, 1):                                                    # the row of black checks along the doors
        for k in range(7):
            p.box("black", (side * 0.923, -0.78 + 0.34 * k, 0.72), (0.04, 0.17, 0.12))
    return p


@piece("VanFar_01")
def van():
    p = Prop("GV_VanFar_01")
    body = "fabric_brown"
    cargo = ((-1.00, 0.25, 2.24, 0.98), (2.70, 0.25, 2.26, 0.98))
    hull(p, [section(*s) for s in cargo], lambda band, side: DARK if side == BOTTOM else body, (body, body))
    nose = ((-2.72, 0.36, 1.18, 0.93), (-2.20, 0.25, 1.30, 0.97), (-0.97, 0.25, 1.30, 0.97))
    hull(p, [section(*s) for s in nose], lambda band, side: DARK if side == BOTTOM else body, (body, body))
    cabin(p, body, ((-2.04, 1.34, 0.95, 0.94, "glass"), (-1.36, 2.18, 0.95, 0.86, "window"), (-0.97, 2.22, 0.95, 0.88, "window")), 1.30)
    p.box(TRIM, (0, -2.78, 0.52), (1.96, 0.16, 0.24))
    p.box(TRIM, (0, 2.78, 0.33), (1.90, 0.20, 0.12))
    p.box("black", (0, -2.73, 0.92), (0.90, 0.04, 0.26))
    lamps(p, LAMP, -2.73, 0.92, 0.72, (0.30, 0.20))
    lamps(p, REAR, 2.71, 0.95, 0.86, (0.14, 0.34))
    wheels(p, (-1.72, 1.72), 0.37, 1.02, 0.26)
    return p


@piece("PickupFar_01")
def pickup():
    p = Prop("GV_PickupFar_01")
    body = "truck_blue"
    hull(p, [section(y, z0, z1, w) for y, z0, z1, w in ((-2.66, 0.42, 1.17, 0.93), (-2.20, 0.28, 1.235, 0.96), (1.12, 0.26, 1.235, 0.97))],
         lambda band, side: DARK if side == BOTTOM else body, (body, body))
    p.box(body, (0, 1.90, 0.52), (1.90, 1.62, 0.52))                       # the bed: a floor and three walls round an open box
    for side in (-1, 1):
        p.box(body, (side * 0.92, 1.90, 0.86), (0.10, 1.62, 0.80))
    p.box(body, (0, 2.66, 0.86), (1.94, 0.10, 0.80))
    p.box("black", (0, 1.86, 0.80), (1.74, 1.48, 0.05))
    cabin(p, body, ((-1.02, 1.28, 0.93, 0.92, "glass"), (-0.60, 1.79, 0.93, 0.82, "window"), (0.16, 1.82, 0.93, 0.82, "post"),
                    (0.28, 1.82, 0.93, 0.82, "window"), (0.98, 1.80, 0.93, 0.82, "post"), (1.10, 1.78, 0.93, 0.82, "post")), 1.235)
    for side in (-1, 1):
        p.box("black", (side * 0.95, 0.02, 0.37), (0.10, 2.60, 0.25))
        p.box("black", (side * 0.92, 1.90, 1.285), (0.12, 1.61, 0.05))     # rail caps of the bed
    p.box(TRIM, (0, -2.74, 0.60), (1.94, 0.18, 0.20))
    p.box("black", (0, 2.72, 1.02), (1.30, 0.03, 0.22))
    p.box(TRIM, (0, 2.79, 0.55), (1.94, 0.16, 0.16))
    p.box(TRIM, (0, -2.67, 0.95), (1.14, 0.04, 0.38))
    p.box("black", (0, -2.68, 0.95), (1.00, 0.05, 0.22))
    lamps(p, LAMP, -2.67, 0.95, 0.72, (0.28, 0.20))
    lamps(p, REAR, 2.72, 1.00, 0.88, (0.12, 0.34))
    wheels(p, (-1.74, 1.77), 0.40, 1.03, 0.26)
    return p


def panes(p, x, doors, windows):
    """Openings on one long side of the bus at `x`: each a dark pane 1 cm proud, doors from the floor up and windows from the belt."""
    for y0, y1 in windows:
        p.box(GLASS, (x, (y0 + y1) / 2, 1.96), (0.03, y1 - y0, 0.98))
    for y0, y1 in doors:
        p.box(GLASS, (x, (y0 + y1) / 2, 1.42), (0.03, y1 - y0, 2.06))


@piece("CityBusFar_01")
def city_bus():
    """A 12 m low-floor bus. It keeps to the right of the road, so its doors are on its right (-X as it faces -Y)."""
    p = Prop("GV_CityBusFar_01")
    body, band = WHITE, "trailer_teal"
    hull(p, [section(y, 0.30, 1.30, w) for y, w in ((-5.98, 1.22), (-5.80, 1.275), (5.98, 1.275))],
         lambda b, side: DARK if side == BOTTOM else band, (band, band))
    hull(p, [section(y, 1.30, z, w, w - 0.04) for y, z, w in ((-5.98, 2.86, 1.22), (-5.80, 2.98, 1.275), (5.80, 2.98, 1.275), (5.98, 2.90, 1.24))],
         lambda b, side: body, (body, body))
    p.box(GLASS, (0, -5.985, 1.92), (2.20, 0.05, 1.20))                    # windscreen, with the lit destination board over it
    p.box("glow_amber", (0, -5.97, 2.68), (1.60, 0.04, 0.22))
    p.box(GLASS, (0, 5.985, 2.20), (1.90, 0.04, 0.70))
    doors = ((-5.35, -4.25), (0.30, 1.55))
    panes(p, -1.265, doors, ((-4.05, -2.75), (-2.65, -1.30), (-1.20, 0.10), (1.75, 3.05), (3.15, 4.50)))
    panes(p, 1.265, (), ((-5.45, -4.15), (-4.05, -2.75), (-2.65, -1.30), (-1.20, 0.10), (0.20, 1.55), (1.75, 3.05), (3.15, 4.50)))
    p.box(TRIM, (0, 2.60, 3.06), (1.70, 2.60, 0.20), taper=0.9)            # cooling unit on the roof
    lamps(p, LAMP, -5.99, 0.78, 0.92, (0.34, 0.20))
    lamps(p, REAR, 5.99, 1.10, 1.06, (0.16, 0.44))
    wheels(p, (-3.35, 2.75), 0.48, 1.285, 0.30)
    return p


@piece("BoxTruckFar_01")
def box_truck():
    p = Prop("GV_BoxTruckFar_01")
    cab, box = "cloth_red", WHITE
    hull(p, [section(*s) for s in ((-3.62, 0.48, 1.34, 1.00), (-3.45, 0.40, 1.42, 1.04), (-1.80, 0.40, 1.42, 1.04))],
         lambda b, side: DARK if side == BOTTOM else cab, (cab, cab))
    cabin(p, cab, ((-3.44, 1.46, 1.01, 1.00, "glass"), (-2.96, 2.30, 1.01, 0.90, "window"), (-2.20, 2.38, 1.01, 0.90, "post"),
                   (-1.80, 2.38, 1.01, 0.90, "post")), 1.42)
    p.box(DARK, (0, 0.95, 0.74), (1.10, 5.59, 0.30))                       # chassis
    p.box(box, (0, 1.06, 2.13), (2.44, 5.40, 2.50))
    p.box("truck_blue", (0, 1.06, 1.20), (2.47, 5.42, 0.34))               # the firm's stripe round the box, no name on it
    p.box(TRIM, (0, 3.80, 0.62), (2.20, 0.12, 0.16))
    p.box(TRIM, (0, -3.68, 0.60), (2.06, 0.16, 0.26))
    p.box("black", (0, -3.63, 1.04), (1.10, 0.04, 0.34))
    lamps(p, LAMP, -3.63, 1.04, 0.80, (0.32, 0.22))
    lamps(p, REAR, 3.78, 0.98, 1.04, (0.20, 0.14))
    wheels(p, (-2.62, 2.30), 0.45, 1.10, 0.34)
    return p


def deck_line(stations, z):
    """A closed outline round a deck from (y, half-width) pairs, bow first."""
    return [(x, y, z) for y, x in stations] + [(-x, y, z) for y, x in reversed(stations)]


def boat_hull(p, colours, stations, deck, flare, boot=0.35):
    """A hull cut off at the waterline: a band of bottom paint, the sides, a deck. stations = (y, half-width at the deck), bow first."""
    line, side, top = colours
    rows = [deck_line([(y * (1 - flare * 0.25), w * (1 - flare)) for y, w in stations], 0.0),
            deck_line([(y * (1 - flare * 0.2), w * (1 - flare * 0.7)) for y, w in stations], boot), deck_line(stations, deck)]
    inlay.shell(p, rows, lambda band, k: line if band == 0 else side, (line, top))


def windows_round(p, size, centre, rows):
    """A deck house with a dark band of windows round it at each height in `rows`, 2 cm proud."""
    (w, d, h), (x, y, z) = size, centre
    p.box(WHITE, (x, y, z + h / 2), size)
    for low, tall in rows:
        p.box(GLASS, (x, y, z + low + tall / 2), (w + 0.04, d + 0.04, tall))


@piece("FerryFar_01")
def ferry():
    """A double-ended harbour ferry for people on foot."""
    p = Prop("GV_FerryFar_01")
    ends = ((-16.0, 0.6), (-14.4, 2.6), (-11.0, 4.0), (-5.0, 4.5), (5.0, 4.5), (11.0, 4.0), (14.4, 2.6), (16.0, 0.6))
    boat_hull(p, ("barn_red", "roof_green", "concrete"), ends, 1.9, 0.12)
    windows_round(p, (7.6, 20.0, 2.5), (0, 0, 1.87), ((0.9, 0.9),))
    windows_round(p, (6.6, 15.0, 2.3), (0, 0, 4.34), ((0.8, 0.9),))
    for y in (-5.6, 5.6):
        windows_round(p, (3.0, 2.2, 1.9), (0, y, 6.61), ((0.8, 0.7),))
    p.cyl("paint_yellow", (0, 0, 7.75), 0.85, 2.3, n=8, top_radius=0.75)
    p.cyl("black", (0, 0, 9.05), 0.77, 0.35, n=8)
    p.cyl(TRIM, (0, 3.2, 8.1), 0.08, 3.0, n=5)
    return p


@piece("TugFar_01")
def tug():
    p = Prop("GV_TugFar_01")
    line = ((-10.0, 0.9), (-8.8, 2.3), (-6.0, 3.3), (0.0, 3.6), (6.5, 3.5), (9.0, 2.7), (9.8, 1.6))
    boat_hull(p, ("black", "barn_red", "wood_grey"), line, 1.7, 0.10)
    p.box("rubber", (0, -9.95, 1.35), (2.2, 0.7, 1.1))                    # bow fender
    windows_round(p, (4.0, 7.0, 2.3), (0, -1.6, 1.67), ((1.0, 0.6),))
    windows_round(p, (3.0, 3.2, 2.2), (0, -2.9, 3.94), ((0.8, 0.9),))
    p.box("barn_red", (0, -2.9, 6.22), (3.3, 3.5, 0.2))
    p.cyl("paint_yellow", (0, 0.9, 5.1), 0.6, 2.4, n=8, top_radius=0.5)
    p.cyl("black", (0, 0.9, 6.45), 0.52, 0.35, n=8)
    p.cyl(TRIM, (0, -2.4, 7.5), 0.07, 2.5, n=5)
    p.box("metal_dark", (0, 4.4, 2.1), (1.5, 1.2, 0.9))                   # towing winch
    return p


@piece("SailboatFar_01")
def sailboat():
    """A 10 m sloop. Its sails are thin solids, seen from both sides."""
    p = Prop("GV_SailboatFar_01")
    line = ((-5.0, 0.12), (-3.6, 0.85), (-1.5, 1.45), (1.0, 1.6), (3.4, 1.4), (4.8, 1.05))
    boat_hull(p, ("navy", WHITE, "wood_light"), line, 1.05, 0.14, boot=0.22)
    p.box(WHITE, (0, -0.4, 1.25), (1.7, 3.2, 0.5), taper=0.85)
    p.cyl(TRIM, (0, -0.9, 7.1), 0.09, 11.3, n=5)
    p.cyl(TRIM, (0, 1.25, 2.25), 0.07, 4.3, n=5, axis="y")
    lib.prism(p, "paper", [(-0.85, 2.30), (3.30, 2.30), (-0.85, 12.5)], -0.025, 0.025, plane="x")
    lib.prism(p, "paper", [(-4.75, 1.02), (-0.95, 1.75), (-0.95, 10.6)], -0.025, 0.025, plane="x")
    return p


@piece("AirlinerFar_01")
def airliner():
    """A narrow-body airliner with its wheels up, 38 m long and 35 m across; no firm's colours."""
    p = Prop("GV_AirlinerFar_01")
    body, paint = WHITE, "truck_blue"
    stations = ((-19.0, 0.15, 3.5), (-18.0, 1.0, 3.6), (-17.5, 1.25, 3.68), (-16.8, 1.53, 3.77), (-16.2, 1.7, 3.85), (-13.8, 1.95, 4.0), (9.0, 1.95, 4.0), (14.0, 1.35, 4.45), (19.0, 0.30, 5.0))
    rings = [[(r * cos(2 * pi * k / 8 + pi / 8), y, z + r * sin(2 * pi * k / 8 + pi / 8)) for k in range(8)] for y, r, z in stations]
    inlay.shell(p, [row[::-1] for row in rings], lambda band, k: GLASS if band == 2 and k in (4, 5, 6) else body, (body, body))
    for side in (-1, 1):
        lib.skin(p, TRIM, _foil(side, ((0.9, -5.0, 2.65, 7.2, 0.9), (6.0, -1.5, 2.85, 4.0, 0.5), (17.4, 5.0, 3.5, 1.5, 0.2))))
        lib.skin(p, TRIM, _foil(side, ((0.5, 13.4, 4.9, 3.8, 0.4), (6.2, 16.9, 5.5, 1.5, 0.15))))
        p.box(paint, (side * 17.35, 5.9, 4.15), (0.14, 1.3, 1.5), taper=0.6)
        p.cyl(paint, (side * 5.6, -3.6, 1.45), 1.0, 3.6, n=8, axis="y", top_radius=0.75)
        p.box(TRIM, (side * 5.6, -1.9, 2.55), (0.24, 2.8, 0.62))           # pylon from the engine to the wing
        p.cyl("black", (side * 5.6, -5.42, 1.45), 0.84, 0.06, n=8, axis="y")
    fin = [(12.2, 5.4), (17.6, 5.2), (18.9, 11.6), (16.9, 11.6)]
    lib.prism(p, paint, fin, -0.16, 0.16, plane="x")
    return p


def _foil(side, stations):
    """Sections of a wing from root to tip: (distance out, leading edge y, height, chord, thickness)."""
    rows = []
    for out, lead, z, chord, thick in stations:
        rows.append([(side * out, lead, z), (side * out, lead + chord * 0.35, z + thick / 2), (side * out, lead + chord, z),
                     (side * out, lead + chord * 0.35, z - thick / 2)])
    return rows


if __name__ == "__main__":
    lib.run(PIECES, "Vehicles")
