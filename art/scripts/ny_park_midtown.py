"""Buildings along Central Park, at the East River and in Midtown New York, after the real ones in outline and size, as shells for the view from a window.

Run:  blender --python art/scripts/ny_park_midtown.py
Which street each front looks on, sizes, sources and parts are in docs/assets/briefs/new-york-corners.md. No real name, logo or sign text.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_inlay as inlay
import fresh_lib as lib
import facade_kit as kit
from facade_kit import BRICK, DARK, GREY, ROOF, STEEL, STONE, TAR, WARM, Block, bays, rect, storeys
from landmark_kit import FAR, NEAR, arched, cap, colonnade, columns, doorway, dotted, even, spire, striped, tier

PIECES, piece = lib.registry()
LIME, WHITE_BRICK, COPPER, BRIGHT = "linen", "porcelain", "siding_green", "glow_white"
SIDES = (-1, 1)


# ===== Central Park ===============================================================================================

@piece("TwinTowerFlats")
def twin_tower_flats():
    """An apartment house of 1930 on the park: a broad stone-footed block of 17 floors, and on it two towers that end in round temples with copper lanterns."""
    p = lib.Prop("GB_TwinTowerFlats_01")
    wall, trim = "wallpaper", LIME
    w, d, well = 31.1, 24.0, 12.0
    body = Block(p, [(-w, -d), (w, -d), (w, d), (well, d), (well, -2.0), (-well, -2.0), (-well, d), (-w, d)])
    low, top = 11.0, 50.0
    entrances = [(12.0, 3.6, 4.2), (2 * w - 12.0, 3.6, 4.2)]
    for side, n in zip(body.sides, (15, 9, 3, 4, 3, 4, 3, 9)):
        dotted(side, trim, (0.0, low), columns(side, n, 0.42), [(0.9, 3.4), (5.0, 7.0), (8.2, 10.2)], doors=entrances if n == 15 else ())
        dotted(side, wall, (low, top), columns(side, n, 0.42), storeys(low, 12, 3.2, 0.9, 1.7))
    body.ledge(trim, low - 0.4, 0.7, 0.4)
    body.ledge(trim, 43.0, 0.6, 0.4)
    cap(body, trim, top + 0.9)
    for door in entrances:
        doorway(body.sides[0], *door, DARK)
    for half, deep, z, head in ((29.0, 20.0, 50.0, 54.5), (26.5, 17.0, 54.5, 59.0)):         # the terraces under the towers
        step = Block(p, rect(half * 2, deep, 0.0, -d + 1.5 + deep / 2 + (head - 54.5) * 0.2))
        for side in step.sides:
            dotted(side, wall, (z, head), columns(side, 12 if side.wide > 30 else 4, 0.42), [(z + 1.5, z + 3.3)])
        cap(step, trim, head + 0.7, 0.7)
    for s in SIDES:
        cx, cy = s * 17.6, -d + 12.5
        tower = Block(p, rect(15.5, 14.0, cx, cy))
        for side in tower.sides:
            dotted(side, wall, (59.0, 92.5), columns(side, 4, 0.42, 1.0), storeys(59.0, 10, 3.3, 1.2, 1.8))
            side.slab(trim, (side.wide / 2 - 2.0, side.wide / 2 + 2.0), (92.0, 95.5), 0.4, -2.0)
        cap(tower, trim, 93.4, 1.1, out=0.6)
        spire(p, trim, (cx, cy), [(92.6, 5.6), (97.0, 5.3)])
        colonnade(p, trim, (cx, cy), 97.0, 3.9, 9.5, 8)
        lib.lathe(p, trim, [(106.4, 4.0), (109.0, 2.5)], centre=(cx, cy), n=8)
        lib.lathe(p, COPPER, [(108.9, 2.2), (113.5, 1.9), (116.0, 0.9), (117.5, 0.35), (119.3, 0.7), (122.0, 0.0)], centre=(cx, cy), n=8)
    kit.tank(p, (0.0, -12.5), 58.5, (2.0, 3.8), 2.4)
    return p


def peaked(side, wall, trim, u, half, z, rise, back):
    """A tall gable on a wall, flush with it, with the roof that runs back behind it: panes in its foot, a round dark eye above."""
    side.slab(wall, (u - half, u + half), (z, z + 4.0), 0.3, -back, "lr")
    side.gable(wall, (u - half, u + half), z + 4.0, rise, 0.3)
    for s in SIDES:                                                          # its two roof slopes
        a, peak = (u + s * (half + 0.4), z + 3.6), (u, z + 4.3 + rise)
        under, ridge = (a[0], a[1] - 0.2), (u, peak[1] - 0.2)
        side.face(TAR, [(*a, 0.6), (*a, -back), (*peak, -back), (*peak, 0.6)][::s])
        side.face(TAR, [(*under, 0.6), (*ridge, 0.6), (*ridge, -back), (*under, -back)][::s])
        side.face(TAR, [(*under, 0.6), (*a, 0.6), (*peak, 0.6), (*ridge, 0.6)][::s])
    for across in bays(u - half + 0.6, u + half - 0.6, 3, half * 0.32):
        side.pane(across, (z + 0.6, z + 3.2), 0.3 + NEAR)
    for across in bays(u - half * 0.5, u + half * 0.5, 2, half * 0.3):
        side.pane(across, (z + 4.8, z + 7.0), 0.3 + NEAR)
    side.slab(trim, (u - half, u + half), (z + 3.7, z + 4.3), 0.5, 0.3)


def slope_dormer(side, trim, u, z):
    """A stone dormer that stands in a wall's line at the foot of the roof, with cheeks and a little gable."""
    side.grid(trim, (z, z + 3.4), [(u - 0.9, u + 0.9)], [(z + 0.7, z + 2.8)], 0.2, span=(u - 1.3, u + 1.3))
    side.gable(trim, (u - 1.3, u + 1.3), z + 3.4, 1.8, 0.0, -4.0)
    for a, turn in ((u - 1.3, -1), (u + 1.3, 1)):
        side.face(trim, [(a, z, 0.0), (a, z, -3.6), (a, z + 3.4, -3.6), (a, z + 3.4, 0.0)][::turn])


