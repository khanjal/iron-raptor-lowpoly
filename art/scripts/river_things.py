"""What goes up and down the rivers of five cities and ties up at their banks, far pieces: a long glass tour boat, a sightseeing boat, a fast ferry with two hulls, its pier, stairs down a river wall, a glass river bus, boats with paper lanterns, a marina.

Run:  blender --python art/scripts/river_things.py
Sizes and parts are in docs/assets/briefs/river-things.md. The bow is at -Y, the waterline at the origin's height and nothing under it; one mesh each, nothing moves.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
from boat_kit import hull, lamps_of_way
from park_kit import BLUE, GREY, RED, SIDES, WHITE, WOOD, bench, box, pair

PIECES, piece = lib.registry()
DARK, STEEL, GLASS, BLACK, CASE, PANE, LIT = "metal_dark", "metal_galv", "glass", "black", "office_dark", "curtain_dark", "glow_warm"
NAVY, LANTERN, CREAM, BROWN = "navy", "label_red", "cream", "dark_brown"


def rail(p, colour, points, high=1.0):
    """A railing of two bars on posts at every point of the path."""
    for h in (0.5 * high, high):
        lib.sweep(p, colour, [(x, y, z + h) for x, y, z in points], 0.03, n=3)
    for x, y, z in points:
        lib.rod(p, colour, (x, y, z - 0.03), (x, y, z + high), 0.03, n=3)


def hall(p, outline, along, ribs, colour=WHITE):
    """A long cabin of glass: `outline` = its right half as (x, z) from the sill up to the roof's edge, pulled from front to back, with frames of `colour` round it."""
    y0, y1 = along
    ring = [*outline, *[(-x, z) for x, z in reversed(outline)]]
    lib.skin(p, GLASS, [[(x, y, z) for x, z in ring] for y in along])
    outer = [(x + (0.07 if x > 0 else -0.07), z + 0.07) for x, z in ring]
    for k in range(ribs):
        y = y0 + 0.06 + (y1 - y0 - 0.12) * k / (ribs - 1)
        lib.skin(p, colour, [[(x, y + d, z) for x, z in outer] for d in (-0.1, 0.1)])


def side_panes(p, x, spans, up, colour=PANE):
    """Windows 3 cm proud of both side walls."""
    for s in SIDES:
        for a, b in spans:
            box(p, colour, pair(s, x - 0.05, x + 0.03), (a, b), up)


def spans(y0, y1, n, gap):
    """`n` equal spans from y0 to y1 with `gap` between them."""
    wide = (y1 - y0 - gap * (n - 1)) / n
    return [(y0 + k * (wide + gap), y0 + k * (wide + gap) + wide) for k in range(n)]


def seats(p, xs, rows, z, colour):
    """Rows of benches across a deck, each a block that rises to its back; its sitters look to the bow."""
    for y in rows:
        for x0, x1 in xs:
            lib.skin(p, colour, [[(x, y + a, z + h) for a, h in ((-0.25, -0.02), (0.22, -0.02), (0.22, 0.9), (0.08, 0.9), (-0.25, 0.42))] for x in (x0, x1)])


# ===== Boats ========================================================================================================

@piece("GlassBoat")
def glass_boat():
    """A tour boat 46 m long and low enough for old bridges: a white hull, one hall of glass from the wheelhouse to the stern deck, its roof arched between white frames, and seats in the open at the back."""
    p = lib.Prop("GV_GlassBoatFar_01")
    hull(p, (NAVY, WHITE, WOOD), ((-23.0, 0.35, 1.45), (-21.2, 1.9, 1.3), (-18.5, 3.2, 1.05), (-15.0, 3.6, 0.95), (19.0, 3.6, 0.95), (22.2, 3.3, 0.95), (23.0, 2.8, 0.95)), flare=0.1, rail=0.35)
    hall(p, ((3.05, 0.9), (2.95, 2.2), (2.3, 2.95), (1.0, 3.25)), (-13.6, 14.2), 11)
    box(p, WHITE, (-3.12, 3.12), (-13.6, 14.2), (0.9, 1.5))
    lib.skin(p, WHITE, [[(x, y, z) for y, z in ((-18.0, 0.9), (-13.5, 0.9), (-13.5, 3.05), (-16.4, 3.05))] for x in (-1.9, 1.9)])          # the wheelhouse
    lib.skin(p, PANE, [[(x, y, z) for y, z in ((-17.243, 1.968), (-16.573, 2.868), (-16.517, 2.826), (-17.187, 1.926))] for x in (-1.7, 1.7)])
    side_panes(p, 1.9, ((-16.3, -14.0),), (1.95, 2.8))
    box(p, GREY, (-2.05, 2.05), (-16.6, -13.4), (3.03, 3.15))
    lamps_of_way(p, 1.95, -15.2, 3.21)
    seats(p, ((-2.6, -0.5), (0.5, 2.6)), (15.6, 17.0, 18.4, 19.8), 0.95, NAVY)
    for s in SIDES:
        rail(p, STEEL, [(s * 3.4, 14.6, 1.28), (s * 3.4, 19.0, 1.28), (s * 3.15, 22.0, 1.28)], 0.55)
        rail(p, STEEL, [(s * 3.13, -18.5, 1.38), (s * 1.83, -21.2, 1.63), (s * 0.55, -22.7, 1.75)], 0.6)
    lib.rod(p, WHITE, (0.0, 22.4, 0.95), (0.0, 22.4, 3.2), 0.04, n=4)
    return p


