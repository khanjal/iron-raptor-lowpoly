"""Parked and working vehicles of the 1950s: a hot dog cart, a delivery tricycle, a road roller and a telephone line truck, near and far
(docs/assets/briefs/curb-vehicles.md).

Run through tools/build_site_assets.py, group "curb_fifties". Own designs, no maker's and no company's. The front faces -Y.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
from curb_kit import beam, bike_wheel, crank, few, grips, parasol, roll, saddle, small_wheel, steering_wheel
from service_kit import beacon, ladder
from traffic_fifties import truck
from traffic_kit import AMBER, BLACK, CHROME, SIDES, STEEL, WHITE, block, frame_rails, pair, picture, picture_back, picture_front, rod, strip, sweep, vehicle

PIECES, _piece = lib.registry()
RED, GREEN, YELLOW, CREAM, GALV, WOOD = "cloth_red", "roof_green", "paint_yellow", "enamel_cream", "metal_galv", "wood_light"


# ===== Hot dog cart =================================================================================================
def _cart_top(p, far):
    """Two round lids, a shelf toward the customers, jars, napkins."""
    for y in (-0.34, 0.00):
        lib.lathe(p, CHROME, [(0.985, 0.15), (1.02, 0.15), (1.055, 0.06)], centre=(0.06, y), n=few(far, 7, 12))
    block(p, GALV, (-0.56, -0.52, 0.86), (-0.30, 0.50, 0.89))
    if far:
        return
    for y in (-0.34, 0.00):
        rod(p, BLACK, (0.06, y, 1.05), (0.06, y, 1.09), 0.022, n=6)
    for y in (-0.44, 0.42):           # brackets under the shelf
        rod(p, STEEL, (-0.32, y, 0.66), (-0.52, y, 0.865), 0.012, n=4)
    for y, colour in ((-0.44, "label_red"), (-0.35, YELLOW)):
        lib.lathe(p, colour, [(0.885, 0.034), (1.00, 0.034), (1.05, 0.010)], centre=(-0.46, y), n=7)
    block(p, WHITE, (-0.50, 0.20, 0.885), (-0.38, 0.36, 0.98))
    block(p, WOOD, (-0.26, 0.20, 0.975), (0.26, 0.38, 1.10))                    # a box of buns


def _cart_panels(p, far):
    """A panel on each side with a sausage in its bun."""
    for side in SIDES:                # a painted panel with a sausage in its bun
        picture(p, GALV, RED, strip(-0.52, 0.52, 0.48, 0.80), (side,))
        bun = ((-0.30, 0.03), (0.30, 0.03), (0.24, 0.12), (-0.24, 0.12)) if far else ((-0.30, 0.03), (0.30, 0.03), (0.29, 0.085), (0.22, 0.125), (-0.22, 0.125), (-0.29, 0.085))
        for up in SIDES:              # half of the bun above, half below
            picture(p, RED, "straw", [(y, 0.64 + up * h) for y, h in bun][::up], (side,))
        picture(p, RED, "rust", strip(-0.38, 0.38, 0.608, 0.672) if far else [(-0.40, 0.64), (-0.37, 0.608), (0.37, 0.608), (0.40, 0.64), (0.37, 0.672), (-0.37, 0.672)], (side,))
        for k in range(0 if far else 6):                                        # mustard
            y = -0.25 + 0.085 * k
            picture(p, "rust", YELLOW, [(y, 0.620), (y + 0.022, 0.620), (y + 0.072, 0.660), (y + 0.050, 0.660)], (side,))


@pair(PIECES, "HotDogCart50s", "GV_HotDogCart_Fifties")
def hot_dog_cart(p, far):
    """A pushcart: a bright box on two spoked wheels and a caster, steam lids, a striped umbrella, a handle at the back."""
    block(p, GALV, (-0.33, -0.60, 0.40), (0.33, 0.60, 0.99), cut=few(far, 0.0, 0.03))
    _cart_panels(p, far)
    _cart_top(p, far)
    r, axle = 0.27, 0.26
    for s, role in zip(SIDES, ("Wheel_L", "Wheel_R")):
        bike_wheel(p, far, role, (s * 0.395, axle, r), r, (0.040, 0.034))
        rod(p, STEEL, (s * 0.27, axle - 0.14, 0.41), (s * 0.27, axle, r), 0.018, n=few(far, 3, 5))
        rod(p, STEEL, (s * 0.27, axle + 0.14, 0.41), (s * 0.27, axle, r), 0.018, n=few(far, 3, 5))
        rod(p, GALV, (s * 0.24, 0.58, 0.86), (s * 0.24, 0.86, 0.94), 0.016, n=few(far, 3, 5))
    rod(p, STEEL, (-0.43, axle, r), (0.43, axle, r), 0.016, n=few(far, 3, 5))
    rod(p, GALV, (-0.30, 0.86, 0.94), (0.30, 0.86, 0.94), 0.020, n=few(far, 3, 6))
    small_wheel(p, far, "Wheel_F", (0.0, -0.46, 0.10), 0.10, 0.045, hub=STEEL, n=10)
    for s in SIDES:
        rod(p, STEEL, (s * 0.038, -0.46, 0.10), (s * 0.038, -0.44, 0.26), 0.011, n=few(far, 3, 4))
    rod(p, STEEL, (-0.046, -0.46, 0.10), (0.046, -0.46, 0.10), 0.014, n=few(far, 3, 5))
    block(p, STEEL, (-0.06, -0.50, 0.25), (0.06, -0.38, 0.41))
    rod(p, GALV, (0.22, 0.48, 0.60), (0.22, 0.48, 2.50), 0.019, n=few(far, 4, 6))
    parasol(p, far, (0.22, 0.48), 0.98, 2.04, 2.52, (RED, YELLOW))
    return p


# ===== Delivery tricycle ============================================================================================
def _trike_frame(p, far):
    """One bent tube from under the box to the saddle, stays to the rear wheel."""
    n = few(far, 4, 6)
    low, seat, rear = (0.0, 0.26, 0.30), (0.0, 0.42, 0.84), (0.0, 0.78, 0.33)
    sweep(p, GREEN, [(0.0, -0.60, 0.43), (0.0, -0.24, 0.42), low], 0.026, n=n)
    rod(p, GREEN, low, seat, 0.021, n=n)
    rod(p, GREEN, (0.0, -0.22, 0.38), (0.0, 0.37, 0.68), 0.019, n=n)
    for s in SIDES:
        rod(p, GREEN, (s * 0.030, 0.27, 0.30), (s * 0.042, rear[1], rear[2]), 0.012, n=few(far, 3, 4))
        rod(p, GREEN, (s * 0.018, 0.40, 0.76), (s * 0.042, rear[1], rear[2]), 0.011, n=few(far, 3, 4))
    rod(p, STEEL, (-0.055, rear[1], rear[2]), (0.055, rear[1], rear[2]), 0.022, n=few(far, 3, 5))
    crank(p, far, low)
    rod(p, CHROME, seat, (0.0, 0.435, 0.90), 0.013, n=few(far, 3, 5))
    saddle(p, far, (0.0, 0.42, 0.895))
    bike_wheel(p, far, "Wheel_Rear", rear, 0.33)
    if not far:                       # chain and mudguard
        lib.lathe(p, STEEL, [(-0.053, 0.046), (-0.041, 0.046)], centre=rear[1:], axis="x", n=8)
        for z in (0.385, 0.215):
            rod(p, STEEL, (-0.047, 0.26, z), (-0.047, rear[1], 0.33 + (z - 0.30) * 0.45), 0.006, n=3)
        sweep(p, GREEN, [(0.0, rear[1] + 0.365 * cos(a), rear[2] + 0.365 * sin(a)) for a in [pi * (0.05 + 0.11 * k) for k in range(8)]], 0.022, n=4)
        for s in SIDES:
            rod(p, STEEL, (s * 0.042, rear[1], rear[2]), (s * 0.021, rear[1] + 0.241, rear[2] + 0.274), 0.006, n=3)


@pair(PIECES, "DeliveryTrike50s", "GV_DeliveryTrike_Fifties")
def delivery_trike(p, far):
    """A grocer's tricycle: a tin box between two wheels in front, steered by the bar on its back, the rider behind it."""
    block(p, GREEN, (-0.31, -1.02, 0.44), (0.31, -0.28, 0.98), cut=few(far, 0.0, 0.025))
    block(p, GREEN, (-0.33, -1.04, 0.975), (0.33, -0.26, 1.025))                # the lid
    picture(p, GREEN, CREAM, strip(-0.94, -0.36, 0.54, 0.88))
    picture_front(p, GREEN, CREAM, strip(-0.23, 0.23, 0.54, 0.88))
    r, axle = 0.33, -0.62
    rod(p, STEEL, (-0.43, axle, r), (0.43, axle, r), 0.016, n=few(far, 3, 5))
    for s, role in zip(SIDES, ("Wheel_FL", "Wheel_FR")):
        bike_wheel(p, far, role, (s * 0.395, axle, r), r)
        for d in (-0.20, 0.20):
            rod(p, STEEL, (s * 0.24, axle + d, 0.45), (s * 0.24, axle, r), 0.014, n=few(far, 3, 4))
        rod(p, CHROME, (s * 0.24, -0.29, 0.84), (s * 0.24, -0.10, 1.00), 0.013, n=few(far, 3, 5))
    rod(p, CHROME, (-0.30, -0.10, 1.00), (0.30, -0.10, 1.00), 0.014, n=few(far, 3, 5))
    grips(p, far, [((s * 0.33, -0.10, 1.00), (s * 0.20, -0.10, 1.00)) for s in SIDES])
    _trike_frame(p, far)
    if not far:
        for y in (-0.90, -0.40):      # hinges of the lid on its left, a latch on its right
            p.box(CHROME, (0.322, y, 0.975), (0.03, 0.07, 0.04))
        p.box(CHROME, (-0.322, -0.65, 0.965), (0.03, 0.06, 0.08))
    return p


