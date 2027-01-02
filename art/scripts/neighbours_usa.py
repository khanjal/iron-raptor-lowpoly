"""Ordinary buildings of Las Vegas, San Francisco and New York that stand between the known ones, as shells.

Run:  blender --python art/scripts/neighbours_usa.py
What each is like, its size and its parts are in docs/assets/briefs/neighbours.md; how a wall is made is in facade_kit.py and landmark_kit.py. Each is a
kind of building, designed here: no real one, no shop or company, and nothing written on the signs, whose blank panels are in the swatch `black`.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import facade_kit as kit
import fresh_lib as lib
from city_blocks import fire_escape
from city_types import bay_window
from facade_kit import (BLACK, CONCRETE, CREAM, DARK, GOLD, GREEN, GREY, ROOF, STEEL, STONE, TAR, WARM, WHITE, WOOD, Block, bays, brackets, building, rect,
                        storeys)
from landmark_kit import back_door, doorway, even, shop_floor, spire, striped

PIECES, piece = lib.registry()
SASH, CROSS, POST = (WHITE, "rail"), (WHITE, "cross"), (STEEL, "post")
CLAY, SAND, STRIP_WHITE, PAINTED, NAVY = "terracotta", "wallpaper", "label_white", "siding_green", "navy"
BOTTLE = "book_green"


# ===== Las Vegas ==================================================================================================

def sign_panel(side, rim, across, up, out=0.4):
    """A blank sign: a rim in the color `rim` and a dark panel in it."""
    (u0, u1), (v0, v1) = across, up
    side.box(rim, across, up, out, -0.02)
    side.quad(BLACK, (u0 + 0.3, u1 - 0.3), (v0 + 0.3, v1 - 0.3), out + 0.05)


@piece("ShopArcade")
def shop_arcade():
    """A shopping front of two floors on the Strip: a covered walk behind square piers, a terrace with a low wall over it, and a clay-tiled tower at each end."""
    p = lib.Prop("GB_ShopArcade_01")
    wall, floor, top = SAND, 4.8, 9.2
    body = Block(p, [(-15.0, -6.0), (15.0, -6.0), (15.0, 10.0), (-15.0, 10.0)])
    front, right, back, left = body.sides
    shop_floor(front, CREAM, floor, [(4.4, 7.2), (9.6, 13.8), (16.2, 20.4), (22.8, 25.6)], (8.4, 15.0, 21.6), 0.4, 3.4, 0.3, POST)
    front.grid(wall, (floor, top), bays(4.4, 25.6, 6, 2.4), [(floor + 0.1, floor + 2.9)], 0.25, bars=(WHITE, "post"))
    for side in (right, left):
        side.grid(wall, (0.0, top), bays(2.0, 14.0, 3, 1.6), [(1.2, 3.2), (6.0, 7.8)], 0.15)
    back.wall(wall, 0.0, top)
    for u in (5.0, 15.0, 25.0):
        back_door(back, u, 2.0)
    body.parapet(wall, top - 0.9, 0.9, TAR, cap=CLAY)
    walk = Block(p, rect(22.2, 4.0, 0.0, -8.0))
    face = walk.sides[0]
    lib.block(p, wall, (-11.1, -10.0, floor - 0.9), (11.1, -5.98, floor))    # the terrace on its beam
    face.slab(CLAY, (0.0, face.wide), (floor - 0.25, floor), 0.15)
    lib.block(p, wall, (-11.1, -10.0, floor - 0.02), (11.1, -9.7, floor + 0.9))
    for k in range(6):                                                       # the doors are between the piers
        x = -8.25 + 3.3 * k
        lib.block(p, wall, (x - 0.35, -10.0, 0.0), (x + 0.35, -9.3, floor - 0.88))
        lib.block(p, CREAM, (x - 0.5, -10.15, 0.0), (x + 0.5, -9.15, 0.5))
    for s in (-1, 1):
        tower = Block(p, rect(4.0, 4.6, s * 13.0, -7.7))
        for k, side in enumerate(tower.sides):
            side.wall(wall, 0.0, 10.6)
            if k == 0:
                side.slab(CREAM, (0.7, 3.3), (0.0, 3.9), 0.2)
                doorway(side, 2.0, 2.0, 3.4, WOOD, 2, 0.28, gap=kit.GAP)
                side.slab(CREAM, (1.0, 3.0), (5.6, 8.9), 0.1)
                side.pane((1.25, 2.75), (5.9, 8.6), 0.16)
        spire(p, CLAY, (s * 13.0, -7.7), [(10.55, 2.75), (10.75, 2.75), (12.6, 0.0)])
    for x in (-7.0, 0.0, 7.0):
        kit.cooler(p, (x, 4.0), top - 0.9, (2.4, 3.8, 1.5))
    return p


def hall_roof(p, roof):
    """What stands on the roof of the casino hall: air units, walkways and a screened plant with four cooling towers."""
    for x in (-24.0, -12.0, 12.0, 24.0):
        for y in (-6.0, 4.0, 14.0):
            kit.cooler(p, (x, y), roof, (4.0, 6.0, 2.0))
    for x in (-18.0, 18.0):                                                  # walkways over the roof
        lib.block(p, ROOF, (x - 0.8, -12.0, roof - 0.01), (x + 0.8, 18.0, roof + 0.08))
    lib.block(p, ROOF, (-17.3, 8.2, roof - 0.01), (17.3, 9.6, roof + 0.07))
    plant = Block(p, rect(13.0, 15.0, 0.0, 0.0))
    for side in plant.sides:
        side.wall(GREY, roof, roof + 2.6)
        for k in range(3):
            side.slab(DARK, (0.3, side.wide - 0.3), (roof + 0.4 + 0.75 * k, roof + 0.75 + 0.75 * k), 0.1)
    plant.parapet(GREY, roof + 1.2, 1.4, TAR, 0.3)
    for y in (-3.8, 3.8):
        for x in (-3.0, 3.0):
            lib.lathe(p, STEEL, [(roof + 1.1, 2.0), (roof + 3.2, 1.7)], centre=(x, y), n=10)
            lib.lathe(p, DARK, [(roof + 3.15, 1.3), (roof + 3.3, 1.3)], centre=(x, y), n=10)


@piece("CasinoHall")
def casino_hall():
    """A flat casino hall seen mostly from above: a wide front of gold fins with a canopy for cars and a blank sign, and a roof of walkways, air units and a screened plant."""
    p, body = building("GB_CasinoHall_01", rect(60.0, 34.0, 0.0, 3.0))
    wall, top = STONE, 12.0
    front, right, back, left = body.sides
    roof = top - 1.0
    shop_floor(front, DARK, 4.6, bays(18.0, 42.0, 4, 3.4), (24.0, 30.0, 36.0), 0.1, 3.8, 0.4, POST)
    front.wall(wall, 4.6, top)
    for a, b in (*bays(0.5, 17.0, 11, 0.35), *bays(43.0, 59.5, 11, 0.35)):
        front.slab(GOLD, (a, b), (1.0, 11.0), 0.3, 0.0, "lrtb")
    front.slab(WARM, (0.0, 60.0), (11.25, 11.55), 0.2)
    sign_panel(front, GOLD, (21.0, 39.0), (6.6, 11.0), 0.5)
    lib.block(p, GOLD, (-11.0, -20.0, 4.7), (11.0, -13.98, 5.9))             # the canopy for cars, with lamps under it
    for a, b in bays(-10.5, 10.5, 7, 0.9):
        lib.block(p, WARM, (a, -19.0, 4.62), (b, -15.0, 4.72))
    for x in (-9.5, -3.4, 3.4, 9.5):
        lib.block(p, STONE, (x - 0.45, -19.6, 0.0), (x + 0.45, -18.7, 4.75))
    for side in (right, left):
        side.wall(wall, 0.0, top)
        side.slab(GOLD, (0.0, side.wide), (10.2, 10.6), 0.12)
        for u in (6.0, 26.0):
            doorway(side, u, 2.4, 2.6, DARK, 2, 0.12, gap=kit.GAP)
    back.wall(wall, 0.0, top)
    for a, b in bays(4.0, 28.0, 4, 4.0):                                     # loading doors
        back.slab(STEEL, (a, b), (0.0, 4.2), 0.06)
    back_door(back, 40.0, 2.0)
    body.parapet(wall, roof, 1.0, CREAM, 0.4, cap=GREY)
    hall_roof(p, roof)
    return p


@piece("StripSlabHotel")
def strip_slab_hotel():
    """A plain hotel slab of the 1970s: twelve floors of rooms between upright fins over a low lobby, blank ends with a colored stripe, and a sign on the roof."""
    p, body = building("GB_StripSlabHotel_01", rect(50.0, 16.0))
    wall, storey, count, low = STRIP_WHITE, 3.1, 12, 5.4
    front, right, back, left = body.sides
    roof = low + storey * count
    top = roof + 1.2
    rows = storeys(low, count, storey, 0.6, 1.9)
    shop_floor(front, DARK, low, [*bays(0.8, 21.6, 4, 4.2), *bays(28.4, 49.2, 4, 4.2)], (), 0.3, 4.3, 0.5, POST)
    doorway(front, 25.0, 4.6, 3.4, GOLD, 4, 0.2, gap=kit.GAP)
    lib.block(p, wall, (-8.0, -14.0, 4.4), (8.0, -7.98, 5.3))                # the canopy for cars
    lib.block(p, WARM, (-6.5, -13.0, 4.33), (6.5, -9.0, 4.42))
    for x in (-7.3, 7.3):
        lib.block(p, GOLD, (x - 0.35, -13.6, 0.0), (x + 0.35, -12.9, 4.45))
    for side in (front, back):
        cols = bays(0.6, 49.4, 16, 2.3)
        side.grid(wall, (low, top), cols, rows, 0.3, band=SAND, band_out=-0.1)
        for k in range(17):
            u = 0.6 + 48.8 * k / 16
            side.slab(wall, (u - 0.15, u + 0.15), (low, top), 0.45, 0.0, "lrtb")
    back.grid(wall, (0.0, low), bays(1.0, 49.0, 8, 2.4), [(1.0, 3.4)], 0.2)
    back_door(back, 25.0)
    for side in (right, left):
        side.grid(wall, (0.0, top), [(2.2, 3.4)], rows, 0.15)
        side.slab(CLAY, (6.0, 14.0), (0.0, top - 2.0), 0.1)
        doorway(side, 3.9, 1.5, 2.6, DARK, 1, 0.12, gap=kit.GAP)
    body.parapet(wall, roof, 1.2, TAR)
    lib.block(p, wall, (-7.0, -2.0, roof), (7.0, 6.0, roof + 3.6))           # lift motors and tanks
    lift = Block(p, rect(14.0, 8.0, 0.0, 2.0)).sides[0]
    sign_panel(lift, CLAY, (1.0, 13.0), (roof + 1.5, roof + 5.0), 0.5)
    for x in (-15.0, 15.0):
        kit.cooler(p, (x, 0.0), roof, (3.0, 5.0, 1.8))
    return p


# ===== San Francisco ==============================================================================================

@piece("CornerStoreFlats")
def corner_store_flats():
    """A small corner shop with two floors of flats above, in painted boards: square bays to both streets, a striped awning to each, a bracketed cornice."""
    p, body = building("GB_CornerStoreFlats_01", rect(8.4, 14.0))
    wall, trim, low, top = PAINTED, WHITE, 3.7, 10.9
    front, right, back, left = body.sides
    rows = storeys(low + 0.1, 2, 3.2, 0.8, 1.9)
    shop_floor(front, BOTTLE, low, [(3.3, 5.3), (6.1, 8.1)], (1.0,), 0.6, 2.7, 0.25, (WHITE, "post"))
    shop_floor(right, BOTTLE, low, [(0.3, 2.9), (7.0, 9.0), (10.0, 12.0)], (4.4,), 0.6, 2.7, 0.25, (WHITE, "post"))
    for side, across in ((front, (3.0, 8.3)), (right, (0.1, 3.1))):
        side.awning("fabric_red", across, 3.2, 0.6, 1.0, stripes=WHITE)
    for side, lows, flat in ((front, (0.9, 5.2), [(3.75, 4.65)]), (right, (1.0, 10.2), [(4.5, 5.5), (7.6, 8.6)])):
        side.grid(wall, (low, top), flat, rows, 0.15, bars=SASH)
        for u in lows:
            plan = [side.at(*q) for q in ((u, 0.0, 0.0), (u + 0.02, 0.0, 0.8), (u + 2.3, 0.0, 0.8), (u + 2.32, 0.0, 0.0))]
            bay_window(p, [(q.x, q.y) for q in plan], wall, (low + 0.1, top - 0.6), rows, trim)
        side.slab(trim, (0.0, side.wide + (1.05 if side is front else 0.0)), (top - 0.66, top - 0.06), 1.05, -0.3)      # meets the other at the corner
        brackets(side, trim, round(side.wide * 1.1), top - 0.9, 0.35, 0.9, 0.16)
    left.wall(wall, 0.0, top)
    right.slab(trim, (0.0, 14.0), (low - 0.2, low + 0.05), 0.15)
    front.slab(trim, (0.0, 8.4), (low - 0.2, low + 0.05), 0.15)
    back.grid(wall, (0.0, top), bays(0.5, 7.9, 2, 1.2), [(1.0, 2.6), *rows], 0.12, bars=SASH)
    back_door(back, 4.2)
    body.parapet(wall, top - 0.5, 0.5, TAR)
    kit.hut(p, wall, (-3.4, 2.6, top - 0.5), (-0.8, 5.6, top + 1.9), DARK)
    return p


@piece("BrickHotelFlats")
def brick_hotel_flats():
    """A seven-floor brick apartment hotel of the 1910s: two stacks of bay windows, a fire escape, a blank sign on the roof and a heavy cornice."""
    p, body = building("GB_BrickHotelFlats_01", rect(15.0, 16.0))
    wall, trim, low, storey, count = "brick", CREAM, 4.6, 3.1, 6
    front, right, back, left = body.sides
    top = low + storey * count + 1.0
    rows = storeys(low, count, storey, 0.8, 1.8)
    shop_floor(front, trim, low, [(0.5, 4.6), (10.4, 14.5)], (5.7, 8.4), 0.5, 3.4, 0.3, POST)
    front.box(NAVY, (6.9, 9.9), (3.1, 3.4), 1.5)
    front.grid(wall, (low, top), [(4.4, 5.3), (9.7, 10.6)], rows, 0.18, bars=SASH)
    for u in (0.8, 11.0):
        plan = [front.at(*q) for q in ((u, 0.0, 0.0), (u + 0.7, 0.0, 0.85), (u + 2.5, 0.0, 0.85), (u + 3.2, 0.0, 0.0))]
        bay_window(p, [(q.x, q.y) for q in plan], wall, (low + 0.2, top - 1.0), rows, trim)
    middle = [(6.5, 8.5)]
    for a, b in rows:
        front.slab(trim, (middle[0][0] - 0.15, middle[0][1] + 0.15), (a - 0.1, b + 0.2), 0.05)
        for c, d in bays(6.5, 8.5, 2, 0.9):
            front.pane((c, d), (a, b), 0.11)
    fire_escape(front, (6.2, 9.0), [low + 0.3 + storey * k for k in range(count)], 1.1)
    front.slab(trim, (0.0, 15.0), (low - 0.2, low + 0.15), 0.25)
    front.slab(trim, (0.0, 15.0), (top - 0.76, top - 0.06), 1.2, -0.3)
    brackets(front, trim, 13, top - 1.05, 0.4, 1.0, 0.22)
    for x in (-4.0, 0.0, 4.0):                                               # a roof sign with nothing on it, on a steel frame
        lib.block(p, DARK, (x - 0.08, -5.58, top - 0.71), (x + 0.08, -5.42, top + 3.2))
        lib.rod(p, DARK, (x, -3.6, top - 0.72), (x, -5.45, top + 2.4), 0.06, n=4)
    lib.block(p, GREEN, (-5.0, -5.75, top + 0.9), (5.0, -5.57, top + 3.4))
    for side in (right, left):
        side.grid(wall, (0.0, top), bays(7.0, 15.0, 2, 1.1) if side is right else bays(1.0, 9.0, 2, 1.1), rows, 0.15, bars=SASH)
    back.grid(wall, (0.0, top), bays(0.5, 14.5, 5, 1.1), [(1.2, 3.0), *rows], 0.15, bars=SASH)
    back_door(back, 6.1)
    body.parapet(wall, top - 0.7, 0.7, TAR)
    kit.hut(p, wall, (-2.0, 2.0, top - 0.7), (2.0, 6.0, top + 2.2), DARK)
    return p


# ===== New York ===================================================================================================

@piece("SetbackLoft")
def setback_loft():
    """A loft building of the 1920s for workshops: brick piers over a stone foot, and two steps back near the top as the law of 1916 asked, with a water tank."""
    p = lib.Prop("GB_SetbackLoft_01")
    wall, band, low = "tan_uniform", "dark_brown", 9.0
    body = Block(p, rect(24.0, 16.0))
    front, _, back, _ = body.sides
    shop_floor(front, STONE, 4.8, [(0.8, 5.6), (8.2, 9.8), (14.2, 15.8), (18.4, 23.2)], (6.9, 12.0, 17.1), 0.5, 3.9, 0.4, POST)
    front.grid(STONE, (4.8, low), bays(0.4, 23.6, 6, 2.9), [(5.5, 8.1)], 0.3, bars=CROSS)
    front.slab(STONE, (0.0, 24.0), (low - 0.3, low + 0.1), 0.3)
    steps = ((rect(24.0, 16.0), (low, 43.2), 9), (rect(20.0, 12.4, 0.0, 1.0), (43.2, 54.6), 3), (rect(14.0, 8.6, 0.0, 1.6), (54.6, 62.2), 2))
    for k, (plan, up, floors) in enumerate(steps):
        block = Block(p, plan)
        for j, side in enumerate(block.sides):
            if j == 0 or k:
                striped(side, (wall, band), (up[0], up[1] + 1.0), max(2, round(side.wide / 3.6)), even(up[0] + 0.3, up[1] - 0.3, floors, 0.62), 0.66, 0.28, kit.GAP, 0.7)
            else:
                side.grid(wall, (0.0, up[1] + 1.0), bays(1.0, side.wide - 1.0, 3 if j % 2 else 6, 1.6), [(1.4, 3.6), (5.4, 7.4), *even(up[0], up[1], floors, 0.5)], 0.2)
        block.parapet(wall, up[1], 1.0, TAR, cap=STONE)
    kit.tank(p, (-3.6, 2.4), 62.2, (1.6, 3.2), 2.2)
    back_door(back, 12.0)
    kit.hut(p, wall, (0.6, 0.2, 62.2), (5.0, 4.6, 65.4), DARK)
    return p


@piece("TwoStoryShops")
def two_story_shops():
    """A low row of four shops with a floor of showrooms above, put up to pay the taxes on a lot: wide windows, blank painted boards, a stepped brick parapet."""
    p, body = building("GB_TwoStoryShops_01", rect(24.0, 14.0))
    wall, trim, low, top = "fabric_brown", STONE, 4.4, 9.0
    front, right, back, left = body.sides
    shops = [(6.0 * k + a, 6.0 * k + b) for k in range(4) for a, b in ((0.4, 3.5),)]
    shop_floor(front, DARK, low, shops, [6.0 * k + 4.8 for k in range(4)], 0.5, 2.9, 0.3, POST)
    for k, paint in enumerate(("book_blue", "roof_red", BOTTLE, "paint_yellow")):
        front.box(paint, (6.0 * k + 0.15, 6.0 * k + 5.85), (3.1, 4.1), 0.3)
    front.awning("fabric_red", (0.3, 5.7), 3.05, 0.55, 1.2)
    front.awning("fabric_green", (12.3, 17.7), 3.05, 0.55, 1.2)
    front.grid(wall, (low, top), bays(0.3, 23.7, 4, 4.4), [(5.2, 7.4)], 0.2)
    for a, b in bays(0.3, 23.7, 4, 4.4):
        for k in (1, 2):
            u = a + (b - a) * k / 3
            front.quad(WHITE, (u - 0.05, u + 0.05), (5.2, 7.4), -0.14)
    front.slab(trim, (0.0, 24.0), (4.35, 4.7), 0.15)
    front.slab(trim, (0.0, 24.0), (7.8, 8.05), 0.12)
    front.box(wall, (9.0, 15.0), (top - 0.02, top + 1.0), 0.02, -0.32)       # the raised middle of the parapet
    front.box(trim, (8.9, 15.1), (top + 1.0, top + 1.15), 0.08, -0.38)
    for side in (right, left):
        side.wall(wall, 0.0, top)
    back.grid(wall, (0.0, top), bays(0.6, 23.4, 6, 1.5), [(5.4, 7.2)], 0.15)
    for k in range(4):
        back_door(back, 6.0 * k + 3.0)
    body.parapet(wall, top - 0.8, 0.8, TAR, cap=trim)
    for x in (-8.0, 1.0, 8.5):
        kit.cooler(p, (x, 1.5), top - 0.8, (2.0, 3.2, 1.4))
    lib.block(p, CONCRETE, (-3.6, 2.6, top - 0.82), (-1.6, 4.6, top + 0.5))
    return p


if __name__ == "__main__":
    lib.run(PIECES, "City")