@piece("SightseeingBoat")
def sightseeing_boat():
    """A sightseeing boat with a saloon behind large windows and an open deck full of benches on its roof, low so that it passes under every bridge, the wheelhouse at the front."""
    p = lib.Prop("GV_SightseeingBoatFar_01")
    hull(p, (RED, NAVY, GREY), ((-15.5, 0.3, 1.5), (-14.2, 1.5, 1.35), (-11.8, 2.7, 1.1), (-9.0, 3.0, 1.0), (14.0, 3.0, 1.0), (15.5, 2.5, 1.05)), flare=0.12, rail=0.3)
    roof = 2.95
    box(p, WHITE, (-2.6, 2.6), (-8.0, 12.2), (0.95, roof))
    side_panes(p, 2.6, spans(-7.6, 11.8, 9, 0.3), (1.55, 2.6))
    box(p, WHITE, (-2.85, 2.85), (-8.3, 12.9), (roof - 0.02, roof + 0.12))
    lib.skin(p, WHITE, [[(x, y, z) for y, z in ((-11.4, 0.95), (-7.9, 0.95), (-7.9, 3.55), (-10.8, 3.55))] for x in (-1.6, 1.6)])           # the wheelhouse
    lib.skin(p, PANE, [[(x, y, z) for y, z in ((-11.124, 2.277), (-10.864, 3.407), (-10.796, 3.391), (-11.056, 2.261))] for x in (-1.45, 1.45)])
    side_panes(p, 1.6, ((-10.7, -9.5), (-9.3, -8.2)), (2.3, 3.3))
    box(p, GREY, (-1.8, 1.8), (-11.0, -7.8), (3.53, 3.65))
    seats(p, ((-2.3, -0.45), (0.45, 2.3)), [-5.6 + 1.5 * k for k in range(10)], roof + 0.12, BLUE)
    for s in SIDES:
        rail(p, WHITE, [(s * 2.75, y, roof + 0.1) for y in (-7.6, -2.6, 2.4, 7.4, 12.7)], 1.0)
        box(p, LANTERN, pair(s, 2.98, 3.08), (3.2, 3.9), (0.95, 1.25))                     # a life ring's box on each side
    rail(p, WHITE, [(-2.75, -7.6, roof + 0.1), (2.75, -7.6, roof + 0.1)], 1.0)
    rail(p, WHITE, [(-2.75, 12.7, roof + 0.1), (1.3, 12.7, roof + 0.1)], 1.0)
    treads = [(14.9 - 0.24 * k - d, 1.2 + 0.235 * k) for k in range(9) for d in (0.0, 0.24)]                # the stair from the stern up to the deck on the roof
    lib.skin(p, GREY, [[(x, y, z) for y, z in [(14.9, 0.98), *treads, (12.74, 2.75), (14.5, 0.98)]] for x in (1.5, 2.5)])
    lib.rod(p, WHITE, (0.0, -9.0, 3.6), (0.0, -9.0, 5.0), 0.05, n=4)
    lamps_of_way(p, 1.7, -9.0, 3.73)
    return p


