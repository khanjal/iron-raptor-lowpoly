"""A small town's main street as shells: a bakery, a hardware store, a bookshop, a corner pharmacy, a cinema, a bank, a post office and a white church,
and light versions of four of the library's houses for the streets behind.

Run:  blender --python art/scripts/town_street.py
Sizes and parts are in docs/assets/briefs/city-buildings.md; how a wall is made is in facade_kit.py. Shops say what they sell with a shape (a loaf, a
hammer, an open book), not with a name.
"""

import sys
from math import cos, pi, radians, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import facade_kit as kit
from facade_kit import (BLACK, BLUE, BRICK, CONCRETE, CREAM, DARK, GREEN, GREY, PANE, RED, STEEL, STONE, TAR, WARM, WHITE, WOOD, Block, bays, brackets,
                        building, rect)
from mathutils import Vector

PIECES, piece = lib.registry()
SASH = (WHITE, "rail")
NAVY = "navy"
GAP_OVER = 0.03                                                              # a pane that lies on a panel stands this far off it


def storefront(side, colour, across, door, top=3.1, trim=WHITE, leaf=WOOD, depth=0.18, lights=2):
    """An old shopfront: panelled bulkheads, big display windows with a row of small panes over them, and the door set back between them.

    across = the whole front, door = the doorway's two sides; `lights` posts cut each display window."""
    u0, u1 = across
    a, b = door
    for lo, hi in ((u0, a), (b, u1)):
        if hi - lo < 1.2:
            side.wall(colour, 0.0, top, (lo, hi))
            continue
        pane = [(lo + 0.16, hi - 0.16)]
        side.grid(colour, (0.0, top), pane, [(0.6, 2.25), (2.37, top - 0.15)], depth, span=(lo, hi))
        p0, p1 = pane[0]
        side.slab(trim, (p0 - 0.06, p1 + 0.06), (0.52, 0.6), 0.07)
        for k in range(1, lights + 1):
            u = p0 + (p1 - p0) * k / (lights + 1)
            side.slab(trim, (u - 0.03, u + 0.03), (0.6, 2.25), -depth + 0.1, -depth, "lr")
        for k in range(1, 2 * lights + 2):
            u = p0 + (p1 - p0) * k / (2 * lights + 2)
            side.slab(trim, (u - 0.02, u + 0.02), (2.37, top - 0.15), -depth + 0.1, -depth, "lr")
        for s0, s1 in bays(p0, p1, lights + 1, (p1 - p0) / (lights + 1) - 0.14):
            side.slab(trim, (s0, s1), (0.14, 0.44), 0.03)
    back = -0.9                                                              # the recess of the door, with glazed cheeks
    side.opening((a, b), (0.0, 2.2), back, leaf)
    side.slab(colour, (a, b), (2.2, top), 0.0, back, "b")
    side.pane((a + 0.12, b - 0.12), (2.34, top - 0.2), GAP_OVER)
    for u, turn in ((a, 1), (b, -1)):
        side.face(colour, [(u, 0.0, 0.0), (u, 0.0, back), (u, 2.2, back), (u, 2.2, 0.0)][::turn])
    side.slab(CONCRETE, (a - 0.1, b + 0.1), (0.0, 0.05), 0.25, back, "lrt")
    side.slab("gold", (b - 0.24, b - 0.18), (0.85, 1.25), back + 0.08, back, "lrtb")


def fascia(side, colour, across, low, high, trim=WHITE, out=0.16):
    """The sign board over a shopfront: a plain panel in a frame under a small cornice."""
    u0, u1 = across
    side.slab(colour, across, (low, high), out)
    side.slab(trim, (u0 - 0.05, u1 + 0.05), (high, high + 0.14), out + 0.16)
    side.slab(trim, (u0, u1), (low - 0.08, low), out + 0.05)


def sashes(side, wall, up, cols, rows, trim=STONE, hood=0.1, bars=SASH, depth=0.16):
    """A brick wall with sash windows: a lintel and a sill of stone on each."""
    side.grid(wall, up, cols, rows, depth, bars=bars)
    for low, high in rows:
        side.heads(trim, cols, high, high + 0.22, hood, 0.1)
        side.heads(trim, cols, low - 0.1, low, hood + 0.04, 0.08)


def cornice(side, colour, z, n, tall=0.75, out=0.55):
    """A pressed-metal cornice along one front: frieze, brackets, crown."""
    wide = side.wide
    side.slab(colour, (0.0, wide), (z, z + tall * 0.6), 0.12)
    side.slab(colour, (0.0, wide), (z - 0.08, z), 0.2)
    brackets(side, colour, n, z + tall * 0.1, tall * 0.5, out * 0.8, 0.13)
    side.slab(colour, (0.0, wide), (z + tall * 0.6, z + tall), out, -0.25)


def hanging_sign(side, u, v, paint, half=(0.55, 0.42)):
    """An arm with two hooks and a board at right angles to the wall; returns a placement for what is drawn on it: (out, up, across)."""
    reach = half[0] * 2 + 0.25
    side.beam(BLACK, (u, v, 0.0), (u, v, reach), 0.03, 4)
    side.beam(BLACK, (u, v - 0.45, 0.0), (u, v, 0.55), 0.02, 4)
    mid = v - 0.12 - half[1]
    for off in (0.35, reach - 0.25):
        side.beam(BLACK, (u, v, off), (u, v - 0.34, off), 0.012)
    if paint:
        side.box(paint, (u - 0.04, u + 0.04), (mid - half[1], mid + half[1]), reach - 0.05, reach - 0.05 - half[0] * 2)
    centre = reach - 0.05 - half[0]
    return lambda a, b, c=0.0: side.at(u + c, mid + b, centre + a)


def shape(p, colour, place, outline, thick):
    """A flat figure on a hanging sign, showing on both its faces."""
    lib.skin(p, colour, [[place(a, b, c) for a, b in outline] for c in (-thick, thick)])


