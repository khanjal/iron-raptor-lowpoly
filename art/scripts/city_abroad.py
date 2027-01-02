"""Buildings that make a city read as Tokyo, London or Paris, as shells.

Run:  blender --python art/scripts/city_abroad.py
Sizes and parts are in docs/assets/briefs/city-buildings.md; how a wall is made is in facade_kit.py. Each is the common kind of building of its city,
designed here: no landmark, no real shop, pub or company, and no writing on the signs.
"""

import sys
from math import pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import facade_kit as kit
from facade_kit import (AMBER, BLACK, CONCRETE, CREAM, DARK, GREEN, GREY, PANE, RED, ROOF, SLATE, STEEL, STONE, TAR, WARM, WHITE, WOOD, Block, bays,
                        brackets, building, rect, storeys)

PIECES, piece = lib.registry()
SASH = (WHITE, "rail")
CROSS = (WHITE, "cross")
POST = (WHITE, "post")
GOLD_TRIM = "gold"
TILE, LINEN, NAVY, STOCK, ZINC = "grey_suit", "linen", "navy", "tan_uniform", "fabric_blue"


# ===== Tokyo ======================================================================================================

def sign_marks(side, across, up, out, ink, lines):
    """Plain bars and a square on a sign: it reads as a sign from far off and says nothing."""
    (u0, u1), (v0, v1) = across, up
    edge = (u1 - u0) * 0.22
    side.quad(ink, (u0 + edge, u1 - edge), (v1 - edge - (u1 - u0 - 2 * edge), v1 - edge), out)
    room = (v1 - v0) - (u1 - u0) - edge
    for k in range(lines):
        v = v0 + edge + room * k / lines
        side.quad(ink, (u0 + edge, u1 - edge), (v, v + room / lines * 0.55), out)


def blade_signs(side, u, floors, paints, out=(0.15, 1.15)):
    """A column of lit box signs edge-on to the street, one for every floor."""
    for (low, high), (paint, ink) in zip(floors, paints):
        side.box(paint, (u - 0.13, u + 0.13), (low, high), out[1], out[0])
        for turn in (-1, 1):
            face = [side.at(u + turn * 0.14, 0.0, out[0]), side.at(u + turn * 0.14, 0.0, out[1])]
            cheek = kit.Side(side.p, *[(q.x, q.y) for q in (face if turn > 0 else face[::-1])][::-1])
            sign_marks(cheek, (0.0, out[1] - out[0]), (low, high), 0.02, ink, 3)
        for v in (low + 0.3, high - 0.3):
            side.box(DARK, (u - 0.04, u + 0.04), (v - 0.04, v + 0.04), out[0], 0.0)


@piece("PencilBuilding")
def pencil_building():
    """A pencil building: one narrow room to a floor for nine floors, a bar or a clinic in each, and a ladder of lit signs up the front."""
    p, body = building("GB_PencilBuilding_01", rect(5.6, 11.5, 0.0, 0.4))
    wall, storey, count = "office_grey", 3.2, 8
    front, right, back, left = body.sides
    top = 3.8 + storey * count + 0.8
    front.grid(DARK, (0.0, 3.8), [(0.3, 3.3), (3.8, 5.1)], [(0.05, 2.7)], 0.5, bars=(STEEL, "post"))
    front.box(WARM, (0.2, 3.5), (2.85, 3.5), 0.35)
    rows = storeys(3.8, count, storey, 0.85, 1.9)
    front.grid(wall, (3.8, top), [(0.5, 4.3)], rows, 0.18)
    for low, high in rows:
        for u in (1.77, 3.03):
            front.slab(STEEL, (u - 0.04, u + 0.04), (low, high), -0.08, -0.18, "lr")
    paints = ((RED, WHITE), (WHITE, RED), ("label_blue", WHITE), ("paint_yellow", BLACK), (WHITE, GREEN), ("glow_violet", WHITE), (RED, "paint_yellow"), (WHITE, NAVY))
    blade_signs(front, 4.95, [(low - 0.35, high + 0.35) for low, high in rows], paints)
    front.box(RED, (0.6, 1.5), (0.0, 1.5), 1.35, 1.1)                        # a board on the pavement
    sign_marks(front, (0.6, 1.5), (0.0, 1.5), 1.37, WHITE, 2)
    for side in (right, left):
        side.wall(wall, 0.0, top)
    back.grid(wall, (0.0, top), [(0.6, 1.8)], rows, 0.15)
    outside_stair(back, (2.3, 5.3), storey, 3.8, count)
    body.parapet(wall, top - 0.8, 0.8, TAR)
    kit.hut(p, wall, (-1.4, 1.0, top - 0.8), (1.4, 4.5, top + 2.0), DARK)
    kit.cooler(p, (0.0, -2.8), top - 0.8, (1.6, 2.4, 1.3))
    front.box(DARK, (0.3, 5.3), (top - 0.1, top + 0.1), 0.15, -0.1)
    front.box("label_blue", (0.5, 5.1), (top + 0.3, top + 2.9), 0.1, -0.15)  # a billboard on the roof
    for u in (0.9, 4.7):
        front.box(DARK, (u - 0.07, u + 0.07), (top - 0.8, top + 2.6), -0.15, -0.35)
    sign_marks(front, (0.9, 2.3), (top + 0.5, top + 2.7), 0.13, WHITE, 2)
    for k in range(3):
        front.quad(WHITE, (2.6, 4.7 - 0.5 * k), (top + 2.1 - 0.65 * k, top + 2.45 - 0.65 * k), 0.13)
    return p


def outside_stair(side, across, storey, base, count):
    """A steel emergency stair: a landing at every floor with a slanting flight between, and a closed rail."""
    u0, u1 = across
    for k in range(count + 1):
        z = base + storey * (k - 1) if k else 0.0
        if k:
            side.box(STEEL, across, (z - 0.12, z), 1.3)
            side.slab(DARK, (u0 + 1.0, u0 + 1.9), (z, z + 2.05), 0.04)       # the door out on to it
            side.slab(STEEL, across, (z, z + 1.05), 1.3, 1.25, "lrt")
            side.face(STEEL, [(u1, z, 1.25), (u0, z, 1.25), (u0, z + 1.05, 1.25), (u1, z + 1.05, 1.25)])
        high = base + storey * k
        if k < count:
            a, b = (u0 + 0.3, u1 - 0.3) if k % 2 else (u1 - 0.3, u0 + 0.3)
            side.beam(DARK, (a, z + 0.2, 0.65), (b, high, 0.65), 0.28, 4)
    for u in (u0 + 0.05, u1 - 0.05):
        side.beam(DARK, (u, 0.0, 1.2), (u, base + storey * (count - 1) + 1.0, 1.2), 0.08, 4)


