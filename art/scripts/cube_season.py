"""Decorations for the days of a year, sized for a cubicle: tinsel, a stocking, paper snowflakes, a tabletop tree, a menorah, a red lantern,
garlands of leaves, shamrocks and daisies, a birthday banner and balloons.

Run:  python art/scripts/cube_season.py
Front is -Y. What hangs along a wall has its origin in the middle of the line between its hooks (1.4 m over all), on the wall; the stocking and
the lantern at the top of their loop; what stands, on the surface under its middle. Parts tables: docs/assets/briefs/workspace-decor.md.
"""

from math import cos, pi, radians, sin
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import cube_lib as cube
from cube_lib import Prop
import fresh_lib as lib
import holiday_lib as hol
from decor_shapes import paint
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

PIECES, piece = lib.registry()

GOLD, RED, WHITE, CREAM, STEEL, TWINE, BRASS = "gold", "cloth_red", "paint_white", "cream", "metal_galv", "linen", "gold"
HALF, OUT = cube.SPAN / 2 - 0.012, -0.022


def _hooks(p, places, colour, thick):
    for x in places:
        cube.hook(p, STEEL, x, reach=-OUT)
        lib.sweep(p, colour, [(x - 0.007, OUT, 0), (x + 0.007, OUT, 0)], thick * 2.2, n=6)


def _twine(p, sag=0.09, thick=0.0025, steps=8, colour=TWINE):
    points = cube.hung((-HALF, OUT, 0), (HALF, OUT, 0), sag, steps)
    lib.sweep(p, colour, points, thick, n=3)
    _hooks(p, (-HALF, HALF), colour, thick)
    return points


def _hangs(p, colour, at, outline, a, thick=0.002, fold=0.25):
    """A cut leaf hung at `at`, turned by the angle a and folded down its middle: the outline starts at its tip and goes round its right side."""
    half = len(outline) // 2 + 1
    right, left = outline[:half], outline[half - 1:] + outline[:1]
    if outline[half - 1][0] > 0:                                                # the foot is cut square: the fold ends in the middle of it
        foot = (0.0, outline[half - 1][1])
        right, left = outline[:half] + [foot], [foot] + outline[half:] + outline[:1]

    def place(v):
        return Vector((at.x + v.x * cos(a) - v.z * sin(a), at.y + v.y - 0.002, at.z + v.x * sin(a) + v.z * cos(a)))
    panels = []
    for side in (right, left):
        side = lib.counter_clockwise(side)
        panels += [[side[i] for i in tri] for tri in tessellate_polygon([[Vector((x, z, 0)) for x, z in side]])]
    hol.sheet(p, colour, panels, thick, lift=lambda x: -abs(x) * fold, place=place)


# ---- winter -------------------------------------------------------------------------------------------------------------------------

@piece("TinselGarland")
def tinsel():
    """Gold tinsel in two swags over three hooks: a core hidden by bristles that stand out all round it."""
    p = Prop("GD_TinselGarland_01")
    path = []
    for a, b in ((-HALF, 0.0), (0.0, HALF)):
        path += cube.hung((a, -0.03, 0), (b, -0.03, 0), 0.13, 30)[:-1]
    path.append(Vector((HALF, -0.03, 0)))
    rings, n = [], 6
    for i, here in enumerate(path):
        before, after = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]
        way = (after - before).normalized()
        side = way.cross(Vector((0, 1, 0))).normalized()
        other = way.cross(side)
        reach = (0.008, 0.008) if i % 2 else (0.030, 0.017)                                      # a frill of points, then the core, and so on
        if i in (0, len(path) - 1):
            reach = (0.006, 0.006)
        ring = []
        for k in range(n):
            a = 2 * pi * k / n + 0.35 * i
            ring.append(here + (side * cos(a) + other * sin(a)) * reach[k % 2])
        rings.append(ring)
    lib.skin(p, GOLD, rings)
    for x in (-HALF, 0.0, HALF):
        lib.lathe(p, STEEL, [(-0.004, 0.012), (0.0, 0.012)], centre=(x, 0.0), axis="y", n=8)
        lib.sweep(p, STEEL, [(x, -0.002, 0), (x, -0.034, 0)], 0.003, n=5)
    return p


