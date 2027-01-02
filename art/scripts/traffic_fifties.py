"""More of the 1950s street: a hardtop, a convertible, a round-backed sedan, a small car, a panel van, a milk truck, a box truck, a stake-bed
truck and a motor scooter, near and far (docs/assets/briefs/street-traffic.md).

Run through tools/build_site_assets.py, group "traffic_fifties". Own designs, no maker's. The front faces -Y.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import era_shapes as era
import fresh_lib as lib
from traffic_kit import (BLACK, CHROME, DARK, END, LAMP, PILLAR, PLAIN, REAR, SCREEN, SIDES, STEEL, TYRE, WHITE, WINDOW, Plan, block, frame_rails,
                         half_at, pair, picture, rod, strip, sweep, vehicle)

PIECES, _piece = lib.registry()
PINK, CREAM, RED, TEAL, BLUE, GREEN, MAROON, MINT = "pink", "enamel_cream", "cloth_red", "trailer_teal", "siding_blue", "roof_green", "barn_red", "tile_green"
WOOD = "wood_light"
FIFTIES = {"wheel": PLAIN, "far_hub": (WHITE, CHROME), "round_lamps": True}
LONG = [(-2.55, 0.88, 0.90, 0.10), (-2.30, 0.97, 1.00, 0.02), (-0.95, 1.0, 1.03, 0)]                                    # hood of a big car
TAIL = [(1.75, 1.0, 1.02, 0), (2.42, 0.97, 1.02, 0.04), (2.58, 0.90, 0.96, 0.12)]
AXLES = (-1.66, 1.34)


def _bright_line(p, plan):
    """A bright strip along each side, at the waist."""
    ys = [plan.rows[1][0], *(row[0] for row in plan.rows[2:-2]), plan.rows[-2][0]]
    for s in SIDES:
        sweep(p, CHROME, [(s * (half_at(plan, y) + 0.004), y, plan.waist) for y in ys], 0.017, n=4)


def _big_car(colour, roof, cab, **more):
    return Plan(1.96, 0.24, 0.80, [*LONG, *more.pop("middle", []), *TAIL], cab, 0.99, AXLES, 0.355, colour, roof, front=((0.72, 0.78, 0.22, 0.20),), rear=((0.78, 0.80, 0.16, 0.16),),
                grille=(0.70, 1.02, 0.20, CHROME), bumper=(0.47, 0.50, 0.15, CHROME), mirror=(-0.72, 1.02), plates=(0.47, 0.68), lean=0.22, **FIFTIES, **more)


@pair(PIECES, "Hardtop50s", "GV_Hardtop_Fifties")
def hardtop(p, far):
    """A two-door without a post between its side windows: pink under a cream roof, wrapped screens."""
    plan = _big_car(PINK, CREAM, [(-1.02, 1.05, SCREEN), (-0.66, 1.42, WINDOW), (-0.10, 1.50, WINDOW), (0.72, 1.50, PILLAR), (0.98, 1.46, SCREEN), (1.42, 1.05, END)],
                    doors=(-0.86, 0.66), handles=((0.50, 0.93),))
    vehicle(p, far, plan)
    if not far:
        _bright_line(p, plan)
        sweep(p, CHROME, [(0, -2.46, 0.97), (0, -2.24, 1.03), (0, -1.10, 1.055)], [0.014, 0.024, 0.012], n=4)
    return p


SEATS = ((-0.16, 0.50), (0.78, 0.50))           # (y of the back rest's foot, height of the cushion) of the two benches


@pair(PIECES, "Convertible50s", "GV_Convertible_Fifties")
def convertible(p, far):
    """A two-door with its top down: two benches in an open cabin, a wrapped screen, the folded top behind."""
    well = [(-0.94, 1.0, 1.03, 0, 0.40), (1.12, 1.0, 1.02, 0, 0.40), (1.13, 1.0, 1.02, 0)]
    plan = _big_car(RED, WHITE, [], middle=well, doors=(-0.86, 0.66), handles=((0.50, 0.93),))
    plan.mirror = ()
    vehicle(p, far, plan)
    for y, z in SEATS:
        block(p, CREAM, (-0.76, y - 0.50, 0.38), (0.76, y + 0.02, z))
        rows = [[(-0.76, y + d + back, h), (0.76, y + d + back, h), (0.76, y + d + back + 0.14, h), (-0.76, y + d + back + 0.14, h)] for h, back, d in ((0.40, 0.0, 0.0), (1.02, 0.13, 0.0))]
        lib.skin(p, CREAM, rows)
    block(p, WHITE, (-0.80, 1.06, 0.98), (0.80, 1.46, 1.12), cut=0.0 if far else 0.05)                                  # the folded top
    glass = [[(s * 0.80, -1.04, 1.01), (s * 0.68, -0.72, 1.40)] for s in (-1, 1)]
    thick = 0.012
    a, b, c, d = glass[0][0], glass[0][1], glass[1][1], glass[1][0]
    lib.skin(p, plan.glass, [[(x, y + way * thick, z) for x, y, z in (a, b, c, d)] for way in SIDES])
    sweep(p, CHROME, [(-0.80, -1.04, 1.00), b, c, (0.80, -1.04, 1.00)], 0.026, n=3 if far else 5)
    block(p, RED, (-0.80, -1.00, 0.84), (0.80, -0.80, 1.03))                                                            # the dash
    if far:
        return p
    sweep(p, BLACK, [(0.38 + 0.19 * cos(2 * pi * k / 10), -0.60 + 0.07 * sin(2 * pi * k / 10), 0.90 + 0.18 * sin(2 * pi * k / 10)) for k in range(10)], 0.014, n=4, closed=True)
    rod(p, BLACK, (0.38, -0.84, 0.86), (0.38, -0.60, 0.90), 0.022, n=5)
    rod(p, BLACK, (0.20, -0.60, 0.90), (0.56, -0.60, 0.90), 0.012, n=4)
    _bright_line(p, plan)
    for k, (x, (y, z)) in enumerate([(x, seat) for seat in SEATS for x in (0.38, -0.38)], 1):                            # the driver sits on the left
        p.slot(f"Seat_{k}", (x, y - 0.16, z + 0.08), (0.45, 0.45, 0.9))
    return p


ROUND = [(-2.42, 0.74, 0.84, 0.14), (-2.24, 0.90, 1.00, 0.04), (-1.70, 0.98, 1.08, 0), (-0.95, 1.0, 1.10, 0), (1.10, 1.0, 1.10, 0), (1.75, 0.98, 1.06, 0), (2.22, 0.88, 0.90, 0.05),
         (2.42, 0.72, 0.76, 0.14)]


@pair(PIECES, "RoundSedan50s", "GV_RoundSedan_Fifties")
def round_sedan(p, far):
    """A sedan of the late 1940s, still everywhere ten years later: tall, a high round hood, a back in one slope."""
    plan = Plan(1.84, 0.27, 0.84, ROUND, [(-0.98, 1.13, SCREEN), (-0.58, 1.55, WINDOW), (0.02, 1.64, PILLAR), (0.11, 1.64, WINDOW), (0.78, 1.61, PILLAR), (1.16, 1.50, SCREEN), (1.66, 1.11, END)],
                1.06, (-1.50, 1.34), 0.36, GREEN, doors=(-0.84, 0.06, 0.88), handles=((-0.08, 0.99), (0.20, 0.99)), front=((0.58, 0.80, 0.20, 0.19),), rear=((0.56, 0.72, 0.11, 0.11),),
                grille=(0.58, 0.66, 0.24, CHROME), bumper=(0.44, 0.44, 0.13, CHROME), mirror=(-0.70, 1.10), plates=(0.44, 0.60), lean=0.24, **FIFTIES)
    vehicle(p, far, plan)
    if not far:
        sweep(p, CHROME, [(0, -2.33, 0.96), (0, -2.20, 1.04), (0, -1.05, 1.135)], [0.014, 0.022, 0.012], n=4)
    return p


@pair(PIECES, "SmallCar50s", "GV_SmallCar_Fifties")
def small_car(p, far):
    """A small round import: short nose, one dome of a roof, little wheels."""
    plan = Plan(1.44, 0.20, 0.62, [(-1.56, 0.72, 0.66, 0.12), (-1.40, 0.90, 0.78, 0.03), (-0.85, 1.0, 0.89, 0), (0.95, 1.0, 0.89, 0), (1.38, 0.92, 0.80, 0.03), (1.58, 0.74, 0.64, 0.12)],
                [(-0.86, 0.92, SCREEN), (-0.46, 1.27, WINDOW), (0.00, 1.36, WINDOW), (0.34, 1.35, PILLAR), (0.62, 1.28, SCREEN), (1.12, 0.92, END)], 0.85, (-1.02, 1.02), 0.265, BLUE, CREAM,
                doors=(-0.66, 0.30), handles=((0.16, 0.80),), front=((0.44, 0.64, 0.17, 0.16),), rear=((0.44, 0.58, 0.09, 0.09),), bumper=(0.34, 0.34, 0.09, CHROME),
                mirror=(-0.60, 0.88), plates=(0.34, 0.50), tyre=0.14, lean=0.24, cab_in=0.10, **FIFTIES)
    return vehicle(p, far, plan)


@pair(PIECES, "PanelVan50s", "GV_PanelVan_Fifties")
def panel_van(p, far):
    """A delivery van on a pickup's frame: round hood, closed sides, two doors with small dark windows at the back."""
    plan = Plan(1.90, 0.36, 0.88, [(-2.36, 0.80, 0.98, 0.12), (-2.18, 0.93, 1.10, 0.03), (-1.50, 1.0, 1.17, 0), (2.42, 1.0, 1.18, 0), (2.54, 0.94, 1.14, 0.08)],
                [(-0.96, 1.21, SCREEN), (-0.60, 1.73, WINDOW), (-0.06, 1.90, PILLAR), (0.80, 1.96, PILLAR), (2.20, 1.94, PILLAR), (2.46, 1.84, END)], 1.14, (-1.52, 1.46), 0.37, MAROON,
                doors=(-0.82, 0.04), handles=((-0.10, 1.05),), front=((0.66, 0.86, 0.20, 0.19),), rear=((0.80, 0.92, 0.10, 0.10),), grille=(0.72, 0.82, 0.30, CHROME),
                bumper=(0.50, 0.50, 0.14, CHROME), mirror=(-0.72, 1.20), plates=(0.50, 0.74), lean=0.14, cab_in=0.09, **FIFTIES)
    vehicle(p, far, plan)
    picture(p, MAROON, CREAM, strip(0.84, 2.16, 1.36, 1.66))                                                          # a blank sign on both sides
    if not far:
        for s in SIDES:
            p.box(BLACK, (s * 0.30, 2.462, 1.52), (0.34, 0.05, 0.24))
        block(p, BLACK, (-0.008, 2.43, 1.20), (0.008, 2.475, 1.76))
    return p


