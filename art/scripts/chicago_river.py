"""Towers by the river in Chicago, each after the kind and size of a real one with a top and details of its own, as shells for the view from a window.

Run:  blender --python art/scripts/chicago_river.py
What each stands for, which street its front looks on and what was changed is in docs/assets/briefs/chicago-corners.md. No real name, logo or sign text.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import facade_kit as kit
from facade_kit import DARK, GOLD, ROOF, SLATE, STEEL, Block, bays, rect, storeys
from landmark_kit import FAR, NEAR, arched, cap, colonnade, columns, doorway, dotted, even, spire, tier

PIECES, piece = lib.registry()
COPPER, TILE, LIME, CREAMY = "siding_green", "enamel_white", "linen", "cream"
SIDES = (-1, 1)
QUADRANTS = tuple((s, t) for s in SIDES for t in SIDES)


def glazed_bridge(p, wall, y, up):
    """A closed footbridge 4.5 m wide that comes 18 m out of a front at `y`: a floor and a roof, and a row of panes down each side."""
    low, high = up
    deck = Block(p, rect(4.5, 18.0, 0.0, y - 9.0))
    for side in deck.sides[1::2]:
        side.grid(wall, up, bays(0.5, 17.5, 6, 2.2), [(low + 1.0, high - 0.8)], 0.2)
    for side in deck.sides[::2]:
        side.wall(wall, low, high)
    deck.lid(wall, low, up=False)
    deck.ledge(wall, high - 0.3, 0.3, 0.2)
    deck.lid(ROOF, high)


@piece("WhiteOfficeWing")
def white_office_wing():
    """The lower half of a pair of white-tiled offices of the 1920s: eighteen floors over a tall base, a deep cornice, a pavilion on the roof, and the two
    closed bridges that lead to its taller neighbour in front."""
    p = lib.Prop("GB_WhiteOfficeWing_01")
    wall, base, storey, floors = TILE, 9.0, 3.8, 18
    top = base + storey * floors + 1.2
    body = Block(p, rect(45.0, 35.0))
    for side, n in zip(body.sides, (11, 8, 11, 8)):
        door, joined = (((5, 0),), ((5, 0), (5, 10))) if side is body.sides[0] else ((), ())        # no window behind the door and the bridges
        side.grid(wall, (0.0, base), bays(0.4, side.wide - 0.4, n, 2.5), [(0.5, 4.6), (5.6, 8.0)], 0.35, fill=kit.only((wall,), *door))
        side.grid(wall, (base, top), bays(0.4, side.wide - 0.4, n, 2.1), storeys(base, floors, storey, 0.9, 2.1), 0.28, fill=kit.only((wall,), *joined))
        kit.brackets(side, wall, n, top - 0.6, 0.5, 0.7, 0.3)
    doorway(body.sides[0], 22.5, 3.0, 4.8, GOLD, 2, 0.2)
    body.ledge(wall, base - 0.2, 0.5, 0.35)
    body.cornice(wall, top - 0.1, 1.0, 1.1)
    body.parapet(wall, top, 1.0, over=0.0)
    for up in ((10.0, 13.6), (47.3, 51.4)):
        glazed_bridge(p, wall, -17.5, up)
    house = Block(p, rect(17.0, 13.0))
    for side, n in zip(house.sides, (5, 4, 5, 4)):
        side.grid(wall, (top, top + 6.0), columns(side, n, 0.55), [(top + 1.6, top + 4.6)], 0.3)
    house.cornice(wall, top + 5.9, 0.6, 0.6)
    house.lid(ROOF, top + 6.5)
    return p


def crown_with_struts(p, wall, centre, z):
    """An eight-sided lantern with a pointed window on every face, and round it eight piers that lean on it with two struts each."""
    x, y = centre
    drum = Block(p, [(x + 9.6 * cos(pi * (k + 0.5) / 4), y + 9.6 * sin(pi * (k + 0.5) / 4)) for k in range(8)])
    for side in drum.sides:
        side.wall(wall, z, z + 23.0)
        arched(side, DARK, side.wide / 2, 1.9, (z + 9.0, z + 17.0), FAR, 4)
    drum.ledge(wall, z + 21.6, 0.9, 0.5)
    drum.ring(SLATE, [(0.0, z + 23.0), (-7.2, z + 29.0)])
    drum.lid(SLATE, z + 29.0, -7.2)
    for k in range(8):
        a = pi * k / 4 + pi / 8
        c, s = cos(a), sin(a)
        reach = 13.0 / max(abs(c), abs(s))
        foot = (x + reach * c, y + reach * s)
        spire(p, wall, foot, [(z - 0.1, 0.95), (z + 14.0, 0.95), (z + 19.0, 0.0)])
        for low, high in ((6.0, 11.0), (12.5, 18.5)):
            lib.rod(p, wall, (*foot, z + low), (x + 9.3 * c, y + 9.3 * s, z + high), 0.6, n=4)
        spire(p, wall, (x + 9.5 * c, y + 9.5 * s), [(z + 22.0, 0.7), (z + 25.0, 0.7), (z + 28.0, 0.0)])


@piece("ButtressTower")
def buttress_tower():
    """A stone office tower of the 1920s in the manner of a cathedral: a tall arched door, a shaft of slim piers, and a lantern held by leaning struts
    under a low slate roof."""
    p = lib.Prop("GB_ButtressTower_01")
    wall, dark = LIME, "fabric_grey"
    foot = Block(p, rect(30.0, 41.0))
    for side, n in zip(foot.sides, (5, 7, 5, 7)):
        cols = [pair for pair in columns(side, n, 0.5, 1.4) if side is not foot.sides[0] or abs(sum(pair) / 2 - 15.0) > 1.0]
        side.grid(wall, (0.0, 15.0), cols, [(0.8, 5.0), (6.4, 13.4)], 0.5)
    front = foot.sides[0]
    arched(front, wall, 15.0, 2.9, (0.0, 9.0), 0.25, 6, False)
    arched(front, DARK, 15.0, 2.2, (0.0, 9.0), 0.4, 6, False)
    doorway(front, 15.0, 3.6, 5.0, GOLD, 2, 0.6)
    foot.ledge(wall, 14.6, 0.7, 0.4)
    shaft = tier(p, rect(30.0, 41.0), (15.0, 111.0), (5, 7, 5, 7), (wall, dark), even(16.0, 109.0, 12, 0.66), share=0.5, depth=0.7, gap=FAR, edge=1.4,
                 ends=(0.8, 1.6))
    for side, n in zip(shaft.sides, (5, 7, 5, 7)):                           # every pier between two windows has a slim rib up it
        share = (side.wide - 2.8) / n
        for k in range(1, n):
            side.slab(wall, (1.4 + share * k - 0.45, 1.4 + share * k + 0.45), (15.3, 111.5), 0.55, 0.0, "lrt")
    cap(shaft, wall, 112.0, 1.0)
    for s, t in QUADRANTS:
        spire(p, wall, (s * 13.6, t * 19.1), [(111.2, 1.2), (118.0, 1.2), (123.0, 0.0)])
    crown_with_struts(p, wall, (0.0, -4.0), 111.2)
    lib.block(p, wall, (-7.0, 11.0, 111.2), (7.0, 17.5, 117.0))
    return p


@piece("TurretTower")
def turret_tower():
    """A cream-tiled office block of the 1920s by the river: a broad body of twenty-three floors with a pointed turret on each corner, and a tower on top that
    ends in a round temple with a copper dome."""
    p = lib.Prop("GB_TurretTower_01")
    wall, trim = CREAMY, LIME
    body = Block(p, rect(42.0, 50.0))
    low, top = 17.0, 92.0
    for side, n in zip(body.sides, (9, 11, 9, 11)):
        door = ((4, 0),) if side is body.sides[0] else ()
        side.grid(trim, (0.0, low), columns(side, n, 0.66, 1.2), [(0.6, 6.0), (7.4, 15.6)], 0.5, fill=kit.only((trim,), *door))
        dotted(side, wall, (low, top), columns(side, n, 0.46, 1.2), storeys(low, 19, 3.9, 1.1, 2.1), NEAR)
    doorway(body.sides[0], 21.0, 5.0, 6.5, GOLD, 2, 0.35)
    for z, out in ((low - 0.5, 0.5), (78.6, 0.5)):
        body.ledge(trim, z, 0.8, out)
    cap(body, trim, top + 1.2, 1.3, out=0.7)
    for s, t in QUADRANTS:                                                   # the turrets
        at = (s * 17.0, t * 21.0)
        colonnade(p, trim, at, top + 0.4, 2.9, 10.0, 6)
        lib.lathe(p, COPPER, [(top + 10.2, 3.5), (top + 12.0, 2.9), (top + 20.0, 0.0)], centre=at, n=6, phase=pi / 6)
    tower = Block(p, [(-11.0, -9.0), (-8.0, -12.0), (8.0, -12.0), (11.0, -9.0), (11.0, 9.0), (8.0, 12.0), (-8.0, 12.0), (-11.0, 9.0)])
    for side in tower.sides:
        wide = side.wide > 10
        dotted(side, wall, (top, 134.0), columns(side, 4 if wide else 1, 0.46, 0.6), storeys(top + 2.0, 10, 3.9, 1.1, 2.2), FAR)
    cap(tower, trim, 135.0, 1.2, out=0.6)
    colonnade(p, trim, (0.0, 0.0), 134.2, 7.6, 12.0, 12, DARK, 0.6)
    lib.lathe(p, COPPER, [(146.0, 8.6), (149.5, 7.9), (153.0, 5.4), (155.2, 2.0), (157.0, 1.6), (159.0, 0.0)], n=12, phase=pi / 12)
    return p


@piece("GreenGoldTower")
def green_gold_tower():
    """A dark green office tower of 1929: a black stone foot with a gold door, a slim shaft that steps in twice, and a gilded top with a stepped cap."""
    p = lib.Prop("GB_GreenGoldTower_01")
    wall, strip = "roof_green", DARK
    foot = Block(p, rect(35.0, 30.0))
    for side, n in zip(foot.sides, (7, 6, 7, 6)):
        door = ((3, 0),) if side is foot.sides[0] else ()
        side.grid(DARK, (0.0, 15.0), columns(side, n, 0.62, 1.2), [(0.6, 5.6), (6.8, 13.8)], 0.5, fill=kit.only((DARK,), *door))
    doorway(foot.sides[0], 17.5, 4.2, 6.2, GOLD, 2, 0.35)
    foot.ledge(GOLD, 14.5, 0.6, 0.35)
    steps = ((35.0, 30.0, 15.0, 104.0, (7, 6), 11), (27.0, 24.0, 104.0, 122.0, (5, 4), 2), (20.0, 18.0, 122.0, 134.0, (4, 3), 1))
    for wide, deep, z, top, (n, m), rows in steps:
        block = tier(p, rect(wide, deep), (z, top), (n, m, n, m), (wall, strip), even(z + 1.2, top - 2.2, rows, 0.66), share=0.5, depth=0.6, gap=FAR,
                     edge=1.4, ends=(0.8, 1.6))
        block.ledge(GOLD, top - 1.3, 0.9, 0.3)
        cap(block, wall, top + 0.8, 0.8)
    gilded_cap(p)
    return p


def gilded_cap(p):
    """Three square steps of gold, the lowest with dark upright slots, and a short point."""
    for wide, deep, z, top in ((14.0, 12.5, 134.0, 143.0), (9.5, 8.5, 143.0, 147.5), (5.5, 5.0, 147.5, 150.0)):
        step = Block(p, rect(wide, deep))
        for side in step.sides:
            side.wall(GOLD, z, top)
            if top - z > 6.0:
                for across in columns(side, 4, 0.42, 0.8):
                    side.quad(DARK, across, (z + 1.6, top - 1.8), FAR)
        step.ledge(GOLD, top - 0.6, 0.6, 0.3)
        step.lid(GOLD, top)
    spire(p, STEEL, (0.0, 0.0), [(149.9, 0.5), (153.3, 0.0)])


if __name__ == "__main__":
    lib.run(PIECES, "City")
