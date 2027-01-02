"""Buildings that make a city read as New York, San Francisco or Las Vegas, as shells: what city_blocks.py does not have.

Run:  blender --python art/scripts/city_types.py
Sizes and parts are in docs/assets/briefs/city-buildings.md; how a wall is made is in facade_kit.py. Each is the kind of building the city is known for,
designed here: no real hotel, tower, house or sign.
"""

import sys
from math import cos, pi, radians, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import facade_kit as kit
from facade_kit import (AMBER, BLACK, BRICK, CONCRETE, CREAM, DARK, GREEN, GREY, PANE, RED, ROOF, SLATE, STEEL, STONE, TAR, WARM, WHITE, WOOD, Block, bays,
                        brackets, building, rect, storeys)

PIECES, piece = lib.registry()
SASH = (WHITE, "rail")
CROSS = (WHITE, "cross")
GOLD, NAVY, LINEN, PINK, CYAN, VIOLET = "gold", "navy", "linen", "pink", "glow_cyan", "glow_violet"


# ===== New York ===================================================================================================

@piece("WedgeBlock")
def wedge_block():
    """A ten-storey office block on a three-cornered lot, where an avenue cuts the grid: a blunt narrow nose, rows of paired windows, a deep cornice."""
    p = lib.Prop("GB_WedgeBlock_01")
    wall, trim, floor = BRICK, LINEN, 3.9
    body = Block(p, [(-1.9, -15.0), (1.9, -15.0), (10.5, 15.0), (-10.5, 15.0)])
    top = 5.2 + floor * 9 + 0.8
    for side, n in zip(body.sides, (1, 9, 6, 9)):
        cols = bays(0.35, side.wide - 0.35, n, 2.1)
        side.grid(trim, (0.0, 5.2), cols, [(0.5, 4.3)], 0.35, bars=(GREEN, "post"))
        side.grid(wall, (5.2, top), cols, storeys(5.2, 9, floor, 1.0, 2.3), 0.3, bars=(GREEN, "post"))
        brackets(side, trim, max(3, 2 * n), top - 0.75, 0.7, 0.9, 0.3, edges="lrtb")
    for z in (4.75, 5.2 + floor * 2 - 0.1, 5.2 + floor * 8 - 0.1):
        body.ledge(trim, z, 0.4, 0.3)
    body.cornice(trim, top - 0.1, 1.1, 1.4)
    body.parapet(wall, top + 0.1, 0.9, over=0.0)
    kit.hut(p, wall, (-3.0, 5.0, top + 0.1), (3.0, 10.0, top + 3.6), DARK)
    kit.tank(p, (-4.5, 12.0), top + 0.1, (1.5, 3.0), 2.2)
    return p


def finned(side, colours, z, storey, count):
    """One face of the needle tower: a band and its panes at every storey, and upright fins that run on above the top."""
    wall, fin = colours
    n = 3 if side.wide > 4.0 else 1
    share = side.wide / n
    for k in range(count):
        side.quad(wall, (0.0, side.wide), (z + storey * k, z + storey * k + 0.8))
        for i in range(n):
            side.pane((share * i + 0.1, share * (i + 1) + (0.05 if i + 1 < n else 0.0)), (z + storey * k + 0.8, z + storey * (k + 1)))
    low, top = z + storey * count - 0.1, z + storey * count + 2.0
    for u in (share * i for i in range(n)):
        side.slab(fin, (u, u + 0.28), (z, top), 0.45, 0.0, "lrt")
        side.face(fin, [(u + 0.28, low, 0.0), (u, low, 0.0), (u, top, 0.0), (u + 0.28, top, 0.0)])


@piece("NeedleTower")
def needle_tower():
    """A very thin apartment tower of today: a shaft with cut corners that steps in twice, upright fins over the glass, and an open lantern on top."""
    p = lib.Prop("GB_NeedleTower_01")
    wall, fin, storey = "siding_grey", "copper", 4.0
    base = Block(p, rect(22.0, 20.0))
    for side, n in zip(base.sides, (6, 5, 6, 5)):
        side.grid(wall, (0.0, 13.0), bays(0.4, side.wide - 0.4, n, side.wide / n - 1.0), [(0.3, 5.2), (6.4, 11.6)], 0.5)
    base.parapet(wall, 12.2, 0.8, ROOF)
    z = 12.2
    for half, count in ((8.2, 20), (7.0, 16), (5.8, 11)):
        shaft = Block(p, lib.chamfered(0.0, 0.0, half, half, 2.4))
        for side in shaft.sides:
            finned(side, (wall, fin), z, storey, count)
        z += storey * count
        shaft.ledge(wall, z, 1.0, 0.1)
        shaft.lid(TAR, z + 1.0)
    lantern = Block(p, lib.chamfered(0.0, 0.0, 4.4, 4.4, 1.8))
    for side in lantern.sides:
        side.box(fin, (0.0, 0.4), (z + 1.0, z + 9.0), 0.0, -0.4)
    lantern.ring(fin, [(-0.4, z + 8.4), (0.1, z + 8.4), (0.1, z + 9.1), (-0.4, z + 9.1), (-0.4, z + 8.4)])
    kit.mast(p, (0.0, 0.0), z + 1.0, 14.0)
    return p


