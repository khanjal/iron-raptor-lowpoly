"""City buildings as shells for a skyline or a street: a brownstone, a tenement, a cast-iron loft, old and new apartment houses, towers, a bank, a
parking garage.

Run:  blender --python art/scripts/city_blocks.py
What each one is taken from, its sizes and parts are in docs/assets/briefs/city-buildings.md; how a wall is made is in facade_kit.py. The designs are the
project's own: no real building, name or sign.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import facade_kit as kit
from facade_kit import (AMBER, BLACK, BRICK, BROWN, CONCRETE, CREAM, DARK, GREEN, GREY, PANE, RED, SLATE, STEEL, STONE, TAR, WHITE, WOOD, Block, bays,
                        brackets, building, rect, storeys)

PIECES, piece = lib.registry()


@piece("Brownstone")
def brownstone():
    """A rowhouse of brown stone: a high stoop up to the parlor floor, tall hooded windows, a heavy bracketed cornice. Blank party walls."""
    p, body = building("GB_Brownstone_01", rect(6.0, 11.8, 0.0, 1.1))
    front, right, back, left = body.sides
    stone, parlor, top = BROWN, 2.1, 12.9
    cols = bays(0.25, 5.75, 3, 1.05)
    hung = (WOOD, "rail")
    front.grid(stone, (0.0, parlor), cols[:2], [(0.55, 1.75)], span=(0.0, 3.9), bars=hung)
    front.wall(stone, 0.0, parlor, (3.9, 6.0))
    front.grid(stone, (parlor, 5.6), cols, [(parlor + 0.1, 5.0)], fill=lambda i, j: WOOD if i == 2 else None, bars=hung)
    front.grid(stone, (5.6, top), cols, [(6.35, 8.5), (9.35, 11.3)], bars=hung)
    for sill, head, out in ((parlor + 0.1, 5.0, 0.3), (6.35, 8.5, 0.24), (9.35, 11.3, 0.18)):
        front.heads("rust_dark", cols, head, head + 0.24, out, 0.2)
        front.heads("rust_dark", cols if sill > 3 else cols[:2], sill - 0.14, sill, 0.14, 0.12)
    front.slab(stone, (0.0, 6.0), (parlor - 0.1, parlor + 0.05), 0.08, 0.0, "tblr")
    front.slab(WOOD, (0.0, 6.0), (11.85, 12.45), 0.16)                       # the cornice: a frieze, brackets and a deep crown
    brackets(front, WOOD, 7, 12.0, 0.5, 0.5, 0.2)
    front.slab(WOOD, (0.0, 6.0), (12.5, 12.95), 0.7, -0.3)
    back.grid(stone, (0.0, top), cols, [(0.6, 2.0), (3.0, 4.9), (6.1, 8.0), (9.2, 11.0)], bars=hung)
    for side in (right, left):
        side.wall(stone, 0.0, top)
    body.parapet(stone, 12.3, 0.6)
    stoop = (cols[2][0] - 0.25, cols[2][1] + 0.25)
    kit.steps(front, stone, stoop, 7, 0.3, 0.3, 0.3, parlor)
    front.box(stone, stoop, (0.0, parlor), 0.3)
    for u in stoop:                                                          # iron handrails down the stoop, a newel at the foot
        front.beam(BLACK, (u, parlor + 0.9, 0.1), (u, 1.1, 2.35), 0.05, 4)
        front.beam(BLACK, (u, 0.0, 2.35), (u, 1.25, 2.35), 0.07, 4)
        for k in range(4):
            front.beam(BLACK, (u, parlor - 0.5 * k, 0.15 + 0.52 * k), (u, parlor + 0.95 - 0.47 * k, 0.15 + 0.52 * k), 0.025)
    front.railing(BLACK, (0.05, 3.7), 0.0, 1.8, 1.0, posts=8, bars=2, ends=False)
    kit.hut(p, TAR, (-2.3, 3.0, 12.3), (-0.5, 5.2, 14.7), DARK)
    lib.block(p, BRICK, (1.6, 2.0, 12.3), (2.6, 2.7, 14.0))
    return p


def fire_escape(side, across, floors, out=1.15):
    """Iron balconies one above the other, a slanting stair between each pair and a drop ladder at the foot."""
    u0, u1 = across
    for k, z in enumerate(floors):
        side.box(BLACK, across, (z - 0.1, z), out, 0.0)
        side.railing(BLACK, across, z, out, 0.9, posts=5, bars=2)
        if k + 1 < len(floors):
            a, b = (u0 + 0.5, u1 - 0.9) if k % 2 else (u1 - 0.5, u0 + 0.9)
            for off in (0.45, 0.95):
                side.beam(BLACK, (a, z, off), (b, floors[k + 1], off), 0.05)
    for u in (u0 + 0.35, u0 + 0.8):
        side.beam(BLACK, (u, floors[0] - 1.4, out - 0.1), (u, floors[0] + 0.8, out - 0.1), 0.035)
    for k in range(4):
        side.beam(BLACK, (u0 + 0.35, floors[0] - 1.25 + 0.5 * k, out - 0.1), (u0 + 0.8, floors[0] - 1.25 + 0.5 * k, out - 0.1), 0.025)


@piece("Tenement")
def tenement():
    """A walk-up of five floors over two shops, in red brick with stone lintels, a pressed-metal cornice and a fire escape down the front."""
    p, body = building("GB_Tenement_01", rect(8.0, 19.4, 0.0, 0.3))
    front, right, back, left = body.sides
    wall, floor, tall = BRICK, 3.9, 2.75
    cols, hung = bays(0.1, 7.9, 4, 1.05), (CREAM, "rail")
    shops = [(0.35, 3.0), (3.5, 4.5), (5.0, 7.65)]
    front.grid(GREEN, (0.0, 3.0), shops, [(0.1, 2.75)], 0.35, fill=lambda i, j: WOOD if i == 1 else None)
    for a, b in (shops[0], shops[2]):
        front.slab(GREEN, (a, b), (0.1, 0.65), -0.2, -0.35, "t")
        front.quad(GREEN, ((a + b) / 2 - 0.04, (a + b) / 2 + 0.04), (0.65, 2.75), -0.28)
    front.slab(CREAM, (0.0, 8.0), (3.0, 3.75), 0.15)
    front.awning("fabric_green", (0.2, 3.15), 3.0, 0.7, 1.1)
    front.awning(RED, (4.85, 7.8), 3.0, 0.7, 1.1)
    rows = storeys(floor, 5, tall, 0.65, 1.7)
    front.grid(wall, (3.0, 18.2), cols, rows, bars=hung)
    back.grid(wall, (0.0, 18.2), cols, storeys(0.4, 1, 3.5, 0.9, 1.7) + rows, bars=hung)
    for low, high in rows:
        front.heads(STONE, cols, high, high + 0.26, 0.09, 0.14)
        front.heads(STONE, cols, low - 0.14, low, 0.12, 0.1)
    for side in (right, left):                                               # blank where the next house stands, an air shaft further back
        side.wall(wall, 0.0, 18.2)
    front.slab(GREEN, (0.0, 8.0), (17.55, 18.1), 0.18)
    brackets(front, GREEN, 9, 17.65, 0.5, 0.55, 0.2)
    front.slab(GREEN, (0.0, 8.0), (18.1, 18.55), 0.75, -0.3)
    body.parapet(wall, 17.7, 0.5)
    fire_escape(front, (2.15, 5.85), [floor + tall * k + 0.12 for k in range(5)])
    kit.hut(p, wall, (-1.2, 2.0, 17.7), (1.2, 5.0, 20.1), DARK)
    for y in (-4.0, 7.0):
        lib.block(p, wall, (2.6, y, 17.7), (3.4, y + 1.2, 19.4))
    return p


@piece("CastIronLoft")
def cast_iron_loft():
    """A six-storey loft with an iron front: five bays of tall windows between round columns, a ledge at every floor, a bracketed cornice."""
    p, body = building("GB_CastIronLoft_01", rect(15.0, 24.0, 0.0, 0.3))
    front, right, back, left = body.sides
    wall, white = CREAM, "enamel_white"
    cols, mullioned = bays(0.3, 14.7, 5, 2.2), (WHITE, "post")
    top = 23.2
    front.grid(wall, (0.0, 4.6), cols, [(0.5, 3.9)], 0.45, fill=lambda i, j: SLATE if i == 2 else None, bars=(WHITE, "post"))
    rows = [(5.35 + 3.65 * k, 7.75 + 3.65 * k) for k in range(5)]
    front.grid(wall, (4.6, top), cols, rows, 0.45, bars=mullioned)
    posts = [0.3 + 14.4 * k / 5 for k in range(6)]
    for k in range(6):
        low = 0.0 if k == 0 else 4.75 + 3.65 * (k - 1)
        high = 4.2 if k == 0 else low + 3.25
        for u in posts:
            front.column(white, min(max(u, 0.33), 14.67), (low, high), 0.24, 0.2, 6, 0.9, cap=k == 0)
        front.slab(white, (0.0, 15.0), (high, high + 0.4), 0.5)
    front.slab(white, (0.0, 15.0), (top - 0.5, top), 0.3)
    brackets(front, white, 16, top - 0.35, 0.6, 0.75, 0.22)
    front.slab(white, (0.0, 15.0), (top + 0.25, top + 0.75), 1.0, -0.3)
    back.grid(wall, (0.0, top), bays(0.5, 14.5, 5, 1.7), storeys(0.5, 1, 4.0, 0.9, 2.2) + rows, bars=mullioned)
    for side in (right, left):
        side.grid(wall, (0.0, top), bays(13.0, 22.0, 3, 1.2) if side is right else bays(2.0, 11.0, 3, 1.2), rows[2:])
    front.slab(wall, (0.0, 15.0), (top, top + 0.25), 0.0, -0.28, "k")
    body.parapet(wall, 22.5, 0.7)
    kit.hut(p, BRICK, (-5.0, 3.0, 22.5), (-1.0, 8.0, 26.0), DARK)
    kit.tank(p, (3.8, 5.0), 22.5)
    return p


@piece("PrewarApartments")
def prewar_apartments():
    """A brick apartment house of the 1920s: two storeys of limestone, a plain shaft, a decorated top under a deep cornice, a tank on the roof."""
    p, body = building("GB_PrewarApartments_01", rect(20.0, 20.0))
    wall, trim, storey = BROWN, STONE, 3.05
    base, top = 7.4, 43.9
    low = storeys(base, 12, storey, 0.85, 1.75)
    front = body.sides[0]
    pairs = bays(0.5, 19.5, 4, 2.9)
    for side in body.sides:
        side.grid(trim, (0.0, base), pairs, [(1.0, 3.2), (4.6, 6.5)], 0.3, bars=(WHITE, "post"))
        side.grid(wall, (base, top), pairs, low, 0.25, bars=(WHITE, "post"))
        for lo, hi in (low[0], low[-1], low[-2]):
            side.heads(trim, pairs, hi, hi + 0.3, 0.14, 0.15)
            side.heads(trim, pairs, lo - 0.2, lo, 0.14, 0.1)
        brackets(side, trim, 14, 42.95, 0.5, 0.55, 0.3)
    body.ledge(trim, 3.7, 0.3, 0.15)
    body.ledge(trim, base - 0.3, 0.45, 0.3)
    body.ledge(trim, base + storey * 10 - 0.1, 0.35, 0.25)
    body.cornice(trim, 43.2, 0.9, 1.1)
    body.parapet(wall, 43.4, 0.7, over=0.0)
    front.slab(WOOD, (8.9, 11.1), (0.0, 2.9), 0.1)
    for a, b in ((9.05, 9.9), (10.1, 10.95)):
        front.quad(PANE, (a, b), (0.5, 2.7), 0.16)
    front.box("fabric_green", (8.4, 11.6), (3.1, 3.4), 3.4)                  # the awning over the pavement, on two brass posts
    for u in (8.6, 11.4):
        front.beam("gold", (u, 0.0, 3.2), (u, 3.1, 3.2), 0.06, 4)
    hut = Block(p, rect(8.0, 7.0, -3.0, 2.0))
    for side in hut.sides:
        side.wall(wall, 43.4, 47.4)
    hut.ledge(trim, 46.9, 0.5, 0.2)
    hut.lid(TAR, 47.4)
    kit.tank(p, (-3.0, 2.0), 47.4, (1.9, 3.6), 1.6)
    kit.cooler(p, (5.5, -3.0), 43.4)
    lib.block(p, wall, (5.0, 6.0, 43.4), (6.4, 7.0, 46.5))
    return p


def piered(block, colours, up, per_side, rows, wide=1.7, rise=0.9):
    """The walls of a stone tower: piers that run unbroken from `up[0]` past the roof, dark spandrels and panes set back between them."""
    wall, spandrel = colours
    for side, n in zip(block.sides, per_side):
        cols = bays(0.6, side.wide - 0.6, n, wide)
        side.grid(wall, up, cols, rows, 0.55, band=spandrel, band_out=-0.35)
        for a, b in zip(cols, cols[1:]):                                     # every pier a step prouder, its head above the parapet
            side.slab(wall, (a[1] + 0.2, b[0] - 0.2), (up[0] + 0.6, up[1] + rise), 0.3, 0.0, "lrt")
            side.face(wall, [(b[0] - 0.2, up[1] - 0.1, 0.0), (a[1] + 0.2, up[1] - 0.1, 0.0), (a[1] + 0.2, up[1] + rise, 0.0), (b[0] - 0.2, up[1] + rise, 0.0)])


@piece("SteppedTower")
def stepped_tower():
    """A stone office tower of about 1930: the setbacks the zoning of 1916 asked for, piers from street to sky, and a slim crown with a mast."""
    p, base = building("GB_SteppedTower_01", rect(30.0, 30.0))
    wall, dark, floor = "wallpaper", SLATE, 3.8
    for side in base.sides:
        cols = bays(0.8, 29.2, 7, 2.6)
        side.grid("rust_dark", (0.0, 6.4), cols, [(0.5, 5.4)], 0.6, fill=kit.only("gold", (3, 0)) if side is base.sides[0] else None)
    base.ledge(wall, 6.1, 0.7, 0.35)
    z = 6.4
    for wide, count, n in ((30.0, 8, 8), (24.0, 7, 6), (17.5, 8, 4)):
        block = Block(p, rect(wide, wide))
        top = z + floor * count + 0.9
        piered(block, (wall, dark), (z, top), (n,) * 4, storeys(z, count, floor, 0.9, 2.3))
        block.parapet(wall, top - 0.9, 0.9, TAR, thick=0.4, over=0.0)
        z = top - 0.9
    for wide, tall, out in ((12.5, 4.6, 0.3), (9.0, 3.8, 0.25), (5.5, 3.2, 0.2)):        # the crown: three short steps with upright fins
        block = Block(p, rect(wide, wide))
        for side in block.sides:
            side.wall(wall, z, z + tall)
            for a, b in bays(0.4, wide - 0.4, 3, wide * 0.14):
                side.slab(dark, (a, b), (z + 0.4, z + tall - 0.8), out - 0.1, 0.0, "lr")
        block.ledge(wall, z + tall - 0.5, 0.5, out)
        block.lid(TAR, z + tall)
        z += tall
    lib.lathe(p, STEEL, [(z, 1.3), (z + 1.6, 1.0), (z + 1.6, 0.5), (z + 4.4, 0.12)], n=8)
    p.box("glow_red", (0, 0, z + 4.5), (0.3, 0.3, 0.3))
    return p


@piece("WhiteBrickFlats")
def white_brick_flats():
    """A white-brick apartment block of the 1960s: level rows of wide windows, balconies stacked on the front, a canopy over a glass lobby."""
    p, body = building("GB_WhiteBrickFlats_01", rect(25.0, 16.6, 0.0, 0.5))
    wall, storey, count = "porcelain", 2.85, 18
    front, right, back, left = body.sides
    base, top = 3.6, 3.6 + storey * count + 0.5
    rows = storeys(base, count, storey, 0.85, 1.5)
    front.grid(SLATE, (0.0, base), bays(0.5, 24.5, 7, 2.9), [(0.2, 2.9)], 0.8, fill=lambda i, j: "office_dark" if i == 3 else None)
    wide = [(1.2, 3.4), (4.2, 6.2), (7.4, 9.6), (10.6, 12.1), (12.9, 14.4), (15.4, 17.6), (18.8, 20.8), (21.6, 23.8)]
    front.grid(wall, (base, top), wide, rows)
    back.grid(wall, (0.0, top), wide[::2] + [(23.0, 24.4)], [(0.9, 2.4)] + rows)
    for side in (right, left):
        side.grid(wall, (0.0, top), bays(0.5, 16.1, 4, 1.7), rows)
    for k in range(1, count):
        floor = base + storey * k
        front.balcony(GREY, (3.9, 9.9), floor, 1.5)
        front.balcony(GREY, (15.1, 21.1), floor, 1.5)
    front.box(WHITE, (10.0, 15.0), (3.0, 3.3), 3.2)
    for u in (10.3, 14.7):
        front.beam(STEEL, (u, 0.0, 2.9), (u, 3.0, 2.9), 0.08, 4)
    body.parapet(wall, top - 0.8, 0.8, cap=STEEL)
    kit.hut(p, wall, (-5.0, -1.0, top - 0.8), (3.0, 5.0, top + 3.4), DARK)
    kit.cooler(p, (7.5, 1.5), top - 0.8)
    return p


def curtain(block, colours, up, per_side, floors, sill=0.85, out=0.22):
    """A curtain wall: a dark band at each floor, one pane to each bay above it, and thin mullions from bottom to top."""
    spandrel, metal = colours
    z0, z1 = up
    tall = (z1 - z0) / floors
    for side, n in zip(block.sides, per_side):
        share = side.wide / n
        for k in range(floors):
            side.slab(spandrel, (0.0, side.wide), (z0 + tall * k, z0 + tall * k + sill), 0.0, -0.12, "t")
            for i in range(n):
                side.pane((share * i + 0.05, share * (i + 1) - 0.05), (z0 + tall * k + sill, z0 + tall * (k + 1)), -0.12)
        for i in range(n + 1):
            u = min(max(share * i, 0.08), side.wide - 0.08)
            side.slab(metal, (u - 0.07, u + 0.07), up, out, -0.12, "lr")


@piece("GlassSlab")
def glass_slab():
    """An office slab in bronze steel and dark glass: an open ground floor on columns round a glass lobby, mullions to the top, a closed plant floor."""
    p, body = building("GB_GlassSlab_01", rect(30.0, 25.0))
    band, metal = "office_dark", BLACK
    lobby = Block(p, rect(23.0, 18.0))
    for side, n in zip(lobby.sides, (5, 4, 5, 4)):
        side.grid(STEEL, (0.0, 7.0), bays(0.1, side.wide - 0.1, n, side.wide / n - 0.35), [(0.1, 6.6)], 0.1)
    for x in (-14.2, -7.1, 0.0, 7.1, 14.2):
        for y in (-11.7, 11.7):
            p.box(metal, (x, y, 3.5), (0.8, 0.8, 7.0))
    for y in (-3.9, 3.9):
        for x in (-14.2, 14.2):
            p.box(metal, (x, y, 3.5), (0.8, 0.8, 7.0))
    body.lid(WHITE, 7.01, up=False)
    curtain(body, (band, metal), (7.0, 112.3), (9, 7, 9, 7), 27, 0.95)
    for side in body.sides:                                                  # the plant floor: louvres instead of windows
        side.wall(metal, 112.3, 119.0)
        for k in range(8):
            side.slab(band, (0.5, side.wide - 0.5), (112.9 + 0.7 * k, 113.2 + 0.7 * k), 0.18, 0.0, "tb")
    body.ledge(band, 118.6, 0.5, 0.25)
    body.parapet(band, 117.8, 1.3, TAR, over=0.25)
    kit.hut(p, band, (-7.0, -4.0, 117.8), (5.0, 5.0, 121.0))
    kit.cooler(p, (9.5, 3.5), 117.8, (4.0, 5.5, 2.2))
    return p


@piece("GlassFlats")
def glass_flats():
    """A glass apartment tower of today: a pale slab edge at every floor, balconies at the corners, a taller top floor with a frame round the roof."""
    p, body = building("GB_GlassFlats_01", rect(21.0, 20.0, 0.0, 0.6))
    edge, storey, count = WHITE, 3.3, 25
    front = body.sides[0]
    for side, n in zip(body.sides, (4, 4, 4, 4)):
        side.grid(SLATE, (0.0, 5.2), bays(0.2, side.wide - 0.2, n, side.wide / n - 0.5), [(0.2, 4.6)], 0.4)
        share = side.wide / n
        for k in range(count):
            z = 5.2 + storey * k
            for i in range(n):
                side.pane((share * i + 0.06, share * (i + 1) - 0.06), (z + 0.1, z + storey - 0.15))
        for i in range(n + 1):
            u = min(max(share * i, 0.1), side.wide - 0.1)
            side.slab(STEEL, (u - 0.1, u + 0.1), (5.2, 5.2 + storey * count), 0.08, -0.05, "lr")
    for k in range(count + 1):
        z = 5.2 + storey * k
        body.ring(edge, [(-0.05, z - 0.16), (0.35, z - 0.16), (0.35, z + 0.14), (-0.05, z + 0.14), *([(-0.05, z - 0.16)] if k == count else [])])
    for k in range(1, count):
        z = 5.2 + storey * k + 0.16
        front.balcony(edge, (-0.3, 5.0), z, 1.7, 0.95)
        front.balcony(edge, (16.0, 21.3), z, 1.7, 0.95)
    top = 5.2 + storey * count
    body.lid(TAR, top + 0.1)
    for side in body.sides:                                                  # an open frame round the roof terrace
        side.box(edge, (0.0, side.wide), (top + 3.1, top + 3.5), 0.0, -0.4)
        for u in (0.2, side.wide / 2):
            side.box(edge, (u - 0.2, u + 0.2), (top + 0.1, top + 3.1), 0.0, -0.4)
    kit.hut(p, SLATE, (-4.5, -2.5, top + 0.1), (4.5, 5.0, top + 3.0))
    front.box(edge, (7.5, 13.5), (4.2, 4.5), 3.0)
    return p


@piece("CornerBank")
def corner_bank():
    """An old bank on a corner: a stone box on a plinth, giant columns along its two street fronts, tall windows between them, a heavy top."""
    p, body = building("GB_CornerBank_01", rect(18.4, 18.4, -0.6, 0.6))
    wall, white = STONE, "linen"
    front, right, back, left = body.sides
    barred = (DARK, "cross")
    for side in (front, right):
        cols = bays(0.9, 17.5, 5, 1.9)
        side.grid(wall, (0.0, 11.0), cols, [(1.6, 6.4), (7.2, 9.4)], 0.5, fill=kit.only("gold", (2, 0)) if side is front else None, bars=barred)
        side.slab(white, (0.0, 18.4), (0.0, 1.2), 1.3)
        for k in range(6):
            side.column(white, 0.9 + 16.6 * k / 5, (1.2, 10.4), 0.52, 0.68, 8)
        side.heads(white, cols, 6.45, 6.9, 0.25, 0.25)
    corner = Block(p, rect(18.4, 18.4, -0.6, 0.6))
    for side in (front, right):
        side.slab(white, (0.0, 18.4), (10.4, 11.6), 1.25)
        side.slab(white, (-0.0, 18.4), (11.6, 12.1), 1.7)
        brackets(side, white, 24, 11.3, 0.3, 1.5, 0.3)
        side.wall(wall, 12.1, 14.4)
        for a, b in bays(0.9, 17.5, 5, 2.4):
            side.slab(white, (a, b), (12.7, 13.8), 0.12)
    lib.block(p, white, (8.6, -10.3, 0.0), (9.9, -8.6, 1.2))                 # the corner where the two plinths and entablatures meet
    lib.block(p, white, (8.6, -9.85, 10.4), (9.85, -8.6, 11.6))
    lib.block(p, white, (8.6, -10.3, 11.6), (10.3, -8.6, 12.1))
    for side in (back, left):
        side.grid(wall, (0.0, 14.4), bays(1.0, 17.4, 4, 1.5), [(2.0, 4.6), (7.2, 9.4)], 0.3)
    corner.parapet(wall, 13.6, 0.8, over=0.15)
    door = bays(0.9, 17.5, 5, 1.9)[2]
    for k in range(4):                                                       # the steps cut through the plinth's front
        front.slab(GREY, (door[0] - 0.6 - 0.2 * k, door[1] + 0.6 + 0.2 * k), (0.0, 1.5 - 0.35 * k), 1.35 + 0.35 * (k + 1), 1.3, "lrt")
    front.box(GREY, (door[0] - 0.5, door[1] + 0.5), (1.2, 1.55), 1.35)
    kit.cooler(p, (-4.0, 3.0), 13.6, (2.6, 4.0, 1.5))
    kit.hut(p, wall, (0.0, 2.0, 13.6), (3.5, 6.0, 16.2), DARK)
    return p


def parking_decks(body, wall, storey, levels):
    """The decks of a garage: their floors and ceilings with a dark core far enough in to see them by, and the rails and posts round them."""
    for k in range(levels):
        z = storey * k
        for side in Block(body.p, rect(27.6, 17.6)).sides:
            side.wall("rubber", z, z + storey)
        if k:
            body.lid(CONCRETE, z + 0.01)
            body.lid(CONCRETE, z - 0.3, up=False)
    for side in body.sides:
        n = round(side.wide / 7.5)
        for z in (storey * (k + 1) for k in range(levels)):
            side.slab(wall, (0.0, side.wide), (z - 0.3, z + 1.05), 0.0, -0.25, "tb")
            side.face(wall, [(side.wide - 0.25, z, -0.25), (0.25, z, -0.25), (0.25, z + 1.05, -0.25), (side.wide - 0.25, z + 1.05, -0.25)])
        for k in range(n + 1):
            u = min(max(side.wide * k / n, 0.35), side.wide - 0.35)
            side.box(wall, (u - 0.35, u + 0.35), (0.0, storey * levels + 1.05), 0.12, -0.5)


@piece("ParkingGarage")
def parking_garage():
    """A parking garage: open decks behind concrete rails, a stair tower at one corner, a way in with a height bar, and cars' lines on the roof."""
    p, body = building("GB_ParkingGarage_01", rect(30.0, 20.0))
    wall, storey, levels = "horn_cream", 3.1, 4
    front, right, back, left = body.sides
    parking_decks(body, wall, storey, levels)
    for side, spans in ((back, [(0.0, 30.0)]), (left, [(0.0, 20.0)]), (right, [(0.0, 20.0)]), (front, [(0.0, 7.5), (22.5, 30.0)])):
        for across in spans:
            side.slab(wall, across, (0.0, 1.05), 0.0, -0.25, "t")
    top = storey * levels
    body.lid("office_dark", top)
    for k in range(9):
        for y in (-8.0, 7.0):
            p.box(WHITE, (-11.0 + 2.6 * k, y, top + 0.03), (0.12, 3.4, 0.06))
    tower = Block(p, rect(5.4, 5.4, 12.6, -7.6))
    t_front, t_right, t_back, t_left = tower.sides
    for side in (t_front, t_right):
        side.grid(BRICK, (0.0, 15.6), [(1.7, 3.7)], storeys(0.0, 4, storey, 0.9, 2.0), 0.25, bars=(WHITE, "cross"))
    t_back.wall(BRICK, 0.0, 15.6)
    t_left.wall(BRICK, 0.0, 15.6)
    tower.parapet(BRICK, 15.0, 0.6, cap=GREY)
    front.box("paint_yellow", (7.9, 22.1), (2.45, 2.6), 0.5, 0.3)            # the height bar on two hangers, and the sign over it
    for u in (9.0, 21.0):
        front.box(DARK, (u - 0.05, u + 0.05), (2.55, 3.0), 0.45, -0.05)
    front.box("label_blue", (13.5, 16.5), (3.3, 6.3), 0.5)
    kit.word(front, WHITE, "P", 14.4, 3.8, 2.0, 0.62, 0.5)
    front.box(AMBER, (14.4, 15.6), (2.6, 2.8), 0.5, 0.3)
    front.box(GREY, (14.6, 15.4), (0.0, 1.1), 1.4, 0.6)                      # the ticket machine on its island between the lanes
    return p


if __name__ == "__main__":
    lib.run(PIECES, "City")
