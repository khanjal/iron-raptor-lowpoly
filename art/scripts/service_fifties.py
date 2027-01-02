"""Service vehicles of the 1950s: a fire engine, a school bus, an ice cream truck, a tow truck and a police car, near and far
(docs/assets/briefs/service-vehicles.md).

Run through tools/build_site_assets.py, group "service_fifties". Own designs, no maker's and no town's. The front faces -Y.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
from service_kit import RIGHT, beacon, cone, ladder, shield
from traffic_fifties import FIFTIES, big_car, bright_line, truck
from traffic_kit import (AMBER, BLACK, CHROME, END, PILLAR, SCREEN, SIDES, STEEL, WHITE, WINDOW, Plan, block, frame_rails, pair, panes, picture, picture_back, rod, strip, sweep,
                         vehicle)

PIECES, _piece = lib.registry()
RED, GOLD, CREAM, WOOD, YELLOW, PINK, GALV = "cloth_red", "gold", "enamel_cream", "wood_light", "paint_yellow", "pink", "metal_galv"
LAMP_RED = "label_red"                # a red lamp that is not a rear lamp


def _hose_bed(p, far):
    """The open bed with its rims, and a ladder on each side."""
    for s in SIDES:                                                             # rims of the hose bed
        x = sorted((s * 1.13, s * 1.03))
        block(p, RED, (x[0], 0.30, 1.72), (x[1], 3.62, 2.02))
    block(p, RED, (-1.05, 0.30, 1.72), (1.05, 0.40, 2.02))
    block(p, CREAM, (-0.98, 0.52, 1.72), (0.98, 3.56, 1.92))
    for s in SIDES:
        ladder(p, far, WOOD, s * (1.155 if far else 1.19), (0.42, 3.50), (1.44, 1.84), 9)
        for y in () if far else (0.90, 3.00):
            block(p, STEEL, (*sorted((s * 1.11, s * 1.225))[:1], y - 0.03, 1.60), (sorted((s * 1.11, s * 1.225))[1], y + 0.03, 1.66))
            rod(p, STEEL, (s * 1.215, y, 1.42), (s * 1.215, y, 1.86), 0.014, n=3)


def _pump_and_rails(p):
    """Gauges and ports of the pump, grab rails at the back, folds of the hose."""
    for s in SIDES:
        for y, z in ((-0.56, 1.50), (-0.29, 1.50), (-0.02, 1.50), (-0.42, 1.24), (-0.12, 1.24)):
            rod(p, BLACK if z > 1.4 else STEEL, (s * 1.12, y, z), (s * (1.145 if z > 1.4 else 1.22), y, z), 0.075 if z > 1.4 else 0.06, n=8)
        rod(p, CHROME, (s * 0.95, 3.66, 0.60), (s * 0.95, 3.66, 1.90), 0.022, n=5)
        rod(p, CHROME, (s * 0.95, 3.66, 1.88), (s * 0.95, 3.58, 1.88), 0.018, n=4)
    for k in range(4):                                                          # folds of the hose
        block(p, WHITE, (-0.94 + k * 0.49, 0.54, 1.90), (-0.60 + k * 0.49, 3.54, 1.96))


@pair(PIECES, "FireEngine50s", "GV_FireEngine_Fifties")
def fire_engine(p, far):
    """A pumper: the pump's gauges behind the cab, hose folded in an open bed, a wooden ladder on each side, a step across the back."""
    plan = truck(RED, -1.02, 2.06, tail=3.60)
    vehicle(p, far, plan)
    frame_rails(p, -1.20, 3.60, 1.02)
    block(p, RED, (-1.13, -0.90, 0.98), (1.13, 3.64, 1.74))
    for y0, y1 in ((-0.88, 1.44), (2.68, 3.62)):                                # the sides come down before and behind the wheels
        for s in SIDES:
            x = sorted((s * 1.11, s * 0.80))
            block(p, RED, (x[0], y0, 0.60), (x[1], y1, 1.02))
    picture(p, RED, CHROME, strip(-0.74, 0.16, 1.06, 1.66))                     # the pump's panel
    picture(p, RED, GOLD, strip(0.34, 3.50, 1.20, 1.26))
    _hose_bed(p, far)
    block(p, STEEL, (-1.10, 3.56, 0.56), (1.10, 3.98, 0.63))
    beacon(p, far, LAMP_RED, 0.0, -1.24, 2.11, 0.12)
    if not far:
        _pump_and_rails(p)
    return p


