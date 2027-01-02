"""Lunches and sweets from around the world, for a desk, and four of them to carry (docs/assets/briefs/world-food.md, with each one's parts and sizes): sushi, tacos, steamed dumplings,
a thali, mezze, paella, injera with stews, bibimbap, rice balls, samosas, a soft pretzel, jollof rice, macarons, pancakes, a salad, baklava, a cheese board, a sundae and a bowl of
matcha; in the hand an ice cream cone, mate in a gourd, hot cocoa and a burrito.

Run through tools/build_site_assets.py, group "desk_world". The eater sits at -Y.
"""

from math import cos, pi, radians, sin
from pathlib import Path
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import holiday_lib as hol
from decor_shapes import paint
from fresh_lib import Prop, block, lathe, prism, rod, skin, sweep
from mathutils import Vector

YELLOW, ORANGE, RED, BLACK, PINK, GREEN = "paint_yellow", "food_orange", "berry_red", "black", "pink", "apple_green"
STEEL, DARK, WALNUT, OAK, CREAM, TAN, TEAL, SKY = "metal_galv", "metal_dark", "wood_dark", "wood_light", "cream", "tan", "trailer_teal", "tile_blue"
LEAF, NAVY, CRUST, DOUGH, BROWN, LETTUCE, PORCELAIN, GOLDEN = "pine", "navy", "crust", "dough", "dark_brown", "corn_leaf", "porcelain", "golden"
RICE, GLASS, BRICK, CLAY = "enamel_white", "clear_glass", "brick", "terracotta"
STUCCO, EGG, YOLK, SAUCE, TEDDY, VIOLET = "stucco", "egg_white", "glow_amber", "rust_dark", "teddy", "alien_violet"
UP = (0, 0, 1)

PIECES, piece = lib.registry()


def box(u0, v0, u1, v1):
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def put(outline, at, turn=0.0):
    """An outline (x, y), turned by `turn` radians and moved to `at`."""
    c, s = cos(turn), sin(turn)
    return [(at[0] + x * c - y * s, at[1] + x * s + y * c) for x, y in outline]


def over(z):
    """The paint area of the faces that look up from above the height z."""
    return {"view": UP, "where": lambda c: c.z > z}


def dish(p, colour, at, radius, tall, n=16, wall=.0025, foot=.60):
    """A plate or a small bowl. Returns the height of what lies in it."""
    x, y, z = at
    lathe(p, colour, [(z, radius * foot), (z + tall * .25, radius * (foot + .06)), (z + tall, radius), (z + tall + wall * .4, radius - wall), (z + tall * .25 + wall, radius * foot)], centre=(x, y), n=n)
    return z + tall * .25 + wall


def filled(p, colour, filling, at, radius, tall, n=12):
    """A small bowl with something liquid in it."""
    x, y, z = at
    low = dish(p, colour, at, radius, tall, n=n)
    lathe(p, filling, [(low - .001, radius * .58), (z + tall * .74, radius * .875)], centre=(x, y), n=n)


def mound(p, colour, at, radii, tall, n=9, seed=1, rough=.10):
    """A heap that lies flat on what is under it: (x, y, height of its foot), half sizes, height."""
    rng = random.Random(seed)
    x, y, z = at
    jog = [1 + rng.uniform(-rough, rough) for _ in range(n)]
    rings = []
    for share, lift in ((1.0, 0), (.90, .45), (.58, .84), (.18, 1.0)):
        rings.append([(x + radii[0] * share * jog[k] * cos(2 * pi * k / n), y + radii[1] * share * jog[k] * sin(2 * pi * k / n), z + tall * lift) for k in range(n)])
    skin(p, colour, rings)


def scattered(p, colour, spots, radius, squash=1.0, n=6):
    """Balls that lie on something: spots are (x, y, height of what is under them)."""
    for x, y, z in spots:
        hol.ball(p, colour, (x, y, z + radius * squash * .88), radius, n=n, squash=squash)


def slices(p, rim, flesh, spots, radius, thick):
    """Round slices lying flat, with a rim of another colour."""
    for x, y, z in spots:
        lathe(p, rim, [(z, radius), (z + thick, radius)], centre=(x, y), n=10)
        paint(p, rim, [(flesh, lib.circle(10, radius * .80, x, y))], view=UP, where=lambda c, x=x, y=y, top=z + thick: abs(c.z - top) < .0005 and (c.x - x) ** 2 + (c.y - y) ** 2 < radius ** 2)


def wedge(p, rind, flesh, at, turn, radius=.020, wide=.70, n=6):
    """A wedge of lemon or lime on its rind: a slice of a ball with its cut faces up, each inside an edge of rind."""
    x, y, z = at
    along, side = Vector((cos(turn), sin(turn), 0)), Vector((-sin(turn), cos(turn), 0))
    steps = [-pi / 2 + pi * k / n for k in range(n + 1)]
    spine = [Vector((x, y, z + radius)) + along * (radius * 1.25 * sin(a)) for a in steps]
    depth = [max(radius * cos(a), radius * .04) for a in steps]
    for way in (1, -1):
        rim = [q + side * (way * d * wide) - Vector((0, 0, d * .45)) for q, d in zip(spine, depth)]
        cut = [q.lerp(r, .80) for q, r in zip(spine, rim)]
        low = [q - Vector((0, 0, d)) for q, d in zip(spine, depth)]
        for k in range(n):
            hol.facet(p, flesh, (spine[k], spine[k + 1], cut[k + 1], cut[k])[::way])
            hol.facet(p, rind, (cut[k], cut[k + 1], rim[k + 1], rim[k])[::way])
            hol.facet(p, rind, (rim[k], rim[k + 1], low[k + 1], low[k])[::way])


def sticks(p, start, end, apart=.010, lift=.0):
    """Two chopsticks that lie side by side from their thick end to their tip."""
    a, b = Vector(start), Vector(end)
    side = Vector((-(b - a).y, (b - a).x, 0)).normalized() * apart
    for way in (0, 1):
        sweep(p, WALNUT, [a + side * way, b + side * way * .7 + Vector((0, 0, lift))], [.0042, .0026], n=6)