# ===== Road roller ==================================================================================================
def _roller_seat(p, far):
    """The platform over the rear roll: seat, steering wheel, levers, a roof on four posts."""
    block(p, STEEL, (-0.72, 0.42, 1.36), (0.72, 2.23, 1.42))
    for s in SIDES:
        for y in (0.52, 2.12):
            rod(p, YELLOW, (s * 0.66, y, 1.40), (s * 0.66, y, 2.88), 0.026, n=few(far, 3, 5))
    block(p, YELLOW, (-0.78, 0.38, 2.86), (0.78, 2.26, 2.92), cut=few(far, 0.0, 0.02))
    block(p, BLACK, (-0.25, 1.42, 1.76), (0.25, 1.82, 1.84))
    block(p, BLACK, (-0.25, 1.78, 1.82), (0.25, 1.86, 2.24))
    block(p, STEEL, (-0.10, 1.50, 1.41), (0.10, 1.74, 1.77))
    steering_wheel(p, far, (0.0, 0.98, 2.06), 0.20)
    rod(p, STEEL, (0.0, 0.98, 2.06), (0.0, 0.72, 1.41), 0.020, n=few(far, 3, 5))
    if far:
        return
    for x in (-0.34, -0.26, 0.32):
        rod(p, STEEL, (x, 0.80, 1.41), (x, 0.90, 1.92), 0.010, n=4)
        lib.lathe(p, BLACK, [(1.91, 0.022), (1.95, 0.022)], centre=(x, 0.90), n=6)
    for s in SIDES:                   # a ladder of three steps on each side, 36 cm from one to the next
        x = sorted((s * 0.74, s * 0.90))
        for z in (0.36, 0.72, 1.07):
            block(p, STEEL, (x[0], 0.50, z - 0.03), (x[1], 0.78, z))
        for y in (0.53, 0.75):
            rod(p, STEEL, (s * 0.87, y, 0.345), (s * 0.87, y, 1.06), 0.012, n=4)


