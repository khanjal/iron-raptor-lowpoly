"""Buildings that make a city read as Chicago, as shells: early skyscrapers, three towers after real ones, a theater, and the streets of flats.

Run:  blender --python art/scripts/city_chicago.py
Sizes and parts are in docs/assets/briefs/city-buildings.md; how a wall is made is in facade_kit.py. The round, the stepped black and the braced tower
follow real buildings of the city; the rest are its common kinds. The elevated railway for these streets is in elevated.py.
"""

import sys
from math import cos, pi, radians, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import facade_kit as kit
from facade_kit import (AMBER, BLACK, BRICK, CONCRETE, CREAM, DARK, GOLD, GREEN, GREY, PANE, RED, ROOF, SLATE, TAR, WARM, WHITE, WOOD, Block,
                        bays, brackets, building, rect, storeys)
from mathutils import Vector

PIECES, piece = lib.registry()
SASH, POST = (WHITE, "rail"), (DARK, "post")
NEAR, FAR = 0.04, 0.1                                                                  # m a flat pane stands off the wall of a tower seen from far away, or the two flicker
TERRACOTTA, LIMESTONE, PORCH = "enamel_white", "stucco", "wood_grey"


def chicago_windows(u0, u1, n, wide, narrow=0.75, gap=0.16):
    """n of the city's three-part windows: a wide fixed pane with a narrow sash on either side of it."""
    cols = []
    for a, b in bays(u0, u1, n, wide):
        cols += [(a, a + narrow), (a + narrow + gap, b - narrow - gap), (b - narrow, b)]
    return cols


def portal(side, u, wide, high, leaves, colour=DARK):
    """A street entrance standing in front of a blind bay: a frame, glass doors, and a pane over them."""
    a, b = u - wide / 2, u + wide / 2
    side.box(colour, (a, b), (0.0, high), 0.1, -0.45)
    for u0, u1 in bays(a + 0.12, b - 0.12, leaves, (wide - 0.24) / leaves - 0.1):
        side.pane((u0, u1), (0.12, 2.5), 0.13)
    side.pane((a + 0.17, b - 0.17), (2.7, high - 0.15), 0.13)


@piece("ChicagoOffice")
def chicago_office():
    """An office block of the 1890s: a two-storey base of shop windows, a plain brick shaft of wide three-part windows, and a deep flat cornice."""
    p, body = building("GB_ChicagoOffice_01", rect(30.0, 24.0))
    wall, trim, storey, count = "fabric_brown", LIMESTONE, 3.9, 12
    base = 8.6
    top = base + storey * count + 4.2
    for side, n in zip(body.sides, (5, 4, 5, 4)):
        ends = (0.6, side.wide - 0.6)
        side.grid(trim, (0.0, base), bays(*ends, n, side.wide / n - 1.5), [(0.5, 4.2), (5.0, 7.7)], 0.4, fill=kit.only((DARK,), (2, 0)) if side is body.sides[0] else None, bars=(DARK, "post"))
        side.grid(wall, (base, top), chicago_windows(*ends, n, side.wide / n - 1.3), storeys(base, count, storey, 0.9, 2.3), 0.3)
        low = base + storey * count
        cols = bays(*ends, 2 * n, 1.5)
        for a, b in cols:                                                    # the attic's small square windows, in frames
            side.slab(trim, (a - 0.2, b + 0.2), (low + 0.9, low + 2.9), 0.08)
            side.pane((a, b), (low + 1.1, low + 2.7), 0.12, POST)
        brackets(side, trim, (2 if side is body.sides[2] else 3) * n, top - 0.75, 0.65, 1.1, 0.3)
    body.ledge(trim, base - 0.2, 0.5, 0.3)
    body.ledge(trim, base + storey * count - 0.1, 0.45, 0.35)
    body.cornice(trim, top - 0.15, 1.0, 1.7)
    body.parapet(wall, top - 0.1, 0.9, over=0.0)
    front = body.sides[0]
    front.box(DARK, (13.0, 17.0), (4.3, 4.6), 1.6, -0.05)
    portal(front, 15.0, 4.5, 4.3, 3)
    kit.hut(p, wall, (-4.0, 0.0, top - 0.1), (4.0, 6.0, top + 3.6), DARK)
    kit.tank(p, (9.0, 6.0), top - 0.1, (1.7, 3.2), 2.4)
    return p


def bay_stack(p, wall, side, u, half, out, up):
    """A stack of slanted bay windows, closed underneath and on top: three panes a storey. up = (low, rows, high)."""
    low, rows, high = up
    spots = [side.at(x, 0.0, o) for x, o in ((u - half, 0.0), (u - half + 0.95, out), (u + half - 0.95, out), (u + half, 0.0))]
    bay = Block(p, [(q.x, q.y) for q in spots])
    for face in bay.sides[:3]:
        face.grid(wall, (low, high), [(0.12, face.wide - 0.12)], rows, 0.12)
    bay.lid(wall, low, up=False)
    bay.lid(wall, high)


