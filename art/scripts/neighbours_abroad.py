"""Ordinary buildings of Tokyo, London and Paris that stand between the known ones, as shells.

Run:  blender --python art/scripts/neighbours_abroad.py
What each is like, its size and its parts are in docs/assets/briefs/neighbours.md; how a wall is made is in facade_kit.py and landmark_kit.py. Each is a
kind of building, designed here: no real one, no shop or company, and nothing written on the signs.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import facade_kit as kit
import fresh_inlay as inlay
import fresh_lib as lib
from city_abroad import chimney_stack, outside_stair
from city_types import bay_window
from facade_kit import (AMBER, BLACK, CONCRETE, CREAM, DARK, GREEN, GREY, RED, ROOF, SLATE, STEEL, STONE, TAR, WHITE, WOOD, Block, bays, building,
                        rect, storeys)
from landmark_kit import back_door, doorway, shop_floor

PIECES, piece = lib.registry()
LINEN, NAVY, STOCK, ZINC, CASES = "linen", "navy", "tan_uniform", "fabric_blue", "porcelain"
TILE, BOARDS, SHUTTER, OCHRE, PANEL = "grey_suit", "fabric_brown", "siding_grey", "egg_brown", "siding_blue"
CANVAS, TAN = "fabric_red", "wallpaper"
SASH, CROSS, POST = (WHITE, "rail"), (WHITE, "cross"), (STEEL, "post")


# ===== Tokyo ======================================================================================================

def sign_boxes(side, u, rows, paints, reach=1.1):
    """A column of blank lit sign boxes edge-on to the street, one a floor, each on two arms."""
    for k, (low, high) in enumerate(rows):
        side.box(paints[k % len(paints)], (u - 0.14, u + 0.14), (low, high), 0.15 + reach, 0.15)
        for v in (low + 0.3, high - 0.3):
            side.box(DARK, (u - 0.04, u + 0.04), (v - 0.04, v + 0.04), 0.17, -0.02)


@piece("SignEdgeBuilding")
def sign_edge_building():
    """Eight floors of small offices and restaurants on a lot 8 m wide: one band of windows a floor, and blank sign boxes up the right edge."""
    p, body = building("GB_SignEdgeBuilding_01", rect(8.0, 14.0))
    wall, storey, count, low = "paint_white", 3.5, 7, 4.2
    front, right, back, left = body.sides
    roof = low + storey * count
    top = roof + 0.9
    rows = storeys(low, count, storey, 1.0, 1.9)
    shop_floor(front, DARK, low, [(0.4, 3.1)], (4.1, 6.4), 0.3, 3.1, bars=POST)
    front.box(CANVAS, (0.2, 5.1), (3.25, 4.0), 0.5)
    front.grid(wall, (low, top), bays(0.5, 6.7, 3, 1.95), rows, 0.2)
    sign_boxes(front, 7.45, [(a - 0.5, b + 0.5) for a, b in rows], (NAVY, AMBER, "label_blue", RED, DARK, GREEN, "paint_yellow"))
    left.wall(wall, 0.0, top)
    right.grid(wall, (0.0, top), bays(8.0, 13.0, 2, 1.1), rows, 0.15)
    back.grid(wall, (0.0, top), bays(0.5, 4.3, 2, 1.1), rows, 0.15)
    outside_stair(back, (4.7, 7.8), storey, low, count)
    body.parapet(wall, roof, 0.9, TAR)
    kit.hut(p, wall, (0.4, 1.0, roof), (3.2, 4.6, roof + 3.0), DARK)
    for y in (-3.6, 0.2):
        kit.cooler(p, (-1.9, y), roof, (1.8, 2.8, 1.4))
    return p


@piece("GlassSliver")
def glass_sliver():
    """A narrow office building of ten floors: a glass front in a dark frame, plain side walls, and a top floor that steps back behind a terrace."""
    p, body = building("GB_GlassSliver_01", rect(11.0, 14.0))
    wall, frame, storey, count, low = CASES, "office_dark", 3.8, 8, 5.0
    front, right, back, left = body.sides
    roof = low + storey * count
    top = roof + 1.0
    rows = storeys(low, count, storey, 0.7, 2.8)
    shop_floor(front, frame, low, [(0.5, 3.9), (4.3, 7.7)], (9.3,), 0.15, 3.9, 0.6, POST)
    front.grid(frame, (low, top), bays(0.6, 10.4, 5, 1.8), rows, 0.25)
    for u in (0.0, 10.55):                                                   # the side walls come forward as two fins
        front.slab(wall, (u, u + 0.45), (0.0, top), 0.45)
    for side in (right, left):
        side.grid(wall, (0.0, top), [(3.0, 4.0), (10.0, 11.0)], rows, 0.15)
    back.grid(wall, (0.0, top), bays(0.5, 7.2, 3, 1.3), rows, 0.15)
    back_door(back, 9.1)
    body.parapet(wall, roof, 1.0, TAR)
    attic = Block(p, rect(9.4, 8.6, 0.0, 1.4))
    for k, side in enumerate(attic.sides):
        side.grid(frame, (roof, roof + 3.6), bays(0.3, side.wide - 0.3, 4 if k % 2 == 0 else 3, 1.7), [(roof + 0.4, roof + 2.9)], 0.15)
    attic.cornice(wall, roof + 3.2, 0.5, 0.3)
    attic.lid(TAR, roof + 3.7)
    for x in (-2.2, 2.2):
        kit.cooler(p, (x, 1.8), roof + 3.7, (2.2, 3.4, 1.4))
    return p


def flats_step(p, y, up, count, base, head):
    """One step of the setback flats, its front at y: the walls from `base` to `head`, and windows for `count` floors from up[0]; returns its Block."""
    z, storey = up
    body = Block(p, [(-3.5, y), (3.5, y), (3.5, 6.5), (-3.5, 6.5)])
    front, right, back, left = body.sides
    small = storeys(z, count, storey, 0.9, 1.2)
    front.grid(TAN, (z, head), [(0.5, 2.9), (4.3, 5.9)], storeys(z, count, storey, 0.2, 2.1), 0.15, bars=POST)
    right.grid(TAN, (base, head), [(right.wide - 3.4, right.wide - 2.3)], small, 0.12)
    left.wall(TAN, base, head)
    back.grid(TAN, (base, head), bays(0.4, 3.6, 2, 0.9), small, 0.12)
    return body


def terrace(p, body, y, z):
    """The flat top of a step with a low wall on the street side."""
    body.lid(TAR, z)
    lib.block(p, TAN, (-3.5, y, z - 0.01), (3.5, y + 0.15, z + 0.95))
    for a, b in ((-3.5, -3.35), (3.35, 3.5)):
        lib.block(p, TAN, (a, y + 0.14, z - 0.01), (b, y + 2.31, z + 0.95))


@piece("SetbackFlats")
def setback_flats():
    """Small flats on a lot 7 m wide, tiled in tan: a balcony to every floor over a parking space, and upper floors that step back from the street to let light in."""
    p = lib.Prop("GB_SetbackFlats_01")
    storey, low = 3.0, 3.2
    fifth, sixth, roof = (low + storey * k for k in (4, 5, 6))
    first = flats_step(p, -6.5, (low, storey), 4, 0.0, fifth)
    terrace(p, first, -6.5, fifth)
    terrace(p, flats_step(p, -4.2, (fifth, storey), 1, fifth, sixth), -4.2, sixth)
    flats_step(p, -1.9, (sixth, storey), 1, sixth, roof + 0.5).parapet(TAN, roof, 0.5, TAR, 0.2)
    front, _, back, _ = first.sides
    for k in range(4):
        front.balcony(LINEN, (0.3, 6.1), low + 0.05 + storey * k, 1.15, 1.05)
    front.grid(CONCRETE, (0.0, low), [(0.4, 3.6)], [(0.0, 2.5)], 2.2, fill=lambda i, j: (STEEL,))    # a parking space with its shutter down
    doorway(front, 5.3, 1.3, 2.5, WOOD, 1, 0.12, gap=kit.GAP)
    outside_stair(back, (3.9, 6.8), storey, low, 6)
    lib.lathe(p, CREAM, [(roof, 0.8), (roof + 1.7, 0.8), (roof + 2.0, 0.3)], centre=(-1.8, 3.6), n=8)
    return p


@piece("WoodenShopRow")
def wooden_shop_row():
    """Three old wooden shops under one tiled roof: sliding glass doors behind cloths, a tiled lean-to over the pavement, and lattice windows above."""
    p, body = building("GB_WoodenShopRow_01", rect(18.0, 9.0))
    front, right, back, left = body.sides
    top = 5.6
    for k, cloth in enumerate((NAVY, CANVAS, GREEN)):
        u = 6.0 * k
        front.grid(WOOD, (0.0, 2.9), [(u + 0.35, u + 1.9), (u + 2.1, u + 3.9), (u + 4.1, u + 5.65)], [(0.1, 2.1)], 0.15, span=(u, u + 6.0), bars=(WOOD, "cross"))
        for j in range(4):
            front.slab(cloth, (u + 1.95 + 0.53 * j, u + 2.44 + 0.53 * j), (2.0, 2.65), 0.12)
        front.grid("cream" if k == 1 else BOARDS, (2.9, top), [(u + 0.7, u + 5.3)], [(3.95, 5.0)], 0.12, span=(u, u + 6.0))
        for j in range(12):
            v = u + 0.7 + 4.6 * (j + 0.5) / 12
            front.slab(WOOD, (v - 0.03, v + 0.03), (3.95, 5.0), 0.04, -0.04, "lr")
        front.box(RED, (u + 5.68, u + 5.98), (1.75, 2.45), 0.62, 0.32)        # a paper lantern under the lean-to, with nothing on it
        front.box(WOOD, (u + 5.78, u + 5.88), (2.45, 2.55), 0.52, -0.02)
    for side in (right, left):
        side.grid(BOARDS, (0.0, top), [(6.0, 7.2)], [(3.9, 5.0)], 0.1)
        for v in (2.8, 5.3):
            side.slab(WOOD, (0.0, side.wide), (v, v + 0.15), 0.05)
    back.grid(BOARDS, (0.0, top), bays(0.5, 17.5, 6, 1.2), [(3.9, 5.0)], 0.1)
    for u in (3.0, 9.0, 15.0):
        back.slab(WOOD, (u - 0.5, u + 0.5), (0.0, 2.1), 0.05)
    lib.skin(p, TILE, [[front.at(u, v, out) for out, v in ((1.2, 2.7), (1.2, 2.86), (0.0, 3.5), (0.0, 3.3))] for u in (-0.15, 18.15)])
    kit.gable_roof(p, TILE, (18.0, 9.0), top, 2.1, 0.75, "x", 0.2, BOARDS)
    lib.block(p, TAR, (-9.8, -0.2, top + 2.1), (9.8, 0.2, top + 2.5))
    for k in range(25):                                                      # the rolls of the tiles
        x = -9.0 + 0.75 * k
        for s in (-1, 1):
            lib.rod(p, TAR, (x, s * 5.2, top - 0.09), (x, s * 0.2, top + 2.19), 0.07, n=3)
    return p


# ===== London =====================================================================================================

def gable_front(side, colours, u, v, half, rise):
    """A brick gable over a street wall with a stone coping round it and a window in it."""
    wall, trim = colours
    for paint, more, near, far in ((trim, 0.2, 0.02, -0.5), (wall, 0.0, 0.08, 0.0)):
        shape = [(-half - more, 0.0), (half + more, 0.0), (half + more, rise * 0.3 + more), (half * 0.25 + more, rise + more),
                 (-half * 0.25 - more, rise + more), (-half - more, rise * 0.3 + more)]
        lib.skin(side.p, paint, [[side.at(u + du, v + dv, out) for du, dv in shape] for out in (near, far)])
    side.slab(trim, (u - 0.75, u + 0.75), (v + 0.5, v + 2.7), 0.12)
    side.pane((u - 0.55, u + 0.55), (v + 0.7, v + 2.5), 0.18, SASH)


@piece("BrickOffices")
def brick_offices():
    """A Victorian office building in red brick banded with stone: a stone ground floor, sash windows in pairs, and two stepped gables at the roof."""
    p, body = building("GB_BrickOffices_01", rect(20.0, 15.0))
    wall, trim, low, top = "brick", LINEN, 4.8, 18.4
    front, right, back, left = body.sides
    rows = [(5.8, 8.3), (9.5, 11.7), (12.8, 14.8), (15.9, 17.5)]
    shop_floor(front, trim, low, [(0.6, 4.2), (6.6, 8.2), (11.8, 13.4), (15.8, 19.4)], (5.4, 10.0, 14.6), 0.8, 3.7, 0.35, CROSS)
    front.slab(trim, (8.5, 11.5), (3.2, 3.7), 0.6)
    pairs = [(c + s * 0.85 - 0.6, c + s * 0.85 + 0.6) for c in (2.5, 6.25, 10.0, 13.75, 17.5) for s in (-1, 1)]
    front.grid(wall, (low, top), pairs, rows, 0.2, bars=SASH)
    for a, b in rows[:3]:
        front.heads(trim, pairs, b, b + 0.3, 0.06, 0.05)
    for a, _ in rows:
        front.slab(trim, (0.03, 19.97), (a - 0.3, a - 0.1), 0.14)
    for u in (0.0, 4.15, 7.9, 11.7, 15.45, 19.6):                            # brick piers between the pairs
        front.slab(wall, (u, u + 0.4), (low, top), 0.18, 0.0, "lr")
    front.slab(trim, (0.0, 20.0), (top - 0.6, top), 0.5, -0.3)
    for side in (right, left):
        side.wall(wall, 0.0, top)
    back.grid(wall, (0.0, top), bays(0.6, 19.4, 6, 1.3), [(1.4, 3.6), *rows], 0.15, bars=SASH)
    back_door(back, 10.0)
    kit.gable_roof(p, SLATE, (20.0, 15.0), top, 5.0, 0.05, "x", 0.2, wall, ends=0.0)
    for u in (6.25, 13.75):
        gable_front(front, (wall, trim), u, top, 2.9, 4.3)
        x = u - 10.0
        kit.gable_roof(p, SLATE, (5.0, 5.0), top, 3.4, 0.0, "y", 0.15, centre=(x, -4.6), ends=0.0)
    for x in (-9.6, 9.6):
        chimney_stack(p, wall, (x - 0.38, -1.2, top + 2.0), (x + 0.38, 1.6, top + 7.2), 6)
    return p


def street_line(body, n, out, z):
    """The line of a corner Block's first n sides moved `out`, ending flush with its party walls: the left one and the back."""
    line = body.loop(out, z)[:n + 1]
    return [(body.points[0][0], *line[0][1:]), *line[1:n], (line[n][0], body.points[n][1], z)]