@pair(PIECES, "RoadRoller50s", "GV_RoadRoller_Fifties")
def road_roller(p, far):
    """A tandem road roller: a wide steel roll before and behind, a motor under a hood between them, a seat over the rear roll."""
    roll(p, far, "Roll_Front", (0.0, -1.66, 0.51), 0.51, 0.62, STEEL)
    roll(p, far, "Roll_Rear", (0.0, 1.49, 0.635), 0.635, 0.62, STEEL)
    for s in SIDES:                   # the frame: a plate along each side of the rear roll, forward to the motor
        x = sorted((s * 0.66, s * 0.74))
        lib.prism(p, YELLOW, [(-0.95, 0.62), (-0.95, 1.06), (0.40, 1.37), (2.20, 1.37), (2.20, 1.10), (1.72, 0.52), (1.26, 0.52), (0.72, 0.62)], *x, plane="x")
        arm = sorted((s * 0.65, s * 0.73))
        block(p, YELLOW, (arm[0], -1.76, 0.42), (arm[1], -1.56, 1.20))          # the yoke of the front roll
    rod(p, STEEL, (-0.75, -1.66, 0.51), (0.75, -1.66, 0.51), 0.06, n=few(far, 4, 8))
    rod(p, STEEL, (-0.77, 1.49, 0.635), (0.77, 1.49, 0.635), 0.07, n=few(far, 4, 8))
    block(p, YELLOW, (-0.73, -1.80, 1.10), (0.73, -1.52, 1.22))
    block(p, STEEL, (-0.66, -0.94, 0.66), (0.66, 0.66, 0.92))                   # the floor of the motor, between the plates
    rod(p, STEEL, (0.0, -1.66, 1.20), (0.0, -1.66, 1.58), 0.11, n=few(far, 5, 10))
    block(p, YELLOW, (-0.42, -0.96, 0.90), (0.42, 0.46, 1.60), cut=few(far, 0.0, 0.07))
    picture_front(p, YELLOW, BLACK, strip(-0.32, 0.32, 1.38, 1.53))             # its grille, painted before the gooseneck is there
    beam(p, YELLOW, [(-1.80, 1.48), (-1.30, 1.45), (-0.80, 1.12)], 0.16, 0.22)  # over the roll, into the frame under the grille
    block(p, BLACK, (-0.33, -0.975, 1.02), (0.33, -0.95, 1.10))
    for k in range(1 if far else 5):
        picture(p, YELLOW, BLACK, strip(-0.66, 0.02, 1.33, 1.51) if far else strip(-0.66 + 0.15 * k, -0.59 + 0.15 * k, 1.33, 1.51))
    rod(p, BLACK, (0.22, -0.40, 1.58), (0.22, -0.40, 2.04), 0.035, n=few(far, 4, 7))
    _roller_seat(p, far)
    return p


