"""Shapes and layouts for what a game scatters by the hundred: grass, weeds, wildflowers and ground clutter
(docs/assets/briefs/nature-ground.md).

Every part is one closed solid (a `nature_lib.Shell`): a `blade` is triangular in section, a straight spike of 4 triangles or a bent
blade of 10. A part that grows from the ground goes on below z = 0 to the depth the caller gives. Layouts give the places of clumps
only: an uneven (jittered) grid over a ragged round patch, or along a strip.
"""

from collections import namedtuple
from math import atan2, cos, pi, radians, sin, sqrt
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nature_lib as nat
from mathutils import Vector

GOLDEN = pi * (3 - sqrt(5))
UP = Vector((0, 0, 1))
MAX_LEAN = radians(58)          # a blade leaning further would need a very long root
MAX_ANGLE = radians(150)        # from the vertical: a bent blade never doubles back on itself
LONGEST = 1.7                   # a line's length over its height, at most: an arched blade ends lower rather than running on

# a place in a layout: x, y, and t = 0 in the middle to 1 at the rim (over 1: a straggler)
Spot = namedtuple("Spot", "x y t")


def bearing(angle):
    return Vector((cos(angle), sin(angle), 0.0))


def tilt(parts):
    """(azimuth, lean) of the sum of (azimuth, angle) leans, e.g. outward from a clump plus the wind."""
    total = sum((bearing(az) * angle for az, angle in parts), Vector())
    return atan2(total.y, total.x), min(MAX_LEAN, total.length)


def path_points(foot, azimuth, thetas, shares, height):
    """The points of a bent line from `foot`: segment i makes `thetas[i]` with the vertical and has `shares[i]` of the length.
    Its highest point is at z = `height` (lower where it arches so far that it would be over `LONGEST`); it stays above z = 0."""
    out = bearing(azimuth)
    steps = [(out * sin(min(a, MAX_ANGLE)) + UP * cos(min(a, MAX_ANGLE))) * share for a, share in zip(thetas, shares)]
    rise, top = 0.0, 0.0
    for step in steps:
        rise += step.z
        top = max(top, rise)
    length = (height - foot.z) / max(top, 1 / LONGEST)
    points = [Vector(foot)]
    for step in steps:
        point = points[-1] + step * length
        point.z = max(point.z, 0.006)
        points.append(point)
    return points


class Line:
    """A line through points, read by the share of its length."""

    def __init__(self, points):
        self.points = points
        self.lengths = [0.0]
        for a, b in zip(points, points[1:]):
            self.lengths.append(self.lengths[-1] + (b - a).length)

    def at(self, share):
        want = share * self.lengths[-1]
        last = len(self.points) - 2
        for i, (a, b) in enumerate(zip(self.points, self.points[1:])):
            if want <= self.lengths[i + 1] or i == last:
                return a.lerp(b, (want - self.lengths[i]) / (self.lengths[i + 1] - self.lengths[i]))
        return self.points[-1]


def blade(points, width, depth, colour, keel=0.25, taper=0.18):
    """A blade along `points` (the first on the ground or on what it grows from), triangular in section, `keel` x `width` deep,
    its root carried down to z = -`depth`: two points make a spike of 4 triangles, each further one 6 more. `width` is the width
    where it leaves the ground; the hidden root is as much wider as a straight taper to the tip needs."""
    foot, way = points[0], (points[1] - points[0]).normalized()
    across = way.cross(UP)
    across = across.normalized() if across.length > 1e-6 else Vector((1, 0, 0))
    drop = (depth + foot.z) / way.z
    reach = (points[1] - points[0]).length
    wide = width * (reach + drop) / reach if len(points) == 2 else width * 1.08
    root = foot - way * drop
    shell = nat.Shell()

    def ring(centre, side, along, size):
        out = side.cross(along)
        return [shell.vert(pt) for pt in (centre - side * size / 2, centre + out * size * keel, centre + side * size / 2)]
    rows = [ring(root, across, way, wide)]
    for i in rows[0]:
        shell.verts[i].z = -depth
    for i in range(1, len(points) - 1):
        through = ((points[i + 1] - points[i]).normalized() + (points[i] - points[i - 1]).normalized()).normalized()
        side = (across - through * across.dot(through)).normalized()
        rows.append(ring(points[i], side, through, width * (1 - taper * i)))
    tip = shell.vert(points[-1])
    shell.face(rows[0], colour)
    for low, high in zip(rows, rows[1:]):
        for k in range(3):
            shell.face((low[k], low[(k + 1) % 3], high[(k + 1) % 3], high[k]), colour)
    for k in range(3):
        shell.face((rows[-1][k], rows[-1][(k + 1) % 3], tip), colour)
    return shell


