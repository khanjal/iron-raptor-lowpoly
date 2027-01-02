"""Eight more ordinary buildings of New York, San Francisco and Las Vegas that stand between the known ones, as shells.

Run:  blender --python art/scripts/neighbours_more.py
What each is like, its size and its parts are in docs/assets/briefs/neighbours-more.md; how a wall is made is in facade_kit.py and landmark_kit.py. Each is a
kind of building, designed here: no real one, no shop or company, and nothing written on the signs, whose blank panels are in the swatch `black`.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import facade_kit as kit
import fresh_lib as lib
from facade_kit import CONCRETE, CREAM, DARK, GREY, ROOF, STEEL, STONE, TAR, WARM, WHITE, WOOD, Block, bays, brackets, building, rect, storeys
from landmark_kit import back_door, doorway, shop_floor
from neighbours_usa import sign_panel

PIECES, piece = lib.registry()
SASH, CROSS, POST = (WHITE, "rail"), (DARK, "cross"), (STEEL, "post")
LOBBY, CLAY, SIDES = "office_dark", "terracotta", (-1, 1)


# ===== New York ===================================================================================================

def window_bands(block, wall, heights, rows, n):
    """Long bands of windows to the front and the back, and two columns of them in the other walls, which go down to heights[0]."""
    ground, low, top = heights
    front, right, back, left = block.sides
    for side in (front, back):
        side.grid(wall, (low, top), bays(0.4, side.wide - 0.4, n, (side.wide - 0.8) / n - 0.3), rows, 0.18)
    for side in (right, left):
        side.grid(wall, (ground, top), bays(2.0, side.wide - 2.0, 2, 1.8), rows, 0.18)


def ribbon_foot(block, wall, low):
    """The ground floor: a lobby between shops, and a plain back."""
    front, _, back, _ = block.sides
    shop_floor(front, LOBBY, low, [(0.6, 6.4), (7.2, 11.6), (20.4, 24.8), (25.6, 31.4)], (), 0.3, 3.7, 0.3, POST)
    doorway(front, 16.0, 5.4, 3.9, STEEL, 4, 0.25, gap=kit.GAP)
    front.box(STEEL, (12.4, 19.6), (3.95, 4.25), 1.8)
    back.grid(wall, (0.0, low), bays(1.0, 31.0, 6, 2.0), [(1.4, 3.4)], 0.18)
    back_door(back, 16.0, 2.0)


def plant_room(p, top):
    """The louvred room for lifts and fans."""
    plant = Block(p, rect(12.0, 7.0, 0.0, 5.0))
    for side in plant.sides:
        side.wall(GREY, top, top + 4.2)
        for v in (1.2, 2.1, 3.0):
            side.slab(DARK, (0.6, side.wide - 0.6), (top + v, top + v + 0.4), 0.1)
    plant.parapet(GREY, top + 3.6, 0.6, TAR)


@piece("RibbonOffice")
def ribbon_office():
    """An office building of the 1950s in pale brick: long bands of windows on fourteen floors, the top four stepping back, and louvred rooms for the lifts."""
    p = lib.Prop("GB_RibbonOffice_01")
    wall, low, storey = "porcelain", 4.8, 3.5
    steps = ((rect(32.0, 20.0), low, 10, 9), (rect(32.0, 16.0, 0.0, 2.0), low + 35.0, 2, 9), (rect(26.0, 12.0, 0.0, 4.0), low + 42.0, 2, 7))
    for k, (plan, z, count, n) in enumerate(steps):
        block = Block(p, plan)
        up = (z, z + storey * count + 1.0)
        window_bands(block, wall, (0.0 if k == 0 else z, *up), storeys(z, count, storey, 1.1, 1.75), n)
        block.parapet(wall, up[1] - 1.0, 1.0, TAR, cap=STEEL)
        if k == 0:
            ribbon_foot(block, wall, low)
    top = low + 49.0
    plant_room(p, top)
    for x in (-11.0, 11.0):
        kit.cooler(p, (x, 1.0), top, (2.6, 4.0, 1.8))
    return p


@piece("NarrowHotel")
def narrow_hotel():
    """A new hotel on a lot 12 m wide: twenty-four floors of windows in five columns between gray panels, with two dark fins up the middle, sides with one column of windows, and a lit slot over the door."""
    p, body = building("GB_NarrowHotel_01", rect(12.0, 21.0))
    wall, low, storey, count = "fabric_grey", 5.6, 3.0, 24
    front, right, back, left = body.sides
    rows = storeys(low, count, storey, 0.35, 2.2)
    top = low + storey * count
    shop_floor(front, LOBBY, low, [(0.5, 3.6), (8.4, 11.5)], (), 0.2, 4.4, 0.4)
    doorway(front, 6.0, 3.0, 3.6, STEEL, 2, 0.2, gap=kit.GAP)
    front.box(STONE, (3.6, 8.4), (3.7, 4.0), 2.0)
    front.box(WARM, (4.0, 8.0), (4.5, 4.75), 0.15)
    for side in (front, back):
        cols = [(0.7, 2.3), (2.8, 4.4), (5.1, 6.9), (7.6, 9.2), (9.7, 11.3)]
        side.grid(wall, (low, top + 1.1), cols, rows, 0.3, band=STONE, band_out=-0.08)
        for u in (4.75, 7.25):
            side.slab(DARK, (u - 0.1, u + 0.1), (low, top + 1.1), 0.35)
    back.grid(wall, (0.0, low), [(0.8, 3.2), (8.8, 11.2)], [(1.4, 3.6)], 0.2)
    back_door(back, 6.0, 2.0)
    for side in (right, left):
        for across in ((0.0, 9.6), (11.4, 21.0)):
            side.wall(wall, 0.0, top + 1.1, across)
        side.wall(wall, 0.0, low, (9.6, 11.4))
        side.grid(STONE, (low, top + 1.1), [(10.0, 11.0)], rows[8:], 0.2, span=(9.6, 11.4))
    front.slab(STONE, (0.0, 12.0), (low - 0.3, low), 0.2)
    body.parapet(wall, top, 1.1, TAR, cap=DARK)
    lib.block(p, GREY, (-4.0, -2.0, top), (4.0, 6.0, top + 4.0))
    lib.block(p, DARK, (-4.2, -2.2, top + 3.9), (4.2, 6.2, top + 4.2))
    kit.cooler(p, (0.0, -6.0), top, (4.0, 3.4, 1.8))
    return p


# ===== San Francisco ==============================================================================================

BRICK, STOREY = "brick", 4.4


def workshop_side(side, n, gate, sill):
    """A wall of the workshop: n wide windows a floor in many panes between brick piers, and in place of window `gate` a gate for trucks."""
    storey, top, rows = STOREY, STOREY * 3 + 1.4, storeys(STOREY, 2, STOREY, 1.0, 2.8)
    share = (side.wide - 1.0) / n
    cols = bays(0.5, side.wide - 0.5, n, share - 1.1)
    side.grid(BRICK, (storey, top), cols, rows, 0.3, bars=CROSS)
    for a, b in cols:
        for row in rows:
            side.quad(DARK, (a, b), (row[0] + 0.66, row[0] + 0.73), -0.3 + kit.GAP)
            side.slab(STONE, (a - 0.15, b + 0.15), (row[0] - 0.22, row[0]), 0.1)
    for k in range(n + 1):
        u = 0.5 + share * k
        side.slab(BRICK, (max(u - 0.45, 0.0), min(u + 0.45, side.wide)), (0.0, top - 1.1), 0.16, edges="lrt")
    side.grid(BRICK, (0.0, storey), cols, [(sill, 3.5)], 0.3, bars=CROSS, fill=lambda i, j: "" if i == gate else None)
    if gate is not None:
        side.box(STEEL, cols[gate], (0.0, 3.5), 0.04, -0.29)
    side.slab(STONE, (0.0, side.wide), (top - 1.1, top - 0.75), 0.26)


def roof_light(p, x, roof):
    """A long light on the roof: glass in its walls, none in its roof."""
    box = Block(p, rect(4.0, 15.0, x, 0.0))
    for side in box.sides:
        side.grid(GREY, (roof, roof + 2.0), bays(0.2, side.wide - 0.2, 6 if side.wide > 5 else 1, 2.0 if side.wide > 5 else 3.2), [(roof + 0.7, roof + 1.7)], 0.1)
    kit.gable_roof(p, ROOF, (4.0, 15.0), roof + 2.0, 0.9, 0.25, "y", 0.12, GREY, (x, 0.0))


@piece("BrickWorkshop")
def brick_workshop():
    """A brick workshop of the 1910s south of the old center, now offices: three floors of wide windows in many panes between brick piers, a gate for trucks, and two long skylights with upright glass."""
    p, body = building("GB_BrickWorkshop_01", rect(27.0, 24.0))
    wall, storey = BRICK, STOREY
    front, right, back, left = body.sides
    roof, top = storey * 3 + 0.2, storey * 3 + 1.4
    for side, n, gate in ((front, 6, 1), (right, 5, None), (back, 6, 4), (left, 5, None)):
        workshop_side(side, n, gate, 0.5 if side is front else 0.9)
    for side, u in ((front, 0.5 + 26.0 / 6 * 4), (back, 0.5 + 26.0 / 6 * 2)):
        doorway(side, u, 1.0, 3.0, DARK, 1, 0.3, gap=kit.GAP)
    front.box(wall, (9.0, 18.0), (top - 0.02, top + 0.9), 0.02, -0.34)
    front.box(STONE, (8.9, 18.1), (top + 0.9, top + 1.05), 0.08, -0.4)
    body.parapet(wall, roof, 1.2, TAR, cap=STONE)
    for x in (-6.5, 6.5):                                                                         # skylights that stand up: glass in the walls, none in the roof
        roof_light(p, x, roof)
    kit.cooler(p, (0.0, 6.0), roof, (2.6, 4.0, 1.7))
    kit.hut(p, wall, (-1.8, -8.0, roof), (1.8, -4.0, roof + 2.8), DARK)
    return p


@piece("CorniceOffice")
def cornice_office():
    """An office building of about 1910 on a wide street, in cream tile: a shop floor, a tall second floor, seven floors of windows in threes, and a deep cornice on brackets."""
    p, body = building("GB_CorniceOffice_01", rect(20.0, 24.0))
    wall, trim, low, storey, count = CREAM, "stucco", 9.4, 3.6, 7
    front, right, back, left = body.sides
    top = low + storey * count + 1.4
    rows = storeys(low, count, storey, 0.9, 2.0)
    share = 19.0 / 4
    shop_floor(front, trim, 5.0, [(0.7, 4.3), (5.4, 8.1), (11.9, 14.6), (15.7, 19.3)], (), 0.5, 3.9, 0.35, POST)
    doorway(front, 10.0, 2.8, 4.2, WOOD, 2, 0.3, gap=kit.GAP)
    front.grid(wall, (5.0, low), bays(0.5, 19.5, 4, share - 1.0), [(5.8, 8.4)], 0.35, bars=POST)
    cols = [q for k in range(4) for q in ((0.5 + share * k + 0.5, 0.5 + share * k + 1.2), (0.5 + share * k + 1.4, 0.5 + share * k + 3.35), (0.5 + share * k + 3.55, 0.5 + share * k + 4.25))]
    front.grid(wall, (low, top), cols, rows, 0.3)
    for k in range(5):
        u = 0.5 + share * k
        front.slab(wall, (max(u - 0.4, 0.0), min(u + 0.4, 20.0)), (low, rows[-1][1] + 0.5), 0.2, edges="lrt")
    front.slab(trim, (0.0, 20.0), (4.7, 5.1), 0.35)
    front.slab(trim, (0.0, 20.0), (low - 0.4, low + 0.05), 0.35)
    front.slab(trim, (0.0, 20.0), (rows[-1][0] - 0.75, rows[-1][0] - 0.4), 0.3)
    front.slab(trim, (0.0, 20.0), (top - 0.75, top - 0.06), 1.5, -0.35)
    brackets(front, trim, 14, top - 1.25, 0.55, 1.25, 0.3)
    for side in (right, left):
        side.grid(BRICK, (0.0, top), bays(1.0, 23.0, 5, 1.4), [(5.9, 8.0), *rows], 0.15, bars=SASH)
    back.grid(BRICK, (0.0, top), bays(1.0, 19.0, 5, 1.4), [(5.9, 8.0), *rows], 0.15, bars=SASH)
    back_door(back, 10.0, 2.0)
    body.parapet(BRICK, top - 1.0, 1.0, TAR)
    kit.hut(p, BRICK, (-6.0, 2.0, top - 1.0), (-1.0, 7.0, top + 2.6), DARK)
    kit.tank(p, (5.0, 5.0), top - 1.0, (1.5, 3.0), 1.8)
    return p


def small_balcony(front, wall, across, z):
    """A glass door, a slab and an iron rail at floor height z."""
    a, b = across
    front.pane((a + 0.4, b - 0.4), (z + 0.12, z + 2.2), 0.1, bars=(WHITE, "post"))
    front.box(wall, (a, b), (z - 0.1, z + 0.08), 1.2)
    front.railing(DARK, (a + 0.05, b - 0.05), z + 0.08, 1.12, 0.95, posts=9, bars=1)
    for j in range(1, 4):
        for u in (a + 0.05, b - 0.05):
            front.beam(DARK, (u, z + 0.08, 0.28 * j), (u, z + 1.0, 0.28 * j), 0.025)


@piece("GarageFlats")
def garage_flats():
    """A plain stucco apartment house of the 1960s: four garage gates and a door under three floors of sliding windows, two stacks of small balconies with iron rails, and a flat roof."""
    p, body = building("GB_GarageFlats_01", rect(16.0, 20.0))
    wall, low, storey = "siding_blue", 3.0, 2.9
    front, right, back, left = body.sides
    top = low + storey * 3 + 0.9
    rows = storeys(low, 3, storey, 0.9, 1.35)
    gates = [(0.5, 3.1), (3.5, 6.1), (9.9, 12.5), (12.9, 15.5)]
    front.grid(wall, (0.0, low), gates, [(0.0, 2.3)], 0.5, fill=lambda i, j: (WHITE,))
    for a, b in gates:
        for v in (0.55, 1.1, 1.65):
            front.quad(GREY, (a + 0.1, b - 0.1), (v, v + 0.06), -0.44)
    doorway(front, 8.0, 1.8, 2.5, WOOD, 1, 0.15, gap=kit.GAP)
    front.grid(wall, (low, top), [(0.6, 2.5), (6.6, 7.6), (8.4, 9.4), (13.5, 15.4)], rows, 0.12, bars=(WHITE, "post"))
    for a, b in ((3.1, 6.0), (10.0, 12.9)):
        for k in range(3):
            z = low + storey * k
            small_balcony(front, wall, (a, b), z)
    front.box(WHITE, (-0.08, 16.08), (top - 0.35, top + 0.05), 0.45, -0.32)
    for side in (right, left):
        side.grid(wall, (0.0, top), [(3.0, 4.4), (9.2, 10.8), (15.4, 16.8)], rows, 0.12, bars=(WHITE, "post"))
    back.grid(wall, (0.0, top), bays(0.5, 15.5, 5, 1.7), [(0.9, 2.1), *rows], 0.12, bars=(WHITE, "post"))
    body.parapet(wall, top - 0.5, 0.5, GREY)
    kit.hut(p, wall, (-1.6, 3.0, top - 0.5), (1.6, 7.0, top + 1.9), DARK)
    for x in (-4.5, 4.5):
        lib.lathe(p, STEEL, [(top - 0.52, 0.25), (top + 0.6, 0.25), (top + 0.62, 0.42), (top + 0.9, 0.1)], centre=(x, 2.0), n=6)
    return p


# ===== Las Vegas ==================================================================================================

@piece("RoadsideShops")
def roadside_shops():
    """A low row of six shops on a wide road: a covered walk on square posts, a front that rises in the middle and at both ends, and blank signs over the shops."""
    p, body = building("GB_RoadsideShops_01", rect(48.0, 15.0, 0.0, 1.5))
    wall, top = "wallpaper", 6.0
    front, right, back, left = body.sides
    shops = [(8.0 * k + a, 8.0 * k + b) for k in range(6) for a, b in ((0.6, 4.6),)]
    shop_floor(front, CREAM, 3.9, shops, [8.0 * k + 6.2 for k in range(6)], 0.3, 2.9, 0.2, POST)
    front.wall(wall, 3.9, top)
    for side in (right, left, back):
        side.wall(wall, 0.0, top)
    for k in range(6):
        back_door(back, 8.0 * k + 4.0, 2.0)
    body.parapet(wall, top - 0.8, 0.8, CREAM, cap=CLAY)
    lib.block(p, CLAY, (-23.9, -9.0, 3.5), (23.9, -5.98, 3.85))                                   # the roof of the walk
    for k in range(13):
        x = -23.6 + 47.2 * k / 12
        lib.block(p, wall, (x - 0.2, -8.9, 0.0), (x + 0.2, -8.5, 3.52))
    for x0, x1, high in ((-23.8, -16.0, 7.6), (-5.0, 5.0, 8.6), (16.0, 23.8, 7.6)):               # the raised parts stand before the wall
        lib.block(p, STONE, (x0, -6.9, 3.84), (x1, -5.55, high))
        lib.block(p, CLAY, (x0 - 0.15, -7.05, high - 0.02), (x1 + 0.15, -5.4, high + 0.25))
    for a, b, v, out in ((1.0, 7.0, 4.7, 0.9), (20.5, 27.5, 5.2, 0.9), (41.0, 47.0, 4.7, 0.9), (10.0, 14.0, 4.35, 0.0), (34.0, 38.0, 4.35, 0.0)):
        sign_panel(front, WHITE, (a, b), (v, v + (1.9 if out else 1.3)), out + 0.25)
    for k in range(6):
        kit.cooler(p, (-20.0 + 8.0 * k, 3.0), top - 0.8, (2.2, 3.2, 1.3))
    return p


def flat_fronts(front, wall, storey, k):
    """The wall behind one walk: a door and a window for each of eight flats."""
    z = storey * k
    cols = [q for j in range(8) for q in ((4.25 * j + 0.5, 4.25 * j + 1.5), (4.25 * j + 2.0, 4.25 * j + 3.7))]
    front.wall(wall, z, z + storey + 0.1 * k)
    for i, (a, b) in enumerate(cols):
        if i % 2:
            front.slab(WHITE, (a - 0.1, b + 0.1), (z + 0.9, z + 2.3), 0.05)
            front.pane((a, b), (z + 1.0, z + 2.2), 0.05 + kit.GAP)
        else:
            front.slab(CLAY, (a, b), (z, z + 2.25), 0.08, edges="lrt")


def open_walk(p, wall, place, stairs):
    """The posts of the two walks, and the rail of the upper one, which is open where a stair comes up. place = front edge, its height, the roof's."""
    edge, storey, top = place
    for k in range(9):
        x = max(-16.6, min(16.6, -17.0 + 4.25 * k))                                                # where two flats meet
        lib.block(p, wall, (x - 0.18, edge + 0.06, 0.0), (x + 0.18, edge + 0.42, storey - 0.18))
        lib.block(p, wall, (x - 0.12, edge + 0.06, storey - 0.02), (x + 0.12, edge + 0.3, top + 0.02))
    edges = [-16.6, *[v for x in stairs for v in (x - 0.75, x + 0.75)], 16.6]
    for a, b in zip(edges[::2], edges[1::2]):
        for z in (0.5, 1.0):
            lib.rod(p, DARK, (a, edge + 0.1, storey + z), (b, edge + 0.1, storey + z), 0.035, n=3)
        n = round((b - a) / 0.8)
        for j in range(n + 1):
            x = a + (b - a) * j / n
            lib.rod(p, DARK, (x, edge + 0.1, storey - 0.02), (x, edge + 0.1, storey + 1.0), 0.025, n=3)