def street_cornice(body, n, colour, top):
    """A cornice along the n street sides only: a neighbour stands against the others."""
    profile = ((0.0, -0.9), (0.25, -0.9), (0.25, -0.5), (0.6, -0.27), (0.7, -0.27), (0.7, 0.0), (0.0, 0.0))
    lines = [street_line(body, n, out, top + v) for out, v in profile]
    lib.skin(body.p, colour, [[line[k] for line in lines] for k in range(n + 1)])


def corner_roof(body, wall, top, slope):
    """A slate roof, flat on top, that slopes to the streets; the two party walls go up with it."""
    rise, run = slope
    low, high = street_line(body, 3, 0.0, top), street_line(body, 3, -run, top + rise)
    for k in range(3):
        inlay.face(body.p, SLATE, [low[k], low[k + 1], high[k + 1], high[k]])
    far = [(x, y, top) for x, y in body.points[3:]]
    peak = (*body.points[4], top + rise)
    inlay.face(body.p, wall, [far[0], far[1], peak, high[3]])
    inlay.face(body.p, wall, [far[1], low[0], high[0], peak])
    inlay.face(body.p, ROOF, [*high, peak])


@piece("StoneCornerOffices")
def stone_corner_offices():
    """A pale stone office building on a corner: shops under tall windows between flat piers, a heavy cornice, a slate roof and a lead dome over the cut corner."""
    p = lib.Prop("GB_StoneCornerOffices_01")
    wall, trim, low, top = LINEN, WHITE, 5.0, 19.6
    body = Block(p, [(-10.0, -8.0), (6.6, -8.0), (10.0, -4.6), (10.0, 8.0), (-10.0, 8.0)])
    front, corner, right, back, left = body.sides
    rows = [(6.0, 8.8), (9.9, 12.3), (13.3, 15.5), (16.4, 18.2)]
    for side, n in ((front, 5), (corner, 1), (right, 4)):
        wide = side.wide / n
        cols = bays(0.0, side.wide, n, wide - 1.5)
        if side is corner:
            side.wall(wall, 0.0, low)
            doorway(side, side.wide / 2, 2.4, 3.9, WOOD, 2, 0.2, gap=kit.GAP)
        else:
            shop_floor(side, wall, low, cols, (), 0.6, 4.0, 0.35, CROSS)
        side.grid(wall, (low, top), cols, rows, 0.3, bars=CROSS)
        for k in range(n + 1):
            a, b = max(wide * k - 0.4, 0.0), min(wide * k + 0.4, side.wide)
            side.slab(trim, (a, b), (low + 0.5, 15.9), 0.2)
        side.slab(trim, (0.0, side.wide), (low - 0.1, low + 0.5), 0.3)
        side.slab(trim, (0.0, side.wide), (15.9, 16.25), 0.35)
    left.wall(wall, 0.0, top)
    back.grid(wall, (0.0, top), bays(0.5, 19.5, 5, 1.5), [(1.2, 3.4), *rows], 0.15, bars=CROSS)
    back_door(back, 8.1)
    street_cornice(body, 3, trim, top)
    corner_roof(body, wall, top, (2.8, 2.0))
    for side, n in ((front, 4), (right, 3)):
        for a, b in bays(1.6, side.wide - 1.6, n, 0.0) if side is front else bays(2.0, side.wide - 1.2, n, 0.0):
            kit.dormer(side, trim, a, top + 0.1, (1.4, 1.9), 0.25, 1.6, SLATE, bars=CROSS)
    at = (7.0, -5.0)
    drum = Block(p, lib.circle(8, 2.3, *at))
    drum.ring(trim, [(0.0, top - 0.1), (0.0, top + 3.6), (0.3, top + 3.6), (0.3, top + 4.1), (0.0, top + 4.1)])
    drum.ring(GREY, [(0.0, top + 4.1), (-0.2, top + 5.2), (-0.8, top + 6.2), (-1.6, top + 6.9), (-2.1, top + 7.1)])
    drum.lid(GREY, top + 7.1, -2.1)
    lib.lathe(p, GREY, [(top + 7.0, 0.14), (top + 8.9, 0.03)], centre=at, n=5)
    chimney_stack(p, wall, (-9.9, -1.5, top), (-9.1, 1.5, top + 4.8), 6)
    return p


