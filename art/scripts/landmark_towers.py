"""Three towers for the skylines of Paris, London and Tokyo, seen from 300 m and more: at most 2,500 triangles each.

Run:  blender --python art/scripts/landmark_towers.py
Sizes and parts are in docs/assets/briefs/streets-abroad.md. They follow real towers in size and outline and carry no name. The lattice is made of
three-sided bars whose open ends are inside what they meet. Front -Y, origin on the ground in the middle.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_inlay as inlay
import fresh_lib as lib
from facade_kit import BLACK, CONCRETE, DARK, GOLD, GREY, PANE, STONE, TAR, WARM, WOOD, Block, bays, building, rect, storeys
from streets_abroad import panelled
from mathutils import Vector

PIECES, piece = lib.registry()
IRON, RED, WHITE, RED_LAMP, DIAL = "fabric_brown", "label_red", "enamel_white", "glow_red", "glow_white"
CORNERS = ((-1, -1), (1, -1), (1, 1), (-1, 1))


def bar(p, colour, a, b, radius):
    """A three-sided bar from a to b without ends: they are inside what it meets."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    side = d.cross(Vector((0.31, 0.17, 0.94)) if abs(d.z) < 0.9 else Vector((1, 0, 0))).normalized()
    other = d.cross(side)
    rings = [[q + (side * cos(2 * pi * k / 3) + other * sin(2 * pi * k / 3)) * radius for k in range(3)] for q in (a, b)]
    for k in range(3):
        j = (k + 1) % 3
        inlay.face(p, colour, [rings[0][k], rings[0][j], rings[1][j], rings[1][k]])


def bracing(corners, single, turn, level):
    """The bars on one face of a storey, its corners going round from the lower left: one slanting bar that leans by `turn`, or a cross and, with
    `level`, a bar along the top."""
    a, b, c, d = corners
    cross = [(a, c), (b, d)]
    if single:
        return [cross[turn]]
    return [*cross, (d, c)] if level else cross


def lattice(p, rings, paint, chord, brace, light=()):
    """A square lattice through four-cornered rings from the bottom up: a chord up each corner, and on each face of each storey a cross and a level
    bar at its top. paint(z) is the colour at a height; chord and brace are the radii of the bars at the bottom and at the top. The faces
    listed in `light` have one slanting bar a storey, turned about from storey to storey, in place of the cross and the
    level bar, and a lattice with such faces has no level bars at its top, where a floor or a girder is."""
    last = len(rings) - 1
    for i, (low, high) in enumerate(zip(rings, rings[1:])):
        colour = paint((low[0][2] + high[0][2]) / 2)
        thick, thin = (a + (b - a) * i / max(1, last - 1) for a, b in (chord, brace))
        for k in range(4):
            j = (k + 1) % 4
            up = (Vector(high[k]) - Vector(low[k])).normalized() * thick * 0.5
            bar(p, colour, Vector(low[k]) - (up if i else up * 0), Vector(high[k]) + up, thick)
            for a, b in bracing((low[k], low[j], high[j], high[k]), k in light, i % 2, not (light and i == last - 1)):
                bar(p, colour, a, b, thin)


def square(half, z, cx=0.0, cy=0.0):
    return [(cx + s * half, cy + t * half, z) for s, t in CORNERS]


def legs(p, stations, paint, chord, brace):
    """Four lattice legs: stations = (height, half-width of the whole tower there, width of a leg). The two faces that look inward are lighter."""
    for s, t in CORNERS:                                                     # the faces run front, right, back, left
        inward = (2 if t < 0 else 0, 1 if s < 0 else 3)
        lattice(p, [square(w / 2, z, s * (half - w / 2), t * (half - w / 2)) for z, half, w in stations], paint, chord, brace, inward)


def between(stations, z):
    """The tower's half-width at a height between the stations."""
    for (z0, a, *_), (z1, b, *_) in zip(stations, stations[1:]):
        if z0 <= z <= z1:
            return a + (b - a) * (z - z0) / (z1 - z0)
    raise ValueError(z)