# ===== Lunches ====================================================================================================================
@piece("Sushi")
def sushi():
    """A wooden board on two feet with four nigiri, four rolls, ginger, wasabi, soy sauce and chopsticks."""
    p = Prop("FD_Sushi_01")
    for x in (-.085, .085):
        block(p, OAK, (x - .010, -.050, 0), (x + .010, .050, .016))
    block(p, OAK, (-.125, -.065, .015), (.125, .065, .025), cut=.003)
    top = .0245
    for k, fish in enumerate((ORANGE, "meat_red", YELLOW, "pink")):
        x = -.094 + .035 * k
        skin(p, RICE, [[(x + a * s, .030 + b * s, z) for a, b in ((-.0115, -.022), (.0115, -.022), (.0115, .022), (-.0115, .022))] for s, z in ((.90, top), (1, top + .005), (.96, top + .013))])
        rows = []
        for y, z, s in ((-.0295, .0060, .85), (-.020, .0120, 1), (0, .0140, 1.05), (.020, .0120, 1), (.0295, .0060, .85)):
            rows.append([(x + u * s, .030 + y, top + z + v) for u, v in ((-.0135, -.0015), (.0135, -.0015), (.0105, .0045), (-.0105, .0045))])
        skin(p, fish, rows)
        if k == 2:
            band = [(-.0149, .0005), (.0149, .0005), (.0149, .0135), (.0118, .0192), (-.0118, .0192), (-.0149, .0135)]
            prism(p, LEAF, [(x + u, top + v) for u, v in band], .0265, .0335, plane="y")
    for k, core in enumerate((ORANGE, LEAF, RED, ORANGE)):
        at = (-.092 + .037 * k, -.032)
        lathe(p, BLACK, [(top, .0150), (top + .020, .0150)], centre=at, n=12)
        paint(p, BLACK, [(RICE, lib.circle(12, .0135, *at))], **over(top + .019))
        paint(p, RICE, [(core, lib.circle(6, .0060, *at))], **over(top + .0195))
    for k in range(3):
        mound(p, PINK, (.066 + .010 * k, .034 - .006 * (k % 2), top), (.010, .013), .010 + .002 * k, n=7, seed=k + 3, rough=.2)
    mound(p, GREEN, (.100, .036, top), (.0085, .0085), .012, n=7, seed=8)
    filled(p, NAVY, BROWN, (.090, -.028, top), .023, .014)
    sticks(p, (.115, -.090, .0042), (-.115, -.087, .0026))
    return p


@piece("Tacos")
def tacos():
    """Three tacos in a bent steel rack, with two wedges of lime beside them."""
    p = Prop("FD_Tacos_01")
    block(p, STEEL, (-.088, -.040, 0), (.088, .040, .003))
    for x in (-.084, -.028, .028, .084):
        prism(p, STEEL, [(x - .004, .002), (x + .004, .002), (x + .0012, .046), (x - .0012, .046)], -.040, .040, plane="y")
    rng = random.Random(4)
    for k in range(3):
        x = -.056 + .056 * k
        taco(p, x, rng)
    for turn, at in ((.4, (.116, -.010)), (1.9, (.120, .032))):
        wedge(p, LEAF, GREEN, (*at, 0), turn)
    return p


def taco(p, x, rng):
    """A folded tortilla between two walls of the rack, filled up to its edge."""
    low, high, half = .003, .062, .064
    steps = [-1, -.8, -.4, 0, .4, .8, 1]
    for way in (1, -1):
        outer = [Vector((x + way * .0215 * (1 - .35 * t * t), half * t, high - .030 * t ** 4)) for t in steps]
        inner = [q - Vector((way * .0030, 0, 0)) for q in outer]
        foot = [Vector((x + way * .0080, half * t * .80, low + .024 * t * t)) for t in steps]
        for a in range(6):
            hol.facet(p, DOUGH, (foot[a], outer[a], outer[a + 1], foot[a + 1])[::way])
            hol.facet(p, GOLDEN, (foot[a] - Vector((way * .0030, 0, -.001)), foot[a + 1] - Vector((way * .0030, 0, -.001)), inner[a + 1], inner[a])[::way])
            hol.facet(p, DOUGH, (outer[a], inner[a], inner[a + 1], outer[a + 1])[::way])
    for a in range(6):
        t, u = steps[a], steps[a + 1]
        hol.facet(p, DOUGH, [(x + sx * .0080, half * q * .80, low + .024 * q * q) for sx, q in ((-1, t), (-1, u), (1, u), (1, t))])
    skin(p, BROWN, [[(x + u * s, half * t * .76, z + bend * t * t) for u, z, bend in ((-.0065, low + .003, .010), (.0065, low + .003, .010), (.0145, .049, -.006), (0, .055, -.006), (-.0145, .049, -.006))]
                    for t, s in ((-1, .55), (-.5, .95), (0, 1), (.5, .95), (1, .55))])
    for k in range(2):
        mound(p, RED, (x + .003 - .006 * k, -.015 + .030 * k, .0515), (.0085, .0100), .0070, n=6, seed=k + 20, rough=.2)
    for k in range(7):                                    # diced onion and chopped cilantro
        y = -.036 + .012 * k
        at = (x + (.0065 if k % 2 else -.0060) + rng.uniform(-.001, .001), y, .0542 - 3.2 * y * y)
        if k % 2 == 0:
            block(p, RICE, tuple(q - .0028 for q in at), tuple(q + .0028 for q in at))
        else:
            hol.ball(p, GREEN if k % 4 == 1 else LEAF, at, .0048, n=5, squash=.55)


@piece("DumplingSteamer")
def dumpling_steamer():
    """A bamboo steamer with seven pleated dumplings on a leaf, and a dish of sauce."""
    p = Prop("FD_DumplingSteamer_01")
    lathe(p, OAK, [(0, .090), (.052, .090), (.052, .083), (.012, .083)], n=20)
    for z in (.006, .040):
        lathe(p, TAN, [(z, .0885), (z, .0918), (z + .007, .0918), (z + .007, .0885)], n=20, wrap=True)
    lathe(p, LEAF, [(.011, .074), (.0135, .072)], n=14)
    spots = [(0, 0)] + [(.050 * cos(2 * pi * k / 6 + .2), .050 * sin(2 * pi * k / 6 + .2)) for k in range(6)]
    for x, y in spots:
        n = 12
        rings = [[(x + r * (1 - (ridge if k % 2 else 0)) * cos(2 * pi * k / n), y + r * (1 - (ridge if k % 2 else 0)) * sin(2 * pi * k / n), z) for k in range(n)]
                 for r, z, ridge in ((.0165, .013, 0), (.0225, .020, .02), (.0200, .030, .10), (.0095, .0385, .22), (.0040, .0410, .1))]
        skin(p, RICE, rings)
    filled(p, NAVY, BROWN, (.128, -.050, 0), .027, .016)
    mound(p, RED, (.128, -.050, .0105), (.007, .006), .0045, n=6)
    return p