def spindle(base, tip, radius, colour, sides=3, waists=(0.45,)):
    """A pointed body from `base` to `tip`: a seed, a spikelet or an ear. One ring is 2 x `sides` triangles, two are 4 x."""
    way = (tip - base).normalized()
    side = way.cross(UP)
    side = side.normalized() if side.length > 1e-6 else Vector((1, 0, 0))
    over = way.cross(side)
    shell = nat.Shell()
    rows = []
    for k, waist in enumerate(waists):
        r = radius * (1.0 if k == 0 else 0.85)
        middle = base.lerp(tip, waist)
        rows.append([shell.vert(middle + (side * cos(2 * pi * i / sides) + over * sin(2 * pi * i / sides)) * r) for i in range(sides)])
    low, high = shell.vert(base), shell.vert(tip)
    for i in range(sides):
        j = (i + 1) % sides
        shell.face((low, rows[0][j], rows[0][i]), colour)
        shell.face((high, rows[-1][i], rows[-1][j]), colour)
        for a, b in zip(rows, rows[1:]):
            shell.face((a[i], a[j], b[j], b[i]), colour)
    return shell


def needle(base, tip, width, colour):
    """A four-triangle point from a small triangle at `base`: a bristle."""
    way = (tip - base).normalized()
    side = way.cross(UP)
    side = side.normalized() if side.length > 1e-6 else Vector((1, 0, 0))
    over = way.cross(side)
    shell = nat.Shell()
    v = [shell.vert(base + (side * cos(2 * pi * i / 3) + over * sin(2 * pi * i / 3)) * width / 2) for i in range(3)]
    v.append(shell.vert(tip))
    for loop in ((0, 1, 2), (0, 1, 3), (1, 2, 3), (2, 0, 3)):
        shell.face([v[i] for i in loop], colour)
    return shell


def noise(seed, scale):
    """A smooth function of (x, y) between -1 and 1 whose blobs are about `scale` across."""
    rng = Random(seed)
    waves = [(bearing(rng.uniform(0, 2 * pi)) * 2 * pi / (scale * rng.uniform(1.2, 2.4)), rng.uniform(0, 2 * pi)) for _ in range(3)]
    return lambda x, y: sum(sin(k.x * x + k.y * y + phase) for k, phase in waves) / 3


def _hole(spots, radius):
    """The widest gap: twice the furthest any point of the round patch is from its nearest clump."""
    step = radius / 8
    worst = 0.0
    for i in range(-8, 9):
        for j in range(-8, 9):
            x, y = i * step, j * step
            if x * x + y * y <= (radius * 0.85) ** 2:
                worst = max(worst, min((x - s.x) ** 2 + (y - s.y) ** 2 for s in spots))
    return 2 * sqrt(worst)


def _jittered(count, radius, rng):
    """`count` places (or a few less) on a grid jittered by 45 % of its cell inside a ragged round patch."""
    spacing = sqrt(pi * radius * radius / count)
    first, second = rng.uniform(0, 2 * pi), rng.uniform(0, 2 * pi)
    cells = int(radius / spacing) + 2
    shift = (rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5))
    spots = []
    for i in range(-cells, cells + 1):
        for j in range(-cells, cells + 1):
            x = (i + shift[0] + rng.uniform(-0.45, 0.45)) * spacing
            y = (j + shift[1] + rng.uniform(-0.45, 0.45)) * spacing
            angle = atan2(y, x)
            t = sqrt(x * x + y * y) / (radius * (1 + 0.1 * sin(3 * angle + first) + 0.07 * sin(5 * angle + second)))
            if t <= 1.04:
                spots.append(Spot(x, y, min(1.0, t)))
    spots.sort(key=lambda s: s.t)
    return spots[:count]


def patch_spots(count, radius, seed, tries=250):
    """About `count` clump places over the whole of a ragged round patch, unevenly, t = 0 in the middle to 1 at the rim: of `tries`
    jittered grids, the one whose widest gap is narrowest."""
    rng = Random(seed)
    return min((_jittered(count, radius, rng) for _ in range(tries)), key=lambda spots: _hole(spots, radius))


def strip_spots(spacing, length, width, seed):
    """Clump places on a jittered grid along x, `width` deep, the whole length filled so that one strip follows on from the next:
    t is the distance from the middle line, 0 to 1."""
    rng = Random(seed)
    along, deep = max(1, round(length / spacing)), max(1, round(width / spacing))
    spots = []
    for i in range(along):
        for j in range(deep):
            x = -length / 2 + (i + 0.5 + rng.uniform(-0.3, 0.3) + 0.25 * (j % 2)) * length / along
            y = -width / 2 + (j + 0.5 + rng.uniform(-0.3, 0.3)) * width / deep
            spots.append(Spot(x, y, min(1.0, abs(y) * 2 / width)))
    return spots