def ribbons(side, colour, up, rows, n):
    """A wall with a ribbon of n panes in each of its rows."""
    cells = [(a, b, PANE) for a, b in bays(0.4, side.wide - 0.4, n, (side.wide - 0.8) / n - 0.6)]
    levels = [up[0], *[v for row in rows for v in row], up[1]]
    panelled(side, [((a, b), colour, cells if k % 2 else ()) for k, (a, b) in enumerate(zip(levels, levels[1:]))])


def platform(p, colour, half, low, high, lip=0.0):
    """A square floor round the tower: a fascia that leans out by `lip`, and its two faces."""
    lib.skin(p, colour, [square(half, low), square(half + lip, high)])


@piece("IronTower")
def iron_tower():
    """A wrought-iron lattice tower 330 m high on four curved legs, with arches between them and three floors."""
    p = lib.Prop("GB_IronTower_01")
    foot = ((3.5, 61.0, 24.0), (29.0, 46.0, 19.0), (57.0, 34.0, 15.0), (86.0, 25.5, 12.5), (115.0, 19.0, 10.5))

    def paint(_):
        return IRON
    legs(p, foot, paint, (1.5, 1.0), (0.75, 0.5))
    shaft = ((115.0, 17.5), (133.0, 14.6), (152.0, 12.0), (172.0, 9.9), (194.0, 8.1), (218.0, 6.7), (246.0, 5.6), (274.0, 4.9))
    lattice(p, [square(half, z) for z, half in shaft], paint, (1.2, 0.8), (0.55, 0.4))
    for s, t in CORNERS:                                                     # a stone foot under each leg
        lib.skin(p, STONE, [square(a, z, s * 49.0, t * 49.0) for a, z in ((14.0, 0.0), (13.2, 4.5))])
    for half, low, high in ((36.0, 54.5, 61.0), (20.5, 113.0, 118.5)):       # two floors, each with a darker gallery over it
        platform(p, IRON, half - 1.5, low, high - 2.5, 1.5)
        platform(p, WOOD, half - 3.0, high - 2.6, high)
    platform(p, IRON, 5.6, 272.0, 275.5, 2.9)
    platform(p, WOOD, 7.0, 275.4, 279.5)
    platform(p, IRON, 7.6, 279.4, 281.0, -3.0)
    lib.lathe(p, IRON, [(280.9, 3.4), (288.0, 2.8), (292.0, 1.6), (300.0, 1.1)], n=6)
    lib.lathe(p, DARK, [(299.9, 0.8), (329.0, 0.5), (330.0, 0.0)], n=4)
    for turn in range(4):                                                    # the arch on each side, in the plane the legs lean in
        points = []
        for k in range(8):
            a = pi * k / 7
            x, z = 37.5 * cos(a), 14.0 + 30.0 * sin(a)
            y = 1.2 - between(foot, z)
            points.append([(x, y, z), (-y, x, z), (-x, -y, z), (y, -x, z)][turn])
        lib.sweep(p, IRON, points, 1.5, n=4)
    return p


def dial(side, v, radius):
    """A clock face on a wall: a gilt ring, a pale dial, twelve marks, and hands at ten past ten."""
    mid = side.wide / 2
    n = 16

    def ring(r, out):
        return [(mid + r * cos(2 * pi * (k + 0.5) / n), v + r * sin(2 * pi * (k + 0.5) / n), out) for k in range(n)]
    rows = [ring(radius * 1.12, 0.0), ring(radius * 1.12, 0.3), ring(radius, 0.3)]
    for a, b in zip(rows, rows[1:]):
        for k in range(n):
            j = (k + 1) % n
            side.face(GOLD, [a[k], a[j], b[j], b[k]])
    side.face(DIAL, ring(radius, 0.3))

    def stroke(angle, near, far, half, out):
        """A flat bar from `near` to `far` from the middle; the angle is clockwise from twelve."""
        du, dv = sin(angle), cos(angle)
        side.face(BLACK, [(mid + du * r + dv * w, v + dv * r - du * w, out) for r, w in ((near, -half), (near, half), (far, half), (far, -half))])
    for k in range(12):
        stroke(pi * k / 6, radius * 0.76, radius * 0.94, 0.11, 0.36)
    stroke(pi * 2 * 10.17 / 12, -0.5, radius * 0.55, 0.2, 0.42)
    stroke(pi * 2 * 10 / 60, -0.8, radius * 0.88, 0.12, 0.48)