# ===== Telephone line truck =========================================================================================
def _reel(p, far, at, radius, half):
    """A wooden reel of cable, lying across on its axle."""
    x, y, z = at
    n = few(far, 8, 14)
    for a in (x - half, x + half - 0.05):
        lib.lathe(p, WOOD, [(a, radius), (a + 0.05, radius)], centre=(y, z), axis="x", n=n)
    lib.lathe(p, BLACK, [(x - half + 0.02, radius * 0.76), (x + half - 0.02, radius * 0.76)], centre=(y, z), axis="x", n=n)


def _truck_lockers(p, far):
    """Tool lockers along both sides of the bed."""
    for s in SIDES:
        x = sorted((s * 1.04, s * 0.60))
        block(p, GREEN, (x[0], -0.60, 1.08), (x[1], 3.06, 1.86), cut=few(far, 0.0, 0.025))
        block(p, GREEN, (x[0], -0.60, 0.66), (x[1], 1.14, 1.12))
        block(p, GREEN, (x[0], 2.30, 0.66), (x[1], 3.06, 1.12))
    edges = (-0.56, 0.28, 1.12, 1.96, 3.00)
    for a, b in zip(edges, edges[1:]):                                          # a door each, drawn by its seam
        if far:
            picture(p, GREEN, BLACK, strip(b - 0.02, b + 0.02, 1.18, 1.78), outer=True)
            continue
        picture(p, GREEN, BLACK, strip(a + 0.04, b - 0.04, 1.18, 1.78), outer=True)
        picture(p, BLACK, GREEN, strip(a + 0.055, b - 0.055, 1.195, 1.765), outer=True)
        for s in SIDES:
            p.box(CHROME, (s * 1.045, b - 0.14, 1.50), (0.035, 0.05, 0.10))
    picture(p, GREEN, CREAM, strip(-0.54, 3.00, 1.80, 1.835), outer=True)