@piece("FastFerry")
def fast_ferry():
    """A fast river ferry on two slim hulls: a wide cabin with one band of glass round it, a raked front, the bridge on the roof, an open deck with rails at the stern."""
    p = lib.Prop("GV_FastFerryFar_01")
    for s in SIDES:
        rows = ((-19.0, 0.08), (-16.0, 0.75), (-11.0, 1.15), (17.5, 1.15), (19.0, 1.05))
        edge = [(s * 3.2 - w, y) for y, w in rows] + [(s * 3.2 + w, y) for y, w in rows[::-1]]
        lib.skin(p, NAVY, [[(x, y, 0.0) for x, y in edge], [(x, y, 1.1) for x, y in edge]])
    lib.skin(p, WHITE, [[(x, y, z) for x, y in outline] for z, outline in (
        (1.05, ((-3.4, -15.8), (3.4, -15.8), (4.35, -12.5), (4.35, 18.8), (-4.35, 18.8), (-4.35, -12.5))), (1.75, ((-3.5, -16.6), (3.5, -16.6), (4.4, -13.0), (4.4, 18.9), (-4.4, 18.9), (-4.4, -13.0))))])
    lib.skin(p, WHITE, [[(x, y, z) for x, y in ((-wide * 0.8, y0), (wide * 0.8, y0), (wide, y0 + 3.0), (wide, 12.5), (-wide, 12.5), (-wide, y0 + 3.0))] for z, y0, wide in ((1.7, -15.6, 4.1), (2.3, -14.9, 4.1))])
    lib.skin(p, PANE, [[(x, y, z) for x, y in ((-wide * 0.8, y0), (wide * 0.8, y0), (wide, y0 + 3.0), (wide, 12.4), (-wide, 12.4), (-wide, y0 + 3.0))] for z, y0, wide in ((2.28, -14.85, 4.06), (3.32, -13.6, 4.02))])
    lib.skin(p, WHITE, [[(x, y, z) for x, y in ((-wide * 0.8, y0), (wide * 0.8, y0), (wide, y0 + 3.0), (wide, 12.6), (-wide, 12.6), (-wide, y0 + 3.0))] for z, y0, wide in ((3.3, -13.7, 4.12), (3.85, -12.8, 3.9))])
    for s in SIDES:
        for k in range(9):
            y = -9.0 + 2.55 * k
            box(p, WHITE, pair(s, 4.0, 4.1), (y - 0.09, y + 0.09), (2.28, 3.32))
        box(p, BLUE, pair(s, 4.36, 4.45), (-12.4, 18.6), (1.4, 1.66))
        rail(p, STEEL, [(s * 4.2, y, 1.75) for y in (12.9, 15.8, 18.7)])
        seats(p, (pair(s, 0.8, 3.4),), (14.2, 15.5, 16.8), 1.75, BLUE)
        lib.rod(p, STEEL, (s * 3.7, 15.6, 1.73), (s * 3.7, 15.6, 3.8), 0.06, n=4)
    rail(p, STEEL, [(-4.2, 18.7, 1.75), (-1.0, 18.7, 1.75)])
    rail(p, STEEL, [(1.0, 18.7, 1.75), (4.2, 18.7, 1.75)])
    box(p, WHITE, (-3.85, 3.85), (12.3, 16.2), (3.72, 3.86))                                # a roof over half of the stern deck
    lib.skin(p, WHITE, [[(x, y, z) for y, z in ((-8.6, 3.8), (-3.4, 3.8), (-3.6, 5.5), (-7.5, 5.5))] for x in (-1.9, 1.9)])                 # the bridge
    lib.skin(p, PANE, [[(x, y, z) for y, z in ((-8.17, 4.56), (-7.65, 5.36), (-7.57, 5.31), (-8.09, 4.51))] for x in (-1.75, 1.75)])
    side_panes(p, 1.9, ((-7.2, -5.6), (-5.4, -3.9)), (4.5, 5.3))
    box(p, WHITE, (-2.0, 2.0), (-7.7, -3.3), (5.48, 5.6))
    lib.rod(p, WHITE, (0.0, -4.4, 5.55), (0.0, -4.1, 7.4), 0.07, n=4)
    box(p, WHITE, (-0.9, 0.9), (-4.3, -4.1), (6.5, 6.62))
    lamps_of_way(p, 1.9, -6.6, 5.66)
    return p


