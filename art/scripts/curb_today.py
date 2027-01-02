"""Parked and working vehicles of today: an electric cargo bike, a delivery moped, a bucket truck, a small excavator and a dock for shared bikes,
near and far (docs/assets/briefs/curb-vehicles.md).

Run through tools/build_site_assets.py, group "curb_today". Own designs, no maker's and no company's. The front faces -Y.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
from curb_kit import beam, bike_wheel, crank, grips, ram, saddle, small_wheel, track
from service_kit import beacon
from traffic_kit import (AMBER, BLACK, CHROME, END, LAMP, PILLAR, REAR, SCREEN, SIDES, STEEL, WHITE, WINDOW, Plan, block, frame_rails, pair, picture, picture_back, picture_front, rod, strip, sweep, vehicle)

PIECES, _piece = lib.registry()
PLASTIC, YELLOW, RED, BLUE, ORANGE, GREY, TEAL, WOOD = "office_dark", "paint_yellow", "label_red", "truck_blue", "basket_orange", "office_grey", "trailer_teal", "wood_light"


# ===== Cargo bike ===================================================================================================
def _box_walls(p, far):
    """An open box that widens toward its top, with a bench inside."""
    def ring(w, y0, y1, z):
        return [(w, y0, z), (w, y1, z), (-w, y1, z), (-w, y0, z)]
    rings = [ring(0.22, -0.70, -0.10, 0.34), ring(0.31, -0.80, -0.04, 0.88), ring(0.285, -0.775, -0.065, 0.88), ring(0.20, -0.68, -0.12, 0.38)]
    lib.skin(p, TEAL, rings)
    block(p, WOOD, (-0.235, -0.30, 0.54), (0.235, -0.085, 0.57))
    picture(p, TEAL, WHITE, strip(-0.66, -0.18, 0.56, 0.66), outer=True)


@pair(PIECES, "CargoBike", "GV_CargoBike")
def cargo_bike(p, far):
    """A long bicycle with a box between its small front wheel and the rider, a motor at the crank, standing on its two-legged stand."""
    n = 4 if far else 6
    front, low, seat, rear = (0.0, -1.06, 0.254), (0.0, 0.42, 0.29), (0.0, 0.60, 0.80), (0.0, 0.81, 0.33)
    bike_wheel(p, far, "Wheel_Front", front, 0.254, (0.046, 0.040))
    bike_wheel(p, far, "Wheel_Rear", rear, 0.33, (0.046, 0.040))
    _box_walls(p, far)
    sweep(p, GREY, [(0.0, -0.84, 0.60), (0.0, -0.76, 0.33), (0.0, -0.05, 0.325), low], 0.030, n=n)                           # the long tube under the box
    rod(p, GREY, (0.0, -0.05, 0.30), (0.0, 0.14, 0.98), 0.028, n=n)
    sweep(p, GREY, [(0.0, 0.08, 0.72), (0.0, 0.30, 0.50), (0.0, 0.50, 0.53)], 0.024, n=n)
    rod(p, GREY, low, seat, 0.022, n=n)
    for s in SIDES:                   # front fork, stays, stand
        rod(p, GREY, (s * 0.045, -0.90, 0.60), (s * 0.045, front[1], front[2]), 0.014, n=3 if far else 5)
        rod(p, GREY, (s * 0.035, 0.43, 0.29), (s * 0.050, rear[1], rear[2]), 0.013, n=3 if far else 4)
        rod(p, GREY, (s * 0.020, 0.57, 0.72), (s * 0.050, rear[1], rear[2]), 0.012, n=3 if far else 4)
        rod(p, STEEL, (s * 0.012, -0.22, 0.315), (s * 0.20, -0.16, 0.012), 0.012, n=3 if far else 4)
    block(p, GREY, (-0.06, -0.94, 0.585), (0.06, -0.80, 0.635))
    for y, z in ((front[1], front[2]), (rear[1], rear[2])):
        rod(p, STEEL, (-0.062, y, z), (0.062, y, z), 0.022, n=3 if far else 5)
    block(p, PLASTIC, (-0.050, 0.31, 0.22), (0.050, 0.455, 0.37), cut=0.0 if far else 0.015)                                # the motor
    crank(p, far, low)
    rod(p, CHROME, seat, (0.0, 0.625, 0.90), 0.014, n=3 if far else 5)
    saddle(p, far, (0.0, 0.62, 0.895), BLACK)
    sweep(p, PLASTIC, [(0.31, 0.30, 1.06), (0.12, 0.16, 1.04), (-0.12, 0.16, 1.04), (-0.31, 0.30, 1.06)], 0.014, n=3 if far else 5)
    rod(p, PLASTIC, (0.0, 0.135, 0.95), (0.0, 0.16, 1.045), 0.020, n=3 if far else 5)
    grips(p, far, [((s * 0.325, 0.311, 1.062), (s * 0.20, 0.219, 1.049)) for s in SIDES])
    for x in (-0.055, 0.055):         # the carrier with the battery under it
        rod(p, STEEL, (x, 0.58, 0.79), (x, 1.14, 0.79), 0.009, n=3)
        rod(p, STEEL, (x, 1.08, 0.79), (x, rear[1] + 0.005, rear[2]), 0.008, n=3)
    block(p, PLASTIC, (-0.055, 0.66, 0.73), (0.055, 1.12, 0.785))
    p.box(REAR, (0.0, 1.139, 0.755), (0.07, 0.05, 0.045))
    p.box(LAMP, (0.0, -0.965, 0.625), (0.06, 0.05, 0.06))
    if far:
        return p
    rod(p, PLASTIC, (0.0, 0.085, 0.84), (0.0, 0.130, 0.96), 0.036, n=6)            # the steering: a post in the frame, an arm, a rod under the box to the fork
    rod(p, STEEL, (0.0, -0.05, 0.285), (-0.085, -0.035, 0.270), 0.012, n=4)
    rod(p, STEEL, (-0.075, -0.035, 0.270), (-0.075, -1.035, 0.305), 0.009, n=4)
    rod(p, STEEL, (-0.040, -1.035, 0.310), (-0.085, -1.035, 0.305), 0.012, n=4)
    lib.lathe(p, STEEL, [(-0.053, 0.046), (-0.041, 0.046)], centre=rear[1:], axis="x", n=8)
    for z in (0.375, 0.205):          # the chain
        rod(p, STEEL, (-0.047, 0.42, z), (-0.047, rear[1], 0.33 + (z - 0.29) * 0.45), 0.006, n=3)
    for (_, y, z), r, a0, a1 in ((rear, 0.365, 0.02, 0.80), (front, 0.290, 0.10, 0.85)):                                  # mudguards
        sweep(p, BLACK, [(0.0, y + r * cos(pi * (a0 + (a1 - a0) * k / 6)), z + r * sin(pi * (a0 + (a1 - a0) * k / 6))) for k in range(7)], 0.020, n=4)
    p.box(BLACK, (0.0, 0.14, 1.075), (0.08, 0.05, 0.045))
    return p


# ===== Delivery moped ===============================================================================================
def _moped_shell(p, far):
    """Front shield, floor, the body under the seat and the mudguard."""
    front = [(0.17, -0.29, 0.26), (0.22, -0.40, 0.44), (0.20, -0.47, 0.70), (0.11, -0.42, 0.90)]
    lib.skin(p, RED, [[(-w, y, z), (0.0, y - 0.07, z), (w, y, z), (w, y + 0.05, z), (-w, y + 0.05, z)] for w, y, z in front])
    block(p, PLASTIC, (-0.16, -0.36, 0.22), (0.16, 0.24, 0.285))
    rows = [(0.14, 0.10, 0.25, 0.66), (0.22, 0.14, 0.30, 0.70), (0.37, 0.145, 0.45, 0.707), (0.66, 0.15, 0.47, 0.72), (0.86, 0.09, 0.52, 0.66)]
    lib.skin(p, RED, [[(-w, y, lo), (w, y, lo), (w * 0.82, y, hi), (-w * 0.82, y, hi)] for y, w, lo, hi in rows])
    lib.skin(p, BLACK, [[(-w, y, z), (w, y, z), (w * 0.85, y, z + h), (-w * 0.85, y, z + h)] for y, w, z, h in ((0.15, 0.09, 0.67, 0.06), (0.30, 0.13, 0.69, 0.09), (0.66, 0.13, 0.71, 0.09))])
    turns = [pi * (0.05 + k * 0.72 / (3 if far else 6)) for k in range(4 if far else 7)]
    lib.skin(p, RED, [[(x, -0.64 - q * cos(a), 0.215 + q * sin(a)) for x, q in ((-0.06, 0.238), (0.06, 0.238), (0.05, 0.262), (-0.05, 0.262))] for a in turns])


@pair(PIECES, "Moped", "GV_Moped")
def moped(p, far):
    """A small motor scooter as couriers ride it, with a square box on its carrier, standing on its center stand."""
    n = 3 if far else 6
    small_wheel(p, far, "Wheel_Front", (0.0, -0.64, 0.215), 0.215, 0.085)
    small_wheel(p, far, "Wheel_Rear", (0.0, 0.58, 0.215), 0.215, 0.095)
    _moped_shell(p, far)
    for s in SIDES:
        rod(p, STEEL, (s * 0.065, -0.64, 0.215), (s * 0.050, -0.45, 0.60), 0.018, n=n)
        rod(p, STEEL, (s * 0.10, 0.62, 0.215), (s * 0.11, 0.70, 0.52), 0.020, n=n)
        rod(p, STEEL, (s * 0.08, 0.20, 0.24), (s * 0.15, 0.26, 0.012), 0.014, n=n)
        rod(p, BLACK, (s * 0.20, -0.335, 1.005), (s * 0.345, -0.285, 1.015), 0.020, n=3 if far else 6)
    rod(p, STEEL, (-0.08, -0.64, 0.215), (0.08, -0.64, 0.215), 0.014, n=n)
    rod(p, STEEL, (-0.115, 0.58, 0.215), (0.115, 0.58, 0.215), 0.018, n=n)
    block(p, STEEL, (0.055, 0.20, 0.17), (0.145, 0.64, 0.33))                    # the motor beside the wheel
    rod(p, STEEL, (-0.115, 0.36, 0.24), (-0.125, 0.86, 0.33), 0.042, n=4 if far else 7)                                  # the exhaust on the other side
    block(p, STEEL, (-0.13, 0.20, 0.20), (0.13, 0.32, 0.31))
    lib.skin(p, RED, [[(-w, y0, z), (w, y0, z), (w, y1, z), (-w, y1, z)] for w, y0, y1, z in ((0.10, -0.49, -0.36, 0.88), (0.15, -0.49, -0.32, 0.97), (0.10, -0.44, -0.32, 1.04))])
    sweep(p, PLASTIC, [(0.330, -0.290, 1.014), (0.14, -0.355, 1.0), (-0.14, -0.355, 1.0), (-0.330, -0.290, 1.014)], 0.013, n=n)
    p.box(LAMP, (0, -0.485, 0.945), (0.15, 0.05, 0.085))
    p.box(REAR, (0, 0.865, 0.60), (0.13, 0.05, 0.06))
    block(p, WHITE, (-0.21, 0.52, 0.83), (0.21, 0.93, 1.22), cut=0.0 if far else 0.03)                                   # the box
    picture(p, WHITE, RED, strip(0.56, 0.89, 0.93, 1.02))
    for s in SIDES:
        rod(p, STEEL, (s * 0.09, 0.82, 0.60), (s * 0.13, 0.88, 0.84), 0.014, n=n)
        rod(p, STEEL, (s * 0.10, 0.58, 0.70), (s * 0.13, 0.58, 0.84), 0.014, n=n)
    if far:
        return p
    for s in SIDES:
        rod(p, CHROME, (s * 0.20, -0.33, 1.01), (s * 0.27, -0.38, 1.17), 0.007, n=4)
        lib.lathe(p, BLACK, [(-0.395, 0.050), (-0.375, 0.056), (-0.365, 0.048)], centre=(s * 0.275, 1.20), axis="y", n=8)
        lib.lathe(p, CHROME, [(-0.367, 0.040), (-0.361, 0.040)], centre=(s * 0.275, 1.20), axis="y", n=8)
        p.box(AMBER, (s * 0.165, -0.468, 0.80), (0.045, 0.06, 0.07))
    block(p, WHITE, (-0.085, 0.885, 0.40), (0.085, 0.905, 0.51))
    rod(p, STEEL, (0, 0.80, 0.56), (0, 0.895, 0.47), 0.012, n=4)
    block(p, PLASTIC, (-0.215, 0.515, 1.115), (0.215, 0.935, 1.13))
    return p


# ===== Bucket truck =================================================================================================
def _lockers(p, far):
    """Tool lockers along both sides of the bed, a door each drawn by its seam."""
    edges = (-0.72, 0.16, 0.62, 1.68, 2.62)
    for s in SIDES:
        x = sorted((s * 1.05, s * 0.66))
        block(p, WHITE, (x[0], -0.74, 1.02), (x[1], 2.66, 1.58), cut=0.0 if far else 0.02)
        for y0, y1 in ((-0.74, 0.62), (1.68, 2.66)):
            block(p, WHITE, (x[0], y0, 0.60), (x[1], y1, 1.05))
    for a, b in zip(edges, edges[1:]):
        if far:
            picture(p, WHITE, GREY, strip(b - 0.02, b + 0.02, 1.08, 1.50), outer=True)
            continue
        picture(p, WHITE, BLACK, strip(a + 0.04, b - 0.04, 1.08, 1.50), outer=True)
        picture(p, BLACK, WHITE, strip(a + 0.055, b - 0.055, 1.095, 1.485), outer=True)
        for s in SIDES:
            p.box(BLACK, (s * 1.055, b - 0.13, 1.30), (0.03, 0.10, 0.05))


def _boom(p, far):
    """A turret behind the cab's end of the bed; the lower arm lies forward over the cab, the upper one back over it, with the bucket at its end."""
    lib.lathe(p, GREY, [(1.10, 0.34), (1.26, 0.34), (1.26, 0.25), (1.90, 0.22)], centre=(0.0, 1.10), n=6 if far else 12)
    for s in SIDES:
        block(p, WHITE, (*sorted((s * 0.17, s * 0.23))[:1], 0.92, 1.86), (sorted((s * 0.17, s * 0.23))[1], 1.28, 2.34))
    rod(p, STEEL, (-0.25, 1.10, 2.22), (0.25, 1.10, 2.22), 0.06, n=4 if far else 8)
    beam(p, WHITE, [(1.22, 2.21), (-1.72, 2.36)], 0.15, 0.25)
    for s in SIDES:                   # the elbow
        lib.prism(p, GREY, [(-1.86, 2.24), (-1.86, 2.84), (-1.56, 2.84), (-1.50, 2.24)], *sorted((s * 0.145, s * 0.195)), plane="x")
    rod(p, STEEL, (-0.21, -1.70, 2.36), (0.21, -1.70, 2.36), 0.05, n=4 if far else 8)
    rod(p, STEEL, (-0.21, -1.70, 2.72), (0.21, -1.70, 2.72), 0.05, n=4 if far else 8)
    beam(p, WHITE, [(-1.80, 2.72), (0.50, 2.70)], 0.125, 0.22)
    beam(p, ORANGE, [(0.44, 2.70), (2.66, 2.68)], 0.095, 0.17)                    # the part that does not conduct
    ram(p, far, (0.0, 0.89, 1.60), (0.0, -0.30, 2.18), 0.055)
    block(p, GREY, (-0.10, 2.58, 2.24), (0.10, 2.78, 2.78))
    _bucket(p, far)
    rod(p, STEEL, (-0.34, -0.68, 2.10), (0.34, -0.68, 2.10), 0.035, n=3 if far else 6)                                   # the rest behind the cab
    for s in SIDES:
        rod(p, STEEL, (s * 0.80, -0.68, 1.56), (s * 0.34, -0.68, 2.10), 0.03, n=3 if far else 6)
    block(p, BLACK, (-0.17, -0.74, 2.10), (0.17, -0.62, 2.185))