def outside_stair(p, wall, x, edge, storey):
    """A straight open stair from the upper walk down to the front: 16 steps up of 19 cm."""
    n, run = 16, 0.27
    foot = edge - run * n
    for k in range(1, n):
        z, y = storey * (n - k) / n, edge - run * (k - 1)
        lib.block(p, CONCRETE, (x - 0.65, y - run - 0.03, z - 0.06), (x + 0.65, y, z))
    for s in SIDES:
        lib.skin(p, wall, [[(x + s * d, y, z) for y, z in ((edge + 0.02, storey - 0.45), (edge + 0.02, storey), (foot, 0.15), (foot, 0.0), (foot + 0.3, 0.0))] for d in (0.63, 0.73)])
        lib.rod(p, DARK, (x + s * 0.69, edge + 0.1, storey + 1.0), (x + s * 0.69, foot + 0.1, 1.15), 0.035, n=3)
        lib.rod(p, DARK, (x + s * 0.69, foot + 0.1, 0.1), (x + s * 0.69, foot + 0.1, 1.16), 0.03, n=3)


@piece("StairFlats")
def stair_flats():
    """An apartment building of the 1980s on the edge of the desert: two floors of flats in tan stucco along open walks, two outside stairs, a low tiled roof and rows of air units."""
    p, body = building("GB_StairFlats_01", rect(34.0, 11.0, 0.0, 1.2))
    wall, storey = "tan_uniform", 3.0
    front, right, back, left = body.sides
    top = storey * 2 + 0.1
    for k in range(2):
        flat_fronts(front, wall, storey, k)
    back.grid(wall, (0.0, top), bays(0.5, 33.5, 8, 2.2), [(0.9, 2.3), (3.9, 5.3)], 0.12, bars=(WHITE, "post"))
    for side in (right, left):
        side.grid(wall, (0.0, top), [(4.9, 6.1)], [(1.0, 2.2), (4.0, 5.2)], 0.12)
    deck = (-6.0, -4.28)                                                                          # the walk on the second floor
    lib.block(p, CONCRETE, (-16.9, deck[0], storey - 0.2), (16.9, deck[1], storey))
    stairs = (-10.65, 10.65)                                                                      # between two posts
    open_walk(p, wall, (deck[0], storey, top), stairs)
    for x in stairs:                                                                              # each goes straight down to the front
        outside_stair(p, wall, x, deck[0], storey)
    cover = Block(p, rect(34.0, 12.7, 0.0, 0.35))
    kit.hip_roof(cover, CLAY, top, 1.9, 0.5, 5.0, soffit=WHITE)
    cover.lid(WHITE, top, up=False)                                                               # the ceiling over the walk
    for k in range(4):                                                                            # air units on the ground at the back
        lib.block(p, GREY, (-13.6 + 8.6 * k, 7.2, 0.0), (-12.4 + 8.6 * k, 8.2, 1.0))
    return p