@piece("GlassRiverBus")
def glass_river_bus():
    """A river bus for a river with low bridges: as flat as a boat can be, 30 m long and wide, all its roof one low vault of glass that slopes down to the bow, a blue line along the side."""
    p = lib.Prop("GV_GlassRiverBusFar_01")
    hull(p, (CASE, WHITE, GREY), ((-15.0, 1.6, 0.95), (-14.0, 2.9, 0.9), (-11.5, 3.8, 0.85), (-8.0, 4.0, 0.85), (13.0, 4.0, 0.85), (15.0, 3.5, 0.85)), flare=0.06, boot=0.2, rail=0.25)
    sections = ((-12.2, 2.5, 1.15), (-9.4, 3.3, 2.1), (-6.5, 3.55, 2.55), (10.5, 3.55, 2.55))
    half = ((1.0, 0.0), (0.97, 0.45), (0.8, 0.85), (0.4, 1.0))
    ring = [*half, *[(-u, v) for u, v in reversed(half)]]

    def slice_at(y, wide, top, out=0.0):
        return [(u * wide + (out if u > 0 else -out), y, 0.8 + v * (top - 0.8) + out) for u, v in ring]
    lib.skin(p, GLASS, [slice_at(*section) for section in sections])
    for y in (-6.5, -3.1, 0.3, 3.7, 7.1, 10.4):
        lib.skin(p, WHITE, [slice_at(y + d, 3.55, 2.55, 0.06) for d in (-0.12, 0.12)])
    lib.skin(p, WHITE, [slice_at(-9.4 + d, 3.3 + 0.09 * d, 2.1 + 0.3 * d, 0.06) for d in (-0.1, 0.1)])
    box(p, WHITE, (-0.5, 0.5), (-6.5, 10.3), (2.4, 2.68))                                  # the spine of the roof
    for s in SIDES:
        box(p, BLUE, pair(s, 3.93, 4.03), (-7.8, 12.8), (0.62, 0.86))
        rail(p, STEEL, [(s * 3.85, 11.0, 1.08), (s * 3.85, 13.0, 1.08), (s * 3.4, 14.8, 1.08)], 0.8)
    rail(p, STEEL, [(-3.4, 14.8, 1.08), (3.4, 14.8, 1.08)], 0.8)
    box(p, WHITE, (-1.1, 1.1), (10.3, 11.4), (0.8, 2.75))                                  # the lobby to the stern deck
    box(p, PANE, (-0.5, 0.5), (11.35, 11.45), (0.9, 2.5))
    lib.rod(p, WHITE, (0.0, 9.4, 2.6), (0.0, 9.4, 3.9), 0.05, n=4)
    lamps_of_way(p, 3.9, -7.0, 1.16)
    return p


def lantern_boat(p, x, far=False):
    """A wooden dinner boat at `x`: a slim hull with a high bow, a long low house with paper windows under a dark roof, and red paper lanterns along both eaves. far = fewer lanterns, for boats in a row."""
    panes, lanterns, sides, shape = (2, 4, 4, ((1.74, 0.16), (2.12, 0.16))) if far else (5, 9, 5, ((1.72, 0.12), (1.92, 0.2), (2.12, 0.12)))
    rows = ((-8.6, 0.12, 1.75), (-7.0, 1.0, 1.15), (-5.0, 1.55, 0.8), (6.5, 1.6, 0.75), (8.6, 1.35, 1.0))
    edge = [(x - w, y, z) for y, w, z in rows] + [(x + w, y, z) for y, w, z in rows[::-1]]
    lib.skin(p, BROWN, [[(x + (u - x) * 0.85, y, 0.0) for u, y, _ in edge], edge])
    box(p, CREAM, (x - 1.3, x + 1.3), (-4.9, 6.3), (0.55, 2.15))
    for s in SIDES:
        for a, b in spans(-4.6, 6.0, panes, 0.3):
            box(p, LIT, [x + q for q in pair(s, 1.25, 1.34)], (a, b), (1.15, 1.9))
        for k in range(lanterns):
            lib.lathe(p, LANTERN, shape, centre=(x + s * 1.56, -4.9 + 11.2 * (k + 0.5) / lanterns), n=sides)
    lib.skin(p, CASE, [[(x + u, y, z) for u, z in ((-1.75, 2.1), (1.75, 2.1), (1.2, 2.5), (-1.2, 2.5))] for y in (-5.4, 6.8)])