@piece("Thali")
def thali():
    """A steel tray with rice, a curry, lentils, yogurt, a folded flatbread and a wedge of lime."""
    p = Prop("FD_Thali_01")
    low = dish(p, STEEL, (0, 0, 0), .150, .016, n=16, foot=.88)
    for k, (stew, bits) in enumerate((("rust", ORANGE), (YELLOW, GREEN), (RICE, LEAF), (LEAF, CREAM))):
        a = radians(150 - 40 * k)
        x, y = .098 * cos(a), .098 * sin(a)
        filled(p, STEEL, stew, (x, y, low - .0005), .031, .026, n=8)
        for q in range(2):
            turn = q * 2.6 + k
            block_at(p, bits, (x + .012 * cos(turn), y + .012 * sin(turn), low + .0165), .0062 if k < 2 else .0042)
    mound(p, RICE, (-.010, -.002, low - .0005), (.040, .034), .030, n=11, seed=5)
    for k in range(4):
        block_at(p, ORANGE if k % 2 else LEAF, (-.010 + .016 * cos(1.3 * k), -.002 + .013 * sin(1.3 * k), low + .0265 - .002 * (k % 2)), .0035)
    for lift, r, turn in ((-.0005, .056, .06), (.0042, .053, .12)):    # a round flatbread folded in half
        half = [(r * cos(pi * k / 7), r * sin(pi * k / 7)) for k in range(8)]
        prism(p, DOUGH, put(half, (-.012, -.106), turn), low + lift, low + lift + .0052, bevel=.0015 if lift > 0 else 0)
    spots = [(CRUST, lib.circle(5, r, *put([(x, y)], (-.012, -.106), .12)[0])) for x, y, r in ((-.026, .018, .0060), (-.002, .034, .0070), (.022, .020, .0065), (.036, .010, .0032), (-.006, .012, .0042))]
    paint(p, DOUGH, spots, **over(low + .009))
    wedge(p, LEAF, GREEN, (.082, -.062, low - .0005), 2.3)
    return p


def block_at(p, colour, at, half):
    """A small cube around a point."""
    block(p, colour, tuple(q - half for q in at), tuple(q + half for q in at), cut=half * .3)


@piece("Mezze")
def mezze():
    """A plate with a swirl of hummus, five falafel, flatbread in triangles, cucumber, tomatoes and olives."""
    p = Prop("FD_Mezze_01")
    low = dish(p, TEAL, (0, 0, 0), .145, .018, n=22, foot=.78) - .0005
    lathe(p, CREAM, [(low, .044), (low + .009, .047), (low + .014, .040), (low + .009, .028), (low + .012, .012), (low + .015, .006)], centre=(-.038, .030), n=14)
    lathe(p, GOLDEN, [(low + .0085, .030), (low + .0108, .0245)], centre=(-.038, .030), n=12)
    lathe(p, CREAM, [(low + .010, .013), (low + .0155, .005)], centre=(-.038, .030), n=8)
    for k in range(5):
        a = radians(35 * k - 70)
        hol.ball(p, TEDDY, (.030 + .046 * cos(a), .022 + .058 * sin(a), low + .0150), .0168, n=8, squash=.92)
    for k in range(4):
        at = (-.070 + .026 * k, -.060 - .010 * sin(k))
        prism(p, DOUGH, put([(-.026, -.018), (.026, -.018), (0, .030)], at, .3 - .22 * k), low + .0030 * k, low + .0030 * k + .0055, bevel=.0012)
    slices(p, LEAF, LETTUCE, [(.046, -.072, low), (.060, -.060, low + .004)], .0150, .004)
    scattered(p, RED, [(.010, .078, low), (.032, .086, low), (.084, -.026, low)], .0105, n=7)
    scattered(p, BLACK, [(.006, .040, low), (.018, .020, low), (-.094, .022, low), (-.100, .002, low)], .0078, squash=1.1)
    return p


@piece("Paella")
def paella():
    """A wide pan with two red handles: yellow rice, prawns, mussels, peas, peppers and lemon."""
    p = Prop("FD_Paella_01")
    lathe(p, DARK, [(0, .130), (.003, .134), (.030, .150), (.032, .1475), (.006, .130)], n=18)
    for way in (1, -1):
        sweep(p, "fabric_red", [(way * .1440, -.030, .027), (way * .176, -.024, .036), (way * .182, 0, .038), (way * .176, .024, .036), (way * .1440, .030, .027)], .0048, n=5)
    lathe(p, YELLOW, [(.005, .129), (.019, .1385), (.0225, .100), (.0240, .020)], n=16)
    top = .0215
    for k in range(5):
        a = 2 * pi * k / 5
        prawn(p, (.082 * cos(a), .082 * sin(a), top), a)
        b = a + pi / 5
        mussel(p, (.104 * cos(b), .104 * sin(b), .0190), b)
    for k in range(3):
        a = 2 * pi * k / 3 + .5
        wedge(p, "lemon", "cream", (.030 * cos(a), .030 * sin(a), top), a + 1.5, radius=.0165, n=4)
    rng = random.Random(9)
    for k in range(12):
        a, r = 2 * pi * k / 12 + rng.uniform(-.1, .1), rng.uniform(.046, .064)
        if k % 4:
            hol.ball(p, GREEN, (r * cos(a), r * sin(a), top + .0042), .0048, n=4)
        else:
            sweep(p, RED, [(r * cos(a), r * sin(a), top + .0030), ((r + .004) * cos(a + .3), (r + .004) * sin(a + .3), top + .0040), (r * cos(a + .55), r * sin(a + .55), top + .0030)], .0030, n=4)
    return p


def prawn(p, at, turn):
    """A curled prawn lying on its side, with a tail."""
    x, y, z = at
    path, size = [], []
    for k in range(6):
        a = turn + radians(-120 + 46 * k)
        path.append((x + .0125 * cos(a), y + .0125 * sin(a), z + .0055))
        size.append((.0062, .0074, .0072, .0062, .0048, .0032)[k])
    sweep(p, ORANGE, path, size, n=4)
    tip, out = Vector(path[-1]), (Vector(path[-1]) - Vector(path[-2])).normalized()
    side = Vector((-out.y, out.x, 0))
    skin(p, RED, [[tip - out * .003 + side * u + Vector((0, 0, v)) for u, v in ((-.002, -.0018), (.002, -.0018), (.002, .0018), (-.002, .0018))],
                  [tip + out * .010 + side * u + Vector((0, 0, v)) for u, v in ((-.006, -.0018), (.006, -.0018), (.006, .0010), (-.006, .0010))]])


