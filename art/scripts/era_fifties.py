"""The street in the 1950s: a sedan with tail fins, a taxi, a station wagon, a pickup, a city bus and a street lamp, near and far, and far
versions of the library's phone booth and traffic light (docs/assets/briefs/era-street.md).

Run through tools/build_site_assets.py, group "era_fifties". Own designs, no maker's. The front faces -Y.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import era_shapes as era
import fresh_inlay as inlay
import fresh_lib as lib
from era_shapes import (AMBER, BLACK, BOTTOM, CHROME, DARK, DECK, END, GLASS, LAMP, LOWER, MIDDLE, PILLAR, REAR, SCREEN, SIDES, UPPER, WHITE,
                        WINDOW, both)
from fresh_lib import Prop, block, lathe, rod, sweep

TEAL, RED, YELLOW, GREEN, BLUE, CREAM = "trailer_teal", "cloth_red", "paint_yellow", "tractor_green", "siding_blue", "enamel_cream"
WOOD, WOOD_DARK, STEEL = "wood_light", "wood_dark", "metal_dark"
SEAM = 0.012

PIECES, piece = lib.registry()


def pair(name, aid):
    """Register a model and its far version from one builder."""
    def deco(fn):
        PIECES[name] = lambda: fn(Prop(f"{aid}_01"), False)
        PIECES[f"{name}Far"] = lambda: fn(Prop(f"{aid}Far_01"), True)
        return fn
    return deco


# ===== Cars =========================================================================================================
#        y     low   w     waist w, z    shoulder w, z  deck w, z     middle
FRONT = [(-2.52, 0.38, 0.85, 0.91, 0.66, 0.90, 0.92, 0.62, 0.90, 0.93), (-2.28, 0.28, 0.89, 0.95, 0.76, 0.94, 1.005, 0.72, 0.965, 1.00),
         (-0.95, 0.24, 0.90, 0.97, 0.79, 0.94, 1.00, 0.82, 1.00, 1.03)]
FINNED = [*FRONT, (1.15, 0.24, 0.90, 0.97, 0.79, 0.94, 1.00, 0.82, 0.995, 1.02), (1.70, 0.25, 0.90, 0.96, 0.78, 0.94, 1.06, 0.79, 0.97, 0.99),
          (2.42, 0.31, 0.88, 0.94, 0.74, 0.92, 1.17, 0.77, 0.90, 0.92), (2.55, 0.38, 0.84, 0.90, 0.72, 0.90, 1.15, 0.75, 0.84, 0.86)]
SQUARE = [*FRONT, (1.15, 0.24, 0.90, 0.97, 0.79, 0.94, 1.00, 0.82, 1.00, 1.01), (2.44, 0.31, 0.88, 0.95, 0.76, 0.93, 1.02, 0.80, 0.99, 0.995),
          (2.55, 0.38, 0.84, 0.90, 0.72, 0.89, 0.99, 0.78, 0.96, 0.965)]
AXLES, WHEEL, BELT = (-1.66, 1.30), 0.355, 0.96
#          y    window z, w   roof z, w     belt w
_FRONT_HALF = [(-1.00, 1.005, 0.80, 1.02, 0.77, 0.80, SCREEN), (-0.60, 1.41, 0.71, 1.49, 0.61, 0.81, WINDOW), (-0.20, 1.44, 0.72, 1.55, 0.60, 0.81, WINDOW),
               (0.30, 1.45, 0.72, 1.57, 0.60, 0.81, PILLAR), (0.36, 1.45, 0.72, 1.57, 0.60, 0.81, WINDOW)]
SEDAN = [*_FRONT_HALF, (0.98, 1.43, 0.71, 1.54, 0.59, 0.80, PILLAR), (1.24, 1.40, 0.69, 1.48, 0.58, 0.80, SCREEN), (1.60, 0.995, 0.76, 1.01, 0.74, 0.77, END)]
WAGON = [*_FRONT_HALF, (1.02, 1.45, 0.72, 1.57, 0.60, 0.81, PILLAR), (1.14, 1.45, 0.72, 1.57, 0.60, 0.81, WINDOW),
         (2.00, 1.44, 0.71, 1.55, 0.60, 0.81, PILLAR), (2.12, 1.42, 0.70, 1.52, 0.59, 0.81, SCREEN), (2.38, 1.005, 0.76, 1.02, 0.74, 0.79, END)]
DOORS = (-0.86, 0.32, 1.02)           # the edges of the two doors on a side


def _car_body(p, far, stations, paint, colour, cuts):
    if far:
        era.far_body(p, era.with_cuts(stations, cuts), paint, (colour, colour))
        return
    cut = [*cuts, *(y + d for y in DOORS for d in (-SEAM / 2, SEAM / 2))]

    def seamed(y, k):
        door = any(abs(y - at) < SEAM / 2 for at in DOORS)
        return BLACK if door and k not in (BOTTOM, *DECK, *UPPER) else paint(y, k)
    era.body(p, era.with_cuts(era.with_arches(stations, AXLES, WHEEL, 0.735), cut), seamed, (colour, colour))


def _car_front(p, far):
    """Grille, lamps, bumper and, near, the ornament on the hood."""
    if far:
        p.box(BLACK, (0, -2.52, 0.68), (1.06, 0.05, 0.22))
        for s in SIDES:
            p.box(LAMP, (s * 0.74, -2.525, 0.79), (0.20, 0.07, 0.20))
        p.box(CHROME, (0, -2.56, 0.47), (1.86, 0.14, 0.15))
        return
    p.box(BLACK, (0, -2.52, 0.685), (1.10, 0.05, 0.24))
    sweep(p, CHROME, [(0.56, -2.545, 0.56), (0.56, -2.545, 0.81), (-0.56, -2.545, 0.81), (-0.56, -2.545, 0.56)], 0.022, n=4, closed=True)
    for z in (0.625, 0.685, 0.745):
        sweep(p, CHROME, [(0.55, -2.548, z), (-0.55, -2.548, z)], 0.014, n=4)
    for s in SIDES:
        era.round_lamp(p, LAMP, (s * 0.745, -2.555, 0.795), 0.100, 0.09)
        lathe(p, CHROME, [(-2.72, 0.022), (-2.68, 0.062), (-2.58, 0.075)], centre=(s * 0.36, 0.49), axis="y", n=8)
        p.box(AMBER, (s * 0.745, -2.53, 0.62), (0.15, 0.05, 0.05))
    sweep(p, CHROME, both([(0.965, -2.18, 0.47), (0.93, -2.50, 0.47), (0.70, -2.60, 0.47), (0.0, -2.64, 0.47)]), 0.072, n=4)
    for s in SIDES:
        rod(p, STEEL, (s * 0.55, -2.36, 0.45), (s * 0.55, -2.60, 0.47), 0.03, n=4)
    block(p, WHITE, (-0.15, -2.72, 0.40), (0.15, -2.67, 0.53))
    sweep(p, CHROME, [(0, -2.42, 0.960), (0, -2.20, 1.006), (0, -1.10, 1.028)], [0.014, 0.022, 0.012], n=4)


def _car_back(p, far, fins):
    z = 0.97 if fins else 0.80
    if far:
        for s in SIDES:
            p.box(REAR, (s * (0.84 if fins else 0.82), 2.535, z), (0.11, 0.09, 0.20))
        p.box(CHROME, (0, 2.60, 0.49), (1.86, 0.14, 0.15))
        return
    for s in SIDES:
        if fins:                       # two lamps in the end of each fin, the upper one pointed
            lathe(p, CHROME, [(2.50, 0.066), (2.575, 0.066)], centre=(s * 0.835, 1.015), axis="y", n=8)
            lathe(p, REAR, [(2.56, 0.050), (2.60, 0.046), (2.66, 0.012)], centre=(s * 0.835, 1.015), axis="y", n=8)
            era.round_lamp(p, WHITE, (s * 0.815, 2.565, 0.80), 0.050, -0.06)
        else:
            block(p, CHROME, (s * 0.82 - 0.065, 2.49, 0.665), (s * 0.82 + 0.065, 2.575, 0.925))
            p.box(REAR, (s * 0.82, 2.575, 0.84), (0.09, 0.03, 0.13))
            p.box(WHITE, (s * 0.82, 2.575, 0.72), (0.09, 0.03, 0.06))
        rod(p, STEEL, (s * 0.55, 2.40, 0.48), (s * 0.55, 2.64, 0.49), 0.03, n=4)
        lathe(p, CHROME, [(2.66, 0.070), (2.74, 0.050)], centre=(s * 0.45, 0.49), axis="y", n=8)
    sweep(p, CHROME, both([(0.965, 2.22, 0.49), (0.93, 2.54, 0.49), (0.70, 2.65, 0.49), (0.0, 2.68, 0.49)]), 0.072, n=4)
    block(p, WHITE, (-0.15, 2.545, 0.60), (0.15, 2.575, 0.72))
    rod(p, STEEL, (0.42, 2.10, 0.30), (0.42, 2.58, 0.30), 0.028)


def _car_sides(p, stations):
    """The bright line along the waist, door handles, mirrors."""
    for s in SIDES:
        points = [(s * (era.between(stations, y)[3] + 0.002), y, era.between(stations, y)[4]) for y in (-2.20, -0.95, 1.15, 2.40)]
        sweep(p, CHROME, points, 0.014, n=3)
        for y in (0.22, 0.92):
            p.box(CHROME, (s * 0.955, y - 0.06, 0.925), (0.030, 0.15, 0.022))
    era.mirrors(p, 0.90, -0.74, 0.985)


def _car(p, far, colour, house, side, fins=True, roof=WHITE, cuts=()):
    """`side` colors the body: side(y, face), or None for the body's own color. `cuts` are where a color begins."""
    stations = FINNED if fins else SQUARE
    _car_body(p, far, stations, lambda y, k: DARK if k == BOTTOM else side(y, k) or colour, colour, cuts)
    era.cabin(p, house, BELT, (roof, roof, GLASS))
    _car_front(p, far)
    _car_back(p, far, fins)
    if far:
        era.far_wheels(p, AXLES, WHEEL, 0.985, 0.20)
    else:
        era.wheels(p, AXLES, WHEEL, 0.945, 0.20, (0.735, 0.735))
        for low, high in ((house[0], house[1]), (house[-1], house[-2])):
            era.screen_frame(p, roof, (low[0], low[4], low[3] - 0.005), (high[0], high[4], high[3] - 0.012))
        _car_sides(p, stations)
    return p


