"""Shapes shared by the worn accessories (worn_hats.py, worn_head.py, worn_body.py; docs/assets/briefs/worn.md). Everything has a thickness: a hat has a
lining, a strap two faces, so nothing is seen through from behind."""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import holiday_lib as hol
import worn_forms as forms
from mathutils import Vector

FOLDER = "Clothing"


def vectors(points):
    return [Vector(q) for q in points]


def ring(scale, z, lift=0.0, n=forms.SIDES):
    """A ring of the head's room (worn_forms.outline)."""
    return vectors(forms.outline(scale, z, n, lift))


def shell(p, rows, paint, lining, top=None, wall=.022):
    """A hat's crown from rings (bottom first) closed by a point over the last, and its lining. paint: a colour or paint(row, column), the cap's row last."""
    colour = paint if callable(paint) else lambda _i, _j: paint
    hol.surface(p, rows, colour)
    last = rows[-1]
    centre = sum(last, Vector()) / len(last)
    peak = Vector(top) if top is not None else centre
    for j, here in enumerate(last):
        hol.facet(p, colour(len(rows) - 1, j), (here, last[(j + 1) % len(last)], peak))
    line_with(p, rows, lining, peak, wall)


def line_with(p, rows, lining, peak, wall=.022):
    """The inside of a crown: each ring drawn in by a share of itself, looking inwards, and its lower edge closed."""
    inner = []
    for row in rows:
        centre = sum(row, Vector()) / len(row)
        inner.append([centre + (q - centre) * (1 - wall) for q in row])
    hol.surface(p, [inner[0], rows[0]], lambda _i, _j: lining)
    hol.surface(p, inner, lambda _i, _j: lining, flip=True)
    hol.fan(p, lining, inner[-1], peak - Vector((0, 0, .004)), flip=True)


def brim(p, inner, outer, over, under, thick=.005):
    """A brim all round between two rings (or rows of rings) of points, with an underside of its own colour."""
    rows = [inner, *outer] if isinstance(outer[0], list) else [inner, outer]
    low = [[q - Vector((0, 0, thick)) for q in row] for row in rows]
    hol.surface(p, rows[::-1], lambda _i, _j: over)
    hol.surface(p, low[::-1], lambda _i, _j: under, flip=True)
    hol.surface(p, [low[-1], rows[-1]], lambda _i, _j: over)
    hol.surface(p, [low[0], rows[0]], lambda _i, _j: under, flip=True)


def plate(p, grid, over, under, thick):
    """A curved sheet from rows of points, each row left to right seen from above with the front row first: a cap's peak, a cape, a wing."""
    low = [[q - Vector(thick) for q in row] for row in grid]
    for near, far, near_low, far_low in zip(grid, grid[1:], low, low[1:]):
        for k in range(len(near) - 1):
            hol.facet(p, over, (near[k], near[k + 1], far[k + 1], far[k]))
            hol.facet(p, under, (far_low[k], far_low[k + 1], near_low[k + 1], near_low[k]))
    edge = [*[(0, k) for k in range(len(grid[0]))], *[(i, len(grid[0]) - 1) for i in range(1, len(grid))],
            *[(len(grid) - 1, k) for k in range(len(grid[0]) - 2, -1, -1)], *[(i, 0) for i in range(len(grid) - 2, 0, -1)]]
    for (i, k), (m, n) in zip(edge, edge[1:] + edge[:1]):
        hol.facet(p, over, (low[i][k], low[m][n], grid[m][n], grid[i][k]))


def ribbon(p, colour, points, ways, width, thick):
    """A flat strap along a path: ways says which way its broad side faces at each point; the path is the side that lies on the body."""
    pts = vectors(points)
    rings = []
    for i, here in enumerate(pts):
        run = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        out = Vector(ways[i])
        side = run.cross(out).normalized() * (width / 2)
        rings.append([here - side, here + side, here + side + out * thick, here - side + out * thick])
    lib.skin(p, colour, rings)


def mirror(points):
    return [(-x, y, z) for x, y, z in points]


def disc(p, colour, centre, radius, depth, n=12, squash=1.0, phase=0.0):
    """A thin round plate standing square to the front: centre is the middle of its back, and it stands out forwards by depth."""
    x, y, z = centre
    points = [(x + u, z + v) for u, v in lib.oval(n, radius, radius * squash, phase=phase)]
    lib.prism(p, colour, points, y - depth, y, plane="y")


def flat(p, colour, outline, back, depth, bevel=0.0):
    """An outline of (x, z) standing square to the front, from y = back forwards by depth."""
    lib.prism(p, colour, outline, back - depth, back, bevel=bevel, plane="y")


def heart(width, steps=12, at=(0.0, 0.0), sink=5.0):
    """A heart's outline (x, z) about its middle."""
    size = width / 32.0
    out = []
    for k in range(2 * steps):
        t = pi * k / steps
        out.append((at[0] + 16 * sin(t) ** 3 * size, at[1] + (13 * cos(t) - 5 * cos(2 * t) - 2 * cos(3 * t) - cos(4 * t) + sink - 3) * size))
    return out


def star(n, outer, inner, at=(0.0, 0.0)):
    points = []
    for k in range(2 * n):
        r = outer if k % 2 == 0 else inner
        points.append((at[0] + r * sin(pi * k / n), at[1] + r * cos(pi * k / n)))
    return points
