"""The shared shapes of the sea animals: closed faceted shells (head to -Y, +X its left, +Z up), each with face colours and the bone weights of its vertices.

A model is a `Sea` object: a list of `Shell`s and the bones and clips sea_rig.py gives it. Tables are in shares of the length L: a point is (x, s, z) with
s running from the nose (0) to the tail (1), so y = (s - 0.5) * L. Markings are colour on whole faces: a station is inserted at every colour edge.
"""

from dataclasses import dataclass, field
from math import acos, atan2, cos, pi, radians, sin

import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

V = Vector
X = V((1.0, 0.0, 0.0))
Y = V((0.0, 1.0, 0.0))
Z = V((0.0, 0.0, 1.0))

BODY = "body"                        # the name of the shell the others are joined to
FIN = "fin"                          # kinds of shell
EYE = "eye"
JAW = "jaw"
TOOTH = "tooth"

# colours (common.PALETTE names) used in more than one module
BLACK, WHITE, IVORY, PORCELAIN, CREAM = "black", "paint_white", "label_white", "porcelain", "cream"
GREY, DARK_GREY, PALE_GREY, METAL = "fabric_grey", "office_dark", "concrete", "metal_dark"
DARK, BROWN, GOLD, YELLOW, ORANGE, RED = "dark_brown", "fabric_brown", "golden", "paint_yellow", "food_orange", "meat_red"
OLIVE, LEAF_DARK = "mould", "leaf_dark"


@dataclass
class Shell:
    """One closed surface: welded verts, faces as index lists, a colour per face and skin(co) -> {bone: weight}."""
    name: str
    verts: list
    faces: list
    colours: list
    kind: str = BODY
    on: str = ""                     # the shell this one is joined to
    skin: object = None
    tags: dict = field(default_factory=dict)


@dataclass
class Sea:
    """A model: its shells, its bones (name, head, parent) and its clips (name, pose, frames, fps)."""
    name: str
    length: float
    shells: list = field(default_factory=list)
    bones: list = field(default_factory=list)
    clips: list = field(default_factory=list)
    centred: bool = False           # put the middle of the box in x and y on the origin (else the builder's own origin stays)

    def pt(self, x, s, z):
        """A point given in shares of the length."""
        return V((x * self.length, (s - 0.5) * self.length, z * self.length))

    def add(self, shell, skin=None):
        if skin is not None:
            shell.skin = skin
        self.shells.append(shell)
        return shell

    def shell(self, name):
        return next(sh for sh in self.shells if sh.name == name)


class _Weld:
    def __init__(self):
        self.verts, self.index = [], {}

    def add(self, p):
        key = tuple(round(c, 5) for c in p)
        if key not in self.index:
            self.index[key] = len(self.verts)
            self.verts.append(V(p))
        return self.index[key]


def make_shell(name, faces, kind=BODY, on="", skin=None):
    """faces: [(colour, [points])] of one closed surface. Coincident points are welded and the normals turned outwards. Raises if it is not closed."""
    weld, idx, colours = _Weld(), [], []
    for colour, pts in faces:
        loop = []
        for p in pts:
            i = weld.add(p)
            if i not in loop:
                loop.append(i)
        if len(loop) >= 3:
            idx.append(loop)
            colours.append(colour)
    sh = Shell(name, weld.verts, idx, colours, kind, on, skin)
    _outward(sh)
    _closed(sh)
    return sh


def _outward(sh):
    bm = bmesh.new()
    verts = [bm.verts.new(v) for v in sh.verts]
    made = [bm.faces.new([verts[i] for i in f]) for f in sh.faces]
    bm.verts.index_update()
    bmesh.ops.recalc_face_normals(bm, faces=made)
    sh.faces = [[v.index for v in f.verts] for f in made]
    bm.free()
    if volume(sh.verts, sh.faces) < 0:
        sh.faces = [f[::-1] for f in sh.faces]


def volume(verts, faces):
    """The signed volume of a closed surface: positive when the normals point out."""
    total = 0.0
    for f in faces:
        a = verts[f[0]]
        for i, j in zip(f[1:], f[2:]):
            total += a.dot(verts[i].cross(verts[j]))
    return total / 6.0