@pair("Sedan50s", "GV_Sedan_Fifties")
def sedan(p, far):
    """A four-door sedan: two colors, a sloped screen, fins with round lamps, white walls."""
    return _car(p, far, TEAL, SEDAN, lambda y, k: WHITE if y > 0.33 and k in LOWER else None, cuts=(0.326,))


@pair("Taxi50s", "GV_Taxi_Fifties")
def taxi(p, far):
    """The same sedan as a cab: yellow, a row of checks along the doors, a lamp on the roof."""
    first, last, count = -0.854, 1.014, 1 if far else 12
    step = (last - first) / count

    def side(y, k):
        return BLACK if k in MIDDLE and first < y < last and int((y - first) / step) % 2 == 0 else None
    _car(p, far, YELLOW, SEDAN, side, roof=YELLOW, cuts=[first + step * k for k in range(count + 1)])
    block(p, WHITE, (-0.24, 0.02, 1.53), (0.24, 0.20, 1.70), cut=0.0 if far else 0.03)
    return p


@pair("Wagon50s", "GV_Wagon_Fifties")
def wagon(p, far):
    """A station wagon with wood panels in its sides, a long roof with a rack and a gate at the back."""
    _car(p, far, GREEN, WAGON, lambda y, k: WOOD if -0.86 < y < 2.30 and k in LOWER else None, fins=False, roof=CREAM, cuts=(-0.86, 2.30))
    if far:
        return p
    for s in SIDES:
        rod(p, CHROME, (s * 0.50, 0.20, 1.625), (s * 0.50, 1.90, 1.620), 0.013, n=4)
        for y in (0.25, 1.05, 1.85):
            rod(p, CHROME, (s * 0.50, y, 1.55), (s * 0.50, y, 1.625), 0.012, n=4)
    for y in (0.45, 0.85, 1.25, 1.65):
        rod(p, CHROME, (-0.50, y, 1.622), (0.50, y, 1.622), 0.010, n=4)
    p.box(CHROME, (0, 2.555, 0.90), (0.24, 0.05, 0.03))
    return p