@piece("TerracottaOffice")
def terracotta_office():
    """A slim tower of the 1890s in white glazed tile: more glass than wall, slanted bays from the third floor to the top, a thin flat cornice."""
    p, body = building("GB_TerracottaOffice_01", rect(17.0, 26.0, 0.0, 0.4))
    wall, storey, count = TERRACOTTA, 3.95, 13
    low = 8.2
    top = low + storey * count + 1.3
    rows = storeys(low, count, storey, 0.8, 2.6)
    front, right, back, left = body.sides
    for side, mids in ((front, (4.5, 12.5)), (right, (4.5, 13.0, 21.5))):
        side.grid(DARK, (0.0, 4.4), bays(0.2, side.wide - 0.2, len(mids) * 2, side.wide / len(mids) / 2 - 0.4), [(0.4, 3.8)], 0.4, fill=kit.only((DARK,), (1, 0)) if side is front else None)
        side.grid(wall, (4.4, low), bays(0.3, side.wide - 0.3, len(mids) * 2, 3.2), [(5.1, 7.5)], 0.25, bars=(WHITE, "post"))
        edges = [0.0, *[u + d for u in mids for d in (-2.5, 2.5)], side.wide]
        for a, b in zip(edges[::2], edges[1::2]):                            # flat windows between the bays
            n = 1 if b - a < 3.4 else 2
            side.grid(wall, (low, top), bays(a + 0.15, b - 0.15, n, (b - a - 0.3) / n - 0.35), rows, 0.2, span=(a, b))
        for u in mids:
            side.wall(wall, rows[-1][1], top, (u - 2.5, u + 2.5))
            bay_stack(p, wall, side, u, 2.5, 0.85, (low - 0.5, rows, rows[-1][1] + 0.35))
    portal(front, 0.2 + (front.wide - 0.4) * 0.375, 3.4, 3.9, 2, BLACK)
    for side, n in ((back, 3), (left, 6)):
        side.grid("tan_uniform", (0.0, top), bays(0.6, side.wide - 0.6, n, 1.3), storeys(0.6, 2, 3.9, 1.0, 1.9) + rows, 0.15)
    body.ledge(wall, 4.3, 0.35, 0.2)
    body.ledge(wall, top - 0.5, 0.35, 1.15)
    body.parapet(wall, top - 0.8, 0.8)
    kit.hut(p, "tan_uniform", (-3.0, 2.0, top - 0.8), (3.0, 7.0, top + 2.6), DARK)
    return p


@piece("RoundTower")
def round_tower():
    """One of a pair of round river towers: nineteen floors of parking on a ramp, drawn as dark bands, thirty-six of flats with sixteen rounded balconies each, a drum on top."""
    p = lib.Prop("GB_RoundTower_01")
    decks, deck, storey, count = 19, 2.9, 3.05, 36
    low = decks * deck + 2.6
    top = low + storey * count
    park = Block(p, [(17.4 * cos(2 * pi * k / 24), 17.4 * sin(2 * pi * k / 24)) for k in range(24)])
    for k, side in enumerate(park.sides):                                    # the ramp climbs one deck in a turn
        for i in range(decks):
            z = deck * (i + k / 24) + 0.9
            z1 = z + deck / 24
            if z1 < low - 2.2:                                               # the last turn runs out under the roof
                side.face(BLACK, [(0.0, z, NEAR), (side.wide, z1, NEAR), (side.wide, min(z1 + 1.75, low - 1.75), NEAR), (0.0, min(z + 1.75, low - 1.75), NEAR)])
        side.wall(CONCRETE, 0.0, low - 1.6)
    ramp, lobby = park.sides[17], park.sides[18]                             # the two in front: the way in for cars, and the one for people
    ramp.face(BLACK, [(0.5, 0.0, NEAR), (ramp.wide - 0.5, 0.0, NEAR), (ramp.wide - 0.5, 2.4, NEAR), (0.5, 2.4, NEAR)])
    ramp.box(AMBER, (0.5, ramp.wide - 0.5), (2.4, 2.65), 0.12, -0.05)
    portal(lobby, lobby.wide / 2, 3.4, 2.9, 2)
    neck = Block(p, [(12.0 * cos(2 * pi * k / 16), 12.0 * sin(2 * pi * k / 16)) for k in range(16)])
    park.lid(ROOF, low - 1.6)
    for side in neck.sides:
        side.wall(SLATE, low - 1.6, low)
    points = []
    for k in range(16):
        a = 2 * pi * k / 16 - pi / 2
        for turn, reach in ((-radians(11.25), 16.3), (-radians(5.7), 19.4), (radians(5.7), 19.4)):
            points.append((reach * cos(a + turn), reach * sin(a + turn)))
    body = Block(p, points)
    body.lid(CONCRETE, low, up=False)
    for side in body.sides:
        side.wall(CONCRETE, low, top + 1.0)
        for k in range(count):
            side.pane((0.2, side.wide - 0.2), (low + storey * k + 1.1, low + storey * (k + 1) - 0.12), NEAR)
    body.lid(ROOF, top + 1.0)
    lib.lathe(p, CONCRETE, [(top + 0.9, 5.2), (top + 11.0, 5.2)], n=16)
    for k in range(8):
        a = 2 * pi * k / 8
        lib.rod(p, DARK, (5.25 * cos(a), 5.25 * sin(a), top + 1.0), (5.25 * cos(a), 5.25 * sin(a), top + 11.0), 0.2, n=4)
    lib.lathe(p, DARK, [(top + 11.0, 5.5), (top + 11.8, 5.5)], n=16)
    return p


TUBE, FLOOR = 22.9, 4.09
TUBES = ((50, 90, 66), (108, 108, 90), (66, 90, 50))                         # how many floors each of the nine tubes goes up, row by row from the back


@piece("BundledTower")
def bundled_tower():
    """A black office tower of nine square tubes side by side that stop at different heights, with dark plant floors and two white aerials."""
    p = lib.Prop("GB_BundledTower_01")
    wall = "office_dark"

    def tall(i, j):
        return TUBES[i][j] * FLOOR if 0 <= i < 3 and 0 <= j < 3 else 0.0
    for i in range(3):
        for j in range(3):
            x, y, top = (j - 1) * TUBE, (1 - i) * TUBE, tall(i, j)
            tube = Block(p, rect(TUBE, TUBE, x, y))
            for side, beside in zip(tube.sides, (tall(i + 1, j), tall(i, j + 1), tall(i - 1, j), tall(i, j - 1))):
                if beside < top:
                    tube_face(side, wall, beside, top)
            tube.lid(TAR, top)
    for j in (0, 1):
        x, y, top = (j - 1) * TUBE, 0.0, 108 * FLOOR
        lib.lathe(p, WHITE, [(top, 2.2), (top + 12.0, 2.0), (top + 12.5, 1.1), (top + 48.0, 0.9), (top + 49.0, 0.45), (top + 82.0, 0.25)], centre=(x, y), n=8)
        p.box("glow_red", (x, y, top + 82.4), (0.9, 0.9, 0.9))
    return p