@piece("LanternBoat")
def lantern_boat_alone():
    """A wooden dinner boat with a long low house, paper windows with light behind them and red paper lanterns along its eaves."""
    p = lib.Prop("GV_LanternBoatFar_01")
    lantern_boat(p, 0.0)
    lib.rod(p, BROWN, (0.0, 7.3, 0.7), (0.0, 7.3, 3.2), 0.05, n=4)
    lib.lathe(p, LANTERN, [(2.5, 0.16), (2.8, 0.28), (3.1, 0.16)], centre=(0.0, 7.3), n=6)
    return p


@piece("LanternBoatRow")
def lantern_boat_row():
    """Four dinner boats tied up side by side, bows to the river, at a narrow float with posts behind them."""
    p = lib.Prop("GV_LanternBoatsFar_01")
    for k in range(4):
        x = -6.0 + 4.0 * k
        lantern_boat(p, x, far=True)
        box(p, WOOD, (x - 0.35, x + 0.35), (8.1, 9.6), (0.84, 0.92))                         # a plank over to the float
    box(p, WOOD, (-8.3, 8.3), (9.2, 10.8), (0.0, 0.86))
    for k in range(5):
        x = -8.0 + 4.0 * k
        lib.rod(p, BROWN, (x, 9.15, 0.0), (x, 9.15, 2.3), 0.13, n=5)
    return p


# ===== At the bank ==================================================================================================

def covered_bridge(p, back, wall, low, high):
    """A bridge with a roof that climbs from the float at y = `back` to the river wall at y = `wall`, its floor from `low` to `high`."""
    def climb(y):
        return low + (high - low) * (y - back) / (wall - back)
    lib.skin(p, GREY, [[(x, y, climb(y) + h) for y, h in ((back - 0.6, 0.0), (back - 0.6, -0.14), (wall, -0.35), (wall, 0.0))] for x in (-1.6, 1.6)])
    stops = [back + 0.3 + (wall - back - 0.6) * k / 7 for k in range(8)]
    for s in SIDES:
        x = s * 1.55
        for h in (1.1, 2.6):
            lib.rod(p, WHITE, (x, stops[0], climb(stops[0]) + h), (x, stops[-1], climb(stops[-1]) + h), 0.07, n=4)
        for k, y in enumerate(stops):
            lib.rod(p, WHITE, (x, y, climb(y) - 0.05), (x, y, climb(y) + 2.62), 0.06, n=4)
            if k:
                lib.rod(p, WHITE, (x, stops[k - 1], climb(stops[k - 1])), (x, y, climb(y) + 2.6), 0.04, n=3)
    lib.skin(p, WHITE, [[(x, y, climb(y) + h) for y in (stops[0] - 0.4, stops[-1] + 0.3) for h in ((2.6, 2.72) if y < 0 else (2.72, 2.6))] for x in (-1.9, 1.9)])