# ===== Pickup =======================================================================================================
TRUCK = [(-2.30, 0.46, 0.86, 0.92, 0.70, 0.90, 0.98, 0.52, 1.12, 1.17), (-2.05, 0.38, 0.90, 0.95, 0.80, 0.93, 1.04, 0.56, 1.21, 1.27),
         (-0.85, 0.36, 0.90, 0.95, 0.82, 0.93, 1.07, 0.78, 1.235, 1.27), (0.42, 0.36, 0.90, 0.95, 0.82, 0.93, 1.07, 0.80, 1.235, 1.25)]
TRUCK_CAB = [(-0.90, 1.24, 0.78, 1.255, 0.75, 0.78, SCREEN), (-0.58, 1.67, 0.69, 1.78, 0.58, 0.80, WINDOW), (-0.10, 1.71, 0.70, 1.88, 0.56, 0.80, WINDOW),
             (0.16, 1.71, 0.70, 1.88, 0.56, 0.80, PILLAR), (0.40, 1.68, 0.68, 1.81, 0.55, 0.80, END)]
TRUCK_AXLES, TRUCK_WHEEL = (-1.50, 1.40), 0.365
FENDER = [(0.86, 0.46, 0.58), (0.945, 0.42, 0.78), (1.02, 0.65, 0.86), (1.23, 0.77, 0.92), (1.57, 0.77, 0.92), (1.78, 0.65, 0.86), (1.855, 0.42, 0.78), (1.95, 0.46, 0.56)]