@piece("SixtiesOffices")
def sixties_offices():
    """A plain office block of the 1960s: shops under a flat canopy, seven floors of level windows over blue panels between concrete ribs, a plant room."""
    p, body = building("GB_SixtiesOffices_01", rect(24.0, 15.0))
    wall, storey, count, low = CONCRETE, 3.4, 7, 4.4
    front, right, back, left = body.sides
    roof = low + storey * count
    top = roof + 0.8
    rows = storeys(low, count, storey, 1.1, 1.9)
    shop_floor(front, DARK, low, [(0.5, 5.2), (7.6, 10.0), (14.0, 16.4), (18.8, 23.5)], (6.4, 12.0, 17.6), 0.3, 3.0, 0.6, POST)
    front.box(wall, (0.0, 24.0), (3.25, 3.6), 2.0)
    for side in (front, back):
        cols = bays(0.0, 24.0, 10, 2.1)
        side.grid(wall, (low, top), cols, rows, 0.2, band=PANEL, band_out=-0.08, bars=(STEEL, "post"))
        side.slab(wall, (0.0, 24.0), (roof + 0.05, top), 0.1)
    back.grid(wall, (0.0, low), bays(0.5, 23.5, 6, 1.6), [(1.2, 3.0)], 0.15)
    back_door(back, 12.0)
    for side in (right, left):
        side.grid(wall, (0.0, top), [(6.9, 8.1)], rows, 0.15)
    body.parapet(wall, roof, 0.8, TAR)
    plant = Block(p, rect(10.0, 7.0, 3.0, 1.5))
    plant.ring(PANEL, [(0.0, roof), (0.0, roof + 3.0)])
    plant.cornice(wall, roof + 2.9, 0.3, 0.15)
    plant.lid(TAR, roof + 3.2)
    for x in (-8.0, -4.8):
        kit.cooler(p, (x, 1.0), roof, (2.2, 3.6, 1.5))
    return p