def pinnacle(p, x, y, z, half, tall):
    """A little stone turret with a pointed cap and a gilt tip."""
    lib.block(p, STONE, (x - half, y - half, z), (x + half, y + half, z + tall * 0.4))
    lib.lathe(p, STONE, [(z + tall * 0.4, half * 1.7), (z + tall * 0.9, half * 0.3), (z + tall, 0.0)], centre=(x, y), n=4, phase=pi / 4)


@piece("GothicClockTower")
def gothic_clock_tower():
    """A square Gothic clock tower 96 m high: a panelled stone shaft, four dials, an open belfry, and a steep iron roof in two parts round a lantern."""
    half, clock, belfry, eave = 6.0, 49.0, 61.6, 68.0
    p, block = building("GB_GothicClockTower_01", rect(half * 2, half * 2))
    w = half * 2
    for k, side in enumerate(block.sides):                                   # slit windows in the middle of every second panel
        cols = bays(1.5, w - 1.5, 5, 1.2)
        side.grid(STONE, (4.0, clock), cols, storeys(5.2, 5, 8.7, 0.0, 7.5), 0.35, fill=lambda i, j: None if i % 2 else ("tan_uniform",))
        side.wall(STONE, 0.0, 4.0)
        if k == 0:
            side.slab(WOOD, (w / 2 - 0.9, w / 2 + 0.9), (0.0, 2.9), 0.35)
            side.slab("tan_uniform", (w / 2 - 1.4, w / 2 + 1.4), (0.0, 3.5), 0.3, edges="lrt")
    for s, t in CORNERS:                                                     # a pier up each corner, from the ground to the eave
        lib.block(p, STONE, (min(s * 5.0, s * 6.35), min(t * 5.0, t * 6.35), 0.0), (max(s * 5.0, s * 6.35), max(t * 5.0, t * 6.35), clock + 0.5))
    block.ledge("tan_uniform", 4.0, 0.6, 0.5)
    block.ledge("tan_uniform", 30.45, 0.5, 0.42)
    stage = Block(p, rect(13.6, 13.6))                                       # the clock stage stands out all round
    stage.ring(STONE, [(-0.9, clock - 1.6), (0.0, clock)])
    for side in stage.sides:
        side.wall(STONE, clock, belfry)
        side.slab(GOLD, (1.5, side.wide - 1.5), (clock + 1.2, clock + 1.6), 0.15)
        side.slab(GOLD, (1.5, side.wide - 1.5), (belfry - 1.4, belfry - 1.0), 0.15)
        dial(side, clock + 6.3, 3.45)
    stage.ledge(STONE, belfry - 0.6, 0.6, 0.35)
    for side in stage.sides:
        side.grid(STONE, (belfry, eave), bays(1.0, side.wide - 1.0, 7, 1.15), [(belfry + 0.9, eave - 1.1)], 0.6, fill=lambda i, j: (DARK,))
    stage.ring(STONE, [(0.0, eave), (0.55, eave + 0.4), (0.55, eave + 1.2), (-0.5, eave + 1.2)])
    stage.ring(TAR, [(-0.5, eave + 1.2), (-3.9, 78.0)])
    for s, t in CORNERS:
        pinnacle(p, s * 6.6, t * 6.6, eave + 1.0, 0.55, 6.5)
    for side in stage.sides:                                                 # a row of gabled dormers, gilt at the edge
        for u in (4.2, 6.8, 9.4):
            side.box(TAR, (u - 0.5, u + 0.5), (71.4, 73.0), -1.1, -3.4)
            side.gable(GOLD, (u - 0.7, u + 0.7), 73.0, 1.3, -1.0, -3.4)
    lantern = Block(p, rect(5.8, 5.8))
    lantern.ring(GOLD, [(0.0, 78.0), (0.5, 78.2), (0.5, 78.7), (0.0, 78.7)])
    for side in lantern.sides:
        side.grid(TAR, (78.7, 83.2), bays(0.3, side.wide - 0.3, 5, 0.7), [(79.2, 82.6)], 0.3, fill=lambda i, j: (WARM,))
    lantern.ring(GOLD, [(0.0, 83.2), (0.5, 83.5), (0.5, 84.0), (-0.1, 84.0)])
    lantern.ring(TAR, [(-0.1, 84.0), (-2.2, 90.0), (-2.72, 93.6)])
    lib.lathe(p, GOLD, [(93.3, 0.32), (94.0, 0.55), (94.6, 0.12), (96.0, 0.0)], n=6)
    return p