@piece("TokyoArcade")
def tokyo_arcade():
    """A wide building of shops and restaurants by a station: big painted panels, a screen, glass stair hall, signs on the roof and down both edges."""
    p, body = building("GB_TokyoArcade_01", rect(14.0, 15.0, 0.0, 0.4))
    wall, storey, count = "porcelain", 3.9, 7
    front, right, back, left = body.sides
    top = 4.4 + storey * count + 0.7
    front.grid(DARK, (0.0, 4.4), bays(0.2, 13.8, 4, 3.0), [(0.05, 3.1)], 0.6)
    front.box(RED, (0.0, 14.0), (3.3, 4.3), 0.9)
    for k, ink in enumerate((WHITE, "paint_yellow", WHITE, "paint_yellow", WHITE)):
        front.quad(ink, (0.5 + 2.7 * k, 2.4 + 2.7 * k), (3.55, 4.05), 0.93)
    rows = storeys(4.4, count, storey, 0.9, 2.4)
    front.grid(wall, (4.4, top), [(1.5, 3.7), (4.1, 6.3)], rows, 0.2, span=(0.0, 7.0), fill=kit.only("", *[(i, j) for i in (0, 1) for j in (4, 5)]))
    front.grid(SLATE, (4.4, top), [(7.4, 8.9), (9.1, 10.6)], [(4.6 + storey * k, 4.1 + storey * (k + 1)) for k in range(count)], 0.25, span=(7.0, 11.0))
    front.wall(wall, 4.4, top, (11.0, 14.0))
    for k, (paint, ink) in enumerate((("label_blue", WHITE), ("paint_yellow", RED), (RED, WHITE), (GREEN, WHITE), ("pink", NAVY), ("food_orange", WHITE), (NAVY, AMBER))):
        z = 4.7 + storey * k
        front.box(paint, (11.3, 13.7), (z, z + 3.5), 0.22)
        sign_marks(front, (11.3, 13.7), (z, z + 3.5), 0.25, ink, 1)
    blade_signs(front, 0.5, [(low - 0.6, high + 0.6) for low, high in rows], ((WARM, RED), (RED, WHITE), (WHITE, "label_blue")) * 3, (0.15, 1.5))
    front.box(DARK, (1.3, 6.5), (20.4, 27.5), 0.45)                          # the big screen, over two floors without windows
    front.quad("glow_cyan", (1.55, 6.25), (20.65, 27.25), 0.48)
    front.quad("glow_violet", (1.55, 6.25), (20.65, 22.8), 0.51)
    front.quad(WARM, (2.9, 4.9), (23.8, 26.2), 0.51)
    for side in (right, left):
        side.grid(wall, (0.0, top), bays(8.0, 14.0, 2, 1.4) if side is right else bays(1.0, 7.0, 2, 1.4), rows, 0.15)
    back.grid(wall, (0.0, top), bays(0.5, 9.5, 3, 1.6), rows, 0.15, span=(0.0, 14.0))
    outside_stair(back, (10.3, 13.7), storey, 4.4, count)
    body.parapet(wall, top - 0.7, 0.7, TAR)
    for x, y in ((-3.5, 2.5), (1.0, 2.5)):
        kit.cooler(p, (x, y), top - 0.7, (2.4, 3.6, 1.6))
    lib.lathe(p, CREAM, [(top + 0.3, 1.3), (top + 2.6, 1.3), (top + 2.9, 0.7)], centre=(4.2, 4.2), n=10)      # a round water tank on legs
    for x, y in ((3.5, 3.5), (4.9, 3.5), (4.9, 4.9), (3.5, 4.9)):
        p.box(DARK, (x, y, top - 0.2), (0.15, 0.15, 1.1))
    return p


@piece("MansionFlats")
def mansion_flats():
    """An eleven-storey block of flats: tiled in tan, a long balcony at every floor with a wall between neighbours, an open stair at one end."""
    p, body = building("GB_MansionFlats_01", rect(19.0, 11.0, 0.0, 0.8))
    wall, storey, count = "egg_brown", 2.95, 11
    front, right, back, left = body.sides
    top = 0.3 + storey * count
    rows = storeys(0.3, count, storey, 0.15, 2.05)
    front.grid(LINEN, (0.0, top), bays(0.3, 18.7, 5, 2.9), rows, 0.15, bars=(STEEL, "post"))
    for k in range(1, count):
        front.balcony(wall, (0.0, 19.0), 0.3 + storey * k, 1.5, 1.1)
    for k in range(6):
        u = min(max(0.3 + 18.4 * k / 5, 0.1), 18.9)
        front.slab(LINEN, (u - 0.08, u + 0.08), (0.0 if k in (0, 5) else 3.3, top), 1.42, 0.0, "lr")
    front.box(LINEN, (0.0, 19.0), (top - 0.1, top + 0.15), 1.6)
    for side in (right, left):
        side.grid(wall, (0.0, top), [(5.0, 6.0)], rows, 0.12)
    back.grid(wall, (0.0, top), bays(0.5, 14.0, 4, 1.2), storeys(0.3, count, storey, 1.0, 1.1), 0.12)
    for k in range(1, count):                                                # the gallery to the front doors, along the back
        back.balcony(LINEN, (0.0, 14.5), 0.3 + storey * k, 1.4, 1.1)
    back.box(wall, (14.7, 18.0), (0.0, top + 2.6), 2.2)
    roof = top - 0.5
    body.parapet(wall, roof, 0.5, TAR)
    for k in range(3):
        lib.lathe(p, CREAM, [(roof + 0.6, 0.8), (roof + 2.2, 0.8), (roof + 2.4, 0.4)], centre=(-6.0 + 2.2 * k, 2.0), n=8)
    p.box(CONCRETE, (-3.8, 2.0, roof + 0.3), (6.6, 1.8, 0.6))
    return p


SHOP_STRIPES = ("pink", NAVY)                                                # no chain's colors


@piece("CornerKonbini")
def corner_konbini():
    """A small concrete block with a bright all-night shop on the ground floor under a striped lit sign, and flats with little balconies above."""
    p, body = building("GB_CornerKonbini_01", rect(11.0, 10.0, 0.0, 0.5))
    wall, storey, count = "siding_grey", 2.9, 3
    front, right, back, left = body.sides
    top = 3.9 + storey * count + 0.6
    for side, n in ((front, 4), (right, 3)):
        side.grid(WHITE, (0.0, 3.9), bays(0.15, side.wide - 0.15, n, side.wide / n - 0.25), [(0.15, 2.75)], 0.2,
                  fill=kit.only((WHITE,), (0, 0)) if side is front else None)      # blind behind the drinks machines
        side.box(WHITE, (0.0, side.wide), (2.9, 3.75), 0.35)
        for k, paint in enumerate(SHOP_STRIPES):
            side.quad(paint, (0.0, side.wide), (3.0 + 0.3 * k, 3.16 + 0.3 * k), 0.38)
    rows = storeys(3.9, count, storey, 0.15, 2.0)
    front.grid(wall, (3.9, top), bays(0.5, 10.5, 3, 2.2), rows, 0.15, bars=(STEEL, "post"))
    for k in range(count):
        for a, b in bays(0.5, 10.5, 3, 2.9):
            front.balcony(LINEN, (a, b), 3.95 + storey * k, 1.0, 1.0)
            front.box(WHITE, (b - 0.85, b - 0.15), (3.95 + storey * k, 4.5 + storey * k), 0.45, 0.08)
    right.grid(wall, (3.9, top), bays(0.5, 9.5, 2, 1.2), storeys(3.9, count, storey, 0.9, 1.2), 0.12)
    left.wall(wall, 0.0, top)
    back.grid(wall, (0.0, top), bays(0.5, 7.0, 2, 1.0), storeys(3.9, count, storey, 0.9, 1.2), 0.12)
    outside_stair(back, (7.4, 10.6), storey, 3.9, count)
    body.parapet(wall, top - 0.6, 0.6, TAR)
    front.box(DARK, (10.6, 10.8), (0.0, 7.0), 1.2, 1.0)                      # a lit sign on a pole at the corner
    front.box(WHITE, (9.9, 11.5), (5.4, 7.2), 1.3, 0.95)
    for k, paint in enumerate(SHOP_STRIPES):
        front.quad(paint, (9.9, 11.5), (5.75 + 0.6 * k, 6.1 + 0.6 * k), 1.33)
    for x in (-3.4, -2.0):                                                   # two drinks machines by the door
        p.box(RED if x < -3 else WHITE, (x - 1.5, -5.0, 0.93), (1.0, 0.7, 1.85))
        p.box("glow_cyan", (x - 1.5, -5.36, 1.3), (0.8, 0.04, 0.7))
    return p