def mussel(p, at, turn):
    """Half a mussel: a dark pointed shell with orange meat in it."""
    x, y, z = at
    shape = [(-.019, 0), (-.008, -.0085), (.008, -.0105), (.018, -.005), (.018, .005), (.008, .0105), (-.008, .0085)]
    rows = [[(u, v, z + h) for u, v in put([(a * s, b * s) for a, b in shape], (x, y), turn + .5)] for s, h in ((.55, 0), (1, .0085), (.86, .0085), (.45, .0045))]
    skin(p, NAVY, rows)
    skin(p, ORANGE, [[(u, v, z + h) for u, v in put([(a * s, b * s) for a, b in shape], (x, y), turn + .5)] for s, h in ((.50, .0040), (.62, .0075), (.30, .0105))])


@piece("Injera")
def injera():
    """A flat spongy bread full of small holes on a woven tray, with six stews on it and two rolls of the same bread."""
    p = Prop("FD_Injera_01")
    lathe(p, TAN, [(0, .140), (.006, .150), (.020, .165), (.022, .161), (.010, .146)], n=24)
    paint(p, TAN, [(BRICK, put(box(.1485, -.008, .1625, .008), (0, 0), 2 * pi * k / 12)) for k in range(12)], view=UP, where=lambda c: .0095 < c.z)
    lathe(p, STUCCO, [(.0095, .142), (.0125, .141)], n=24, phase=.05)
    rng = random.Random(2)
    dots = [(r * cos(a), r * sin(a)) for a, r in ((2 * pi * k / 15, .128 + .006 * (k % 2)) for k in range(15))]
    dots += [(x, y) for x, y in ((r * cos(a), r * sin(a)) for a, r in ((2.4 * k, .0195 * k ** .5) for k in range(2, 36))) if all((x - u) ** 2 + (y - v) ** 2 > .037 ** 2 for u, v in ((0, 0), (.078, .018), (.024, .078), (-.054, .066), (-.084, -.012), (-.036, -.078))) and not (.030 < x and y < -.022)]
    paint(p, STUCCO, [(TEDDY, lib.circle(4, .0026, x, y)) for x, y in dots], **over(.012))
    stews = ((0, 0, .033, .024, "rust"), (.078, .018, .032, .016, YELLOW), (.024, .078, .033, .016, LEAF), (-.054, .066, .031, .017, ORANGE), (-.084, -.012, .032, .016, CLAY), (-.036, -.078, .032, .015, LETTUCE))
    for k, (x, y, r, tall, colour) in enumerate(stews):
        mound(p, colour, (x, y, .0120), (r, r * .92), tall, n=10, seed=k + 30, rough=.14)
    hol.ball(p, RICE, (0, 0, .0310), .0175, n=9, squash=1.05)
    for x, y in ((.072, .010), (.086, .024), (.018, .072), (.032, .086)):
        block_at(p, ORANGE if y > .05 else GREEN, (x, y, .0265), .0036)
    for k, (y, turn) in enumerate(((-.046, -.35), (-.090, -.15))):
        roll(p, (.074, y, .0120), turn + .1 * rng.random(), .036 + .004 * k)
    return p


def roll(p, at, turn, half):
    """A rolled-up flatbread: a flattened tube with the turn of the roll in its ends."""
    x, y, z = at
    along, side = Vector((cos(turn), sin(turn), 0)), Vector((-sin(turn), cos(turn), 0))
    hoop = [(.013 * cos(2 * pi * k / 8), .0095 + .0095 * sin(2 * pi * k / 8)) for k in range(8)]
    skin(p, STUCCO, [[Vector((x, y, z)) + along * t + side * u + Vector((0, 0, v)) for u, v in hoop] for t in (-half, half)])
    for way in (1, -1):
        inner = [Vector((x, y, z)) + along * (way * (half + .0004)) + side * (u * .5) + Vector((0, 0, .0095 + (v - .0095) * .5)) for u, v in hoop]
        hol.facet(p, TEDDY, inner[::way])


@piece("Bibimbap")
def bibimbap():
    """A stone bowl of rice under sectors of vegetables and beef, a fried egg in the middle, and a spoon."""
    p = Prop("FD_Bibimbap_01")
    lathe(p, DARK, [(0, .052), (.006, .056), (.030, .082), (.058, .090), (.060, .084), (.048, .081), (.040, .060)], n=18)
    lathe(p, RICE, [(.039, .060), (.0500, .0815), (.0530, .060), (.0540, .020)], n=18)
    fillings = (ORANGE, LEAF, BROWN, CREAM, RED, LETTUCE)
    for k, colour in enumerate(fillings):
        for q in range(4):
            a = 2 * pi * (k + (q + .5) / 4) / 6
            lean = .25 if q % 2 else -.2
            r0, r1 = .026, .072
            rod(p, colour, (r0 * cos(a), r0 * sin(a), .0555), (r1 * cos(a + lean * .5), r1 * sin(a + lean * .5), .0540 + .002 * (q % 2)), .0082, n=5)
    mound(p, EGG, (0, 0, .0545), (.031, .029), .0080, n=11, seed=3, rough=.16)
    lathe(p, YOLK, [(.060, .0115), (.0655, .0105), (.0685, .0060)], n=10)
    mound(p, RED, (.021, -.012, .0590), (.0100, .0085), .0085, n=8, seed=6)
    for k in range(1, 6):
        a = 2 * pi * k / 7
        rod(p, CREAM, (.0205 * cos(a), .0205 * sin(a), .0605), (.0235 * cos(a + .1), .0235 * sin(a + .1), .0605), .0013, n=4)
    sweep(p, STEEL, [(.108, -.085, .0036), (.108, .010, .0028), (.108, .034, .0045)], [.0036, .0026, .0030], n=6)
    lathe(p, STEEL, [(0, .0070), (.0055, .0160), (.0065, .0150), (.0030, .0060)], centre=(.108, .050), n=12)
    return p


@piece("Onigiri")
def onigiri():
    """Three rice balls in the shape of a triangle, each with a strip of seaweed, on a long plate with pickles."""
    p = Prop("FD_Onigiri_01")
    prism(p, PORCELAIN, lib.chamfered(0, 0, .120, .048, .012), 0, .004)
    lib.frame(p, PORCELAIN, lib.chamfered(0, 0, .124, .052, .014), lib.chamfered(0, 0, .116, .044, .011), .003, .010)
    shape = [(-.034, 0), (.034, 0), (.039, .008), (.007, .062), (-.007, .062), (-.039, .008)]
    for k in range(3):
        x = -.066 + .058 * k
        y = -.010 + .010 * k
        prism(p, RICE, [(x + u * .80, .0038 + v * .88) for u, v in shape], y - .0145, y + .0145, bevel=.004, plane="y")
        prism(p, BLACK, [(x - .0135, .0036), (x + .0135, .0036), (x + .0135, .0330), (x - .0135, .0330)], y - .0155, y + .0155, plane="y")
        if k == 1:
            hol.ball(p, RED, (x, y - .0125, .0420), .0060, n=7)
    for k in range(3):
        lathe(p, YELLOW, [(.0038 + .0035 * k, .0110), (.0078 + .0035 * k, .0110)], centre=(.094 - .005 * k, -.022 + .010 * k), n=10)
    return p