@pair(PIECES, "MilkTruck50s", "GV_MilkTruck_Fifties")
def milk_truck(p, far):
    """A snub-nosed dairy truck, tall enough to stand in: white over teal, a bottle on each side, crates on its roof rack."""
    plan = Plan(1.90, 0.36, 0.86, [(-2.36, 0.76, 0.92, 0.12), (-2.20, 0.90, 1.06, 0.03), (-1.78, 1.0, 1.16, 0), (2.24, 1.0, 1.18, 0), (2.36, 0.95, 1.14, 0.08)],
                [(-1.66, 1.20, SCREEN), (-1.38, 1.96, WINDOW), (-0.66, 2.14, PILLAR), (0.60, 2.20, PILLAR), (2.10, 2.18, PILLAR), (2.28, 2.10, END)], 1.13, (-1.36, 1.28), 0.36, TEAL, WHITE,
                doors=(-1.34, -0.52), handles=((-0.66, 1.06),), front=((0.58, 0.80, 0.19, 0.18),), rear=((0.78, 0.96, 0.10, 0.10),), grille=(0.64, 0.62, 0.20, CHROME),
                bumper=(0.48, 0.48, 0.13, CHROME), mirror=(-1.46, 1.34), plates=(0.48, 0.76), lean=0.08, cab_in=0.09, **FIFTIES)
    vehicle(p, far, plan)
    bottle = [(1.34, 0.11), (1.58, 0.11), (1.68, 0.05), (1.80, 0.05)]                                                    # a milk bottle on each side, as a flat picture
    for (z0, r0), (z1, r1) in zip(bottle, bottle[1:]):
        picture(p, WHITE, TEAL, [(0.95 - r0, z0), (0.95 + r0, z0), (0.95 + r1, z1), (0.95 - r1, z1)])
    for x in (-0.58, 0.58):
        rod(p, STEEL, (x, 0.56, 2.25), (x, 1.72, 2.25), 0.02, n=3 if far else 4)
    for y in (0.82, 1.45):
        block(p, STEEL, (-0.60, y - 0.02, 2.16), (0.60, y + 0.02, 2.245))
    for x, y in ((-0.28, 0.82), (0.28, 0.82), (0.0, 1.45)):
        block(p, WOOD, (x - 0.24, y - 0.20, 2.235), (x + 0.24, y + 0.20, 2.47))
    return p