PARKED = ("paint_white", "cloth_red", "truck_blue", "metal_dark", "cream", "fabric_grey", "black")


def deck_side(side, wall, storey, count, n):
    """An open side: a rail at every deck, and posts."""
    for k in range(1, count + 1):
        side.box(wall, (0.0, side.wide), (storey * k - 0.45, storey * k + 0.95), 0.0, -0.85)
    for a, b in bays(0.0, side.wide, n, 0.7):
        side.box(wall, (a, b), (0.0, storey * count), -0.06, -0.84)


def stair_tower(p, wall, at, storey, count):
    """A stair at the front, with a door and a window on every floor."""
    top = storey * count
    tower = Block(p, rect(6.4, 5.0, *at))
    for side in tower.sides[1:]:
        side.wall(wall, 0.0, top + 3.6)
    street = tower.sides[0]
    street.grid(wall, (0.0, top + 3.6), [(1.7, 4.7)], storeys(storey, count, storey, 0.5, 2.2), 0.15)
    doorway(street, 3.2, 1.6, 2.5, DARK, 2, 0.12, gap=kit.GAP)
    tower.parapet(wall, top + 3.2, 0.4, TAR, cap=CLAY)


def ramps(p, storey, count):
    """A ramp from each floor to the next along the back: 7 in 100, each the other way."""
    for k in range(count):
        ends = (-24.0, 24.0) if k % 2 == 0 else (24.0, -24.0)
        low, high = storey * k, storey * (k + 1)
        side = ((ends[0], low - 0.2 * (k > 0)), (ends[1], high - 0.35), (ends[1], high - 0.02), (ends[0], low + 0.06))
        lib.skin(p, CONCRETE, [[(x, y, z) for x, z in side] for y in (13.5, 17.1)])


