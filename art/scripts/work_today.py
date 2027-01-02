"""Farm, dock and boat-ramp vehicles of today: a wagon of round bales, a large harvester, a reach stacker with a container and a boat on its trailer
(docs/assets/briefs/work-vehicles.md). Today's tractor is GV_Tractor_01 (site_countryside.py).

Run through tools/build_site_assets.py, group "work_today". Own designs, no maker's. The front faces -Y.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import work_kit as kit
from work_kit import AMBER, BLACK, CHROME, LAMP, REAR, SIDES, STEEL, WHITE, block, field_wheel, lib, mudguard, picture, picture_back, ram, rod, strip, sweep, wheel

PIECES, piece = lib.registry()
GREEN, STRAW, HAY, YELLOW, GREY, BLUE = "tractor_green", "straw", "hay", "paint_yellow", "office_grey", "truck_blue"


# ===== Round bales ==================================================================================================
def _round_bale(p, x, y, z, radius=0.60, half=0.60):
    """A bale lying across the wagon: net around it, its rolled straw seen at both ends."""
    rows = [(x + half - 0.03, 0.24, STRAW), (x + half - 0.005, 0.38, HAY), (x + half - 0.02, radius - 0.06, STRAW)]
    far = [(2 * x - a, r, c) for a, r, c in rows[::-1]]
    kit.turned(p, [*rows, (x + half - 0.06, radius, HAY), (x - half + 0.06, radius, HAY), *far], (y, z), 12)


@piece("BaleWagon")
def bale_wagon():
    """A flat steel trailer with two axles, round bales in two layers, held by a rail at each end."""
    p = lib.Prop("GV_BaleWagon_01")
    block(p, GREEN, (-1.22, -3.05, 0.90), (1.22, 3.05, 1.00))
    for k in range(7):
        block(p, STEEL, (-1.18, -2.85 + 0.95 * k - 0.04, 0.82), (1.18, -2.85 + 0.95 * k + 0.04, 0.905))
    for s in SIDES:
        block(p, GREEN, (s * 0.45 - 0.06, -3.00, 0.62), (s * 0.45 + 0.06, 3.00, 0.83))
        for y in (0.55, 1.55):
            wheel(p, (s * 0.90, y, 0.40), 0.40, 0.28, WHITE)
            block(p, STEEL, (s * 0.45 - 0.08, y - 0.09, 0.34), (s * 0.45 + 0.08, y + 0.09, 0.64))
        for end in (-1, 1):
            rod(p, GREEN, (s * 1.02, end * 2.98, 0.98), (s * 1.02, end * 3.12, 2.20), 0.040, n=5)
        p.box(REAR, (s * 0.98, 3.065, 0.95), (0.26, 0.05, 0.08))
        p.box(AMBER, (s * 1.225, -1.4, 0.95), (0.03, 0.12, 0.06))
        rod(p, STEEL, (s * 0.45, -2.98, 0.72), (0.0, -4.45, 0.58), 0.055, n=5)
    for end in (-1, 1):
        for z, out in ((1.58, 3.05), (2.16, 3.115)):
            rod(p, GREEN, (-1.04, end * out, z), (1.04, end * out, z), 0.035, n=5)
    for y in (0.55, 1.55):
        kit.axle(p, y, 0.40, 0.92, 0.045)
    block(p, STEEL, (-0.07, -4.66, 0.53), (0.07, -4.36, 0.62), cut=0.02)
    rod(p, STEEL, (0.0, -3.78, 0.66), (0.0, -3.78, 0.06), 0.040, n=5)
    rod(p, STEEL, (-0.22, -3.78, 0.645), (0.22, -3.78, 0.645), 0.040, n=4)
    block(p, STEEL, (-0.12, -3.90, 0.03), (0.12, -3.66, 0.07))
    for s in SIDES:
        for k in range(4):
            _round_bale(p, s * 0.605, -2.25 + 1.5 * k, 1.60, 0.60)
        for k in range(3):
            _round_bale(p, s * 0.605, -1.5 + 1.5 * k, 2.53, 0.60)
    return p


# ===== Harvester ====================================================================================================
def _big_body(p):
    """Tall sides with one large flap each, narrower low down between the wheels, and the straw chopper behind."""
    lib.prism(p, GREEN, [(-0.85, 1.05), (-0.85, 2.05), (4.60, 2.05), (4.95, 1.70), (4.75, 1.25), (3.90, 1.25), (2.60, 1.00)], -1.08, 1.08, bevel=0.04, plane="x")
    lib.prism(p, GREEN, [(-0.80, 2.02), (-0.80, 3.02), (3.70, 3.02), (4.55, 2.80), (5.00, 2.30), (4.90, 2.02)], -1.55, 1.55, bevel=0.06, plane="x")
    lib.prism(p, GREEN, [(0.70, 1.30), (0.85, 2.05), (2.95, 2.05), (2.80, 1.30)], -1.50, 1.50, bevel=0.05, plane="x")
    picture(p, GREEN, YELLOW, strip(-0.55, 4.35, 2.22, 2.34))
    picture(p, GREEN, BLACK, strip(2.60, 4.00, 2.48, 2.86))
    for k in range(5):
        for s in SIDES:
            p.box(STEEL, (s * 1.545, 3.30, 2.52 + 0.075 * k), (0.03, 1.34, 0.03))
    picture(p, GREEN, STEEL, strip(1.00, 1.03, 1.42, 1.98))
    block(p, BLACK, (-0.95, 4.60, 1.20), (0.95, 5.10, 1.66), cut=0.06)
    for k in range(5):
        block(p, STEEL, (-0.72 + 0.36 * k - 0.02, 4.90, 1.02), (-0.72 + 0.36 * k + 0.02, 5.12, 1.24))
    for s in SIDES:
        p.box(REAR, (s * 1.30, 4.94, 2.20), (0.22, 0.12, 0.12))
        p.box(AMBER, (s * 1.02, 4.94, 2.20), (0.14, 0.12, 0.12))


def _big_wheels(p):
    for s in SIDES:
        field_wheel(p, (s * 1.66, -0.55, 0.96), 0.96, 0.76, YELLOW, lugs=13)
        field_wheel(p, (s * 1.34, 3.75, 0.64), 0.64, 0.46, YELLOW, lugs=10)
        block(p, STEEL, (s * 1.05 - 0.10, 3.58, 0.50), (s * 1.05 + 0.10, 3.92, 0.80))
    lib.lathe(p, STEEL, [(-1.60, 0.14), (-1.10, 0.22), (1.10, 0.22), (1.60, 0.14)], centre=(-0.55, 0.96), axis="x", n=8)
    block(p, STEEL, (-1.26, 3.65, 0.56), (1.26, 3.85, 0.74))
    block(p, STEEL, (-0.20, 3.60, 0.70), (0.20, 3.90, 1.32))


@piece("Combine")
def combine():
    """A large harvester with a closed cab, a wide head with its reel, grain in the open tank and the unloading pipe folded along its left side."""
    p = lib.Prop("GV_Combine_01")
    _big_body(p)
    _big_wheels(p)
    kit.glass_cab(p, 0.92, (-2.42, -0.86), (1.96, 3.66), GREEN, GREEN, 0.16)
    block(p, STEEL, (-0.95, -2.40, 1.84), (0.95, -0.80, 1.98))
    block(p, STEEL, (0.90, -2.40, 1.85), (1.42, -1.56, 1.97))
    for s in SIDES:
        for x in (0.30, 0.62):
            p.box(LAMP, (s * x, -2.69, 3.70), (0.20, 0.06, 0.09))
        sweep(p, BLACK, [(s * 0.885, -2.53, 3.40), (s * 1.34, -2.56, 3.40), (s * 1.34, -2.56, 3.16)], 0.022, n=4)
        block(p, BLACK, (s * 1.34 - 0.11, -2.59, 2.80), (s * 1.34 + 0.11, -2.53, 3.20), cut=0.02)
        rod(p, AMBER, (s * 0.80, -1.10, 3.76), (s * 0.80, -1.10, 3.92), 0.055, n=7)
    kit.steps(p, 1.44, 1.90, -1.745, (0.46, 2.00), 6)
    block(p, STEEL, (1.38, -1.72, 1.88), (1.92, -1.50, 1.97))
    kit.rail(p, [(1.38, -2.36, 1.97), (1.38, -1.96, 1.97)], 0.95, YELLOW)
    for y in (-1.72, -1.52):
        rod(p, YELLOW, (1.90, y, 1.95), (1.90, y, 2.80), 0.018, n=4)
    kit.tank(p, GREEN, 1.36, (-0.68, 1.95), (3.00, 3.72), 0.20, 0.20)
    sweep(p, GREEN, [(1.40, 0.10, 2.80), (1.72, 0.10, 3.02), (1.84, 0.50, 3.16), (1.84, 5.60, 3.16)], 0.17, n=8)
    rod(p, BLACK, (1.84, 5.58, 3.16), (1.84, 5.86, 3.02), 0.18, n=8)
    rod(p, STEEL, (1.40, 4.00, 2.70), (1.84, 4.00, 3.06), 0.05, n=4)
    rod(p, BLACK, (-0.90, 2.60, 2.98), (-0.90, 2.60, 3.50), 0.075, n=8)
    lib.skin(p, GREEN, [[(-0.66, y, lo), (0.66, y, lo), (0.66, y, hi), (-0.66, y, hi)] for y, lo, hi in ((-0.82, 1.12, 1.80), (-3.42, 0.34, 0.98))])
    for s in SIDES:
        ram(p, False, (s * 0.80, -0.80, 0.98), (s * 0.80, -2.90, 0.52), 0.060)
        rod(p, STEEL, (s * 0.62, -2.90, 0.58), (s * 0.84, -2.90, 0.52), 0.045, n=5)
    kit.header(p, YELLOW, 3.80, -3.36, deep=1.25, tall=1.16)
    kit.reel(p, 3.68, (-4.52, 1.20), 0.56, YELLOW, BLACK, (-3.44, 1.10))
    return p


# ===== Reach stacker ================================================================================================
BOOM = ((3.20, 3.72), (-4.92, 4.66))


def _stacker_frame(p):
    """Frame, counterweight, tower for the boom, wheels: four in front that carry the load, two behind that steer."""
    block(p, YELLOW, (-0.98, -3.90, 0.62), (0.98, 3.20, 1.50), cut=0.06)
    lib.prism(p, YELLOW, [(2.55, 0.66), (2.55, 1.95), (3.90, 1.95), (4.40, 1.60), (4.40, 0.72)], -1.16, 1.16, bevel=0.08, plane="x")
    picture_back(p, YELLOW, BLACK, strip(-0.98, 0.98, 1.06, 1.34))
    for s in SIDES:
        lib.prism(p, YELLOW, [(-0.95, 1.30), (2.05, 1.30), (2.05, 1.56), (-0.95, 1.56)], *sorted((s * 0.95, s * 2.00)), bevel=0.03, plane="x")                       # side decks
        lib.prism(p, GREY, [(-0.85, 0.66), (1.70, 0.66), (1.70, 1.32), (-0.85, 1.32)], *sorted((s * 1.00, s * 1.92)), bevel=0.04, plane="x")                       # tank and battery boxes
        for x in (1.26, 1.82):
            wheel(p, (s * x, -2.95, 0.80), 0.80, 0.50, YELLOW, n=16)
        wheel(p, (s * 1.52, 3.20, 0.80), 0.80, 0.50, YELLOW, n=16)
        mudguard(p, BLACK, sorted((s * 0.95, s * 2.08)), (-2.95, 0.80), 0.86, (0.12, 0.72), 0.04)
        lib.prism(p, YELLOW, [(2.20, 1.45), (2.90, 4.00), (3.48, 4.00), (3.80, 1.90)], *sorted((s * 0.42, s * 0.62)), bevel=0.02, plane="x")
        rod(p, STEEL, (s * 0.95, 3.20, 0.80), (s * 1.52, 3.20, 0.80), 0.12, n=6)
        p.box(LAMP, (s * 0.84, -3.905, 1.30), (0.20, 0.05, 0.14))
        p.box(REAR, (s * 0.88, 4.395, 0.92), (0.26, 0.05, 0.12))
        kit.steps(p, 1.66, 2.02, s * 2.012, (0.42, 1.56), 4, along="y")
        kit.rail(p, [(s * 1.96, 1.58, 1.56), (s * 1.96, 0.40, 1.56), (s * 1.96, -0.80, 1.56)], 0.95, BLACK)
    rod(p, STEEL, (-1.82, -2.95, 0.80), (1.82, -2.95, 0.80), 0.16, n=8)
    rod(p, CHROME, (-0.66, BOOM[0][0], BOOM[0][1]), (0.66, BOOM[0][0], BOOM[0][1]), 0.12, n=8)
    block(p, BLACK, (-0.80, 2.10, 1.44), (-0.60, 2.50, 2.60), cut=0.03)                                                # exhaust
    rod(p, CHROME, (-0.70, 2.30, 2.55), (-0.70, 2.30, 3.10), 0.060, n=7)


def _boom_at(y):
    (y0, z0), (y1, z1) = BOOM
    return z0 + (z1 - z0) * (y - y0) / (y1 - y0)


@piece("ReachStacker")
def reach_stacker():
    """A machine that lifts containers in a port: a long boom over the cab, a frame hanging from it that grips the container by its four upper corners."""
    p = lib.Prop("GV_ReachStacker_01")
    _stacker_frame(p)
    kit.glass_cab(p, 0.80, (-0.60, 0.95), (1.48, 3.38), YELLOW, WHITE, 0.0)
    (y0, _), (y1, z1) = BOOM
    lib.skin(p, YELLOW, [[(-0.30, y, _boom_at(y) - 0.27), (0.30, y, _boom_at(y) - 0.27), (0.30, y, _boom_at(y) + 0.29), (-0.30, y, _boom_at(y) + 0.29)] for y in (y0 + 0.30, -2.60)])
    lib.skin(p, GREY, [[(-0.23, y, _boom_at(y) - 0.20), (0.23, y, _boom_at(y) - 0.20), (0.23, y, _boom_at(y) + 0.22), (-0.23, y, _boom_at(y) + 0.22)] for y in (-2.50, y1)])
    for s in SIDES:                                                             # the two rams that raise the boom
        ram(p, False, (s * 0.90, -2.05, 1.44), (s * 0.44, -2.20, _boom_at(-2.2) - 0.05), 0.11)
        block(p, YELLOW, (s * 0.90 - 0.14, -2.25, 1.40), (s * 0.90 + 0.14, -1.85, 1.62))
    rod(p, STEEL, (-0.52, -2.20, _boom_at(-2.2) - 0.05), (0.52, -2.20, _boom_at(-2.2) - 0.05), 0.09, n=6)
    lib.prism(p, YELLOW, [(y1 + 0.26, z1 + 0.26), (y1 - 0.50, z1 + 0.20), (y1 - 0.62, 3.98), (y1 + 0.10, 3.98)], -0.34, 0.34, bevel=0.04, plane="x")
    y = -5.24
    block(p, YELLOW, (-0.72, y - 0.60, 3.78), (0.72, y + 0.60, 4.02), cut=0.05)                                        # the gripping frame
    for v in (-0.34, 0.34):
        block(p, YELLOW, (-2.92, y + v - 0.11, 3.72), (2.92, y + v + 0.11, 3.94))
    for s in SIDES:
        block(p, YELLOW, (s * 2.92 - 0.11, y - 1.20, 3.68), (s * 2.92 + 0.11, y + 1.20, 3.92))
        for v in SIDES:
            block(p, STEEL, (s * 2.92 - 0.09, y + v * 1.11 - 0.08, 3.56), (s * 2.92 + 0.09, y + v * 1.11 + 0.08, 3.72))
    kit.container(p, BLUE, (0.0, y, 1.00), (3.03, 1.22), 2.59, along="x")
    return p


# ===== Boat on a trailer ============================================================================================
@piece("BoatTrailer")
def boat_trailer():
    """A fishing boat of five meters with a wheel stand in its middle, on a trailer with two axles."""
    p = lib.Prop("GV_BoatTrailer_01")
    kit.trailer(p, GREY, (-3.45, -1.75, 2.45), (0.62, 1.40), (1.02, 0.34, 0.20), BLACK, 1.06, 0.69, (-2.555, 1.127))
    rows = [(-2.66, 0.04, 1.52, 1.40, 1.33), (-2.38, 0.24, 1.50, 1.18, 0.98), (-1.95, 0.55, 1.46, 1.02, 0.76), (-1.10, 0.92, 1.38, 0.88, 0.67), (0.20, 1.05, 1.30, 0.82, 0.66), (1.90, 1.03, 1.27, 0.80, 0.66), (2.35, 1.01, 1.27, 0.80, 0.66)]
    kit.boat(p, (WHITE, BLUE, WHITE), rows, 0.86)
    kit.foredeck(p, WHITE, [(-2.56, 0.10, 1.52), *(r[:3] for r in rows[1:4])])
    rail = [(s * (r[1] - 0.10), r[0] + 0.04, r[2] + 0.24) for s, part in ((1, rows[3:0:-1]), (-1, rows[1:4])) for r in part]
    rail[2], rail[3] = (0.10, -2.40, 1.76), (-0.10, -2.40, 1.76)
    sweep(p, CHROME, rail, 0.020, n=4)
    for s in SIDES:
        for r in rows[2:4]:
            rod(p, CHROME, (s * (r[1] - 0.10), r[0] + 0.04, r[2] - 0.02), (s * (r[1] - 0.10), r[0] + 0.04, r[2] + 0.24), 0.016, n=4)
    block(p, WHITE, (-0.34, -0.24, 0.84), (0.34, 0.26, 1.66), cut=0.05)            # the wheel stand
    lib.skin(p, "clear_white", [[(-0.30, y, 1.64), (0.30, y, 1.64), (0.24, y + 0.16, 2.02), (-0.24, y + 0.16, 2.02)] for y in (-0.22, -0.195)])
    kit.helm(p, (0.0, 0.36, 1.58), (0.0, 0.24, 1.46), 0.17, 1.1)
    for s in SIDES:                                                             # the roof on four poles
        for y in (-0.34, 0.86):
            rod(p, CHROME, (s * 0.44, y, 0.84), (s * 0.44, y, 2.62), 0.024, n=5)
    block(p, WHITE, (-0.66, -0.66, 2.60), (0.66, 1.14, 2.68), cut=0.06)
    block(p, WHITE, (-0.40, 0.62, 0.84), (0.40, 1.12, 1.28))
    block(p, GREY, (-0.37, 0.98, 1.24), (0.37, 1.08, 1.60), cut=0.03)
    block(p, GREY, (-0.39, 0.62, 1.27), (0.39, 0.99, 1.34), cut=0.03)
    kit.outboard(p, (0.0, 2.35, 1.29), BLACK, 1.05)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "vehicles")
