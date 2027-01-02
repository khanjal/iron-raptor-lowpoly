"""What service vehicles carry (service_fifties.py, service_today.py, service_neon.py; docs/assets/briefs/service-vehicles.md): beacons, ladders, awnings, serving
hatches and a giant cone, on the vehicles of traffic_kit.py."""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_inlay as inlay
import fresh_lib as lib
from fresh_lib import block, rod
from mathutils import Vector
from traffic_kit import SIDES, STEEL, WHITE, picture, strip

RIGHT = (-1,)                         # the side of the sidewalk


def beacon(p, far, colour, x, y, z, radius=0.11):
    """A round lamp on a roof at height z."""
    lib.lathe(p, colour, [(z - 0.02, radius), (z + radius, radius * 0.95), (z + radius * 1.7, radius * 0.5)], centre=(x, y), n=5 if far else 8)


def light_bar(p, colours, y, z, half=0.60):
    """A bar of lamps across a roof, a color for each half."""
    block(p, "office_dark", (-half * 0.25, y - 0.09, z - 0.03), (half * 0.25, y + 0.09, z + 0.09))
    for s, colour in zip(SIDES, colours):
        x = sorted((s * half * 0.24, s * half))
        block(p, colour, (x[0], y - 0.11, z - 0.03), (x[1], y + 0.11, z + 0.11))


def ladder(p, far, colour, x, ys, zs, steps):
    """A ladder carried upright along a side: two rails and its rungs."""
    for z in zs:
        block(p, colour, (x - 0.025, ys[0], z - 0.03), (x + 0.025, ys[1], z + 0.03))
    count = 3 if far else steps
    for k in range(count):
        y = ys[0] + (ys[1] - ys[0]) * (k + 0.5) / count
        rod(p, colour, (x, y, zs[0]), (x, y, zs[1]), 0.018, n=3 if far else 4)


def awning(p, far, colour, x, ys, z, out=0.62, side=-1):
    """A striped awning over a hatch: it slopes away from the wall at x."""
    count = 3 if far else 7
    step = (ys[1] - ys[0]) / count
    for k in range(count):
        y0, y1 = ys[0] + step * k, ys[0] + step * (k + 1)
        rows = [[(side * (x + d), y, h + e) for y, e in ((y0, 0.0), (y1, 0.0), (y1, 0.035), (y0, 0.035))] for d, h in ((-0.06, z), (out, z - 0.26))]
        lib.skin(p, WHITE if k % 2 else colour, rows)


def counter(p, x, ys, z, colour=STEEL, side=-1):
    """The shelf under a hatch."""
    a, b = sorted((side * (x - 0.05), side * (x + 0.26)))
    block(p, colour, (a, ys[0], z - 0.04), (b, ys[1], z))


def hatch(p, ground, inside, ys, zs, frame=STEEL):
    """An opening in the right wall, as a flat picture: a frame round a dark inside."""
    picture(p, ground, frame, strip(ys[0] - 0.06, ys[1] + 0.06, zs[0] - 0.06, zs[1] + 0.06), RIGHT)
    picture(p, frame, inside, strip(*ys, *zs), RIGHT)


def cone(p, far, at, size, scoop, waffle="crust"):
    """An ice cream cone standing on a roof, `size` m high."""
    x, y, z = at
    n = 6 if far else 10
    lib.lathe(p, waffle, [(z - 0.03, size * 0.07), (z + size * 0.58, size * 0.23)], centre=(x, y), n=n)
    lib.lathe(p, scoop, [(z + size * 0.56, size * 0.27), (z + size * 0.64, size * 0.30), (z + size * 0.80, size * 0.26), (z + size * 0.93, size * 0.14), (z + size, size * 0.03)], centre=(x, y), n=n)


def leaning_drum(p, start, end, profile, n):
    """A turned shape about a leaning axis: profile = (share of the way, radius, color of what follows). One closed surface."""
    a, b = Vector(start), Vector(end)
    along = (b - a).normalized()
    across = Vector((1, 0, 0))
    up = across.cross(along)
    rings = [[a + (b - a) * t + (across * cos(2 * pi * k / n) + up * sin(2 * pi * k / n)) * r for k in range(n)] for t, r, _ in profile]
    hues = [colour for *_, colour in profile]
    inlay.shell(p, [[tuple(q) for q in row[::-1]] for row in rings], lambda band, k: hues[band], (hues[0], hues[-1]))


def shield(y, z, size):
    """The outline of a badge, for `picture`."""
    return [(y - size * 0.8, z + size), (y + size * 0.8, z + size), (y + size * 0.8, z), (y, z - size), (y - size * 0.8, z)]


__all__ = ["RIGHT", "awning", "beacon", "cone", "counter", "hatch", "ladder", "leaning_drum", "light_bar", "shield"]