def oval(w, h, n=10, cx=0.0, cy=0.0):
    return [(cx + w * cos(2 * pi * k / n), cy + h * sin(2 * pi * k / n)) for k in range(n)]


def plain_back(block, wall, top, rows, sides=(1, 3)):
    """The rest of a shop: blank walls to the neighbours and a back with a door and a few windows."""
    for k in sides:
        block.sides[k].wall(wall, 0.0, top)
    back = block.sides[2]
    cols = bays(0.4, back.wide - 0.4, 3, 1.0)
    back.grid(wall, (0.0, top), cols, rows, 0.15, bars=SASH)
    back.slab(WOOD, (cols[1][1] + 0.3, cols[1][1] + 1.25), (0.0, 2.1), 0.06)


@piece("Bakery")
def bakery():
    """Two storeys of cream brick, a striped awning, a loaf on the hanging sign and an oven flue at the back."""
    p, body = building("GB_Bakery_01", rect(7.0, 13.0))
    wall, paint = CREAM, "trailer_teal"
    front = body.sides[0]
    storefront(front, paint, (0.0, 7.0), (2.95, 4.05), leaf=paint)
    fascia(front, paint, (0.0, 7.0), 3.15, 3.75)
    for u in (2.5, 3.5, 4.5):                                  # three loaves on the board
        front.p.loft_rings("crust", [[front.at(u + x * f, 3.45 + y * f, out) for x, y in oval(0.36, 0.17, 8)] for out, f in ((0.15, 1.0), (0.22, 0.95), (0.26, 0.6))])
        front.slab("dough", (u - 0.03, u + 0.03), (3.38, 3.54), 0.275, 0.2)
    front.awning(RED, (0.15, 6.85), 3.12, 0.75, 1.35, stripes=WHITE)
    cols = bays(0.4, 6.6, 3, 1.05)
    sashes(front, wall, (3.1, 7.6), cols, [(4.6, 6.35)], BRICK, bars=(WHITE, "cross"))
    for a, b in cols:                                                        # flower boxes
        front.box(WOOD, (a, b), (4.28, 4.5), 0.34, 0.04)
        front.box("plant_green", (a + 0.04, b - 0.04), (4.5, 4.66), 0.32, 0.06)
        for k in range(4):
            front.box("berry_red" if k % 2 else "pink", (a + 0.1 + 0.24 * k, a + 0.22 + 0.24 * k), (4.62, 4.76), 0.3, 0.14)
    cornice(front, paint, 6.95, 8)
    front.slab(wall, (2.3, 4.7), (7.6, 8.25), 0.0, -0.3, "lrtk")                     # a raised middle on the parapet
    front.slab(paint, (2.2, 4.8), (8.25, 8.38), 0.1, -0.4)
    plain_back(body, wall, 7.6, [(4.3, 5.8)])
    body.parapet(wall, 7.1, 0.5, cap=paint)
    place = hanging_sign(front, 6.6, 5.4, None)
    shape(p, "crust", place, oval(0.55, 0.3, 12), 0.09)
    for a in (-0.24, 0.0, 0.24):
        shape(p, "dough", place, [(a - 0.09, -0.16), (a - 0.03, -0.16), (a + 0.09, 0.16), (a + 0.03, 0.16)], 0.105)
    lib.block(p, BRICK, (1.9, 4.4, 7.1), (2.9, 5.4, 9.8))
    lib.lathe(p, STEEL, [(9.8, 0.2), (10.5, 0.2)], centre=(2.4, 4.9), n=8)
    lib.lathe(p, STEEL, [(10.55, 0.34), (10.75, 0.05)], centre=(2.4, 4.9), n=8)
    kit.cooler(p, (-1.6, 1.5), 7.1, (1.6, 2.2, 1.1))
    return p


@piece("HardwareStore")
def hardware_store():
    """A wide brick store, two storeys with a stepped top, green shopfronts either side of the door, and a hammer on the sign."""
    p, body = building("GB_HardwareStore_01", rect(9.0, 14.0))
    wall, paint = BRICK, GREEN
    front = body.sides[0]
    storefront(front, paint, (0.0, 9.0), (3.9, 5.1), trim="paint_yellow", leaf=paint, lights=2)
    fascia(front, paint, (0.0, 9.0), 3.15, 3.95, "paint_yellow")
    front.awning(GREEN, (0.15, 3.75), 3.05, 0.65, 1.2)
    front.awning(GREEN, (5.25, 8.85), 3.05, 0.65, 1.2)
    cols = bays(0.4, 8.6, 4, 1.05)
    sashes(front, wall, (3.1, 7.9), cols, [(4.75, 6.5)])
    front.slab(STONE, (0.0, 9.0), (7.0, 7.2), 0.1)
    for u0, u1, z in ((0.0, 9.0, 7.9), (1.6, 7.4, 8.5), (3.0, 6.0, 9.1)):    # the stepped parapet with its stone coping
        front.slab(wall, (u0, u1), (z - 0.6, z), 0.0, -0.3, "lr")
        front.slab(STONE, (u0 - 0.05, u1 + 0.05), (z, z + 0.14), 0.08, -0.38)
        front.face(wall, [(u1, z - 0.6, -0.3), (u0, z - 0.6, -0.3), (u0, z, -0.3), (u1, z, -0.3)])
    front.slab(STONE, (3.8, 5.2), (8.2, 8.7), 0.06)
    hammer(front, 4.5, 3.55)
    plain_back(body, wall, 7.9, [(4.6, 6.1)])
    body.parapet(wall, 7.2, 0.7, cap=STONE)
    place = hanging_sign(front, 8.6, 5.6, "paint_yellow", (0.5, 0.5))
    shape(p, WOOD, place, [(-0.07, -0.4), (0.07, -0.4), (0.07, 0.2), (-0.07, 0.2)], 0.06)
    shape(p, DARK, place, [(-0.32, 0.18), (-0.1, 0.14), (0.26, 0.14), (0.26, 0.38), (-0.1, 0.38)], 0.07)
    kit.cooler(p, (2.0, 2.5), 7.2, (1.8, 2.6, 1.2))
    lib.block(p, wall, (-3.6, 3.0, 7.2), (-2.8, 3.9, 9.6))
    return p