@piece("MidtownHotel")
def midtown_hotel():
    """A brick hotel of the 1920s with two wings round a light court, a lit canopy, and its one word standing in letters on the roof."""
    p = lib.Prop("GB_MidtownHotel_01")
    wall, trim, storey = "log", STONE, 3.2
    base = Block(p, rect(26.0, 20.0))
    front = base.sides[0]
    for side, n in zip(base.sides, (7, 5, 7, 5)):
        side.grid(trim, (0.0, 9.0), bays(0.5, side.wide - 0.5, n, 2.3), [(0.4, 4.2), (5.4, 7.9)], 0.35, bars=(DARK, "post"))
    base.cornice(trim, 8.4, 0.7, 0.5)
    base.lid(ROOF, 9.0)
    top = 9.0 + storey * 13 + 0.9
    body = Block(p, [(-13.0, -10.0), (-4.2, -10.0), (-4.2, -1.0), (4.2, -1.0), (4.2, -10.0), (13.0, -10.0), (13.0, 10.0), (-13.0, 10.0)])
    for side, n in zip(body.sides, (3, 2, 2, 2, 3, 5, 6, 5)):
        side.grid(wall, (9.0, top), bays(0.4, side.wide - 0.4, n, 1.35), storeys(9.0, 13, storey, 0.9, 1.7), 0.22)
    body.ledge(trim, 9.0 + storey * 11 - 0.15, 0.4, 0.25)
    body.cornice(trim, top - 0.7, 0.9, 0.9)
    body.parapet(wall, top - 0.5, 0.7, over=0.0)
    front.box(DARK, (9.4, 16.6), (4.4, 5.1), 3.2)                            # the canopy and its lamps
    front.slab(WARM, (9.6, 16.4), (4.55, 4.95), 3.26, 3.2)
    front.slab(WARM, (9.6, 16.4), (4.34, 4.4), 3.0, 0.3)
    for u in (10.0, 16.0):
        front.beam(DARK, (u, 5.1, 2.9), (u, 7.6, 0.1), 0.05)
    roof = top - 0.5
    for x in (-6.4, -3.2, 0.0, 3.2, 6.4):                                    # the frame the letters stand on
        for y in (1.5, 3.5):
            p.box(DARK, (x, y, roof + 1.2), (0.18, 0.18, 2.4))
    for y in (1.5, 3.5):
        p.box(DARK, (0.0, y, roof + 2.4), (13.2, 0.2, 0.2))
    sign = Block(p, rect(13.0, 2.0, 0.0, 2.5)).sides[0]
    kit.word(sign, "glow_red", "HOTEL", 1.0, roof + 2.5, 3.2, 0.15, -0.15, free=True)
    for u in (1.3, 3.7, 6.2, 8.6, 11.0):
        sign.beam(DARK, (u, roof + 4.6, -0.2), (u, roof + 2.5, -2.0), 0.07)
    kit.tank(p, (-8.5, 6.0), roof, (1.7, 3.2), 2.0)
    kit.hut(p, wall, (6.5, 4.5, roof), (10.5, 8.5, roof + 3.4), DARK)
    return p


# ===== San Francisco ==============================================================================================

def painted_house(name, wall, height, depth=13.0):
    """The body of a San Francisco row house 7.6 m wide: blank flanks, a plain back with windows; the front is left open."""
    p, body = building(name, rect(7.6, depth, 0.0, 0.7))
    _, right, back, left = body.sides
    for side in (right, left):
        side.wall(wall, 0.0, height)
    back.grid(wall, (0.0, height), bays(0.6, 7.0, 3, 1.1), [(1.0, 2.5)] + [(z, z + 1.7) for z in (4.1, 7.3) if z + 2 < height], 0.12, bars=SASH)
    return p, body


def garage_door(side, across, colour, tall=2.2, out=0.05):
    """A panelled garage door with a row of small panes."""
    u0, u1 = across
    side.slab(colour, across, (0.0, tall), out)
    for a, b in bays(u0, u1, 4, (u1 - u0) / 4 - 0.14):
        side.quad(PANE, (a, b), (tall - 0.5, tall - 0.18), out + 0.03)
        for k in range(2):
            side.slab(colour, (a, b), (0.2 + 0.7 * k, 0.75 + 0.7 * k), out + 0.05, out)


def tall_steps(side, across, floor, paint=WHITE):
    """Wooden front steps up to a porch, a closed side and a sloping rail each side."""
    u0, u1 = across
    n = round(floor / 0.27)
    kit.steps(side, CONCRETE, across, n, floor / n, 0.27, 0.4, floor)
    side.slab(CONCRETE, across, (0.0, floor), 0.4, 0.0, "lrt")
    far = 0.4 + 0.27 * n
    for u in (u0 + 0.05, u1 - 0.05):
        side.beam(paint, (u, floor + 0.85, 0.35), (u, 0.95, far - 0.1), 0.06, 4)
        for v, out in ((floor + 1.0, 0.35), (1.15, far - 0.1)):
            side.box(paint, (u - 0.08, u + 0.08), (v - 1.0 if out < 1 else 0.0, v), out + 0.08, out - 0.08)
        for k in range(1, 5):
            out = 0.35 + (far - 0.45) * k / 5
            high = floor + 0.85 - (floor - 0.1) * k / 5
            side.beam(paint, (u, high - 0.85, out), (u, high, out), 0.03)


def bay_window(p, points, paint, up, rows, trim, bars=SASH, panel=None):
    """A bay from corner to corner in front of a wall: panes round its sides, panels between storeys, closed below and above."""
    block = Block(p, points)
    low, high = up
    for side in block.sides[:-1]:
        side.grid(paint, up, [(0.16, side.wide - 0.16)], rows, 0.1, bars=bars)
        for a, b in zip(rows, rows[1:]):
            side.slab(panel or trim, (0.18, side.wide - 0.18), (a[1] + 0.35, b[0] - 0.25), 0.05)
        for a, b in rows:
            side.slab(trim, (0.0, side.wide), (b + 0.06, b + 0.2), 0.1)
            side.slab(trim, (0.0, side.wide), (a - 0.14, a - 0.02), 0.08)
    block.lid(paint, low, up=False)
    block.lid(ROOF, high)
    return block


@piece("PaintedItalianate")
def painted_italianate():
    """A flat-fronted wooden house of the 1870s with a slanted bay two storeys high, a columned porch and a big bracketed cornice hiding the roof."""
    p, body = painted_house("GB_PaintedItalianate_01", "siding_blue", 10.9)
    wall, trim, floor = "siding_blue", WHITE, 2.0
    front = body.sides[0]
    y = front.a.y
    door = [(5.4, 6.7)]
    front.grid(wall, (0.0, 10.9), door, [(floor + 0.05, 4.9), (6.5, 8.6)], 0.25, fill=lambda i, j: NAVY if j == 0 else None, bars=SASH)
    front.frames(trim, door, (6.5, 8.6), 0.16, 0.1)
    front.heads(trim, door, 8.75, 9.0, 0.35, 0.3)
    bay = bay_window(p, [(-3.5, y), (-2.75, y - 1.0), (-0.45, y - 1.0), (0.3, y)], wall, (0.0, 10.0), [(0.8, 1.6), (2.7, 5.0), (6.5, 8.6)], trim, panel=GOLD)
    bay.ring(trim, [(0.0, 9.3), (0.35, 9.5), (0.35, 9.75), (0.0, 9.75)])
    front.slab(trim, (0.0, 7.6), (9.7, 10.3), 0.18)
    brackets(front, trim, 11, 9.75, 0.75, 0.6, 0.18)
    front.slab(trim, (0.0, 7.6), (10.5, 11.0), 0.85, -0.3)
    front.slab(GOLD, (0.0, 7.6), (10.38, 10.5), 0.3)
    tall_steps(front, (5.1, 7.0), floor)
    for u in (5.2, 6.9):                                                     # the porch: two thin columns and a small entablature
        front.column(trim, u, (floor, 5.0), 0.12, 1.0, 8)
        front.slab(CONCRETE, (u - 0.2, u + 0.2), (0.0, floor), 1.2, 0.0, "lrt")
    front.box(trim, (4.95, 7.15), (5.0, 5.35), 1.25)
    front.box(trim, (4.85, 7.25), (5.35, 5.5), 1.4)
    body.parapet(wall, 10.3, 0.6, cap=trim)
    lib.block(p, BRICK, (2.2, 2.0, 10.3), (2.9, 2.7, 12.4))
    return p