def _bucket(p, far):
    """An open bucket for one, with a rim and a step."""
    def ring(hx, y0, y1, z):
        return [(hx, y0, z), (hx, y1, z), (-hx, y1, z), (-hx, y0, z)]
    rings = [ring(0.27, 2.80, 3.34, 1.66), ring(0.31, 2.76, 3.40, 2.72), ring(0.27, 2.80, 3.36, 2.72), ring(0.24, 2.83, 3.31, 1.72)]
    lib.skin(p, WHITE, rings)
    block(p, GREY, (-0.20, 2.68, 2.24), (0.20, 2.79, 2.62))
    if not far:
        lib.frame(p, BLACK, [(0.335, 2.735), (0.335, 3.425), (-0.335, 3.425), (-0.335, 2.735)], [(0.265, 2.805), (0.265, 3.355), (-0.265, 3.355), (-0.265, 2.805)], 2.69, 2.735)
        block(p, BLACK, (-0.14, 3.30, 2.08), (0.14, 3.46, 2.12))


@pair(PIECES, "BucketTruck", "GV_BucketTruck")
def bucket_truck(p, far):
    """A work truck with lockers along its bed and a folded arm with a bucket for somebody who mends lamps and wires."""
    plan = Plan(2.10, 0.50, 1.02, [(-3.42, 0.86, 1.16, 0.14), (-3.24, 0.96, 1.30, 0.04), (-2.24, 1.0, 1.38, 0), (-0.94, 1.0, 1.38, 0), (-0.84, 0.98, 1.36, 0.02)],
                [(-2.08, 1.41, SCREEN), (-1.52, 1.96, WINDOW), (-1.06, 2.04, PILLAR), (-0.87, 2.01, END)], 1.34, (-2.56, 1.16), 0.42, WHITE, rear_roof=0.92, doors=(-1.90, -0.98),
                handles=((-1.12, 1.24),), front=((0.76, 1.06, 0.26, 0.20),), rear=((0.84, 0.78, 0.22, 0.14),), tail=2.64, grille=(0.98, 1.00, 0.34, BLACK), bumper=(0.64, 0.0, 0.20, PLASTIC),
                mirror=(-1.72, 1.50), plates=(0.64, 0.66), tyre=0.27, lean=0.12, cab_in=0.10)
    vehicle(p, far, plan)
    frame_rails(p, -1.00, 2.64, 1.00)
    block(p, STEEL, (-1.00, -0.70, 1.00), (1.00, 2.64, 1.11))
    block(p, STEEL, (-0.92, 2.56, 0.56), (0.92, 2.645, 1.02))
    _lockers(p, far)
    _boom(p, far)
    beacon(p, far, AMBER, 0.62, -1.20, 2.03)
    picture(p, WHITE, ORANGE, strip(-0.70, 2.62, 1.515, 1.56), outer=True)
    if far:
        return p
    for s in SIDES:                   # feet that come down when the arm goes up, folded
        rod(p, STEEL, (s * 0.80, 0.50, 0.66), (s * 0.80, 0.50, 0.30), 0.05, n=6)
        block(p, STEEL, (s * 0.80 - 0.12, 0.38, 0.26), (s * 0.80 + 0.12, 0.62, 0.31))
    for k in range(2):                # two cones on the front bumper
        lib.lathe(p, "food_orange", [(0.74, 0.13), (0.77, 0.13), (0.77, 0.09), (1.16, 0.02)], centre=(0.30 * (1 if k else -1), -3.50), n=8)
    block(p, STEEL, (-0.46, -3.66, 0.70), (0.46, -3.38, 0.745))
    return p


