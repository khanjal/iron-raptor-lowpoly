"""Service vehicles of today: an ice cream van, a food truck, a street sweeper, a cement mixer and a flatbed tow truck, near and far
(docs/assets/briefs/service-vehicles.md).

Run through tools/build_site_assets.py, group "service_today". Own designs, no maker's. The front faces -Y.
"""

import sys
from math import pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
from service_kit import RIGHT, awning, beacon, cone, counter, hatch, leaning_drum, light_bar
from traffic_kit import (AMBER, BLACK, CHROME, END, PILLAR, SCREEN, SIDES, STEEL, WHITE, WINDOW, Plan, block, frame_rails, pair, picture, rod, strip, sweep, vehicle)

PIECES, _piece = lib.registry()
PLASTIC, YELLOW, RED, BLUE, PINK, SILVER, INSIDE = "office_dark", "banana_yellow", "label_red", "truck_blue", "pink", "siding_grey", "curtain_dark"


def _step_van(colour, lower, half, tall, **more):
    """A tall walk-in van: `half` its length, `tall` its roof."""
    rows = [(-half, 0.86, 1.04, 0.14), (-half + 0.18, 0.96, 1.14, 0.04), (-half + 0.72, 1.0, 1.24, 0), (half - 0.08, 1.0, 1.24, 0), (half, 0.98, 1.22, 0.08)]
    cab = [(-half + 0.56, 1.27, SCREEN), (-half + 0.94, tall - 0.20, WINDOW), (-half + 1.66, tall, PILLAR), (half - 0.14, tall, PILLAR), (half - 0.07, tall - 0.02, END)]
    return Plan(2.16, 0.42, 0.92, rows, cab, 1.20, (-half + 1.12, half - 1.34), 0.38, colour, lower=lower, doors=(-half + 1.66,), handles=((-half + 1.50, 1.10),),
                front=((0.74, 0.94, 0.24, 0.18),), rear=((0.92, 1.00, 0.13, 0.26),), grille=(0.88, 0.90, 0.24, BLACK), bumper=(0.56, 0.56, 0.17, PLASTIC), mirror=(-half + 0.92, 1.56),
                plates=(0.56, 0.82), tyre=0.24, lean=0.05, cab_in=0.06, **more)


@pair(PIECES, "IceCreamVan", "GV_IceCreamVan")
def ice_cream_van(p, far):
    """An ice cream van: a hatch under a striped awning on the sidewalk's side, a giant cone over the screen."""
    vehicle(p, far, _step_van(WHITE, YELLOW, 2.90, 2.62))
    hatch(p, WHITE, INSIDE, (-0.20, 1.40), (1.46, 2.16))
    counter(p, 1.02, (-0.24, 1.44), 1.42)
    awning(p, far, YELLOW, 0.98, (-0.30, 1.50), 2.36)
    for k, colour in enumerate((PINK, "crust", "tile_green")):                                            # ice pops on the wall behind the hatch and across
        for y, half, z, tall, side in ((1.80 + k * 0.26, 0.08, 1.74, 0.34, -1), (-0.20 + k * 0.62, 0.17, 1.66, 0.60, 1)):
            if far:
                picture(p, WHITE, colour, strip(y - half, y + half, z, z + tall), (side,))
                continue
            picture(p, WHITE, colour, [(y - half, z), (y + half, z), (y + half, z + tall * 0.8), (y + half * 0.5, z + tall), (y - half * 0.5, z + tall), (y - half, z + tall * 0.8)], (side,))
            picture(p, WHITE, "wood_light", strip(y - half * 0.25, y + half * 0.25, z - tall * 0.3, z), (side,))
    cone(p, far, (0.0, -0.62, 2.60), 0.92, PINK)
    if not far:
        block(p, SILVER, (-0.34, 0.70, 2.60), (0.34, 1.50, 2.78), cut=0.04)
        for k in range(3):
            lib.lathe(p, ("pink", WHITE, "crust")[k], [(1.41, 0.06), (1.52, 0.075)], centre=(-1.16, 0.10 + 0.24 * k), n=7)        # tubs on the counter
    return p