@piece("PaintedQueenAnne")
def painted_queen_anne():
    """A painted house of the 1890s: a steep front gable with shingles and a sunburst, a bay under it, a porch arch and five colours of paint."""
    p, body = painted_house("GB_PaintedQueenAnne_01", "siding_yellow", 8.47)
    wall, trim, floor = "siding_yellow", WHITE, 1.9
    front = body.sides[0]
    y = front.a.y
    front.grid(wall, (0.0, 8.4), [(5.4, 6.8)], [(floor + 0.05, 4.7), (6.1, 7.7)], 0.25, fill=lambda i, j: "book_red" if j == 0 else None, bars=SASH)
    front.frames(trim, [(5.4, 6.8)], (6.1, 7.7), 0.14, 0.08)
    bay_window(p, [(-3.5, y), (-2.9, y - 0.95), (-0.4, y - 0.95), (0.3, y)], wall, (0.0, 8.0), [(0.6, 1.5), (2.5, 4.7), (6.1, 7.7)], trim, panel="roof_red")
    gable_z, rise = 8.1, 4.1
    front.box(trim, (-0.1, 7.7), (gable_z - 0.15, gable_z + 0.12), 1.15)
    front.gable(GREEN, (0.15, 7.45), gable_z + 0.12, rise - 0.3, 0.95, 0.0)
    for k in range(6):                                                       # fish-scale shingles in rows, each a shade prouder
        half = 3.45 * (1 - (k * 0.55 + 0.25) / rise) - 0.25
        front.slab(GREEN, (3.8 - half, 3.8 + half), (gable_z + 0.25 + 0.55 * k, gable_z + 0.33 + 0.55 * k), 1.0, 0.95, "b")
    front.slab(trim, (3.0, 4.6), (9.0, 10.5), 1.02, 0.95)
    front.quad(PANE, (3.15, 4.45), (9.15, 10.35), 1.06)
    front.quad(trim, (3.77, 3.83), (9.15, 10.35), 1.12)
    for k in range(7):                                                       # the sunburst at the peak
        a = radians(30 + 20 * k)
        front.beam(GOLD, (3.8, 10.62, 0.98), (3.8 + 0.75 * cos(a), 10.62 + 0.75 * sin(a), 0.98), 0.045)
    for s in (-1, 1):                                                        # the edge boards of the gable
        ends = [front.at(3.8 + s * 4.0, gable_z + 0.0, 1.2), front.at(3.8, gable_z + rise + 0.15, 1.2)]
        up = front.at(0.0, 0.34) - front.at(0.0, 0.0)
        back = front.at(0.0, 0.0, 0.2) - front.at(0.0, 0.0)
        lib.skin(p, trim, [[q, q + up, q + up - back, q - back] for q in ends])
    roof_run(p, front, (gable_z, rise), 12.9)
    body.sides[2].face(wall, [(0.0, 8.47, 0.0), (7.6, 8.47, 0.0), (3.8, 12.3, 0.0)])
    tall_steps(front, (5.1, 7.1), floor)
    for u in (5.15, 7.05):
        front.box(trim, (u - 0.1, u + 0.1), (0.0, 5.0), 1.1, 0.9)
    front.box(trim, (4.95, 7.25), (4.85, 5.2), 1.2)
    for s, u in ((1, 5.25), (-1, 6.95)):                                     # curved braces make the porch an arch
        front.face(trim, [(u, 4.2, 1.0), (u + s * 0.5, 4.85, 1.0), (u, 4.85, 1.0)][::s])
        front.face(trim, [(u, 4.2, 0.98), (u + s * 0.5, 4.85, 0.98), (u, 4.85, 0.98)][::-s])
    lib.block(p, BRICK, (1.8, 2.0, 9.0), (2.5, 2.7, 13.2))
    return p


def roof_run(p, front, gable, deep):
    """The pitched roof behind a front gable, its ridge running back from the street."""
    low, rise = gable
    for s in (-1, 1):
        edge = [(3.8 + s * 4.05, low + 0.12), (3.8, low + rise + 0.1), (3.8, low + rise + 0.3), (3.8 + s * 4.05, low + 0.32)]
        lib.skin(p, TAR, [[front.at(u, v, out) for u, v in edge] for out in (1.0, -deep - 0.3)])