def _truck_bed(p, far, colour):
    """A narrow box with a wood floor between two round fenders, a step before each."""
    block(p, DARK, (-0.40, 0.38, 0.42), (0.40, 2.24, 0.60))
    block(p, WOOD_DARK, (-0.66, 0.47, 0.58), (0.66, 2.26, 0.66))
    for s in SIDES:
        x = sorted((s * 0.63, s * 0.69))
        block(p, colour, (x[0], 0.46, 0.56), (x[1], 2.29, 1.06))
        rows = [[(s * 0.93, y, lo), (s * 0.67, y, lo), (s * 0.67, y, hi), (s * 0.93, y, hi)] for y, lo, hi in ((FENDER[1], *FENDER[3:5], FENDER[6]) if far else FENDER)]
        lib.skin(p, colour, rows)
        if not far:
            rod(p, colour, (s * 0.67, 0.46, 1.065), (s * 0.67, 2.29, 1.065), 0.032, n=6)
            block(p, colour, (min(s * 0.67, s * 0.91), 0.44, 0.47), (max(s * 0.67, s * 0.91), 0.90, 0.52))
            era.round_lamp(p, REAR, (s * 0.745, 2.315, 0.90), 0.045, -0.06)
    block(p, colour, (-0.64, 0.46, 0.60), (0.64, 0.50, 1.06))
    block(p, colour, (-0.64, 2.24, 0.60), (0.64, 2.285, 1.04))
    if far:
        return
    for x in (-0.40, -0.20, 0.0, 0.20, 0.40):
        p.box(CHROME, (x, 1.37, 0.662), (0.025, 1.74, 0.012))
    rod(p, colour, (-0.64, 2.275, 1.04), (0.64, 2.275, 1.04), 0.024, n=6)
    for s in SIDES:
        sweep(p, CHROME, [(s * 0.71, 2.265, 1.02), (s * 0.655, 2.31, 1.01), (s * 0.58, 2.300, 0.99)], 0.012, n=4)
    block(p, WHITE, (-0.15, 2.28, 0.74), (0.15, 2.305, 0.86))