def tube_face(side, wall, low, top):
    """One side of a tube from the roof beside it up: a dark wall with a band of glass for every two floors, and black plant floors."""
    side.wall(wall, low, top)
    plant = [k * FLOOR for k in (29, 65, 89, 105)]
    for u in (0.35, side.wide - 0.35):
        side.slab(BLACK, (u - 0.35, u + 0.35), (low, top), 0.25, 0.0, "lr")
    for k in range(round(low / FLOOR / 2), round(top / FLOOR / 2)):
        z = 2 * FLOOR * k
        if any(z - 0.1 <= q < z + 2 * FLOOR - 0.1 for q in plant):
            side.quad(BLACK, (0.7, side.wide - 0.7), (z + 0.2, z + 2 * FLOOR - 0.2), 2 * FAR)
            continue
        for a, b in bays(0.8, side.wide - 0.8, 3, (side.wide - 1.6) / 3 - 0.35):
            side.pane((a, b), (z + 1.5, z + 2 * FLOOR - 0.2), 2 * FAR)


BASE, CROWN, TALL = (80.8, 50.3), (48.8, 30.5), 344.0


def braces(p, steel, spot, lobby):
    """The braces on one face of the braced tower: five and a half crosses, a bar under each, and the corner post."""
    high = (TALL - lobby - 8.0) / 5.5
    for k in range(6):
        a = lobby + high * k
        part = min(1.0, (TALL - 8.0 - a) / high)
        for way in (-1, 1):
            lib.rod(p, steel, spot(way * 0.97, a), spot(way * 0.97 * (1 - 2 * part), a + high * part), 0.55, n=4)
        lib.rod(p, steel, spot(-0.99, a), spot(0.99, a), 0.5, n=4)
    lib.rod(p, steel, spot(-1, 0.1, 0.0), spot(-1, TALL, 0.0), 0.9, n=4)


@piece("BracedTower")
def braced_tower():
    """A black tower that narrows all the way up, its steel braced by big crosses on every face, with two tall aerials."""
    p = lib.Prop("GB_BracedTower_01")
    wall, steel = "metal_dark", BLACK

    def half(z):
        t = z / TALL
        return [(a + (b - a) * t) / 2 for a, b in zip(BASE, CROWN)]

    def spot(face, across, z, out=0.0):
        """A point on one of the four faces: `across` from -1 to 1, or in metres from the middle when given as (metres,)."""
        x, y = half(z)
        wide, deep = (x, y) if face % 2 == 0 else (y, x)
        u = across[0] if isinstance(across, tuple) else across * wide
        px, py = kit.turn([(u, -deep - out)], (0.0, 0.0), face * pi / 2)[0]
        return Vector((px, py, z))
    rows, lobby = 42, 9.0
    step = (TALL - lobby - 8.0) / rows
    for face, n in ((0, 5), (1, 3), (2, 5), (3, 3)):
        kit.inlay.face(p, wall, [spot(face, -1, 0.0), spot(face, 1, 0.0), spot(face, 1, TALL), spot(face, -1, TALL)])
        for k in range(rows + 1):
            z, z1 = (lobby + step * (k - 1) + 1.5, lobby + step * k - 0.2) if k else (0.6, lobby - 1.0)
            wide = half(z1)[face % 2] - 1.3
            for a, b in bays(-wide, wide, n, 2 * wide / n - 0.5):
                kit.inlay.face(p, PANE, [spot(face, (a,), z, 2 * FAR), spot(face, (b,), z, 2 * FAR), spot(face, (b,), z1, 2 * FAR), spot(face, (a,), z1, 2 * FAR)])
        braces(p, steel, lambda across, z, out=0.1, face=face: spot(face, across, z, out), lobby)
        kit.inlay.face(p, BLACK, [spot(face, -0.98, TALL - 7.0, 2 * FAR), spot(face, 0.98, TALL - 7.0, 2 * FAR), spot(face, 0.98, TALL - 1.0, 2 * FAR), spot(face, -0.98, TALL - 1.0, 2 * FAR)])
    roof = Block(p, rect(*CROWN))
    roof.lid(TAR, TALL)
    lib.block(p, DARK, (-16.0, -9.0, TALL - 0.1), (16.0, 9.0, TALL + 6.0))
    for x in (-10.0, 10.0):
        lib.lathe(p, WHITE, [(TALL + 6.0, 1.8), (TALL + 30.0, 1.5), (TALL + 31.0, 0.8), (TALL + 75.0, 0.5), (TALL + 76.0, 0.3), (TALL + 112.0, 0.2)], centre=(x, 0.0), n=6)
        p.box("glow_red", (x, 0.0, TALL + 112.3), (0.8, 0.8, 0.8))
    return p


def clock(side, u, v, r):
    """A clock on a tower: a dark rim, a pale dial, twelve marks and two hands at ten past ten."""
    def disc(colour, radius, out):
        side.face(colour, [(u + radius * cos(2 * pi * k / 20), v + radius * sin(2 * pi * k / 20), out) for k in range(20)])
    disc(DARK, r * 1.14, 0.3)
    disc(WARM, r, 0.36)
    for k in range(12):
        a = pi * k / 6
        c, s, w = cos(a), sin(a), r * 0.045
        side.face(BLACK, [(u + c * q + s * d, v + s * q - c * d, 0.42) for q, d in ((r * 0.76, w), (r * 0.94, w), (r * 0.94, -w), (r * 0.76, -w))])
    for a, reach, w in ((radians(150), 0.5, 0.06), (radians(30), 0.76, 0.045)):
        c, s, w = cos(a), sin(a), r * w
        side.face(BLACK, [(u + c * q + s * d, v + s * q - c * d, 0.42 + reach * 0.05) for q, d in ((-r * 0.1, w), (r * reach, w), (r * reach, -w), (-r * 0.1, -w))])