@pair(PIECES, "LineTruck50s", "GV_LineTruck_Fifties")
def line_truck(p, far):
    """A telephone company's truck: tool lockers along the bed, a ladder on a rack, a reel of cable, a derrick folded over the cab."""
    plan = truck(GREEN, -0.75, 1.72, tail=3.02)
    vehicle(p, far, plan)
    frame_rails(p, -0.90, 3.00, 1.04)
    block(p, STEEL, (-1.00, -0.57, 1.02), (1.00, 3.04, 1.12))
    _truck_lockers(p, far)
    _reel(p, far, (0.0, 1.42, 1.66), 0.52, 0.42)
    rod(p, STEEL, (-0.64, 1.42, 1.66), (0.64, 1.42, 1.66), 0.035, n=few(far, 3, 6))
    for s in SIDES:                   # the derrick: two legs on the lockers' rear ends that meet over the cab
        rod(p, YELLOW, (s * 0.82, 2.70, 1.84), (0.0, -1.10, 2.62), 0.040, n=few(far, 3, 6))
    block(p, STEEL, (-0.09, -1.20, 2.55), (0.09, -1.02, 2.68))
    for s in SIDES:                   # and the rest that holds them
        rod(p, STEEL, (s * 0.64, -0.48, 1.84), (s * 0.14, -0.48, 2.455), 0.026, n=few(far, 3, 5))
    rod(p, STEEL, (-0.20, -0.48, 2.44), (0.20, -0.48, 2.44), 0.030, n=few(far, 3, 5))
    for y in (-0.20, 2.40):           # a rack on the right with the ladder
        rod(p, STEEL, (-0.92, y, 1.84), (-0.92, y, 2.42), 0.022, n=few(far, 3, 5))
    for y in (-0.20, 2.40):           # it stands on a peg and leans on the posts
        rod(p, STEEL, (-0.91, y, 1.972), (-1.03, y, 1.972), 0.020, n=few(far, 3, 5))
    ladder(p, far, WOOD, -0.965, (-0.70, 2.95), (2.02, 2.36), 10)
    beacon(p, far, AMBER, 0.42, -1.00, 2.12)
    block(p, STEEL, (-0.95, 2.98, 0.66), (0.95, 3.065, 1.04))
    if far:
        return p
    block(p, STEEL, (-0.60, 3.04, 0.50), (0.60, 3.34, 0.56))                     # a step
    for s in SIDES:
        rod(p, STEEL, (s * 0.50, 3.05, 0.70), (s * 0.50, 3.10, 0.54), 0.02, n=4)
    p.box(WHITE, (0.82, 3.066, 1.36), (0.24, 0.024, 0.12))                       # the plate
    for k in range(2):                # coils of wire lying on the left locker
        lib.lathe(p, "copper" if k % 2 else BLACK, [(1.855, 0.18), (1.92, 0.18), (1.92, 0.11), (1.855, 0.11)], centre=(0.82, 0.10 + 0.44 * k), n=8, wrap=True)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Vehicles/Curb")
