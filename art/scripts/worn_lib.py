"""Shapes shared by the worn accessories (worn_hats.py, worn_head.py, worn_body.py; docs/assets/briefs/worn.md). Everything has a thickness: a hat has a
lining, a strap two faces, so nothing is seen through from behind."""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_inlay as inlay
import fresh_lib as lib
import holiday_lib as hol
import worn_forms as forms
from mathutils import Vector

FOLDER = "Clothing"
LIFT = .0008                                 # how far paint lies over the surface it is on


def vectors(points):
    return [Vector(q) for q in points]


def ring(scale, z, lift=0.0, n=forms.SIDES):
    """A ring of the head's room (worn_forms.outline)."""
    return vectors(forms.outline(scale, z, n, lift))


def shell(p, rows, paint, lining, top=None, lined=3):
    """A hat's crown from rings (bottom first) closed by a point over the last, and its lining. paint: a colour or paint(row, column), the cap's row last.
    lined: how many of the rings the lining follows before it closes flat, like a hat's real ceiling (below any pinch or bend of the crown)."""
    colour = paint if callable(paint) else lambda _i, _j: paint
    hol.surface(p, rows, colour)
    last = rows[-1]
    peak = Vector(top) if top is not None else middle(last)
    for j, here in enumerate(last):
        hol.facet(p, colour(len(rows) - 1, j), (here, last[(j + 1) % len(last)], peak))
    line_with(p, rows[:lined], lining)


def middle(row):
    return sum(row, Vector()) / len(row)


def line_with(p, rows, lining, wall=.030):
    """The inside of a crown: each ring drawn in by a share of itself, looking inwards, its lower edge closed and a flat ceiling over it."""
    inner = []
    for row in rows:
        centre = middle(row)
        inner.append([centre + (q - centre) * (1 - wall) for q in row])
    hol.surface(p, [inner[0], rows[0]], lambda _i, _j: lining)
    hol.surface(p, inner, lambda _i, _j: lining, flip=True)
    hol.fan(p, lining, inner[-1], middle(inner[-1]), flip=True)


def brim(p, inner, outer, over, under, thick=.005):
    """A brim all round between two rings (or rows of rings) of points, with an underside of its own colour."""
    rows = [inner, *outer] if isinstance(outer[0], list) else [inner, outer]
    low = [[q - Vector((0, 0, thick)) for q in row] for row in rows]
    hol.surface(p, rows[::-1], lambda _i, _j: over)
    hol.surface(p, low[::-1], lambda _i, _j: under, flip=True)
    hol.surface(p, [low[-1], rows[-1]], lambda _i, _j: over)
    hol.surface(p, [low[0], rows[0]], lambda _i, _j: under, flip=True)


def plate(p, grid, over, under, thick):
    """A curved sheet from rows of points, each row left to right seen from above with the front row first: a cap's peak, a cape. thick: how far its
    underside lies from it, or the underside's own rows."""
    low = thick if isinstance(thick, list) else [[q - Vector(thick) for q in row] for row in grid]
    for near, far, near_low, far_low in zip(grid, grid[1:], low, low[1:]):
        for k in range(len(near) - 1):
            # in triangles, so that both sides bend along the same line and the underside never comes through
            for turned, colour, (a, b), (c, d) in ((False, over, near[k:k + 2], far[k:k + 2]), (True, under, near_low[k:k + 2], far_low[k:k + 2])):
                for corners in ((a, b, d), (a, d, c)):
                    hol.facet(p, colour, corners[::-1] if turned else corners)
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


def front(y):
    """Places (x, z) on a flat face that looks forwards at depth y: for inlay.slab and mark."""
    return lambda x, z: Vector((x, y, z))


def mark(p, colour, outline, place):
    """Paint on a surface: one thin face with no sides. place(x, z) says where the surface is; the paint lies LIFT over it."""
    points = [place(x, z) for x, z in (outline if lib.area(outline) > 0 else outline[::-1])]
    out = (points[1] - points[0]).cross(points[2] - points[1]).normalized() * LIFT
    inlay.face(p, colour, [q + out for q in points])