# ---- leaves, stems and heads of broad-leaved plants ---------------------------------------------------------------------------------

def _side_of(way):
    across = way.cross(UP)
    return across.normalized() if across.length > 1e-6 else Vector((1, 0, 0))


def _midrib_at(line, share):
    """The point and the direction of a midrib at `share` of its length; a share below 0 goes on backwards past its foot."""
    if share < 0:
        way = (line.points[1] - line.points[0]).normalized()
        return line.points[0] + way * share * line.lengths[-1], way
    way = line.at(min(1.0, share + 0.03)) - line.at(max(0.0, share - 0.03))
    return line.at(share), way.normalized()


def _zipped(shell, inner, outer, colour):
    """Triangles between two chains of (share, vertex) that run from the same foot to the same tip."""
    shell.face((inner[0][1], inner[1][1], outer[1][1]), colour)
    i, j = 1, 1
    while i < len(inner) - 2 or j < len(outer) - 2:
        if i < len(inner) - 2 and (j >= len(outer) - 2 or inner[i + 1][0] <= outer[j + 1][0]):
            shell.face((inner[i][1], inner[i + 1][1], outer[j][1]), colour)
            i += 1
        else:
            shell.face((inner[i][1], outer[j + 1][1], outer[j][1]), colour)
            j += 1
    shell.face((inner[i][1], inner[-1][1], outer[j][1]), colour)


def leaf(points, outline, width, colours, mids=(0.5,), fold=0.3, ribs=()):
    """A leaf along the midrib `points` (two or more, the first where it joins): one thin closed solid whose midrib stands up as a fold.
    `outline` is one side of the leaf, (share along the midrib, half width as a share of `width` / 2, lift as a share of `width` / 2)
    from foot to tip, mirrored to the other side; a share may step back (a tooth that points to the foot) or be below 0 (a lobe
    behind the stalk). `mids` are the shares where the midrib has a vertex. `colours` is (left half, right half, underside, ribs).
    `ribs` are (from, to) shares of the way from midrib to edge that take the ribs' colour. 4 a + 2 b triangles for a outline points
    and b midrib points, more with ribs."""
    line = Line([Vector(pt) for pt in points])
    shell = nat.Shell()
    half = width / 2

    def spot(share, out, lift, sign):
        centre, way = _midrib_at(line, share)
        side = _side_of(way)
        up = side.cross(way)
        up = up if up.z >= 0 else -up
        return centre + side * sign * out * half + up * lift

    def raised(share):
        return fold * half * (1 - 0.6 * share)
    foot_vert = shell.vert(points[0])
    tip_vert = shell.vert(points[-1])

    def chain(entries):
        return [(0.0, foot_vert)] + entries + [(1.0, tip_vert)]
    mid = chain([(s, shell.vert(spot(s, 0.0, raised(s), 1))) for s in mids])
    edges = []
    for sign, colour in ((-1, colours[0]), (1, colours[1])):
        edge = chain([(e[0], shell.vert(spot(e[0], e[1], e[2] * half if len(e) > 2 else 0.0, sign))) for e in outline])
        edges.append(edge)
        inner = mid
        for low, high in ribs:
            a, b = [chain([(s, shell.vert(spot(s, f * _outline_width(outline, s), raised(s) * (1 - f), sign))) for s in mids])
                    for f in (low, high)]
            _zipped(shell, inner, a, colour)
            _zipped(shell, a, b, colours[3])
            inner = b
        _zipped(shell, inner, edge, colour)
    left, right = edges
    if min(e[0] for e in outline) < 0:                  # lobes behind the stalk: a fan from the foot leaves the notch open
        for k in range(1, len(left) - 1):
            shell.face((foot_vert, left[k][1], left[k + 1][1]), colours[2])
            shell.face((foot_vert, right[k + 1][1], right[k][1]), colours[2])
        return shell
    shell.face((foot_vert, left[1][1], right[1][1]), colours[2])
    for k in range(1, len(left) - 2):
        shell.face((left[k][1], left[k + 1][1], right[k + 1][1]), colours[2])
        shell.face((left[k][1], right[k + 1][1], right[k][1]), colours[2])
    shell.face((left[-2][1], tip_vert, right[-2][1]), colours[2])
    return shell


def _outline_width(outline, share):
    """The half width of an outline at `share`, from the straight line between its nearest points."""
    points = [(0.0, 0.0)] + sorted((e[0], e[1]) for e in outline if e[0] > 0) + [(1.0, 0.0)]
    for (s0, w0), (s1, w1) in zip(points, points[1:]):
        if share <= s1:
            return w0 + (w1 - w0) * (share - s0) / max(s1 - s0, 1e-6)
    return 0.0


