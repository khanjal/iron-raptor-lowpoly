"""Christmas string lights, wreaths, snowmen and wrapped presents (docs/assets/briefs/holiday.md).

Run:  python art/scripts/holiday.py
Front is -Y. The lights hang: their origin is on the hanging line, and the pieces join coupler to coupler. A wreath's origin is the
middle of its flat back. Snowmen and presents stand on z = 0.
"""

from math import cos, pi, sin, sqrt
import sys
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import fresh_lib as lib
import holiday_lib as hol
import leaf_lib
from decor_shapes import paint
from fresh_lib import Prop
from mathutils import Vector

PIECES, piece = lib.registry()

CORD, PLUG, PIN = "pine", "paint_white", "metal_galv"
BULBS = ("glow_red", "glow_amber", "glow_green", "glow_cyan", "glow_violet")
SNOW, COAL, STICK, CARROT, RED, GOLD = "paint_white", "black", "bark", "food_orange", "cloth_red", "gold"
BERRY, TWIG = "berry_red", "dead_wood"


# ---- string lights -------------------------------------------------------------------------------------------------------------------

def _cord(a, b, sag, steps):
    """Points of a cord hung between a and b, `sag` low in the middle."""
    a, b = Vector(a), Vector(b)
    out = []
    for i in range(steps + 1):
        t = i / steps
        out.append(a.lerp(b, t) - Vector((0, 0, sag * 4 * t * (1 - t))))
    return out


def _on_cord(points, t):
    """The point a share t along a cord of equal steps."""
    i = min(int(t * (len(points) - 1)), len(points) - 2)
    return points[i].lerp(points[i + 1], t * (len(points) - 1) - i)


def _bulb(p, at, across, number):
    """A socket clipped round the cord and a bulb hanging from it, leaning a little to one side of the line."""
    lean = Vector(across) * (0.22 if number % 2 else -0.22)
    way = (Vector((0, 0, -1)) + lean).normalized()
    neck = at + way * 0.034
    lib.sweep(p, CORD, [at - way * 0.006, neck], 0.012, n=5)
    with p.part("Bulbs", pivot=(0, 0, 0), kind="lamp", limit=0):
        lib.sweep(p, BULBS[number % len(BULBS)], [neck - way * 0.004, neck + way * 0.022, neck + way * 0.052], [0.010, 0.019, 0.003], n=6)
    return neck + way * 0.022


def _run(p, a, b, sag, count, first=0):
    a, b = Vector(a), Vector(b)
    points = _cord(a, b, sag, 12)
    lib.sweep(p, CORD, points, 0.006, n=4)
    across = (b - a).cross(Vector((0, 0, 1))).normalized()
    return [_bulb(p, _on_cord(points, (k + 0.5) / count), across, first + k) for k in range(count)]


def _coupler(p, at, way, female):
    """A coupler whose outer face is at `at`: the next piece's starts there."""
    way = Vector(way)
    back = Vector(at) - way * 0.05
    lib.sweep(p, CORD, [back, Vector(at)], 0.019 if female else 0.016, n=6)


def _glow(p, bulb, reach):
    """The light sits in one of the bulbs."""
    p.emit("light", "Bulbs", pos=tuple(bulb), colour="warm", range=reach, intensity=0.03, flicker=False, when="on", shape="point",
           part="Bulbs", shine=hol.SHINE)
    p.trait("power", "blackout")


@piece("StringLights")
def string_lights():
    p = Prop("GD_StringLights_01")
    bulbs = _run(p, (-0.96, 0, 0), (0.96, 0, 0), 0.14, 10)
    _coupler(p, (-1.0, 0, 0), (-1, 0, 0), False)
    _coupler(p, (1.0, 0, 0), (1, 0, 0), True)
    _glow(p, bulbs[5], 2.5)
    return p