@pair(PIECES, "FoodTruck", "GV_FoodTruck")
def food_truck(p, far):
    """A kitchen on wheels: a wide hatch with its lid up, a counter, a menu board, a string of lamps, vents on the roof."""
    vehicle(p, far, _step_van(RED, "", 3.35, 2.84))
    hatch(p, RED, INSIDE, (-0.90, 1.40), (1.50, 2.30))
    counter(p, 1.02, (-0.96, 1.46), 1.46)
    rows = [[(-x, y, z + e) for y, e in ((-0.96, 0.0), (1.46, 0.0), (1.46, 0.045), (-0.96, 0.045))] for x, z in ((0.93, 2.40), (1.78, 2.62))]
    lib.skin(p, RED, rows)                                                                              # the lid, held up by two struts
    picture(p, RED, BLACK, strip(1.78, 2.62, 1.52, 2.26), RIGHT)
    picture(p, RED, "enamel_cream", strip(-0.10, 2.10, 1.46, 2.42), (1,))                                # a burger as a sign
    for y0, y1, z0, z1, colour in ((0.52, 1.48, 1.62, 1.76, "crust"), (0.48, 1.52, 1.76, 1.88, "dark_brown"), (0.44, 1.56, 1.88, 1.95, "tile_green")):
        picture(p, "enamel_cream", colour, strip(y0, y1, z0, z1), (1,))
    picture(p, "enamel_cream", "crust", [(0.50, 1.95), (1.50, 1.95), (1.44, 2.12), (1.22, 2.25), (0.78, 2.25), (0.56, 2.12)], (1,))
    for y, half in ((-0.50, 0.22), (1.60, 0.36)):
        block(p, SILVER, (-half, y - 0.34, 2.82), (half, y + 0.34, 3.06), cut=0.0 if far else 0.04)
    if far:
        return p
    for y in (-0.90, 1.40):
        rod(p, STEEL, (-1.02, y, 1.60), (-1.60, y, 2.59), 0.018, n=4)
    for k in range(4):
        picture(p, BLACK, WHITE, strip(1.88, 2.50 - 0.12 * (k % 2), 2.10 - 0.15 * k, 2.14 - 0.15 * k), RIGHT)
    for k in range(6):
        p.box(AMBER, (-1.74, -0.80 + 0.43 * k, 2.60), (0.07, 0.07, 0.10))
    lib.lathe(p, SILVER, [(2.80, 0.10), (3.20, 0.10), (3.22, 0.16), (3.30, 0.02)], centre=(0.55, 0.70), n=8)
    for k, colour in enumerate((RED, YELLOW)):
        lib.lathe(p, colour, [(1.45, 0.035), (1.60, 0.035), (1.66, 0.01)], centre=(-1.18, -0.70 + 0.11 * k), n=6)
    return p


def _cab_over(colour, front, half, **more):
    """A flat-nosed truck cab that begins at `front`; `half` is how high its roof is over the belt."""
    rows = [(front, 0.92, 1.36, 0.10), (front + 0.12, 1.0, 1.42, 0.02), (front + 1.46, 1.0, 1.42, 0), (front + 1.56, 0.98, 1.40, 0)]
    cab = [(front + 0.06, 1.46, SCREEN), (front + 0.24, 1.38 + half, WINDOW), (front + 1.06, 1.50 + half, PILLAR), (front + 1.52, 1.48 + half, END)]
    return Plan(2.36, 0.48, 1.04, rows, cab, 1.38, colour=colour, doors=(front + 0.28, front + 1.24), handles=((front + 1.10, 1.28),), front=((0.86, 0.84, 0.28, 0.18),),
                grille=(1.12, 1.24, 0.28, BLACK), bumper=(0.62, 0.0, 0.22, STEEL), mirror=(front + 0.22, 1.80), lean=0.05, cab_in=0.06, **more)


