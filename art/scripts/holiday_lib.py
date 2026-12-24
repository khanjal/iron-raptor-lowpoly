"""Shapes shared by the holiday models (holiday_sleigh.py, holiday.py, holiday_tree.py; docs/assets/briefs/holiday.md)."""

from math import cos, pi, sin
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import leaf_lib
from mathutils import Vector

FOLDER = "Decor"
SHINE = 1.0                       # a colored bulb lit in the viewer: its own color, not brightened past it
NEEDLES = leaf_lib.Foliage(floor=-10.0, base=-10.0)          # no floor to keep the leaves above: a wreath's origin is at its middle
GREENS = (("pine", "leaf_dark"), ("leaf_dark", "plant_green"), ("pine", "plant_green"))


def ball(p, colour, centre, radius, n=6, squash=1.0):
    """A faceted ball: two rings and two flat caps."""
    levels = ((-1.0, 0.35), (-0.45, 0.9), (0.45, 0.9), (1.0, 0.35))
    stations = [(centre[2] + radius * squash * z, radius * r, radius * r, centre[0], centre[1]) for z, r in levels]
    lib.tube(p, colour, "z", stations, n=n)


def needles(p, base, way, rng, size, count=5, spread=0.75, back=None, colours=None, flat=1.0):
    """A tuft of flat needles fanning from `base` towards `way`. back: no point goes further back than this y (a wreath's flat back); flat below 1 lays the fan down, so that it covers more seen from above."""
    way = Vector(way).normalized()
    first = way.orthogonal().normalized()
    second = way.cross(first)
    tones = colours or GREENS[rng.randrange(len(GREENS))]
    faces = []
    for k in range(count):
        turn = 2 * pi * k / count + rng.uniform(-0.4, 0.4)
        aim = way + (first * cos(turn) + second * sin(turn)) * spread * rng.uniform(0.7, 1.2)
        aim.z = way.z + (aim.z - way.z) * flat
        long = size[0] * rng.uniform(0.75, 1.1)
        face = first * sin(turn) - second * cos(turn) + way * 0.3
        faces += leaf_lib.leaf(tuple(base), tuple(aim), tuple(face), (long, size[1]), tones, NEEDLES)
    if back is not None:
        faces = [(c, [(x, min(y, back), z) for x, y, z in pts]) for c, pts in faces]
    leaf_lib.add(p, faces)
    leaf_lib.double_sided(p)


def band(p, colour, path, width, thick, closed=False):
    """A flat ribbon along a path in the XZ plane, `width` across in Y."""
    pts = [Vector(q) for q in path]
    across = Vector((0, width / 2, 0))
    rings = []
    for i, here in enumerate(pts):
        before = pts[i - 1] if closed or i else here
        after = pts[(i + 1) % len(pts)] if closed or i < len(pts) - 1 else here
        side = (after - before).cross(across).normalized() * (thick / 2)
        rings.append([here - across - side, here + across - side, here + across + side, here - across + side])
    lib.skin(p, colour, rings, cap=not closed, wrap=closed)


def bow(p, colour, centre, width, thick=0.012):
    """A tied bow facing -Y: two loops, a knot and two tails."""
    c = Vector(centre)
    w = width / 2

    def at(x, z, y=0.0):
        return c + Vector((x * w, y * w, z * w))

    for side in (-1, 1):
        loop = [at(0.08 * side, 0.03, -0.05), at(0.55 * side, 0.42, -0.14), at(1.0 * side, 0.26, -0.08), at(0.95 * side, -0.18, -0.08),
                at(0.5 * side, -0.2, -0.12)]
        lib.sweep(p, colour, loop, thick, n=4, closed=True)
        tail = [at(0.06 * side, -0.05, -0.05), at(0.38 * side, -0.62, -0.1), at(0.55 * side, -1.35, -0.06)]
        lib.sweep(p, colour, tail, [thick, thick * 1.5, thick * 1.8], n=4)
    ball(p, colour, at(0, 0, -0.08), w * 0.2)