@piece("WoodenShophouse")
def wooden_shophouse():
    """An old wooden shop of two storeys: dark boards, a lattice front, cloth over the door, and two roofs of grey tile with upturned ridge ends."""
    p, body = building("GB_WoodenShophouse_01", rect(7.2, 9.6, 0.0, 0.5))
    wall, frame = "fabric_brown", WOOD
    front, right, back, left = body.sides
    front.grid(frame, (0.0, 3.0), [(0.25, 2.3), (2.45, 4.7), (4.85, 6.95)], [(0.35, 2.3)], 0.15)
    for a, b in ((0.25, 2.3), (4.85, 6.95)):
        for k in range(12):
            u = a + (b - a) * (k + 0.5) / 12
            front.slab(frame, (u - 0.03, u + 0.03), (0.35, 2.3), 0.0, -0.1, "lr")
    for k in range(4):                                                       # the cloth in four strips over the doorway
        front.slab(NAVY, (2.5 + 0.55 * k, 3.0 + 0.55 * k), (1.55, 2.4), 0.12, 0.0, "lrtb")
        front.quad(WHITE, (2.65 + 0.55 * k, 2.85 + 0.55 * k), (1.8, 2.0), 0.14)
    front.grid(wall, (3.0, 5.9), [(0.6, 6.6)], [(3.9, 5.2)], 0.15)
    for k in range(25):
        u = 0.6 + 6.0 * k / 24
        front.slab(frame, (u - 0.03, u + 0.03), (3.9, 5.2), 0.05, -0.05, "lr")
    for v in (3.8, 5.2):
        front.slab(frame, (0.4, 6.8), (v, v + 0.12), 0.12)
    for side in (right, left):
        side.grid(wall, (0.0, 5.9), [(6.5, 7.6)], [(3.9, 5.0)], 0.1)
        for v in (2.9, 5.5):
            side.slab(frame, (0.0, side.wide), (v, v + 0.16), 0.05)
        for k in range(5):
            u = 0.08 + (side.wide - 0.16) * k / 4
            side.slab(frame, (u - 0.08, u + 0.08), (0.0, 5.9), 0.04, 0.0, "lr")
    back.grid(wall, (0.0, 5.9), bays(0.5, 6.7, 2, 1.2), [(0.9, 2.1), (3.9, 5.0)], 0.1)
    lib.skin(p, TILE, [[front.at(u, v, out) for out, v in ((1.25, 2.82), (1.25, 2.98), (0.0, 3.55), (0.0, 3.35))] for u in (-0.15, 7.35)])
    kit.gable_roof(p, TILE, (7.2, 9.6), 5.9, 2.2, 0.75, "x", 0.2, wall, (0.0, 0.5))
    lib.block(p, TAR, (-4.4, 0.3, 8.1), (4.4, 0.7, 8.45))
    for s in (-1, 1):
        p.box(TAR, (s * 4.3, 0.5, 8.5), (0.3, 0.55, 0.6))
    for k in range(13):                                                      # the rolls of the tiles
        x = -4.2 + 0.7 * k
        for s in (-1, 1):
            lib.rod(p, TAR, (x, 0.5 + s * 5.5, 5.79), (x, 0.5 + s * 0.3, 8.17), 0.07, n=3)
    front.box(RED, (6.95, 7.25), (2.0, 2.75), 0.65, 0.35)                    # a paper lantern
    front.box(BLACK, (6.98, 7.22), (2.75, 2.82), 0.62, 0.38)
    front.box(frame, (7.05, 7.15), (2.8, 2.9), 0.6)
    return p


@piece("TokyoOffice")
def tokyo_office():
    """A station-front office tower: level bands of glass between pale panels, a taller base, a dark corner core and a landing pad on the roof."""
    p, body = building("GB_TokyoOffice_01", rect(28.0, 22.0))
    wall, storey, count = LINEN, 4.0, 21
    low = 9.0
    for side, n in zip(body.sides, (7, 5, 7, 5)):
        side.grid(SLATE, (0.0, low), bays(1.0, side.wide - 1.0, n, side.wide / n - 1.0), [(0.2, 7.6)], 0.9)
        top = low + storey * count
        side.grid(wall, (low, top + 1.0), bays(0.6, side.wide - 0.6, n, side.wide / n - 0.3), storeys(low, count, storey, 1.1, 2.2), 0.3,
                  fill=kit.only("", *[(3, j) for j in range(count)]) if side is body.sides[0] else None)
    front = body.sides[0]
    front.slab(DARK, (11.6, 16.4), (low, top + 4.0), 0.5, 0.0, "lrtk")        # the lift shaft shows as a dark strip with lit landings
    for k in range(count):
        front.quad(PANE, (12.3, 15.7), (low + storey * k + 1.1, low + storey * k + 3.3), 0.56)
    body.parapet(wall, top, 1.0, TAR)
    plant = Block(p, rect(18.0, 13.0))
    for side in plant.sides:
        side.wall(SLATE, top, top + 5.0)
        for k in range(5):
            side.slab(STEEL, (0.4, side.wide - 0.4), (top + 0.6 + 0.85 * k, top + 0.9 + 0.85 * k), 0.15, 0.0, "t")
    plant.lid(CONCRETE, top + 5.0)
    lib.lathe(p, CONCRETE, [(top + 5.0, 5.0), (top + 5.6, 6.3), (top + 5.9, 6.3)], n=16)
    for x, y, w, d in ((-1.5, 0.0, 0.6, 5.0), (1.5, 0.0, 0.6, 5.0), (0.0, 0.0, 2.4, 0.6)):
        p.box(WHITE, (x, y, top + 5.93), (w, d, 0.06))
    for k in range(4):
        x, y = kit.turn([(6.0, 0.0)], (0.0, 0.0), k * pi / 2 + pi / 4)[0]
        p.box("glow_red", (x, y, top + 6.05), (0.3, 0.3, 0.3))
    return p


# ===== London =====================================================================================================

def chimney_stack(p, wall, lo, hi, pots):
    """A chimney on a party wall with a row of clay pots."""
    lib.block(p, wall, lo, hi)
    (x0, y0, _), (x1, y1, z) = lo, hi
    for k in range(pots):
        y = y0 + (y1 - y0) * (k + 0.5) / pots
        lib.lathe(p, "terracotta", [(z, 0.15), (z + 0.55, 0.11)], centre=((x0 + x1) / 2, y), n=6)


def railings(side, colour, across, out, n):
    """Iron area railings along the pavement: uprights and two level bars."""
    u0, u1 = across
    for v in (0.25, 1.0):
        side.beam(colour, (u0, v, out), (u1, v, out), 0.03, 4)
    for k in range(n):
        u = u0 + (u1 - u0) * k / (n - 1)
        side.beam(colour, (u, 0.0, out), (u, 1.15, out), 0.025)


def six_over_six(side, colour, cols, rows, out):
    """The thin upright bars of old sash windows, two to each pane, over the meeting rail that the grid draws."""
    for a, b in cols:
        for low, high in rows:
            for k in (1, 2):
                u = a + (b - a) * k / 3
                side.quad(colour, (u - 0.02, u + 0.02), (low, high), out)


def georgian_ground(i, j):
    """The ground floor of the Georgian house: a black door under a fanlight, and blind panels over the two windows."""
    if i == 2:
        return None if j else BLACK
    return ("enamel_white",) if j else None