@piece("FerryPier")
def ferry_pier():
    """A pier for fast ferries: a float 60 m long out in the river held by six piles, two waiting rooms of glass under white wing roofs, a lit sign, and a covered bridge that climbs 26 m to the river wall, which is at the back edge, 7 m above the water."""
    p = lib.Prop("GR_FerryPierFar_01")
    half, front, back, deck, quay, wall = 30.0, -17.5, -8.5, 1.1, 7.0, 17.5
    box(p, CASE, (-half, half), (front, back), (0.0, deck - 0.12))
    box(p, GREY, (-half - 0.05, half + 0.05), (front - 0.05, back + 0.05), (deck - 0.12, deck))
    for k in range(10):
        x = -27.0 + 6.0 * k
        box(p, BLACK, (x - 0.2, x + 0.2), (front - 0.2, front + 0.02), (0.1, deck - 0.14))
    for x, y in ((-27.0, front + 1.2), (0.0, front + 1.2), (27.0, front + 1.2), (-27.0, back - 0.9), (3.6, back - 0.9), (27.0, back - 0.9)):
        lib.rod(p, DARK, (x, y, 0.0), (x, y, 7.4), 0.4, n=5)
        lib.lathe(p, WHITE, [(7.38, 0.44), (7.8, 0.08)], centre=(x, y), n=5)
    for s in SIDES:
        room = pair(s, 5.5, 20.5)
        walls = ((-14.6, -0.02), (-10.8, -0.02), (-10.8, 2.84), (-12.5, 2.74), (-14.6, 3.06))    # up into the roof
        posts = ((-14.68, -0.02), (-10.72, -0.02), (-10.72, 2.84), (-12.5, 2.74), (-14.68, 3.06))
        lib.skin(p, GLASS, [[(x, y, deck + z) for y, z in walls] for x in room])
        middle = sum(room) / 2
        box(p, CASE, (middle - 0.9, middle + 0.9), (-14.72, -14.5), (deck, deck + 2.3))    # the doors, to the boats
        for k in range(4):
            x = room[0] + 5.0 * k
            lib.skin(p, WHITE, [[(x + d, y, deck + z) for y, z in posts] for d in (-0.1, 0.1)])
        lib.skin(p, WHITE, [[(x, y, deck + z) for y, z in ((-16.2, 3.25), (-12.5, 2.7), (-9.6, 2.9), (-9.6, 3.05), (-12.5, 2.95), (-16.2, 3.4))] for x in (room[0] - 0.9, room[1] + 0.9)])
        bench(p, (s * 23.5, -10.2), foot=deck)
        ends = pair(s, 24.5, half - 0.15)
        rail(p, DARK, [(ends[0], front + 0.12, deck), (ends[1], front + 0.12, deck)] if s < 0 else [(ends[1], front + 0.12, deck), (ends[0], front + 0.12, deck)], 1.1)
        rail(p, DARK, [(s * (half - 0.15), y, deck) for y in (front + 0.12, (front + back) / 2, back - 0.1)], 1.1)
        rail(p, DARK, [(s * x, back - 0.1, deck) for x in (half - 0.15, 22.5, 15.0, 8.5, 1.9)], 1.1)
    rail(p, DARK, [(-4.5, front + 0.12, deck), (4.5, front + 0.12, deck)], 1.1)
    lib.rod(p, DARK, (-3.6, front + 1.4, deck - 0.02), (-3.6, front + 1.4, 6.2), 0.09, n=5)
    box(p, BLUE, (-4.9, -2.3), (front + 1.28, front + 1.52), (5.0, 6.4))
    for a, b in ((front + 1.24, front + 1.3), (front + 1.5, front + 1.56)):
        box(p, LIT, (-4.7, -2.5), (a, b), (5.3, 6.1))

    covered_bridge(p, back, wall, deck + 0.15, quay)
    return p


@piece("RiverStairs")
def river_stairs():
    """Stone stairs that go down along a river wall into the water, 7 m from top to bottom, dark and green up to where the high tide comes, at 5 m, with an iron handrail. The wall is at the back edge."""
    p = lib.Prop("GR_RiverStairsFar_01")
    n, rise, run, tide, x0, y0, y1 = 28, 0.25, 0.38, 5.0, -6.3, -1.1, 1.1

    def steps(first, last):
        """The outline of some of the steps, from the lower end up."""
        return [point for k in range(first, last) for point in ((x0 + run * k, rise * k), (x0 + run * k, rise * (k + 1)))]
    wet = round(tide / rise)
    end = x0 + run * n + 2.0
    for colour, outline in (("bark", [*steps(0, wet), (end, tide), (end, 0.0)]), ("rock", [*steps(wet, n), (end, rise * n), (end, tide)])):
        lib.skin(p, colour, [[(x, y, z) for x, z in outline] for y in (y0, y1)])
    for k in range(8):                                                                     # courses in the stone's front
        z = 0.5 + 0.55 * k
        box(p, "pine", (x0 + run * (z / rise + 1.5), end - 0.1), (y0 - 0.02, y0 + 0.02), (z, z + 0.12))
    for z in (5.5, 6.1):
        box(p, "concrete", (x0 + run * (z / rise + 1.5), end - 0.1), (y0 - 0.02, y0 + 0.02), (z, z + 0.08))
    path = [(x0 + run * (k + 0.5), y0 + 0.12, rise * (k + 1)) for k in range(7, n, 4)] + [(end - 0.1, y0 + 0.12, rise * n)]
    rail(p, BLACK, path, 1.0)
    lib.rod(p, BLACK, (end - 0.1, y0 + 0.12, rise * n + 1.0), (end - 0.1, y1 - 0.1, rise * n + 1.0), 0.03, n=3)
    lib.rod(p, BLACK, (end - 0.1, y1 - 0.1, rise * n - 0.03), (end - 0.1, y1 - 0.1, rise * n + 1.03), 0.03, n=3)
    for z in (1.6, 4.2):                                                                   # iron rings to tie a boat to
        lib.sweep(p, BLACK, [(4.9 + 0.2 * u, y0, z + 0.2 * v) for u, v in lib.circle(6, 1.0)], 0.035, n=3, closed=True)
    return p