@piece("StickHouse")
def stick_house():
    """A wooden house of the 1880s: a square bay, flat boards that draw the frame on the front, a false gable, and a garage cut in below."""
    p, body = painted_house("GB_StickHouse_01", "siding_green", 11.3)
    wall, trim, floor = "siding_green", CREAM, 2.7
    front = body.sides[0]
    y = front.a.y
    front.grid(wall, (0.0, 11.3), [(5.4, 6.8)], [(floor + 0.05, 5.4), (6.9, 9.0)], 0.25, fill=lambda i, j: WOOD if j == 0 else None, bars=SASH)
    front.frames(trim, [(5.4, 6.8)], (6.9, 9.0), 0.16, 0.08)
    garage_door(front, (0.8, 3.6), WHITE, 2.25)
    bay = bay_window(p, [(-3.5, y), (-3.5, y - 1.0), (0.1, y - 1.0), (0.1, y)], wall, (2.55, 10.4), [(3.4, 5.5), (6.9, 9.0)], trim, (trim, "cross"), "roof_green")
    face = bay.sides[1]
    for u in (0.0, 1.15, 2.3, 3.45):
        face.slab(trim, (u, u + 0.15), (2.6, 10.3), 0.12, 0.0, "lr")
    bay.ring(trim, [(0.0, 9.9), (0.4, 10.15), (0.4, 10.4), (0.0, 10.4)])
    face.gable(wall, (0.0, 3.6), 10.4, 1.5, 0.15, -1.0)
    face.gable(trim, (-0.35, 3.95), 10.4, 1.75, 0.05, -1.0, TAR)
    front.slab(trim, (0.0, 7.6), (10.3, 10.8), 0.16)
    brackets(front, trim, 11, 10.35, 0.6, 0.45, 0.14)
    front.slab(trim, (0.0, 7.6), (10.9, 11.35), 0.65, -0.3)
    for u in (4.5, 7.4):
        front.slab(trim, (u, u + 0.15), (0.0, 10.3), 0.08, 0.0, "lr")
    tall_steps(front, (5.15, 7.05), floor, trim)
    front.box(trim, (4.95, 7.25), (5.6, 5.9), 1.1)
    front.gable(trim, (4.85, 7.35), 5.9, 0.75, 1.15, 0.0, TAR)
    for u in (5.15, 7.05):
        front.slab(trim, (u - 0.1, u + 0.1), (floor, 5.6), 1.05, 0.0, "lr")
    body.parapet(wall, 10.7, 0.6, cap=trim)
    return p


@piece("BayFlats")
def bay_flats():
    """Flats over a corner store of about 1910: three storeys of bays on both streets, a round-ish corner bay, a light fire escape and a flat roof."""
    p = lib.Prop("GB_BayFlats_01")
    wall, trim = STONE, WHITE
    body = Block(p, [(-7.0, -7.5), (5.2, -7.5), (7.0, -5.7), (7.0, 8.5), (-7.0, 8.5)])
    front, corner, right, back, left = body.sides
    top = 13.9
    for side, n, doors, shade in ((front, 4, [(0, 0)], (3.3, front.wide - 0.2)), (corner, 1, [(0, 0)], None), (right, 4, [], (0.2, right.wide - 6.5))):
        side.grid(GREEN, (0.0, 3.6), bays(0.2, side.wide - 0.2, n, side.wide / n - 0.7), [(0.5, 3.0)], 0.25, fill=kit.only(WOOD, *doors), bars=(WHITE, "post"))
        side.slab(trim, (0.0, side.wide), (3.35, 3.7), 0.2)
        if shade:
            side.awning(RED, shade, 3.3, 0.7, 1.1)
    rows = storeys(3.9, 3, 3.1, 0.75, 1.8)
    for side, lows in ((front, (1.2, 7.2)), (right, (1.6, 8.6))):
        side.grid(wall, (3.6, top), [(4.9, 5.9), (11.0, 11.9)] if side is front else [(6.0, 7.2), (12.9, 13.7)], rows, 0.18, bars=SASH)
        for u in lows:
            a, b, c, d = (side.at(*q) for q in ((u, 0.0, 0.0), (u + 0.6, 0.0, 0.85), (u + 2.6, 0.0, 0.85), (u + 3.2, 0.0, 0.0)))
            bay_window(p, [(q.x, q.y) for q in (a, b, c, d)], wall, (3.7, 13.2), rows, trim)
    a, d = corner.at(0.05, 0.0), corner.at(corner.wide - 0.05, 0.0)
    b, c = corner.at(0.35, 0.0, 0.9), corner.at(corner.wide - 0.35, 0.0, 0.9)
    bay_window(p, [(q.x, q.y) for q in (a, b, c, d)], wall, (3.7, 13.2), rows, trim)
    corner.wall(wall, 3.6, top)
    for side in (front, corner, right):
        side.slab(trim, (0.0, side.wide), (13.2, 13.9), 1.15, -0.3)
        brackets(side, trim, max(3, round(side.wide * 1.2)), 12.9, 0.35, 1.0, 0.16)
    left.wall(wall, 0.0, top)
    back.grid(wall, (0.0, top), bays(0.5, 13.5, 4, 1.2), [(1.2, 2.7)] + rows, 0.15, bars=SASH)
    body.parapet(wall, 13.3, 0.6, cap=trim)
    kit.hut(p, wall, (-3.0, 1.0, 13.3), (-0.5, 4.0, 15.7), DARK)
    return p


@piece("StuccoRowHouse")
def stucco_row_house():
    """A stucco house of the 1930s: one storey over a garage, a wide window with a little balcony, a strip of red tile along the top."""
    p, body = painted_house("GB_StuccoRowHouse_01", PINK, 7.2, 12.5)
    wall, trim = PINK, WHITE
    front = body.sides[0]
    front.grid(wall, (0.0, 7.2), [(0.9, 4.9), (5.6, 6.9)], [(3.75, 5.75)], 0.25, bars=CROSS)
    front.heads(trim, [(0.9, 4.9), (5.6, 6.9)], 5.75, 5.95, 0.12, 0.15)
    for k in range(1, 3):
        front.slab(trim, (0.9 + 4.0 * k / 3 - 0.08, 0.9 + 4.0 * k / 3 + 0.08), (3.75, 5.75), -0.05, -0.25, "lr")
    garage_door(front, (0.9, 4.1), WOOD, 2.25)
    front.frames(trim, [(0.9, 4.1)], (0.0, 2.25), 0.14, 0.08)
    front.slab("rubber", (5.0, 6.9), (0.0, 2.6), 0.02)                       # the tunnel entrance, its gate, and the steps behind it
    front.frames(trim, [(5.0, 6.9)], (0.0, 2.6), 0.14, 0.1)
    for k in range(7):
        front.slab(BLACK, (5.1 + 0.27 * k, 5.14 + 0.27 * k), (0.0, 2.1), 0.1, 0.03, "lr")
    front.slab(BLACK, (5.0, 6.9), (2.05, 2.12), 0.12, 0.03)
    front.box(wall, (0.7, 5.1), (3.25, 3.4), 0.7)
    front.railing(BLACK, (0.75, 5.05), 3.4, 0.65, 0.75, posts=10, bars=2)
    brackets(front, trim, 4, 2.9, 0.35, 0.5, 0.18, (0.7, 5.1))
    low, high = (-0.15, 6.55), (0.0, 7.19)                                   # the tile strip: a pent roof with a round roll for every tile
    front.face("terracotta", [(low[0], low[1], 0.75), (7.75, low[1], 0.75), (7.75, high[1], 0.0), (low[0], high[1], 0.0)])
    front.face("terracotta", [(7.75, low[1] - 0.06, 0.75), (low[0], low[1] - 0.06, 0.75), (low[0], high[1] - 0.2, 0.0), (7.75, high[1] - 0.2, 0.0)])
    front.quad("terracotta", (low[0], 7.75), (low[1] - 0.06, low[1]), 0.75)
    for k in range(20):
        u = 0.1 + 0.39 * k
        front.beam("terracotta", (u, low[1] + 0.02, 0.77), (u, high[1] + 0.02, 0.0), 0.1, 4)
    body.parapet(wall, 6.8, 0.4)
    lib.block(p, wall, (2.2, 1.0, 6.8), (3.0, 1.8, 8.6))
    return p