@piece("GeorgianTerrace")
def georgian_terrace():
    """A London terrace house of about 1790: grey-yellow brick over a white ground floor, tall first-floor windows with an iron balcony, no cornice."""
    p, body = building("GB_GeorgianTerrace_01", rect(6.4, 11.0, 0.0, 0.4))
    wall, trim = STOCK, "enamel_white"
    front, right, back, left = body.sides
    cols = bays(0.25, 6.15, 3, 1.05)
    top = 13.4
    front.grid(trim, (0.0, 3.9), cols, [(0.35, 2.55), (2.7, 3.3)], 0.2, fill=georgian_ground, bars=SASH)
    for k in range(4):                                                       # the joints of the stone-ruled plaster
        front.slab(wall, (0.0, 0.25), (0.6 + 0.75 * k, 0.63 + 0.75 * k), 0.01, 0.0, "")
    front.slab(trim, (0.0, 6.4), (3.75, 4.0), 0.12)
    rows = [(4.15, 6.85), (7.9, 9.8), (10.8, 12.05)]
    front.grid(wall, (3.9, top), cols, rows, 0.14, bars=SASH)
    six_over_six(front, WHITE, cols, rows, -0.05)
    for low, high in rows:
        front.heads("rust", cols, high, high + 0.3, 0.02, 0.1, "")
        front.heads(trim, cols, low - 0.1, low, 0.1, 0.08)
    front.box(trim, (0.1, 6.3), (3.98, 4.08), 0.8)
    front.railing(BLACK, (0.15, 6.25), 4.08, 0.75, 0.85, posts=14, bars=2)
    front.frames(trim, [cols[2]], (0.3, 3.3), 0.18, 0.14)
    front.slab(GREY, (cols[2][0] - 0.3, cols[2][1] + 0.3), (0.0, 0.35), 1.3, 0.0, "lrt")
    front.slab(GREY, (cols[2][0] - 0.3, cols[2][1] + 0.3), (0.0, 0.17), 1.65, 1.3, "lrt")
    railings(front, BLACK, (0.05, cols[2][0] - 0.35), 1.6, 13)
    back.grid(wall, (0.0, top), cols, [(1.0, 2.7), (4.5, 6.4), (7.9, 9.6), (10.8, 12.0)], 0.12, bars=SASH)
    for side in (right, left):
        side.wall(wall, 0.0, top)
    body.parapet(wall, 12.7, 0.7, cap=trim)
    lib.skin(p, TAR, [[(x, y, z) for y, z in ((-4.5, 12.7), (0.4, 14.9), (5.3, 12.7))] for x in (-2.9, 2.9)])
    chimney_stack(p, wall, (2.45, -2.6, 12.7), (3.2, 0.6, 16.2), 5)
    return p


@piece("StuccoTerrace")
def stucco_terrace():
    """A grand white plaster terrace house of the 1850s: a porch on two columns, a balcony all along over it, framed windows and a deep cornice."""
    p, body = building("GB_StuccoTerrace_01", rect(7.4, 13.0, 0.0, 0.8))
    wall, trim = "label_white", "enamel_white"
    front, right, back, left = body.sides
    top = 17.6
    cols = bays(0.3, 7.1, 3, 1.15)
    rows = [(4.75, 7.5), (8.9, 11.1), (12.1, 13.8), (15.3, 16.6)]
    front.grid(wall, (0.0, 4.4), cols, [(0.55, 3.3)], 0.22, fill=lambda i, j: BLACK if i == 2 else None, bars=SASH)
    front.grid(wall, (4.4, top), cols, rows, 0.2, bars=SASH)
    for low, high in rows[:3]:
        front.frames(trim, cols, (low, high), 0.16, 0.09)
    front.heads(trim, cols, 7.75, 8.0, 0.35, 0.25)
    front.heads(trim, cols, 11.35, 11.55, 0.25, 0.2)
    for a, b in cols:
        front.gable(trim, (a - 0.25, b + 0.25), 8.0, 0.4, 0.33, 0.0)
    for k in range(5):
        front.slab(trim, (0.0, 0.5), (0.2 + 0.8 * k, 0.9 + 0.8 * k), 0.06)
        front.slab(trim, (2.15, 2.6), (0.2 + 0.8 * k, 0.9 + 0.8 * k), 0.06)
    porch = (4.6, 7.2)
    front.slab(GREY, porch, (0.0, 0.5), 2.2, 0.0, "lrt")
    for k in range(2):
        front.slab(GREY, porch, (0.0, 0.34 - 0.17 * k), 2.5 + 0.3 * k, 2.2, "lrt")
    for u in (porch[0] + 0.3, porch[1] - 0.3):
        front.column(trim, u, (0.5, 3.75), 0.24, 1.85, 10)
    front.box(trim, porch, (3.75, 4.35), 2.2)
    front.box(trim, (-0.0, 7.4), (4.3, 4.5), 1.0)
    front.railing(BLACK, (0.1, 7.3), 4.5, 0.9, 0.85, posts=16, bars=2)
    front.slab(trim, (0.0, 7.4), (14.15, 14.5), 0.25)
    brackets(front, trim, 14, 14.2, 0.35, 0.6, 0.2)
    front.slab(trim, (0.0, 7.4), (14.5, 14.9), 0.85)
    front.slab(trim, (0.0, 7.4), (17.3, 17.65), 0.2, -0.3)
    railings(front, BLACK, (0.05, 4.5), 1.9, 16)
    back.grid("tan_uniform", (0.0, top), cols, [(1.0, 3.2), *rows], 0.12, bars=SASH)
    for side in (right, left):
        side.wall(wall, 0.0, top)
    body.parapet(wall, 17.0, 0.6, cap=trim)
    chimney_stack(p, wall, (2.9, -2.0, 17.0), (3.7, 2.2, 19.6), 6)
    return p


@piece("VictorianTerrace")
def victorian_terrace():
    """A small London terrace house of the 1880s: two storeys and a slate roof, a stone-trimmed bay by the door, patterned brick and a low front wall."""
    p, body = building("GB_VictorianTerrace_01", rect(5.4, 9.0, 0.0, 0.8))
    wall, trim = "brick", LINEN
    front, right, back, left = body.sides
    y, top = front.a.y, 6.1
    door = [(3.9, 4.95)]
    front.grid(wall, (0.0, top), door, [(0.25, 2.3), (2.4, 2.8)], 0.3, fill=lambda i, j: GREEN if j == 0 else None)
    front.frames(trim, door, (0.25, 2.8), 0.2, 0.1)
    bay = Block(p, [(-2.55, y), (-1.9, y - 0.8), (-0.2, y - 0.8), (0.45, y)])
    for side in bay.sides[:3]:
        side.grid(wall, (0.0, 3.1), [(0.18, side.wide - 0.18)], [(0.85, 2.65)], 0.12, bars=SASH)
        side.slab(trim, (0.0, side.wide), (0.68, 0.85), 0.1)
        side.slab(trim, (0.0, side.wide), (2.65, 2.95), 0.08)
    roof = Block(p, [(-2.52, y + 0.9), (-2.52, y), (-1.9, y - 0.8), (-0.2, y - 0.8), (0.45, y), (0.45, y + 0.9)])      # runs back into the house
    roof.ring(TAR, [(0.0, 2.95), (0.15, 3.05), (0.15, 3.15), (-0.65, 3.75)])
    roof.lid(TAR, 3.75, -0.65)
    upper = [(0.55, 1.45), (1.65, 2.55), (4.0, 4.85)]
    for a, b in upper:
        front.slab(trim, (a - 0.13, b + 0.13), (3.9, 5.75), 0.05)
        front.pane((a, b), (4.05, 5.5), 0.1, SASH)
    for v in (3.35, 5.9):                                                    # bands of pale brick
        front.slab(CREAM, (0.0, 5.4), (v, v + 0.12), 0.03)
    back.grid(wall, (0.0, top), [(0.6, 1.7), (3.4, 4.5)], [(0.9, 2.3), (3.8, 5.2)], 0.12, bars=SASH)
    for side in (right, left):
        side.wall(wall, 0.0, top)
    kit.gable_roof(p, TAR, (5.4, 9.0), top, 2.9, 0.25, "x", 0.15, wall, (0.0, 0.8), -0.06)
    for x in (-2.57, 2.57):                                                  # party walls up through the slates
        lib.skin(p, wall, [[(x + dx, 0.8 + a, z) for a, z in ((-4.6, 6.0), (-4.6, 6.35), (0.0, 9.4), (4.6, 6.35), (4.6, 6.0))] for dx in (-0.12, 0.12)])
    chimney_stack(p, wall, (1.95, 0.2, 8.0), (2.7, 1.5, 10.6), 4)
    front.box(wall, (0.0, 3.6), (0.0, 0.8), 2.3, 2.1)                        # the front garden wall, its coping and gate posts
    front.box(trim, (-0.0, 3.65), (0.8, 0.9), 2.35, 2.05)
    for u in (3.7, 5.2):
        front.box(trim, (u - 0.15, u + 0.15), (0.0, 1.15), 2.35, 2.05)
    front.slab(GREY, (3.7, 5.15), (0.0, 0.25), 0.8, 0.0, "lrt")
    return p