def _closed(sh):
    edges = {}
    for f in sh.faces:
        for a, b in zip(f, f[1:] + f[:1]):
            key = (min(a, b), max(a, b))
            edges[key] = edges.get(key, 0) + 1
    bad = [k for k, c in edges.items() if c != 2]
    if bad:
        where = [tuple(round(c, 3) for c in sh.verts[i]) for i in bad[0]]
        raise ValueError(f"shell {sh.name} is not closed: {len(bad)} edges, first at {where}")


def hit(sh, origin, direction):
    """(point, normal, face index) where a ray first meets the shell, or None."""
    tree = BVHTree.FromPolygons(sh.verts, sh.faces)
    point, normal, index, _ = tree.ray_cast(origin, direction.normalized())
    return None if point is None else (point, normal, index)


def mirrored(sh, name):
    """The same shell on the other side (x -> -x), its winding put right."""
    verts = [V((-v.x, v.y, v.z)) for v in sh.verts]
    return Shell(name, verts, [f[:1] + f[:0:-1] for f in sh.faces], list(sh.colours), sh.kind, sh.on, sh.skin, dict(sh.tags))


def inset(sh, index, scale, colour, shift=None):
    """Split face `index` into a rim (keeping its colour) and an inner polygon in the same plane: a spot, scale or plate with no height."""
    face = sh.faces[index]
    pts = [sh.verts[i] for i in face]
    mid = sum(pts, V()) / len(pts)
    centre = mid + (shift or V())
    first = len(sh.verts)
    sh.verts.extend(centre + (p - mid) * scale for p in pts)
    inner = list(range(first, first + len(face)))
    rim_colour = sh.colours[index]
    for k, (a, b) in enumerate(zip(face, face[1:] + face[:1])):
        sh.faces.append([a, b, inner[(k + 1) % len(face)], inner[k]])
        sh.colours.append(rim_colour)
    sh.faces[index] = inner
    sh.colours[index] = colour


_HEX = ((-.5, -1), (.5, -1), (1, 0), (.5, 1), (-.5, 1), (-1, 0))
_HEX_RIM = (((0, 1), (1, 0)), ((1,), (2, 1)), ((1, 2), (2,)), ((2,), (3, 2)), ((2, 3), (4, 3)), ((3,), (5, 4)), ((3, 0), (5,)), ((0,), (0, 5)))


def patch(sh, index, colour, size, along, uneven=()):
    """Cut a six-sided spot into the four-cornered face `index`, without height. size is its share of the face, `along` the direction its long way runs
    and uneven six factors for its corners (an irregular blotch)."""
    face = sh.faces[index]
    pts = [sh.verts[i] for i in face]
    start = max(range(4), key=lambda k: abs((pts[(k + 1) % 4] - pts[k]).normalized().dot(along)))
    face = face[start:] + face[:start]
    q = [sh.verts[i] for i in face]
    first = len(sh.verts)
    for k, (a, b) in enumerate(_HEX):
        f = uneven[k] if uneven else 1.0
        u, v = 0.5 + a * size * f / 2, 0.5 + b * size * f / 2
        sh.verts.append(q[0].lerp(q[1], u).lerp(q[3].lerp(q[2], u), v))
    rim = sh.colours[index]
    for corners, inner in _HEX_RIM:
        sh.faces.append([face[c] for c in corners] + [first + h for h in inner])
        sh.colours.append(rim)
    sh.faces[index] = list(range(first, first + 6))
    sh.colours[index] = colour


# ----------------------------------------------------------------------------------------------------------------------
# Lofted bodies
# ----------------------------------------------------------------------------------------------------------------------
@dataclass
class Station:
    """A cross-section at s: top and bottom heights, half width, superellipse powers and the height of the widest line, all in shares of L."""
    s: float
    top: float
    bot: float
    w: float
    p: float = 2.0
    axis: float | None = None
    low: float | None = None         # the power of the lower half, when it differs

    def __post_init__(self):
        if self.axis is None:
            self.axis = (self.top + self.bot) / 2
        if self.low is None:
            self.low = self.p


