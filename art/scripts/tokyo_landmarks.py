"""The red brick station, its office towers, a temple and a very tall lattice tower in Tokyo, each after the kind and size of a real one with details of its own,
as shells for the view from a window.

Run:  blender --python art/scripts/tokyo_landmarks.py
What each stands for, which street its front looks on and what was changed is in docs/assets/briefs/tokyo-corners.md. No real name, statue or writing.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import facade_kit as kit
from facade_kit import DARK, GREY, SLATE, STEEL, Block, bays, rect
from landmark_kit import (FAR, arched, cap, circle, columns, disc, dome, dome_ribs, doorway, dotted, drum, even, mansard, spire, striped)

PIECES, piece = lib.registry()
BRICK, PALE, STONE, WOOD, COPPER = "brick", "paint_white", "linen", "dark_brown", "siding_green"
VERMILION, TILE, PLASTER, BRONZE, STEELWORK = "label_red", "shingle", "enamel_white", "rust_dark", "label_white"
SIDES = (-1, 1)
STATION_ROWS = [(1.4, 4.4), (7.2, 10.2), (12.6, 15.0)]
EAVES = 17.0
BANDS = ((5.4, 0.7), (11.2, 0.4), (15.8, 1.2))                                # height and thickness of the white bands over the base


# ===== The red brick station ======================================================================================

def brick_side(side, n, edge=0.0, doors=()):
    """Three storeys of the station: white-framed windows in red brick, a white pier between the bays and white bands all along."""
    side.wall(BRICK, 0.0, EAVES)
    for k, (a, b) in enumerate(bays(edge, side.wide - edge, n, 1.7)):
        for j, (low, high) in enumerate(STATION_ROWS):
            if j == 0 and k in doors:
                doorway(side, (a + b) / 2, 2.4, 4.6, WOOD, 2, 0.25, gap=0.06)
                continue
            side.quad(PALE, (a - 0.3, b + 0.3), (low - 0.3, high + 0.4), 0.05)
            side.pane((a, b), (low, high), 0.1)
    base_band(side, [sum(bays(edge, side.wide - edge, n, 0.0)[k]) / 2 for k in doors])


def base_band(side, doors=()):
    """The white bands along a wall; the lowest one leaves the doors free."""
    edges = [0.0, *(u + s * 1.5 for u in doors for s in SIDES), side.wide]
    for a, b in zip(edges[::2], edges[1::2]):
        side.slab(PALE, (a, b), (0.0, 0.9), 0.35)
    for v, tall in BANDS:
        side.slab(PALE, (0.0, side.wide), (v, v + tall), 0.35)


def station_roof(body):
    """The slate roof all pieces share, so that it runs on from one to the next: steep at the front and the back, upright at the ends."""
    for side in body.sides[::2]:
        side.face(SLATE, [(0.0, EAVES, 0.35), (side.wide, EAVES, 0.35), (side.wide, EAVES + 4.6, -4.5), (0.0, EAVES + 4.6, -4.5)])
    for side in body.sides[1::2]:
        side.face(BRICK, [(-0.35, EAVES, 0.0), (19.35, EAVES, 0.0), (14.5, EAVES + 4.6, 0.0), (4.5, EAVES + 4.6, 0.0)])
    x0, x1 = min(q[0] for q in body.points), max(q[0] for q in body.points)
    Block(body.p, [(x0, -5.0), (x1, -5.0), (x1, 5.0), (x0, 5.0)]).lid(kit.ROOF, EAVES + 4.6)


def brick_piers(side, n, edge=0.0):
    """A white pier between every two bays, from the first band to the eaves."""
    for k in range(1, n):
        u = edge + (side.wide - 2 * edge) * k / n
        side.slab(PALE, (u - 0.3, u + 0.3), (6.1, 15.8), 0.3, 0.0, "lr")


@piece("BrickStationWing")
def brick_station_wing():
    """A piece of a very long red brick station, made to stand end to end with itself: three storeys with white bands and a slate roof with dormers."""
    p = lib.Prop("GB_BrickStationWing_01")
    body = Block(p, rect(50.0, 19.0))
    for side in body.sides[::2]:
        brick_side(side, 11, 0.0, (5,))
        brick_piers(side, 11)
        side.slab(PALE, (0.0, 0.3), (6.1, 15.8), 0.3, 0.0, "lr")              # half a pier at each end; the next piece has the other half
        side.slab(PALE, (49.7, 50.0), (6.1, 15.8), 0.3, 0.0, "lr")
        for a, b in bays(0.0, 50.0, 5, 0.0):
            kit.dormer(side, PALE, (a + b) / 2, EAVES + 0.9, (1.9, 2.2), 0.6, 2.6, SLATE, peak=0.8)
    for side in body.sides[1::2]:
        side.wall(BRICK, 0.0, EAVES)
    station_roof(body)
    return p


def gable_front(side):
    """The front of the middle part: three arched doors, three tall arched windows over them, and a white gable with a round window."""
    for u in (3.4, 8.5, 13.6):
        arched(side, PALE, u, 1.9, (0.0, 4.0), 0.06, 8, False)
        doorway(side, u, 2.9, 4.4, WOOD, 2, 0.25, gap=0.06)
        arched(side, PALE, u, 1.5, (8.0, 12.6), 0.06, 8, False)
        side.pane((u - 1.0, u + 1.0), (8.4, 12.6), 0.12)
    for v, tall in ((6.5, 0.7), (15.6, 0.7), (18.8, 1.2)):
        side.slab(PALE, (0.0, 17.0), (v, v + tall), 0.4)
    side.gable(PALE, (-0.2, 17.2), 20.0, 5.2, 0.4, -8.0)
    disc(side, DARK, 8.5, 21.9, 1.2, 0.46, 12)


def station_tower(p, x, y):
    """A small square tower beside the gable, with a steep slate roof that comes almost to a point."""
    tower = Block(p, rect(6.0, 6.0, x, y))
    for side in tower.sides:
        side.wall(BRICK, 0.0, 22.0)
    for side in tower.sides[0 if y < 0.0 else 2::4]:
        for low, high in (*STATION_ROWS, (17.8, 20.0)):
            side.quad(PALE, (1.9, 4.1), (low - 0.3, high + 0.4), 0.05)
            side.pane((2.2, 3.8), (low, high), 0.1)
    for v, tall, out in ((5.4, 0.7, 0.35), (11.2, 0.4, 0.35), (16.0, 1.0, 0.45), (21.0, 1.0, 0.7)):
        tower.ledge(PALE, v, tall, out)
    mansard(tower, SLATE, 22.0, 6.4, 2.7)


@piece("BrickStationMiddle")
def brick_station_middle():
    """The middle of the red brick station: a broad front with a white gable over the doors, between two small square towers with steep slate roofs, the same at the back."""
    p = lib.Prop("GB_BrickStationMiddle_01")
    body = Block(p, rect(55.0, 19.0))
    for side in body.sides[::2]:
        brick_side_at(side, (2.4, 6.4, 10.4, 44.6, 48.6, 52.6))
    for side in body.sides[1::2]:
        side.wall(BRICK, 0.0, EAVES)
    station_roof(body)
    centre = Block(p, rect(17.0, 24.0))
    for side in centre.sides:
        side.wall(BRICK, 0.0, 20.0)
    for side in centre.sides[::2]:
        gable_front(side)
    centre.lid(SLATE, 20.0)
    for s in SIDES:
        for t in SIDES:
            station_tower(p, s * 11.5, t * 8.0)
    return p


def corner_windows(side):
    """A slim window in every storey on a slanting side of the hall, next to its front or back corner."""
    u = 1.4 if abs(side.at(0.0, 0.0).y) > abs(side.at(side.wide, 0.0).y) else side.wide - 1.4
    for low, high in STATION_ROWS:
        side.quad(PALE, (u - 0.7, u + 0.7), (low - 0.3, high + 0.4), 0.05)
        side.pane((u - 0.45, u + 0.45), (low, high), 0.1)
    side.slab(PALE, (0.0, side.wide), (0.0, 0.9), 0.35)


@piece("BrickStationDome")
def brick_station_dome():
    """The end of the red brick station: an eight-sided hall with tall arched windows under a helmet of slate with copper ribs and a white lantern, and a
    short wing on both sides of it."""
    p = lib.Prop("GB_BrickStationDome_01")
    wings = Block(p, rect(40.0, 19.0))
    for side in wings.sides[::2]:
        brick_side_at(side, (2.6, 6.2, 33.8, 37.4))
    for side in wings.sides[1::2]:
        brick_side(side, 4, 0.5)
    station_roof(wings)
    hall = Block(p, circle(12.4, 8))
    for side in hall.sides:
        side.wall(BRICK, 0.0, 23.0)
        mid = side.wide / 2
        if abs(side.n.y) < 0.9:
            if abs(side.n.y) > 0.3:                                          # only a strip of these stands out of the wings
                corner_windows(side)
            continue
        arched(side, PALE, mid, 2.5, (8.0, 14.6), 0.06, 8, False)
        for a, b in ((-1.9, -0.15), (0.15, 1.9)):
            side.pane((mid + a, mid + b), (8.5, 14.6), 0.12)
        arched(side, PALE, mid, 2.3, (0.0, 3.0), 0.06, 8, False)
        doorway(side, mid, 3.4, 4.2, WOOD, 2, 0.25, gap=0.06)
        for across in ((0.0, mid - 2.35), (mid + 2.35, side.wide)):
            side.slab(PALE, across, (0.0, 0.9), 0.35)
    for v, tall, out in ((5.4, 0.7, 0.4), (17.4, 0.8, 0.5), (21.8, 1.2, 0.9)):
        hall.ledge(PALE, v, tall, out)
    hall.lid(SLATE, 23.0)
    rings = dome(p, SLATE, (0.0, 0.0), 22.9, 11.8, 8.4, 8, 0.62, 5, 0.2)
    dome_ribs(p, COPPER, (0.0, 0.0), rings, 8, 0.28, 0.2)
    lib.lathe(p, PALE, [(31.15, 2.9), (31.5, 2.9)], centre=(0.0, 0.0), n=8, phase=pi / 8)
    drum(p, PALE, (0.0, 0.0), 2.1, (31.0, 33.6), 8, (31.5, 33.0), 0.5, 0.06, 0.0)
    spire(p, COPPER, (0.0, 0.0), [(33.5, 2.5), (34.6, 1.4), (37.0, 0.0)], 8)
    return p


def brick_side_at(side, places):
    """A long side of the station with windows at the given places only, where a hall or a tower stands in front of the rest."""
    side.wall(BRICK, 0.0, EAVES)
    for u in places:
        for low, high in STATION_ROWS:
            side.quad(PALE, (u - 1.15, u + 1.15), (low - 0.3, high + 0.4), 0.05)
            side.pane((u - 0.85, u + 0.85), (low, high), 0.1)
    base_band(side)


@piece("StationOffices")
def station_offices():
    """An office tower over an old-style base: 31 m of pale stone with tall windows at the street, and a glass tower with slim piers set back above it."""
    p = lib.Prop("GB_StationOffices_01")
    base = Block(p, rect(50.0, 50.0))
    for k, side in enumerate(base.sides):
        doors = [(25.0, 9.0, 7.0)] if k in (0, 2) else []
        dotted(side, STONE, (0.0, 31.0), columns(side, 10, 0.5, 2.0), [(1.0, 5.6), (9.0, 13.2), (14.6, 18.8), (20.2, 24.4), (26.6, 28.6)], FAR, doors)
        for j in range(11):
            u = 2.0 + 46.0 * j / 10
            side.slab(STONE, (u - 0.6, u + 0.6), (8.0, 25.2), 0.6, 0.0, "lr")
        if doors:
            doorway(side, 25.0, 7.6, 6.4, STEEL, 4, 0.4, gap=FAR)
    base.ledge(STONE, 6.8, 1.2, 0.9)
    base.cornice(STONE, 25.0, 1.2, 1.0)
    base.cornice(STONE, 29.6, 1.4, 1.2)
    cap(base, STONE, 31.9, 0.9, kit.ROOF, 0.1)
    tower = Block(p, rect(42.0, 40.0, 0.0, 3.0))
    for side in tower.sides:
        striped(side, (PALE, GREY), (31.0, 174.0), 9, even(33.0, 172.0, 18, 0.72), 0.78, 0.6, FAR, 1.2, (1.5, 2.0))
    cap(tower, PALE, 175.0, 1.6, kit.ROOF, 0.4)
    crown = Block(p, rect(30.0, 28.0, 0.0, 3.0))
    for side in crown.sides:
        side.wall(GREY, 174.0, 179.0)
    cap(crown, PALE, 180.0, 1.4, kit.ROOF, 0.3)
    return p


# ===== The temple =================================================================================================

def swept_ring(half, lift, z, at=(0.0, 0.0)):
    """A rectangle of twelve points whose corners are `lift` higher than the middles of its sides."""
    (x, y), (cx, cy) = half, at
    places = [(-1, -1), (-0.6, -1), (0.6, -1), (1, -1), (1, -0.6), (1, 0.6), (1, 1), (0.6, 1), (-0.6, 1), (-1, 1), (-1, 0.6), (-1, -0.6)]
    return [(cx + a * x, cy + b * y, z + (lift if abs(a) == abs(b) else 0.0)) for a, b in places]


def swept_roof(p, eave, top, up, lift, colour=TILE, thick=0.35):
    """A tiled roof with its corners turned up: from the half sizes `eave` at up[0] in a hollow curve to `top` at up[1], with a red underside."""
    low, high = up
    lib.skin(p, VERMILION, [swept_ring((eave[0] * 0.98, eave[1] * 0.98), lift, low - thick * 0.5), swept_ring(eave, lift, low)])
    rings = [swept_ring(eave, lift, low), swept_ring(eave, lift, low + thick)]
    for t in (0.35, 0.7, 1.0):
        half = [a + (b - a) * t for a, b in zip(eave, top)]
        rings.append(swept_ring(half, lift * (1 - t) ** 2, low + thick + (high - low - thick) * t ** 1.5))
    lib.skin(p, colour, rings)


def ridge_roof(p, half, up, colour=TILE, gable=PLASTER):
    """The upper part of a temple roof: a steep pitched roof along x with white gable ends and a heavy ridge with turned-up ends."""
    (x, y), (low, high) = half, up
    kit.gable_roof(p, colour, (x * 2, y * 2), low, high - low, 0.5, "x", 0.3, gable, ends=0.7)
    lib.block(p, colour, (-x - 0.9, -0.35, high - 0.1), (x + 0.9, 0.35, high + 0.8))
    for s in SIDES:
        a, b = sorted((s * (x + 0.2), s * (x + 1.1)))
        lib.block(p, colour, (a, -0.35, high + 0.75), (b, 0.35, high + 1.4))


def gate_screen(p, s):
    """One side of the gate beside the way through: a lattice at the front and the back with a closed foot and head, between two white walls."""
    x0, x1 = sorted((s * 2.3, s * 4.4))
    for y in (-1.9, 1.9):
        for side in Block(p, rect(x1 - x0, 0.2, (x0 + x1) / 2, y)).sides:
            side.wall(VERMILION, 0.3, 1.5)
            side.wall(PLASTER, 4.9, 5.9)
        for z in (0.3, 1.5, 4.9):
            lib.block(p, VERMILION, (x0, y - 0.16, z - 0.1), (x1, y + 0.16, z + 0.12))
        for k in range(6):
            x = x0 + (x1 - x0) * (k + 0.5) / 6
            lib.block(p, VERMILION, (x - 0.05, y - 0.05, 1.5), (x + 0.05, y + 0.05, 4.9))
    for x in (s * 4.6, s * 2.1):
        lib.block(p, PLASTER, (x - 0.08, -1.7, 0.3), (x + 0.08, 1.7, 5.9))


@piece("LanternGate")
def lantern_gate():
    """A red temple gate: eight round posts, a lattice screen on both sides of the way through, a very large blank paper lantern, pale with red bands, in the
    middle and a tiled roof with turned-up corners."""
    p = lib.Prop("GB_LanternGate_01")
    for x in (-4.6, -2.1, 2.1, 4.6):
        for y in (-1.9, 1.9):
            lib.lathe(p, GREY, [(0.0, 0.5), (0.3, 0.45)], centre=(x, y), n=8)
            lib.lathe(p, VERMILION, [(0.25, 0.32), (7.0, 0.3)], centre=(x, y), n=8)
    for s in SIDES:
        gate_screen(p, s)
    for z, tall in ((5.85, 0.5), (6.7, 0.5)):
        for y in (-1.9, 1.9):
            lib.block(p, VERMILION, (-5.3, y - 0.2, z), (5.3, y + 0.2, z + tall))
        for x in (-4.6, -2.1, 2.1, 4.6):
            lib.block(p, VERMILION, (x - 0.18, -2.4, z + 0.06), (x + 0.18, 2.4, z + tall - 0.06))
    lib.block(p, PLASTER, (-4.9, -2.0, 7.1), (4.9, 2.0, 7.9))
    lib.lathe(p, DARK, [(2.1, 1.0), (2.4, 1.1), (2.4, 0.95)], centre=(0.0, 0.0), n=14)
    for paint, rings in (("cloth_red", [(2.35, 1.0), (2.9, 1.48)]), (PALE, [(2.9, 1.48), (4.05, 1.65), (5.2, 1.48)]), ("cloth_red", [(5.2, 1.48), (5.7, 1.0)])):
        lib.lathe(p, paint, rings, centre=(0.0, 0.0), n=14)
    lib.lathe(p, DARK, [(5.65, 0.95), (5.65, 1.1), (5.95, 1.0)], centre=(0.0, 0.0), n=14)
    lib.rod(p, DARK, (0.0, 0.0, 5.9), (0.0, 0.0, 7.2), 0.1, n=5)
    swept_roof(p, (6.1, 3.6), (4.9, 1.9), (7.8, 9.2), 0.45)
    ridge_roof(p, (4.6, 1.9), (9.1, 11.0))
    return p


def balcony(p, half, z):
    """A narrow walk with a red railing round a story of the pagoda."""
    deck = Block(p, rect(half * 2 + 1.3, half * 2 + 1.3))
    deck.ring(VERMILION, [(-0.6, z + 0.1), (0.0, z + 0.1), (0.0, z + 0.3), (-0.6, z + 0.3)])
    for side in deck.sides:
        side.beam(VERMILION, (0.0, z + 1.0, -0.05), (side.wide, z + 1.0, -0.05), 0.07)
        for j in range(5):
            u = 0.05 + (side.wide - 0.1) * j / 4
            side.beam(VERMILION, (u, z + 0.25, -0.05), (u, z + 1.0, -0.05), 0.05)


def bronze_spire(p, z):
    """The spire of the pagoda: a square foot and a mast with nine rings."""
    lib.block(p, BRONZE, (-0.7, -0.7, z - 1.5), (0.7, 0.7, z + 0.6))
    lib.lathe(p, BRONZE, [(z + 0.5, 0.22), (47.0, 0.14), (48.0, 0.0)], centre=(0.0, 0.0), n=6)
    for k in range(9):
        v, r = z + 2.0 + k, 0.95 - 0.05 * k
        lib.lathe(p, BRONZE, [(v, r * 0.7), (v, r), (v + 0.25, r), (v + 0.25, r * 0.7)], centre=(0.0, 0.0), n=8)


@piece("FiveStoryPagoda")
def five_story_pagoda():
    """A red five-story pagoda: five wide tiled roofs with turned-up corners, each a little smaller than the one below, balconies between them and a tall bronze
    spire with nine rings."""
    p = lib.Prop("GB_FiveStoryPagoda_01")
    lib.block(p, GREY, (-5.0, -5.0, 0.0), (5.0, 5.0, 1.0))
    for s in SIDES:
        for k in range(4):
            out = 5.0 + 0.3 * k
            a, b = sorted((s * out, s * (out + 0.3)))
            lib.block(p, GREY, (-1.4, a, 0.0), (1.4, b, 0.8 - 0.2 * k))
    z = 1.0
    for k in range(5):
        half, tall = 3.1 - 0.22 * k, 4.3 if k == 0 else 3.3
        body = Block(p, rect(half * 2, half * 2))
        for side in body.sides:
            pagoda_side(side, z, tall, k == 0)
        if k:
            balcony(p, half, z)
        eave = 5.0 - 0.3 * k
        last = k == 4
        swept_roof(p, (eave, eave), (0.5, 0.5) if last else (half - 0.1, half - 0.1), (z + tall, z + tall + (4.2 if last else 2.6)), 0.5)
        z += tall + 2.4
    bronze_spire(p, 33.6)
    return p


def pagoda_side(side, z, tall, door):
    """One side of a story: white plaster between four red posts, a dark door or a lattice window in the middle."""
    w = side.wide
    side.wall(PLASTER, z, z + tall + 0.6)
    for u in (0.2, w * 0.33, w * 0.67, w - 0.2):
        side.slab(VERMILION, (u - 0.2, u + 0.2), (z, z + tall), 0.15, 0.0, "lr")
    for v in (z, z + tall * 0.72):
        side.slab(VERMILION, (0.0, w), (v, v + 0.3), 0.2, 0.0, "tb")
    side.slab(VERMILION, (-0.5, w + 0.5), (z + tall - 0.5, z + tall + 0.1), 0.7)
    side.quad(BRONZE if door else COPPER, (w * 0.38, w * 0.62), (z + (0.3 if door else 0.9), z + tall * 0.72), 0.06)


def hall_side(side, n, front):
    """One side of the temple hall: a window in each of the n fields between the posts outside, less the two at the ends, and doors in the middle of the front."""
    side.wall(PLASTER, 2.3, 12.5)
    for j, (a, b) in enumerate(bays(-1.8, side.wide + 1.8, n, 2.4)[1:-1]):
        if front and j in (1, 2, 3):
            doorway(side, (a + b) / 2, 2.5, 7.4, VERMILION, 2, 0.15, 2.4, 0.06)
        else:
            side.slab(VERMILION, (a, b), (4.0, 7.4), 0.1)
            side.pane((a + 0.2, b - 0.2), (4.2, 7.2), 0.16)
    for v in (7.9, 10.4):
        side.slab(VERMILION, (0.0, side.wide), (v, v + 0.5), 0.2, 0.0, "tb")
    for across in ((0.0, 6.9), (18.1, 25.0)) if front else ((0.0, side.wide),):    # the lowest rail stops at the doors
        side.slab(VERMILION, across, (3.0, 3.5), 0.2)


@piece("TempleHall")
def temple_hall():
    """A very large temple hall: red posts round white walls on a stone platform with wide steps, and a huge tiled roof in two parts, hipped below and with a
    gable at each end above."""
    p = lib.Prop("GB_TempleHall_01")
    base = Block(p, rect(31.0, 27.0))
    base.ring(GREY, [(0.0, 0.0), (0.0, 2.4)])
    base.lid(GREY, 2.4)
    kit.steps(base.sides[0], GREY, (7.5, 23.5), 12, 0.2, 0.32)
    hall = Block(p, rect(25.0, 21.0))
    for k, side in enumerate(hall.sides):
        hall_side(side, 7 - k % 2, k == 0)
    for k, side in enumerate(Block(p, rect(28.6, 24.6)).sides):
        n = 7 - k % 2
        for j in range(n):
            at = side.at(side.wide * j / n, 0.0)
            lib.lathe(p, VERMILION, [(2.35, 0.42), (11.6, 0.4)], centre=(at.x, at.y), n=6)
        side.slab(VERMILION, (-0.3, side.wide + 0.3), (10.6, 11.7), 0.3, -0.3)
    swept_roof(p, (17.2, 16.0), (12.4, 8.6), (11.9, 18.6), 1.1, TILE, 0.6)
    ridge_roof(p, (11.6, 8.4), (18.4, 27.4))
    return p


# ===== The tall tower =============================================================================================

def tower_radius(z):
    """How far the lattice's corners stand from the axis at height z: wide feet that draw in fast, then a nearly straight shaft."""
    return 10.5 + 23.5 * (1.0 - min(z, 420.0) / 420.0) ** 2.2