def ring_of(side, colour, u, v, r):
    """The rim of a clock out to the wall, so that it is a drum and not a plate."""
    rim = [(u + r * cos(2 * pi * k / 20), v + r * sin(2 * pi * k / 20)) for k in range(20)]
    for (a, b), (c, d) in zip(rim, rim[1:] + rim[:1]):
        side.face(colour, [(a, b, 0.3), (a, b, 0.0), (c, d, 0.0), (c, d, 0.3)])


@piece("ClockTowerOffice")
def clock_tower_office():
    """A riverside office building of the 1920s in gleaming white tile: a broad block, and a tower with a clock on every side and a lantern on top."""
    p, block = building("GB_ClockTowerOffice_01", rect(34.0, 26.0))
    wall, storey = TERRACOTTA, 3.8
    base, count = 9.0, 13
    top = base + storey * count + 1.2
    for side, n in zip(block.sides, (9, 7, 9, 7)):
        side.grid(wall, (0.0, base), bays(0.4, side.wide - 0.4, n, 2.4), [(0.5, 4.6), (5.6, 8.0)], 0.35, fill=kit.only((DARK,), (4, 0)) if side is block.sides[0] else None, bars=(DARK, "post"))
        side.grid(wall, (base, top), bays(0.4, side.wide - 0.4, n, 2.0), storeys(base, count, storey, 0.9, 2.1), 0.28, bars=(GREEN, "post"))
        brackets(side, wall, n, top - 0.6, 0.5, 0.7, 0.3)
    portal(block.sides[0], 17.0, 2.9, 4.8, 2, GOLD)
    block.ledge(wall, base - 0.2, 0.5, 0.35)
    block.cornice(wall, top - 0.1, 0.9, 1.1)
    block.parapet(wall, top, 1.0, over=0.0)
    shaft = Block(p, rect(13.0, 13.0, 0.0, -5.5))
    z, rise = top, top + storey * 9
    for side in shaft.sides:
        side.grid(wall, (z, rise + 9.5), bays(0.9, side.wide - 0.9, 4, 1.5), storeys(z, 9, storey, 1.1, 2.0), 0.28)
        for u in (0.45, side.wide - 0.45):
            side.slab(wall, (u - 0.45, u + 0.45), (z, rise + 9.0), 0.3, 0.0, "lr")
        clock(side, side.wide / 2, rise + 4.8, 3.1)
        ring_of(side, DARK, side.wide / 2, rise + 4.8, 3.1 * 1.14)
    shaft.ledge(wall, rise + 0.3, 0.5, 0.5)
    shaft.cornice(wall, rise + 9.0, 0.9, 1.1)
    shaft.lid(ROOF, rise + 9.9)
    z = rise + 9.9
    for half, tall in ((4.6, 7.0), (3.0, 6.0)):                              # two open-looking stages with corner piers
        stage = Block(p, rect(half * 2, half * 2, 0.0, -5.5))
        for side in stage.sides:
            side.grid(wall, (z, z + tall), bays(half * 0.2, side.wide - half * 0.2, 3, half * 0.38), [(z + 0.8, z + tall - 1.4)], 0.3)
        stage.cornice(wall, z + tall - 0.1, 0.6, 0.6)
        stage.lid(ROOF, z + tall + 0.5)
        for dx in (-1, 1):
            for dy in (-1, 1):
                lib.lathe(p, wall, [(z + tall + 0.5, 0.5), (z + tall + 2.6, 0.05)], centre=(dx * (half - 0.4), -5.5 + dy * (half - 0.4)), n=4, phase=pi / 4)
        z += tall + 0.5
    lib.lathe(p, wall, [(z, 1.9), (z + 4.0, 1.7), (z + 4.2, 2.1), (z + 4.6, 2.1), (z + 7.5, 0.7), (z + 11.0, 0.15)], centre=(0.0, -5.5), n=10)
    return p


def porch_stair(side, along, up, deep):
    """One open flight of a back porch, between two decks."""
    a, b = along
    low, z = up
    for out in (deep - 0.5, deep - 1.35):                                # the strings of the stair, and its treads
        lib.skin(side.p, PORCH, [[side.at(u, v, out + d) for u, v in ((a, low), (a + 0.3, low), (b, z), (b - 0.3, z))] for d in (-0.04, 0.04)])
    n = round((z - low) / 0.19)
    for i in range(n):
        t = (i + 0.5) / n
        u, v = a + 0.15 + (b - a - 0.3) * t, low + (z - low) * t
        side.slab(PORCH, (u - 0.13, u + 0.13), (v - 0.02, v + 0.03), deep - 0.54, deep - 1.31, "lrtbk")


def back_porches(side, across, floors, deep=2.4):
    """The grey wooden back porches of a block of flats: a deck at every floor on tall posts, rails, and a stair from each to the next."""
    u0, u1 = across
    top = floors[-1]
    for u in (u0 + 0.1, (u0 + u1) / 2, u1 - 0.1):
        side.box(PORCH, (u - 0.09, u + 0.09), (0.0, top + 2.6), deep, deep - 0.18)
    side.box(PORCH, across, (top + 2.6, top + 2.8), deep + 0.15, 0.0)
    for k, z in enumerate(floors):
        low = floors[k - 1] if k else 0.0
        a, b = (u0 + 0.5, u0 + 0.5 + (z - low) * 1.25)
        hole = max(u0 + 0.2, b - 2.5)                                        # the deck is open over the stair's upper half
        for (c, d), out, back in ((across, deep - 1.4, 0.0), (across, deep, deep - 0.45), ((u0, hole), deep - 0.45, deep - 1.4), ((b, u1), deep - 0.45, deep - 1.4)):
            side.box(PORCH, (c, d), (z - 0.2, z), out, back)
        for v in (0.45, 0.95):
            side.box(PORCH, across, (z + v, z + v + 0.08), deep - 0.05, deep - 0.13)
            for u in (u0 + 0.06, u1 - 0.06):
                side.box(PORCH, (u - 0.04, u + 0.04), (z + v, z + v + 0.08), deep - 0.18, 0.0)
        for u, _ in bays(u0, u1, 9, 0.06):
            side.slab(PORCH, (u, u + 0.06), (z, z + 0.95), deep - 0.07, deep - 0.11, "lrk")
        porch_stair(side, (a, b), (low, z), deep)


