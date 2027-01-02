"""Parked and working vehicles of a neon future: a courier pod, a hover bike, a repair rig and a delivery robot, near and far
(docs/assets/briefs/curb-vehicles.md).

Run through tools/build_site_assets.py, group "curb_neon". Own designs, from no film or game. The front faces -Y.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
from curb_kit import beam, grips, ram, small_wheel
from service_kit import light_bar
from traffic_kit import AMBER, BLACK, CHROME, END, LAMP, PILLAR, REAR, SCREEN, SIDES, STEEL, WHITE, WINDOW, block, frame_rails, pair, picture, picture_back, rod, strip, sweep, vehicle
from traffic_neon import CYAN, GREY, LIME, ORANGE, SHELL, TEAL, VIOLET, YELLOW, bars, neon_plan

PIECES, _piece = lib.registry()


@pair(PIECES, "NeonCourier", "GV_Courier_Neon")
def courier(p, far):
    """A courier's pod for one: a glass nose on four small wheels and a tall box with lit edges behind it."""
    plan = neon_plan(1.24, 0.20, 0.56, [(-1.50, 0.74, 0.62, 0.10), (-1.34, 0.92, 0.72, 0), (-0.80, 1.0, 0.78, 0), (1.34, 1.0, 0.80, 0), (1.44, 0.95, 0.78, 0.06)],
                     [(-1.30, 0.76, SCREEN), (-0.66, 1.40, WINDOW), (0.02, 1.54, PILLAR), (0.20, 1.50, END)], 0.72, (-0.94, 0.94), 0.25, TEAL, doors=(-0.68, 0.10), light=CYAN, tyre=0.15, lean=0.14, cab_in=0.07)
    vehicle(p, far, plan)
    bars(p, (-1.50, 0.50, 0.66), (1.45, 0.50, 0.90))
    block(p, WHITE, (-0.60, 0.24, 0.76), (0.60, 1.42, 1.72), cut=0.0 if far else 0.04)
    picture(p, WHITE, TEAL, [(0.40, 0.98), (0.80, 0.98), (1.26, 1.52), (0.86, 1.52)])
    picture(p, WHITE, VIOLET, strip(0.30, 1.36, 0.84, 0.88))
    picture_back(p, WHITE, GREY, strip(-0.48, 0.48, 0.90, 1.60))
    for s in SIDES:
        p.box(CYAN, (s * 0.585, 1.40, 1.24), (0.045, 0.05, 0.80))
    if far:
        return p
    for k in range(4):                # slats of the roll-up door
        picture_back(p, GREY, BLACK, strip(-0.48, 0.48, 1.02 + 0.14 * k, 1.03 + 0.14 * k))
    block(p, SHELL, (-0.40, 0.44, 1.70), (0.40, 1.20, 1.76))
    return p


@pair(PIECES, "NeonHoverBike", "GV_HoverBike_Neon")
def hover_bike(p, far):
    """A hover bike, parked on its skids: a lift ring before and behind, a saddle on the spine between them."""
    n = 8 if far else 14
    for y, r in ((-0.82, 0.34), (0.80, 0.38)):                                  # the lift rings lie flat
        lib.lathe(p, ORANGE, [(0.40, r), (0.56, r + 0.02), (0.56, r - 0.07), (0.40, r - 0.06)], centre=(0.0, y), n=n, wrap=True)
        lib.lathe(p, CYAN, [(0.43, r - 0.055), (0.45, r - 0.055)], centre=(0.0, y), n=n)
        lib.lathe(p, SHELL, [(0.44, 0.10), (0.60, 0.10), (0.64, 0.04)], centre=(0.0, y), n=5 if far else 9)
    lib.skin(p, ORANGE, [[(-w, y, lo), (w, y, lo), (w * 0.7, y, hi), (-w * 0.7, y, hi)] for y, w, lo, hi in
                         ((-0.56, 0.07, 0.48, 0.74), (-0.36, 0.13, 0.40, 0.88), (0.10, 0.15, 0.36, 0.76), (0.46, 0.13, 0.42, 0.74), (0.92, 0.05, 0.60, 0.80))])
    for s in SIDES:                   # cheeks of the nose that reach over the front ring to its rim
        beam(p, SHELL, [(-1.12, 0.54, s * 0.10), (-0.78, 0.68, s * 0.13), (-0.40, 0.66, s * 0.12)], 0.030, 0.10)
    block(p, BLACK, (-0.13, 0.02, 0.74), (0.13, 0.62, 0.82), cut=0.0 if far else 0.03)
    sweep(p, SHELL, [(0.32, -0.20, 1.02), (0.12, -0.34, 0.98), (-0.12, -0.34, 0.98), (-0.32, -0.20, 1.02)], 0.016, n=3 if far else 5)
    rod(p, SHELL, (0.0, -0.34, 0.99), (0.0, -0.30, 0.82), 0.035, n=4 if far else 6)
    grips(p, far, [((s * 0.33, -0.193, 1.022), (s * 0.20, -0.284, 0.996)) for s in SIDES])
    p.box(LAMP, (0.0, -1.165, 0.52), (0.24, 0.07, 0.05))
    p.box(REAR, (0.0, 1.185, 0.52), (0.30, 0.07, 0.05))
    picture(p, ORANGE, VIOLET, strip(-0.30, 0.40, 0.52, 0.56))
    for s in SIDES:
        sweep(p, STEEL, [(s * 0.30, -0.72, 0.10), (s * 0.30, -0.62, 0.025), (s * 0.30, 0.66, 0.025)], 0.025, n=4)
        for y in (-0.30, 0.30):
            rod(p, STEEL, (s * 0.10, y, 0.44), (s * 0.30, y, 0.03), 0.022, n=3 if far else 5)
        rod(p, BLACK, (s * 0.12, 0.00, 0.42), (s * 0.27, 0.00, 0.42), 0.025, n=3 if far else 5)
    if not far:
        lib.skin(p, "screen", [[(-w, y, z), (w, y, z), (w, y + 0.02, z), (-w, y + 0.02, z)] for w, y, z in ((0.13, -0.50, 0.75), (0.09, -0.40, 1.08))])
    return p