# ===== Small excavator ==============================================================================================
def _digger_house(p, far):
    """The turning upper body: motor at the back, seat, levers, a roof on four posts."""
    lib.lathe(p, STEEL, [(0.46, 0.40), (0.60, 0.40)], centre=(0.0, 0.0), n=7 if far else 14)
    lib.prism(p, YELLOW, [(-0.80, 0.58), (-0.80, 0.72), (0.06, 0.72), (0.06, 1.20), (0.72, 1.20), (0.90, 1.04), (0.90, 0.66), (0.80, 0.58)], -0.74, 0.74, bevel=0.0 if far else 0.03, plane="x")
    picture(p, YELLOW, BLACK, strip(0.30, 0.66, 0.84, 1.02))
    block(p, BLACK, (-0.72, -0.78, 0.715), (0.72, 0.05, 0.735))
    for s in SIDES:
        for y, z in ((-0.72, 0.72), (0.66, 1.19)):
            rod(p, BLACK, (s * 0.68, y, z), (s * 0.64, y + (0.10 if y < 0 else 0.0), 2.38), 0.026, n=3 if far else 5)
    block(p, YELLOW, (-0.72, -0.74, 2.36), (0.72, 0.76, 2.43), cut=0.0 if far else 0.03)
    block(p, BLACK, (-0.24, -0.12, 0.72), (0.24, 0.30, 1.10))
    block(p, GREY, (-0.25, -0.18, 1.09), (0.25, 0.26, 1.17))
    block(p, GREY, (-0.25, 0.20, 1.15), (0.25, 0.30, 1.72))
    if far:
        return
    for s in SIDES:
        block(p, BLACK, (s * 0.34 - 0.05, -0.20, 0.73), (s * 0.34 + 0.05, 0.16, 1.30))
        rod(p, STEEL, (s * 0.34, -0.14, 1.29), (s * 0.33, -0.18, 1.48), 0.012, n=4)
        lib.lathe(p, BLACK, [(1.47, 0.022), (1.54, 0.026)], centre=(s * 0.33, -0.18), n=6)
        rod(p, STEEL, (s * 0.12, -0.54, 0.73), (s * 0.12, -0.60, 1.20), 0.010, n=4)


