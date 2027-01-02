"""Boats of today: a tour boat, a police boat, a water taxi, a cabin cruiser and a barge of containers, near and far (docs/assets/briefs/boats.md).

Run through tools/build_site_assets.py, group "boats_today". Own designs, no firm's colors or name. The front faces -Y, the water is at 0."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
from boat_kit import both_sides, dome, door, end_windows, hoop, house, hull, lamps_of_way, railing, side_windows, slanted_pane
from traffic_kit import SIDES, block, pair, picture, picture_back, picture_front, rod, strip, sweep

PIECES, _piece = lib.registry()
WHITE, NAVY, TEAL, YELLOW, BLACK, STEEL, GALV, DECK, GREY = ("enamel_white", "navy", "trailer_teal", "banana_yellow", "black", "metal_dark", "metal_galv", "wood_grey",
                                                                "siding_grey")


@pair(PIECES, "TourBoat", "GV_TourBoat")
def tour_boat(p, far):
    """A river tour boat: a glazed cabin below, rows of seats in the open above, a low wheelhouse at the front, low enough for bridges."""
    hull(p, (NAVY, WHITE, DECK), [(-15.0, 0.5, 2.0), (-13.6, 1.9, 1.8), (-11.0, 3.0, 1.6), (-7.0, 3.6, 1.45), (12.0, 3.6, 1.40), (15.0, 3.2, 1.40)], rail=0.35)
    picture(p, WHITE, TEAL, strip(-9.0, 14.6, 0.75, 1.05))
    block(p, WHITE, (-3.10, -7.5, 1.35), (3.10, 13.2, 3.75))
    side_windows(p, far, WHITE, (-7.1, 12.8), (2.05, 3.35), 9, 0.25)
    end_windows(p, far, WHITE, 2.8, (2.45, 3.35), 4, "f")
    block(p, WHITE, (-3.45, -8.2, 3.72), (3.45, 14.4, 3.92))
    for s in SIDES:
        rod(p, WHITE, (s * 3.0, 14.1, 1.38), (s * 3.0, 14.1, 3.75), 0.07, n=4)
    house(p, WHITE, 1.35, (-7.0, -4.8), (3.90, 5.55), TEAL)
    side_windows(p, far, WHITE, (-6.8, -5.8), (4.55, 5.30), 1)
    end_windows(p, far, WHITE, 1.2, (4.55, 5.30), 2)
    lamps_of_way(p, 1.45, -6.4, 5.72)
    railing(p, far, GALV, both_sides([(1.38, -4.86, 3.90), (3.35, -4.86, 3.90), (3.35, 14.2, 3.90), (0.0, 14.2, 3.90)][::-1]), 0.95)
    for y in ((-2.6, 1.4, 5.4, 9.4) if far else [-3.2 + 1.45 * k for k in range(11)]):       # benches on both sides of an aisle
        deep = 1.6 if far else 0.45
        for s in SIDES:
            x = sorted((s * 0.45, s * 2.85))
            block(p, NAVY, (x[0], y, 3.88), (x[1], y + deep, 4.32))
            if not far:
                block(p, NAVY, (x[0], y + 0.37, 4.30), (x[1], y + 0.45, 4.78))
    if far:
        return p
    block(p, "office_dark", (-0.48, 13.16, 1.38), (0.48, 13.24, 3.45))          # the door to the after deck
    block(p, "office_dark", (-0.45, -4.72, 3.90), (0.45, -3.50, 3.94))          # the stairs down, open to the aisle
    railing(p, far, GALV, [(0.45, -3.46, 3.92), (0.45, -4.74, 3.92), (-0.45, -4.74, 3.92), (-0.45, -3.46, 3.92)], 0.9)
    rod(p, WHITE, (0, -5.0, 5.6), (0, -5.0, 6.7), 0.05, n=5)
    rod(p, WHITE, (-0.5, -5.0, 6.4), (0.5, -5.0, 6.4), 0.03, n=4)
    for s in SIDES:
        rod(p, STEEL, (s * 1.2, -11.2, 1.5), (s * 1.2, -11.2, 1.95), 0.10, n=5)
        hoop(p, "basket_orange", (s * 3.40, -2.4, 4.42), 0.36, 0.07)            # a life ring on the railing
        door(p, "office_dark", (s * 1.35, -5.6, 3.88), (s * 1.35, -4.95, 5.35))  # into the wheelhouse
    return p


@pair(PIECES, "PoliceBoat", "GV_PoliceBoat")
def police_boat(p, far):
    """A police launch: a dark collar round a light hull, a wheelhouse with slanted glass, an arch with radar, two outboard engines."""
    rows = [(-5.6, 0.25, 1.75), (-4.8, 0.95, 1.60), (-3.4, 1.55, 1.42), (-1.5, 1.85, 1.28), (4.6, 1.85, 1.15), (5.1, 1.75, 1.15)]
    hull(p, (BLACK, WHITE, GREY), [(y, x, h - 0.35) for y, x, h in rows], flare=0.22, boot=0.18, rail=0.35, wall=0.10)
    picture(p, WHITE, "truck_blue", strip(-3.2, 4.9, 0.42, 0.72))
    sweep(p, BLACK, both_sides([(0.0, -5.68, 1.66), *((x + 0.04, y, h - 0.10) for y, x, h in rows)]), 0.17, n=4 if far else 6)
    block(p, GREY, (-1.45, -3.1, 0.90), (1.45, 1.3, 1.30))
    rings = [[(x, y, z) for x, y, z in ((1.35, a, 1.28), (-1.35, a, 1.28), (-1.35, b, 1.28), (1.35, b, 1.28))] for a, b in ((-2.2, 1.2),)]
    top = [(1.25, -1.90, 2.95), (-1.25, -1.90, 2.95), (-1.25, 1.2, 2.95), (1.25, 1.2, 2.95)]
    lib.skin(p, WHITE, [rings[0], top])
    side_windows(p, far, WHITE, (-1.60, 0.95), (1.95, 2.70), 2, 0.18)
    end_windows(p, far, WHITE, 1.15, (1.95, 2.72), 3, gap=0.10, door=True)
    picture_front(p, WHITE, "glass", strip(-0.35, 0.35, 1.95, 2.72))
    block(p, "truck_blue", (-1.40, -2.15, 2.93), (1.40, 1.45, 3.05))
    for s in SIDES:
        rod(p, WHITE, (s * 1.15, 1.0, 3.0), (s * 1.0, 1.35, 3.85), 0.06, n=4)
        block(p, BLACK, (s * 0.55 - 0.25, 5.03, 0.55), (s * 0.55 + 0.25, 5.65, 1.65), cut=0.0 if far else 0.08)
        block(p, BLACK, (s * 0.55 - 0.10, 5.1, 0.0), (s * 0.55 + 0.10, 5.5, 0.60))
    block(p, WHITE, (-1.05, 1.22, 3.78), (1.05, 1.48, 3.90))
    dome(p, far, WHITE, (0, 1.35, 3.90), 0.28)
    lamps_of_way(p, 1.20, -1.95, 3.10, 0.12)
    if far:
        return p
    door(p, "truck_blue", (-0.33, 1.2, 1.26), (0.33, 1.2, 2.72))
    block(p, "glow_cyan", (-0.55, -0.9, 3.03), (0.55, -0.72, 3.14))             # lamps over the cabin, which do not flash
    railing(p, far, GALV, both_sides([(0.10, -5.35, 1.72), (0.80, -4.75, 1.58), (1.42, -3.4, 1.40)]), 0.55, 1.4)
    rod(p, BLACK, (0.7, 1.35, 3.85), (0.7, 1.35, 5.3), 0.012, n=3)
    block(p, GREY, (-0.8, 2.4, 0.78), (0.8, 3.1, 1.25), cut=0.04)
    return p


def _taxi_benches(p, far):
    for y in (-1.6, 1.2, 3.4) if far else (-1.9, -0.9, 0.1, 1.1, 2.1, 3.1, 4.1):
        for s in SIDES:
            x = sorted((s * 1.60, s * 0.35))
            block(p, "truck_blue", (x[0], y, 0.72), (x[1], y + 0.42, 1.18))
            if not far:
                block(p, "truck_blue", (x[0], y + 0.34, 1.16), (x[1], y + 0.42, 1.62))


@pair(PIECES, "WaterTaxi", "GV_WaterTaxi")
def water_taxi(p, far):
    """A small passenger boat: a long roof on posts over benches, clear sides, a row of dark checks along a yellow hull."""
    hull(p, (BLACK, YELLOW, DECK), [(-6.2, 0.4, 1.10), (-5.3, 1.3, 0.95), (-3.6, 1.8, 0.80), (5.6, 1.85, 0.75), (6.2, 1.7, 0.75)], flare=0.18, boot=0.15, rail=0.45, wall=0.10)
    for y in [-3.2 + 0.98 * k for k in range(9)]:
        picture(p, YELLOW, BLACK, strip(y, y + 0.45, 0.72, 0.98), outer=True)
    block(p, WHITE, (-1.75, -3.6, 2.62), (1.75, 5.2, 2.78), cut=0.0 if far else 0.06)
    for s in SIDES:
        for y in (-3.3, 5.0) if far else (-3.3, -0.5, 2.3, 5.0):
            rod(p, WHITE, (s * 1.66, y, 0.75), (s * 1.66, y, 2.65), 0.05, n=4)
    lib.skin(p, "glass", [[(-1.55, y0, 1.15), (1.55, y0, 1.15), (1.55, y1, 2.64), (-1.55, y1, 2.64)] for y0, y1 in ((-3.95, -3.50), (-3.91, -3.46))])
    block(p, WHITE, (-1.58, -4.0, 0.78), (1.58, -3.4, 1.20))
    _taxi_benches(p, far)
    lamps_of_way(p, 1.60, -3.3, 2.84, 0.12)
    if far:
        return p
    for s in SIDES:
        lib.lathe(p, "rubber", [(0.25, 0.12), (0.40, 0.16), (0.80, 0.16), (0.95, 0.10)], centre=(s * 1.93, 1.6), n=6)        # fenders
        rod(p, WHITE, (s * 1.92, 1.6, 0.90), (s * 1.80, 1.6, 1.22), 0.015, n=3)
    block(p, WHITE, (-0.5, 4.75, 2.76), (0.5, 5.05, 2.95))
    return p


@pair(PIECES, "CabinCruiser", "GV_CabinCruiser")
def cabin_cruiser(p, far):
    """A motor yacht for a family: a sharp bow, a swept cabin with dark glass, a second wheel on the roof, a platform at the stern."""
    hull(p, (NAVY, WHITE, WHITE), [(-5.9, 0.15, 1.85), (-4.9, 0.95, 1.72), (-3.2, 1.55, 1.52), (-0.8, 1.82, 1.34), (4.4, 1.78, 1.20), (5.2, 1.70, 1.20)], flare=0.26, boot=0.14)
    picture(p, WHITE, NAVY, strip(-3.6, 5.0, 0.72, 0.88))
    cabin = [[(1.25, -3.3, 1.36), (-1.25, -3.3, 1.36), (-1.25, 2.3, 1.20), (1.25, 2.3, 1.20)], [(1.25, -2.9, 1.80), (-1.25, -2.9, 1.80), (-1.30, 2.3, 1.80), (1.30, 2.3, 1.80)],
             [(1.05, -1.2, 2.75), (-1.05, -1.2, 2.75), (-1.12, 2.3, 2.75), (1.12, 2.3, 2.75)]]
    lib.skin(p, WHITE, cabin)
    side_windows(p, far, WHITE, (-1.15, 1.95), (1.92, 2.48), 3, 0.10)
    block(p, WHITE, (-1.40, -1.35, 2.72), (1.40, 3.6, 2.86))
    for s in SIDES:
        x = sorted((s * 1.35, s * 1.22))
        block(p, WHITE, (x[0], -0.9, 2.84), (x[1], 3.2, 3.30))
        rod(p, WHITE, (s * 1.25, 3.45, 1.15), (s * 1.25, 3.45, 2.76), 0.05, n=4)
    block(p, WHITE, (-1.35, -1.0, 2.84), (1.35, -0.7, 3.42))
    lamps_of_way(p, 1.27, -1.14, 2.91, 0.11)
    lib.skin(p, "glass", [[(-1.20, y, 3.40), (1.20, y, 3.40), (1.05, y + 0.22, 3.82), (-1.05, y + 0.22, 3.82)] for y in (-0.92, -0.88)])
    block(p, "fabric_blue", (-1.05, 0.5, 2.84), (1.05, 1.0, 3.30))
    slanted_pane(p, (1.08, -2.72, 1.90), (0.92, -1.45, 2.61), "glass")
    picture_back(p, WHITE, "glass", strip(-0.55, 0.55, 1.28, 2.60))
    for s in SIDES:                                                             # the cockpit's sides and back, with a gate
        block(p, WHITE, (min(s * 1.50, s * 1.64), 2.30, 1.10), (max(s * 1.50, s * 1.64), 5.05, 1.68))
    block(p, WHITE, (-1.52, 4.93, 1.10), (0.75, 5.05, 1.68))
    block(p, DECK, (-1.5, 5.1, 0.35), (1.5, 6.0, 0.47))
    for s in SIDES:
        rod(p, WHITE, (s * 1.15, 2.6, 2.84), (s * 1.0, 2.95, 4.15), 0.07, n=4)
    block(p, WHITE, (-1.05, 2.82, 4.08), (1.05, 3.06, 4.18))
    dome(p, far, WHITE, (0, 2.94, 4.18), 0.24)
    if far:
        return p
    railing(p, far, GALV, both_sides([(0.05, -5.70, 1.82), (0.86, -4.8, 1.70), (1.45, -3.2, 1.50), (1.70, -1.0, 1.34)]), 0.55, 1.5)
    block(p, "fabric_blue", (-1.05, 0.92, 3.28), (1.05, 1.0, 3.62))
    for x in (0.80, 1.16):                                                      # the ladder to the roof
        rod(p, GALV, (x, 3.95, 1.18), (x, 3.56, 3.35), 0.025, n=3)
    for k in range(1, 6):
        rod(p, GALV, (0.80, 3.95 - 0.055 * k, 1.18 + 0.305 * k), (1.16, 3.95 - 0.055 * k, 1.18 + 0.305 * k), 0.02, n=3)
    for s in SIDES:
        p.box("fabric_blue", (s * 0.9, 4.3, 1.42), (0.8, 0.9, 0.5))
    return p


def _stacks(p):
    """Containers four abreast in three rows, one or two high."""
    colors = ("rust", TEAL, "truck_blue", GREY, "roof_green", "basket_orange", YELLOW, "barn_red")
    long, wide, tall = 12.0, 2.42, 2.60                                         # 40 foot boxes, four abreast
    for row in range(3):
        y = -18.9 + row * 12.7
        for lane in range(4):
            x = -4.86 + lane * 2.43
            high = 1 + ((row * 3 + lane) % 5 != 1)
            for level in range(high):
                colour = colors[(row * 5 + lane * 3 + level * 2) % len(colors)]
                block(p, colour, (x, y, 1.68 + level * tall), (x + wide, y + long, 1.68 + (level + 1) * tall - 0.03 * (level == 0) * (high == 1)))


@pair(PIECES, "ContainerBarge", "GV_ContainerBarge")
def container_barge(p, far):
    """A river barge stacked with containers in two layers. It has no engine: a tug moves it."""
    hull(p, ("barn_red", NAVY, GREY), [(-24.0, 4.0, 2.0), (-22.0, 5.2, 1.7), (22.5, 5.2, 1.7), (24.0, 4.6, 1.9)], flare=0.05)
    for s in SIDES:
        x = sorted((s * 5.15, s * 4.95))
        block(p, NAVY, (x[0], -20.0, 1.65), (x[1], 20.0, 2.45))
    lamps_of_way(p, 5.05, -19.7, 2.54, 0.22)
    _stacks(p)
    for s in SIDES:
        for y in (-21.0, 21.0):
            rod(p, BLACK, (s * 4.2, y, 1.7), (s * 4.2, y, 2.35), 0.2, n=4 if far else 6)
    if far:
        return p
    for y in (-18.9 + 12.0, -18.9 + 24.7):                                      # racks between the stacks
        for s in SIDES:
            rod(p, STEEL, (s * 4.7, y + 0.35, 1.66), (s * 4.7, y + 0.35, 5.0), 0.10, n=4)
        rod(p, STEEL, (-4.7, y + 0.35, 4.9), (4.7, y + 0.35, 4.9), 0.10, n=4)
    railing(p, far, YELLOW, [(4.3, 21.6, 1.7), (-4.3, 21.6, 1.7)], 1.0, 2.2)
    p.box("glow_white", (0, -22.6, 2.4), (0.3, 0.3, 0.3))
    rod(p, STEEL, (0, -22.6, 1.7), (0, -22.6, 2.3), 0.06, n=4)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Vehicles/Boats")
