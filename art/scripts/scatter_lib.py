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
import bmesh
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


class ThinShell(nat.Shell):
    """A thin, notched solid. `recalc_face_normals` can turn one of these inside out, so the sign of its volume settles which way
    its faces look."""

    def commit(self, p, top=None, up=nat.TOP_NZ):
        bm = bmesh.new()
        verts = [bm.verts.new(v) for v in self.verts]
        made = [(bm.faces.new([verts[i] for i in loop]), colour) for loop, colour in self.faces]
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        if bm.calc_volume(signed=True) < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        bm.normal_update()
        by_colour = {}
        for face, colour in made:
            if top and face.normal.z > up:
                colour = top
            target = p._bm(colour)
            shared = by_colour.setdefault(colour, {})
            for vert in face.verts:
                if vert not in shared:
                    shared[vert] = target.verts.new(vert.co)
            target.faces.new([shared[vert] for vert in face.verts])
        bm.free()


def leaf(points, outline, width, colours, mids=(0.5,), fold=0.3, ribs=(), lobes=None, keel=True):
    """A leaf along the midrib `points` (two or more, the first where it joins): one thin closed solid whose midrib stands up as a fold
    and swells a little below, so that the upper and lower side never cross however the leaf bends.
    `outline` is one side of the leaf, (share along the midrib, half width as a share of `width` / 2, lift as a share of `width` / 2)
    from foot to tip, mirrored to the other side; a share may step back (a tooth that points to the foot) or be below 0 (a lobe
    behind the stalk). `mids` are the shares where the midrib has a vertex. `colours` is (left half, right half, underside, ribs).
    `ribs` are (from, to) shares of the way from midrib to edge that take the ribs' colour. 4 a + 4 b triangles for a outline points
    and b midrib points, more with ribs.
    With `lobes` (a colour) every other outline point from the first is a lobe's tip: it takes a face of that colour of its own,
    so that pointed lobes can have pale ends.
    `keel=False` leaves the underside flat (4 a + 2 b triangles), for a small straight leaf."""
    line = Line([Vector(pt) for pt in points])
    shell = ThinShell()
    half = width / 2

    def spot(share, out, lift, sign):
        centre, way = _midrib_at(line, share)
        side = _side_of(way)
        up = _upward(side.cross(way))
        return centre + side * sign * out * half + up * lift

    def raised(share):
        return fold * half * (1 - 0.6 * share)
    ends = (shell.vert(points[0]), shell.vert(points[-1]))

    def chain(entries):
        return [(0.0, ends[0])] + entries + [(1.0, ends[1])]

    def midline(height):
        return chain([(s, shell.vert(spot(s, 0.0, raised(s) * height, 1))) for s in mids])
    def striped(inner, lane, sign, paints):
        """The surface from `inner` out across one rib; returns the rib's outer chain."""
        a, b = [chain([(s, shell.vert(spot(s, f * _outline_width(outline, s), raised(s) * (1 - f), sign))) for s in mids])
                for f in lane]
        _zipped(shell, inner, a, paints[0])
        _zipped(shell, a, b, paints[1])
        return b
    mid = midline(1.0)
    middle = sum(mids) / len(mids)
    sag = min([0.0] + [e[2] for e in outline if len(e) > 2]) * half       # under the deepest wave of the edge
    swell = 1.4 if ribs or sag else 0.5
    below = chain([(middle, shell.vert(spot(middle, 0.0, sag - swell * raised(middle), 1)))]) if keel else None
    sides = []
    for sign, colour in ((-1, colours[0]), (1, colours[1])):
        edge = chain([(e[0], shell.vert(spot(e[0], e[1], e[2] * half if len(e) > 2 else 0.0, sign))) for e in outline])
        if below:
            _zipped(shell, below, edge, colours[2])
        inner = mid
        for lane in ribs:
            inner = striped(inner, lane, sign, (colour, colours[3]))
        _zipped(shell, inner, _capped(shell, edge, lobes) if lobes else edge, colour)
        sides.append(edge)
    if not below:
        _underside(shell, sides[0], sides[1], colours[2])
    return shell


def _upward(way):
    """`way`, or its opposite if it points down."""
    return way if way.z >= 0 else -way