def _digger_arm(p, far):
    """Swing post, bent boom, stick and bucket, with a ram for each."""
    block(p, STEEL, (-0.14, -1.02, 0.52), (0.14, -0.78, 0.94))
    beam(p, YELLOW, [(-0.94, 0.80), (-1.34, 1.72), (-1.80, 2.06), (-2.86, 2.04)], 0.105, 0.24, taper=0.80)
    beam(p, YELLOW, [(-2.62, 2.34), (-2.84, 1.98), (-3.06, 0.72)], 0.080, 0.20, taper=0.80)
    rod(p, STEEL, (-0.13, -2.82, 2.03), (0.13, -2.82, 2.03), 0.045, n=4 if far else 8)
    rod(p, STEEL, (-0.15, -0.94, 0.80), (0.15, -0.94, 0.80), 0.050, n=4 if far else 8)
    ram(p, far, (0.0, -1.04, 0.62), (0.0, -1.58, 1.74), 0.045)
    ram(p, far, (0.0, -1.66, 2.16), (0.0, -2.60, 2.30), 0.040)
    ram(p, far, (0.0, -2.96, 1.90), (0.0, -3.24, 0.96), 0.035)
    _digger_bucket(p, far)


def _digger_bucket(p, far):
    """The bucket on its pin at the end of the stick, its mouth toward the machine, and the links that the ram turns it with."""
    knee, side = (-3.24, 0.97), 0.022
    for s in SIDES:                   # from the ram's end back to the stick and down to the bucket
        rod(p, STEEL, (s * 0.09, *knee), (s * 0.09, -3.04, 0.90), side, n=3 if far else 5)
        rod(p, STEEL, (s * 0.09, *knee), (s * 0.09, -3.25, 0.69), side, n=3 if far else 5)
    for y, z in (knee, (-3.04, 0.90)):
        rod(p, STEEL, (-0.115, y, z), (0.115, y, z), 0.028, n=3 if far else 6)
    outline = [(-3.00, 0.77), (-3.34, 0.69), (-3.40, 0.40), (-3.26, 0.10), (-2.92, 0.02), (-2.64, 0.20)]
    if far:
        lib.prism(p, STEEL, outline, -0.24, 0.24, plane="x")
        picture_back(p, STEEL, BLACK, strip(-0.20, 0.20, 0.26, 0.72))
    else:
        inner = [(-3.01, 0.735), (-3.305, 0.66), (-3.36, 0.40), (-3.235, 0.135), (-2.93, 0.058), (-2.665, 0.228)]
        lib.skin(p, STEEL, [[(-0.215, *a), (0.215, *a), (0.215, *b), (-0.215, *b)] for a, b in zip(outline, inner)])
        for s in SIDES:
            lib.prism(p, STEEL, outline, *sorted((s * 0.205, s * 0.24)), plane="x")
    for k in range(3 if far else 5):
        x = -0.20 + 0.40 * k / (2 if far else 4)
        rod(p, "metal_galv", (x, -2.72, 0.163), (x, -2.555, 0.270), 0.024, n=4)   # teeth on the lip, in line with its floor