@piece("FoldedTower")
def folded_tower():
    """A downtown tower of pale concrete whose walls fold out in square-fronted bays all the way up, over a dark ground floor, with a stepped top."""
    p = lib.Prop("GB_FoldedTower_01")
    wall, storey, low = "laminate", 3.9, 9.0
    lobby = Block(p, rect(24.0, 24.0))
    for side in lobby.sides:
        side.grid(BLACK, (0.0, low), bays(0.3, 23.7, 5, 3.9), [(0.3, 7.6)], 0.4)
    folded(p, wall, 12.4, (low, 21), storey).lid(wall, low - 0.4, up=False)
    folded(p, wall, 9.6, (low + storey * 21, 8), storey)
    top = low + storey * 29 + 0.9
    crown = Block(p, rect(13.0, 13.0))
    for side in crown.sides:
        side.wall(SLATE, top, top + 4.5)
    crown.parapet(SLATE, top + 3.9, 0.6, TAR)
    kit.mast(p, (0.0, 0.0), top + 3.9, 12.0)
    return p


def folded(p, wall, half, rise, storey):
    """One stage of the folded tower: three bays a side, a pane on every flat face and storey, the slanting faces left solid."""
    low, count = rise
    share, out = 2 * half / 3, 1.1
    edge = [q for k in range(3) for q in ((share * k, 0.0), (share * k + share * 0.3, 0.0), (share * k + share * 0.42, out), (share * (k + 1) - share * 0.12, out))]
    points = []
    for turn in range(4):
        points += kit.turn([(-half + u, -half - o) for u, o in edge], (0.0, 0.0), turn * pi / 2)
    block = Block(p, points)
    top = low + storey * count + 0.9
    for k, side in enumerate(block.sides):
        if k % 2:
            side.wall(wall, low - 0.4, top)
            continue
        for floor in range(count + 1):
            z = low + storey * floor
            side.quad(wall, (0.0, side.wide), (z - 0.4, z + 1.0 if floor < count else top))
            if floor < count:
                side.pane((0.0, side.wide), (z + 1.0, z + storey - 0.4))
    block.lid(TAR, top)
    return block


# ===== Las Vegas ==================================================================================================

def arc(centre, radius, start, end, n):
    return [(centre[0] + radius * cos(radians(start + (end - start) * k / n)), centre[1] + radius * sin(radians(start + (end - start) * k / n))) for k in range(n + 1)]


def glass_strip(colours, up, storey, sides):
    """Bands of pane and spandrel round a curved tower, one pane to a facet and storey, with a fin between facets."""
    band, fin = colours
    low, high = up
    count = round((high - low) / storey)
    for side in sides:
        for k in range(count):
            z = low + storey * k
            side.quad(band, (0.0, side.wide), (z, z + 0.9))
            side.pane((0.05, side.wide), (z + 0.9, z + storey))
        side.slab(fin, (0.0, 0.16), up, 0.25, 0.0, "lr")


@piece("CasinoCrescent")
def casino_crescent():
    """A casino resort: a curved tower of blue and white bands, thirty-odd storeys, over a low casino, with a lit drive-up canopy and its lamps."""
    p = lib.Prop("GB_CasinoCrescent_01")
    wall, band = "label_white", "siding_blue"
    centre = (0.0, 52.0)
    outer, inner = arc(centre, 54.0, 244, 296, 12), arc(centre, 37.0, 296, 244, 8)
    body = Block(p, outer + inner)
    low, top = 12.0, 12.0 + 3.1 * 34
    glass_strip((band, LINEN), (low, top), 3.1, [s for s in body.sides if s.wide > 2.5 and s.wide < 10.0])
    for side in body.sides:
        if side.wide >= 10.0:                                                # the two blank ends
            side.wall(wall, low, top)
            side.slab(GOLD, (side.wide * 0.4, side.wide * 0.6), (low, top), 0.3, 0.0, "lr")
        side.wall(wall, top, top + 6.0)
    body.ledge(GOLD, top + 0.2, 0.6, 0.5)
    body.ledge(GOLD, top + 5.4, 0.6, 0.7)
    body.ring(wall, [(0.0, top + 6.0), (-0.4, top + 6.0), (-0.4, top + 5.0)])
    body.lid(TAR, top + 5.0, -0.4)
    casino = Block(p, [(-36.0, -10.0), (36.0, -10.0), (36.0, 26.0), (-36.0, 26.0)])
    front, right, back, left = casino.sides
    front.grid(wall, (0.0, 12.0), bays(1.0, 71.0, 14, 3.2), [(0.4, 6.4)], 0.8, bars=(GOLD, "post"))
    for side in (right, back, left):
        side.wall(wall, 0.0, 12.0)
    for side in casino.sides:
        for a, b in bays(0.5, side.wide - 0.5, round(side.wide / 5), 0.9):
            side.slab(LINEN, (a, b), (0.0, 10.0), 0.4, 0.0, "lr")
    casino.cornice(LINEN, 9.8, 1.5, 1.2)
    casino.ring(WARM, [(1.25, 10.9), (1.25, 11.15)])
    casino.parapet(wall, 11.0, 1.0, ROOF, over=0.1)
    canopy(front, (24.0, 48.0))
    for x, y in ((-24.0, 12.0), (24.0, 12.0), (-16.0, 21.0), (16.0, 21.0)):
        kit.cooler(p, (x, y), 11.0, (4.0, 7.0, 2.6))
    return p