def _rig_arm(p, far):
    """A turntable with a folded arm that ends in a lamp and a claw."""
    lib.lathe(p, SHELL, [(1.14, 0.42), (1.32, 0.42), (1.32, 0.30), (1.62, 0.26)], centre=(0.0, -0.10), n=7 if far else 12)
    for s in SIDES:
        lib.prism(p, YELLOW, [(-0.30, 1.50), (-0.24, 1.98), (0.04, 1.98), (0.14, 1.50)], *sorted((s * 0.17, s * 0.24)), plane="x")
    rod(p, STEEL, (-0.27, -0.10, 1.84), (0.27, -0.10, 1.84), 0.07, n=4 if far else 8)
    beam(p, YELLOW, [(-0.16, 1.80), (0.60, 2.66), (1.10, 2.90)], 0.14, 0.26, taper=0.8)
    beam(p, YELLOW, [(0.90, 3.02), (1.30, 2.66), (2.30, 2.02)], 0.10, 0.20, taper=0.8)
    rod(p, STEEL, (-0.16, 1.08, 2.88), (0.16, 1.08, 2.88), 0.065, n=4 if far else 8)
    ram(p, far, (0.0, 0.16, 1.58), (0.0, 0.58, 2.52), 0.055, SHELL)
    block(p, SHELL, (-0.15, 2.20, 1.84), (0.15, 2.46, 2.10))
    p.box(CYAN, (0.0, 2.33, 1.83), (0.22, 0.18, 0.04))
    for s in SIDES:
        beam(p, STEEL, [(2.42, 1.94, s * 0.10), (2.60, 1.80, s * 0.14), (2.62, 1.60, s * 0.06)], 0.022, 0.06)