def _truck(colour, y, length_back, **more):
    """The cab of a medium truck with its hood, ending at `y`; the rear axle at `length_back`."""
    rows = [(y - 2.68, 0.80, 1.16, 0.12), (y - 2.48, 0.92, 1.30, 0.03), (y - 1.55, 1.0, 1.38, 0), (y - 0.10, 1.0, 1.38, 0), (y, 0.97, 1.36, 0.02)]
    cab = [(y - 1.36, 1.42, SCREEN), (y - 1.06, 1.98, WINDOW), (y - 0.40, 2.15, PILLAR), (y - 0.08, 2.10, END)]
    return Plan(2.06, 0.50, 1.06, rows, cab, 1.34, (y - 1.96, length_back), 0.46, colour, rear_roof=0.96, doors=(y - 1.20, y - 0.24), handles=((y - 0.36, 1.25),),
                front=((0.70, 1.02, 0.22, 0.21),), rear=((0.86, 0.80, 0.13, 0.13),), grille=(0.86, 0.90, 0.36, CHROME), bumper=(0.62, 0.0, 0.18, CHROME), mirror=(y - 1.12, 1.50),
                plates=(0.62, 0.80), tyre=0.26, lean=0.16, cab_in=0.13, **{**FIFTIES, "far_hub": (TYRE, WHITE)}, **more)