def _bus_door(p, far):
    picture(p, YELLOW, BLACK, strip(-2.66, -1.84, 0.58, 1.06), RIGHT)           # the folding door: a dark frame round two leaves with glass above
    for y0, y1 in ((-2.28, -2.22),) if far else ((-2.66, -2.61), (-2.28, -2.22), (-1.89, -1.84)):
        picture(p, YELLOW, BLACK, strip(y0, y1, 1.04, 1.46), RIGHT)
        picture(p, "glass", BLACK, strip(y0, y1, 1.44, 2.36), RIGHT)
    if not far:
        picture(p, "glass", BLACK, strip(-2.66, -1.84, 2.30, 2.36), RIGHT)
    for y0, y1 in ((-2.61, -2.28), (-2.22, -1.89)):
        picture(p, BLACK, YELLOW, strip(y0, y1, 0.63, 1.02), RIGHT)


def _bus_rear(p, far):
    """Rear windows and the emergency door, all in the surface."""
    if far:
        picture_back(p, YELLOW, "glass", strip(-0.86, 0.86, 1.80, 2.16))
    else:
        for y0, y1, z0, z1 in ((-0.38, -0.35, 1.45, 2.34), (0.35, 0.38, 1.45, 2.34), (-0.35, 0.35, 2.31, 2.34)):       # the emergency door's outline
            picture_back(p, YELLOW, BLACK, strip(y0, y1, z0, z1))
        for x0, x1 in ((-0.38, -0.35), (0.35, 0.38)):                           # and below the belt
            picture_back(p, YELLOW, BLACK, strip(x0, x1, 0.60, 1.45))
        picture_back(p, YELLOW, BLACK, strip(-0.28, 0.28, 1.74, 2.20))
        picture_back(p, BLACK, "glass", strip(-0.24, 0.24, 1.78, 2.16))
        p.box(BLACK, (-0.24, 4.26, 1.60), (0.16, 0.09, 0.04))                   # its handle
        for s in SIDES:
            picture_back(p, YELLOW, BLACK, strip(*sorted((s * 0.46, s * 0.90)), 1.74, 2.20))                     # rear windows in black rubber
            picture_back(p, BLACK, "glass", strip(*sorted((s * 0.50, s * 0.86)), 1.78, 2.16))


@pair(PIECES, "SchoolBus50s", "GV_SchoolBus_Fifties")
def school_bus(p, far):
    """A yellow school bus with a round hood, black lines along its sides, its door on the right behind the front wheel."""
    side = panes(-1.78, 3.86, 2 if far else 7, 2.56, post=0.14)
    plan = Plan(2.34, 0.50, 1.08, [(-4.30, 0.66, 1.16, 0.14), (-4.10, 0.78, 1.30, 0.03), (-3.02, 0.84, 1.40, 0), (-2.90, 1.0, 1.44, 0), (4.16, 1.0, 1.44, 0), (4.28, 0.97, 1.40, 0.06)],
                [(-2.94, 1.46, SCREEN), (-2.72, 2.44, WINDOW), (-1.92, 2.54, PILLAR), *side, (4.00, 2.54, PILLAR), (4.24, 2.46, END)], 1.40, (-3.44, 2.10), 0.46, YELLOW, lean=0.05, cab_in=0.06,
                doors=(), front=((0.58, 1.02, 0.21, 0.20),), rear=((0.90, 1.16, 0.15, 0.15),), grille=(0.92, 0.74, 0.40, CHROME), bumper=(0.60, 0.60, 0.18, BLACK), mirror=(-2.80, 1.50),
                plates=(0.60, 0.84), tyre=0.26, **FIFTIES)
    vehicle(p, far, plan)
    for z in (0.74, 0.98):
        picture(p, YELLOW, BLACK, strip(-1.76, 4.12, z, z + 0.05))
    _bus_door(p, far)
    for s in SIDES:                                                             # lamps over the roof's front and back edge
        for y in (-2.50, 4.02):
            p.box(LAMP_RED, (s * 0.72, y, 2.52), (0.20, 0.12, 0.13))
    lib.lathe(p, LAMP_RED, [(1.14, 0.20), (1.20, 0.20)], centre=(-2.20, 1.26), axis="x", n=8, phase=pi / 8)                # the stop sign, folded in
    for y in () if far else (-1.00, 1.10, 3.10):
        block(p, YELLOW, (-0.84, y - 0.035, 2.50), (0.84, y + 0.035, 2.585))
    _bus_rear(p, far)
    return p