def wharf_front(side, colours, top, storey, rows):
    """The street or the river front of the warehouse: small windows, loading doors one above the other, a hoist and a loft window in each gable."""
    wall, trim = colours
    cols, count = [*bays(0.5, 9.0, 3, 1.3), *bays(13.0, 21.5, 3, 1.3)], len(rows)
    for span, three in (((0.0, 9.6), cols[:3]), ((12.4, 22.0), cols[3:])):
        side.grid(wall, (0.0, top), three, rows, 0.25, span=span, bars=CROSS)
    side.grid(wall, (0.0, top), [(10.0, 12.0)], [(storey * k + 0.1, storey * k + 2.6) for k in range(count)], 0.25, span=(9.6, 12.4), fill=lambda i, j: GREEN)
    for _, high in rows:
        side.heads(trim, cols, high, high + 0.28, 0.05, 0.12)
    for k in range(1, count):
        side.box(WOOD, (9.9, 12.1), (storey * k - 0.08, storey * k + 0.08), 0.9)
    for u in (5.5, 16.5):                                                # a loft window in each gable
        side.slab(trim, (u - 0.8, u + 0.8), (top + 0.6, top + 2.2), 0.05)
        side.pane((u - 0.65, u + 0.65), (top + 0.75, top + 2.05), 0.11, CROSS)
    side.box(DARK, (10.85, 11.15), (top - 0.45, top - 0.1), 1.7, -0.02)
    side.beam(BLACK, (11.0, top - 0.4, 1.5), (11.0, top - 2.6, 1.5), 0.04)