@pair(PIECES, "NeonRepair", "GV_RepairRig_Neon")
def repair_rig(p, far):
    """A street repair rig: a visor cab, a deck with a folded arm, drums of glowing cable, hazard stripes along its sides."""
    plan = neon_plan(2.16, 0.42, 1.04, [(-3.06, 0.86, 1.10, 0.14), (-2.90, 0.97, 1.22, 0), (-1.44, 1.0, 1.26, 0), (-1.34, 0.98, 1.24, 0)],
                     [(-2.80, 1.28, SCREEN), (-2.34, 2.10, WINDOW), (-1.72, 2.24, PILLAR), (-1.38, 2.20, END)], 1.20, (-2.24, 1.66), 0.44, YELLOW, rear_roof=0.90, doors=(-2.52, -1.62), light=AMBER,
                     rear=((0.80, 0.80, 0.30, 0.09),), tail=2.84, tyre=0.28, lean=0.08, cab_in=0.07)
    vehicle(p, far, plan)
    p.box(LAMP, (0, -3.07, 0.86), (1.50, 0.07, 0.06))
    frame_rails(p, -1.50, 2.84, 1.00, SHELL)
    block(p, YELLOW, (-1.06, -1.20, 0.96), (1.06, 2.90, 1.16))
    for s in SIDES:
        block(p, YELLOW, (*sorted((s * 1.06, s * 0.72))[:1], -1.20, 1.14), (sorted((s * 1.06, s * 0.72))[1], 2.90, 1.46))
    for k in range(5):                # hazard stripes, leaning back on both sides
        y = -1.02 + 0.78 * k
        picture(p, YELLOW, BLACK, [(y, 1.18), (y + 0.34, 1.18), (y + 0.60, 1.42), (y + 0.26, 1.42)], outer=True)
    block(p, SHELL, (-0.92, 2.74, 0.62), (0.92, 2.88, 1.00))
    _rig_arm(p, far)
    for x, colour in ((-0.34, CYAN), (0.34, VIOLET)):                           # drums of cable at the end of the deck
        lib.lathe(p, colour, [(x - 0.20, 0.27), (x + 0.20, 0.27)], centre=(1.62, 1.59), axis="x", n=8 if far else 14)
        for d in (-0.25, 0.20):
            lib.lathe(p, SHELL, [(x + d, 0.40), (x + d + 0.05, 0.40)], centre=(1.62, 1.59), axis="x", n=8 if far else 14)
    rod(p, STEEL, (-0.72, 1.62, 1.59), (0.72, 1.62, 1.59), 0.035, n=3 if far else 6)                                     # on an axle between two stands
    for s in SIDES:
        block(p, SHELL, (s * 0.67 - 0.03, 1.54, 1.15), (s * 0.67 + 0.03, 1.70, 1.66))
    light_bar(p, (AMBER, AMBER), -1.66, 2.22, 0.70)
    if far:
        return p
    for s in SIDES:
        rod(p, STEEL, (s * 0.90, -1.12, 1.45), (s * 0.90, -1.12, 1.98), 0.02, n=5)
    rod(p, STEEL, (-0.90, -1.12, 1.98), (0.90, -1.12, 1.98), 0.02, n=5)
    return p


@pair(PIECES, "NeonRobot", "GV_DeliveryRobot_Neon")
def delivery_robot(p, far):
    """A delivery robot: a box with a lid on six small wheels, a strip of light for a face, a lamp on a mast."""
    for role, y in zip("FMR", (-0.25, 0.0, 0.25)):
        for s in SIDES:
            small_wheel(p, far, f"Wheel_{role}{'L' if s > 0 else 'R'}", (s * 0.235, y, 0.10), 0.10, 0.075, hub=SHELL, n=10)
            rod(p, STEEL, (s * 0.12, y, 0.10), (s * 0.20, y, 0.10), 0.018, n=3 if far else 5)
    block(p, SHELL, (-0.17, -0.31, 0.085), (0.17, 0.31, 0.22))
    rows = [(0.215, 0.25, 0.32), (0.26, 0.285, 0.345), (0.44, 0.285, 0.345), (0.55, 0.22, 0.28)] if not far else [(0.215, 0.27, 0.335), (0.44, 0.285, 0.345), (0.55, 0.22, 0.28)]
    lib.skin(p, LIME, [corners(hx, hy, z) for z, hx, hy in rows])
    p.box("screen", (0.0, -0.345, 0.36), (0.42, 0.03, 0.12))
    for s in SIDES:
        p.box(CYAN, (s * 0.11, -0.358, 0.37), (0.07, 0.03, 0.045))
    p.box(REAR, (0.0, 0.345, 0.34), (0.36, 0.03, 0.03))
    picture(p, LIME, VIOLET, strip(-0.30, 0.30, 0.30, 0.35))
    rod(p, STEEL, (0.20, 0.25, 0.46), (0.20, 0.25, 1.18), 0.008, n=3 if far else 5)
    lib.lathe(p, AMBER, [(1.17, 0.022), (1.24, 0.022), (1.26, 0.010)], centre=(0.20, 0.25), n=5 if far else 8)
    if not far:
        block(p, SHELL, (-0.16, -0.20, 0.545), (0.16, 0.22, 0.565))
        p.box(CHROME, (0.0, -0.17, 0.57), (0.12, 0.03, 0.02))
    return p


def corners(hx, hy, z):
    """A rectangle with cut corners at height z."""
    return [(x, y, z) for x, y in lib.chamfered(0.0, 0.0, hx, hy, 0.06)]


if __name__ == "__main__":
    lib.run(PIECES, "Vehicles/Curb")