@pair(PIECES, "IceCream50s", "GV_IceCreamTruck_Fifties")
def ice_cream(p, far):
    """A small truck with a freezer for a back: white with a stripe, little hatches, an ice pop on each side and a scoop on its roof."""
    plan = Plan(1.82, 0.34, 0.84, [(-2.34, 0.78, 0.92, 0.12), (-2.16, 0.92, 1.04, 0.03), (-1.42, 1.0, 1.10, 0), (-0.08, 1.0, 1.10, 0), (0.0, 0.97, 1.08, 0.02)],
                [(-1.06, 1.13, SCREEN), (-0.76, 1.60, WINDOW), (-0.24, 1.72, PILLAR), (-0.05, 1.68, END)], 1.07, (-1.46, 1.34), 0.35, WHITE, rear_roof=0.74, doors=(-0.92, -0.14),
                handles=((-0.26, 0.98),), front=((0.60, 0.80, 0.20, 0.19),), rear=((0.76, 0.66, 0.11, 0.11),), tail=2.26, grille=(0.66, 0.74, 0.26, CHROME), bumper=(0.48, 0.0, 0.14, CHROME),
                mirror=(-0.84, 1.18), plates=(0.48, 0.64), lean=0.16, cab_in=0.10, **FIFTIES)
    vehicle(p, far, plan)
    frame_rails(p, -0.20, 2.20, 0.82)
    block(p, STEEL, (-0.84, 2.10, 0.56), (0.84, 2.265, 0.82))
    block(p, WHITE, (-0.90, 0.06, 0.78), (0.90, 2.30, 1.86), cut=0.0 if far else 0.06)
    picture(p, WHITE, PINK, strip(0.14, 2.22, 0.92, 1.08))
    picture(p, WHITE, GALV, strip(1.36, 2.02, 1.24, 1.70))                      # the hatch of the freezer
    for y0, y1, z0, z1, colour in ((0.52, 0.56, 1.18, 1.36, WOOD), (0.43, 0.65, 1.34, 1.66, PINK)):                      # an ice pop
        picture(p, WHITE, colour, strip(y0, y1, z0, z1))
    if not far:
        picture(p, WHITE, PINK, [(0.43, 1.66), (0.65, 1.66), (0.60, 1.73), (0.48, 1.73)])
    cone(p, far, (0.0, 1.10, 1.86), 0.80, PINK)
    if not far:
        for s in SIDES:
            p.box(CHROME, (s * 0.905, 1.46, 1.47), (0.05, 0.03, 0.16))
        for k in range(4):                                                      # bells over the windscreen
            lib.lathe(p, GOLD, [(1.70, 0.045), (1.755, 0.035), (1.79, 0.012)], centre=(-0.24 + 0.16 * k, -0.62), n=6)
        rod(p, CHROME, (-0.30, -0.62, 1.705), (0.30, -0.62, 1.705), 0.014, n=4)
        for s in SIDES:
            rod(p, CHROME, (s * 0.29, -0.62, 1.71), (s * 0.29, -0.62, 1.60), 0.014, n=4)
    return p