@pair("Pickup50s", "GV_Pickup_Fifties")
def pickup(p, far):
    """A half-ton pickup: a tall round hood, one cab, a narrow bed between two fenders."""
    colour = RED

    def paint(y, k):
        return DARK if k == BOTTOM else colour
    if far:
        era.far_body(p, TRUCK, paint, (colour, colour))
    else:
        doors = [y + d for y in (-0.78, 0.26) for d in (-SEAM / 2, SEAM / 2)]
        shut = era.with_cuts(era.with_arches(TRUCK, TRUCK_AXLES[:1], TRUCK_WHEEL, 0.765), doors)
        era.body(p, shut, lambda y, k: BLACK if k not in (BOTTOM, *DECK) and min(abs(y + 0.78), abs(y - 0.26)) < SEAM / 2 else paint(y, k), (colour, colour))
    era.cabin(p, TRUCK_CAB, 1.20, (colour, colour, GLASS))
    p.box(GLASS, (0, 0.405, 1.50), (0.90, 0.03, 0.30))
    _truck_bed(p, far, colour)
    if far:
        era.far_wheels(p, TRUCK_AXLES, TRUCK_WHEEL, 0.975, 0.20)
        p.box(CHROME, (0, -2.305, 0.79), (1.08, 0.05, 0.27))
        p.box(CHROME, (0, -2.345, 0.53), (1.84, 0.12, 0.15))
        p.box(CHROME, (0, 2.34, 0.50), (1.50, 0.10, 0.14))
        for s in SIDES:
            p.box(LAMP, (s * 0.73, -2.305, 0.85), (0.20, 0.07, 0.20))
        return p
    era.wheels(p, TRUCK_AXLES, TRUCK_WHEEL, 0.925, 0.20, (0.765, 0.57))
    for z in (0.68, 0.79, 0.90):
        p.box(CHROME, (0, -2.305, z), (1.10 - (z - 0.68) * 0.8, 0.07, 0.035))
    p.box(BLACK, (0, -2.30, 0.79), (0.98, 0.04, 0.27))
    for s in SIDES:
        era.round_lamp(p, LAMP, (s * 0.735, -2.335, 0.85), 0.100, 0.09)
        rod(p, STEEL, (s * 0.50, -2.20, 0.50), (s * 0.50, -2.40, 0.52), 0.03, n=4)
        rod(p, STEEL, (s * 0.38, 2.20, 0.50), (s * 0.38, 2.36, 0.50), 0.03, n=4)
        p.box(CHROME, (s * 0.950, 0.16, 0.97), (0.030, 0.15, 0.022))
    era.screen_frame(p, colour, (-0.90, 0.75, 1.25), (-0.58, 0.58, 1.765), 0.024)
    sweep(p, CHROME, both([(0.93, -2.16, 0.52), (0.91, -2.34, 0.52), (0.60, -2.41, 0.52), (0.0, -2.43, 0.52)]), 0.070, n=4)
    sweep(p, CHROME, [(0.74, 2.38, 0.50), (-0.74, 2.38, 0.50)], 0.065, n=4)
    era.mirrors(p, 0.89, -0.70, 1.06)
    block(p, WHITE, (-0.15, -2.505, 0.46), (0.15, -2.465, 0.58))
    return p


# ===== City bus =====================================================================================================
#      y     low   w     belt w, z    window w, z   cant w, z    roof w, z
BUS = [(-5.34, 0.46, 0.90, 0.95, 1.24, 0.93, 2.06, 0.86, 2.38, 0.50, 2.60), (-5.16, 0.36, 1.08, 1.13, 1.24, 1.11, 2.08, 1.02, 2.46, 0.60, 2.76),
       (-4.84, 0.32, 1.19, 1.22, 1.24, 1.20, 2.08, 1.12, 2.50, 0.66, 2.86), (4.90, 0.32, 1.19, 1.22, 1.24, 1.20, 2.08, 1.12, 2.50, 0.66, 2.86),
       (5.18, 0.38, 1.10, 1.14, 1.24, 1.12, 2.08, 1.03, 2.44, 0.60, 2.74), (5.34, 0.48, 0.94, 0.98, 1.24, 0.96, 2.04, 0.88, 2.34, 0.50, 2.54)]
BUS_AXLES, BUS_WHEEL = (-3.05, 2.85), 0.49
PANES = [(-4.74, -3.94), *((-3.82 + 0.88 * k, -3.06 + 0.88 * k) for k in range(10))]
FAR_PANES = [(-4.74, -3.94), (-3.82, 0.40), (0.60, 4.80)]
FRONT_DOOR, REAR_DOOR = PANES[0], PANES[6]


def _bus_ring(s):
    y, low, w_low, w_belt, belt, w_win, win, w_cant, cant, w_roof, roof = s
    half = [(w_low, low), (w_belt, belt), (w_win, win), (w_cant, cant), (w_roof, roof)]
    return [(w_low, y, low), *((-x, y, z) for x, z in half), *((x, y, z) for x, z in half[:0:-1])]


def _bus_end(p, s, marks, front):
    """One end of the bus with its windows in the surface."""
    way = 1 if front else -1
    outline = [(way * x, z) for x, _, z in _bus_ring(s)]
    place = inlay.plane((0, s[0], 0), (way, 0, 0), (0, 0, 1))
    inlay.inlay(p, GREEN_BUS, lib.counter_clockwise(outline), place, marks)


GREEN_BUS = "roof_green"