def parked_cars(p, top):
    """Two rows of cars on the top deck, with gaps."""
    for k, x in enumerate(-27.0 + 2.8 * j for j in range(20)):
        for y in (-13.0, 13.0):
            if (k * 5 + (y > 0) * 3) % 4 and not (y > 0 and x > 14.0):
                paint = PARKED[(k * 3 + (y > 0) * 2) % len(PARKED)]
                lib.block(p, paint, (x - 0.9, y - 2.2, top + 0.25), (x + 0.9, y + 2.2, top + 0.85))
                lib.block(p, LOBBY, (x - 0.75, y - 1.1, top + 0.84), (x + 0.75, y + 1.3, top + 1.4))
                lib.block(p, "black", (x - 0.85, y - 1.7, top - 0.01), (x + 0.85, y + 1.7, top + 0.27))


@piece("HotelGarage")
def hotel_garage():
    """The parking deck behind a big hotel: five open floors of pale concrete and a deck on top, two stair towers with windows, a ramp from floor to floor along the back, and cars on the top under tall lamps."""
    p, body = building("GB_HotelGarage_01", rect(66.0, 36.0))
    wall, storey, count = "stucco", 3.3, 5
    front, right, back, left = body.sides
    top = storey * count
    lib.block(p, DARK, (-31.9, -16.9, 0.0), (31.9, 13.6, top - 0.3))                              # the dark inside
    for side, n in ((front, 11), (right, 6), (back, 11), (left, 6)):
        deck_side(side, wall, storey, count, n)
    body.lid(CONCRETE, top, -0.8)
    for x, y in ((-29.0, -18.4), (29.0, -18.4)):                                                  # the stairs
        stair_tower(p, wall, (x, y), storey, count)
    for x in (-3.0, 3.0):                                                                         # the way in and out
        front.box(WARM, (33.0 + x - 2.0, 33.0 + x + 2.0), (storey - 0.3, storey - 0.05), 0.12)
    ramps(p, storey, count)
    lib.block(p, LOBBY, (16.0, 13.6, top - 0.02), (26.0, 16.6, top + 0.06))                       # where it comes out on top
    for y in (13.5, 16.7):
        lib.block(p, wall, (15.8, y - 0.1, top - 0.02), (26.0, y + 0.1, top + 1.0))
    lib.block(p, wall, (15.8, 13.5, top - 0.02), (16.0, 16.7, top + 1.0))
    parked_cars(p, top)
    for x in (-20.0, 0.0, 20.0):
        lib.rod(p, STEEL, (x, 0.0, top - 0.02), (x, 0.0, top + 7.0), 0.13, n=5)
        for s in SIDES:
            lib.block(p, STEEL, (min(0.0, s * 1.6) + x, -0.1, top + 6.8), (max(0.0, s * 1.6) + x, 0.1, top + 6.95))
            lib.block(p, WARM, (x + s * 1.3 - 0.4, -0.25, top + 6.68), (x + s * 1.3 + 0.4, 0.25, top + 6.82))
    return p


if __name__ == "__main__":
    lib.run(PIECES, "City")