@pair(PIECES, "TowTruck50s", "GV_TowTruck_Fifties")
def tow_truck(p, far):
    """A wrecker: a low bed with tool boxes along its sides and a lattice boom with a hook."""
    plan = truck(RED, -0.55, 1.62, tail=2.72)
    vehicle(p, far, plan)
    frame_rails(p, -0.70, 2.70, 1.04)
    block(p, RED, (-1.02, -0.42, 1.00), (1.02, 2.76, 1.20))
    for s in SIDES:
        x = sorted((s * 1.02, s * 0.66))
        block(p, RED, (x[0], -0.40, 1.18), (x[1], 2.74, 1.52), cut=0.0 if far else 0.03)
    block(p, STEEL, (-0.95, 2.56, 0.66), (0.95, 2.74, 1.02))
    top, n = (0.0, 2.98, 2.62), 3 if far else 5
    for s in SIDES:
        rod(p, STEEL, (s * 0.42, 0.50, 1.16), top, 0.05, n=n)
        rod(p, STEEL, (s * 0.42, 0.50, 1.16), (s * 0.24, 1.20, 2.20), 0.04, n=n)
        rod(p, STEEL, (s * 0.24, 1.20, 2.20), top, 0.035, n=n)
        rod(p, STEEL, (s * 0.24, 1.20, 2.20), (s * 0.255, 1.48, 1.73), 0.03, n=n)
    rod(p, STEEL, (-0.26, 1.20, 2.20), (0.26, 1.20, 2.20), 0.03, n=n)
    rod(p, BLACK, (0, 2.98, 2.62), (0, 2.98, 1.64), 0.016, n=3)
    sweep(p, CHROME, [(0, 2.98 + 0.09 * sin(a), 1.56 + 0.09 * cos(a)) for a in (0.0, 1.0, 2.0, 3.1, 4.1)], 0.026, n=3 if far else 5)
    beacon(p, far, AMBER, 0.0, -0.78, 2.10)
    if far:
        return p
    lib.lathe(p, STEEL, [(-0.30, 0.16), (0.30, 0.16)], centre=(0.62, 1.32), axis="x", n=8)                                # the winch's drum
    rod(p, BLACK, (0, 0.62, 1.44), top, 0.016, n=3)                             # its cable runs up to the boom's head
    picture(p, RED, WHITE, strip(-0.30, 2.64, 1.30, 1.40))
    return p


@pair(PIECES, "Police50s", "GV_Police_Fifties")
def police_car(p, far):
    """A black sedan with white doors and roof, a badge on each side and one red lamp."""
    cab = [(-1.02, 1.05, SCREEN), (-0.66, 1.44, WINDOW), (-0.02, 1.53, PILLAR), (0.07, 1.53, WINDOW), (0.72, 1.53, PILLAR), (0.98, 1.48, SCREEN), (1.42, 1.05, END)]
    plan = big_car(BLACK, WHITE, cab, doors=(-0.86, 0.02, 0.84), handles=((-0.12, 0.93), (0.70, 0.93)))
    vehicle(p, far, plan)
    picture(p, BLACK, WHITE, strip(-0.85, 0.83, 0.30, 0.985))
    picture(p, WHITE, GOLD, shield(-0.42, 0.66, 0.13))
    beacon(p, far, LAMP_RED, 0.0, -0.10, 1.53, 0.10)
    if not far:
        bright_line(p, plan)
        rod(p, CHROME, (0.70, 1.90, 0.98), (0.70, 2.02, 1.90), 0.008, n=3)
        for s in SIDES:
            lib.lathe(p, CHROME, [(-0.98, 0.07), (-0.86, 0.05)], centre=(s * 0.78, 1.10), axis="y", n=6)                  # search lamps
            rod(p, CHROME, (s * 0.78, -0.92, 1.08), (s * 0.80, -0.92, 0.98), 0.015, n=4)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Vehicles/Service")