def pub_front(side, colours, cols, ground, rows):
    """One street front of the pub: glazed pillars between the openings, a long sign board, and brick with framed windows above."""
    wall, tile, trim = colours
    opening, fill = ground
    wide = side.wide
    side.grid(tile, (0.0, 3.3), cols, [opening], 0.2, bars=(GOLD_TRIM, "cross"), fill=fill)
    for a, b in zip([0.0] + [c[1] + 0.1 for c in cols], [c[0] - 0.1 for c in cols] + [wide]):
        side.slab(tile, (a, b), (0.0, 3.2), 0.16)
        side.slab(GOLD_TRIM, (a - 0.02, b + 0.02), (2.95, 3.1), 0.2)
    side.slab(tile, (0.0, wide), (3.3, 3.95), 0.25)
    side.slab(GOLD_TRIM, (0.3, wide - 0.3), (3.5, 3.75), 0.28, 0.25, "")
    side.slab(trim, (0.0, wide), (3.95, 4.15), 0.4)
    upper = bays(0.25, wide - 0.25, len(cols), 1.1)
    side.grid(wall, (3.3, 10.4), upper, rows, 0.16, bars=SASH)
    for row in rows:
        side.frames(trim, upper, row, 0.16, 0.07)
        side.heads(trim, upper, row[0] - 0.12, row[0], 0.14, 0.2)
    side.slab(trim, (0.0, wide), (9.85, 10.2), 0.3)


@piece("CornerPub")
def corner_pub():
    """A London corner pub: a glossy green ground floor with pillars and lamps, brick above with stone round the windows, a turret cap and a hanging sign."""
    p = lib.Prop("GB_CornerPub_01")
    wall, tile, trim = "fabric_red", "book_green", LINEN
    body = Block(p, [(-5.5, -5.5), (3.6, -5.5), (5.5, -3.6), (5.5, 5.5), (-5.5, 5.5)])
    front, corner, right, back, left = body.sides
    top = 10.4
    rows = [(4.7, 6.7), (7.8, 9.4)]
    for side in (front, right):
        cols = bays(0.25, side.wide - 0.25, 4, side.wide / 4 - 0.75)
        pub_front(side, (wall, tile, trim), cols, ((0.95, 2.95), None), rows)
        for across in cols:
            side.slab(GOLD_TRIM, across, (0.2, 0.75), 0.03)
        lamps(side, cols[1])
    cols = bays(0.25, corner.wide - 0.25, 1, corner.wide - 0.75)
    pub_front(corner, (wall, tile, trim), cols, ((0.1, 2.95), kit.only(WOOD, (0, 0))), rows)
    lamps(corner, cols[0])
    left.wall(wall, 0.0, top)
    back.grid(wall, (0.0, top), bays(0.5, 10.5, 3, 1.1), [(1.0, 2.6), *rows], 0.14, bars=SASH)
    body.parapet(wall, 9.9, 0.5, cap=trim)
    turret = Block(p, lib.circle(8, 1.5, 3.7, -3.7, pi / 8))
    for side in turret.sides:
        side.grid(trim, (9.9, 12.4), [(0.2, side.wide - 0.2)], [(10.7, 12.0)], 0.1)
    turret.ring(ZINC, [(0.0, 12.2), (0.25, 12.35), (0.1, 12.6), (-0.35, 13.7), (-1.2, 14.9)])
    turret.lid(ZINC, 14.9, -1.2)
    lib.lathe(p, "gold", [(14.85, 0.08), (15.3, 0.12), (16.1, 0.02)], centre=(3.7, -3.7), n=6)
    front.beam(BLACK, (0.35, 6.9, 0.0), (0.35, 6.9, 1.5), 0.04, 4)             # the hanging sign: a plain gold sun on brown
    front.box(WOOD, (0.28, 0.42), (5.3, 6.9), 1.4, 0.4)
    for s in (-1, 1):
        lib.skin(p, "gold", [[front.at(0.35 + s * out, 6.0 + 0.36 * v, 0.9 + 0.36 * u) for u, v in lib.circle(10, 1.0)] for out in (0.06, 0.1)])
    for k, u in enumerate((1.4, 3.6, 5.8, 7.9)):                             # baskets of flowers
        front.beam(BLACK, (u, 4.45, 0.0), (u, 4.45, 0.55), 0.03)
        mid = front.at(u, 0.0, 0.5)
        lib.lathe(p, "plant_green", [(3.95, 0.12), (4.15, 0.36), (4.35, 0.3)], centre=(mid.x, mid.y), n=6)
        lib.lathe(p, "berry_red" if k % 2 else "pink", [(4.33, 0.26), (4.5, 0.12)], centre=(mid.x, mid.y), n=6)
    chimney_stack(p, wall, (-5.3, 0.0, 9.9), (-4.5, 2.4, 12.6), 5)
    return p


def lamps(side, across):
    """Lanterns on brackets either side of an opening."""
    for u in (across[0] - 0.2, across[1] + 0.2):
        side.box(BLACK, (u - 0.03, u + 0.03), (4.3, 4.36), 0.55)
        side.box(WARM, (u - 0.12, u + 0.12), (4.03, 4.3), 0.62, 0.38)


def gabled_bay(p, colours, c, y, rows):
    """A bay of the mansion block from the ground to the eaves, and the gable over it with a stone edge and a window. c, y = its middle on the wall."""
    wall, trim = colours
    top = 18.3
    bay = Block(p, [(c - 2.7, y), (c - 1.8, y - 1.1), (c + 1.8, y - 1.1), (c + 2.7, y)])
    for side, n, wide in zip(bay.sides, (1, 2, 1), (0.9, 1.25, 0.9)):
        side.grid(wall, (0.0, top), bays(0.1, side.wide - 0.1, n, wide), rows, 0.14, bars=SASH)
        for low, high in rows:
            side.slab(trim, (0.0, side.wide), (high, high + 0.25), 0.06)
            side.slab(trim, (0.0, side.wide), (low - 0.2, low), 0.08)
    bay.lid(ROOF, top)
    face = bay.sides[1]
    face.gable(wall, (-0.3, face.wide + 0.3), top, 3.9, 0.0, -2.4)
    face.quad(PANE, (1.2, 2.4), (18.8, 20.4), 0.06)
    face.frames(trim, [(1.2, 2.4)], (18.8, 20.4), 0.15, 0.1)
    for u in (-0.35, face.wide + 0.35):
        face.beam(trim, (u, top + 0.05, -0.05), (1.8, top + 4.0, -0.05), 0.16, 4)
    face.box(trim, (1.55, 2.05), (top + 3.7, top + 4.7), 0.15, -0.3)