def canopy(front, across):
    """A drive-up canopy: a deep roof on fat columns with rows of lamps under it and round its edge."""
    u0, u1 = across
    front.box(LINEN, across, (6.8, 8.8), 15.0)
    for k, v in enumerate((7.0, 8.45)):
        front.slab(WARM if k else AMBER, (u0 + 0.3, u1 - 0.3), (v, v + 0.18), 15.1, 15.0)
    front.face(WARM, [(u0 + 1.0, 6.77, 1.5), (u1 - 1.0, 6.77, 1.5), (u1 - 1.0, 6.77, 14.0), (u0 + 1.0, 6.77, 14.0)])
    for u in (u0 + 1.2, u0 + 8.4, u1 - 8.4, u1 - 1.2):
        front.column(LINEN, u, (0.0, 6.8), 0.75, 13.6, 10)
    kit.word(front, GOLD, "CASINO", (u0 + u1) / 2 - 8.5, 9.0, 3.6, 14.6, 14.2, free=True)
    front.box(DARK, (u0 + 2.0, u1 - 2.0), (8.8, 9.0), 14.7, 14.1)


@piece("CasinoTriTower")
def casino_tri_tower():
    """A hotel of the 1990s in three wings round a middle core, pale with rows of rooms, a colonnade below and a gold crown with lit letters."""
    p = lib.Prop("GB_CasinoTriTower_01")
    wall, trim = "wallpaper", WHITE
    reach, half, mid = 31.0, 7.5, 9.0
    points = []
    for k in range(3):
        points += [(x, y + 6.0) for x, y in kit.turn([(-half, -reach), (half, -reach), (half, -mid)], (0.0, 0.0), k * 2 * pi / 3)]   # the podium is what stands on the lot
    body = Block(p, points)
    low, storey, count = 9.0, 3.05, 28
    top = low + storey * count
    for side in body.sides:
        wide = side.wide
        if wide > 16.0:
            side.grid(wall, (low, top), bays(0.6, wide - 0.6, 5, 2.9), storeys(low, count, storey, 0.75, 1.75), 0.25)
        elif wide > 10.0:
            side.wall(wall, low, top)
            side.grid(trim, (low, top), [(5.9, 9.1)], storeys(low, count // 2, storey * 2, 0.5, 4.6), 0.1, span=(5.0, 10.0), out=0.3)
            for u, a, b in ((5.0, 0.0, 0.3), (10.0, 0.3, 0.0)):              # its two cheeks
                side.face(trim, [(u, low, a), (u, low, b), (u, top, b), (u, top, a)])
        else:
            side.wall(wall, low, top)
        side.wall(GOLD, top, top + 4.5)
    for z in (low + storey * 6 - 0.2, low + storey * 22 - 0.2):
        body.ledge(trim, z, 0.5, 0.3)
    body.cornice(trim, top - 0.3, 1.2, 1.0)
    body.cornice(trim, top + 3.8, 0.9, 0.7)
    body.lid(TAR, top + 4.7)
    front = body.sides[0]
    kit.word(front, WARM, "HOTEL", 1.6, top + 1.1, 2.6, 0.5, 0.0)
    podium = Block(p, rect(60.0, 56.0))
    for side in podium.sides:
        n = round(side.wide / 7.5)
        side.grid(wall, (0.0, low + 0.8), bays(0.5, side.wide - 0.5, n, 4.6), [(0.3, 5.4)], 0.9)
    podium.cornice(trim, 7.6, 1.2, 1.0)
    podium.parapet(wall, 8.9, 0.9, ROOF, over=0.1)
    for a, b in bays(0.5, 59.5, 8, 4.6):
        podium.sides[0].slab(GREEN, (a - 0.2, b + 0.2), (5.5, 6.5), 1.0)
    for x, y in ((-22.0, 20.0), (22.0, 20.0), (0.0, 24.0), (-22.0, -20.0), (22.0, -20.0)):
        kit.cooler(p, (x, y), 8.9, (4.0, 7.0, 2.4))
    p.box(TAR, (0, 6.0, top + 6.2), (9.0, 9.0, 3.0))
    return p


@piece("NeonCasino")
def neon_casino():
    """An old downtown gambling hall: a low front covered in rows of lamps and neon tubes, a wrapped corner sign and a canopy of bulbs."""
    p, body = building("GB_NeonCasino_01", rect(22.0, 26.0))
    wall = "flannel"
    front, right, back, left = body.sides
    front.grid(GOLD, (0.0, 4.2), bays(0.3, 21.7, 7, 2.5), [(0.1, 3.5)], 0.6, fill=lambda i, j: DARK if i in (2, 4) else None)
    front.slab(NAVY, (0.0, 22.0), (4.2, 14.95), 0.5)
    front.box(GOLD, (-0.2, 22.2), (4.2, 5.4), 3.2)
    for k, paint in enumerate((WARM, AMBER)):
        front.slab(paint, (0.0, 22.0), (4.4 + 0.5 * k, 4.65 + 0.5 * k), 3.3, 3.2)
    front.face(WARM, [(0.3, 4.17, 0.4), (21.7, 4.17, 0.4), (21.7, 4.17, 3.0), (0.3, 4.17, 3.0)])
    for k in range(6):                                                       # tubes that rise and fall towards the middle
        rise = 1.15 * k
        colour = (CYAN, "glow_red", VIOLET)[k % 3]
        pts = [(0.6, 6.2 + rise * 0.45), (7.0, 6.2 + rise), (11.0, 7.4 + rise), (15.0, 6.2 + rise), (21.4, 6.2 + rise * 0.45)]
        for a, b in zip(pts, pts[1:]):
            front.beam(colour, (*a, 0.62), (*b, 0.62), 0.12, 4)
    kit.word(front, WARM, "CASINO", 5.5, 8.6, 2.3, 1.0, 0.5)
    front.slab("glow_red", (4.9, 18.3), (8.25, 8.37), 0.9, 0.5)
    for a, b in bays(0.4, 21.6, 22, 0.3):
        for z in (14.3, 5.75):
            front.slab(WARM, (a, b), (z, z + 0.3), 0.66, 0.5)
    front.box(GOLD, (17.9, 20.9), (6.4, 24.0), 2.6, -0.4)                    # the upright sign at the corner
    front.slab("glow_red", (18.2, 20.6), (6.7, 23.7), 2.66, 2.6, "")
    kit.word(front, WARM, "SLOTS", 18.55, 20.3, 2.4, 2.9, 2.66, upright=True)
    for s, u in ((-1, 17.9), (1, 20.9)):
        for k in range(14):
            front.box(WARM, tuple(sorted((u, u + s * 0.08))), (6.8 + 1.2 * k, 7.1 + 1.2 * k), 2.4, 2.1)
    star(front, 19.4, 25.6)
    for side in (right, left):
        side.wall(wall, 0.0, 15.0)
        side.slab(GOLD, (0.0, side.wide), (14.0, 14.5), 0.15)
    back.grid(wall, (0.0, 15.0), bays(1.0, 21.0, 6, 1.5), [(6.0, 7.8), (10.0, 11.8)], 0.2)
    body.parapet(wall, 14.2, 0.8, cap=GOLD)
    for x, y in ((-5.0, 4.0), (4.0, 6.0)):
        kit.cooler(p, (x, y), 14.2, (3.0, 5.0, 2.0))
    return p


def star(side, u, v, size=1.7):
    """A star of eight points on top of a sign."""
    outline = [(size * (1.0 if k % 2 == 0 else 0.42) * cos(pi * k / 8 + pi / 2), size * (1.0 if k % 2 == 0 else 0.42) * sin(pi * k / 8 + pi / 2)) for k in range(16)]
    lib.skin(side.p, AMBER, [[side.at(u + a, v + b, out) for a, b in outline] for out in (0.9, 1.3)])


def motel_door(i, j):
    """Every other opening of the motel is a door, orange and yellow in turn."""
    paints = ("paint_yellow", "food_orange")
    return paints[(i // 2 + j) % 2] if i % 2 else None


@piece("DesertMotel")
def desert_motel():
    """A two-storey motel of the 1950s: doors along open galleries, a folded-plate office with a slanting roof, and a tall sign with an arrow."""
    p, body = building("GB_DesertMotel_01", rect(27.0, 7.0, 1.5, 3.0))
    wall, trim = "tile_blue", WHITE
    front, right, back, left = body.sides
    doors = [c for k in range(6) for c in ((0.5 + 4.5 * k, 2.9 + 4.5 * k), (3.3 + 4.5 * k, 4.25 + 4.5 * k))]
    front.grid(wall, (0.0, 5.9), doors, [(0.15, 2.2), (3.05, 5.1)], 0.12, fill=motel_door)
    front.box(CONCRETE, (0.0, 27.0), (2.7, 2.9), 1.5)
    front.railing(trim, (0.0, 27.0), 2.9, 1.55, 1.0, posts=25, bars=2)
    for k in range(7):
        u = 0.1 + 26.8 * k / 6
        front.box(trim, (u - 0.08, u + 0.08), (0.0, 5.9), 1.6, 1.44)
    lib.block(p, trim, (-12.5, -2.4, 5.9), (15.4, 6.9, 6.2))
    lib.block(p, ROOF, (-12.2, -2.1, 6.2), (15.1, 6.6, 6.25))
    for side in (right, left):
        side.wall(wall, 0.0, 5.9)
    back.grid(wall, (0.0, 5.9), bays(0.5, 26.5, 6, 0.9), [(1.5, 2.1), (4.3, 4.9)], 0.1)
    kit.steps(right, CONCRETE, (0.2, 1.4), 10, 0.29, 0.28, 0.0, 2.9)
    office = Block(p, [(-15.0, -9.0), (-8.0, -9.0), (-8.0, -2.6), (-15.0, -2.6)])
    for side, n in zip(office.sides, (3, 3, 3, 3)):
        side.grid(trim, (0.0, 3.0), bays(0.1, side.wide - 0.1, n, side.wide / n - 0.25), [(0.25, 2.8)], 0.12)
    lib.skin(p, "food_orange", [[(x, y, z) for y, z in ((-10.6, 4.9), (-10.6, 5.15), (-1.9, 3.15), (-1.9, 2.95))] for x in (-16.0, -7.0)])
    lib.block(p, trim, (-15.0, -9.0, 3.0), (-8.0, -8.85, 4.5))
    for x in (-15.0, -8.15):
        lib.skin(p, trim, [[(x + dx, y, z) for y, z in ((-8.9, 3.0), (-8.9, 4.5), (-2.6, 3.1), (-2.6, 3.0))] for dx in (0.0, 0.15)])
    motel_sign(p)
    return p


def motel_sign(p):
    """The roadside sign: two posts, a lit word down the front, a round top and an arrow of bulbs pointing in."""
    sign = Block(p, rect(3.0, 0.7, -3.2, -9.0)).sides[0]
    for u in (0.6, 2.4):
        sign.box(STEEL, (u - 0.1, u + 0.1), (0.0, 9.0), -0.25, -0.45)
    sign.box("trailer_teal", (-0.3, 3.3), (3.3, 5.0), 0.0, -0.7)
    sign.box(RED, (0.7, 2.3), (5.0, 11.0), 0.0, -0.7)
    for back in (False, True):
        face = Block(p, rect(3.0, 0.7, -3.2, -9.0)).sides[2 if back else 0]
        kit.word(face, WARM, "MOTEL", 1.05, 9.9, 0.85, 0.12, 0.0, upright=True)
        face.slab("glow_cyan", (0.1, 2.9), (3.75, 3.87), 0.08)
        face.slab("glow_cyan", (0.1, 2.9), (4.4, 4.52), 0.08)
    lib.skin(p, "food_orange", [[sign.at(1.5 + 1.1 * cos(2 * pi * k / 10), 11.6 + 1.1 * sin(2 * pi * k / 10), out) for k in range(10)] for out in (-0.6, -0.1)])
    for a, b in (((3.9, 8.0), (3.9, 5.6)), ((3.9, 5.6), (4.5, 6.3)), ((3.9, 5.6), (3.3, 6.3)), ((2.2, 9.0), (3.9, 8.0))):
        sign.beam(AMBER, (*a, -0.35), (*b, -0.35), 0.12, 4)


@piece("WeddingChapel")
def wedding_chapel():
    """A little white roadside chapel: a steep roof, a belfry, a picket fence, a lit heart over the door and a neon edge on the gable."""
    p, body = building("GB_WeddingChapel_01", rect(7.0, 11.0, 0.0, 1.0))
    wall, trim = "label_white", WHITE
    front, right, back, left = body.sides
    front.grid(wall, (0.0, 3.4), [(0.7, 1.6), (2.7, 4.3), (5.4, 6.3)], [(0.15, 2.7)], 0.12, fill=lambda i, j: PINK if i == 1 else None, bars=CROSS)
    front.frames(PINK, [(0.7, 1.6), (2.7, 4.3), (5.4, 6.3)], (0.15, 2.7), 0.12, 0.06)
    for side in (right, left):
        side.grid(wall, (0.0, 3.4), bays(0.6, 10.4, 4, 1.0), [(0.9, 2.7)], 0.12, bars=CROSS)
        side.frames(PINK, bays(0.6, 10.4, 4, 1.0), (0.9, 2.7), 0.1, 0.05)
    back.wall(wall, 0.0, 3.4)
    kit.gable_roof(p, "trailer_teal", (7.0, 11.0), 3.4, 4.0, 0.45, wall=wall, centre=(0.0, 1.0))
    for s in (-1, 1):
        front.beam(PINK, (3.5 + s * 3.9, 3.05, 0.5), (3.5, 7.5, 0.5), 0.07, 4)
        front.beam(VIOLET, (3.5 + s * 3.5, 3.25, 0.52), (3.5, 7.2, 0.52), 0.06, 4)
    heart = [(0.0, -0.75), (0.62, -0.05), (0.7, 0.35), (0.42, 0.62), (0.12, 0.55), (0.0, 0.32), (-0.12, 0.55), (-0.42, 0.62), (-0.7, 0.35), (-0.62, -0.05)]
    lib.skin(p, "glow_red", [[front.at(3.5 + a * 1.15, 4.75 + b * 1.15, out) for a, b in heart] for out in (0.0, 0.2)])
    bell = Block(p, rect(1.5, 1.5, 0.0, -2.6))
    for side in bell.sides:
        side.grid(wall, (6.0, 9.2), [(0.3, 1.2)], [(7.6, 8.9)], 0.2, fill=kit.only("", (0, 0)))
        for across, up in (((0.0, 0.3), (7.55, 9.2)), ((1.2, 1.5), (7.55, 9.2)), ((0.3, 1.2), (8.9, 9.2))):      # the inside of the belfry
            (a, b), (low, high) = across, up
            side.face(wall, [(b, low, -0.2), (a, low, -0.2), (a, high, -0.2), (b, high, -0.2)])
    bell.ledge(trim, 9.1, 0.2, 0.15)
    bell.lid(trim, 7.55)
    bell.ring("trailer_teal", [(0.15, 9.3), (-0.7, 11.8)])
    bell.lid("trailer_teal", 11.8, -0.7)
    lib.lathe(p, GOLD, [(8.2, 0.34), (8.35, 0.28), (8.8, 0.17), (8.97, 0.05)], centre=(0.0, -2.6), n=8)
    lib.rod(p, DARK, (-0.57, -2.6, 8.98), (0.57, -2.6, 8.98), 0.05, n=4)
    front.slab(GREY, (2.3, 4.7), (0.0, 0.15), 1.2, 0.0, "lrt")
    for s in (-1, 1):                                                        # the picket fence
        for k in range(9):
            p.box(trim, (s * (1.5 + 0.36 * k), -6.4, 0.45), (0.14, 0.05, 0.9))
        for z in (0.3, 0.7):
            p.box(trim, (s * 2.95, -6.36, z), (3.2, 0.05, 0.08))
    return p


def sign_face(side):
    """One face of the pylon: a reader board, a screen with a round sun on it, the word and two rows of lamps."""
    side.slab(DARK, (0.6, 7.8), (2.2, 6.2), 0.15)
    for k in range(4):
        side.slab(WARM, (1.0, 7.4 - 0.8 * (k % 2)), (2.65 + 0.85 * k, 3.05 + 0.85 * k), 0.2, 0.15, "")
    side.slab(DARK, (0.6, 7.8), (7.2, 21.0), 0.15)
    side.quad("screen", (0.9, 7.5), (7.5, 20.7), 0.2)
    for k, (paint, u0, u1, v0, v1) in enumerate((("glow_violet", 0.9, 7.5, 7.5, 12.0), ("glow_cyan", 0.9, 7.5, 12.0, 14.2), (AMBER, 1.7, 6.7, 14.9, 19.9))):
        side.quad(paint, (u0, u1), (v0, v1), 0.24 + 0.02 * k)
    lib.skin(side.p, "glow_red", [[side.at(4.2 + 1.9 * cos(2 * pi * k / 12), 17.4 + 1.9 * sin(2 * pi * k / 12), out) for k in range(12)] for out in (0.2, 0.34)])
    kit.word(side, WARM, "CASINO", 1.0, 22.6, 1.35, 0.3, 0.0)
    for a, b in bays(0.1, 8.3, 14, 0.24):
        for z in (21.5, 26.2):
            side.slab(WARM, (a, b), (z, z + 0.24), 0.05, 0.0, "")


@piece("StripSign")
def strip_sign():
    """The pylon in front of a casino: a tall frame round a big screen, a lit crest on top, a reader board below."""
    p = lib.Prop("GB_StripSign_01")
    base = Block(p, rect(9.0, 3.0))
    base.ring(STONE, [(0.6, 0.0), (0.6, 0.9), (0.0, 0.9)])
    base.lid(STONE, 0.9)
    frame = Block(p, rect(8.4, 1.8))
    for side in frame.sides:
        side.wall(GOLD, 0.9, 27.0)
    frame.lid(GOLD, 27.0)
    for side in (frame.sides[0], frame.sides[2]):
        sign_face(side)
    for s in (-1, 1):                                                        # the crest: two wings and a star
        for k in range(4):
            outline = [(s * 0.3, 27.0), (s * (4.2 - 0.8 * k), 27.4 + 0.9 * k), (s * (3.9 - 0.8 * k), 28.2 + 0.9 * k), (s * 0.3, 28.6 + 0.7 * k)]
            lib.skin(p, "glow_red" if k % 2 else AMBER, [[(x, y, z) for x, z in outline] for y in (-0.5 + 0.1 * k, 0.5 - 0.1 * k)])
    spark = [(1.9 * (1.0 if k % 2 == 0 else 0.4) * cos(pi * k / 5 + pi / 2), 31.3 + 1.9 * (1.0 if k % 2 == 0 else 0.4) * sin(pi * k / 5 + pi / 2)) for k in range(10)]
    lib.skin(p, WARM, [[(x, y, z) for x, z in spark] for y in (-0.55, 0.55)])
    return p


if __name__ == "__main__":
    lib.run(PIECES, "City")