def gabled_front(side, paint, half, heights, arch):
    """One side of the gabled house: seven floors of windows, stone bands, three gables with dormers between them, two chimneys."""
    (wall, trim), (eave, ridge) = paint, heights
    side.wall(wall, 0.0, eave)
    rows = storeys(1.5, 7, 4.0, 0.9, 2.4)
    for across in columns(side, 13, 0.4, 1.2):
        for row in rows[2:] if arch and abs(sum(across) / 2 - half) < 3.0 else rows:      # the archway takes two floors
            side.pane(across, row, NEAR)
    for z in (1.4, 9.4, 17.4, 25.4):
        side.slab(trim, (0.0, side.wide), (z - 0.25, z + 0.25), 0.25, 0.0, "tb")
    for u, wide, rise in ((half - 23.5, 4.6, 8.5), (half, 3.8, 7.0), (half + 23.5, 4.6, 8.5)):
        peaked(side, wall, trim, u, wide, eave, rise, 9.0)
    for u in (half - 15.5, half - 9.5, half + 9.5, half + 15.5):
        slope_dormer(side, trim, u, eave)
    for u in (half - 18.5, half + 18.5):
        side.box(trim, (u - 1.0, u + 1.0), (eave + 6.0, ridge + 5.0), -8.5, -10.5)


@piece("GabledFlats")
def gabled_flats():
    """An apartment house of 1884 round a court: seven floors of pale brick with brown stone bands, and a steep slate roof crowded with gables, dormers
    and chimneys; an archway for carriages in the front."""
    p = lib.Prop("GB_GabledFlats_01")
    wall, trim, half, well, eave, ridge = "tan_uniform", "fabric_brown", 30.7, 11.0, 30.0, 48.0
    body = Block(p, rect(half * 2, half * 2))
    for side in body.sides:
        gabled_front(side, (wall, trim), half, (eave, ridge), side is body.sides[0])
    body.ring(trim, [(0.0, eave - 0.9), (0.55, eave - 0.3), (0.55, eave), (0.0, eave)])
    body.ring(TAR, [(0.0, eave), (-12.0, ridge)])
    front = body.sides[0]
    arched(front, trim, half, 3.3, (0.0, 4.6), NEAR, 6, False)
    arched(front, DARK, half, 2.5, (0.0, 4.6), NEAR * 2, 6, False)
    court = Block(p, rect(well * 2, well * 2))                               # the court: four walls that look inward, and the flat of the roof round it
    for k in range(4):
        a, b = court.points[(k + 1) % 4], court.points[k]
        inner = kit.Side(p, a, b)
        dotted(inner, wall, (0.0, ridge), columns(inner, 4, 0.36, 1.5), storeys(1.5, 9, 4.0, 0.9, 2.4))
    out, hole = body.loop(-12.0, ridge), court.loop(0.0, ridge)
    for k in range(4):
        inlay.face(p, ROOF, [out[k], out[(k + 1) % 4], hole[(k + 1) % 4], hole[k]])
    lib.block(p, GREY, (-well, -well, 0.0), (well, well, 0.1))
    return p