@piece("GreystoneFlats")
def greystone_flats():
    """A greystone of three flats: a rounded stone bay beside a stoop and porch, brick sides, and wooden porches with stairs up the back."""
    p, body = building("GB_GreystoneFlats_01", rect(7.0, 15.5, 0.0, 0.2))
    stone, side_wall = LIMESTONE, "tan_uniform"
    front, right, back, left = body.sides
    first, storey = 1.5, 3.4
    top = first + storey * 3 + 0.5
    door, y = [(4.95, 6.35)], front.a.y
    rows = [(first + storey * k + 0.75, first + storey * k + 2.75) for k in range(3)]
    front.grid(stone, (0.0, top), door, [(first, first + 2.5), *rows[1:]], 0.3, span=(4.3, 7.0), fill=kit.only(WOOD, (0, 0)), bars=SASH)
    front.wall(stone, 0.0, top, (0.0, 4.3))
    bow = Block(p, [(-3.3, y), (-2.85, y - 0.85), (-1.95, y - 1.25), (-0.65, y - 1.25), (0.25, y - 0.85), (0.7, y)])
    for side in bow.sides[:5]:
        side.grid(stone, (0.0, top - 0.5), [(0.14, side.wide - 0.14)], [(0.35, 1.0), *rows], 0.14, bars=SASH)
    for z, tall in ((first - 0.15, 0.25), (first + storey - 0.1, 0.25), (first + storey * 2 - 0.1, 0.25)):
        bow.ring(stone, [(0.0, z), (0.12, z), (0.12, z + tall), (0.0, z + tall)])
    bow.cornice(stone, top - 0.55, 0.45, 0.25)
    bow.lid(ROOF, top - 0.1)
    kit.steps(front, LIMESTONE, (4.7, 6.6), 8, first / 8, 0.28, 1.3, first)
    front.box(LIMESTONE, (4.6, 6.7), (0.0, first), 1.3)
    for u in (4.72, 6.58):                                                   # the porch: two columns and a stone balcony over them
        front.column(LIMESTONE, u, (first, first + 2.75), 0.16, 1.1)
    front.box(LIMESTONE, (4.5, 6.8), (first + 2.75, first + 3.05), 1.35)
    front.railing(DARK, (4.55, 6.75), first + 3.05, 1.28, 0.7, posts=5, bars=2)
    for side in (right, left):
        cols = bays(1.0, side.wide - 2.0, 4, 0.8)
        side.grid(side_wall, (0.0, top), cols, rows, 0.12, bars=SASH)
    floors = [first + storey * k for k in range(3)]
    back.grid(side_wall, (0.0, top), [(0.7, 1.6), (3.0, 4.0), (5.2, 6.2)], [(z + 0.05, z + 2.15) for z in floors], 0.12, fill=lambda i, j: WHITE if i == 1 else None)
    back_porches(back, (0.3, 6.7), floors)
    front.slab(stone, (0.0, 7.0), (top - 0.35, top + 0.35), 0.35, -0.3)
    brackets(front, stone, 5, top - 0.75, 0.4, 0.3, 0.2, span=(4.4, 6.9))
    body.parapet(side_wall, top - 0.5, 0.5)
    lib.block(p, side_wall, (2.3, 3.0, top - 0.5), (3.0, 4.0, top + 1.2))
    return p