@piece("BrickWharf")
def brick_wharf():
    """An old river warehouse in yellow-grey brick: five floors of small windows, a column of loading doors with a hoist over it, and two slate gables."""
    p, body = building("GB_BrickWharf_01", rect(22.0, 15.0))
    wall, trim, storey, count = STOCK, "brick", 3.5, 5
    front, right, back, left = body.sides
    top = storey * count + 0.5
    rows = storeys(0.0, count, storey, 1.2, 1.5)
    for side in (front, back):
        wharf_front(side, (wall, trim), top, storey, rows)
    for side in (right, left):
        side.grid(wall, (0.0, top), bays(0.6, 14.4, 4, 1.2), rows[1:], 0.2, bars=CROSS)
    for x in (-5.5, 5.5):
        kit.gable_roof(p, SLATE, (11.0, 15.0), top, 3.6, 0.0, "y", 0.2, wall, (x, 0.0), ends=-0.35)
        for y in (-7.5, 7.5):                                                # a brick gable stands up past the slates
            s = -1 if y < 0 else 1
            ends = sorted((y, y - s * 0.4))
            lib.skin(p, wall, [[(x + a, v, top + z) for a, z in ((-5.47, 0.0), (5.47, 0.0), (5.47, 0.35), (0.6, 4.0), (-0.6, 4.0), (-5.47, 0.35))] for v in ends])
    return p