@pair(PIECES, "BoxTruck50s", "GV_BoxTruck_Fifties")
def box_truck(p, far):
    """A moving truck: a round cab before a tall box with rounded corners and a stripe."""
    plan = _truck(GREEN, -0.95, 2.10, tail=3.66)
    vehicle(p, far, plan)
    frame_rails(p, -1.10, 3.60, 1.04)
    block(p, CREAM, (-1.10, -0.80, 1.02), (1.10, 3.70, 3.02), cut=0.0 if far else 0.08)
    picture(p, CREAM, GREEN, strip(-0.70, 3.60, 1.62, 1.86))
    block(p, STEEL, (-1.02, 3.52, 0.68), (1.02, 3.66, 1.04))
    if not far:
        for s in SIDES:
            p.box(CHROME, (s * 0.10, 3.71, 1.95), (0.04, 0.05, 1.50))
    return p


def _stakes(p, far):
    """The fence round the bed: posts, and boards along the sides and across the ends."""
    posts = (-0.42, 1.39, 3.20) if far else (-0.42, 0.49, 1.39, 2.30, 3.20)
    boards = (1.36, 1.86) if far else (1.32, 1.58, 1.84)
    for s in SIDES:
        for y in posts:
            p.box("wood_dark", (s * 1.02, y, 1.52), (0.06, 0.08, 0.86))
        for z in boards:
            p.box(WOOD, (s * 1.055, 1.39, z), (0.035, 3.78, 0.14))
    for y in (-0.465, 3.245):
        for z in boards:
            p.box(WOOD, (0, y, z + 0.004), (2.06, 0.035, 0.132))