def hammer(side, u, v):
    """A hammer and a wrench crossed on a sign board."""
    c, d = cos(radians(40)), sin(radians(40))
    for turn, colour in ((1, WOOD), (-1, STEEL)):
        depth = 0.2 if turn > 0 else 0.225
        bar = [(-0.5, -0.05), (0.4, -0.05), (0.4, 0.05), (-0.5, 0.05)]
        head = [(0.34, -0.2), (0.52, -0.2), (0.52, 0.17), (0.34, 0.17)] if turn > 0 else [(0.36, -0.12), (0.58, -0.12), (0.5, 0.0), (0.58, 0.12), (0.36, 0.12)]
        for paint, outline, more in ((colour, bar, 0.0), (DARK if turn > 0 else STEEL, head, 0.02)):
            lib.skin(side.p, paint, [[side.at(u + turn * (a * c - b * d), v + a * d + b * c, out) for a, b in outline] for out in (0.15, depth + more)])


@piece("Bookshop")
def bookshop():
    """A narrow house of three storeys: a blue wooden shopfront, a bay window above it, and an open book for a sign."""
    p, body = building("GB_Bookshop_01", rect(6.0, 12.5, 0.0, 0.2))
    wall, paint = "flannel", NAVY
    front = body.sides[0]
    storefront(front, paint, (0.0, 6.0), (4.1, 5.1), trim="horn_cream", leaf="book_red", lights=3)
    fascia(front, paint, (0.0, 6.0), 3.15, 3.7, "horn_cream")
    front.grid(wall, (3.1, 10.2), [(0.75, 1.75), (4.25, 5.25)], [(4.55, 6.25), (7.5, 9.1)], 0.16, bars=SASH)
    for low, high in ((4.55, 6.25), (7.5, 9.1)):
        cols = [(0.75, 1.75), (4.25, 5.25)]
        front.heads("horn_cream", cols, high, high + 0.25, 0.12, 0.12)
        front.heads("horn_cream", cols, low - 0.1, low, 0.14, 0.08)
    y0 = front.a.y
    bay = Block(p, [(-0.95, y0), (-0.55, y0 - 0.75), (0.55, y0 - 0.75), (0.95, y0)])
    for side in bay.sides[:3]:                                               # the bay: panels below, panes round three sides, a lead roof
        side.grid(paint, (3.95, 9.4), [(0.1, side.wide - 0.1)], [(4.65, 6.3), (7.5, 9.1)], 0.08, bars=("horn_cream", "rail"))
        side.slab("horn_cream", (0.1, side.wide - 0.1), (6.55, 7.3), 0.03)
    bay.ring("horn_cream", [(0.0, 9.3), (0.14, 9.3), (0.14, 9.5), (0.0, 9.5)])
    bay.ring(TAR, [(0.05, 9.5), (-0.3, 9.95)])
    bay.lid(TAR, 9.95, -0.3)
    bay.lid(paint, 3.95, up=False)
    cornice(front, "horn_cream", 9.65, 9)
    plain_back(body, wall, 10.2, [(4.3, 5.8), (7.4, 8.9)])
    body.parapet(wall, 9.7, 0.5, cap="horn_cream")
    place = hanging_sign(front, 0.35, 4.6, None, (0.5, 0.35))
    for s in (-1, 1):                                                        # the open book: two leaning blocks of pages in a red cover
        shape(p, "book_red", place, [(0.0, -0.32), (s * 0.5, -0.2), (s * 0.5, 0.28), (0.0, 0.16)][::s], 0.05)
        shape(p, "paper", place, [(s * 0.03, -0.24), (s * 0.45, -0.14), (s * 0.45, 0.24), (s * 0.03, 0.14)][::s], 0.075)
    lib.block(p, wall, (1.9, 2.0, 9.7), (2.6, 3.4, 11.8))
    for y in (2.35, 3.05):
        lib.lathe(p, "terracotta", [(11.8, 0.14), (12.2, 0.11)], centre=(2.25, y), n=8)
    return p


@piece("CornerPharmacy")
def corner_pharmacy():
    """A corner store of two storeys: the door in the cut-off corner under a lit green cross, shopfronts along both streets."""
    p = lib.Prop("GB_CornerPharmacy_01")
    wall, paint = "horn_cream", "book_green"
    body = Block(p, [(-5.0, -6.5), (2.6, -6.5), (5.0, -4.1), (5.0, 6.5), (-5.0, 6.5)])
    front, corner, right, back, left = body.sides
    for side, splits in ((front, [(0.0, 3.8), (3.8, 7.6)]), (right, [(0.0, 3.6), (3.6, 7.2)])):
        for a, b in splits:
            side.grid(paint, (0.0, 3.1), [(a + 0.3, b - 0.3)], [(0.6, 2.25), (2.37, 2.95)], 0.18, span=(a, b))
            side.slab(WHITE, (a + 0.22, b - 0.22), (0.52, 0.6), 0.07)
            for c, d in bays(a + 0.3, b - 0.3, 3, 0.86):
                side.slab(WHITE, (c, d), (0.14, 0.44), 0.03)
            for k in range(1, 3):
                u = a + 0.3 + (b - a - 0.6) * k / 3
                side.slab(WHITE, (u - 0.03, u + 0.03), (0.6, 2.95), -0.06, -0.18, "lr")
        side.awning(paint, (splits[0][0] + 0.15, splits[1][1] - 0.15), 3.05, 0.65, 1.1, stripes=WHITE)
    right.wall(wall, 0.0, 3.1, (7.2, right.wide))
    right.slab(WOOD, (8.4, 9.4), (0.0, 2.15), 0.06)
    corner.grid(paint, (0.0, 3.1), [(0.6, corner.wide - 0.6)], [(0.05, 2.9)], 0.3, fill=lambda i, j: paint)
    rows = [(4.55, 6.3)]
    sashes(front, wall, (3.1, 7.7), bays(0.3, 7.3, 4, 1.0), rows, WHITE)
    sashes(right, wall, (3.1, 7.7), bays(0.3, 10.3, 5, 1.0), rows, WHITE)
    sashes(corner, wall, (3.1, 7.7), [(corner.wide / 2 - 0.9, corner.wide / 2 + 0.9)], rows, WHITE, bars=(WHITE, "cross"))
    left.wall(wall, 0.0, 7.7)
    back.grid(wall, (0.0, 7.7), bays(0.5, 9.5, 4, 1.0), rows, 0.15, bars=SASH)
    for side in (front, corner, right):
        side.slab(paint, (0.0, side.wide), (3.15, 3.8), 0.14)
        cornice(side, WHITE, 6.95, max(4, round(side.wide)), 0.75, 0.5)
    body.parapet(wall, 7.2, 0.5, cap=WHITE)
    mid = corner.wide / 2
    corner.box(WHITE, (mid - 0.1, mid + 0.1), (4.05, 4.3), 0.5)
    for across, up in (((mid - 0.5, mid + 0.5), (3.82, 4.16)), ((mid - 0.17, mid + 0.17), (3.49, 4.49))):
        corner.slab("glow_green", across, up, 0.62 if up[0] > 3.6 else 0.6, 0.42)
    lib.block(p, BRICK, (-4.3, 2.0, 7.2), (-3.5, 2.9, 9.3))
    kit.cooler(p, (0.5, 1.5), 7.2, (1.8, 2.6, 1.2))
    return p