@piece("StringLightsCorner")
def string_lights_corner():
    p = Prop("GD_StringLights_02")
    bulbs = _run(p, (-0.46, 0, 0), (0, 0, 0), 0.05, 3)
    _run(p, (0, 0, 0), (0, -0.46, 0), 0.05, 3, first=3)
    hol.ball(p, PIN, (0, 0, 0), 0.014, n=6)
    _coupler(p, (-0.5, 0, 0), (-1, 0, 0), False)
    _coupler(p, (0, -0.5, 0), (0, -1, 0), True)
    _glow(p, bulbs[2], 1.8)
    return p


@piece("StringLightsEnd")
def string_lights_end():
    p = Prop("GD_StringLights_03")
    end = 0.96
    bulbs = _run(p, (0.04, 0, 0), (end, 0, 0), 0.1, 5)
    _coupler(p, (0, 0, 0), (-1, 0, 0), False)
    hol.ball(p, PIN, (end, 0, 0), 0.012, n=6)
    lib.sweep(p, CORD, [(end, 0, 0), (end + 0.04, 0, -0.14), (end + 0.03, 0, -0.36)], 0.006, n=4)
    lib.block(p, PLUG, (end + 0.005, -0.018, -0.43), (end + 0.055, 0.018, -0.355), cut=0.008)
    for x in (end + 0.017, end + 0.043):
        lib.block(p, PIN, (x - 0.003, -0.006, -0.458), (x + 0.003, 0.006, -0.428))
    _glow(p, bulbs[2], 2.0)
    return p


# ---- wreaths -------------------------------------------------------------------------------------------------------------------------

def _round(turn, radius, y):
    return Vector((radius * cos(turn), y, radius * sin(turn)))


@piece("Wreath")
def wreath():
    p = Prop("GD_Wreath_01")
    rng = Random(5)
    lib.sweep(p, "pine", [_round(2 * pi * k / 14, 0.165, -0.026) for k in range(14)], 0.03, n=5, closed=True)
    for k in range(26):
        turn = 2 * pi * k / 26
        along = Vector((-sin(turn), 0, cos(turn)))
        for radius, side in ((0.180, 1), (0.150, -1)):
            base = _round(turn + (0.06 if side < 0 else 0), radius, -0.04 - rng.uniform(0, 0.012))
            out = _round(turn, 1.0, 0.0) * side * 0.55 + along + Vector((0, -rng.uniform(0.15, 0.55), 0))
            hol.needles(p, base, out, rng, (0.075, 0.022), count=4, spread=0.55, back=-0.002)
    for spot in (0.35, 1.35, 2.45, 3.6, 5.9):
        for dx, dz in ((0.0, 0.016), (-0.015, -0.008), (0.015, -0.008)):
            at = _round(spot, 0.165, -0.082) + Vector((dx, 0, dz))
            hol.ball(p, BERRY, at, 0.0125, n=5)
            lib.sweep(p, TWIG, [at, at + Vector((-dx, 0.04, -dz))], 0.003, n=3)
    hol.bow(p, RED, (0, -0.092, -0.158), 0.17, thick=0.009)
    lib.sweep(p, RED, [(0, -0.096, -0.158), (0, -0.04, -0.16)], 0.014, n=4)
    return p


def _cone(p, at):
    x, y, z = at
    stations = [(z + h, r, r, x, y) for h, r in ((-0.032, 0.006), (-0.016, 0.019), (-0.008, 0.012), (0.006, 0.018), (0.014, 0.01),
                                                 (0.03, 0.004))]
    lib.tube(p, "wood_dark", "z", stations, n=6)