@piece("LondonMansionBlock")
def london_mansion_block():
    """A block of flats of about 1900 in red brick banded with stone: bays up the front, shaped gables with windows over them, iron balconies."""
    p, body = building("GB_LondonMansionBlock_01", rect(20.0, 14.0, 0.0, 0.6))
    wall, trim = "flannel", LINEN
    front, right, back, left = body.sides
    top, storey = 18.3, 3.3
    rows = [(1.0, 3.0)] + storeys(3.9, 4, storey, 0.8, 1.9)
    flat = [(0.5, 1.5), (8.35, 9.15), (10.85, 11.65), (18.5, 19.5)]
    front.grid(wall, (0.0, top), flat, rows, 0.18, bars=SASH, fill=kit.only("", (1, 0), (2, 0)))
    for c in (-5.0, 5.0):
        gabled_bay(p, (wall, trim), c, front.a.y, rows)
    for low, high in rows:
        front.slab(trim, (0.0, 20.0), (high, high + 0.25), 0.05)
    front.slab(trim, (8.3, 11.7), (0.0, 3.6), 0.3)                           # the doorway and the iron balconies over it
    front.slab(WOOD, (9.2, 10.8), (0.0, 2.6), 0.36, 0.3)
    for a, b in ((9.3, 9.95), (10.05, 10.7)):
        front.quad(PANE, (a, b), (1.1, 2.45), 0.42)
    front.gable(trim, (8.2, 11.8), 3.6, 0.8, 0.5, 0.0)
    for k in range(1, 4):
        front.box(trim, (8.1, 11.9), (3.9 + storey * k - 0.12, 3.9 + storey * k), 0.9)
        front.railing(BLACK, (8.15, 11.85), 3.9 + storey * k, 0.85, 0.9, posts=8, bars=2)
    for side in (right, left):
        side.grid(wall, (0.0, top), bays(0.6, 13.4, 3, 1.1), rows, 0.15, bars=SASH)
        side.slab(trim, (0.0, side.wide), (17.6, 17.95), 0.2)
    back.grid(wall, (0.0, top), bays(0.6, 19.4, 6, 1.1), rows, 0.15, bars=SASH)
    front.slab(trim, (0.0, 20.0), (17.6, 17.95), 0.3)
    body.ring(TAR, [(0.2, top - 0.05), (0.2, top + 0.15), (-2.6, top + 3.0)])
    body.lid(TAR, top + 3.0, -2.6)
    for x in (-9.3, 0.0, 9.3):
        chimney_stack(p, wall, (x - 0.5, 0.4, top), (x + 0.5, 3.4, top + 5.0), 5)
    return p


@piece("LondonGlassTower")
def london_glass_tower():
    """A City office tower of today: a glass block whose front leans back as it climbs, a steel brace in big crosses on its sides, a plant room on top."""
    p = lib.Prop("GB_LondonGlassTower_01")
    steel, band, storey, count = WHITE, "siding_blue", 4.0, 32
    low, wide = 8.0, 30.0
    y0, lean, back = -13.0, 13.0, 13.0
    top = low + storey * count
    lobby = Block(p, rect(28.0, 23.0))
    for side, n in zip(lobby.sides, (6, 5, 6, 5)):
        side.grid(SLATE, (0.0, low), bays(0.3, side.wide - 0.3, n, side.wide / n - 0.6), [(0.2, 7.0)], 0.3)
    base = Block(p, [(-wide / 2, y0), (wide / 2, y0), (wide / 2, back), (-wide / 2, back)])
    base.lid(WHITE, low, up=False)
    front, right, rear, left = base.sides
    for k in range(count):
        z, z1 = low + storey * k, low + storey * (k + 1)
        a, b, c = (-lean * (q - low) / (top - low) for q in (z, z + 0.8, z1))
        front.face(band, [(0.0, z, a), (wide, z, a), (wide, z + 0.8, b), (0.0, z + 0.8, b)])
        rear.quad(band, (0.0, wide), (z, z + 0.8))
        rear.quad(band, (0.0, wide), (z + 0.8, z1), -0.04)                  # shows as a thin line between the panes
        for i in range(6):
            u, v = wide * i / 6, wide * (i + 1) / 6
            front.face(PANE, [(u + 0.03, z + 0.8, b), (v - 0.03, z + 0.8, b), (v - 0.03, z1, c), (u + 0.03, z1, c)])
            rear.pane((u + 0.03, v - 0.03), (z + 0.8, z1))
        for side, sign in ((right, 1), (left, -1)):
            slant(side, band, sign, (z, z + 0.8), (-a, -b), 1)
            slant(side, band, sign, (z + 0.8, z1), (-b, -c), 1, -0.04)
            slant(side, PANE, sign, (z + 0.8, z1), (-b, -c), 4, gap=0.03)
    for i in range(7):
        u = min(max(wide * i / 6, 0.2), wide - 0.2)
        front.beam(steel, (u, low, 0.1), (u, top + 1.0, -lean + 0.1), 0.2, 4)
    for side, sign in ((right, 1), (left, -1)):
        braces(side, steel, sign, (low, top), lean)
    roof = Block(p, [(-wide / 2, y0 + lean), (wide / 2, y0 + lean), (wide / 2, back), (-wide / 2, back)])
    roof.lid(TAR, top)
    roof.ring(steel, [(0.0, top), (0.15, top), (0.15, top + 1.2), (-0.3, top + 1.2), (-0.3, top)])
    core = Block(p, rect(12.0, 7.0, 0.0, 8.0))
    for side in core.sides:
        side.wall(SLATE, top, top + 6.0)
    core.parapet(SLATE, top + 5.4, 0.6, TAR)
    return p


def slant(side, colour, sign, up, cuts, n, out=0.0, gap=0.0):
    """A level strip of a side wall whose front edge leans back by cuts[0] at its foot and cuts[1] at its head, in n pieces `gap` in from their edges."""
    deep = side.wide
    for i in range(n):
        ends = []
        for v, cut in zip(up, cuts):
            span = [cut + (deep - cut) * q / n + d for q, d in ((i, gap), (i + 1, -gap))]
            ends.append([(u if sign > 0 else deep - u, v) for u in span][::sign])
        (a, b), (c, d) = ends
        side.face(colour, [(*a, out), (*b, out), (*d, out), (*c, out)])


def braces(side, colour, sign, up, lean):
    """Steel crosses over the whole side wall, each eight storeys tall, and the edge that leans."""
    low, top = up
    deep = side.wide

    def spot(share, v):
        cut = lean * (v - low) / (top - low)
        u = cut + (deep - cut) * share
        return (u if sign > 0 else deep - u, v, 0.15)
    for k in range(4):
        a, b = low + (top - low) * k / 4, low + (top - low) * (k + 1) / 4
        for one, two in ((spot(0.0, a), spot(1.0, b)), (spot(1.0, a), spot(0.0, b)), (spot(0.0, b), spot(1.0, b))):
            side.beam(colour, one, two, 0.3, 4)
    for share in (0.0, 1.0):
        side.beam(colour, spot(share, low), spot(share, top), 0.3, 4)


# ===== Paris ======================================================================================================

def mansard(block, z, colours, rise=(3.0, 1.1), run=(1.3, 2.6)):
    """A Paris roof in two slopes: a steep zinc or slate face, a roll, and a shallow cap."""
    steep, cap = colours
    block.ring(steep, [(-0.15, z), (-run[0], z + rise[0])])
    block.ring(cap, [(-run[0] - 0.02, z + rise[0] - 0.05), (-run[0] + 0.12, z + rise[0] - 0.05), (-run[0] + 0.12, z + rise[0] + 0.15), (-run[0] - run[1], z + rise[0] + rise[1])])
    block.lid(cap, z + rise[0] + rise[1], -run[0] - run[1])