def stations(table, p):
    """Stations from rows of (s, top, bot, halfwidth)."""
    return [Station(*row, p=p) for row in table]


def _catmull(a, b, c, d, t):
    return 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)


def at(table, s):
    """The station at s, by Catmull-Rom through the table."""
    i = max(0, min(len(table) - 2, sum(1 for st in table if st.s <= s) - 1))
    a, b, c, d = (table[max(0, min(len(table) - 1, i + k))] for k in (-1, 0, 1, 2))
    t = (s - b.s) / (c.s - b.s)
    top, bot, w = (_catmull(getattr(a, n), getattr(b, n), getattr(c, n), getattr(d, n), t) for n in ("top", "bot", "w"))
    return Station(s, top, bot, max(w, 0.001), p=b.p + (c.p - b.p) * t)


def refine(table, ys):
    """The table with a station added at every s in ys (those already there are kept)."""
    extra = [at(table, s) for s in ys if all(abs(s - st.s) > 0.002 for st in table)]
    return sorted(table + extra, key=lambda st: st.s)


def _super(c, p):
    return abs(c) ** (2.0 / p) * (1 if c >= 0 else -1)


def ring(sea, st, n, lean=None, warp=None):
    """A superellipse section with vertices at half steps, so there is one flat face on top and one underneath. lean(s, z) shifts a vertex along the body.
    warp(s, j) turns vertex j round the section, in radians."""
    pts = []
    for j in range(n):
        t = 2 * pi * (j + 0.5) / n + (warp(st.s, j) if warp else 0.0)
        c, up = cos(t), cos(t) > 0
        power = st.p if up else st.low
        z = st.axis + ((st.top - st.axis) if up else (st.axis - st.bot)) * _super(c, power)
        s = st.s + (lean(st.s, z) if lean else 0.0)
        pts.append(sea.pt(st.w * _super(sin(t), power), s, z))
    return pts


def level_warp(n, levels, p=2.0):
    """A warp for body() that puts the vertices of each side at chosen heights, so that a colour edge follows a smooth line. levels(s) -> n / 2 heights
    falling from near 1 (the top) to near -1 (the bottom), 0 the axis."""
    def warp(s, j):
        left = j < n // 2
        k = j if left else n - 1 - j
        h = levels(s)[k]
        turn = acos(_super(h, 4.0 / p)) - 2 * pi * (k + 0.5) / n
        return turn if left else -turn

    return warp


def _handed(quad):
    """On the right side the quad starts one corner on, so a twisted face is split along the mirror image of its twin's diagonal."""
    return quad[1:] + quad[:1] if sum(p.x for p in quad) < -1e-9 else quad


def band_of(j, n):
    """The band of face j of a ring: 0 the top face, n / 2 the bottom one, the same on both sides."""
    k = (j + 1) % n
    return min(k, n - k)


def _slanted(colours, upper_front, lower_front, upper_back, lower_back):
    upper, lower, rising = colours
    if rising:
        return [(upper, [upper_front, upper_back, lower_front]), (lower, [upper_back, lower_back, lower_front])]
    return [(upper, [upper_front, upper_back, lower_back]), (lower, [upper_front, lower_back, lower_front])]