def poster_case(front, trim, across, poster):
    """A case with a poster in it, a gold frame round the edge."""
    a, b = across
    front.quad(trim, (a, b), (0.05, 2.5), -0.4)
    front.slab("gold", (a + 0.1, b - 0.1), (0.5, 2.35), -0.28, -0.4)
    front.quad("paper", (a + 0.2, b - 0.2), (0.6, 2.25), -0.26)
    front.slab(poster, (a + 0.28, b - 0.28), (1.0, 2.1), -0.24, -0.26)


def marquee(p, trim):
    """The canopy over a cinema's doors: blank reader boards between rows of lamps, lit from below."""
    canopy = Block(p, [(-4.6, -8.5), (-4.0, -10.3), (4.0, -10.3), (4.6, -8.5)])
    canopy.lid(WARM, 3.3, up=False)
    canopy.lid(DARK, 4.5)
    for side in canopy.sides[:3]:
        side.wall(WHITE, 3.3, 4.5)
        for low, high in ((3.3, 3.48), (4.32, 4.5)):
            side.slab(trim, (0.0, side.wide), (low, high), 0.08)
        side.slab(DARK, (0.25, side.wide - 0.25), (3.75, 3.79), 0.03, 0.0, "")
        side.slab(DARK, (0.25, side.wide - 0.25), (4.05, 4.09), 0.03, 0.0, "")
        for a, b in bays(0.1, side.wide - 0.1, max(5, round(side.wide * 2.2)), 0.1):
            for z in (3.34, 4.36):
                side.slab(WARM, (a, b), (z, z + 0.1), 0.13, 0.08, "tb")


@piece("Cinema")
def cinema():
    """A small-town picture house of the 1930s: a stepped stucco front with fins, a lit blade sign and a marquee over the ticket booth."""
    p, body = building("GB_Cinema_01", rect(10.0, 18.0, 0.0, 0.5))
    wall, trim = "siding_yellow", RED
    front, right, back, left = body.sides
    front.grid(trim, (0.0, 3.3), [(0.35, 1.75), (2.3, 4.0), (6.0, 7.7), (8.25, 9.65)], [(0.05, 2.5)], 0.5,
               fill=lambda i, j: DARK if i in (1, 2) else "")
    for across, poster in (((0.35, 1.75), "book_blue"), ((8.25, 9.65), "flannel")):
        poster_case(front, trim, across, poster)
    booth = Block(p, [(-0.75, -8.5), (-0.55, -9.15), (0.55, -9.15), (0.75, -8.5)])
    for side in booth.sides[:3]:
        side.grid(trim, (0.0, 2.9), [(0.1, side.wide - 0.1)], [(1.05, 2.2)], 0.06)
        side.slab("gold", (0.0, side.wide), (0.9, 1.0), 0.06)
    marquee(p, trim)
    front.wall(wall, 3.3, 9.6)
    for u0, u1, top, out in ((1.2, 8.8, 10.4, 0.25), (2.6, 7.4, 11.2, 0.5)):  # the stepped front and its fins
        front.slab(wall, (u0, u1), (4.5, top), out, -0.4)
        front.face(wall, [(u1, 9.0, -0.4), (u0, 9.0, -0.4), (u0, top, -0.4), (u1, top, -0.4)])
        front.slab(trim, (u0, u1), (top - 0.35, top - 0.2), out + 0.05, out)
    for k in (-3, -2, 2, 3):
        front.slab(WHITE, (5.0 + 0.55 * k - 0.1, 5.0 + 0.55 * k + 0.1), (5.0, 10.6), 0.72, 0.5, "lrt")
    for a, b in ((0.3, 0.9), (9.1, 9.7)):
        front.quad(PANE, (a, b), (5.4, 8.2), 0.02)
    front.box(trim, (4.72, 5.28), (4.9, 12.6), 1.9, 0.45)                     # the blade: a tall sign edge-on to the street
    for k in range(13):
        front.box(WARM, (4.68, 5.32), (5.1 + 0.57 * k, 5.24 + 0.57 * k), 1.96, 1.8)
    for side_u, back_u in ((4.66, 4.72), (5.34, 5.28)):
        blade_word(front, "CINEMA", side_u, back_u)
    for side in (right, left):
        side.wall(wall, 0.0, 9.6)
        side.slab(WOOD, (13.0, 14.6) if side is right else (3.4, 5.0), (0.0, 2.2), 0.06)
    back.wall(wall, 0.0, 9.6)
    body.parapet(wall, 9.0, 0.6, cap=trim)
    kit.cooler(p, (0.0, 4.0), 9.0, (2.4, 3.4, 1.6))
    return p