def stroke(points, width):
    """A pen line along points (x, z), as a four-sided piece for each stretch."""
    edges = []
    for k, here in enumerate(points):
        (x0, z0), (x1, z1) = points[max(k - 1, 0)], points[min(k + 1, len(points) - 1)]
        long = ((x1 - x0) ** 2 + (z1 - z0) ** 2) ** .5
        dx, dz = -(z1 - z0) / long * width / 2, (x1 - x0) / long * width / 2
        edges.append(((here[0] - dx, here[1] - dz), (here[0] + dx, here[1] + dz)))
    return [[a, c, d, b] for (a, b), (c, d) in zip(edges, edges[1:])]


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


def pearl(p, colour, centre, radius, n=5):
    """The smallest thing that reads as a round bead."""
    x, y, z = centre
    lib.lathe(p, colour, [(z - radius, radius * .25), (z, radius), (z + radius, radius * .25)], centre=(x, y), n=n)


def blossom(p, at, out, size, petals, heart):
    """Five cupped petals round a button, looking along `out`."""
    side = Vector((-out.y, out.x, 0))
    up = Vector((0, 0, 1))
    for k in range(5):
        turn = 2 * pi * k / 5 + pi / 2
        way = side * cos(turn) + up * sin(turn)
        across = side * -sin(turn) + up * cos(turn)
        rim = [at + way * size * .15, at + way * size * .8 + across * size * .42 + out * size * .25, at + way * size * 1.1 + out * size * .32,
               at + way * size * .8 - across * size * .42 + out * size * .25]
        two_sided(p, petals, rim)
    pearl(p, heart, at + out * size * .16, size * .32)


def two_sided(p, colour, rim, apart=.0008):
    """A petal or leaf: one face each way, a hair's breadth apart."""
    way = (rim[1] - rim[0]).cross(rim[3] - rim[0]).normalized() * apart
    hol.facet(p, colour, [q + way for q in rim])
    hol.facet(p, colour, [q - way for q in reversed(rim)])


def leaf_pair(p, at, out):
    side = Vector((-out.y, out.x, 0))
    for way in (side * .9 + Vector((0, 0, .6)), side * -.9 + Vector((0, 0, -.4))):
        tip = at + way * .030 + out * .008
        across = way.cross(out).normalized() * .008
        middle = at.lerp(tip, .5) + out * .004
        rim = [at, middle + across, tip, middle - across]
        two_sided(p, "plant_green", rim)


def bordered(p, outline, inner, edge, fill, place, thick=.006):
    """A flat sheet with a panel of a second colour in its surface on both sides: two outlines of (x, z) with the same number of points, and place(x, z, y)."""
    outline, inner = [list(q) for q in (outline, inner)]
    if lib.area(outline) < 0:
        outline.reverse()
        inner.reverse()
    n = len(outline)
    for back in (False, True):
        y = thick / 2 if back else -thick / 2
        out, mid = ([place(x, z, y) for x, z in ring] for ring in (outline, inner))
        faces = [(edge, (out[k], out[(k + 1) % n], mid[(k + 1) % n], mid[k])) for k in range(n)] + [(fill, mid)]
        for colour, corners in faces:
            hol.facet(p, colour, corners[::-1] if back else corners)
    for k in range(n):
        (x0, z0), (x1, z1) = outline[k], outline[(k + 1) % n]
        hol.facet(p, edge, (place(x1, z1, -thick / 2), place(x0, z0, -thick / 2), place(x0, z0, thick / 2), place(x1, z1, thick / 2)))


def sheet(p, colour, outline, place, thick=.005):
    """A flat cut-out in one colour, seen from both sides; outline and place as in bordered()."""
    if lib.area(outline) < 0:
        outline = outline[::-1]
    front, back = ([place(x, z, y) for x, z in outline] for y in (-thick / 2, thick / 2))
    hol.facet(p, colour, front)
    hol.facet(p, colour, back[::-1])
    for k, here in enumerate(front):
        after = (k + 1) % len(front)
        hol.facet(p, colour, (front[after], here, back[k], back[after]))


def shrunk(outline, share):
    """An outline drawn in towards its middle."""
    x = sum(q[0] for q in outline) / len(outline)
    z = sum(q[1] for q in outline) / len(outline)
    return [(x + (a - x) * share, z + (b - z) * share) for a, b in outline]