def body(sea, table, coat, n, lean=None, name=BODY, kind=BODY, on="", cap=None, warp=None):
    """A closed loft through the stations. coat(s_mid, band) -> colour, or (upper, lower, rising) to split the face along a diagonal, so that a colour
    edge climbs (rising) or drops towards the tail; the ends are capped."""
    rings = [ring(sea, st, n, lean, warp) for st in table]
    faces = []
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        s = (table[i].s + table[i + 1].s) / 2
        for j in range(n):
            k = (j + 1) % n
            colour = coat(s, band_of(j, n))
            if isinstance(colour, str):
                faces.append((colour, _handed([a[j], a[k], b[k], b[j]])))
            else:
                top, low = (j, k) if (j + 1) % n <= n // 2 else (k, j)
                faces.extend(_slanted(colour, a[top], a[low], b[top], b[low]))
    for end, st in ((rings[0], table[0]), (rings[-1], table[-1])):
        faces.append((cap or coat(st.s, n // 4), list(end)))
    return make_shell(name, faces, kind, on)


# ----------------------------------------------------------------------------------------------------------------------
# Fins and eyes
# ----------------------------------------------------------------------------------------------------------------------
def loft(name, sections, colour, on=BODY, kind=BODY):
    """A closed loft through rings of equally many points, capped at both ends. colour(i, j) paints the face after point j of the stretch after ring i
    (i = -1 and len(sections) - 1 are the caps, j 0)."""
    faces = [(colour(-1, 0), sections[0]), (colour(len(sections) - 1, 0), sections[-1])]
    for i, (a, b) in enumerate(zip(sections, sections[1:])):
        for j in range(len(a)):
            k = (j + 1) % len(a)
            faces.append((colour(i, j), _handed([a[j], a[k], b[k], b[j]])))
    return make_shell(name, faces, kind, on)


def spot(sh, index, colour, size, axes=(Y, Z), at_=(0.5, 0.5)):
    """Cut an eight-sided patch into the four-cornered face `index`, without height. size = (along, across) half widths and at_ the centre, as shares
    of the face along the two axes. The corners are told apart by the axes, so mirrored faces get mirrored patches."""
    face = sh.faces[index]
    pts = [sh.verts[i] for i in face]
    order = sorted(range(4), key=lambda k: pts[k].dot(axes[0]))
    place = {}
    for u, pair_ in enumerate((order[:2], order[2:])):
        for v, k in enumerate(sorted(pair_, key=lambda k: pts[k].dot(axes[1]))):
            place[k] = (u, v)
    grid = {uv: pts[k] for k, uv in place.items()}
    angles = [atan2(place[k][1] - 0.5, place[k][0] - 0.5) for k in range(4)]
    sense = 1 if sin(angles[1] - angles[0]) > 0 else -1

    def point(a):
        u, v = at_[0] + size[0] * cos(a), at_[1] + size[1] * sin(a)
        return grid[0, 0].lerp(grid[1, 0], u).lerp(grid[0, 1].lerp(grid[1, 1], u), v)

    first = len(sh.verts)
    sh.verts.extend(point(angles[k] + sense * radians(t)) for k in range(4) for t in (-22.5, 22.5))
    rim = sh.colours[index]
    for k in range(4):
        a, b = face[k], face[(k + 1) % 4]
        near, far, after = first + 2 * k, first + 2 * k + 1, first + 2 * ((k + 1) % 4)
        sh.faces.extend(([a, b, after, far], [a, far, near]))
        sh.colours.extend((rim, rim))
    sh.faces[index] = list(range(first, first + 8))
    sh.colours[index] = colour


def fan(name, base, edge, thick, rows, normal, rim=0.62, on=BODY):
    """A membrane fin from a base polyline (sunk in the body) to an edge polyline with as many points: two sides `thick` apart at the base that meet at the
    edge. rows: (inner colour, rim colour), or one such pair per segment, split by a middle line at the share `rim` of the way out."""
    per = rows if isinstance(rows[0], tuple) else [rows] * (len(base) - 1)
    off = V(normal).normalized() * (thick / 2)
    mid = [b.lerp(e, rim) for b, e in zip(base, edge)]
    sides = []
    for s in (1, -1):
        sides.append(([b + off * s for b in base], [m + off * (s * (1 - rim)) for m in mid]))
    faces = []
    for low, high in sides:
        for i in range(len(base) - 1):
            faces.append((per[i][0], [low[i], low[i + 1], high[i + 1], high[i]]))
            faces.append((per[i][1], [high[i], high[i + 1], edge[i + 1], edge[i]]))
    (a_base, a_mid), (b_base, b_mid) = sides
    for i in range(len(base) - 1):
        faces.append((per[i][0], [a_base[i], a_base[i + 1], b_base[i + 1], b_base[i]]))
    for i, end in ((0, per[0]), (len(base) - 1, per[-1])):
        faces.append((end[0], [a_base[i], a_mid[i], edge[i], b_mid[i], b_base[i]]))
    return make_shell(name, faces, FIN, on)


def blade(name, rows, up, top, under=None, tip=None, on=BODY):
    """A hydrofoil fin through stations root to tip, each (leading point, trailing point, thickness): the leading edge, the thickest line at 35 % of the
    chord on both sides, the trailing edge. tip: the colour under the last segment. The faces of the top are in tags["top"]."""
    lift = V(up).normalized()
    sections = []
    for lead, trail, thick in rows:
        middle = lead.lerp(trail, 0.35)
        sections.append([lead, middle + lift * (thick / 2), trail, middle - lift * (thick / 2)])
    under = under or top
    faces = []
    last = len(sections) - 2
    for i, (a, b) in enumerate(zip(sections, sections[1:])):
        low = tip if tip and i == last else under
        for j, colour in enumerate((top, top, low, low)):
            k = (j + 1) % 4
            faces.append((colour, [a[j], a[k], b[k], b[j]]))
    faces.append((top, sections[0]))
    faces.append((tip or top, sections[-1]))
    sh = make_shell(name, faces, FIN, on)
    sh.tags["top"] = [i for i, f in enumerate(sh.faces)
                      if len(f) == 4 and i < 4 * (len(sections) - 1) and i % 4 < 2]
    return sh


def _circle(centre, u, v, r, n):
    return [centre + u * (r * cos(2 * pi * (j + 0.5) / n)) + v * (r * sin(2 * pi * (j + 0.5) / n)) for j in range(n)]


def _onto(hosts, p, out, reach):
    """The point of the outermost host surface straight below p (seen along -out); p itself where the ray misses."""
    best = None
    for host in hosts:
        found = hit(host, p + out * reach, -out)
        if found and (found[0] - p).length < reach and (best is None or found[0].dot(out) > best.dot(out)):
            best = found[0]
    return p if best is None else best


EYE_LEVELS = ((1.0, -0.14), (0.88, 0.14), (0.72, 0.24), (0.56, 0.29))     # (radius, height), in eye radii


def eye(name, where, normal, r, iris, pupil, host, rim=None, bulge=0.0):
    """A low dome lying on the host: a sunk rim, iris ring and a pupil with one small white glint facet. Every point is laid on the skin. bulge (in eye
    radii) stands the middle further out where the skin curves tightly."""
    out = V(normal).normalized()
    u = out.cross(Z).normalized()
    v = u.cross(out).normalized()
    if v.z < 0:
        v = -v
    front = u if u.y < 0 else -u          # towards the nose, on either side
    n = 8

    def laid(points, height):
        return [_onto((host,), p, out, 3 * r) + out * (r * height) for p in points]

    colours = (rim or iris, rim or iris, iris, pupil)
    rings = [laid(_circle(where, u, v, r * k, n), h + (bulge if i else 0.0)) for i, (k, h) in enumerate(EYE_LEVELS)]
    glint = laid(_circle(where + (front + v) * (r * 0.17), u, v, r * 0.19, n), 0.32 + bulge)
    back = laid(_circle(where, u, v, r * 0.8, n), -0.5)
    faces = [(colours[0], back)]
    bands = [(back, rings[0], colours[0])] + [(rings[i], rings[i + 1], colours[i + 1]) for i in range(3)] + [(rings[3], glint, pupil)]
    for a, b, colour in bands:
        for j in range(n):
            k = (j + 1) % n
            faces.append((colour, [a[j], a[k], b[k], b[j]]))
    faces.append((WHITE, glint))
    return make_shell(name, faces, EYE, host.name)


def eyes(sea, host, s, z, r, iris, pupil, skin, rim=None):
    """A pair of eyes on the sides of `host` at s and height z (shares of L), facing along the skin's normal there."""
    shell = sea.shell(host)
    point, normal, _ = hit(shell, sea.pt(1.0, s, z), -X)
    left = eye("eye_L", point, normal, r * sea.length, iris, pupil, shell, rim)
    sea.add(left, skin)
    sea.add(mirrored(left, "eye_R"), skin)


def _band(path, width):
    """The quads, in (y, z), of a band of `width` along the polyline, its corners mitred."""
    sides = []
    for i, p in enumerate(path):
        ahead = V(path[min(len(path) - 1, i + 1)]) - V(path[max(0, i - 1)])
        across = V((-ahead.y, ahead.x)).normalized() * (width / 2)
        sides.append((V(p) + across, V(p) - across))
    return [(a[0], b[0], b[1], a[1]) for a, b in zip(sides, sides[1:])]


def _in_quad(p, quad):
    turns = [(b - a).cross(p - a) for a, b in zip(quad, quad[1:] + quad[:1])]
    return all(t >= 0 for t in turns) or all(t <= 0 for t in turns)


def _sideways(face, side):
    """Whether a bmesh face is on this side of the model and looks out to it."""
    face.normal_update()
    return face.calc_center_median().x * side > 0 and face.normal.x * side > 0.25


def _near(face, a, b):
    """Whether the face's box in (y, z) meets the box of the segment a, b."""
    ys, zs = [v.co.y for v in face.verts], [v.co.z for v in face.verts]
    return min(ys) <= max(a.x, b.x) and max(ys) >= min(a.x, b.x) and min(zs) <= max(a.y, b.y) and max(zs) >= min(a.y, b.y)


def _cut(bm, side, a, b):
    """Split the faces of one side along the line a, b (in (y, z)), as far as the segment reaches; neighbours get the new corners too."""
    faces = [f for f in bm.faces if _sideways(f, side) and _near(f, a, b)]
    if not faces:
        return
    edges = {e for f in faces for e in f.edges}
    verts = {v for f in faces for v in f.verts}
    along = b - a
    bmesh.ops.bisect_plane(bm, geom=[*verts, *edges, *faces], plane_co=V((0, a.x, a.y)), plane_no=V((0, -along.y, along.x)).normalized(), dist=1e-6)


def _triangulate(bm, faces, layer):
    """Fan each face from its first corner (as it is exported), so that a cut leaves its shape alone."""
    for face in faces:
        corners = list(face.verts)
        if len(corners) > 3:
            colour = face[layer]
            bm.faces.remove(face)
            for b, c in zip(corners[1:], corners[2:]):
                bm.faces.new((corners[0], b, c))[layer] = colour


def _paint_band(bm, side, quads, layer, index):
    """Cut one side's faces along the band's quads and give the pieces inside them the colour's index."""
    _triangulate(bm, [f for f in bm.faces if _sideways(f, side) and any(_near(f, q[0], q[2]) for q in quads)], layer)
    for quad in quads:
        for a, b in zip(quad, quad[1:] + quad[:1]):
            _cut(bm, side, a, b)
    for face in bm.faces:
        mid = face.calc_center_median()
        if _sideways(face, side) and any(_in_quad(V((mid.y, mid.z)), q) for q in quads):
            face[layer] = index


def line(sh, path, width, colour, sides=(1, -1)):
    """A line in the skin of the shell (a mouth): the side faces are cut along a band of `width` round the path and the pieces inside it coloured,
    with no height. path points are (y, z) in metres; both sides get it, or those of `sides` (+1 the +X one)."""
    bm = bmesh.new()
    layer = bm.faces.layers.int.new("colour")
    names = sorted(set(sh.colours) | {colour})
    verts = [bm.verts.new(v) for v in sh.verts]
    for f, c in zip(sh.faces, sh.colours):
        bm.faces.new([verts[i] for i in f])[layer] = names.index(c)
    quads = _band(path, width)
    for side in sides:
        _paint_band(bm, side, quads, layer, names.index(colour))
    bm.verts.index_update()
    sh.verts = [v.co.copy() for v in bm.verts]
    sh.faces = [[v.index for v in f.verts] for f in bm.faces]
    sh.colours = [names[f[layer]] for f in bm.faces]
    bm.free()


def pair(sea, shell, skin_for):
    """Add a shell built for the left side and its mirror; skin_for(tag) gives the skin of side "L" or "R"."""
    name = shell.name
    shell.name = f"{name}_L"
    sea.add(shell, skin_for("L"))
    sea.add(mirrored(shell, f"{name}_R"), skin_for("R"))