def blade_word(side, text, u, back):
    """Letters stacked on the cheek of a sign that stands edge-on to the street: a word read from along the pavement."""
    unit, flip = 0.17, 1 if u < back else -1
    for k, letter in enumerate(text):
        for x0, y0, x1, y1 in kit.LETTERS[letter]:
            z = 11.2 - k * 1.12
            outs = sorted(0.92 + unit * (x if flip < 0 else 3 - x) for x in (x0, x1))
            outs = [1.17 + (1.17 - q) for q in outs][::-1]
            side.box(WARM, tuple(sorted((u, back))), (z + y0 * unit, z + y1 * unit), outs[1], outs[0])


def corner_stones(side, trim, ends):
    """Long and short stone blocks up the left or right edge of a wall, or both."""
    for k in range(9):
        wide = 0.55 if k % 2 else 0.38
        for end in ends:
            a = 0.0 if end == "l" else side.wide - wide
            side.slab(trim, (a, a + wide), (0.85 + 0.66 * k, 1.45 + 0.66 * k), 0.08)


@piece("TownBank")
def town_bank():
    """A brick bank of one tall storey: stone corners, two big windows, a stone doorway with columns and a pediment, and a clock on an arm."""
    p, body = building("GB_TownBank_01", rect(9.0, 13.0, 0.0, 0.3))
    wall, trim = "rust", "linen"
    front, right, back, left = body.sides
    top = 7.8
    cols = [(0.95, 2.45), (6.55, 8.05)]
    front.grid(wall, (0.0, top), cols, [(1.5, 4.9)], 0.25, bars=(WHITE, "cross"))
    front.frames(trim, cols, (1.5, 4.9), 0.2, 0.1)
    front.heads(trim, cols, 1.3, 1.5, 0.18, 0.25)
    for a, b in cols:
        front.slab(trim, ((a + b) / 2 - 0.16, (a + b) / 2 + 0.16), (4.95, 5.4), 0.2)
        front.slab(trim, (a, b), (5.7, 6.3), 0.06)
    for side, ends in ((front, "lr"), (right, "l"), (left, "r")):
        corner_stones(side, trim, ends)
    front.slab(trim, (0.0, 9.0), (0.0, 0.8), 0.12)
    front.slab(trim, (3.1, 5.9), (0.0, 4.6), 0.22)                           # the doorway
    front.slab(WOOD, (3.85, 5.15), (0.35, 2.9), 0.28, 0.2)
    for a, b in ((3.95, 4.45), (4.55, 5.05)):
        front.quad(PANE, (a, b), (1.3, 2.75), 0.34)
        front.slab("rust_dark", (a, b), (0.5, 1.1), 0.32, 0.28)
    front.quad(PANE, (3.9, 5.1), (3.05, 3.7), 0.27)
    for u in (3.4, 5.6):
        front.column(trim, u, (0.35, 4.0), 0.2, 0.62, 10)
    front.box(trim, (2.95, 6.05), (4.0, 4.5), 0.95)
    front.gable(trim, (2.8, 6.2), 4.5, 0.85, 1.05, 0.0)
    for k in range(2):
        front.slab(GREY, (2.8 - 0.2 * k, 6.2 + 0.2 * k), (0.0, 0.35 - 0.17 * k), 1.0 + 0.3 * (k + 1), 0.0, "lrt")
    for side in (front, right, left):
        side.slab(trim, (0.0, side.wide), (6.55, 7.05), 0.16)
    body.ring(trim, [(0.0, 7.0), (0.5, 7.15), (0.5, 7.4), (0.0, 7.4)])
    for side in (right, left):
        side.grid(wall, (0.0, top), bays(1.0, 12.0, 3, 1.3), [(1.5, 4.6)], 0.2, bars=(WHITE, "cross"))
    back.grid(wall, (0.0, top), [(1.5, 2.6), (6.4, 7.5)], [(2.2, 4.0)], 0.2)
    body.parapet(wall, 7.1, 0.7, cap=trim)
    clock(front, 0.55, 4.7)
    lib.block(p, wall, (2.6, 4.0, 7.1), (3.4, 4.8, 9.2))
    return p


def clock(side, u, v):
    """A round street clock on an arm, a white face to each way of the street."""
    side.box(BLACK, (u - 0.06, u + 0.06), (v + 0.55, v + 0.67), 1.1)
    for colour, half, r in ((BLACK, 0.16, 0.55), ("enamel_white", 0.18, 0.46)):
        lib.skin(side.p, colour, [[side.at(u + c, v + r * sin(2 * pi * k / 12), 0.75 + r * cos(2 * pi * k / 12)) for k in range(12)] for c in (-half, half)])
    for c in (-0.19, 0.19):
        for a, length in ((radians(60), 0.24), (radians(150), 0.34)):
            side.beam(BLACK, (u + c, v, 0.75), (u + c, v + length * sin(a), 0.75 + length * cos(a)), 0.02)