@piece("Samosas")
def samosas():
    """Three fried pastry pyramids on a leaf of paper, with green chutney."""
    p = Prop("FD_Samosas_01")
    low = dish(p, BRICK, (0, 0, 0), .110, .016, n=18, foot=.80) - .0005
    prism(p, "paper", put(box(-.062, -.062, .062, .062), (0, 0), .5), low, low + .0015)
    for k, (x, y, turn) in enumerate(((-.042, .018, .3), (.016, .040, 2.5), (-.016, -.036, 4.3))):
        samosa(p, (x, y, low + .0013), turn, 1 - .04 * k)
    filled(p, STEEL, LEAF, (.056, -.030, low + .0005), .027, .020)
    for x, y in ((.050, -.026), (.062, -.036)):
        hol.ball(p, GREEN, (x, y, low + .0160), .0028, n=5)
    return p


def samosa(p, at, turn, scale):
    """A pyramid with three flat sides on three corners, standing on a crimped seam."""
    x, y, z = at

    def ring_of(share, lift, flat):
        out = []
        for k in range(6):
            a, r = pi * k / 3 + turn, (.039 if k % 2 == 0 else .0195 + flat) * share * scale
            out.append((x + r * cos(a), y + r * sin(a), z + lift * scale))
        return out
    skin(p, CRUST, [ring_of(.96, 0, .002), ring_of(1.03, .0035, .003), ring_of(.93, .0075, .002), ring_of(.60, .0245, .003), ring_of(.10, .0470, .010)])


@piece("Pretzel")
def pretzel():
    """A big soft pretzel with coarse salt on a paper napkin, mustard beside it."""
    p = Prop("FD_Pretzel_01")
    prism(p, RICE, put(box(-.095, -.082, .095, .082), (0, 0), .06), 0, .0015)
    paint(p, RICE, [(SKY, put(box(-.095, v, .095, v + .008), (0, 0), .06)) for v in (-.072, .064)] + [(SKY, put(box(u, -.082, u + .008, .082), (0, 0), .06)) for u in (-.085, .077)], **over(.0014))
    # from one end on the big loop, over the twist, round the back and to the other end: the twist lies on top of itself
    path = [(-.055, .041, .0145), (-.032, .014, .006), (-.010, -.012, .003), (.010, -.036, .012), (.036, -.050, .004), (.064, -.034, 0), (.072, .004, 0), (.056, .040, 0), (.024, .058, 0), (0, .060, 0)]
    loop = path + [(-x, y, z if k != 6 else 0) for k, (x, y, z) in enumerate(path[-2::-1])]
    size = [.0070, .0078, .0080, .0082, .0100, .0120, .0132, .0136, .0138, .0138]
    size += size[-2::-1]
    points = []
    for k, ((x, y, z), r) in enumerate(zip(loop, size)):
        under = len(path) < k < len(loop) - 2              # the second end lies on the big loop too
        points.append((x, y - .004, .0012 + r * .92 + (0 if under else z)))
    sweep(p, "rust", points, size, n=6)
    rng = random.Random(6)
    for k in range(4, len(points) - 4):
        for q in range(1 + k % 2):
            a, b = Vector(points[k]), Vector(points[k + 1])
            at = a.lerp(b, .25 + .5 * q + rng.uniform(-.1, .1))
            up = Vector((rng.uniform(-.4, .4), rng.uniform(-.4, .4), 1)).normalized()
            block_at(p, RICE, tuple(at + up * (size[k] * .98)), .0019)
    filled(p, PORCELAIN, YELLOW, (.118, -.050, 0), .025, .018)
    return p


@piece("Jollof")
def jollof():
    """A plate of red rice with a drumstick, fried plantain and a few greens, a fork beside it."""
    p = Prop("FD_JollofRice_01")
    low = dish(p, PORCELAIN, (0, 0, 0), .128, .018, n=20, foot=.72) - .0005
    mound(p, CLAY, (-.022, .010, low), (.066, .060), .034, n=13, seed=12, rough=.08)
    rng = random.Random(8)
    for k in range(9):
        a, r = 2.4 * k, .012 + .0045 * k
        block_at(p, (GREEN, ORANGE, RED)[k % 3], (-.022 + r * cos(a), .010 + r * sin(a) * .9, low + .0325 - .00012 * (r * 1000) * (1 + .2 * rng.random())), .0034)
    for k in range(5):
        x, y = .052 + .010 * k - .012 * (k > 2), -.046 + .018 * k
        lathe(p, GOLDEN, [(low + .0025 * (k % 2), .0165), (low + .0070 + .0025 * (k % 2), .0160)], centre=(x, y), n=9)
        paint(p, GOLDEN, [(CRUST, lib.circle(7, .0095, x, y))], view=UP, where=lambda c, x=x, y=y: (c.x - x) ** 2 + (c.y - y) ** 2 < .0166 ** 2 and c.z > low + .006)
    sweep(p, TEDDY, [(-.066, -.056, low + .014), (-.050, -.052, low + .0185), (-.030, -.048, low + .0190), (-.010, -.046, low + .013), (.006, -.045, low + .009)], [.0080, .0155, .0185, .0120, .0055], n=8)
    sweep(p, CREAM, [(.002, -.045, low + .010), (.030, -.043, low + .0080)], .0042, n=6)
    for y in (-.0465, -.0395):
        hol.ball(p, CREAM, (.031, y, low + .0075), .0052, n=6)
    fork(p, .145)
    return p


def fork(p, x):
    """A fork that lies on the table with its tines up."""
    sweep(p, STEEL, [(x, -.085, .0042), (x, .012, .0030), (x, .030, .0050)], [.0042, .0028, .0036], n=6)
    block(p, STEEL, (x - .0095, .028, .0036), (x + .0095, .046, .0060))
    for k in range(4):
        u = x - .0080 + .00533 * k
        sweep(p, STEEL, [(u, .045, .0048), (u, .074, .0030)], [.0014, .0009], n=4)