def _underside(shell, left, right, colour):
    """Close a leaf flat from below, between its two edges (chains of (share, vertex) from foot to tip)."""
    shell.face((left[0][1], left[1][1], right[1][1]), colour)
    for k in range(1, len(left) - 2):
        shell.face((left[k][1], left[k + 1][1], right[k + 1][1]), colour)
        shell.face((left[k][1], right[k + 1][1], right[k][1]), colour)
    shell.face((left[-2][1], left[-1][1], right[-2][1]), colour)


def _capped(shell, edge, colour):
    """Give every lobe tip of an edge (every other point from the first) its own face; the edge that is left runs past the tips."""
    kept = [edge[0]]
    for k in range(1, len(edge) - 1):
        if k % 2:
            shell.face((edge[k - 1][1], edge[k][1], edge[k + 1][1]), colour)
        else:
            kept.append(edge[k])
    return kept + [edge[-1]]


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
    """A flaring flower from `base` along `axis`: a narrow tube, a wide open mouth and a throat sunk deep into it. 4 x `sides`
    triangles."""
    axis, side, over = _frame(axis)
    base = Vector(base)
    shell = nat.Shell()

    def ring(at, r):
        return [shell.vert(base + axis * long * at + (side * cos(2 * pi * k / sides) + over * sin(2 * pi * k / sides)) * r)
                for k in range(sides)]
    neck, rim = ring(0.55, radius * 0.24), ring(1.0, radius)
    start, inside = shell.vert(base), shell.vert(base + axis * long * 0.62)
    for k in range(sides):
        j = (k + 1) % sides
        shell.face((start, neck[j], neck[k]), colour)
        shell.face((neck[k], neck[j], rim[j], rim[k]), colour)
        shell.face((rim[k], rim[j], inside), throat)
    return shell


def ray_head(centre, axis, radius, rays, top, under, high, low, notch=0.8, turn=0.0):
    """A ring of `rays` short rays with notched ends, domed: a face up to a point `high` x radius above and down to one `low` x
    radius below. 6 x `rays` triangles."""
    axis, side, over = _frame(axis)
    centre = Vector(centre)
    shell = nat.Shell()
    rim = []
    for k in range(rays):
        for offset, far, lift in ((-0.34, 1.0, -0.1), (0.0, notch, 0.05), (0.34, 0.96, -0.1)):
            angle = turn + (k + offset) * 2 * pi / rays
            rim.append(shell.vert(centre + (side * cos(angle) + over * sin(angle)) * radius * far + axis * radius * lift))
    up, down = shell.vert(centre + axis * radius * high), shell.vert(centre - axis * radius * low)
    for k, here in enumerate(rim):
        there = rim[(k + 1) % len(rim)]
        shell.face((here, there, up), top)
        shell.face((there, here, down), under)
    return shell


def puff(centre, radius, colours, gone=None, core=None, sides=8):
    """A low globe of 6 x `sides` triangles in two colours of facet. Towards `gone` (a direction) it is blown away: there it is
    pulled in to half its size and takes the colour `core`."""
    centre = Vector(centre)
    away = Vector(gone).normalized() if gone else None
    shell = nat.Shell()
    bare = []

    def vert(way):
        blown = away is not None and way.dot(away) > 0.25
        bare.append(blown)
        return shell.vert(centre + way * radius * (0.45 if blown else 1.0))
    rows = []
    for n, z in enumerate((-0.68, 0.0, 0.68)):
        flat = sqrt(1 - z * z)
        rows.append([vert(Vector((cos((k + n / 2) * 2 * pi / sides) * flat, sin((k + n / 2) * 2 * pi / sides) * flat, z)))
                     for k in range(sides)])
    bottom, top = vert(-UP), vert(UP)

    def face(corners, n):
        colour = core if sum(bare[i] for i in corners) > 1 else colours[n % len(colours)]
        shell.face(corners, colour)
    for k in range(sides):
        j = (k + 1) % sides
        face((rows[0][j], rows[0][k], bottom), k)
        face((rows[2][k], rows[2][j], top), k + 1)
        for n, (a, b) in enumerate(zip(rows, rows[1:])):
            face((a[k], a[j], b[k]), k + n)
            face((a[j], b[j], b[k]), k + n + 1)
    return shell