@piece("WreathTwig")
def wreath_twig():
    p = Prop("GD_Wreath_02")
    rng = Random(11)
    for strand in range(6):
        colour = ("dead_wood", "bark", "wood_dark")[strand % 3]
        points = []
        for k in range(14):
            turn = 2 * pi * k / 14
            radius = 0.172 + 0.028 * sin(3 * turn + strand * 1.9) + rng.uniform(-0.006, 0.006)
            points.append(_round(turn, radius, -0.038 + 0.026 * cos(2 * turn + strand * 1.3)))
        lib.sweep(p, colour, points, 0.0085, n=3, closed=True)
        for k in (strand % 4 + 1, strand % 4 + 8):
            turn = 2 * pi * k / 14
            tip = _round(turn + 0.45, 0.218, -0.05 - rng.uniform(0, 0.02))
            lib.sweep(p, colour, [points[k], tip], [0.006, 0.002], n=3)
    for turn in (3.95, 4.35, 0.75):
        at = _round(turn, 0.17, -0.068)
        _cone(p, tuple(at))
        lib.sweep(p, TWIG, [at, at + Vector((0, 0.035, 0.01))], 0.004, n=3)
    hol.bow(p, GOLD, (0, -0.085, 0.172), 0.16, thick=0.008)
    lib.sweep(p, GOLD, [(0, -0.09, 0.172), (0, -0.04, 0.172)], 0.014, n=4)
    return p


# ---- snowmen -------------------------------------------------------------------------------------------------------------------------

def _lump(p, centre, radius, seed, flat=None, n=11):
    """A slightly uneven snowball; `flat`: no point goes below it, so that the ball sits."""
    rng = Random(seed)
    cx, cy, cz = centre
    levels = (-1.28, -0.9, -0.45, 0.0, 0.45, 0.9, 1.28)
    rings = []
    for lat in levels:
        ring = []
        for k in range(n):
            turn = 2 * pi * k / n + (pi / n if lat > 0 else 0)
            r = radius * rng.uniform(0.955, 1.04)
            z = cz + r * sin(lat)
            z = max(z, flat) if flat is not None else z
            ring.append(Vector((cx + r * cos(lat) * cos(turn), cy + r * cos(lat) * sin(turn), z)))
        rings.append(ring)
    lib.skin(p, SNOW, rings)


def _dot(x, z, r, n=6):
    return [(x + r * cos(2 * pi * k / n), z + r * sin(2 * pi * k / n)) for k in range(n)]


def _face_and_buttons(p, s):
    marks = [(COAL, _dot(side * 0.062 * s, 1.24 * s, 0.022 * s)) for side in (-1, 1)]
    marks += [(COAL, _dot(x * s, z * s, 0.011 * s, n=5)) for x, z in ((-0.07, 1.15), (-0.038, 1.12), (0, 1.11), (0.038, 1.12),
                                                                      (0.07, 1.15))]
    paint(p, SNOW, marks, where=lambda c: c.z > 1.05 * s)
    paint(p, SNOW, [(COAL, _dot(0, z * s, 0.024 * s)) for z in (0.93, 0.83, 0.73)], where=lambda c: 0.66 * s < c.z < 1.02 * s)


def _arms(p, s):
    for side in (-1, 1):
        def at(x, z, y=0.0):
            return Vector((side * x * s, y * s, z * s))

        elbow = at(0.40, 0.94)
        lib.sweep(p, STICK, [at(0.17, 0.87), elbow, at(0.57, 1.10)], [0.022 * s, 0.017 * s, 0.01 * s], n=4)
        for tip in (at(0.66, 1.13), at(0.57, 1.21), at(0.50, 1.04, -0.08)):
            lib.sweep(p, STICK, [at(0.52, 1.055), tip], [0.011 * s, 0.006 * s], n=3)


def _scarf(p, s, colour):
    ring = [Vector((0.138 * cos(2 * pi * k / 12) * s, 0.138 * sin(2 * pi * k / 12) * s, (1.04 - 0.012 * sin(2 * pi * k / 12)) * s))
            for k in range(12)]
    lib.sweep(p, colour, ring, 0.04 * s, n=5, closed=True)
    tail = [Vector((x * s, y * s, z * s)) for x, y, z in ((0.07, -0.14, 1.05), (0.115, -0.21, 0.97), (0.13, -0.245, 0.87),
                                                          (0.14, -0.25, 0.76))]
    lib.sweep(p, colour, tail, [0.03 * s, 0.036 * s, 0.038 * s, 0.04 * s], n=4)
    for dx in (-0.022, 0.0, 0.022):
        end = tail[-1] + Vector((dx * s, 0, 0))
        lib.sweep(p, colour, [end, end + Vector((dx * 0.3 * s, 0, -0.065 * s))], 0.008 * s, n=3)