@piece("Stocking")
def stocking():
    """A knitted stocking, toe to the right: pale cuff, heel and toe patches, two stripes, a loop to hang it by."""
    p = Prop("GD_Stocking_01")
    top = -0.045
    brim = top - 0.045                                                                   # how deep one looks into it
    outline = [(-0.062, brim), (0.062, brim), (0.060, top - 0.13), (0.066, top - 0.195), (0.10, top - 0.232), (0.145, top - 0.25), (0.166, top - 0.285),
               (0.155, top - 0.325), (0.115, top - 0.342), (0.05, top - 0.335), (-0.01, top - 0.338), (-0.05, top - 0.322), (-0.068, top - 0.282),
               (-0.066, top - 0.22), (-0.062, top - 0.13)]
    ring = lib.counter_clockwise(outline)
    rings = [[Vector((x, y, z)) for x, z in lib.inset(ring, d)] for y, d in ((-0.003, 0.006), (-0.010, 0.0), (-0.026, 0.0), (-0.040, 0.012), (-0.046, 0.030))]
    lib.skin(p, RED, rings)

    def cut(colour, shape, level=1):
        paint(p, None, [(colour, shape)], where=lambda c: c.z < top - 0.02, level=level)

    cut(CREAM, [(-0.10, top - 0.255), (-0.035, top - 0.262), (-0.02, top - 0.31), (-0.03, top - 0.36), (-0.10, top - 0.36)])
    cut(CREAM, [(0.118, top - 0.21), (0.105, top - 0.285), (0.118, top - 0.36), (0.20, top - 0.36), (0.20, top - 0.21)])
    for z in (0.105, 0.155):
        cut("pine", [(-0.08, top - z - 0.011), (0.08, top - z - 0.011), (0.08, top - z + 0.011), (-0.08, top - z + 0.011)])
    outer, inner = lib.chamfered(0, -0.028, 0.073, 0.028, 0.012), lib.chamfered(0, -0.028, 0.063, 0.018, 0.006)
    lib.frame(p, CREAM, outer, inner, top - 0.062, top + 0.012, bevel=0.002)                       # the cuff is open: the foot is hollow as far as one sees
    lib.prism(p, RED, lib.chamfered(0, -0.028, 0.065, 0.02, 0.006), brim - 0.014, brim - 0.002)           # the red inside, wall to wall
    lib.sweep(p, CREAM, [(-0.056, -0.005, top), (-0.06, -0.006, top + 0.03), (-0.052, -0.006, -0.0045), (-0.04, -0.006, -0.0045), (-0.034, -0.006, top + 0.03), (-0.040, -0.005, top)], 0.0045, n=5)
    return p


def _flake(r, half):
    """A six-armed outline of size r about (0, 0). half: one side of an arm from its root to its tip, as (how far out, how far aside)."""
    outline = []
    for arm in range(6):
        a = pi / 2 + pi * arm / 3
        side = half + [(t, -v) for t, v in reversed(half[:-1])]
        outline += [(r * (t * cos(a) + v * sin(a)), r * (t * sin(a) - v * cos(a))) for t, v in side]
        a += pi / 6
        outline.append((r * 0.17 * cos(a), r * 0.17 * sin(a)))
    return outline


TWIGS = [(0.48, 0.055), (0.76, 0.27), (0.66, 0.055), (1.0, 0.0)]                # a pair of twigs on each arm
SPEAR = [(0.66, 0.20), (1.0, 0.0)]                                # a spear head on each arm


@piece("Snowflakes")
def snowflakes():
    """Five cut paper snowflakes of two patterns at different heights on threads from one line."""
    p = Prop("GD_Snowflakes_01")
    line = _twine(p, 0.02, 0.002, 4, WHITE)
    for k, (drop, r, half) in enumerate(((0.17, 0.085, TWIGS), (0.34, 0.07, SPEAR), (0.20, 0.10, TWIGS), (0.42, 0.075, SPEAR), (0.15, 0.08, TWIGS))):
        at = cube.along(line, (k + 0.5) / 5)
        low = at.z - drop
        lib.sweep(p, WHITE, [at, (at.x, at.y, low + r * 0.95)], 0.0012, n=3)
        _plate(p, WHITE, [(at.x + x, low + z) for x, z in _flake(r, half)], at.y - 0.0012, at.y + 0.0012)
    return p


def _plate(p, colour, outline, front, back):
    """A thin upright plate of any outline, cut into triangles so that every viewer fills it alike."""
    outline = lib.counter_clockwise(outline)
    for tri in tessellate_polygon([[Vector((x, z, 0)) for x, z in outline]]):
        for y, facing in ((front, (0, -1, 0)), (back, (0, 1, 0))):
            p.poly(colour, [Vector((outline[i][0], y, outline[i][1])) for i in tri], facing=facing)
    for a, b in zip(outline, outline[1:] + outline[:1]):
        hol.facet(p, colour, [(b[0], front, b[1]), (a[0], front, a[1]), (a[0], back, a[1]), (b[0], back, b[1])])