@pair(PIECES, "StreetSweeper", "GV_StreetSweeper")
def street_sweeper(p, far):
    """A street sweeper: a dirt hopper behind a small cab, a round brush before the rear wheel on each side and a roller across."""
    plan = _cab_over(WHITE, -2.95, 1.06, axles=(-2.10, 1.66), radius=0.42, rear_roof=0.90, rear=((0.94, 1.20, 0.14, 0.22),), tail=2.92, plates=(0.62, 0.96), tyre=0.26)
    vehicle(p, far, plan)
    frame_rails(p, -1.50, 2.80, 0.98)
    lib.prism(p, YELLOW, [(-1.28, 0.94), (-1.28, 2.40), (-0.90, 2.62), (1.80, 2.62), (2.90, 1.90), (2.90, 0.94)], -1.12, 1.12, plane="x")
    block(p, STEEL, (-0.95, 2.66, 0.60), (0.95, 2.925, 0.98))
    for s in SIDES:
        lib.lathe(p, BLACK, [(0.0, 0.42), (0.10, 0.36), (0.20, 0.20)], centre=(s * 0.98, -0.72), n=8 if far else 12)
        rod(p, STEEL, (s * 0.98, -0.72, 0.16), (s * 0.90, -0.72, 1.00), 0.045, n=4)
    lib.lathe(p, BLACK, [(-0.90, 0.26), (0.90, 0.26)], centre=(0.62, 0.26), axis="x", n=6 if far else 10)
    for s in SIDES:
        rod(p, STEEL, (s * 0.84, 0.62, 0.26), (s * 0.84, 0.30, 1.00), 0.045, n=4)
    block(p, BLACK, (-0.80, 0.98, 0.05), (0.80, 1.14, 0.22))                     # the nozzle behind the roller and its pipe up to the hopper
    rod(p, STEEL, (0.0, 1.06, 0.18), (0.0, 1.06, 1.00), 0.12, n=4 if far else 8)
    beacon(p, far, AMBER, 0.0, -2.10, 2.55)
    if far:
        return p
    for k in range(4):
        picture(p, YELLOW, BLACK, strip(-0.01 + 0.34 * k, 0.21 + 0.34 * k, 1.98, 2.34))
    for s in SIDES:
        for y in (-0.92, 2.20):
            p.box(AMBER, (s * 1.12, y, 1.10), (0.04, 0.14, 0.07))
    sweep(p, BLACK, [(0.0, 2.10, 2.40), (0.0, 2.50, 2.34), (0.0, 2.98, 1.80), (0.0, 2.94, 1.30)], 0.09, n=7)
    return p


@pair(PIECES, "CementMixer", "GV_CementMixer")
def cement_mixer(p, far):
    """A cement mixer: a drum with painted bands, leaning forward between two stands, a funnel over its mouth and a chute below it."""
    plan = _cab_over(WHITE, -3.60, 1.10, axles=(-2.70, 1.52), radius=0.48, rear_roof=0.98, rear=((0.92, 0.84, 0.16, 0.16),), tail=3.22, plates=(0.62, 0.74), tyre=0.38)
    vehicle(p, far, plan)
    frame_rails(p, -2.20, 3.18, 1.08)
    block(p, STEEL, (-1.08, 3.00, 0.66), (1.08, 3.22, 1.08))
    bands = [(0.0, 0.46, BLUE), (0.16, 0.82, WHITE), (0.27, 1.00, BLUE), (0.38, 1.05, WHITE), (0.52, 1.05, BLUE), (0.66, 0.94, WHITE), (0.84, 0.66, BLUE), (1.0, 0.44, STEEL)]
    leaning_drum(p, (0, -1.62, 1.90), (0, 2.66, 2.62), bands, 9 if far else 14)
    lib.prism(p, STEEL, [(-1.92, 0.98), (-1.92, 1.96), (-1.58, 2.06), (-1.28, 0.98)], -0.48, 0.48, plane="x")           # the stand with the motor
    for s in SIDES:
        rod(p, STEEL, (s * 0.40, 2.26, 1.02), (s * 0.40, 2.38, 2.28), 0.07, n=4)
        rod(p, STEEL, (s * 0.44, 3.08, 1.02), (s * 0.32, 2.80, 2.94), 0.05, n=4)
    rod(p, STEEL, (-0.42, 2.91, 2.18), (0.42, 2.91, 2.18), 0.04, n=4)           # a bar between the rear posts that the chute hangs on
    lib.skin(p, STEEL, [[(-0.24, 2.60, 2.70), (0.24, 2.60, 2.70), (0.24, 2.90, 2.70), (-0.24, 2.90, 2.70)], [(-0.40, 2.46, 3.26), (0.40, 2.46, 3.26), (0.40, 3.14, 3.26), (-0.40, 3.14, 3.26)]])
    lib.skin(p, STEEL, [[(-0.32, 2.74, 2.08), (0.32, 2.74, 2.08), (0.32, 2.74, 2.32), (-0.32, 2.74, 2.32)], [(-0.20, 3.46, 1.36), (0.20, 3.46, 1.36), (0.20, 3.54, 1.46), (-0.20, 3.54, 1.46)]])
    beacon(p, far, AMBER, 0.0, -2.50, 2.57)
    if far:
        return p
    for s in SIDES:
        x = sorted((s * 1.16, s * 0.40))
        block(p, WHITE, (x[0], 0.92, 1.03), (x[1], 2.12, 1.08))                 # mudguards
        rod(p, CHROME, (s * 0.80, 3.06, 1.00), (s * 0.80, 3.06, 2.86), 0.022, n=4)
        rod(p, CHROME, (s * 0.80, 3.06, 2.84), (s * 0.34, 2.84, 2.84), 0.022, n=4)
    block(p, STEEL, (-1.06, -1.16, 0.88), (-0.40, -0.66, 0.98))                 # the water tank stands on a shelf on the frame
    lib.lathe(p, SILVER, [(0.96, 0.22), (1.50, 0.22)], centre=(-0.84, -0.91), n=8)
    return p