# ===== Paris ======================================================================================================

def bay_railing(side, u, floor):
    """An iron railing on top of a slanted bay 3 m wide: it follows the bay's three sides."""
    path = [(u + 0.08, 0.0), (u + 0.64, 0.72), (u + 2.36, 0.72), (u + 2.92, 0.0)]
    for (a, near), (b, far) in zip(path, path[1:]):
        for v in (0.45, 0.9):
            side.beam(BLACK, (a, floor + v, near), (b, floor + v, far), 0.03)
    for k in range(5):
        at = u + 0.64 + 0.43 * k
        side.beam(BLACK, (at, floor, 0.72), (at, floor + 0.9, 0.72), 0.03)


@piece("BowStoneHouse")
def bow_stone_house():
    """A stone house of about 1905: shops under one long awning, two stacks of bow windows with balconies between them, and a tall slate roof."""
    p, body = building("GB_BowStoneHouse_01", rect(15.0, 13.0))
    wall, trim, low, top = STONE, LINEN, 4.6, 19.8
    front, right, back, left = body.sides
    rows = storeys(low + 0.2, 5, 3.0, 0.45, 2.05)
    shop_floor(front, "book_green", low, [(0.4, 3.7), (11.3, 14.6)], (4.7, 7.5, 10.3), 0.5, 3.0, 0.3, (WHITE, "post"))
    front.awning(CANVAS, (0.3, 6.5), 3.75, 0.7, 1.4)
    front.awning(CANVAS, (8.5, 14.7), 3.75, 0.7, 1.4)
    front.slab(trim, (0.0, 15.0), (low - 0.35, low), 0.3)
    flat = [(0.25, 1.15), *bays(5.5, 9.5, 2, 1.1), (13.85, 14.75)]
    front.grid(wall, (low, top), flat, rows, 0.2, bars=CROSS)
    for u in (1.7, 10.3):
        plan = [front.at(*q) for q in ((u, 0.0, 0.0), (u + 0.6, 0.0, 0.8), (u + 2.4, 0.0, 0.8), (u + 3.0, 0.0, 0.0))]
        bay_window(p, [(q.x, q.y) for q in plan], wall, (low + 0.1, top - 3.0), rows[:4], trim, CROSS)
        bay_railing(front, u, top - 3.0)
        front.slab(trim, (u + 0.6, u + 2.4), (top - 2.95, rows[4][1] + 0.2), 0.05)
        for c, d in ((u + 0.75, u + 1.45), (u + 1.55, u + 2.25)):            # the doors to the balcony on top of the bay
            front.pane((c, d), (top - 2.85, rows[4][1]), 0.11)
    for k in range(1, 5):
        front.box(trim, (5.2, 9.8), (rows[k][0] - 0.3, rows[k][0] - 0.16), 0.75)
        front.railing(BLACK, (5.25, 9.75), rows[k][0] - 0.16, 0.7, 0.85, posts=8, bars=2)
    for side in (right, left):
        side.wall(wall, 0.0, top)
    back.grid(wall, (0.0, top), bays(0.5, 14.5, 5, 1.1), [(1.3, 3.2), *rows], 0.18, bars=CROSS)
    back_door(back, 6.1)
    for side in (front, back):
        side.slab(trim, (0.0, 15.0), (top - 0.4, top + 0.05), 0.5, -0.2)
    street_roof(p, body, (15.0, 13.0), top, 4.2, wall)
    for side in (front, back):
        for u in (2.6, 7.5, 12.4):
            kit.dormer(side, trim, u, top + 0.1, (1.7, 2.3), 0.1, 1.7, ZINC, bars=CROSS, peak=0.7)
    return p