def paris_front(side, wall, trim, levels, n, ground):
    """One street front of a Haussmann block: shops and an entresol, three storeys of tall windows, long balconies on the 2nd and 5th floors."""
    low, rows, top = levels
    cols = bays(0.4, side.wide - 0.4, n, 1.2)
    shops, shop_rows, fill = ground
    side.grid(trim, (0.0, low), shops, shop_rows, 0.25, fill=fill, bars=(DARK, "post"))
    side.grid(wall, (low, top), cols, rows, 0.24, bars=CROSS)
    for k, (a, b) in enumerate(rows):
        side.frames(trim, cols, (a, b), 0.14, 0.07)
        if k in (1, 2):                                                      # little iron guards where there is no long balcony
            for u0, u1 in cols:
                for v in (0.45, 0.9):
                    side.slab(BLACK, (u0, u1), (a + v, a + v + 0.05), 0.1, 0.05, "")
    side.heads(trim, cols, rows[0][1] + 0.2, rows[0][1] + 0.45, 0.3, 0.25)
    for z in (rows[0][0] - 0.1, rows[3][0] - 0.1):                           # the long balconies
        side.slab(trim, (0.1, side.wide - 0.1), (z - 0.22, z), 0.85, 0.0)
        side.railing(BLACK, (0.15, side.wide - 0.15), z, 0.78, 0.95, posts=round(side.wide * 0.8), bars=2)
        brackets(side, trim, n + 1, z - 0.6, 0.4, 0.6, 0.22)


PARIS_ROWS = [(6.1, 8.9), (9.9, 12.4), (13.1, 15.5), (16.3, 18.6)]


@piece("HaussmannBlock")
def haussmann_block():
    """A Paris apartment block of the 1860s: cream stone, shops below, long iron balconies on the second and fifth floors, a zinc roof with dormers."""
    p, body = building("GB_HaussmannBlock_01", rect(16.0, 13.0, 0.0, 0.4))
    wall, trim = STONE, LINEN
    front, right, back, left = body.sides
    top = 19.3
    shops = [(0.5, 3.4), (4.0, 6.6), (7.2, 8.8), (9.4, 12.0), (12.6, 15.5)]
    paris_front(front, wall, trim, (5.3, PARIS_ROWS, top), 6, (shops, [(0.3, 2.9), (3.6, 4.9)], lambda i, j: GREEN if i == 2 and j == 0 else None))
    for k, paint in ((0, "book_red"), (1, NAVY), (3, GREEN), (4, "book_red")):
        a, b = shops[k]
        front.awning(paint, (a, b), 3.35, 0.6, 1.2)
    front.slab(trim, (0.0, 16.0), (5.2, 5.5), 0.3)
    for side in (right, left):
        side.wall(wall, 0.0, top)
    back.grid(wall, (0.0, top), bays(0.5, 15.5, 5, 1.2), [(1.2, 3.0), *PARIS_ROWS], 0.18, bars=CROSS)
    for side in (front, back):
        side.slab(trim, (0.0, 16.0), (top - 0.5, top - 0.2), 0.3)
        side.slab(trim, (0.0, 16.0), (top - 0.2, top + 0.05), 0.6, -0.2)
    brackets(front, trim, 24, top - 0.45, 0.25, 0.5, 0.2)
    mansard(body, top, (TILE, ZINC))
    for side in (front, back):
        for u in bays(0.4, 15.6, 6, 0.0):
            kit.dormer(side, WHITE, u[0], top + 0.1, (1.4, 2.1), 0.1, 1.5, ZINC, bars=CROSS)
    for x in (-7.87, 7.87):                                                  # the party walls stand up past the roof, so neighbours can join on
        lib.skin(p, wall, [[(x + dx, 0.4 + a, top + z) for a, z in ((-6.45, -0.2), (-5.0, 3.5), (-2.4, 4.7), (2.4, 4.7), (5.0, 3.5), (6.45, -0.2))] for dx in (-0.12, 0.12)])
    for x in (-7.6, 7.6):
        chimney_stack(p, wall, (x - 0.35, -2.5, top), (x + 0.35, 3.5, top + 5.8), 8)
    return p


@piece("HaussmannCorner")
def haussmann_corner():
    """The corner of a boulevard: the same stone front turned round a cut corner, a café under it and a slate dome over it."""
    p = lib.Prop("GB_HaussmannCorner_01")
    wall, trim = STONE, LINEN
    body = Block(p, [(-9.0, -9.0), (5.0, -9.0), (9.0, -5.0), (9.0, 9.0), (-9.0, 9.0)])
    front, corner, right, back, left = body.sides
    top = 19.3
    ground = [(0.3, 3.1), (3.7, 4.9)]
    for side, n in ((front, 5), (corner, 2), (right, 5)):
        shops = bays(0.3, side.wide - 0.3, n if side is not corner else 2, 2.0)
        paris_front(side, wall, trim, (5.3, PARIS_ROWS, top), n, (shops, ground, None))
        side.slab(trim, (0.0, side.wide), (5.2, 5.5), 0.3)
        side.slab(trim, (0.0, side.wide), (top - 0.5, top - 0.2), 0.3)
        side.slab(trim, (0.0, side.wide), (top - 0.2, top + 0.05), 0.6, -0.2)
        side.awning("fabric_red", (0.2, side.wide - 0.2), 3.55, 0.7, 1.5)
    left.wall(wall, 0.0, top)
    back.grid(wall, (0.0, top), bays(0.5, 17.5, 5, 1.2), [(1.2, 3.0), *PARIS_ROWS], 0.18, bars=CROSS)
    body.ring(trim, [(0.0, top), (-0.3, top)])
    mansard(body, top, (TILE, ZINC))
    for side, n in ((front, 5), (right, 5)):
        for u in bays(0.4, side.wide - 1.2, n, 0.0) if side is front else bays(1.2, side.wide - 0.4, n, 0.0):
            kit.dormer(side, WHITE, u[0], top + 0.1, (1.3, 2.1), 0.1, 1.5, ZINC, bars=CROSS)
    dome = Block(p, lib.circle(12, 2.9, 5.4, -5.4, pi / 12))
    for side in dome.sides:
        if side.n.x - side.n.y < 0.5:                                        # turned towards the roof: no window
            side.wall(trim, top - 0.1, top + 3.0)
            continue
        side.grid(trim, (top - 0.1, top + 3.0), [(0.3, side.wide - 0.3)], [(top + 0.5, top + 2.5)], 0.12, bars=(WHITE, "rail"))
    dome.ring(trim, [(0.0, top + 2.8), (0.3, top + 2.95), (0.3, top + 3.2), (0.0, top + 3.2)])
    dome.ring(TILE, [(0.1, top + 3.2), (0.0, top + 4.4), (-0.7, top + 5.8), (-1.7, top + 6.8), (-2.3, top + 7.1)])
    dome.ring(ZINC, [(-2.1, top + 7.0), (-2.1, top + 7.9), (-2.0, top + 7.9), (-2.75, top + 8.6)])
    dome.lid(ZINC, top + 8.6, -2.75)
    lib.lathe(p, ZINC, [(top + 8.5, 0.08), (top + 10.4, 0.02)], centre=(5.4, -5.4), n=5)
    for x0, y0, x1, y1 in ((-8.9, -2.5, -8.2, 3.5), (4.6, 8.2, 5.3, 8.9)):
        chimney_stack(p, wall, (x0, y0, top), (x1, y1, top + 5.8), 8 if y1 - y0 > 2 else 1)
    cafe_tables(p)
    return p