@piece("RedLatticeTower")
def red_lattice_tower():
    """A lattice broadcasting tower 333 m high in seven bands of red and white, with a two-storey deck half way, a small one above and a mast."""
    p = lib.Prop("GB_RedLatticeTower_01")
    step = 333.0 / 14                                                        # half a band

    def paint(z):
        return WHITE if int(z / step / 2) % 2 else RED
    spread = ((1.0, 47.0, 11.0), (step, 38.5, 10.0), (step * 2, 31.5, 9.0), (step * 3, 25.5, 8.2), (step * 4, 20.5, 7.6))
    legs(p, spread, paint, (1.1, 0.8), (0.5, 0.4))
    lattice(p, [square(h, step * k) for k, h in ((4, 20.3), (5, 15.6), (6, 12.2), (7, 9.8), (8, 7.9), (9, 6.3), (10, 5.0), (11, 3.6), (12, 2.4))], paint, (1.0, 0.6), (0.5, 0.3))
    for k in (2, 4):                                                         # girders that tie the four legs together
        z, half = step * k, spread[k][1]
        for a, b in zip(square(half, z - 1.0), square(half, z - 1.0)[1:] + square(half, z - 1.0)[:1]):
            bar(p, paint(z - 1), a, b, 1.4)
    for s, t in CORNERS:
        lib.skin(p, CONCRETE, [square(a, z, s * 41.5, t * 41.5) for a, z in ((7.5, 0.0), (7.0, 1.4))])
    for half, z, rows, tall in ((15.0, 144.0, 2, 13.0), (6.6, 246.0, 1, 7.0)):    # the two decks
        deck = Block(p, rect(half * 2, half * 2))
        deck.ring(WHITE, [(-half * 0.25, z - 2.0), (0.0, z)])
        deck.lid(GREY, z - 2.0, -half * 0.25, up=False)
        for side in deck.sides:
            storey = tall / rows
            ribbons(side, WHITE, (z, z + tall), [(z + storey * k + 1.6, z + storey * (k + 1) - 1.3) for k in range(rows)], rows + 2)
        deck.ring(WHITE, [(0.0, z + tall), (-half * 0.3, z + tall + 1.5)])
        deck.lid(GREY, z + tall + 1.5, -half * 0.3)
    lib.lathe(p, RED, [(step * 12 - 2.0, 2.9), (step * 12, 2.9), (step * 12 + 0.1, 1.5), (309.0, 1.2)], n=4)
    lib.lathe(p, RED, [(308.9, 0.75), (331.2, 0.45)], n=4)
    lib.block(p, RED_LAMP, (-0.45, -0.45, 331.0), (0.45, 0.45, 332.0))
    hall = Block(p, rect(46.0, 38.0))                                        # the building between its feet
    for side in hall.sides:
        ribbons(side, WHITE, (0.0, 20.0), [(0.2, 3.1), *storeys(3.9, 4, 3.9, 0.9, 2.0)], 1)
    hall.lid(GREY, 20.0)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "City")