@piece("TurretFlats")
def turret_flats():
    """A corner building beside the elevated railway: a shop below, two floors of flats, and a round turret with a pointed roof over the corner."""
    p, body = building("GB_TurretFlats_01", [(-4.0, -9.5), (3.0, -9.5), (4.5, -8.0), (4.5, 9.5), (-4.0, 9.5)])
    wall, trim, paint = BRICK, LIMESTONE, GREEN
    front, cut, right, back, left = body.sides
    ground, storey = 4.1, 3.4
    top = ground + storey * 2 + 0.7
    rows = storeys(ground, 2, storey, 0.8, 2.0)
    front.grid(paint, (0.0, ground), [(0.3, 3.3), (3.7, 6.7)], [(0.7, 2.9), (3.05, 3.6)], 0.25)
    cut.grid(paint, (0.0, ground), [(0.45, cut.wide - 0.45)], [(0.1, 2.7), (2.9, 3.6)], 0.25, fill=kit.only(WOOD, (0, 0)))
    right.grid(paint, (0.0, ground), [(0.3, 3.0)], [(0.7, 2.9), (3.05, 3.6)], 0.25, span=(0.0, 3.3))
    right.grid(wall, (0.0, ground), [(7.0, 8.0), (11.0, 12.0), (14.5, 15.6)], [(0.2, 2.5)], 0.2, span=(3.3, right.wide), fill=kit.only(WOOD, (0, 0)), bars=SASH)
    right.box(trim, (6.9, 8.1), (0.0, 0.2), 0.4, -0.05)                      # a step at the side door
    front.grid(wall, (ground, top), [(0.7, 1.75), (2.3, 3.35)], rows, span=(0.0, 7.0), bars=SASH)
    right.grid(wall, (ground, top), bays(2.6, right.wide - 0.4, 6, 1.0), rows, span=(0.0, right.wide), bars=SASH)
    cut.wall(wall, ground, top)
    left.wall(wall, 0.0, top)
    floors = [ground, ground + storey]
    back.grid(wall, (0.0, top), [(1.0, 1.9), (3.6, 4.5), (6.3, 7.2)], [(z + 0.05, z + 2.15) for z in floors], 0.12, fill=lambda i, j: WHITE if i == 1 else None)
    back_porches(back, (0.5, 8.0), floors)
    for side, cols in ((front, [(0.7, 1.75), (2.3, 3.35)]), (right, bays(2.6, right.wide - 0.4, 6, 1.0))):
        for low, high in rows:
            side.heads(trim, cols, high, high + 0.25, 0.08, 0.12)
            side.heads(trim, cols, low - 0.14, low, 0.1, 0.08)
    turret = [(3.1 + 1.95 * cos(2 * pi * k / 12 + pi / 12), -8.1 + 1.95 * sin(2 * pi * k / 12 + pi / 12)) for k in range(12)]
    drum = Block(p, turret)
    for side in drum.sides:
        faces_street = side.n.y < 0.3 and side.n.x > -0.75 and side.n.x - side.n.y > 0.5
        side.grid(wall, (ground - 0.4, top + 0.9), [(0.14, side.wide - 0.14)], rows, 0.1, fill=None if faces_street else kit.only((wall,), (0, 0), (0, 1)), bars=SASH if faces_street else None)
    drum.lid(trim, ground - 0.4, up=False)
    drum.ledge(trim, ground - 0.4, 0.35, 0.12)
    drum.ledge(trim, ground + storey - 0.15, 0.3, 0.1)
    drum.cornice(trim, top + 0.5, 0.45, 0.35)
    lib.lathe(p, GREEN, [(top + 0.94, 2.35), (top + 2.2, 1.55), (top + 5.2, 0.12), (top + 6.2, 0.03)], centre=(3.1, -8.1), n=12, phase=pi / 12)
    for side in (front, right):
        side.slab(trim, (0.0, side.wide), (ground - 0.35, ground), 0.18)
        side.slab(trim, (0.0, side.wide), (top - 0.35, top + 0.1), 0.4, -0.02, "lrtb")
    front.awning("fabric_red", (0.2, 5.0), 3.75, 0.8, 1.1, stripes=CREAM)
    body.parapet(wall, top - 0.5, 0.5)
    lib.block(p, wall, (-3.4, 2.0, top - 0.5), (-2.6, 3.0, top + 1.4))
    return p


@piece("BrickBungalow")
def brick_bungalow():
    """A brick bungalow of the 1920s: one storey over a high basement, a bow of windows in front with stone trim, and a low hipped roof with a dormer."""
    p, body = building("GB_BrickBungalow_01", rect(7.2, 14.5, 0.0, 0.9))
    wall, trim = "rust", LIMESTONE
    front, right, back, left = body.sides
    top, y = 4.5, front.a.y
    row = (2.0, 3.7)
    front.wall(wall, 0.0, top)
    bow = Block(p, [(-3.4, y), (-2.6, y - 1.3), (0.1, y - 1.3), (0.9, y)])
    for side, n in zip(bow.sides[:3], (1, 3, 1)):
        side.grid(wall, (0.0, top), bays(0.15, side.wide - 0.15, n, side.wide / n - 0.3), [(0.35, 1.0), row], 0.12, bars=(WHITE, "cross"))
        side.slab(trim, (0.0, side.wide), (1.75, 2.0), 0.08)
        side.slab(trim, (0.0, side.wide), (1.2, 1.4), 0.06)
    for side in (right, left):
        cols = [(4.0, 5.1), (7.5, 8.4), (11.0, 12.2)] if side is left else [(3.2, 4.3), (6.4, 7.5), (10.0, 11.1)]
        side.grid(wall, (0.0, top), cols, [(0.35, 0.95), row], 0.12, bars=SASH)
    back.grid(wall, (0.0, top), [(0.9, 2.0), (3.2, 4.1), (5.2, 6.3)], [(1.35, 3.6)], 0.12, fill=kit.only(WHITE, (1, 0)), bars=SASH)
    front.door(WOOD, (5.2, 6.2), (1.3, 3.6), 0.04)
    front.frames(trim, [(5.2, 6.2)], (1.3, 3.6), 0.18, 0.08)
    front.box(trim, (4.9, 6.7), (0.0, 1.3), 1.2, -0.05)
    kit.steps(front, CONCRETE, (5.0, 6.6), 7, 1.3 / 7, 0.28, 1.2, 1.3)
    for u in (4.82, 6.78):                                                   # low brick walls beside the steps, with stone caps and urns
        front.box(wall, (u - 0.18, u + 0.18), (0.0, 1.7), 1.5, -0.04)
        front.box(trim, (u - 0.22, u + 0.22), (1.7, 1.82), 1.55, -0.03)
        q = front.at(u, 0.0, 1.25)
        lib.lathe(p, trim, [(1.82, 0.1), (2.0, 0.1), (2.3, 0.2)], centre=(q.x, q.y), n=6)
    back.box(WHITE, (3.0, 4.3), (1.1, 1.3), 1.4)
    kit.steps(back, CONCRETE, (3.1, 4.2), 6, 1.1 / 6, 0.28, 1.4, 1.1)
    kit.hip_roof(body, "roof_red", top, 2.7, 0.55, 3.3)
    eave = Block(p, [(-3.4, y + 1.2), (-3.4, y), (-2.6, y - 1.3), (0.1, y - 1.3), (0.9, y), (0.9, y + 1.2)])
    eave.ring(WHITE, [(0.0, top - 0.02), (0.5, top - 0.02), (0.5, top + 0.18)])
    eave.ring("roof_red", [(0.5, top + 0.18), (-0.9, top + 1.25)])
    eave.lid("roof_red", top + 1.25, -0.9)
    kit.dormer(front, wall, 3.6, top + 1.15, (2.0, 0.95), 1.5, 2.2, "roof_red", WHITE, (WHITE, "post"), 0.5)
    lib.block(p, wall, (2.2, 2.0, top + 0.6), (2.9, 2.8, top + 3.4))
    return p