def _top_hat(p, s):
    def stations(rows):
        return [(z * s, r * s, r * s, 0, 0) for z, r in rows]

    lib.tube(p, COAL, "z", stations(((1.335, 0.175), (1.342, 0.185), (1.362, 0.185), (1.368, 0.175))), n=10)
    lib.tube(p, COAL, "z", stations(((1.362, 0.115), (1.51, 0.122), (1.52, 0.11))), n=10)
    lib.tube(p, RED, "z", stations(((1.367, 0.121), (1.405, 0.123))), n=10)


def _snowman(name, s, scarf, hat):
    p = Prop(name)
    _lump(p, (0, 0, 0.32 * s), 0.36 * s, 1, flat=0.0, n=12)
    _lump(p, (0.01 * s, 0, 0.82 * s), 0.265 * s, 2)
    _lump(p, (0, -0.008 * s, 1.20 * s), 0.19 * s, 3)
    _face_and_buttons(p, s)
    lib.sweep(p, CARROT, [(0, -0.15 * s, 1.195 * s), (0, -0.27 * s, 1.19 * s), (0, -0.38 * s, 1.175 * s)],
              [0.036 * s, 0.024 * s, 0.003 * s], n=6)
    _arms(p, s)
    _scarf(p, s, scarf)
    hat(p, s)
    return p


@piece("Snowman")
def snowman():
    return _snowman("GD_Snowman_01", 1.0, RED, _top_hat)


LEAN = 0.06          # m: how far the small one's head sits to one side


def _small_face(p):
    marks = [(COAL, _dot(LEAN + side * 0.07, 0.78, 0.027)) for side in (-1, 1)]
    marks += [(COAL, _dot(LEAN + x, z, 0.012, n=5)) for x, z in ((-0.06, 0.675), (-0.022, 0.652), (0.022, 0.652), (0.06, 0.675))]
    paint(p, SNOW, marks, where=lambda c: c.z > 0.6)
    paint(p, SNOW, [(COAL, _dot(0.012, z, 0.024)) for z in (0.44, 0.33)], where=lambda c: c.z < 0.54)
    lib.sweep(p, CARROT, [(LEAN, -0.17, 0.725), (LEAN, -0.31, 0.72)], [0.033, 0.003], n=6)


def _small_clothes(p):
    ring = [Vector((0.03 + 0.158 * cos(2 * pi * k / 12), 0.158 * sin(2 * pi * k / 12), 0.555 + 0.026 * cos(2 * pi * k / 12)))
            for k in range(12)]
    lib.sweep(p, "fabric_green", ring, 0.038, n=5, closed=True)
    tail = [(-0.07, -0.15, 0.545), (-0.14, -0.245, 0.47), (-0.17, -0.285, 0.36)]
    lib.sweep(p, "fabric_green", tail, [0.028, 0.034, 0.038], n=4)

    def stations(rows):
        return [(z, r, r, LEAN + dx, 0) for z, r, dx in rows]

    lib.tube(p, "fabric_blue", "z", stations(((0.845, 0.145, 0.004), (0.90, 0.128, 0.012), (0.95, 0.09, 0.022), (0.975, 0.035, 0.03))), n=10)
    lib.tube(p, RED, "z", stations(((0.825, 0.150, 0.0), (0.838, 0.165, 0.002), (0.872, 0.158, 0.006), (0.884, 0.140, 0.008))), n=10)
    hol.ball(p, "paint_white", (LEAN + 0.035, 0, 1.01), 0.048, n=7)


@piece("SnowmanSmall")
def snowman_small():
    """A child's snowman: two balls, the head to one side, arms hanging."""
    p = Prop("GD_Snowman_02")
    _lump(p, (0, 0, 0.28), 0.31, 4, flat=0.0, n=12)
    _lump(p, (LEAN, -0.005, 0.70), 0.20, 5)
    _small_face(p)
    for side in (-1, 1):
        elbow = Vector((side * 0.40, -0.02, 0.33))
        lib.sweep(p, STICK, [(side * 0.24, 0, 0.45), elbow, (side * 0.47, -0.03, 0.19)], [0.018, 0.013, 0.008], n=4)
        for tip in ((side * 0.53, -0.03, 0.16), (side * 0.45, -0.07, 0.12)):
            lib.sweep(p, STICK, [(side * 0.45, -0.027, 0.23), tip], [0.008, 0.004], n=3)
    _small_clothes(p)
    return p