def _bus_paint(panes):
    """The color of a face: glass in the window row and in the two doors on the right."""
    def paint(y, k):
        pane = any(a < y < b for a, b in panes)
        door = any(a < y < b for a, b in (FRONT_DOOR, REAR_DOOR))
        if k == 0:
            return DARK
        if k in (2, 8):
            return GLASS if pane else CREAM
        if k in (1, 9):
            return GLASS if door and k == 1 else GREEN_BUS
        return CREAM if k in (3, 7) else CHROME
    return paint


@pair("CityBus50s", "GV_CityBus_Fifties")
def city_bus(p, far):
    """A 35 foot city bus with a round roof, a split screen, a row of small windows and two doors on the right."""
    panes = FAR_PANES if far else PANES
    stations = BUS if far else era.with_arches(BUS, BUS_AXLES, BUS_WHEEL, 1.02)
    edges = [y for pane in panes for y in pane]
    stations = era.with_cuts(stations, edges if far else [*edges, *REAR_DOOR])
    inlay.shell(p, [_bus_ring(s) for s in stations], lambda band, k: _bus_paint(panes)((stations[band][0] + stations[band + 1][0]) / 2, k))
    screens = [(GLASS, [(s * 0.05, 1.34), (s * 0.82, 1.38), (s * 0.80, 1.98), (s * 0.05, 2.03)]) for s in SIDES]
    sign = [("black", [(-0.56, 2.11), (0.56, 2.11), (0.50, 2.36), (-0.50, 2.36)]), (LAMP, [(-0.50, 2.15), (0.50, 2.15), (0.46, 2.32), (-0.46, 2.32)])]
    _bus_end(p, stations[0], screens + (sign[1:] if far else sign), True)
    _bus_end(p, stations[-1], [(GLASS, [(-0.62, 1.40), (0.62, 1.40), (0.58, 1.96), (-0.58, 1.96)])], False)
    profile = [(0.28, 0.40, era.TYRE), (0.28, BUS_WHEEL, era.TYRE), (0.02, BUS_WHEEL, era.TYRE), (0.0, 0.43, era.TYRE), (0.01, 0.29, CHROME), (0.06, 0.24, CHROME), (0.0, 0.11, CHROME)]
    if far:
        era.far_wheels(p, BUS_AXLES, BUS_WHEEL, 1.25, 0.28, (era.TYRE, CHROME))
        p.box(GLASS, (-1.205, sum(REAR_DOOR) / 2, 0.80), (0.05, 0.76, 0.84))
        for s in SIDES:
            p.box(LAMP, (s * 0.66, -5.34, 0.90), (0.22, 0.06, 0.22))
            p.box(REAR, (s * 0.80, 5.34, 1.05), (0.14, 0.06, 0.20))
        p.box(CHROME, (0, -5.38, 0.56), (1.90, 0.10, 0.20))
        return p
    era.wheels(p, BUS_AXLES, BUS_WHEEL, 1.20, 0.28, (1.02, 1.02), profile, n=14)
    for s in SIDES:
        era.round_lamp(p, LAMP, (s * 0.68, -5.38, 0.90), 0.11, 0.08)
        era.round_lamp(p, REAR, (s * 0.76, 5.375, 1.06), 0.065, -0.06)
        p.box(AMBER, (s * 0.62, -5.335, 2.38), (0.10, 0.06, 0.05))
        points = [(s * (w + 0.003), y, 1.24) for y, w in ((-5.16, 1.13), (-4.84, 1.22), (4.90, 1.22), (5.18, 1.14))]
        sweep(p, CHROME, points, 0.018, n=3)
        rod(p, STEEL, (s * 0.50, -5.20, 0.56), (s * 0.50, -5.42, 0.56), 0.04, n=4)
        rod(p, STEEL, (s * 0.50, 5.20, 0.58), (s * 0.50, 5.42, 0.58), 0.04, n=4)
        sweep(p, CHROME, [(s * 1.10, -5.10, 1.90), (s * 1.24, -5.34, 1.94), (s * 1.24, -5.36, 1.78)], 0.012, n=4)
        p.box(CHROME, (s * 1.24, -5.37, 1.74), (0.14, 0.03, 0.24))
    for a, b in (FRONT_DOOR, REAR_DOOR):                                    # the edge where the two leaves of a door meet
        y = (a + b) / 2
        sweep(p, CHROME, [(-1.196, y, 0.36), (-1.222, y, 1.24), (-1.202, y, 2.06)], 0.014, n=3)
    sweep(p, CHROME, both([(1.16, -5.02, 0.56), (0.96, -5.40, 0.56), (0.0, -5.46, 0.56)]), 0.085, n=4)
    sweep(p, CHROME, both([(1.17, 5.04, 0.58), (0.98, 5.40, 0.58), (0.0, 5.45, 0.58)]), 0.085, n=4)
    block(p, DARK, (-0.50, 5.32, 0.72), (0.50, 5.36, 1.16))
    for k in range(4):
        p.box(STEEL, (0, 5.362, 0.79 + 0.10 * k), (0.90, 0.02, 0.03))
    block(p, WHITE, (-0.16, -5.555, 0.48), (0.16, -5.50, 0.65))
    return p