@piece("Salad")
def salad():
    """A wooden bowl of leaves with tomatoes, egg, cucumber and radish."""
    p = Prop("FD_Salad_01")
    lathe(p, OAK, [(0, .050), (.006, .054), (.030, .088), (.060, .102), (.062, .097), (.034, .082), (.012, .052)], n=18)
    lathe(p, LEAF, [(.014, .055), (.034, .081), (.052, .090), (.060, .060), (.064, .020)], n=14)
    rng = random.Random(3)
    for k in range(20):
        a, r = 2.4 * k, .088 * ((k + .5) / 20) ** .5
        leaf(p, (LETTUCE, LEAF, GREEN)[k % 3], Vector((r * cos(a), r * sin(a), .066 - 1.6 * r * r)), a + rng.uniform(-.6, .6), rng)
    for x, y in ((.044, .022), (-.030, .044), (-.050, -.030), (.014, -.056)):
        hol.ball(p, RED, (x, y, .0690), .0115, n=8)
    slices(p, "plant_green", CREAM, [(.030, -.026, .0690), (-.016, -.030, .0690), (-.058, .010, .0690)], .0160, .0035)
    slices(p, RED, RICE, [(.058, -.018, .0670), (.006, .058, .0690)], .0110, .0028)
    for x, y, turn in ((.008, .014, .5), (-.018, .006, 2.2)):
        egg = [(-.017, 0), (-.009, .0110), (.004, .0120), (.014, .0070), (.017, 0), (.014, -.0070), (.004, -.0120), (-.009, -.0110)]
        prism(p, EGG, put(egg, (x, y), turn), .0690, .0790, bevel=.002)
        paint(p, EGG, [(YOLK, lib.circle(8, .0068, *put([(-.001, 0)], (x, y), turn)[0]))], view=UP, where=lambda c, x=x, y=y: c.z > .0785 and (c.x - x) ** 2 + (c.y - y) ** 2 < .019 ** 2)
    fork(p, .120)
    return p


def leaf(p, colour, at, turn, rng):
    """A curly salad leaf: a folded fan, seen from both sides."""
    along, side = Vector((cos(turn), sin(turn), .35)).normalized(), Vector((-sin(turn), cos(turn), 0))
    long, wide = rng.uniform(.026, .034), rng.uniform(.015, .020)
    foot, tip = at - along * long * .5, at + along * long * .6 + Vector((0, 0, .003))
    left, right = (at + side * (way * wide) + Vector((0, 0, .008)) for way in (1, -1))
    under = at - Vector((0, 0, .008))
    for a, b in ((foot, left), (left, tip), (tip, right), (right, foot)):
        hol.facet(p, colour, (at, b, a))
        hol.facet(p, colour, (under, a, b))


@piece("CheeseBoard")
def cheese_board():
    """A board with a wedge, a small round cheese with a piece out of it, crackers, grapes, figs and a knife."""
    p = Prop("FD_CheeseBoard_01")
    prism(p, WALNUT, lib.chamfered(0, 0, .150, .095, .030), 0, .014, bevel=.003)
    top = .0137
    prism(p, "corn_cob", [(-.118, .018), (-.040, .018), (-.046, .066), (-.070, .074)], top, top + .034, bevel=.0015)
    paint(p, "corn_cob", [(ORANGE, lib.circle(7, r, x, z)) for x, z, r in ((-.100, top + .012, .0045), (-.084, top + .022, .0060), (-.060, top + .010, .0050), (-.052, top + .025, .0035))], view=(0, -1, 0), where=lambda c: c.y < .0185)
    n, hole = 16, 3
    rim = [(.030 + .036 * cos(2 * pi * k / n), .038 + .036 * sin(2 * pi * k / n)) for k in range(n + 1 - hole)]
    outline = [(.030, .038)] + [(.030 + (x - .030) * cos(-.9) - (y - .038) * sin(-.9), .038 + (x - .030) * sin(-.9) + (y - .038) * cos(-.9)) for x, y in rim]
    for z0, z1, colour, grow in ((0, .004, RICE, 1), (.004, .016, "enamel_cream", .99), (.016, .020, RICE, 1)):
        prism(p, colour, [(.030 + (x - .030) * grow, .038 + (y - .038) * grow) for x, y in outline], top + z0, top + z1)
    for k in range(6):                                    # crackers that stand in a row
        lathe(p, GOLDEN, [(-.030 + .0095 * k, .0172), (-.024 + .0095 * k, .0172)], centre=(-.030, top + .0168), axis="x", n=8)
    rng = random.Random(5)
    for k in range(17):
        row = (k >= 9) + (k >= 15)
        q = k - (0, 9, 15)[row]
        r = (.019, .0115, .005)[row]
        a = 2 * pi * q / (9, 6, 2)[row] + row * .4
        hol.ball(p, VIOLET if k % 4 else "navy", (.105 + r * 1.15 * cos(a), .012 + r * 1.5 * sin(a), top + .0078 + .0088 * row), .0088 + rng.uniform(-.0005, .0005), n=6)
    sweep(p, "bark", [(.109, .0174, top + .0250), (.111, .030, top + .0370), (.119, .038, top + .0410)], .0022, n=5)
    drop = [(0, .0200), (.0035, .0125), (.0110, .0040), (.0120, -.0045), (.0065, -.0120), (-.0065, -.0120), (-.0120, -.0045), (-.0110, .0040), (-.0035, .0125)]
    for x, y, turn in ((-.104, -.026, .5), (-.076, -.048, -.9)):    # halves of a fig, the cut side up
        skin(p, VIOLET, [[(u, v, top + lift) for u, v in put([(a * share, b * share) for a, b in drop], (x, y), turn)] for share, lift in ((.55, 0), (.92, .0045), (1, .0105))])
        for colour, share, base in ((CREAM, .84, VIOLET), (PINK, .62, CREAM)):
            paint(p, base, [(colour, put([(a * share, b * share) for a, b in drop], (x, y), turn))], view=UP, where=lambda c, x=x, y=y: c.z > top + .0100 and (c.x - x) ** 2 + (c.y - y) ** 2 < .0005)
    sweep(p, BLACK, [(.050, -.066, top + .0062), (.112, -.056, top + .0062)], [.0052, .0062], n=6)
    prism(p, STEEL, put([(-.072, -.004), (-.060, -.010), (.004, -.008), (.004, .006), (-.070, .006)], (.050, -.066), .16), top + .0045, top + .0065)
    return p