@pair(PIECES, "StakeTruck50s", "GV_StakeTruck_Fifties")
def stake_truck(p, far):
    """A flatbed with a fence of wooden stakes round its load of crates."""
    plan = _truck(RED, -0.65, 1.90, tail=3.22)
    vehicle(p, far, plan)
    frame_rails(p, -0.80, 3.20, 1.04)
    block(p, WOOD, (-1.08, -0.50, 1.02), (1.08, 3.28, 1.14))
    block(p, STEEL, (-1.00, 3.10, 0.70), (1.00, 3.22, 1.04))
    _stakes(p, far)
    for x, y, h in ((-0.48, 0.30, 0.62), (0.46, 0.34, 0.90), (-0.44, 1.50, 0.86), (0.48, 1.56, 0.60), (0.0, 2.60, 0.72)):
        block(p, "tan" if h > 0.7 else MINT, (x - 0.42, y - 0.48, 1.13), (x + 0.42, y + 0.48, 1.13 + h))
    return p


# ===== Motor scooter ================================================================================================
SCOOTER_AXLES, SCOOTER_WHEEL = (-0.60, 0.58), 0.215


def _scooter_wheel(p, far, role, y):
    r = SCOOTER_WHEEL
    if far:
        era.plain_wheel(p, 1, (0.05, y, r), r, 0.10, WHITE, CHROME)
        return
    half = [(0.05, r * 0.55, CHROME), (0.05, r * 0.66, WHITE), (0.045, r * 0.92, TYRE), (0.02, r, TYRE)]
    with p.part(role, pivot=(0, y, r), kind="spin", axis="x", limit=360.0):
        profile = [(0.05 + d, q, c) for d, q, c in half] + [(0.05 - d, q, c) for (d, q, _), c in zip(reversed(half), (TYRE, WHITE, CHROME, CHROME))]
        era.turned_wheel(p, 1, (0.05, y, r), profile, 14)


def _scooter_shell(p, far, colour):
    """Shield, floor, the cover of the motor with a round one on each side, and the front mudguard."""
    shield = [(0.20, -0.36, 0.24), (0.25, -0.43, 0.42), (0.24, -0.47, 0.70), (0.15, -0.46, 0.86)]
    lib.skin(p, colour, [[(-w, y, z), (w, y, z), (w, y + 0.03, z), (-w, y + 0.03, z)] for w, y, z in shield])
    block(p, colour, (-0.18, -0.40, 0.21), (0.18, 0.28, 0.26))
    lib.skin(p, colour, [[(-w, y, lo), (w, y, lo), (w * 0.8, y, hi), (-w * 0.8, y, hi)] for y, w, lo, hi in ((0.18, 0.10, 0.24, 0.58), (0.26, 0.12, 0.44, 0.74), (0.72, 0.12, 0.45, 0.72), (0.86, 0.07, 0.40, 0.56))])
    for s in SIDES:                                                            # covers over the motor
        x = sorted((s * 0.085, s * 0.21))
        pts = [(0.53 + 0.29 * cos(2 * pi * k / (6 if far else 10)), 0.47 + 0.155 * sin(2 * pi * k / (6 if far else 10))) for k in range(6 if far else 10)]
        lib.prism(p, colour, pts, x[0], x[1], bevel=0.0 if far else 0.03, plane="x")
    r, turns = SCOOTER_WHEEL, [pi * (-0.06 + k * 0.78 / (3 if far else 6)) for k in range(4 if far else 7)]                  # a mudguard round the top of the wheel
    lib.skin(p, colour, [[(x, SCOOTER_AXLES[0] - q * cos(a), r + q * sin(a)) for x, q in ((-0.07, r + 0.025), (0.07, r + 0.025), (0.06, r + 0.05), (-0.06, r + 0.05))] for a in turns])