def _baubles(p, tips, number):
    """A ball under each of these branch tips, red and gold by turns."""
    for k, tip in enumerate(tips):
        hol.ball(p, (RED, GOLD)[(k + number // 2) % 2], tip * 0.95 + Vector((0, 0, tip.z * 0.05 - 0.0105)), 0.0105, n=6)


@piece("TabletopTree")
def tabletop_tree():
    """A 43 cm tree in a wrapped pot: five ragged tiers, baubles, a star."""
    p = Prop("GD_ChristmasTree_03")
    lib.lathe(p, "fabric_mustard", [(0.0, 0.048), (0.012, 0.054), (0.07, 0.062), (0.082, 0.068), (0.085, 0.056)], n=10)
    lib.lathe(p, RED, [(0.044, 0.0605), (0.058, 0.0625), (0.058, 0.055), (0.044, 0.053)], n=10, wrap=True)
    lib.lathe(p, "bark", [(0.08, 0.012), (0.34, 0.006)], n=6)
    n = 14
    for number, (z, r, high) in enumerate(((0.105, 0.135, 0.105), (0.165, 0.115, 0.1), (0.222, 0.092, 0.092), (0.275, 0.069, 0.082), (0.325, 0.045, 0.072))):
        turn = pi / n * number * 1.5
        ways = [(cos(2 * pi * k / n + turn), sin(2 * pi * k / n + turn)) for k in range(n)]
        rim = [Vector((r * x, r * y, z - 0.012)) if k % 2 == 0 else Vector((r * 0.76 * x, r * 0.76 * y, z + 0.008)) for k, (x, y) in enumerate(ways)]
        under = [Vector((v.x * 0.55, v.y * 0.55, z + 0.016)) for v in rim]
        peak = [Vector((0.006 * x, 0.006 * y, z + high)) for x, y in ways]
        lib.skin(p, "pine" if number % 2 else "plant_green", [under, rim, peak])
        if number < 4:
            _baubles(p, rim[(number % 2) * 4::8], number)
    cube.fat_star(p, GOLD, (0, 0, 0.415), 0.03, 0.013, 0.009)
    return p


@piece("Menorah")
def menorah():
    """A Hanukkah menorah: four arms curved one inside the other to eight cups at one height, the ninth in the middle higher, all lit."""
    p = Prop("GD_Menorah_01")
    lib.lathe(p, BRASS, [(0.0, 0.058), (0.008, 0.058), (0.016, 0.042), (0.026, 0.016), (0.05, 0.009), (0.058, 0.015), (0.066, 0.009), (0.205, 0.0065)], n=10)
    level, pitch = 0.18, 0.031
    for k in range(1, 5):
        r = pitch * k
        arm = [(r * cos(pi + pi * q / 8), 0.0, level - 0.006 + r * 0.92 * sin(pi + pi * q / 8)) for q in range(9)]
        lib.sweep(p, BRASS, arm, 0.006, n=4)
    lights = []
    for k in range(-4, 5):
        x, z = pitch * k, level if k else level + 0.03
        lib.lathe(p, BRASS, [(z - 0.008, 0.0065), (z + 0.012, 0.0122)], centre=(x, 0), n=6)
        candle = z + 0.012 + 0.052
        lib.lathe(p, "label_blue" if k % 2 else WHITE, [(z + 0.006, 0.006), (candle, 0.006)], centre=(x, 0), n=5)
        lights.append((x, candle - 0.001))
    with p.part("Flames", pivot=(0, 0, 0), kind="lamp", limit=0):
        for x, z in lights:
            lib.lathe(p, "glow_amber", [(z, 0.002), (z + 0.009, 0.0052), (z + 0.026, 0.0004)], centre=(x, 0), n=5)
    p.emit("light", "Flames", pos=(0, 0, lights[4][1] + 0.01), colour="warm", range=1.2, intensity=0.05, flicker=True, when="on", shape="point", part="Flames", shine=hol.SHINE)
    return p


# ---- spring and autumn --------------------------------------------------------------------------------------------------------------

@piece("RedLantern")
def red_lantern():
    """A New Year lantern: a fat ribbed red body between gold caps, a knot and a long tassel."""
    p = Prop("GD_PaperLantern_01")
    n, middle = 16, -0.185
    rows = ((-0.085, 0.055), (-0.072, 0.095), (-0.04, 0.128), (0.0, 0.14), (0.04, 0.128), (0.072, 0.095), (0.085, 0.055))
    rings = [[Vector((r * k * cos(2 * pi * j / n), r * k * sin(2 * pi * j / n), middle + z)) for j, k in ((j, 1.0 if j % 2 else 0.93) for j in range(n))] for z, r in rows]
    lib.skin(p, "label_red", rings)
    for s in (-1, 1):
        ends = [(middle + s * 0.080, 0.060), (middle + s * 0.100, 0.060), (middle + s * 0.108, 0.048)]
        lib.lathe(p, GOLD, ends if s > 0 else ends[::-1], n=12)
    lib.sweep(p, GOLD, [(-0.045, 0, middle + 0.104), (-0.03, 0, -0.038), (0.03, 0, -0.038), (0.045, 0, middle + 0.104)], 0.0035, n=4)
    lib.sweep(p, RED, [(0, 0, -0.040), (0, 0, -0.018)], 0.003, n=4)
    loop = [(0.011 * cos(2 * pi * k / 8), 0.0, -0.0115 + 0.011 * sin(2 * pi * k / 8)) for k in range(8)]
    lib.sweep(p, RED, loop, 0.0025, n=4, closed=True)
    low = middle - 0.106
    lib.sweep(p, RED, [(0, 0, low), (0, 0, low - 0.045)], 0.003, n=4)
    hol.ball(p, GOLD, (0, 0, low - 0.045), 0.013, n=8)
    lib.lathe(p, RED, [(low - 0.185, 0.024), (low - 0.12, 0.018), (low - 0.07, 0.014), (low - 0.055, 0.008)], n=10, phase=0.1)
    lib.lathe(p, GOLD, [(low - 0.076, 0.0165), (low - 0.066, 0.0165)], n=10, phase=0.1)
    return p


MAPLE = [(0.0, 0.066), (0.012, 0.040), (0.030, 0.050), (0.026, 0.022), (0.060, 0.022), (0.044, 0.002), (0.052, -0.014), (0.006, -0.026)]
OAK = [(0.0, 0.066), (0.020, 0.054), (0.016, 0.036), (0.032, 0.028), (0.022, 0.008), (0.031, -0.008), (0.005, -0.034)]


@piece("LeafGarland")
def leaf_garland():
    """Eleven paper leaves of two cuts on a twine: maple and oak, in autumn colours, each folded down its middle and hung by its stem."""
    p = Prop("GD_LeafGarland_01")
    line = _twine(p)
    colours = ("basket_orange", "fabric_mustard", "label_red", "leather_brown", "paint_yellow")
    for k in range(11):
        at = cube.along(line, (k + 0.5) / 11)
        half = OAK if k % 2 else MAPLE
        a = radians(180 + (-16, 10, 18, -12)[k % 4])
        up = Vector((-sin(a), 0, cos(a)))                                       # from the leaf's middle to its tip
        foot = half[-1][1]
        centre = at + up * (0.008 - foot)
        outline = half + [(-x, z) for x, z in reversed(half[1:])]
        _hangs(p, colours[k * 2 % 5], centre, outline, a)
        lib.sweep(p, "leather_brown", [at - up * 0.003, centre + up * (foot + 0.010)], 0.0018, n=3)
    return p


@piece("ShamrockGarland")
def shamrock_garland():
    """Nine three-leaved shamrocks on a twine, every other one larger, each cut from one piece of felt."""
    p = Prop("GD_ShamrockGarland_01")
    line = _twine(p)
    leaf = [(0.36, 0.46), (0.33, 0.84), (0.0, 0.72), (-0.33, 0.84), (-0.36, 0.46), (-0.13, 0.08)]
    for k in range(9):
        at = cube.along(line, (k + 0.5) / 9)
        size = 0.058 if k % 2 else 0.072
        low = at.z - size * 0.5
        outline = []
        for turn in (0, 118, -124):
            a = radians(turn)
            outline += [(at.x + size * (x * cos(a) - z * sin(a)), low + size * (x * sin(a) + z * cos(a))) for x, z in leaf]
        tone = "tractor_green" if k % 2 else "plant_green"
        _plate(p, tone, outline, at.y - 0.006, at.y - 0.002)
        lib.sweep(p, tone, [(at.x, at.y - 0.004, low), (at.x + size * 0.1, at.y - 0.004, low - size * 0.5), (at.x - size * 0.04, at.y - 0.004, low - size * 0.95)],
                  0.003, n=4)
    return p


@piece("FlowerGarland")
def flower_garland():
    """Seven felt daisies with yellow middles and a pair of leaves between each two, on a twine."""
    p = Prop("GD_FlowerGarland_01")
    line = _twine(p)
    petals, count = 7, 7
    for k in range(count):
        at = cube.along(line, (k + 0.5) / count)
        r, low = (0.058 if k % 2 else 0.068), at.z - 0.008
        outline = []
        for q in range(petals):
            for off, far in ((-0.5, 0.5), (-0.33, 0.97), (0.33, 0.97)):
                a = 2 * pi * (q + off) / petals + 0.2 * k
                outline.append((at.x + r * far * cos(a), low + r * far * sin(a)))
        _plate(p, (WHITE, "fabric_pink", "lamp_shade")[k % 3], outline, at.y - 0.006, at.y - 0.002)
        lib.lathe(p, "paint_yellow", [(at.y - 0.012, r * 0.18), (at.y - 0.004, r * 0.31)], centre=(at.x, low), axis="y", n=5)
    for k in range(1, count):
        here = cube.along(line, k / count)
        pair = [(0.0, 0.006), (0.026, -0.010), (0.031, -0.044), (0.0, -0.014), (-0.031, -0.044), (-0.026, -0.010)]
        _plate(p, "leaf_dark" if k % 2 else "plant_green", [(here.x + x, here.z + z) for x, z in pair], here.y - 0.005, here.y - 0.001)
    return p


# ---- birthday -----------------------------------------------------------------------------------------------------------------------

@piece("BirthdayBanner")
def birthday_banner():
    """HAPPY over BIRTHDAY, one letter to a card with a swallow-tailed foot, on two cords."""
    p = Prop("GD_BirthdayBanner_01")
    cards = ("label_red", "food_orange", "paint_yellow", "trailer_teal", "truck_blue", "grape_purple", "berry_red", "tractor_green")
    w, h = 0.128, 0.155
    number = 0
    for text, high, half in (("HAPPY", 0.0, HALF - 0.2), ("BIRTHDAY", -0.235, HALF)):
        line = cube.hung((-half, OUT, high), (half, OUT, high), 0.045, 8)
        lib.sweep(p, TWINE, line, 0.0025, n=3)
        for s in (-1, 1):
            cube.hook(p, STEEL, s * half, high, reach=-OUT)
            lib.sweep(p, TWINE, [(s * half - 0.007, OUT, high), (s * half + 0.007, OUT, high)], 0.0055, n=6)
        for k, letter in enumerate(text):
            share = (k + 0.5) / len(text)
            if len(text) == 5:
                share = 0.5 + (k - 2) * 0.162 / (2 * half)
            at = cube.along(line, share)
            front, back, top = at.y - 0.0035, at.y - 0.0015, at.z + 0.006
            shape = [(at.x - w / 2, top), (at.x - w / 2, top - h), (at.x, top - h + 0.028), (at.x + w / 2, top - h), (at.x + w / 2, top)]
            _plate(p, cards[number % 8], shape, front, back)
            art = cube.Picture(p, w, h, front, centre=(at.x, top - 0.062))
            art.word(WHITE, letter, 0, 0, 0.085, 0.85)
            number += 1
    return p


@piece("Balloons")
def balloons():
    """Five balloons on ribbons tied to a foil weight on the floor."""
    p = Prop("GD_Balloons_01")
    lib.lathe(p, GOLD, [(0.0, 0.045), (0.012, 0.05), (0.07, 0.032), (0.082, 0.012)], n=8)
    knot = Vector((0, 0, 0.08))
    n = 10
    spots = ((-0.15, -0.085, 1.16, "label_red"), (0.15, -0.085, 1.20, "truck_blue"), (0.0, 0.175, 1.12, "paint_yellow"), (-0.14, 0.08, 1.46, "trailer_teal"),
             (0.14, 0.08, 1.50, "fabric_pink"))
    for x, y, z, colour in spots:
        r = 0.128
        rows = ((-1.28, 0.10), (-1.12, 0.26), (-0.72, 0.72), (-0.2, 0.97), (0.3, 0.98), (0.72, 0.74), (0.97, 0.3))
        rings = [[Vector((x + r * k * cos(2 * pi * j / n), y + r * k * sin(2 * pi * j / n), z + r * t)) for j in range(n)] for t, k in rows]
        lib.skin(p, colour, rings)
        foot = z - r * 1.28
        lib.lathe(p, colour, [(foot - 0.012, 0.017), (foot + 0.004, 0.008)], centre=(x, y), n=6)
        low = Vector((x, y, foot - 0.008))
        lib.sweep(p, WHITE, [low, low.lerp(knot, 0.5) + Vector((x * 0.25, y * 0.25, 0)), knot], 0.0022, n=3)
    return p


if __name__ == "__main__":
    common.palette_image()
    lib.run(PIECES, hol.FOLDER)