# ===== Breakfast and sweets =======================================================================================================
@piece("Pancakes")
def pancakes():
    """A stack of five pancakes with syrup running down, butter, and berries."""
    p = Prop("FD_Pancakes_01")
    low = dish(p, SKY, (0, 0, 0), .105, .016, n=20, foot=.72) - .0005
    z = low
    for k in range(5):
        x, y, r = .003 * sin(2.4 * k), .003 * cos(2.4 * k), .062 - .0012 * k
        lathe(p, DOUGH, [(z, r * .95), (z + .0035, r), (z + .0085, r), (z + .0115, r * .94)], centre=(x, y), n=13, phase=k * .3)
        paint(p, DOUGH, [(CRUST, lib.circle(14, r * .87, x, y))], view=UP, where=lambda c, top=z + .0110: c.z > top)
        z += .0112
    pool = [(.050 * (1 + .10 * sin(3 * a)) * cos(a), .050 * (1 + .10 * sin(3 * a)) * sin(a)) for a in (2 * pi * k / 12 for k in range(12))]
    prism(p, SAUCE, pool, z - .0006, z + .0018)
    for a, drop in ((.5, .034), (1.8, .022), (2.7, .040), (4.0, .028), (5.2, .038)):
        out = Vector((cos(a), sin(a), 0))
        foot = z - drop
        sweep(p, SAUCE, [out * .046 + Vector((0, 0, z + .0002)), out * .0585 + Vector((0, 0, z - .0005)), out * .0640 + Vector((0, 0, z - .009)), out * .0650 + Vector((0, 0, foot))], [.0040, .0046, .0044, .0052], n=6)
    block(p, YELLOW, (-.014, -.012, z + .0010), (.012, .014, z + .0120), cut=.003)
    for k in range(6):
        a = 1.05 * k + .3
        hol.ball(p, NAVY if k % 3 else RED, (.082 * cos(a), .082 * sin(a), low + .0105), .0085 if k % 3 else .0100, n=7)
    fork(p, .122)
    return p


@piece("Macarons")
def macarons():
    """A long open box with seven macarons standing in a row, each in its own colour."""
    p = Prop("FD_Macarons_01")
    prism(p, SKY, box(-.100, -.030, .100, .030), 0, .003)
    lib.frame(p, SKY, box(-.100, -.030, .100, .030), box(-.097, -.027, .097, .027), .002, .030)
    prism(p, RICE, box(-.0975, -.0275, .0975, .0275), .0025, .0045)
    for k, (colour, cream) in enumerate(((PINK, RED), (VIOLET, CREAM), (YELLOW, RICE), ("tile_green", LEAF), (ORANGE, CREAM), (BROWN, DOUGH), (RED, "fabric_pink"))):
        x = -.081 + .027 * k
        for way in (1, -1):
            lathe(p, colour, sorted([(x + way * .0035, .0205), (x + way * .0055, .0210), (x + way * .0095, .0185), (x + way * .0120, .0110)]), centre=(0, .0250), axis="x", n=11)
        lathe(p, cream, [(x - .0040, .0190), (x + .0040, .0190)], centre=(0, .0250), axis="x", n=11)
    return p


@piece("Baklava")
def baklava():
    """Seven diamonds of layered pastry with green nuts on top, on a blue plate."""
    p = Prop("FD_Baklava_01")
    low = dish(p, NAVY, (0, 0, 0), .110, .016, n=18, foot=.78) - .0005
    half = [(-.030, 0), (0, -.017), (.030, 0), (0, .017)]
    places = [(-.032, .030), (.032, .030), (0, -.006), (-.060, -.008), (.060, -.008), (0, -.046), (0, .010)]
    for k, (x, y) in enumerate(places):
        lift = low if k < 6 else low + .0215
        for q, colour in enumerate((CRUST, DOUGH, GREEN, DOUGH, CRUST)):
            grow = .97 if q % 2 else 1
            prism(p, colour, put([(u * grow, v * grow) for u, v in half], (x, y), .0 if k < 6 else .5), lift + .0043 * q, lift + .0043 * (q + 1))
        mound(p, LETTUCE, (x, y, lift + .0213), (.0075, .0060), .0038, n=6, seed=k)
    return p


@piece("Sundae")
def sundae():
    """Three scoops in a glass on a foot, with sauce, a wafer, a cherry and a long spoon."""
    p = Prop("FD_Sundae_01")
    lathe(p, GLASS, [(0, .034), (.004, .034), (.010, .008), (.026, .006), (.036, .022), (.074, .046), (.074, .0435), (.040, .020), (.036, .004)], n=14)
    lathe(p, PINK, [(.0375, .012), (.042, .0200), (.066, .0375)], n=14)
    for (x, y), colour in (((-.019, -.010), PINK), ((.020, -.008), RICE), ((0, .019), BROWN)):
        hol.ball(p, colour, (x, y, .078), .0235, n=9)
    hol.ball(p, CREAM, (0, 0, .104), .0200, n=9)
    drip = [[(r * cos(2 * pi * k / 10), r * sin(2 * pi * k / 10), z - (fall if k % 2 else 0)) for k in range(10)] for r, z, fall in ((.0206, .1060, .0080), (.0190, .1170, .0020), (.0060, .1270, 0))]
    skin(p, SAUCE, drip)
    hol.ball(p, RED, (0, 0, .1325), .0088, n=8)
    sweep(p, LEAF, [(0, 0, .140), (.003, .002, .150), (.010, .004, .158)], .0012, n=4)
    prism(p, CRUST, [(.016, .085), (.030, .080), (.054, .142), (.030, .142)], .008, .011, plane="y")
    sweep(p, STEEL, [(-.030, .012, .060), (-.066, .026, .150)], [.0022, .0026], n=6)
    return p


@piece("Matcha")
def matcha():
    """A bowl of frothy green tea, a bamboo whisk standing beside it and a sweet on a small plate."""
    p = Prop("FD_Matcha_01")
    lathe(p, CLAY, [(0, .030), (.006, .031), (.010, .042), (.034, .060), (.066, .062), (.067, .058), (.038, .055), (.016, .038)], centre=(-.035, 0), n=16)
    lathe(p, LETTUCE, [(.020, .041), (.046, .0562), (.0480, .0500)], centre=(-.035, 0), n=16)
    at = (.062, .034)                                     # the whisk stands on its handle, its tines up
    lathe(p, OAK, [(0, .0105), (.046, .0105)], centre=at, n=10)
    lathe(p, BROWN, [(.043, .0112), (.048, .0112)], centre=at, n=10)
    for k in range(14):
        a = 2 * pi * k / 14
        sweep(p, DOUGH, [(at[0] + r * cos(a), at[1] + r * sin(a), z) for r, z in ((.0090, .045), (.0200, .070), (.0190, .084), (.0120, .0920))], .0016, n=3)
    lathe(p, DOUGH, [(.045, .0078), (.088, .0125), (.092, .0100)], centre=at, n=8)
    low = dish(p, NAVY, (.068, -.040, 0), .034, .008, n=14) - .0005
    lathe(p, PINK, [(low, .0150), (low + .006, .0180), (low + .016, .0150), (low + .020, .0070)], centre=(.068, -.040), n=10)
    hol.ball(p, YELLOW, (.068, -.040, low + .0210), .0038, n=6)
    return p