def _scooter_bars(p, far, colour, n):
    """Forks, column, handlebar and the lamp before it."""
    rod(p, CHROME, (0.075, -0.60, 0.215), (0.045, -0.46, 0.60), 0.022, n=n)
    rod(p, CHROME, (-0.075, -0.60, 0.215), (-0.045, -0.46, 0.60), 0.022, n=n)
    rod(p, CHROME, (-0.085, -0.60, 0.215), (0.085, -0.60, 0.215), 0.018, n=n)
    rod(p, CHROME, (-0.12, 0.58, 0.215), (0.12, 0.58, 0.215), 0.022, n=n)
    for s in SIDES:
        rod(p, CHROME, (s * 0.085, 0.58, 0.215), (s * 0.095, 0.50, 0.40), 0.022, n=n)
    rod(p, colour, (0, -0.455, 0.55), (0, -0.415, 0.98), 0.035, n=n)
    block(p, colour, (-0.10, -0.50, 0.90), (0.10, -0.37, 1.01))
    sweep(p, CHROME, [(-0.34, -0.34, 0.985), (-0.12, -0.42, 0.965), (0.12, -0.42, 0.965), (0.34, -0.34, 0.985)], 0.016, n=3 if far else 6)
    for s in SIDES:
        rod(p, BLACK, (s * 0.24, -0.376, 0.976), (s * 0.35, -0.336, 0.986), 0.022, n=3 if far else 7)
    if far:
        p.box(LAMP, (0, -0.50, 0.955), (0.11, 0.05, 0.10))
    else:
        era.round_lamp(p, LAMP, (0, -0.515, 0.955), 0.052, 0.05)


@pair(PIECES, "Scooter50s", "GV_MotorScooter_Fifties")
def motor_scooter(p, far):
    """A motor scooter: a shield before the legs, a flat floor, two round side covers over the motor, and a saddle."""
    colour, n = MINT, 5 if far else 10
    for role, y in zip(("Wheel_Front", "Wheel_Rear"), SCOOTER_AXLES):
        _scooter_wheel(p, far, role, y)
    _scooter_shell(p, far, colour)
    _scooter_bars(p, far, colour, n)
    p.box(REAR, (0, 0.862, 0.50), (0.07, 0.05, 0.05))
    block(p, "leather_brown", (-0.13, 0.20, 0.735), (0.13, 0.76, 0.81), cut=0.0 if far else 0.03)
    block(p, WHITE, (-0.09, 0.855, 0.35), (0.09, 0.875, 0.455))
    rod(p, DARK, (0, 0.80, 0.42), (0, 0.865, 0.42), 0.02, n=4)
    if not far:
        p.slot("Seat_1", (0.0, 0.34, 0.89), (0.4, 0.4, 0.9))
        for s in SIDES:
            p.slot(f"Hand_{era.letter(s)}", (s * 0.30, -0.355, 0.981), (0.1, 0.1, 0.1))
            p.slot(f"Foot_{era.letter(s)}", (s * 0.12, -0.10, 0.262), (0.12, 0.28, 0.1))
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Vehicles/Traffic")