def lattice_stage(p, low, high, thick):
    """One stage of the lattice: a leaning post on each of six corners, a ring of beams at its head and a cross in every field."""
    def spot(k, z):
        a = pi * k / 3 + pi / 6
        return tower_radius(z) * cos(a), tower_radius(z) * sin(a), z
    for k in range(6):
        lib.rod(p, STEELWORK, spot(k, low), spot(k, high), thick, n=4)
        lib.rod(p, STEELWORK, spot(k, high), spot(k + 1, high), thick * 0.6, n=3)
        lib.rod(p, STEELWORK, spot(k, low), spot(k + 1, high), thick * 0.55, n=3)
        lib.rod(p, STEELWORK, spot(k + 1, low), spot(k, high), thick * 0.55, n=3)


def sky_deck(p, z, r, tall):
    """A round deck in the shape of a drum with a sloping foot, glass all round and a line of pale light."""
    lib.lathe(p, STEELWORK, [(z - 7.0, r * 0.6), (z, r)], centre=(0.0, 0.0), n=18, phase=pi / 18)
    drum(p, STEELWORK, (0.0, 0.0), r, (z, z + tall), 18, (z + tall * 0.2, z + tall * 0.8), 0.8, FAR, 0.3)
    for v in (z - 0.4, z + tall - 0.8):
        Block(p, circle(r, 18)).ledge("glow_white", v, 0.8, 0.6)
    lib.lathe(p, GREY, [(z + tall, r), (z + tall + 3.0, r * 0.5)], centre=(0.0, 0.0), n=18, phase=pi / 18)