# ---- presents ------------------------------------------------------------------------------------------------------------------------

def _wrapped(p, size, wrapping, ribbon, band):
    """A box whose ribbon is colour in the paper: each side is cut into strips at the ribbon's edges."""
    w, d, h = size
    xs, ys = (-w / 2, -band / 2, band / 2, w / 2), (-d / 2, -band / 2, band / 2, d / 2)
    faces = []
    for i, (x0, x1) in enumerate(zip(xs, xs[1:])):
        for j, (y0, y1) in enumerate(zip(ys, ys[1:])):
            colour = ribbon if 1 in (i, j) else wrapping
            faces.append((colour, [(x0, y0, h), (x1, y0, h), (x1, y1, h), (x0, y1, h)]))
            faces.append((colour, [(x0, y0, 0), (x0, y1, 0), (x1, y1, 0), (x1, y0, 0)]))
        colour = ribbon if i == 1 else wrapping
        faces.append((colour, [(x0, -d / 2, 0), (x1, -d / 2, 0), (x1, -d / 2, h), (x0, -d / 2, h)]))
        faces.append((colour, [(x1, d / 2, 0), (x0, d / 2, 0), (x0, d / 2, h), (x1, d / 2, h)]))
    for j, (y0, y1) in enumerate(zip(ys, ys[1:])):
        colour = ribbon if j == 1 else wrapping
        faces.append((colour, [(w / 2, y0, 0), (w / 2, y1, 0), (w / 2, y1, h), (w / 2, y0, h)]))
        faces.append((colour, [(-w / 2, y1, 0), (-w / 2, y0, 0), (-w / 2, y0, h), (-w / 2, y1, h)]))
    leaf_lib.add(p, faces)
    _ribbon_bow(p, ribbon, h, band)


def _ribbon_bow(p, ribbon, h, band):
    """Two loops and two ends lying on the lid, with a knot."""
    for side in (-1, 1):
        loop = [(side * x * band, 0, h + z * band) for x, z in ((0.15, 0.12), (0.8, 1.05), (1.75, 1.2), (2.2, 0.6), (1.75, 0.1),
                                                               (0.8, 0.08))]
        hol.band(p, ribbon, loop, band * 0.85, 0.006, closed=True)
        tail = [(side * band * 0.2, -band * 0.1, h + 0.002), (side * band * 1.5, -band * 1.6, h + 0.002)]
        _flat_end(p, ribbon, tail, band * 0.6)
    lib.block(p, ribbon, (-band * 0.3, -band * 0.48, h - 0.002), (band * 0.3, band * 0.48, h + band * 0.5), cut=band * 0.14)


def _flat_end(p, colour, ends, width):
    a, b = Vector(ends[0]), Vector(ends[1])
    across = (b - a).cross(Vector((0, 0, 1))).normalized() * (width / 2)
    rings = [[q - across - Vector((0, 0, 0.003)), q + across - Vector((0, 0, 0.003)), q + across + Vector((0, 0, 0.002)),
              q - across + Vector((0, 0, 0.002))] for q in (a, b)]
    lib.skin(p, colour, rings)


@piece("Present")
def present():
    p = Prop("GD_Present_01")
    _wrapped(p, (0.30, 0.30, 0.28), RED, GOLD, 0.055)
    return p


@piece("PresentFlat")
def present_flat():
    p = Prop("GD_Present_02")
    _wrapped(p, (0.42, 0.28, 0.17), "tractor_green", "paint_white", 0.05)
    return p


if __name__ == "__main__":
    common.palette_image()
    lib.run(PIECES, hol.FOLDER)