@piece("PostOffice")
def post_office():
    """A brick post office of the 1930s: a hipped roof with a cupola, tall windows, a white doorway and a flagpole."""
    p, body = building("GB_PostOffice_01", rect(10.0, 12.0, 0.0, 0.2))
    wall, trim = BRICK, WHITE
    front, right, back, left = body.sides
    top = 5.1
    cols = [(0.9, 2.1), (2.75, 3.95), (6.05, 7.25), (7.9, 9.1)]
    front.grid(wall, (0.0, top), cols, [(1.2, 3.6)], 0.2, bars=(WHITE, "cross"))
    front.frames(trim, cols, (1.2, 3.6), 0.1, 0.07)
    front.heads(trim, cols, 1.06, 1.2, 0.16, 0.16)
    for a, b in cols:
        front.slab(trim, ((a + b) / 2 - 0.12, (a + b) / 2 + 0.12), (3.7, 4.05), 0.13)
    body.ledge("linen", 0.55, 0.16, 0.1)
    for side in (right, left):
        side.grid(wall, (0.0, top), bays(0.8, 11.2, 4, 1.2), [(1.2, 3.6)], 0.2, bars=(WHITE, "cross"))
    back.grid(wall, (0.0, top), [(0.9, 1.9), (2.7, 3.7), (6.3, 7.3), (8.1, 9.1)], [(1.7, 3.3)], 0.2)
    back.slab(DARK, (4.3, 5.7), (0.0, 2.3), 0.06)
    front.slab(trim, (4.15, 5.85), (0.0, 3.5), 0.16)                         # door, fanlight and a flat hood on consoles
    front.slab(NAVY, (4.45, 5.55), (0.3, 2.5), 0.22, 0.1)
    front.quad(PANE, (4.6, 5.4), (1.3, 2.35), 0.28)
    front.quad(PANE, (4.5, 5.5), (2.65, 3.2), 0.2)
    for u in (4.0, 6.0):
        front.slab(trim, (u - 0.12, u + 0.12), (0.3, 3.5), 0.24)
    front.gable(trim, (3.7, 6.3), 3.8, 0.6, 0.55, 0.0)
    front.box(trim, (3.7, 6.3), (3.5, 3.8), 0.5)
    for k in range(2):
        front.slab(GREY, (3.9 - 0.25 * k, 6.1 + 0.25 * k), (0.0, 0.3 - 0.15 * k), 0.9 + 0.35 * k, 0.0, "lrt")
    body.ring(trim, [(0.0, top - 0.3), (0.18, top - 0.3), (0.18, top), (0.0, top)])
    kit.hip_roof(body, TAR, top, 2.5, 0.5, 3.4)
    base = Block(p, rect(1.7, 1.7, 0.0, 0.2))                                # the cupola
    for side in base.sides:
        side.wall(trim, 7.3, 8.3)
    base.ledge(trim, 8.15, 0.2, 0.12)
    base.lid(trim, 8.35, 0.12)
    lantern = Block(p, lib.circle(8, 0.68, 0.0, 0.2, pi / 8))
    for side in lantern.sides:
        side.grid(trim, (8.35, 9.7), [(0.08, side.wide - 0.08)], [(8.55, 9.45)], 0.05)
    lantern.ring(trim, [(0.0, 9.6), (0.12, 9.6), (0.12, 9.75), (0.0, 9.75)])
    lib.lathe(p, GREEN, [(9.72, 0.74), (10.1, 0.62), (10.5, 0.3), (10.7, 0.06), (11.6, 0.02)], centre=(0.0, 0.2), n=8)
    lib.lathe(p, WHITE, [(0.0, 0.09), (9.0, 0.045)], centre=(-4.4, -6.8), n=8)   # the flagpole, with a plain flag in three colours
    lib.lathe(p, "gold", [(8.95, 0.02), (9.07, 0.11), (9.2, 0.02)], centre=(-4.4, -6.8), n=6)
    lib.lathe(p, CONCRETE, [(0.0, 0.35), (0.15, 0.3)], centre=(-4.4, -6.8), n=8)
    for k in range(7):
        x0 = -4.35 if k < 4 else -3.72
        flag(p, RED if k % 2 == 0 else "enamel_white", (x0, -2.85), 7.72 + 0.135 * k)
    flag(p, NAVY, (-4.35, -3.72), 8.26, 0.405)
    mailbox(p, 3.6, -6.9)
    return p


def flag(p, colour, across, z, tall=0.135):
    x0, x1 = across
    lib.block(p, colour, (x0, -6.815, z), (x1, -6.785, z + tall))


def mailbox(p, x, y):
    """A plain blue street letter box with a round top."""
    for dx in (-0.2, 0.2):
        for dy in (-0.18, 0.18):
            p.box(BLACK, (x + dx, y + dy, 0.1), (0.06, 0.06, 0.2))
    outline = [(-0.26, 0.2), (0.26, 0.2), (0.26, 0.95), *[(0.26 * cos(pi * k / 6), 0.95 + 0.26 * sin(pi * k / 6)) for k in range(1, 6)], (-0.26, 0.95)]
    lib.skin(p, BLUE, [[(x + a, y + b, z) for a, z in outline] for b in (-0.24, 0.24)])
    p.box("label_white", (x, y - 0.25, 0.75), (0.3, 0.03, 0.2))


@piece("WhiteChurch")
def white_church():
    """A white wooden church: clapboard walls under a steep roof, tall windows, and a tower in steps up to a thin spire."""
    p, body = building("GB_WhiteChurch_01", rect(10.5, 17.0, 0.0, 1.5))
    wall, trim = "enamel_white", WHITE
    front, right, back, left = body.sides
    top = 5.6
    body.ring("rock", [(0.06, 0.0), (0.06, 0.6), (0.0, 0.6)])
    front.grid(wall, (0.0, top), [(1.1, 2.1), (8.4, 9.4)], [(1.5, 4.5)], 0.12, bars=(trim, "cross"))
    front.frames(trim, [(1.1, 2.1), (8.4, 9.4)], (1.5, 4.5), 0.14, 0.05)
    for side in (right, left):
        cols = bays(0.8, 16.2, 4, 1.15)
        side.grid(wall, (0.0, top), cols, [(1.5, 4.5)], 0.12, bars=(trim, "cross"))
        for a, b in cols:
            for lo, hi in ((a - 0.52, a - 0.06), (b + 0.06, b + 0.52)):
                side.slab("pine", (lo, hi), (1.45, 4.55), 0.06)
        side.heads(trim, cols, 4.58, 4.8, 0.14, 0.15)
    back.grid(wall, (0.0, top), [(3.2, 4.4), (6.1, 7.3)], [(1.5, 4.0)], 0.12, bars=(trim, "cross"))
    for side in body.sides:
        for a, b in ((0.0, 0.22), (side.wide - 0.22, side.wide)):
            side.slab(trim, (a, b), (0.6, top), 0.05)
    kit.gable_roof(p, TAR, (10.5, 17.0), top, 4.6, 0.5, wall=wall, centre=(0.0, 1.5))
    for side in (right, left):
        side.slab(trim, (0.0, side.wide), (top - 0.4, top - 0.1), 0.12)
    tower(p, wall, trim)
    return p