# ===== To carry ===================================================================================================================
@piece("IceCreamCone")
def ice_cream_cone():
    """A waffle cone with two scoops and sprinkles."""
    p = Prop("FD_IceCreamCone_01")
    lathe(p, CRUST, [(0, .0045), (.100, .0270), (.112, .0285), (.112, .0250), (.098, .0200)], n=12)
    for way in (1, -1):
        for k in range(6):
            a = 2 * pi * k / 6
            path = [((.0055 + .0225 * t) * cos(a + way * 1.5 * t), (.0055 + .0225 * t) * sin(a + way * 1.5 * t), .004 + .096 * t) for t in (0, .33, .66, 1)]
            sweep(p, TEDDY, path, .0013, n=3)
    for z, r, colour in ((.126, .0305, PINK), (.166, .0265, RICE)):
        hol.ball(p, colour, (0, 0, z), r, n=11)
        lathe(p, colour, [(z - .018, r * .95), (z - .011, r * 1.10), (z - .004, r * .96)], n=11, phase=.2)
    rng = random.Random(11)
    for k in range(14):
        a, t = 2.4 * k, .35 + .55 * (k / 14)
        out = Vector((cos(a) * sin(t * 1.5), sin(a) * sin(t * 1.5), cos(t * 1.5)))
        at = Vector((0, 0, .166)) + out * .0252
        way = out.cross(Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)))).normalized() * .0034
        rod(p, (RED, YELLOW, SKY, GREEN)[k % 4], at - way, at + way, .0012, n=4)
    return p


@piece("Mate")
def mate():
    """Mate in a round gourd with a steel rim, a ring to stand on and a bent metal straw."""
    p = Prop("FD_MateGourd_01")
    lathe(p, STEEL, [(0, .0260), (.008, .0240), (.012, .0270)], n=14)
    lathe(p, SAUCE, [(.0100, .0240), (.018, .0360), (.040, .0430), (.066, .0390), (.088, .0300)], n=14)
    lathe(p, STEEL, [(.080, .0338), (.100, .0312), (.100, .0275), (.088, .0270)], n=14)
    mound(p, LEAF, (0, 0, .0870), (.0272, .0272), .0140, n=12, seed=2, rough=.02)
    lathe(p, CREAM, [(.0480, .0431), (.0540, .0427)], n=14)
    sweep(p, STEEL, [(-.006, 0, .090), (.016, .004, .140), (.024, .005, .156), (.038, .008, .170)], [.0030, .0030, .0032, .0036], n=6)
    return p


@piece("HotCocoa")
def hot_cocoa():
    """A wide mug of cocoa with marshmallows, a striped stick of candy and a snowflake on its side."""
    p = Prop("FD_HotCocoa_01")
    lathe(p, TEAL, [(0, .036), (.004, .040), (.086, .042), (.088, .0395), (.008, .037), (.007, .030)], n=18)
    sweep(p, TEAL, [(.0395, 0, .070), (.060, 0, .070), (.070, 0, .046), (.060, 0, .022), (.0390, 0, .022)], .0055, n=6)
    lathe(p, BROWN, [(.070, .0385), (.0780, .0385)], n=18)
    for x, y, turn in ((-.014, -.012, .3), (.012, -.014, 1.1), (-.004, .014, 2.0), (-.022, .010, .8), (.006, .000, 1.6)):
        prism(p, RICE, put(lib.chamfered(0, 0, .0085, .0085, .0025), (x, y), turn), .0755, .0885 if x > 0 else .0865, bevel=.002)
    stick = [(.020, .018, .030), (.030, .028, .120)]
    sweep(p, RED, stick, .0042, n=8)
    a, b = Vector(stick[0]), Vector(stick[1])
    for k in range(4):
        t = .62 + .10 * k
        sweep(p, RICE, [a.lerp(b, t), a.lerp(b, t + .045)], .0045, n=8)
    flake = []
    for k in range(3):
        c, s = cos(pi * k / 3), sin(pi * k / 3)
        flake.append([(-.016 * c - .0014 * s, .044 - .016 * s + .0014 * c), (-.016 * c + .0014 * s, .044 - .016 * s - .0014 * c), (.016 * c + .0014 * s, .044 + .016 * s - .0014 * c), (.016 * c - .0014 * s, .044 + .016 * s + .0014 * c)])
    paint(p, TEAL, [(RICE, f) for f in flake], view=(0, -1, 0), where=lambda c: c.y < -.030 and c.z > .006)
    return p


@piece("Burrito")
def burrito():
    """Half a burrito standing in its foil, the filling showing at the top."""
    p = Prop("FD_Burrito_01")
    n = 12
    rings = []
    for r, z, jag in ((.021, 0, 0), (.027, .010, .0006), (.0285, .060, .0010), (.0290, .078, .0060), (.0270, .076, .0060)):
        rings.append([(r * cos(2 * pi * k / n), r * sin(2 * pi * k / n), z + (jag if k % 2 else -jag)) for k in range(n)])
    skin(p, STEEL, rings)
    lathe(p, DOUGH, [(.070, .0262), (.104, .0265), (.110, .0250), (.110, .0225), (.1065, .0215)], n=12)
    paint(p, DOUGH, [(CRUST, lib.circle(6, .0050, x, z)) for x, z in ((-.008, .094), (.009, .088))], view=(0, -1, 0), where=lambda c: c.y < -.018)
    mound(p, BROWN, (0, 0, .1060), (.0220, .0220), .0075, n=10, seed=4, rough=.02)
    for k, colour in enumerate((RICE, GREEN, RED, RICE, YELLOW, LETTUCE, RICE, RED)):
        a = 2.4 * k
        r = .004 + .0017 * k
        block_at(p, colour, (r * cos(a), r * sin(a), .1120 - .10 * r), .0037)
    return p


if __name__ == "__main__":
    import common
    common.palette_image()
    lib.run(PIECES, "Decor")