@pair(PIECES, "TowFlatbed", "GV_TowFlatbed")
def tow_flatbed(p, far):
    """A flatbed tow truck: a steel bed between low rails, a winch behind the headboard, amber lamps on the cab."""
    plan = _cab_over(BLUE, -3.85, 1.06, axles=(-2.95, 1.90), radius=0.45, rear_roof=0.94, rear=((0.94, 0.78, 0.18, 0.12),), tail=3.80, plates=(0.62, 0.70), tyre=0.30)
    vehicle(p, far, plan)
    frame_rails(p, -2.45, 3.76, 1.02)
    block(p, SILVER, (-1.12, -2.14, 1.00), (1.12, 3.94, 1.13))
    block(p, STEEL, (-1.08, 3.56, 0.62), (1.08, 3.80, 1.02))
    for s in SIDES:
        x = sorted((s * 1.14, s * 1.05))
        block(p, BLUE, (x[0], -2.12, 0.98), (x[1], 3.90, 1.24))
    for z in (1.50, 1.90):
        block(p, STEEL, (-1.06, -2.10, z - 0.04), (1.06, -2.02, z + 0.04))
    for x in (-1.02, 0.0, 1.02):
        block(p, STEEL, (x - 0.04, -2.11, 1.08), (x + 0.04, -2.01, 1.98))
    light_bar(p, (AMBER, AMBER), -3.00, 2.53)
    if far:
        return p
    lib.lathe(p, STEEL, [(-0.30, 0.13), (0.30, 0.13)], centre=(-1.76, 1.24), axis="x", n=8)
    rod(p, BLACK, (0.0, -1.66, 1.30), (0.0, 1.40, 1.145), 0.014, n=3)
    block(p, CHROME, (-0.05, 1.38, 1.12), (0.05, 1.56, 1.17))                   # the hook at its end
    for s in SIDES:
        for y in (-1.20, 0.10, 2.70):
            p.box(AMBER, (s * 1.14, y, 1.10), (0.03, 0.12, 0.06))
        block(p, STEEL, (*sorted((s * 0.95, s * 0.66))[:1], -0.90, 0.56), (sorted((s * 0.95, s * 0.66))[1], 0.60, 1.02))                # tool boxes
    lib.lathe(p, "basket_orange", [(1.12, 0.14), (1.15, 0.14), (1.155, 0.09), (1.50, 0.03)], centre=(0.86, -1.80), n=8, phase=pi / 8)    # a cone for the road
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Vehicles/Service")