@pair(PIECES, "MiniExcavator", "GV_MiniExcavator")
def mini_excavator(p, far):
    """A small excavator as it stands at a hole in the street: rubber tracks, a blade in front, a roof on four posts, its bucket on the ground."""
    for s in SIDES:
        track(p, far, *sorted((s * 0.55, s * 0.85)), (-1.05, 1.05), 0.26)
    block(p, STEEL, (-0.60, -0.50, 0.22), (0.60, 0.50, 0.47))
    lib.prism(p, YELLOW, [(-1.30, 0.03), (-1.36, 0.06), (-1.30, 0.20), (-1.37, 0.38), (-1.31, 0.39), (-1.24, 0.20)], -0.85, 0.85, plane="x")
    for s in SIDES:
        beam(p, STEEL, [(-0.44, 0.34, s * 0.32), (-1.28, 0.20, s * 0.32)], 0.045, 0.11)
    _digger_house(p, far)
    _digger_arm(p, far)
    return p


# ===== Dock for shared bikes ========================================================================================
@pair(PIECES, "BikeDock", "GR_BikeDock")
def bike_dock(p, far):
    """A plate with four posts that hold a shared bike's front wheel each, and a tall board with a map and a solar panel at its end. No bikes."""
    block(p, STEEL, (-1.50, -0.30, 0.0), (1.50, 0.30, 0.05))
    for k in range(4):
        x = -1.14 + 0.75 * k
        lib.prism(p, GREY, [(-0.24, 0.04), (-0.17, 0.84), (-0.05, 0.84), (0.05, 0.62), (0.10, 0.04)], x - 0.085, x + 0.085, bevel=0.0 if far else 0.012, plane="x")
        picture_front(p, GREY, TEAL, strip(x - 0.06, x + 0.06, 0.30, 0.72))
        for s in SIDES:               # jaws that take the wheel between them
            block(p, BLACK, (x + s * 0.055 - 0.014, 0.0, 0.42), (x + s * 0.055 + 0.014, 0.22, 0.56))
        p.box("glow_green", (x, -0.115, 0.845), (0.07, 0.05, 0.02))
    x0, x1 = 1.46, 1.58               # the board stands at the end of the plate, across it
    block(p, STEEL, (x0 - 0.10, -0.34, 0.0), (x1 + 0.10, 0.34, 0.06))
    block(p, GREY, (x0, -0.30, 0.05), (x1, 0.30, 2.00), cut=0.0 if far else 0.02)
    picture(p, GREY, TEAL, strip(-0.30, 0.30, 1.80, 1.96))
    picture(p, GREY, "enamel_cream", strip(-0.24, 0.24, 0.95, 1.72))
    for y0, y1, z0, z1, colour in ((-0.24, 0.24, 1.30, 1.36, WHITE), (-0.02, 0.04, 0.95, 1.72, WHITE), (-0.20, -0.06, 1.42, 1.62, "tile_green"), (0.08, 0.20, 1.02, 1.24, "tile_blue")):
        picture(p, "enamel_cream", colour, strip(y0, y1, z0, z1))
    rod(p, STEEL, (1.52, 0.0, 1.98), (1.52, 0.0, 2.62), 0.03, n=4 if far else 7)
    lib.skin(p, "navy", [[(1.52 - 0.32, y, z), (1.52 + 0.32, y, z), (1.52 + 0.32, y + 0.02, z + 0.04), (1.52 - 0.32, y + 0.02, z + 0.04)] for y, z in ((-0.26, 2.50), (0.26, 2.72))])
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Vehicles/Curb")