@piece("CourtyardFlats")
def courtyard_flats():
    """A block of flats of the 1920s round three sides of a garden court open to the street: brick and stone, doorways in the court, a stepped parapet."""
    p = lib.Prop("GB_CourtyardFlats_01")
    wall, trim = "log", LIMESTONE
    body = Block(p, [(-16.0, -17.0), (-5.0, -17.0), (-5.0, 5.5), (5.0, 5.5), (5.0, -17.0), (16.0, -17.0), (16.0, 17.0), (-16.0, 17.0)])
    base, storey, count = 1.4, 3.1, 3
    top = base + storey * count + 0.5
    rows = storeys(base, count, storey, 0.8, 1.75)
    plans = ((3, 2.1), (6, 1.5), (3, 1.7), (6, 1.5), (3, 2.1), (8, 1.2), (8, 1.2), (8, 1.2))
    for k, (side, (n, wide)) in enumerate(zip(body.sides, plans)):
        cols = bays(0.5, side.wide - 0.5, n, wide)
        doors = {1: (1, 4), 2: (1,), 3: (1, 4)}.get(k, ())
        side.grid(trim, (0.0, base), cols, [(0.35, 1.05)], 0.2, fill=kit.only((trim,), *[(i, 0) for i in doors]))
        side.grid(wall, (base, top), cols, rows, 0.2, bars=(WHITE, "post") if wide > 1.6 else SASH, fill=kit.only((wall,), *[(i, 0) for i in doors]))
        if k < 5:
            for low, high in rows:
                side.heads(trim, cols, low - 0.14, low, 0.09, 0.08)
        for i in doors:                                                      # stone doorways with a little gable, over the lowest windows
            court_door(side, trim, sum(cols[i]) / 2, base)
        side.slab(trim, (0.0, side.wide), (top - 0.75, top - 0.55), 0.08, 0.0, "tb")
    for side in (body.sides[0], body.sides[4]):                              # stepped gables over the two street ends, with a stone shield
        side.slab(wall, (3.0, 8.0), (top, top + 0.9), 0.0, -0.3, "lrtk")
        side.slab(trim, (2.9, 8.1), (top + 0.9, top + 1.05), 0.06, -0.34)
        side.slab(trim, (5.0, 6.0), (top - 0.35, top + 0.65), 0.08)
    body.parapet(wall, top - 0.6, 0.6, cap=trim)
    for x, y in ((-10.5, -6.0), (10.5, -6.0), (-10.5, 9.0), (10.5, 9.0), (0.0, 11.0)):
        lib.block(p, wall, (x - 0.7, y - 0.45, top - 0.6), (x + 0.7, y + 0.45, top + 1.3))
    for x in (-3.4, 3.4):                                                    # lamps and pillars at the mouth of the court
        lib.block(p, wall, (x - 0.35, -16.9, 0.0), (x + 0.35, -16.2, 2.0))
        lib.block(p, trim, (x - 0.42, -16.97, 2.0), (x + 0.42, -16.13, 2.15))
        p.box(WARM, (x, -16.55, 2.4), (0.35, 0.35, 0.5))
    return p


def court_door(side, trim, u, base):
    side.slab(trim, (u - 1.15, u + 1.15), (0.0, base + 2.65), 0.3)
    side.door(GREEN, (u - 0.6, u + 0.6), (base - 0.9, base + 1.6), 0.34)
    side.gable(trim, (u - 1.3, u + 1.3), base + 2.65, 0.8, 0.36, 0.0)
    side.box(GREY, (u - 0.9, u + 0.9), (0.0, base - 0.95), 1.3, 0.3)
    side.box(WARM, (u - 0.15, u + 0.15), (base + 1.85, base + 2.2), 0.5, 0.3)


@piece("GrandTheater")
def grand_theater():
    """A movie palace of the 1920s: a cream tiled front with a great arched window, a lit marquee, and a tall sign reading STAGE."""
    p, body = building("GB_GrandTheater_01", rect(20.0, 34.0, 0.0, 1.0))
    wall, trim, top = CREAM, "gold", 23.0
    front, right, back, left = body.sides
    front.grid(RED, (0.0, 4.2), bays(0.4, 19.6, 6, 2.5), [(0.1, 2.9)], 0.5, fill=lambda i, j: GOLD if i in (2, 3) else None)
    front.wall(wall, 4.2, top)
    for a, b in ((-0.02, 3.0), (17.0, 20.02)):                                # the two end piers, with windows one over the other
        front.slab(wall, (a, b), (4.2, top + 1.6), 0.4, -0.4)
        for k in range(4):
            mid = (a + b) / 2
            front.slab(trim, (mid - 0.75, mid + 0.75), (6.9 + 3.6 * k, 9.4 + 3.6 * k), 0.46, 0.4)
            front.pane((mid - 0.55, mid + 0.55), (7.1 + 3.6 * k, 9.2 + 3.6 * k), 0.5, (WHITE, "cross"))
    arch_window(front, 10.0, 7.2, 4.6, 8.0)
    front.slab(trim, (3.0, 17.0), (19.6, 19.9), 0.2)
    for k in range(7):                                                       # round shields along the frieze
        q = front.at(4.0 + 2.0 * k, 21.0, 0.0)
        lib.lathe(p, trim, [(q.y - 0.18, 0.6), (q.y + 0.05, 0.6)], centre=(q.x, q.z), axis="y", n=8)
    front.gable(wall, (3.0, 17.0), top, 2.4, 0.3, -0.4)
    front.slab(trim, (3.0, 17.0), (top - 0.35, top), 0.5, 0.0)
    for side in (right, left):
        side.wall("tan_uniform", 0.0, top)
        side.slab(WOOD, (24.0, 26.0) if side is right else (8.0, 10.0), (0.0, 2.4), 0.06)
    back.wall("tan_uniform", 0.0, top)
    body.parapet("tan_uniform", top - 0.8, 0.8)
    lib.block(p, "tan_uniform", (-9.0, 6.0, top - 0.8), (9.0, 17.9, top + 6.0))        # the house over the stage
    lib.block(p, TAR, (-9.2, 5.8, top + 6.0), (9.2, 18.0, top + 6.25))
    big_marquee(front)
    tall_sign(front, "STAGE", 3.4, (8.0, 22.5))
    return p