def rounded(w, d, r, n=5):
    """A rectangle with a large round corner at the front left."""
    turn = [(-w / 2 + r - r * cos(pi / 2 * k / n), -d / 2 + r - r * sin(pi / 2 * k / n)) for k in range(n + 1)]
    return [*turn, (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]


@piece("CurvedBalconyFlats")
def curved_balcony_flats():
    """A white apartment block of 1963 whose corner is one wide curve, ringed by a balcony at every floor; a plain tower stands back on top."""
    p = lib.Prop("GB_CurvedBalconyFlats_01")
    wall, w, d, r, storey, base = WHITE_BRICK, 44.0, 52.0, 17.0, 2.9, 4.6
    plan = rounded(w, d, r)
    body = Block(p, plan)
    floors, top = 20, base + storey * 20
    curve = body.sides[:5]
    for side in curve:
        side.wall(DARK, 0.0, base)
        side.pane((0.25, side.wide - 0.25), (0.6, 3.6), NEAR)
        side.wall(wall, base, top)
        for k in range(floors):
            side.pane((0.15, side.wide - 0.15), (base + storey * k + 0.2, base + storey * k + 2.3), NEAR)
    for side, n in zip(body.sides[5:], (6, 8, 7, 7)):
        dotted(side, DARK, (0.0, base), columns(side, n, 0.8), [(0.6, 3.6)], doors=[(9.0, 4.4, 3.8)] if side is body.sides[5] else ())
        dotted(side, wall, (base, top), columns(side, n, 0.55), storeys(base, floors, storey, 0.9, 1.5))
    reach = plan[:6]
    rim = [(x + (x - (-w / 2 + r)) / r * 1.5, y + (y - (-d / 2 + r)) / r * 1.5) for x, y in reach]
    for k in range(1, floors):
        z = base + storey * k
        for (a, b), (c, e) in zip(zip(reach, rim), zip(reach[1:], rim[1:])):
            inlay.face(p, wall, [(*b, z - 0.2), (*e, z - 0.2), (*e, z + 0.9), (*b, z + 0.9)])
            inlay.face(p, wall, [(*a, z - 0.2), (*c, z - 0.2), (*e, z - 0.2), (*b, z - 0.2)])
            inlay.face(p, GREY, [(*b, z + 0.9), (*e, z + 0.9), (*c, z + 0.3), (*a, z + 0.3)])
        for k_end, turn in ((0, 1), (-1, -1)):                               # its two ends
            a, b = reach[k_end], rim[k_end]
            inlay.face(p, wall, [(*a, z - 0.2), (*b, z - 0.2), (*b, z + 0.9), (*a, z + 0.3)][::turn])
    cap(body, wall, top + 0.9)
    tower = Block(p, rounded(26.0, 34.0, 8.0, 4))
    z = top
    for side in tower.sides:
        n = max(1, round(side.wide / 6.0))
        dotted(side, wall, (z, 104.0), columns(side, n, 0.6, 0.4), storeys(z, 14, storey, 0.9, 1.5))
    cap(tower, wall, 104.9)
    lib.block(p, wall, (-4.0, -2.0, 103.9), (6.0, 9.0, 109.0))
    doorway(body.sides[5], 9.0, 4.4, 3.8, STEEL)
    return p


def needle_house(p, wall):
    """The lower house on the park in front of the needle: six floors to the street line, then three smaller steps. Its back touches the tower."""
    house = Block(p, rect(23.0, 21.0, 0.0, -20.5))
    front, right, back, left = house.sides
    back.wall(wall, 0.0, 26.0)
    for side, n in ((front, 5), (right, 4), (left, 4)):
        dotted(side, wall, (0.0, 26.0), columns(side, n, 0.5, 1.2), [(0.6, 5.0), *even(6.5, 25.0, 4, 0.62)], doors=[(11.5, 3.4, 4.6)] if side is front else ())
    cap(house, wall, 26.9)
    doorway(front, 11.5, 3.4, 4.6, "gold")
    for w, d, z, top in ((20.0, 17.0, 26.0, 58.0), (16.0, 14.0, 58.0, 76.0), (11.0, 11.0, 76.0, 84.0)):
        block = Block(p, rect(w, d, 0.0, -10.05 - d / 2))
        front, right, back, left = block.sides
        back.wall(wall, z, top)
        for side, n in ((front, 4), (right, 3), (left, 3)):
            dotted(side, wall, (z, top), columns(side, n, 0.5, 1.2), even(z + 1.0, top - 1.5, max(1, round((top - z) / 4.4)), 0.56))
        cap(block, wall, top + 0.9)


def needle_crown(p, wall):
    """Two stone stages with tall dark openings on top of the needle."""
    for w, d, z, top in ((10.5, 23.0, 281.0, 287.0), (7.5, 17.0, 287.0, 291.0)):
        crown = Block(p, rect(w, d, 0.0, 10.4))
        for side in crown.sides:
            side.wall(wall, z, top)
            for a, b in bays(0.6, side.wide - 0.6, 3 if side.wide < 12 else 5, 1.2):
                side.slab(DARK, (a, b), (z + 1.2, top - 1.0), 0.2, 0.0, "lrtb")
        cap(crown, wall, top + 0.5, 0.6)


@piece("LimestoneNeedle")
def limestone_needle():
    """A slim limestone apartment tower of 290 m from 2019 with narrow shoulders and a stone crown, behind a lower house of the same stone on the park."""
    p = lib.Prop("GB_LimestoneNeedle_01")
    wall, spandrel = LIME, STONE
    needle_house(p, wall)
    for w, d, z, top in ((18.0, 41.0, 0.0, 212.0), (16.2, 36.0, 212.0, 262.0), (13.5, 29.0, 262.0, 281.0)):
        shaft = Block(p, rect(w, d, 0.0, 10.4))
        rows = even(z + (7.0 if not z else 1.5), top - 1.5, max(3, round((top - z) / 8.0)), 0.74)
        for side, n in zip(shaft.sides, (3, 6, 3, 6)):
            clear = [row for row in rows if row[0] > 84.0] if side is shaft.sides[0] else rows      # the house in front covers the rest
            striped(side, (wall, spandrel), (z, top), n, clear, share=0.56, depth=0.5, gap=FAR, edge=1.6, ends=(1.0, 1.2))
        cap(shaft, wall, top + 1.0, 1.0, out=0.4)
    needle_crown(p, wall)
    return p


def leaning(s, w, d):
    """The plan of one of the twin towers, s = -1 for the left one: a parallelogram, whose front and back slant like the avenue that
    runs past the circle."""
    cx, cy, lean = s * 36.0, 6.0, 4.5
    return [(cx - w / 2, cy - d / 2 - lean), (cx + w / 2, cy - d / 2 + lean), (cx + w / 2, cy + d / 2 + lean), (cx - w / 2, cy + d / 2 - lean)]


def twin_tower(p, wall, s):
    """One glass tower in two stages with bright edges, and the lit lantern on it."""
    for plan, z, top, rows in ((leaning(s, 40.0, 66.0), 42.0, 98.0, 6), (leaning(s, 27.0, 56.0), 98.0, 211.0, 11)):
        block = Block(p, plan)
        for side in block.sides:
            dotted(side, wall, (z, top), columns(side, max(3, round(side.wide / 7.5)), 0.88, 0.5), even(z + 1.0, top - 1.5, rows, 0.84), FAR)
            for u in (0.25, side.wide - 0.25):
                side.slab(STEEL, (u - 0.25, u + 0.25), (z, top + 0.9), 0.5, 0.0, "lr")
        cap(block, STEEL, top + 0.9)
    lantern = Block(p, leaning(s, 21.0, 46.0))
    for side in lantern.sides:
        side.wall(STEEL, 210.0, 229.0)
        for across in columns(side, max(2, round(side.wide / 9.0)), 0.86, 0.5):
            side.slab(BRIGHT, across, (212.5, 227.5), FAR)
    lantern.lid(STEEL, 229.0)


@piece("TwinGlassTowers")
def twin_glass_towers():
    """Two glass towers from 2003 on one wide base whose front bends round a traffic circle; each slants like the avenue and ends in a lit glass lantern."""
    p = lib.Prop("GB_TwinGlassTowers_01")
    wall, stone = "office_dark", LIME
    n = 6
    bend = [(-52.0 + 104.0 * k / n, -46.0 + 15.0 * sin(pi * k / n)) for k in range(n + 1)]       # hollow in front, as the circle is round
    foot = Block(p, [(-72.0, -46.0), *bend, (72.0, -46.0), (72.0, 46.0), (-72.0, 46.0)])
    middle = foot.sides[3].wide                                              # two entrances side by side where the bend is deepest
    entrances = {3: [(middle - 3.6, 6.4, 7.0)], 4: [(3.6, 6.4, 7.0)]}
    for k, side in enumerate(foot.sides):
        if 1 <= k <= n:
            dotted(side, wall, (0.0, 42.0), columns(side, 3, 0.86, 0.4), [(0.6, 7.0), *even(8.0, 41.0, 4, 0.86)], FAR, doors=entrances.get(k, ()))
        else:
            striped(side, (stone, DARK), (0.0, 42.0), max(3, round(side.wide / 10.0)), [(0.9, 6.0), *even(7.5, 40.5, 4, 0.74)], share=0.6, depth=0.6)
    cap(foot, stone, 42.9)
    for k, ((u, wide, high),) in entrances.items():
        doorway(foot.sides[k], u, wide, high, STEEL, 3)
    for s in SIDES:
        twin_tower(p, wall, s)
    return p


# ===== The East River =============================================================================================

@piece("WhiteSteppedTower")
def white_stepped_tower():
    """A white-brick office tower of 1930 at the river, in even steps like a wedding cake from a broad block of 16 floors to a small flat top."""
    p = lib.Prop("GB_WhiteSteppedTower_01")
    wall, spandrel = WHITE_BRICK, "siding_grey"
    w, d, low = 41.0, 52.0, 19.0
    plan = rect(w, d)
    foot = Block(p, plan)
    for side, n in zip(foot.sides, (7, 9, 7, 9)):
        side.grid(LIME, (0.0, low), columns(side, n, 0.62, 1.2), [(0.6, 4.6), (6.0, 17.6)], 0.5)
        side.slab("rust", (0.0, side.wide), (4.9, 5.6), 0.3, 0.0, "tb")
    shaft = tier(p, plan, (low, 62.0), (10, 12, 10, 12), (wall, spandrel), storeys(low, 11, 3.85, 1.1, 2.1), share=0.5, depth=0.35)
    shaft.ledge(LIME, low - 0.4, 0.8, 0.4)
    cap(shaft, wall, 62.9)
    z = 62.0
    for k in range(7):                                                       # the cake: every step two floors or three, the back almost straight up
        inset, top = 2.6 * (k + 1), z + (10.5 if k in (1, 5) else 7.7)
        block = Block(p, [(inset - w / 2, inset - d / 2), (w / 2 - inset, inset - d / 2), (w / 2 - inset, d / 2 - 1.0 - k), (inset - w / 2, d / 2 - 1.0 - k)])
        for side in block.sides:
            dotted(side, wall, (z, top), columns(side, max(1, round(side.wide / 4.2)), 0.5), even(z + 0.8, top - 0.8, round((top - z) / 3.85), 0.55))
        cap(block, wall, top + 0.9)
        z = top
    lib.block(p, wall, (-2.2, 4.0, z), (2.2, 15.0, z + 3.9))
    doorway(foot.sides[0], w / 2, 4.6, 4.8, DARK)
    return p


def sash_windows(side, u):
    """Three floors of two windows with stone lintels, for the house that starts at u."""
    for a, b in ((u + 1.0, u + 2.3), (u + 4.6, u + 5.9)):
        for z in (4.9, 7.8, 10.5):
            side.pane((a, b), (z, z + 1.8 - (z - 4.9) * 0.05), 0.06)
            side.slab(LIME, (a - 0.15, b + 0.15), (z + 1.85, z + 2.15), 0.1)


@piece("CountingHouses")
def counting_houses():
    """A row of six brick merchants' houses of 1811 by the old port: cast-iron shopfronts, three floors of sash windows, one long steep roof with chimneys."""
    p = lib.Prop("GB_CountingHouses_01")
    wall, n, wide, deep, eave = BRICK, 6, 6.9, 15.0, 13.0
    body = Block(p, rect(n * wide, deep))
    front, right, back, left = body.sides
    front.wall(wall, 3.9, eave)
    for side in (right, back, left):
        side.wall(wall, 0.0, eave)
    for k in range(n):
        u = wide * k
        paint = ("roof_green", DARK, "fabric_brown")[k % 3]
        for span, opening, sill in (((u, u + 2.7), (u + 0.5, u + 2.3), 0.5), ((u + 4.2, u + wide), (u + 4.6, u + 6.4), 0.5)):
            front.grid(paint, (0.0, 3.5), [opening], [(sill, 2.9)], 0.3, span=span)
        front.grid(paint, (0.0, 3.5), [(u + 2.9, u + 4.0)], [(0.05, 2.9)], 0.3, span=(u + 2.7, u + 4.2), fill=lambda i, j: "dark_brown")
        back.slab(DARK, (u + 2.8, u + 4.1), (0.0, 2.6), 0.06)                # a back door
        back.pane((u + 3.05, u + 3.85), (1.2, 2.35), 0.12)
        for a in (u + 1.0, u + 4.6):
            back.pane((a, a + 1.3), (1.2, 2.9), 0.06)
        sash_windows(front, u)
        sash_windows(back, u)
        if k % 2:
            kit.dormer(front, LIME, u + wide / 2, eave + 1.0, (1.7, 2.0), 1.3, 2.4, TAR, peak=0.9)
    for k in range(n + 1):                                                   # a chimney on every party wall and on both ends
        x = min(max(wide * k - 0.35, 0.05), n * wide - 0.75) - n * wide / 2
        lib.block(p, wall, (x, -1.6, eave), (x + 0.7, 1.6, eave + 7.6))
    front.slab(LIME, (0.0, front.wide), (3.5, 3.9), 0.2, -0.05)
    front.slab(LIME, (0.0, front.wide), (eave - 0.35, eave), 0.35, 0.0)
    kit.gable_roof(p, TAR, (n * wide, deep), eave, 5.6, 0.4, "x", 0.2, wall, ends=0.1)
    return p


# ===== Midtown ====================================================================================================

@piece("ArtDecoGiant")
def art_deco_giant():
    """The tower of 1931 that was the tallest for forty years: a five-storey base, broad shoulders, a shaft of unbroken stone piers with steel between
    them, and a silver mast on a stepped top, 443 m to the tip."""
    p = lib.Prop("GB_ArtDecoGiant_01")
    wall, metal = LIME, GREY
    w, d = 129.2, 57.0
    base = Block(p, rect(w, d))
    for side, n in zip(base.sides, (13, 7, 13, 7)):
        striped(side, (wall, DARK), (0.0, 24.0), n, [(0.9, 6.0), (8.0, 21.5)], share=0.5, depth=0.7, gap=FAR, edge=1.6)
    cap(base, wall, 25.0, 1.1)
    doorway(base.sides[0], w / 2, 7.0, 11.0, DARK, 2, 0.4)
    doorway(base.sides[3], d / 2, 9.0, 11.0, DARK, 2, 0.4)                   # the avenue's entrance, on the left-hand end
    steps = ((101.0, 41.0, 24.0, 84.0, (10, 4), 6), (89.0, 41.0, 84.0, 98.0, (9, 4), 2), (77.0, 41.0, 98.0, 117.0, (8, 4), 2),
             (57.0, 41.0, 117.0, 284.0, (6, 4), 11), (51.0, 36.5, 284.0, 306.0, (5, 4), 2), (45.0, 32.0, 306.0, 320.0, (5, 3), 1))
    for wide, deep, z, top, (n, m), rows in steps:
        tier(p, rect(wide, deep), (z, top), (n, m, n, m), (wall, metal), even(z + 1.5, top - 2.5, rows, 0.66), share=0.44, depth=0.6, gap=FAR, edge=1.5,
             ends=(0.8, 1.8))
        cap(Block(p, rect(wide, deep)), wall, top + 1.0, 1.0)
    for side in Block(p, rect(57.0, 41.0)).sides[::2]:                       # two bold piers up each broad face, between its strips of window
        for u in (19.5, side.wide - 19.5):
            side.slab(wall, (u - 0.9, u + 0.9), (117.0, 284.5), 1.2, 0.0, "lrt")
    spire(p, wall, (0.0, 0.0), [(319.5, 11.0), (328.0, 11.0), (328.0, 8.0), (333.0, 8.0)])
    mast = Block(p, rect(9.6, 9.6))
    mast.ring(STEEL, [(0.0, 332.9), (-0.8, 366.5)])
    for side in mast.sides:                                                  # a tall lit window up each face, between the wings on the corners
        side.face(WARM, [(3.6, 335.0, 0.15), (6.0, 335.0, 0.15), (6.0, 364.0, -0.55), (3.6, 364.0, -0.55)])
    for s in SIDES:
        for t in SIDES:
            for z, reach in ((345.0, 6.4), (353.0, 5.4)):
                lib.block(p, STEEL, (min(s * 3.4, s * reach), min(t * 3.4, t * reach), 332.9), (max(s * 3.4, s * reach), max(t * 3.4, t * reach), z))
    spire(p, STEEL, (0.0, 0.0), [(366.0, 6.0), (369.0, 6.0), (375.0, 4.2), (381.0, 2.2)], 8)
    lib.lathe(p, GREY, [(380.9, 1.7), (400.0, 1.4), (400.0, 0.9), (425.0, 0.7), (425.0, 0.4), (443.2, 0.1)], n=6)
    return p


def crown_arches(p, colour, half, z, glow):
    """Seven sunburst arches one over the other on each of four faces, each narrower, higher and further in than the one below, with wedge windows."""
    for k in range(7):
        r, low, back = half * (1 - 0.118 * k), z + 5.6 * k, 0.62 * k * half / 7
        rise = r * 1.05 + 1.5 * k * 0.5
        for side in Block(p, rect(half * 2 - back * 2, half * 2 - back * 2)).sides:
            u = side.wide / 2
            points = [(u + r * 0.94 * cos(pi * j / 6), low + rise * sin(pi * j / 6)) for j in range(7)]
            lib.skin(p, colour, [[side.at(a, b, 0.0) for a, b in points], [side.at(a, b, -(half - back)) for a, b in points]])
            if k < 6:
                for j in range(1, 6):                                        # bright triangles along its rim
                    a = pi * j / 6
                    c, s = cos(a), sin(a)
                    tip, foot = (u + r * 0.9 * c, low + rise * 0.96 * s), (u + r * 0.6 * c, low + rise * 0.66 * s)
                    w = r * 0.12
                    side.face(glow, [(foot[0] + w * s, foot[1] - w * c, FAR), (tip[0], tip[1], FAR), (foot[0] - w * s, foot[1] + w * c, FAR)])


def dark_foot(side, n, gate=()):
    """The dark stone floors of the steel-crowned tower; the strips named in `gate` are blind, because the entrance stands before them."""
    side.grid(DARK, (0.0, 16.0), columns(side, n, 0.64, 1.4), [(0.6, 6.0), (7.5, 14.5)], 0.5, fill=lambda i, j: (DARK,) if i in gate else None)


def steel_gate(side, metal):
    """A tall steel-edged entrance in the middle of a wall, with glass over the doors."""
    u = side.wide / 2
    side.slab(metal, (u - 5.25, u + 5.25), (0.0, 13.5), 0.5, -0.5, "lrt")
    side.slab(DARK, (u - 4.25, u + 4.25), (0.0, 12.5), 0.7, 0.5, "lrt")
    doorway(side, u, 6.0, 3.9, metal, 2, 0.85)
    for across in bays(u - 3.65, u + 3.65, 3, 2.1):
        side.pane(across, (4.6, 11.8), 0.7 + NEAR)


@piece("ArtDecoSpire")
def art_deco_spire():
    """The steel-crowned tower of 1930: white and grey brick, eagles at the corners, seven sunburst arches with triangular windows, and a needle, 319 m."""
    p = lib.Prop("GB_ArtDecoSpire_01")
    wall, dark, metal = "enamel_white", "fabric_grey", STEEL
    foot = Block(p, rect(61.3, 56.0))
    for side, n in zip(foot.sides, (8, 7, 8, 7)):
        dark_foot(side, n, (3, 4) if side is foot.sides[0] else ())
        striped(side, (wall, dark), (16.0, 62.0), n, even(17.0, 60.5, 5, 0.64), share=0.5, depth=0.5, gap=FAR, edge=1.4)
    steel_gate(foot.sides[0], metal)
    cap(foot, wall, 62.9)
    for w, d, z, top, n, rows in ((50.0, 46.0, 62.0, 84.0, 6, 3), (41.0, 39.0, 84.0, 113.0, 5, 4)):
        tier(p, rect(w, d), (z, top), (n,) * 4, (wall, dark), even(z + 1.0, top - 1.5, rows, 0.64), share=0.5, depth=0.5, gap=FAR, edge=1.4)
        cap(Block(p, rect(w, d)), dark, top + 0.9)
    shaft = Block(p, rect(33.0, 33.0))
    low, high = 113.0, 236.0
    for side in shaft.sides:                                                 # corners of white brick in wide stripes, five strips of window in the middle
        striped(side, (wall, dark), (low, high), 5, even(low + 1.5, high - 2.0, 9, 0.64), share=0.46, depth=0.5, gap=FAR, edge=4.2)
        for u in (1.6, side.wide - 1.6):
            for z in even(low + 2.0, high - 6.0, 6, 0.5):
                side.slab(dark, (u - 1.5, u + 1.5), z, FAR, 0.0, "")
    shaft.ledge(metal, 118.5, 1.2, 0.5)
    cap(shaft, metal, high + 0.9, 1.0, out=0.5)
    for s in SIDES:
        for t in SIDES:                                                      # an eagle's head leans out over each corner
            lib.rod(p, metal, (s * 15.5, t * 15.5, high - 1.2), (s * 17.9, t * 17.9, high + 0.2), 0.9, n=4)
    upper = Block(p, rect(25.0, 25.0))
    for side in upper.sides:
        striped(side, (wall, dark), (high, 246.0), 3, even(high + 1.5, 244.5, 1, 0.8), share=0.5, depth=0.5, gap=FAR, edge=3.0, ends=(0.5, 0.5))
    upper.lid(metal, 246.0)
    crown_arches(p, metal, 11.9, 245.9, BRIGHT)
    spire(p, metal, (0.0, 0.0), [(278.0, 4.6), (288.0, 2.0), (298.0, 0.9), (319.0, 0.0)])
    return p


@piece("FacetedTower")
def faceted_tower():
    """A tower of pale glass from 2009 cut like a crystal: corners sliced by long slanting planes, a roof at two heights, and a steel spire, 366 m."""
    p = lib.Prop("GB_FacetedTower_01")
    wall, slant, glassy = "siding_blue", "tile_blue", "office_grey"
    foot = Block(p, rect(74.0, 60.0))
    for side, n in zip(foot.sides, (9, 7, 9, 7)):
        dotted(side, glassy, (0.0, 32.0), columns(side, n, 0.84, 0.6), [(0.6, 7.5), *even(9.0, 31.0, 3, 0.84)], FAR,
               [(37.0, 7.0, 5.6)] if side is foot.sides[0] else ())
    cap(foot, STEEL, 32.9)
    doorway(foot.sides[0], 37.0, 7.0, 5.6, STEEL, 3, 0.5)
    for (x0, x1), (y0, y1), top, cuts in (((-30.0, 2.0), (-20.0, 24.0), 258.5, (13.0, 2.0, 2.0, 15.0)), ((1.0, 30.0), (-24.0, 20.0), 288.0, (2.0, 15.0, 12.0, 2.0))):
        crystal(p, (wall, slant), ((x0, x1), (y0, y1)), (32.0, top), cuts)
    lib.lathe(p, STEEL, [(262.0, 1.6), (300.0, 1.3), (335.0, 0.8), (365.8, 0.2)], centre=(18.0, -8.0), n=6)
    return p


def crystal(p, colours, spot, up, cuts):
    """A tower of glass whose corners are sliced from nothing at the foot to `cuts` metres at the top. Its four upright faces narrow as they rise and
    carry the windows, each row as wide as its height allows; the slanting slices are plain."""
    wall, slant = colours
    ((x0, x1), (y0, y1)), (low, high) = spot, up
    block = Block(p, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    for k, side in enumerate(block.sides):
        a, b = cuts[k], cuts[(k + 1) % 4]                                    # what is cut from its left end and from its right one
        side.face(wall, [(0.0, low, 0.0), (side.wide, low, 0.0), (side.wide - b, high, 0.0), (a, high, 0.0)])
        for v0, v1 in even(low + 1.5, high - 1.5, round((high - low) / 9.0), 0.84):
            t = (v1 - low) / (high - low)
            for across in bays(a * t + 0.5, side.wide - b * t - 0.5, 4, (side.wide - (a + b) * t - 1.0) / 4 - 0.5):
                side.pane(across, (v0, v1), FAR)
        before = block.sides[k - 1]
        corner = side.at(0.0, low, 0.0)
        inlay.face(p, slant, [corner, side.at(a, high, 0.0), before.at(before.wide - a, high, 0.0)])
    roof = [q for k, side in enumerate(block.sides) for q in (side.at(cuts[k], high, 0.0), side.at(side.wide - cuts[(k + 1) % 4], high, 0.0))]
    inlay.face(p, ROOF, [q - type(q)((0.0, 0.0, 4.0)) for q in roof])
    middle, sink = sum(roof, type(roof[0])()) / len(roof), type(roof[0])((0.0, 0.0, 4.0))
    within = [q + (middle - q) * 0.02 for q in roof]
    for k, q in enumerate(within):                                           # the screen round the roof: its top edge and its inside
        r = within[(k + 1) % len(within)]
        inlay.face(p, slant, [roof[k], roof[(k + 1) % len(roof)], r, q])
        inlay.face(p, slant, [q, r, r - sink, q - sink])


if __name__ == "__main__":
    lib.run(PIECES, "City")