def street_roof(p, body, size, top, rise, wall):
    """A slate roof that is steep to the street and the yard and flat on top, between two party walls that stand up past it, each with a chimney."""
    wide, deep = size
    run = rise * 0.45
    for side in body.sides[::2]:
        side.face(TILE, [(0.0, top, 0.0), (wide, top, 0.0), (wide, top + rise, -run), (0.0, top + rise, -run)])
    Block(p, rect(wide, deep - 2 * run)).lid(ZINC, top + rise)
    for s in (-1, 1):
        ends = sorted((s * (wide / 2 - 0.3), s * (wide / 2 + 0.01)))
        half = deep / 2
        lib.skin(p, wall, [[(x, y, top + z) for y, z in ((-half, -0.1), (-half + 0.1, 0.5), (-half + run, rise + 0.3), (half - run, rise + 0.3), (half - 0.1, 0.5),
                                                         (half, -0.1))] for x in ends])
        chimney_stack(p, wall, (ends[0] - (0.3 if s > 0 else 0.0), -2.0, top + rise - 0.1), (ends[1] + (0.3 if s < 0 else 0.0), 2.6, top + rise + 1.9), 7)


def shutters(side, cols, rows):
    """An open pair of shutters beside every window."""
    for a, b in rows:
        for c, d in cols:
            for across in ((c - 0.52, c - 0.04), (d + 0.04, d + 0.52)):
                side.slab(SHUTTER, across, (a, b), 0.06)