def small_boat(p, x, y, way, stripe):
    """A small motorboat at (x, y), its bow to the left (way -1) or the right (1): hull, a stripe, cabin with a dark screen, motor."""
    def at(u, v):
        return (x + way * u, y + v)
    rows = ((3.1, 0.08, 1.0), (1.9, 0.85, 0.85), (-3.0, 1.1, 0.75))
    edge = [(*at(u, -w), z) for u, w, z in rows] + [(*at(u, w), z) for u, w, z in rows[::-1]]
    lib.skin(p, WHITE, [[(x + (a - x) * 0.92, y + (b - y) * 0.85, 0.0) for a, b, _ in edge], [(a, b, z - 0.22) for a, b, z in edge]])
    lib.skin(p, stripe, [[(x + (a - x) * 1.01, y + (b - y) * 1.03, z - 0.23) for a, b, z in edge], [(x + (a - x) * 1.01, y + (b - y) * 1.03, z) for a, b, z in edge]])
    lib.skin(p, WHITE, [[(*at(u, v), z) for u, z in ((1.3, 0.7), (0.9, 1.25), (-0.9, 1.25), (-0.9, 0.7))] for v in (-0.75, 0.75)])
    lib.skin(p, PANE, [[(*at(u, v), z) for u, z in ((0.85, 1.22), (0.3, 1.7), (-0.8, 1.7), (-0.8, 1.22))] for v in (-0.7, 0.7)])
    lib.skin(p, WHITE, [[(*at(u, v), z) for u, z in ((0.42, 1.68), (0.42, 1.76), (-0.95, 1.76), (-0.95, 1.68))] for v in (-0.8, 0.8)])
    box(p, CASE, sorted((at(-3.3, 0)[0], at(-2.9, 0)[0])), (y - 0.2, y + 0.2), (0.25, 1.15))


@piece("Marina")
def marina():
    """One finger of a marina: a float 26 m long with a gate at the bank's end, six small boats at it, three on each side, between short side floats with posts."""
    p = lib.Prop("GR_MarinaFar_01")
    half, deck = 13.0, 0.55
    box(p, WOOD, (-0.9, 0.9), (-half, half), (0.05, deck))
    box(p, CASE, (-0.8, 0.8), (-half + 0.1, half - 0.1), (0.0, 0.07))
    hues = (BLUE, RED, NAVY, "tractor_green", "food_orange", BLUE)
    for s in SIDES:
        for k in range(4):
            y = -11.4 + 7.0 * k
            box(p, WOOD, pair(s, 0.85, 6.6), (y - 0.3, y + 0.3), (0.0, deck - 0.03))
            lib.rod(p, BROWN, (s * 6.5, y, 0.0), (s * 6.5, y, 2.6), 0.14, n=5)
            lib.lathe(p, WHITE, [(2.58, 0.16), (2.75, 0.03)], centre=(s * 6.5, y), n=5)
        for k in range(3):
            y = -7.9 + 7.0 * k
            small_boat(p, s * 4.3, y - 2.0, -s, hues[k + (3 if s > 0 else 0)])
            lib.rod(p, WHITE, (s * 1.4, y - 2.0, 0.85), (s * 0.8, y - 2.0, 0.5), 0.03, n=3)
            box(p, WHITE, pair(s, 0.55, 0.75), (y - 0.1, y + 0.1), (deck - 0.02, deck + 0.9))   # a post with power and water
    for s in SIDES:                                                                        # the gate at the end by the bank
        lib.rod(p, STEEL, (s * 0.8, half - 0.3, deck - 0.02), (s * 0.8, half - 0.3, deck + 2.2), 0.06, n=4)
    box(p, STEEL, (-0.8, 0.8), (half - 0.34, half - 0.26), (deck + 2.1, deck + 2.2))
    for k in range(4):
        x = -0.48 + 0.32 * k
        lib.rod(p, STEEL, (x, half - 0.3, deck + 0.1), (x, half - 0.3, deck + 2.12), 0.02, n=3)
    lib.rod(p, STEEL, (-0.8, half - 0.3, deck + 0.12), (0.8, half - 0.3, deck + 0.12), 0.03, n=3)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "City")
