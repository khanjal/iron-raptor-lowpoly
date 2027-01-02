"""Boats of the 1950s: a steam tug, a double-ended ferry, a wooden runabout and a barge of sand, near and far (docs/assets/briefs/boats.md).

Run through tools/build_site_assets.py, group "boats_fifties". Own designs, no line's colors or name. The front faces -Y, the water is at 0."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
from boat_kit import both_sides, disc, door, end_windows, funnel, house, hull, lamps_of_way, railing, side_windows, tires
from traffic_kit import SIDES, block, pair, picture, picture_back, rod, strip, sweep

PIECES, _piece = lib.registry()
RED, CREAM, GREEN, BROWN, WOOD, GREY, BLACK, STEEL, WHITE = ("barn_red", "enamel_cream", "roof_green", "leather_brown", "wood_light", "wood_grey", "black", "metal_dark",
                                                             "enamel_white")


@pair(PIECES, "SteamTug", "GV_SteamTug_Fifties")
def steam_tug(p, far):
    """A harbor tug with a tall funnel: a long house, the wheelhouse on top of its front, a rope fender round the bow, a hook behind."""
    hull(p, ("rust_dark", BLACK, GREY), [(-12.0, 0.7, 2.7), (-11.0, 2.0, 2.5), (-8.5, 3.0, 2.15), (-3.0, 3.5, 1.75), (4.0, 3.5, 1.6), (9.0, 3.1, 1.8), (11.3, 2.0, 1.95), (12.0, 0.9, 2.0)], rail=0.70)
    sweep(p, WOOD, both_sides([(0.0, -12.05, 3.0), (1.05, -11.75, 2.95), (2.15, -10.9, 2.75)]), 0.36, n=5 if far else 7)
    house(p, RED, 2.25, (-6.6, 6.4), (1.45, 4.05), CREAM)
    house(p, CREAM, 1.60, (-6.3, -3.2), (4.05, 6.35), RED, 0.16)
    side_windows(p, far, CREAM, (-6.1, -3.4), (5.05, 5.95), 3)
    end_windows(p, far, CREAM, 1.45, (5.05, 5.95), 3, "f")
    picture_back(p, CREAM, "glass", strip(-1.35, 0.35, 5.05, 5.95))
    block(p, CREAM, (-1.10, -2.6, 4.05), (1.10, 4.6, 4.75))
    funnel(p, far, BLACK, (0.0, 0.2), 0.78, (4.10, 9.2), CREAM)
    rod(p, WOOD, (0, -2.95, 4.1), (0, -2.95, 10.4), 0.09, n=4 if far else 6)
    tires(p, far, 3.44, (-2.6, 0.5, 3.6), 1.75, 0.50)
    lamps_of_way(p, 1.69, -4.9, 6.15, 0.22)
    for s in SIDES:                                                             # the towing bitts
        rod(p, STEEL, (s * 0.35, 8.2, 1.6), (s * 0.35, 8.2, 2.7), 0.20, n=5 if far else 7)
    rod(p, STEEL, (-0.75, 8.2, 2.42), (0.75, 8.2, 2.42), 0.12, n=4)
    if far:
        picture(p, RED, "glass", strip(-5.6, 5.6, 2.95, 3.35))
        return p
    door(p, CREAM, (-0.45, 6.4, 1.55), (0.45, 6.4, 3.55))                         # from the after deck into the house
    door(p, WOOD, (0.62, -3.2, 4.03), (1.28, -3.2, 6.0))                          # from its roof into the wheelhouse
    for k in range(7):                                                          # portholes
        picture(p, RED, CREAM, disc(8, 0.36, (-5.4 + 1.8 * k, 3.1)))
        picture(p, CREAM, "glass", disc(8, 0.27, (-5.4 + 1.8 * k, 3.1)))
    for s in SIDES:
        rod(p, STEEL, (s * 0.8, 3.0, 4.7), (s * 0.8, 3.0, 5.6), 0.16, n=6)
        rod(p, STEEL, (s * 0.8, 3.02, 5.5), (s * 0.8, 2.6, 5.72), 0.20, n=6)     # air scoops
    block(p, WHITE, (-0.55, 4.9, 4.10), (0.55, 6.1, 4.48), cut=0.10)
    rod(p, STEEL, (0.0, -10.1, 2.3), (0.0, -10.1, 3.3), 0.16, n=6)
    for z in (9.3, 8.7):
        rod(p, STEEL, (-0.5, -2.95, z), (0.5, -2.95, z), 0.03, n=3)
    return p


@pair(PIECES, "SteamFerry", "GV_SteamFerry_Fifties")
def steam_ferry(p, far):
    """A double-ended ferry: open at both ends for cars, people on the deck above, a wheelhouse at each end, a tall thin funnel."""
    ends = [(-19.0, 2.6), (-17.6, 3.9), (-13.0, 5.2), (-6.0, 5.8), (6.0, 5.8), (13.0, 5.2), (17.6, 3.9), (19.0, 2.6)]
    hull(p, (RED, GREEN, GREY), [(y, x, 1.9) for y, x in ends], flare=0.10)
    for s in SIDES:                                                             # the lower sides, with the lane for cars between them
        x = sorted((s * 5.0, s * 2.6))
        block(p, CREAM, (x[0], -13.0, 1.85), (x[1], 13.0, 5.30))
    block(p, "office_dark", (-2.65, -3.0, 1.85), (2.65, 3.0, 5.30))
    block(p, GREEN, (-5.35, -15.2, 5.25), (5.35, 15.2, 5.55))
    side_windows(p, far, CREAM, (-11.8, 11.8), (3.10, 4.40), 10, 0.7)
    house(p, CREAM, 3.9, (-10.0, 10.0), (5.55, 8.05), GREEN, 0.5)
    side_windows(p, far, CREAM, (-9.2, 9.2), (6.45, 7.45), 11, 0.5)
    end_windows(p, far, CREAM, 3.3, (6.45, 7.45), 5, door=True)
    for way in (-1, 1):
        ys = sorted((way * 9.2, way * 6.4))
        house(p, CREAM, 1.4, ys, (8.15, 10.35), GREEN, 0.18)
        side_windows(p, far, CREAM, sorted((way * 7.45, way * 8.95)), (9.15, 9.95), 2)
        end_windows(p, far, CREAM, 1.2, (9.15, 9.95), 3)
        for s in SIDES:
            rod(p, CREAM, (s * 4.4, way * 14.6, 1.85), (s * 4.4, way * 14.6, 5.3), 0.14, n=4)
    funnel(p, far, BLACK, (0.0, 0.0), 0.75, (8.1, 13.6), RED)
    for way in (-1, 1):
        rail = [(0.0, way * 14.9, 5.55), (5.1, way * 14.9, 5.55), (5.1, 0.0, 5.55)]
        railing(p, far, WHITE, both_sides(rail), 1.0, 2.6)
    lamps_of_way(p, 1.42, -9.0, 10.53, 0.18)
    if far:
        return p
    for s in SIDES:
        for y in (-4.0, 4.0):                                                   # lifeboats on the roof
            lib.skin(p, WHITE, [[(s * 3.0 + x, y + d, 8.13 + z) for x, z in ((0.28 * k, 0.0), (0.62 * k, 0.62), (-0.62 * k, 0.62), (-0.28 * k, 0.0))] for d, k in ((-1.9, 0.25), (-1.1, 1.0), (1.1, 1.0), (1.9, 0.25))])
    for way in (-1, 1):
        door(p, WOOD, (-0.5, way * 10.0, 5.53), (0.5, way * 10.0, 7.55))          # to the gallery
        for s in SIDES:
            door(p, WOOD, (s * 3.8 - 0.45, way * 13.0, 1.83), (s * 3.8 + 0.45, way * 13.0, 3.95))                          # from the car deck to the cabins
            door(p, WOOD, (s * 1.4, way * 6.92 - 0.33, 8.13), (s * 1.4, way * 6.92 + 0.33, 9.98))                          # into the wheelhouse
        rod(p, WOOD, (0, way * 5.9, 8.1), (0, way * 5.9, 12.4), 0.07, n=5)
        lib.sweep(p, STEEL, [(s * 3.3, way * 17.4, 2.9) for s in SIDES], 0.04, n=3)                                     # the chain across each end
        for s in SIDES:
            rod(p, STEEL, (s * 3.3, way * 17.4, 1.87), (s * 3.3, way * 17.4, 2.95), 0.07, n=4)
    return p


@pair(PIECES, "Runabout", "GV_Runabout_Fifties")
def runabout(p, far):
    """A varnished wooden speedboat: two cockpits with red benches, a split windscreen, a chrome line along the edge."""
    rows = [(-3.20, 0.10, 0.80), (-2.70, 0.55, 0.78), (-1.80, 0.92, 0.73), (-0.40, 1.07, 0.66), (1.40, 1.04, 0.58), (2.80, 0.88, 0.52), (3.15, 0.80, 0.50)]
    hull(p, ("navy", BROWN, BROWN), [(y, x, h - 0.38) for y, x, h in rows], flare=0.20, boot=0.10, rail=0.38, wall=0.12)
    decks = ((rows[:3] + [(-0.95, 1.02, 0.685)]), ([(0.25, 1.06, 0.63), (0.75, 1.055, 0.61)]), ([(1.80, 1.00, 0.564), *rows[5:]]))
    for deck in decks:                                                          # the deck before, between and behind the cockpits
        ring = [(x - 0.06, y + (0.08 if y < -3 else -0.06 if y > 3.1 else 0), h + 0.02) for y, x, h in deck]
        lib.skin(p, BROWN, [[(x * 0.84, y, h - 0.30), (-x * 0.84, y, h - 0.30), (-x, y, h), (x, y, h)] for x, y, h in ring])
    for y in (-0.05, 1.50):
        block(p, "fabric_red", (-0.80, y - 0.20, 0.20), (0.80, y + 0.24, 0.44))
        block(p, "fabric_red", (-0.80, y + 0.14, 0.20), (0.80, y + 0.30, 0.72))
    for s in SIDES:
        sweep(p, "metal_galv", [(s * (x - 0.01), y, h + 0.01) for y, x, h in rows], 0.030, n=3 if far else 4)
    lamps_of_way(p, 0.42, -2.45, 0.805, 0.07)
    lib.skin(p, "glass", [[(x, y + d, z) for x, d, z in ((-0.80, 0.10, 0.68), (0.0, -0.06, 0.68), (0.80, 0.10, 0.68), (0.72, 0.26, 1.00), (0.0, 0.10, 1.02), (-0.72, 0.26, 1.00))] for y in (-1.10, -1.075)])
    if far:
        return p
    rod(p, "metal_galv", (0, -1.16, 0.66), (0, -0.985, 1.035), 0.016, n=4)
    sweep(p, BLACK, [(0.38 + 0.15 * x, -0.72 + 0.05 * z, 0.68 + 0.14 * z) for x, z in ((1, 0), (0.5, 0.87), (-0.5, 0.87), (-1, 0), (-0.5, -0.87), (0.5, -0.87))], 0.015, n=3, closed=True)
    rod(p, BLACK, (0.23, -0.72, 0.68), (0.53, -0.72, 0.68), 0.012, n=3)
    rod(p, STEEL, (0.38, -0.98, 0.60), (0.38, -0.72, 0.68), 0.02, n=4)
    rod(p, "metal_galv", (0, -2.72, 0.75), (0, -2.72, 0.92), 0.03, n=5)
    rod(p, "metal_galv", (0, 2.95, 0.48), (0, 2.95, 1.12), 0.015, n=4)
    return p


@pair(PIECES, "SandBarge", "GV_SandBarge_Fifties")
def sand_barge(p, far):
    """A flat barge with three heaps of sand between low walls and a hut at the back. It has no engine: a tug moves it."""
    ends = [(-18.0, 4.3, 1.9), (-16.6, 5.0, 1.75), (16.6, 5.0, 1.75), (18.0, 4.3, 1.9)]
    hull(p, (RED, "rust_dark", GREY), ends, flare=0.06, rail=0.0)
    for s in SIDES:
        x = sorted((s * 4.35, s * 4.15))
        block(p, GREY, (x[0], -14.6, 1.70), (x[1], 12.0, 3.05))
    for y in (-14.6, 11.8):
        block(p, GREY, (-4.3, y, 1.70), (4.3, y + 0.2, 3.05))
    lamps_of_way(p, 4.2, -14.47, 3.14, 0.20)
    n = 6 if far else 9
    for k, (y, tall) in enumerate(((-10.2, 3.1), (-1.4, 3.5), (7.4, 2.9))):
        lib.skin(p, "straw", [[(a * r, y + b * r * 1.04, z) for a, b in lib.circle(n, 1.0, phase=0.3 * k)] for r, z in ((4.1, 1.72), (3.9, 2.3), (1.5, 1.7 + tall * 0.85), (0.4, 1.7 + tall))])
    house(p, RED, 1.5, (13.2, 15.8), (1.70, 4.0), GREY, 0.2)
    side_windows(p, far, RED, (14.0, 15.0), (2.8, 3.4), 1)
    for s in SIDES:
        for y in (-15.6, 12.6):
            rod(p, BLACK, (s * 3.9, y, 1.7), (s * 3.9, y, 2.3), 0.2, n=4 if far else 6)
    if not far:
        door(p, GREY, (-0.42, 13.2, 1.68), (0.42, 13.2, 3.55))
        picture(p, "rust_dark", BLACK, strip(-16.0, 16.0, 1.25, 1.50))
        rod(p, STEEL, (0.8, 15.2, 4.0), (0.8, 15.2, 5.0), 0.12, n=6)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Vehicles/Boats")