@piece("ShutterHouse")
def shutter_house():
    """A plain plaster house of the 1830s: two shops, five floors of tall windows with grey shutters, a low roof with small dormers."""
    p, body = building("GB_ShutterHouse_01", rect(12.0, 12.0))
    wall, trim, low, top = "egg_white", STONE, 3.9, 17.8
    front, right, back, left = body.sides
    rows = [(4.7, 7.0), (7.9, 10.0), (10.9, 12.8), (13.6, 15.3), (16.0, 17.1)]
    shop_floor(front, NAVY, low, [(0.4, 2.8), (9.2, 11.6)], (3.9, 6.0, 8.1), 0.5, 2.8, 0.25, (WHITE, "post"))
    front.awning(GREEN, (0.3, 5.1), 3.4, 0.6, 1.2, stripes=WHITE)
    cols = bays(0.3, 11.7, 5, 0.95)
    for side in (front, back):
        side.grid(wall, (low if side is front else 0.0, top), cols, rows if side is front else [(1.0, 2.6), *rows], 0.18, bars=CROSS)
        shutters(side, cols, rows[:4])
        side.slab(trim, (0.0, 12.0), (top - 0.35, top + 0.05), 0.35, -0.2)
    front.slab(trim, (0.0, 12.0), (low - 0.1, low + 0.2), 0.2)
    for a, b in cols:
        front.railing(BLACK, (a - 0.05, b + 0.05), rows[0][0], 0.18, 0.8, posts=5, bars=2)
    for side in (right, left):
        side.wall(wall, 0.0, top)
    street_roof(p, body, (12.0, 12.0), top, 2.8, wall)
    back_door(back, 4.86)
    for side in (front, back):
        for u in bays(0.6, 11.4, 3, 0.0):
            kit.dormer(side, wall, u[0], top + 0.1, (1.1, 1.5), 0.15, 1.2, ZINC, bars=CROSS)
    return p


@piece("OchreBrickFlats")
def ochre_brick_flats():
    """City flats of the 1930s in ochre brick banded with white: three stacks of bay windows over shops, and two top floors that step back."""
    p, body = building("GB_OchreBrickFlats_01", rect(21.0, 13.0))
    wall, trim, storey, low, count = OCHRE, WHITE, 3.0, 4.0, 6
    front, right, back, left = body.sides
    roof = low + storey * count
    top = roof + 0.9
    rows = storeys(low, count, storey, 0.7, 1.7)
    shop_floor(front, trim, low, [(0.5, 4.4), (6.6, 9.0), (12.0, 14.4), (16.6, 20.5)], (5.5, 10.5, 15.5), 0.5, 3.0, 0.3, POST)
    flat = [(0.5, 1.5), *bays(5.3, 7.7, 1, 1.5), *bays(13.3, 15.7, 1, 1.5), (19.5, 20.5)]
    front.grid(wall, (low, top), flat, rows, 0.18, bars=CROSS)
    for u in (2.0, 8.9, 15.8):
        plan = [front.at(*q) for q in ((u, 0.0, 0.0), (u + 0.5, 0.0, 0.9), (u + 2.7, 0.0, 0.9), (u + 3.2, 0.0, 0.0))]
        bay_window(p, [(q.x, q.y) for q in plan], wall, (low + 0.3, roof + 0.3), rows, trim, CROSS)
    for side in (right, left):
        side.wall(wall, 0.0, top)
    back.grid(wall, (0.0, top), bays(0.6, 20.4, 7, 1.1), [(1.2, 3.0), *rows], 0.15, bars=CROSS)
    back_door(back, 9.09)
    body.parapet(wall, roof, 0.9, TAR, cap=trim)
    for k, (wide, deep) in enumerate(((19.4, 9.4), (15.0, 6.6))):
        z = roof + storey * k
        block = Block(p, rect(wide, deep, 0.0, 1.0))
        for j, side in enumerate(block.sides):
            n = 0 if j % 2 else round(side.wide / 3.0)
            if n:
                side.grid(wall, (z, z + storey + 0.5), bays(0.3, side.wide - 0.3, n, 1.4), [(z + 0.3, z + 2.4)], 0.15, bars=CROSS)
            else:
                side.wall(wall, z, z + storey + 0.5)
        block.parapet(wall, z + storey, 0.5, TAR, cap=trim)
    chimney_stack(p, wall, (-7.2, 1.0, roof + 2 * storey), (-6.5, 3.4, roof + 2 * storey + 2.2), 5)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "City")