def cafe_tables(p):
    """Round tables and chairs along the front of the café, under the awning."""
    for k in range(3):
        x = -6.9 + 4.1 * k
        lib.lathe(p, DARK, [(0.0, 0.2), (0.04, 0.04), (0.7, 0.04)], centre=(x, -9.95), n=5)
        lib.lathe(p, LINEN, [(0.7, 0.32), (0.74, 0.32)], centre=(x, -9.95), n=8)
        for s in (-1, 1):
            p.box("crust", (x + s * 0.6, -9.95, 0.44), (0.4, 0.4, 0.05))
            p.box("crust", (x + s * 0.79, -9.95, 0.72), (0.04, 0.4, 0.5))
            for dx in (-0.16, 0.16):
                p.box("crust", (x + s * 0.6 + dx, -9.95, 0.21), (0.04, 0.36, 0.42))


@piece("OldParisHouse")
def old_paris_house():
    """A narrow plaster house of the 1700s: a front that is not quite flat, shutters, a wooden café front, a tiled roof with one dormer, tall chimneys."""
    p, body = building("GB_OldParisHouse_01", rect(6.2, 10.0, 0.0, 0.4))
    wall, trim, shutter = "egg_white", WHITE, "siding_blue"
    front, right, back, left = body.sides
    top = 15.1
    front.grid("rust_dark", (0.0, 3.2), [(0.3, 2.5), (2.7, 3.7), (3.9, 5.9)], [(0.5, 2.4)], 0.15, bars=("rust_dark", "cross"), fill=lambda i, j: "rust_dark" if i == 1 else None)
    front.slab("rust_dark", (0.0, 6.2), (2.55, 3.05), 0.14)
    for k in range(4):
        front.slab("gold", (1.3 + 1.0 * k, 1.9 + 1.0 * k), (2.72, 2.88), 0.16, 0.14, "")
    front.slab("rust_dark", (0.0, 6.2), (3.05, 3.2), 0.35)
    cols = [(0.95, 1.95), (4.25, 5.25)]
    rows = [(4.0, 6.1), (7.0, 9.0), (9.9, 11.7), (12.6, 14.0)]
    front.grid(wall, (3.2, top), cols, rows, 0.2, bars=CROSS)
    for low, high in rows:
        for a, b in cols:
            for u0, u1 in ((a - 0.56, a - 0.04), (b + 0.04, b + 0.56)):
                front.slab(shutter, (u0, u1), (low - 0.03, high + 0.03), 0.07)
            for v in (0.35, 0.7):
                front.slab(BLACK, (a, b), (low + v, low + v + 0.04), 0.06, 0.02, "")
        front.heads(trim, cols, low - 0.14, low - 0.03, 0.12, 0.05)
    front.slab(wall, (2.75, 3.45), (7.2, 8.8), 0.05)                         # a blind window, and the lamp on its bracket
    front.beam(BLACK, (3.1, 5.6, 0.0), (3.1, 5.6, 0.8), 0.03, 4)
    front.box(WARM, (2.95, 3.25), (4.95, 5.4), 0.95, 0.65)
    front.box(BLACK, (2.92, 3.28), (5.4, 5.6), 0.98, 0.62)
    for side in (right, left):
        side.wall(wall, 0.0, top)
    back.grid(wall, (0.0, top), cols, rows, 0.15, bars=CROSS)
    front.slab(trim, (0.0, 6.2), (top - 0.35, top), 0.2)
    kit.gable_roof(p, "roof_red", (6.2, 10.0), top, 4.0, 0.25, "x", 0.16, wall, (0.0, 0.4), -0.02)
    kit.dormer(front, wall, 3.1, top + 0.55, (1.5, 1.7), 0.45, 2.2, "roof_red", trim, CROSS, 0.6)
    chimney_stack(p, wall, (2.35, -0.6, top), (3.05, 1.8, top + 6.0), 5)
    chimney_stack(p, wall, (-3.05, 0.4, top), (-2.4, 2.0, top + 5.4), 3)
    return p


def ribbon_side(side, wall, storey, count):
    """One side, or one facet of a round corner, of the modern flats: bands of wall and of window, and on a long side separate windows on the ground floor."""
    wide = side.wide
    whole = (0.0, wide)
    n = round(wide / 2.6) if wide > 3.0 else 1
    for k in range(count):
        z = 0.3 + storey * k
        if k == 0 and n > 1:
            side.grid(wall, (0.0, z + storey - 0.5), bays(0.3, wide - 0.3, n, 1.7), [(0.5, 2.5)], 0.2)
            continue
        side.quad(wall, whole, (z - 0.5 if k else 0.0, z + 0.85))
        side.quad(wall, whole, (z + 2.25, z + storey - 0.5))
        for i in range(n):
            side.pane((wide * i / n + 0.04, wide * (i + 1) / n - 0.04), (z + 0.81, z + 2.29), -0.01)           # behind the edges of the wall, or light shows over the sill
        for i in range(n + 1):                                               # a post over every joint, so that no light shows between the panes
            u = wide * i / n
            side.quad(wall, (max(0.0, u - 0.08), min(wide, u + 0.08)), (z + 0.85, z + 2.25))
    side.wall(wall, 0.3 + storey * count - 0.5, storey * count + 1.2)


@piece("ParisModernFlats")
def paris_modern_flats():
    """A white block of flats of the 1930s with rounded corners: long balconies, ribbon windows and a set-back top floor."""
    p = lib.Prop("GB_ParisModernFlats_01")
    wall, rail = "porcelain", STEEL
    w, d, r = 8.0, 6.0, 2.6
    corners = []
    for cx, cy, start in ((w - r, -d + r, -90), (w - r, d - r, 0), (-w + r, d - r, 90), (-w + r, -d + r, 180)):
        corners += [(cx + x, cy + y) for x, y in kit.quarter(r, start)]
    body = Block(p, corners)
    storey, count = 3.05, 7
    top = storey * count + 0.3
    for side in body.sides:
        ribbon_side(side, wall, storey, count)
    front = body.sides[-1]
    for k in range(1, count):
        z = 0.3 + storey * k
        body.ring(wall, [(0.0, z - 0.5), (0.25, z - 0.5), (0.25, z - 0.38), (0.0, z - 0.38)])
        front.balcony(wall, (1.0, front.wide - 1.0), z - 0.1, 1.2, 0.55)
        front.beam(rail, (1.0, z + 0.75, 1.15), (front.wide - 1.0, z + 0.75, 1.15), 0.04, 4)
        for i in range(6):
            u = 1.05 + (front.wide - 2.1) * i / 5
            front.beam(rail, (u, z + 0.4, 1.15), (u, z + 0.75, 1.15), 0.03)
    body.parapet(wall, top, 0.9)
    loft = Block(p, rect(11.5, 7.5, 0.0, 0.5))
    for side in loft.sides:
        side.grid(wall, (top, top + 3.1), bays(0.3, side.wide - 0.3, round(side.wide / 2.5), 1.9), [(top + 0.9, top + 2.5)], 0.12)
    loft.ledge(wall, top + 2.9, 0.25, 0.7)
    loft.lid(TAR, top + 3.15)
    front.slab(DARK, (front.wide / 2 - 1.0, front.wide / 2 + 1.0), (0.0, 2.6), 0.15)
    front.quad(PANE, (front.wide / 2 - 0.8, front.wide / 2 + 0.8), (0.3, 2.4), 0.21)
    front.box(wall, (front.wide / 2 - 1.8, front.wide / 2 + 1.8), (2.75, 2.95), 1.5)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "City")