# ===== Street furniture =============================================================================================
@pair("StreetLamp50s", "GR_StreetLamp_Fifties")
def street_lamp(p, far):
    """A tall steel post with a bent arm over the road and a drop of glass hanging from it. The post's foot is at the origin."""
    n = 5 if far else 8
    post = "roof_green"
    if far:
        lathe(p, post, [(0.0, 0.15), (0.75, 0.11), (7.10, 0.055)], n=n)
    else:
        block(p, "concrete", (-0.24, -0.24, 0.0), (0.24, 0.24, 0.08), cut=0.02)
        lathe(p, post, [(0.06, 0.19), (0.14, 0.19), (0.20, 0.15), (0.80, 0.13), (0.88, 0.15), (0.94, 0.10), (7.10, 0.055), (7.18, 0.075), (7.26, 0.02)], n=n)
        block(p, DARK, (-0.055, -0.150, 0.30), (0.055, -0.125, 0.62))
    arc = [(0.0, -0.95 * (1 - cos(a)) * 1.0, 6.55 + 1.05 * sin(a)) for a in (pi * k / (2 * (3 if far else 6)) for k in range(4 if far else 7))]
    sweep(p, post, [*arc, (0.0, -1.80, 7.60)], 0.034, n=3 if far else 6)
    y = -1.72
    if not far:
        rod(p, post, (0, 0, 7.02), (0, -0.60, 7.53), 0.016, n=4)
    lathe(p, post, [(7.24, 0.25), (7.34, 0.20), (7.44, 0.10), (7.60, 0.05)], centre=(0, y), n=6 if far else 10)

    def drop():
        lathe(p, LAMP, [(6.90, 0.03), (6.98, 0.13), (7.12, 0.19), (7.26, 0.20)], centre=(0, y), n=6 if far else 10)
    if far:
        drop()
        return p
    with p.part("Light", pivot=(0, 0, 0), kind="lamp", limit=0):
        drop()
    era.light(p, "Light", (0, y, 6.85), "warm", 12.0, 1.0)
    return p


@piece("PhoneBoothFar")
def phone_booth():
    """The library's aluminum phone booth from far off: a frame, blue panels below, a lit band under the roof."""
    p = Prop("RS_PhoneBoothFar_01")
    for s in SIDES:
        for y in (-0.44, 0.44):
            p.box(CHROME, (s * 0.44, y, 1.18), (0.07, 0.07, 2.36))
    p.box(GLASS, (0, 0, 1.45), (0.84, 0.84, 1.70))
    p.box("truck_blue", (0, 0, 0.37), (0.86, 0.86, 0.50))
    p.box(CHROME, (0, 0, 0.06), (0.95, 0.95, 0.12))
    p.box(WHITE, (0, 0, 2.38), (0.94, 0.94, 0.16))
    p.box(CHROME, (0, 0, 2.475), (0.962, 0.962, 0.05))
    return p


@piece("TrafficLightFar")
def traffic_light():
    """The library's traffic light on a post from far off: a yellow box with three hooded lamps."""
    p = Prop("GR_TrafficLightFar_01")
    lathe(p, STEEL, [(0.0, 0.18), (0.36, 0.11), (0.37, 0.06), (4.05, 0.06)], n=6)
    p.box(YELLOW, (0, -0.16, 3.505), (0.34, 0.24, 1.03))
    for z, colour in ((3.85, "glow_red"), (3.50, AMBER), (3.16, "glow_green")):
        p.box(colour, (0, -0.29, z - 0.02), (0.20, 0.04, 0.17))
        p.box(BLACK, (0, -0.385, z + 0.085), (0.26, 0.23, 0.03))
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Vehicles/Fifties")