def stalk(points, radius, colour, sides=3, taper=0.6):
    """A stem of `sides` flat faces along `points` (its centre line), `taper` x `radius` at the far end."""
    points = [Vector(pt) for pt in points]
    last = len(points) - 1
    rings = []
    ref = None
    for i, pt in enumerate(points):
        way = (points[min(i + 1, last)] - points[max(i - 1, 0)]).normalized()
        if ref is None:
            ref = _side_of(way)
        ref = (ref - way * ref.dot(way)).normalized()
        over = way.cross(ref)
        r = radius * (1 - (1 - taper) * i / last)
        rings.append([pt + (ref * cos(2 * pi * (k + 0.5) / sides) + over * sin(2 * pi * (k + 0.5) / sides)) * r for k in range(sides)])
    return nat.Shell().loft(rings, colour)


def _frame(axis):
    axis = Vector(axis).normalized()
    side = _side_of(axis)
    return axis, side, axis.cross(side)


def star_head(centre, axis, radius, petals, top, under, high=0.35, deep=0.45, notch=0.55, turn=0.0):
    """A flower facing `axis`: a star of `petals` points, a domed face of colour `top` and a cup of colour `under` below it.
    4 x `petals` triangles. `high` and `deep` are shares of the radius above and below the rim, `notch` the inner radius."""
    axis, side, over = _frame(axis)
    centre = Vector(centre)
    shell = nat.Shell()
    rim = []
    for k in range(2 * petals):
        angle = turn + k * pi / petals
        r = radius * (1.0 if k % 2 == 0 else notch)
        lift = axis * radius * (0.12 if k % 2 == 0 else 0.0)
        rim.append(shell.vert(centre + (side * cos(angle) + over * sin(angle)) * r + lift))
    up, down = shell.vert(centre + axis * radius * high), shell.vert(centre - axis * radius * deep)
    for k in range(2 * petals):
        j = (k + 1) % (2 * petals)
        shell.face((rim[k], rim[j], up), top)
        shell.face((rim[j], rim[k], down), under)
    return shell


def ball(centre, radius, colours, long=1.0, axis=(0, 0, 1)):
    """An eight-sided ball (an octahedron), `long` times as long along `axis`."""
    axis, side, over = _frame(axis)
    centre = Vector(centre)
    shell = nat.Shell()
    ends = [shell.vert(centre + axis * sign * radius * long) for sign in (1, -1)]
    ring = [shell.vert(centre + (side * cos(k * pi / 2) + over * sin(k * pi / 2)) * radius) for k in range(4)]
    for k in range(4):
        for n, end in enumerate(ends):
            shell.face((ring[k], ring[(k + 1) % 4], end), colours[(k + n) % len(colours)])
    return shell


def spiky(centre, radius, spike, colours, tip=None, long=1.0, axis=(0, 0, 1), turn=0.0):
    """A ball with a point raised on each of its 8 faces (a bur, a thistle's cup): 24 triangles. `spike` is how far the points stand
    out, as a multiple of the radius; `tip` colours one side of every point."""
    axis, side, over = _frame(axis)
    centre = Vector(centre)
    ends = [centre + axis * sign * radius * long for sign in (1, -1)]
    ring = [centre + (side * cos(turn + k * pi / 2) + over * sin(turn + k * pi / 2)) * radius for k in range(4)]
    shell = nat.Shell()
    ids = [shell.vert(pt) for pt in ends + ring]
    for k in range(4):
        for n in range(2):
            corners = (ids[2 + k], ids[2 + (k + 1) % 4], ids[n])
            middle = sum((shell.verts[i] for i in corners), Vector()) / 3
            point = shell.vert(centre + (middle - centre) * spike * 1.7)
            for e in range(3):
                colour = tip if tip and e == 0 and (k + n) % 2 == 0 else colours[(k + n) % len(colours)]
                shell.face((corners[e], corners[(e + 1) % 3], point), colour)
    return shell


def trumpet(base, axis, long, radius, colour, throat, sides=5):
    """A flaring flower from `base` along `axis`: a narrow tube, a wide rim and a throat sunk into its mouth. 4 x `sides` triangles."""
    axis, side, over = _frame(axis)
    base = Vector(base)
    shell = nat.Shell()

    def ring(at, r, scallop):
        return [shell.vert(base + axis * long * (at + scallop * (k % 2)) +
                           (side * cos(2 * pi * k / sides) + over * sin(2 * pi * k / sides)) * r) for k in range(sides)]
    neck, rim = ring(0.45, radius * 0.34, 0.0), ring(1.0, radius, 0.0)
    start, inside = shell.vert(base), shell.vert(base + axis * long * 0.66)
    for k in range(sides):
        j = (k + 1) % sides
        shell.face((start, neck[j], neck[k]), colour)
        shell.face((neck[k], neck[j], rim[j], rim[k]), colour)
        shell.face((rim[k], rim[j], inside), throat)
    return shell