def tower(p, wall, trim):
    """The steeple: a square tower half in front of the gable, a belfry with louvres, an eight-sided lantern and the spire."""
    cy = -7.0
    low = Block(p, rect(3.6, 3.6, 0.0, cy))
    f = low.sides[0]
    f.grid(wall, (0.0, 11.2), [(0.9, 2.7)], [(0.45, 3.0), (3.15, 3.8), (5.6, 8.2)], 0.15, fill=lambda i, j: WOOD if j == 0 else None, bars=(trim, "cross"))
    f.slab(WHITE, (1.77, 1.83), (0.45, 3.0), -0.05, -0.15, "lr")
    f.frames(trim, [(0.9, 2.7)], (0.45, 3.9), 0.2, 0.08)
    f.gable(trim, (0.5, 3.1), 4.15, 0.6, 0.3, 0.0)
    for k in range(3):
        f.slab(GREY, (0.5 - 0.25 * k, 3.1 + 0.25 * k), (0.0, 0.45 - 0.15 * k), 0.8 + 0.3 * k, 0.0, "lrt")
    for side in low.sides[1:]:
        side.wall(wall, 0.0, 11.2)
    for side in low.sides:
        for a, b in ((0.0, 0.2), (3.4, 3.6)):
            side.slab(trim, (a, b), (0.6, 11.0), 0.05)
    low.cornice(trim, 10.9, 0.5, 0.4)
    low.lid(trim, 11.4, 0.0)
    belfry = Block(p, rect(2.8, 2.8, 0.0, cy))
    for side in belfry.sides:
        side.grid(wall, (11.4, 14.6), [(0.75, 2.05)], [(12.0, 14.0)], 0.25, fill=lambda i, j: "pine")
        for k in range(6):
            side.slab("pine", (0.75, 2.05), (12.1 + 0.32 * k, 12.18 + 0.32 * k), -0.08, -0.25, "tb")
    belfry.cornice(trim, 14.4, 0.45, 0.35)
    belfry.lid(trim, 14.85)
    lantern = Block(p, lib.circle(8, 1.05, 0.0, cy, pi / 8))
    for side in lantern.sides:
        side.wall(wall, 14.85, 16.9)
        side.slab(trim, (0.15, side.wide - 0.15), (15.2, 16.4), 0.04)
    lantern.cornice(trim, 16.7, 0.35, 0.22)
    lib.lathe(p, TAR, [(17.0, 1.05), (24.6, 0.06)], centre=(0.0, cy), n=8, phase=pi / 8)
    lib.lathe(p, "gold", [(24.45, 0.04), (24.65, 0.16), (24.85, 0.04)], centre=(0.0, cy), n=8)
    for a, b in (((0.0, 24.8), (0.0, 26.2)), ((-0.35, 25.75), (0.35, 25.75))):
        lib.rod(p, "gold", Vector((a[0], cy, a[1])), Vector((b[0], cy, b[1])), 0.05, n=4)


# ===== Light houses for the streets behind ========================================================================

def house(name, wall, size, top, roof_rise, front_cols, along="x", trim=WHITE, rows=((0.95, 2.35),), roof=TAR, door=None, cy=0.0):
    """A plain wooden house: a base, four walls with windows, a door and a pitched roof; returns (prop, block) for what makes it its own kind."""
    w, d = size
    p, body = building(name, rect(w, d, 0.0, cy))
    body.ring("rock", [(0.05, 0.0), (0.05, 0.4), (0.0, 0.4)])
    rows = list(rows)
    for side, cols in zip(body.sides, (front_cols, bays(0.6, d - 0.6, 3, 0.95), bays(0.6, w - 0.6, 3, 0.95), bays(0.6, d - 0.6, 3, 0.95))):
        side.grid(wall, (0.0, top), cols, rows, 0.1, bars=SASH)
        for row in rows:
            side.frames(trim, cols, row, 0.1, 0.05)
            side.heads(trim, cols, row[0] - 0.1, row[0], 0.1, 0.1)
        for a, b in ((0.0, 0.16), (side.wide - 0.16, side.wide)):
            side.slab(trim, (a, b), (0.4, top), 0.05)
    if roof_rise:
        kit.gable_roof(p, roof, size, top, roof_rise, 0.4, along, wall=wall, centre=(0.0, cy))
    if door:
        front_door(body.sides[0], *door, trim)
    return p, body


def front_door(side, u, colour, trim):
    side.slab(trim, (u - 0.65, u + 0.65), (0.4, 2.75), 0.06)
    side.slab(colour, (u - 0.48, u + 0.48), (0.45, 2.55), 0.1, 0.06)
    side.quad(PANE, (u - 0.3, u + 0.3), (1.6, 2.4), 0.13)


def porch(p, body, across, deep, roof_low, colour=WHITE, roof=TAR, posts=4):
    """A front porch: a deck on a skirt, posts, a rail with a gap for the steps, and a lean-to roof."""
    side = body.sides[0]
    u0, u1 = across
    side.slab(GREY, across, (0.0, 0.45), deep, 0.0, "lrt")
    for k in range(posts):
        u = u0 + 0.15 + (u1 - u0 - 0.3) * k / (posts - 1)
        side.box(colour, (u - 0.1, u + 0.1), (0.45, roof_low), deep - 0.05, deep - 0.25)
    side.box(colour, across, (roof_low, roof_low + 0.22), deep, 0.0)
    rise = deep * 0.33
    lib.skin(p, roof, [[side.at(u, roof_low + 0.2, deep + 0.3), side.at(u, roof_low + 0.34, deep + 0.3), side.at(u, roof_low + 0.34 + rise, 0.0), side.at(u, roof_low + 0.2, 0.0)]
                       for u in (u0 - 0.25, u1 + 0.25)])
    kit.steps(side, GREY, ((u0 + u1) / 2 - 0.7, (u0 + u1) / 2 + 0.7), 2, 0.15, 0.3, deep, 0.3)
    for a, b in ((u0 + 0.15, (u0 + u1) / 2 - 0.75), ((u0 + u1) / 2 + 0.75, u1 - 0.15)):
        side.box(colour, (a, b), (1.25, 1.33), deep - 0.1, deep - 0.2)
        for u, _ in bays(a, b, max(3, round((b - a) * 2)), 0.05):
            side.slab(colour, (u, u + 0.05), (0.45, 1.25), deep - 0.13, deep - 0.17, "lr")