@piece("PaleLatticeTower")
def pale_lattice_tower():
    """A lattice tower of 634 m: six white posts on a wide six-sided foot that draw in to a slim shaft, one tall deck of three glass rings, each smaller than the one below, and a stepped mast."""
    p = lib.Prop("GB_PaleLatticeTower_01")
    levels = [0.0, 52.0, 102.0, 150.0, 196.0, 240.0, 282.0, 322.0, 362.0, 415.0, 468.0]
    for k, (low, high) in enumerate(zip(levels, levels[1:])):
        lattice_stage(p, low + (0.8 if k == 0 else 0.0), high, 2.0 - 0.1 * k)
    for k in range(6):
        a = pi * k / 3 + pi / 6
        spot = (tower_radius(0.0) * cos(a), tower_radius(0.0) * sin(a))
        lib.lathe(p, GREY, [(0.0, 3.4), (1.4, 3.0)], centre=spot, n=6)
    lib.lathe(p, GREY, [(0.0, 5.2), (470.0, 4.2)], centre=(0.0, 0.0), n=10)
    house = Block(p, circle(20.0, 6, turn=0.0))
    for side in house.sides:
        side.wall(STEELWORK, 0.0, 12.0)
        for across in columns(side, 5, 0.8, 1.0):
            for row in ((5.8, 10.6),):
                side.pane(across, row, FAR)
        doorway(side, side.wide / 2, 6.0, 4.4, STEEL, 3, 0.4, gap=FAR)
    cap(house, STEELWORK, 12.9, 1.0, kit.ROOF, 0.4)
    for z, r in ((364.0, 25.0), (381.0, 20.5), (398.0, 16.0)):
        sky_deck(p, z, r, 11.0)
    for r, low, high in ((5.0, 468.0, 520.0), (3.4, 519.0, 578.0), (1.8, 577.0, 634.0)):
        lib.lathe(p, STEELWORK, [(low, r), (high, r)], centre=(0.0, 0.0), n=8)
        lib.lathe(p, "glow_white", [(high - 1.6, r + 0.05), (high - 1.6, r + 0.5), (high - 0.4, r + 0.5), (high - 0.4, r + 0.05)], centre=(0.0, 0.0), n=8)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "City")