def arch_window(side, u, v, half, tall):
    """A great arched window in a gold frame: upright panes, longest in the middle, and a half wheel of solid panels over them."""
    spring = v + tall - half
    def arc(r, out, n=12):
        return [(u + r * cos(pi * k / n), spring + r * sin(pi * k / n), out) for k in range(n + 1)]
    side.face("gold", [(u + half + 0.5, v - 0.4, 0.12), *arc(half + 0.5, 0.12), (u - half - 0.5, v - 0.4, 0.12)])
    side.face(WHITE, [(u + half, v, 0.16), *arc(half, 0.16), (u - half, v, 0.16)])
    for a, b in bays(u - half, u + half, 5, half * 0.4 - 0.25):
        for low, high in ((v + 0.2, v + 1.6), (v + 1.8, spring - 0.1)):
            if high - low > 0.5:
                side.pane((a, b), (low, high), 0.2)
    for k in range(6):                                                       # the half wheel
        a0, a1 = pi * k / 6 + 0.05, pi * (k + 1) / 6 - 0.05
        side.face(SLATE, [(u + r * cos(a), spring + 0.1 + r * sin(a), 0.2) for r, a in ((1.0, a0), (half - 0.35, a0), (half - 0.25, (a0 + a1) / 2), (half - 0.35, a1), (1.0, a1))])
    rim = [(u + half + 0.5, v - 0.4), *[(x, z) for x, z, _ in arc(half + 0.5, 0.0)], (u - half - 0.5, v - 0.4)]
    for (a, b), (c, d) in zip(rim, rim[1:] + rim[:1]):
        side.face("gold", [(a, b, 0.12), (a, b, 0.0), (c, d, 0.0), (c, d, 0.12)])


def big_marquee(front):
    """A deep canopy over the sidewalk: reader boards on three sides between rows of bulbs, and lamps under it."""
    u0, u1, low, high, out = 3.0, 17.0, 4.3, 6.4, 3.4
    front.box(RED, (u0, u1), (low, high), out, 0.05)
    front.quad(WHITE, (u0 + 0.5, u1 - 0.5), (low + 0.5, high - 0.5), out + 0.03)
    for k in range(3):                                                       # lines of letters nobody can read, as on the other boards
        for a, b in ((u0 + 1.2 + 4.2 * k, u0 + 4.6 + 4.2 * k),):
            front.quad(BLACK, (a, b), (low + 1.15, low + 1.4), out + 0.05)
            front.quad(BLACK, (a + 0.4, b - 0.4), (low + 0.7, low + 0.9), out + 0.05)
    for z in (low + 0.2, high - 0.25):
        for a, _ in bays(u0 + 0.2, u1 - 0.2, 20, 0.14):
            front.slab(WARM, (a, a + 0.14), (z - 0.07, z + 0.07), out + 0.07)
    for u, sign in ((u0, -1), (u1, 1)):
        for z in (low + 0.2, high - 0.25):
            front.box(WARM, tuple(sorted((u, u + sign * 0.06))), (z - 0.07, z + 0.07), out - 0.2, 0.4)
        front.box(WHITE, tuple(sorted((u, u + sign * 0.04))), (low + 0.5, high - 0.5), out - 0.4, 0.6)
    for a, b in bays(u0 + 0.5, u1 - 0.5, 4, 2.4):
        front.face(WARM, [(a, low - 0.02, 0.8), (b, low - 0.02, 0.8), (b, low - 0.02, out - 0.5), (a, low - 0.02, out - 0.5)])


def tall_sign(front, text, u, up):
    """A sign edge-on to the street, its letters one over the other on both cheeks, in a border of bulbs."""
    low, high = up
    a, b = u - 0.35, u + 0.35
    front.box(RED, (a, b), (low, high), 3.3, 0.9)
    front.box(GOLD, (a - 0.06, b + 0.06), (high, high + 0.3), 3.45, 0.8)
    front.box(GOLD, (a - 0.06, b + 0.06), (low - 0.3, low), 3.45, 0.8)
    for v in (low + 0.8, high - 0.8):
        front.box(DARK, (u - 0.1, u + 0.1), (v - 0.1, v + 0.1), 0.95, -0.02)
    n = 22
    for k in range(n):
        v = low + (high - low) * (k + 0.5) / n
        front.box(WARM, (a - 0.05, b + 0.05), (v - 0.09, v + 0.09), 3.36, 3.18)
    step = (high - low - 0.6) / len(text)
    unit = step * 0.78 / 5
    for cheek, sign in ((a, -1), (b, 1)):
        for k, letter in enumerate(text):
            z = high - 0.45 - step * (k + 1) + step * 0.2
            for x0, y0, x1, y1 in kit.LETTERS[letter]:                       # read from the sidewalk: left is away from the wall on one cheek, near it on the other
                outs = sorted(2.05 + sign * unit * (1.5 - x) for x in (x0, x1))
                front.box(WARM, tuple(sorted((cheek, cheek + sign * 0.07))), (z + y0 * unit, z + y1 * unit), outs[1], outs[0])


if __name__ == "__main__":
    lib.run(PIECES, "City")