@piece("HouseCapeFar")
def house_cape():
    """A Cape Cod house: one low storey, a steep roof with two dormers and a chimney in the middle."""
    p, body = house("GB_HouseCapeFar_01", "siding_grey", (11.0, 8.2), 2.95, 4.6, [(0.9, 1.85), (2.75, 3.7), (7.3, 8.25), (9.15, 10.1)], rows=((1.05, 2.45),), door=(5.5, RED))
    front = body.sides[0]
    for a, b in ((0.9, 1.85), (2.75, 3.7), (7.3, 8.25), (9.15, 10.1)):
        for lo in (a - 0.52, b + 0.12):
            front.slab(NAVY, (lo, lo + 0.4), (1.0, 2.5), 0.06)
    for u in (2.9, 8.1):
        kit.dormer(front, "siding_grey", u, 3.95, (1.5, 1.55), 1.0, 2.6, TAR, WHITE, SASH, 0.6)
    front.slab(GREY, (4.6, 6.4), (0.0, 0.35), 1.0, 0.0, "lrt")
    lib.block(p, BRICK, (-0.55, 0.2, 5.5), (0.55, 1.1, 9.0))
    return p


@piece("HouseColonialFar")
def house_colonial():
    """A colonial: two full storeys, five windows across, a doorway with a small pediment, a chimney at each end."""
    cols = bays(0.4, 11.2, 5, 0.95)
    p, body = house("GB_HouseColonialFar_01", "siding_yellow", (11.6, 8.6), 5.9, 3.1, [cols[0], cols[1], cols[3], cols[4]], rows=((1.05, 2.5), (3.85, 5.3)), door=(5.8, "book_red"))
    front = body.sides[0]
    front.pane((5.35, 6.25), (3.85, 5.3), 0.04, SASH)
    front.frames(WHITE, [(5.35, 6.25)], (3.85, 5.3), 0.1, 0.07)
    front.gable(WHITE, (4.85, 6.75), 2.8, 0.55, 0.5, 0.0)
    for u in (5.0, 6.6):
        front.slab(WHITE, (u - 0.12, u + 0.12), (0.4, 2.8), 0.2)
    front.slab(GREY, (4.8, 6.8), (0.0, 0.35), 1.1, 0.0, "lrt")
    for x in (-5.2, 5.2):
        lib.block(p, BRICK, (x - 0.4, -0.5, 7.4), (x + 0.4, 0.5, 10.3))
    return p


@piece("HouseFoursquareFar")
def house_foursquare():
    """A foursquare: a tall cube under a low hipped roof, a dormer in the middle and a porch across the whole front."""
    p, body = house("GB_HouseFoursquareFar_01", "siding_green", (9.0, 9.4), 6.1, 0, [(1.0, 2.6), (6.4, 8.0)], rows=((1.05, 2.5), (3.95, 5.4)), door=(4.5, WOOD), cy=1.2)
    kit.hip_roof(body, TAR, 6.1, 2.7, 0.7, 3.9)
    kit.dormer(body.sides[0], "siding_green", 4.5, 7.05, (2.2, 1.1), 0.9, 2.2, TAR, WHITE, (WHITE, "post"), 0.5)
    porch(p, body, (0.2, 8.8), 2.3, 2.85)
    lib.block(p, BRICK, (3.0, 2.2, 7.0), (3.7, 3.0, 9.9))
    return p


@piece("HouseBungalowFar")
def house_bungalow():
    """A bungalow: one storey under a low roof with its gable to the street, a deep porch on tapered posts and a brick chimney."""
    p, body = house("GB_HouseBungalowFar_01", "siding_blue", (8.8, 12.4), 3.1, 2.3, [(0.9, 2.9), (6.0, 7.9)], "y", rows=((1.1, 2.5),), door=(4.4, WOOD), cy=1.2)
    front = body.sides[0]
    front.quad(PANE, (3.7, 5.1), (3.85, 4.5), 0.04)
    front.frames(WHITE, [(3.7, 5.1)], (3.85, 4.5), 0.1, 0.08)
    deep = 2.5
    front.slab(GREY, (0.3, 8.5), (0.0, 0.45), deep, 0.0, "lrt")
    for u in (0.65, 2.9, 5.9, 8.15):
        mid = front.at(u, 0.0, deep - 0.3)
        p.box(BRICK, (mid.x, mid.y, 0.95), (0.6, 0.6, 1.0))
        p.box(WHITE, (mid.x, mid.y, 2.1), (0.42, 0.42, 1.3), taper=0.65)
    front.box(WHITE, (0.3, 8.5), (2.7, 2.95), deep, 0.0)
    lib.skin(p, TAR, [[front.at(u, 2.93, deep + 0.35), front.at(u, 3.07, deep + 0.35), front.at(u, 3.75, 0.0), front.at(u, 3.6, 0.0)] for u in (0.0, 8.8)])
    kit.steps(front, GREY, (3.6, 5.2), 2, 0.15, 0.3, deep, 0.3)
    lib.block(p, BRICK, (4.3, 2.6, 0.0), (5.0, 3.8, 6.0))
    return p


if __name__ == "__main__":
    lib.run(PIECES, "City")
