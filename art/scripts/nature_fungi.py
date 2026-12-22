"""Fungi: two fly agarics, two morels, two bracket fungi, two puffballs and two mushroom clusters.

Run:  blender --python art/scripts/nature_fungi.py
Sizes and parts are in docs/assets/briefs/nature.md. Front is -Y, the foot is on z = 0. Every cap, stem, ring and shelf is a closed
solid; warts, gills, flecks and growth bands are colours of faces in the surface, the morel's pits are pushed into its cap.
"""

from math import atan2, cos, pi, radians, sin, sqrt
import sys
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import nature_lib as nat
import nature_wood as wood
from fresh_lib import Prop
from mathutils import Matrix, Vector

RED, WHITE, LINEN, CREAM, TAN = "label_red", "label_white", "linen", "cream", "tan"
COAT, DARK, FLOOR, PALE = "brown_coat", "dark_brown", "fabric_brown", "stucco"
RIDGE = "wood_light"
GILL, SOIL = "siding_grey", "dirt"
UP = Vector((0, 0, 1))

PIECES, piece = lib.registry()


# ---- shared shapes -----------------------------------------------------------------------------------------------------------------

def turned(shell, rings, colour):
    """A closed solid through rings in order, each quad as two triangles (so a marking can be cut into a flat face). A ring of one
    point is a pole; an end ring with more is closed flat. `colour(segment, k, half)` names each face; the flat ends take the colour
    of the segment beside them. Returns the indices of the faces, a list per segment."""
    rows = [[shell.vert(pt) for pt in ring] for ring in rings]
    made = []
    for segment, (a, b) in enumerate(zip(rows, rows[1:])):
        n = max(len(a), len(b))
        faces = []
        for k in range(n):
            j = (k + 1) % n
            if len(a) == 1:
                faces.append(shell.face((a[0], b[j], b[k]), colour(segment, k, k % 2)))
            elif len(b) == 1:
                faces.append(shell.face((a[k], a[j], b[0]), colour(segment, k, k % 2)))
            else:
                faces.append(shell.face((a[k], a[j], b[j]), colour(segment, k, 0)))
                faces.append(shell.face((a[k], b[j], b[k]), colour(segment, k, 1)))
        made.append(faces)
    for row, segment in ((rows[0], 0), (rows[-1], len(rows) - 2)):
        if len(row) > 1:
            shell.face(row, colour(segment, 0, 0))
    return made


def plain(*bands):
    """A colour per segment of `turned`."""
    def colour(segment, _k, _half):
        return bands[segment % len(bands)]
    return colour


def circle(n, radius, z, centre=(0.0, 0.0), turn=0.0):
    return [Vector((centre[0] + radius * cos(2 * pi * k / n + turn), centre[1] + radius * sin(2 * pi * k / n + turn), z)) for k in range(n)]


def spot(shell, index, rng, colour, size=0.85):
    """An irregular five-sided patch of `colour` in the plane of the triangle face `index`, its corners drawn from the triangle's
    edges toward its middle (`size` 1 reaches them). The rest of the triangle keeps its colour."""
    loop, base = shell.faces[index]
    pts = [shell.verts[i] for i in loop]
    centre = sum(pts, Vector()) / 3
    normal = (pts[1] - pts[0]).cross(pts[2] - pts[0])
    short = rng.randrange(3)
    inner = []                                              # the patch's corners, a list for each edge of the triangle
    for edge in range(3):
        a, b = pts[edge], pts[(edge + 1) % 3]
        shares = (rng.uniform(0.4, 0.6),) if edge == short else (rng.uniform(0.18, 0.34), rng.uniform(0.66, 0.82))
        inner.append([shell.vert(centre.lerp(a.lerp(b, t), min(0.9, size * rng.uniform(0.86, 1.08)))) for t in shares])
    for edge, near in enumerate(inner):                     # the ring: under each edge, then round its far corner
        here, there = loop[edge], loop[(edge + 1) % 3]
        if len(near) == 1:
            shell.face((here, there, near[0]), base)
        else:                                               # the diagonal that keeps both halves the right way up
            a, b, c = (shell.verts[i] for i in (here, near[1], near[0]))
            if (b - a).cross(c - a).dot(normal) > 0:
                shell.face((here, there, near[1]), base)
                shell.face((here, near[1], near[0]), base)
            else:
                shell.face((here, there, near[0]), base)
                shell.face((there, near[1], near[0]), base)
        shell.face((there, inner[(edge + 1) % 3][0], near[-1]), base)
    shell.faces[index] = [[i for near in inner for i in near], colour]


def middle_of(shell, index):
    loop = shell.faces[index][0]
    return sum((shell.verts[i] for i in loop), Vector()) / len(loop)


def scatter(shell, faces, count, rng, apart):
    """`count` of the faces, spread unevenly: no two nearer than `apart`, which is eased until enough are found."""
    order = list(faces)
    rng.shuffle(order)
    while True:
        chosen = []
        for index in order:
            if all((middle_of(shell, index) - middle_of(shell, other)).length >= apart for other in chosen):
                chosen.append(index)
            if len(chosen) == count:
                return chosen
        apart *= 0.9


def tilted(shells, pivot, degrees, toward):
    """Lean the shells about `pivot` so that the side toward the bearing `toward` (270 = front) drops."""
    way = Vector((cos(radians(toward)), sin(radians(toward)), 0))
    turn = Matrix.Rotation(radians(degrees), 3, UP.cross(way))
    pivot = Vector(pivot)
    for shell in shells:
        shell.verts = [pivot + turn @ (v - pivot) for v in shell.verts]
    return shells


def cap_rings(n, levels, seed, at=(0.0, 0.0), rough=0.05, sag=0.0):
    """Rings for a cap from (radius, z) levels, the same corners a little in or out on every ring; `sag` waves the height too."""
    rng = Random(seed)
    out = [1 + rng.uniform(-rough, rough) for _ in range(n)]
    drop = [rng.uniform(-sag, sag) for _ in range(n)]
    rings = []
    for radius, z in levels:
        if radius == 0:
            rings.append([Vector((at[0], at[1], z))])
            continue
        ring = circle(n, 1.0, z)
        rings.append([Vector((at[0] + pt.x * radius * k, at[1] + pt.y * radius * k, z + d * min(1.0, radius * 30)))
                      for pt, k, d in zip(ring, out, drop)])
    return rings


def stem(path, radii, n, seed, colour):
    """A stem along `path`; `colour` is one name or one per segment."""
    return nat.Shell().loft(wood.wood_rings(path, radii, n, seed, rough=0.04), colour)


def curve(a, b, c, steps):
    """Points along the curve from a to c bent toward b."""
    a, b, c = Vector(a), Vector(b), Vector(c)
    return [a.lerp(b, t).lerp(b.lerp(c, t), t) for t in (i / steps for i in range(steps + 1))]


# ---- fly agarics -------------------------------------------------------------------------------------------------------------------

def agaric_cap(n, levels, under, seed, at=(0.0, 0.0)):
    """A red cap: top levels from the pole to the rim, then `under` levels below; the underside's faces alternate as gills.
    Returns (shell, faces of the top from the pole outward)."""
    shell = nat.Shell()
    top = len(levels) - 1

    def colour(segment, _k, half):
        if segment <= top:
            return RED
        return WHITE if half else GILL
    made = turned(shell, cap_rings(n, levels + under, seed, at=at, rough=0.045, sag=0.0022), colour)
    return shell, made[:top]


def warts(shell, rows, count, seed, apart):
    """White warts in the cap's faces, scattered unevenly and smaller toward the rim."""
    rng = Random(seed)
    faces = [f for row in rows for f in row]
    size = {f: 0.97 - 0.3 * i / max(1, len(rows) - 1) for i, row in enumerate(rows) for f in row}
    for index in scatter(shell, faces, count, rng, apart):
        spot(shell, index, rng, WHITE, size=size[index] * rng.uniform(0.82, 1.04))


def skirt(z, radius, n, seed, at=(0.0, 0.0)):
    """The ring: a thin ragged collar drooping from the stem."""
    rng = Random(seed)
    inner_top = circle(n, radius * 0.75, z + radius * 0.5, centre=at)
    edge = [Vector((at[0] + (pt.x - at[0]) * k, at[1] + (pt.y - at[1]) * k, z - radius * rng.uniform(0.75, 1.3)))
            for pt, k in ((pt, rng.uniform(0.94, 1.08)) for pt in circle(n, radius * 1.95, z, centre=at))]
    inner_low = circle(n, radius * 0.75, z - radius * 0.25, centre=at)
    shell = nat.Shell()
    rows = [[shell.vert(pt) for pt in ring] for ring in (inner_top, edge, inner_low)]
    colours = (WHITE, LINEN, LINEN)
    for i, colour in enumerate(colours):
        a, b = rows[i], rows[(i + 1) % 3]
        for k in range(n):
            shell.face((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]), colour)
    return shell


def bulb_stem(height, radius, n, seed, at=(0.0, 0.0), bend=(0.0, 0.0)):
    """A stem with a swollen foot that carries two bands."""
    r = radius
    stations = ((0.0, r * 1.45), (r * 0.8, r * 2.15), (r * 1.55, r * 1.62), (r * 1.95, r * 1.82), (r * 2.9, r * 1.05),
                (height, r * 0.86))
    shifts = [(bend[0] * (z / height) ** 2, bend[1] * (z / height) ** 2) for z, _ in stations]
    rings = nat.cone_rings(stations, n, seed, rough=0.07, centre=at, shifts=shifts)
    return nat.Shell().loft(rings, [WHITE, LINEN, PALE, LINEN, WHITE], caps=(WHITE, WHITE))


@piece("FlyAgaric01")
def fly_agaric_grown():
    """A grown fly agaric: a nearly flat red cap with white warts, gills, a skirt and a banded bulb."""
    p = Prop("NT_FlyAgaric_01")
    levels = [(0, 0.171), (0.03, 0.167), (0.056, 0.157), (0.076, 0.143)]
    cap, rows = agaric_cap(12, levels, [(0.072, 0.138), (0.017, 0.147)], 301)
    warts(cap, rows, 14, 302, 0.028)
    tilted([cap], (0, 0, 0.152), 11, 262)
    foot = bulb_stem(0.155, 0.014, 7, 303)
    return wood.place(p, [cap, foot, skirt(0.103, 0.0132, 8, 304)], (0.15, 0.15, 0.17))


def button(at, lean):
    """A young button, still closed: a round head on a short swollen stem, nearly all white warts over red."""
    x, y = at
    head = nat.Shell()
    levels = [(0, 0.082), (0.017, 0.076), (0.025, 0.062), (0.022, 0.047), (0.012, 0.038)]

    rng = Random(312)

    def colour(segment, _k, _half):
        return LINEN if segment == 3 else WHITE
    made = turned(head, cap_rings(7, levels, 311, at=at, rough=0.06, sag=0.001), colour)
    for index in scatter(head, [f for row in made[:3] for f in row], 7, rng, 0.010):
        spot(head, index, rng, RED, size=rng.uniform(0.75, 0.92))
    rings = nat.cone_rings(((0.0, 0.015), (0.009, 0.0205), (0.022, 0.0125), (0.05, 0.0105)), 7, 313, rough=0.07, centre=at)
    foot = nat.Shell().loft(rings, [WHITE, LINEN, WHITE], caps=(WHITE, WHITE))
    tilted([head, foot], (x, y, 0.0), lean, 0)
    for v in foot.verts:
        v.z = max(v.z, 0.0)
    return [head, foot]


@piece("FlyAgaric02")
def fly_agaric_young():
    """A young pair: a domed cap on its stem beside a button still closed."""
    p = Prop("NT_FlyAgaric_02")
    at = (-0.022, 0.0)
    levels = [(0, 0.132), (0.022, 0.126), (0.037, 0.112), (0.045, 0.092)]
    cap, rows = agaric_cap(10, levels, [(0.041, 0.088), (0.012, 0.102)], 321, at=at)
    warts(cap, rows, 11, 322, 0.015)
    tilted([cap], (at[0], at[1], 0.105), 9, 235)
    foot = bulb_stem(0.108, 0.0095, 6, 323, at=at)
    shells = [cap, foot, skirt(0.066, 0.009, 8, 324, at=at)] + button((0.0125, -0.008), 8)
    return wood.place(p, shells)


# ---- morels ------------------------------------------------------------------------------------------------------------------------

# the outline of a morel's cap: (share of its height from the lower edge, share of its greatest radius)
MOREL = ((-0.2, 0.8), (0.0, 0.86), (0.2, 1.0), (0.42, 0.92), (0.65, 0.72), (0.84, 0.47), (0.95, 0.26), (1.0, 0.0))


def _outline_at(t):
    for (t0, r0), (t1, r1) in zip(MOREL, MOREL[1:]):
        if t <= t1:
            return r0 + (r1 - r0) * max(0.0, t - t0) / (t1 - t0)
    return 0.0


class Comb:
    """The honeycomb of a morel cap: seeds in staggered rows, a cell round each, ridges between them."""

    def __init__(self, height, radius, rows, seed, z0):
        self.height, self.radius, self.z0 = height, radius, z0
        rng = Random(seed)
        self.seeds = [[Vector((0, 0, z0 + height))]]
        phase = 0.0
        for t, count in rows:
            step = 2 * pi / count
            ring = [self.at(phase + step * (k + rng.uniform(-0.14, 0.14)), t + rng.uniform(-0.035, 0.035)) for k in range(count)]
            self.seeds.append(ring)
            phase += step / 2
        self.interior = sum(len(r) for r in self.seeds[:-1])
        self.points = [p for ring in self.seeds for p in ring]
        self.triangles = self.strips()

    def at(self, angle, t):
        r = self.radius * _outline_at(t)
        return Vector((r * cos(angle), r * sin(angle), self.z0 + t * self.height))

    def on_surface(self, point, depth=0.0):
        """`point` pushed out (or `depth` in) to the cap's outline at its height."""
        t = min(0.985, (point.z - self.z0) / self.height)
        r = self.radius * _outline_at(t) - depth
        flat = Vector((point.x, point.y, 0))
        if flat.length < 1e-6:
            return Vector((0, 0, point.z - depth))
        return flat.normalized() * r + Vector((0, 0, point.z))

    def strips(self):
        """Triangles of seed numbers between one row and the next, the last row's strip listed in order round the cap."""
        out, start = [], 0
        for low, high in zip(self.seeds, self.seeds[1:]):
            out += _join(start, low, start + len(low), high)
            start += len(low)
        return out


def _join(i0, upper, j0, lower):
    """Triangles between two rings of seeds, going round by angle; a ring of one is a pole."""
    n, m = max(1, len(upper)), max(1, len(lower))
    if n == 1:
        return [(i0, j0 + (k + 1) % m, j0 + k) for k in range(m)]
    angles = [atan2(p.y, p.x) % (2 * pi) for p in upper]
    base = angles[0]
    offsets = [(atan2(p.y, p.x) - base + pi) % (2 * pi) - pi for p in lower]
    start = min(range(m), key=lambda k: abs(offsets[k]))
    la = [offsets[(start + k) % m] for k in range(m)]
    la = [la[0]] + [la[0] + (a - la[0]) % (2 * pi) for a in la[1:]]
    ua = [(a - base) % (2 * pi) for a in angles]
    out, i, j = [], 0, 0
    while i < n or j < m:
        next_u = ua[(i + 1) % n] + (2 * pi if i + 1 >= n else 0)
        next_l = la[(j + 1) % m] + (2 * pi if j + 1 >= m else 0)
        if i < n and (j >= m or next_u <= next_l):
            out.append((i0 + i % n, i0 + (i + 1) % n, j0 + (start + j) % m))
            i += 1
        else:
            out.append((i0 + i % n, j0 + (start + j + 1) % m, j0 + (start + j) % m))
            j += 1
    return out


def morel_cap(height, radius, rows, seed, z0, depth, inset=0.2):
    """A closed cap whose cells are pushed in: pale ridges, dark walls and floor, the lower edge turned under into the stem."""
    comb = Comb(height, radius, rows, seed, z0)
    shell = nat.Shell()
    centres = [sum((comb.points[i] for i in tri), Vector()) / 3 for tri in comb.triangles]
    for c in centres:
        c.z = max(c.z, z0 + 0.09 * height)                       # the lowest corners stay above the cap's lower edge
    corners = [comb.on_surface(c) for c in centres]
    owners = {}
    for t, tri in enumerate(comb.triangles):
        for s in tri:
            if s < comb.interior:
                owners.setdefault(s, []).append(t)
    inner = {}
    for s, cells in owners.items():
        _pit(shell, comb, s, cells, corners, inner, depth, inset)
    _ridges(shell, comb, inner)
    _lower_edge(shell, comb, inner, corners, depth)
    return shell


def _pit(shell, comb, s, cells, corners, inner, depth, inset):
    """One cell: its corners drawn in from the ridge, and a floor pushed into the cap."""
    seed = comb.points[s]
    normal = Vector((seed.x, seed.y, radius_slope(seed, comb))) if s else UP.copy()
    normal.normalize()
    side = normal.orthogonal().normalized()
    over = normal.cross(side)
    middle = sum((corners[t] for t in cells), Vector()) / len(cells)
    cells.sort(key=lambda t: atan2((corners[t] - middle).dot(over), (corners[t] - middle).dot(side)))
    for t in cells:
        inner[s, t] = shell.vert(comb.on_surface(corners[t].lerp(middle, inset)))
    if s:
        floor = shell.vert(comb.on_surface(middle) - normal * depth)
        colours = (FLOOR, FLOOR, COAT)
    else:                                                        # the tip is closed by a blunt knob of ridge, not a pit
        floor = shell.vert((0, 0, max(shell.verts[inner[s, t]].z for t in cells) + depth * 0.8))
        colours = (RIDGE, RIDGE, RIDGE)
    for k, t in enumerate(cells):
        u = cells[(k + 1) % len(cells)]
        shell.face((inner[s, t], inner[s, u], floor), colours[(k + s) % 3])


def radius_slope(point, comb):
    """The upward part of the outward normal at a point of the cap, to match its xy."""
    t = (point.z - comb.z0) / comb.height
    step = 0.04
    fall = (_outline_at(t - step) - _outline_at(t + step)) * comb.radius / (2 * step * comb.height)
    return sqrt(point.x * point.x + point.y * point.y) * fall


def _ridges(shell, comb, inner):
    """The pale walls' tops: a strip along every edge two cells share, and a triangle where three meet."""
    edges = {}
    for t, tri in enumerate(comb.triangles):
        for a, b in ((tri[0], tri[1]), (tri[1], tri[2]), (tri[2], tri[0])):
            edges.setdefault((min(a, b), max(a, b)), []).append(t)
    for (a, b), pair in edges.items():
        if a < comb.interior and b < comb.interior:
            t, u = pair
            shell.face((inner[a, t], inner[a, u], inner[b, u]), RIDGE)
            shell.face((inner[a, t], inner[b, u], inner[b, t]), RIDGE)
    for t, tri in enumerate(comb.triangles):
        if all(s < comb.interior for s in tri):
            shell.face([inner[s, t] for s in tri], RIDGE)


def _lower_edge(shell, comb, inner, corners, depth):
    """The ridge round the bottom of the cap, then the underside drawn in toward the stem."""
    strip = [t for t, tri in enumerate(comb.triangles) if any(s >= comb.interior for s in tri)]
    rim = {}
    for t in strip:
        point = corners[t].copy()
        point.z = comb.z0
        rim[t] = shell.vert(comb.on_surface(point))
    for k, t in enumerate(strip):
        u = strip[(k + 1) % len(strip)]
        shared = [s for s in set(comb.triangles[t]) & set(comb.triangles[u]) if s < comb.interior]
        for s in shared:
            shell.face((inner[s, t], inner[s, u], rim[u], rim[t]), RIDGE)
        own = [s for s in comb.triangles[t] if s < comb.interior]
        if len(own) == 2:
            shell.face((inner[own[0], t], inner[own[1], t], rim[t]), RIDGE)
    under = []
    for t in strip:
        v = shell.verts[rim[t]]
        under.append(shell.vert((v.x * 0.34, v.y * 0.34, comb.z0 + depth * 2.2)))
    for k, t in enumerate(strip):
        j = (k + 1) % len(strip)
        shell.face((rim[t], rim[strip[j]], under[j], under[k]), CREAM)
    shell.face(under, CREAM)


def morel(at, height, radius, rows, seed, stalk, lean=(0, 270)):
    """A stem wider at the foot and its cap, `stalk` high to the cap's lower edge, the whole leant."""
    x, y = at
    depth = radius * 0.27
    cap = morel_cap(height, radius, rows, seed, stalk, depth)
    cap.verts = [v + Vector((x, y, 0)) for v in cap.verts]
    stations = ((0.0, radius * 0.74), (stalk * 0.22, radius * 0.66), (stalk * 0.65, radius * 0.52), (stalk + depth * 3.2, radius * 0.5))
    rings = nat.cone_rings(stations, 6, seed + 1, rough=0.1, centre=at)
    foot = nat.Shell().loft(rings, CREAM, caps=(CREAM, CREAM))
    shells = tilted([cap, foot], (x, y, 0.0), lean[0], lean[1])
    for v in foot.verts:
        v.z = max(v.z, 0.0)
    return shells


@piece("Morel01")
def morel_single():
    """A yellow morel: a tall honeycombed cone on a stout pale stem."""
    p = Prop("NT_Morel_01")
    rows = ((0.81, 4), (0.59, 6), (0.36, 6), (0.13, 6), (-0.13, 6))
    shells = morel((0.0, 0.0), 0.074, 0.0235, rows, 331, 0.047)
    return wood.place(p, shells, (None, None, 0.12))


@piece("Morel02")
def morel_group():
    """Three morels: a round cap, a tall cone and a small leaning one."""
    p = Prop("NT_Morel_02")
    tall = ((0.8, 4), (0.55, 5), (0.28, 5), (-0.04, 5))
    short = ((0.73, 4), (0.4, 5), (0.08, 5), (-0.21, 5))
    small = ((0.72, 3), (0.38, 4), (0.06, 4), (-0.22, 4))
    shells = morel((0.0, 0.006), 0.066, 0.021, tall, 341, 0.044, (4, 90))
    shells += morel((-0.033, -0.008), 0.043, 0.022, short, 343, 0.035, (10, 190))
    shells += morel((0.028, -0.013), 0.037, 0.015, small, 345, 0.033, (24, 340))
    return wood.place(p, shells, (None, None, 0.11))


# ---- bracket fungi -----------------------------------------------------------------------------------------------------------------

def shelf(at, out, width, levels, seed, corners=7):
    """A half-round shelf standing out along `out` from its flat side through `at`, 1.85 times as wide as it is deep, its rim waving.
    `levels` is (share of the reach, height, colour of the band that follows), from the middle of the top to the middle of the
    underside."""
    rng = Random(seed)
    out = Vector((out[0], out[1], 0)).normalized()
    along = out.cross(UP)
    turn = rng.uniform(0, 2 * pi)
    wave = [sin(turn + k * 2.3) if 0 < k < corners - 1 else 0.0 for k in range(corners)]
    rings = []
    for share, z, _ in levels:
        ring = []
        for k in range(corners):
            a = pi * k / (corners - 1)
            r = share * (1 + 0.025 * wave[k])
            lift = z + 0.004 * wave[k] * share * share
            ring.append(Vector(at) + along * cos(a) * width / 2 * r + out * sin(a) * width / 1.85 * r + UP * lift)
        rings.append(ring)
    bands = [colour for _, _, colour in levels]
    return nat.Shell().loft(rings, bands[:-1], caps=(bands[0], bands[-2]))


# artist's conk: brown on top in bands, a white rim, white below
CONK = ((0.3, 0.55, DARK), (0.56, 0.45, COAT), (0.74, 0.31, TAN), (0.87, 0.18, COAT), (1.0, 0.05, WHITE),
        (0.96, -0.2, WHITE), (0.3, -0.5, WHITE))


def conk(x, z, width, thick, seed, axis_z, trunk):
    """A conk on the front of a log lying along X: its flat side is 2 cm inside the bark."""
    reach = max(abs(z - thick * 0.5 - axis_z), abs(z + thick * 0.55 - axis_z))
    back = -sqrt(max(0.0, trunk * trunk - min(reach, trunk) ** 2)) + 0.02
    levels = [(share, height * thick, colour) for share, height, colour in CONK]
    return shelf((x, back, z), (0, -1), width, levels, seed, corners=8)


@piece("BracketFungus01")
def bracket_log():
    """Three artist's conks, level, at different heights on the front of a log."""
    p = Prop("NT_BracketFungus_01")
    axis_z, radius = 0.083, 0.085
    path = ((-0.4, 0.0, axis_z), (0.4, -0.004, axis_z))
    rings = wood.wood_rings(path, (radius * 1.04, radius * 0.97), 10, 351, rough=0.05, phase=pi / 10)
    for ring, pt in ((rings[0], path[0]), (rings[-1], path[-1])):
        for corner in ring:
            corner.x = pt[0]
    log = nat.Shell().loft(wood.grounded(rings), wood.strips(10, 1, 352), caps=("bark", "bark"))
    for end in (len(log.faces) - 2, len(log.faces) - 1):
        log.split_face(end, 0.8, "wood_light")
    shells = [log,
              conk(-0.17, 0.11, 0.26, 0.085, 353, axis_z, radius),
              conk(0.08, 0.05, 0.25, 0.076, 354, axis_z, radius),
              conk(0.26, 0.135, 0.22, 0.072, 355, axis_z, radius)]
    return wood.place(p, shells, (0.8, None, None))


# turkey tail: thin, banded, a pale rim
def turkey(thick, bands):
    inner, middle = bands
    return ((0.45, thick * 0.7, inner), (0.77, thick * 0.3, middle), (1.0, -thick * 0.4, CREAM), (0.4, -thick * 0.55, CREAM))


@piece("BracketFungus02")
def bracket_stump():
    """Six thin banded shelves in an overlapping staircase up the front left of a standing dead trunk with a broken top."""
    p = Prop("NT_BracketFungus_02")
    path = ((0.0, 0.0, 0.0), (0.0, 0.0, 0.08), (-0.004, 0.008, 0.68))
    rings = wood.wood_rings(path, (0.12, 0.087, 0.08), 8, 361, rough=0.07)
    trunk = nat.Shell().loft(rings, wood.strips(8, 2, 362, "dead_wood", "wood_grey"), caps=("dead_wood", "dead_wood"))
    wood.torn_end(trunk, 8, (0, 0, 1), (0.04, 0.02, 0.08, 0.13, 0.11, 0.05, 0.08, 0.02), 363)
    shells = [trunk]
    bands = ((DARK, TAN), (COAT, LINEN), (DARK, COAT))
    spread = ((0.17, 305, 0.28), (0.25, 275, 0.26), (0.33, 245, 0.25), (0.41, 215, 0.23), (0.49, 190, 0.2), (0.565, 165, 0.18))
    for i, (z, bearing, width) in enumerate(spread):
        way = (cos(radians(bearing)), sin(radians(bearing)))
        at = (way[0] * 0.062, way[1] * 0.062, z)
        shells.append(shelf(at, way, width, turkey(0.026, bands[i % 3]), 364 + i))
    return wood.place(p, shells, (None, None, 0.8))


# ---- puffballs ---------------------------------------------------------------------------------------------------------------------

def _globe():
    """The giant puffball: a calm squashed globe a little off round, its two lowest rings folded into the foot."""
    n = 12
    levels = ((0.1, 0.0), (0.116, 0.032), (0.153, 0.078), (0.163, 0.14), (0.134, 0.208), (0.076, 0.25))
    shape = [1 + 0.035 * sin(2 * a + 0.8) + 0.025 * sin(3 * a + 2.1) for a in (2 * pi * k / n for k in range(n))]
    rings = []
    for level, (r, z) in enumerate(levels):
        fold = [0.88 if level < 2 and k % 2 else 1.0 for k in range(n)]
        rings.append([Vector((pt.x * r * f * g, pt.y * r * f * g, z)) for pt, f, g in zip(circle(n, 1.0, 0.0), shape, fold)])
    rings.append([Vector((0.006, -0.004, 0.262))])
    return rings


def soil_ring(n=15):
    """The soil the puffball sits in: one uneven ring round its foot, ragged at the edge, the rim sunk under the floor."""
    rng = Random(379)
    reach = [0.158 + rng.uniform(-0.012, 0.03) for _ in range(n)]           # the ragged outer edge
    crest = [rng.uniform(0.007, 0.017) for _ in range(n)]
    shell = nat.Shell()
    rows = [[(0.075, 0.0)] * n, [(0.105, z) for z in crest], [(r - 0.02, z * 0.55) for r, z in zip(reach, crest)],
            [(r, -0.0015) for r in reach], [(0.075, -0.0015)] * n]
    ids = [[shell.vert((r * cos(2 * pi * k / n), r * sin(2 * pi * k / n), z)) for k, (r, z) in enumerate(row)] for row in rows]
    for low, high in zip(ids, ids[1:] + ids[:1]):
        for k in range(n):
            j = (k + 1) % n
            shell.face((low[k], low[j], high[j]), SOIL)
            shell.face((low[k], high[j], high[k]), SOIL)
    return shell


@piece("Puffball01")
def puffball_giant():
    """A giant puffball: a white squashed globe on a folded foot, in a ragged ring of soil."""
    p = Prop("NT_Puffball_01")
    shell = nat.Shell()

    def colour(segment, _k, _half):
        return LINEN if segment < 2 else WHITE
    turned(shell, _globe(), colour)
    soil = soil_ring()
    return wood.place(p, [shell, soil], (0.32, 0.32, 0.26))


def pear(at, height, radius, seed, colour, lean):
    """A common puffball: squat, a short thick stalk flowing into a flattened head with a small dark nipple."""
    levels = [(radius * 0.55, 0.0), (radius * 0.66, height * 0.17), (radius, height * 0.55), (radius * 0.9, height * 0.81),
              (radius * 0.55, height * 0.94), (radius * 0.16, height * 0.955), (0, height)]
    shell = nat.Shell()
    turned(shell, cap_rings(7, levels, seed, at=at, rough=0.04), plain(PALE, colour, colour, colour, colour, COAT))
    tilted([shell], (at[0], at[1], 0.0), lean[0], lean[1])
    for v in shell.verts:
        v.z = max(v.z, 0.0)
    return shell


def burst(at, height, radius, seed):
    """A ripe one, brown and sunken, its top torn open in a star."""
    n = 10
    shell = nat.Shell()
    levels = [(radius * 0.45, 0.0), (radius * 0.55, height * 0.2), (radius * 1.05, height * 0.55), (radius * 0.95, height * 0.82)]
    rings = cap_rings(n, levels, seed, at=at, rough=0.07)
    rings.append([Vector((at[0] + pt.x * radius * (0.66 if k % 2 else 0.5), at[1] + pt.y * radius * (0.66 if k % 2 else 0.5),
                          height * (0.84 if k % 2 else 1.08))) for k, pt in enumerate(circle(n, 1.0, 0.0))])
    rings.append([Vector((at[0] + pt.x * radius * (0.5 if k % 2 else 0.33), at[1] + pt.y * radius * (0.5 if k % 2 else 0.33),
                          height * (0.78 if k % 2 else 0.94))) for k, pt in enumerate(circle(n, 1.0, 0.0))])
    rings.append([Vector((at[0], at[1], height * 0.55))])
    turned(shell, rings, plain(COAT, COAT, COAT, COAT, TAN, DARK))
    return shell


@piece("Puffball02")
def puffball_common():
    """Four pear-shaped puffballs, one ripe and burst."""
    p = Prop("NT_Puffball_02")
    shells = [pear((-0.021, 0.012), 0.06, 0.027, 381, WHITE, (6, 160)),
              pear((0.019, 0.018), 0.05, 0.023, 382, CREAM, (9, 30)),
              pear((-0.014, -0.022), 0.042, 0.019, 383, LINEN, (12, 225)),
              burst((0.018, -0.015), 0.037, 0.0255, 384)]
    return wood.place(p, shells, (None, None, 0.06))


# ---- clusters ----------------------------------------------------------------------------------------------------------------------

def tuft_foot(radius, height, seed, colour):
    """The one foot the stems of a cluster leave from."""
    rings = nat.cone_rings(((0.0, radius), (height, radius * 0.6)), 7, seed, rough=0.18)
    return nat.Shell().loft(rings, colour, caps=(colour, colour))


def honey_cap(at, radius, rise, seed, lean):
    """A honey-coloured cap with a darker middle, gills below."""
    x, y, z = at
    top = [(0, z + rise), (radius * 0.48, z + rise * 0.84)]
    if rise > radius * 0.45:
        top.append((radius * 0.84, z + rise * 0.48))
    rim = len(top)
    levels = top + [(radius, z), (radius * 0.28, z + rise * 0.16)]

    def colour(segment, _k, half):
        if segment == 0:
            return COAT
        if segment < rim:
            return "golden" if seed % 3 else TAN
        return CREAM if half else LINEN
    shell = nat.Shell()
    turned(shell, cap_rings(10 if radius > 0.023 else 9, levels, seed, at=(x, y), rough=0.06, sag=0.0012), colour)
    away = atan2(y, x) * 180 / pi
    tilted([shell], (x, y, z + rise * 0.2), lean, away)
    return shell


# (x, y, height of the rim, radius, rise of the dome, tilt outward in degrees)
HONEY = ((0.0, 0.004, 0.117, 0.033, 0.021, 4), (-0.058, -0.008, 0.094, 0.028, 0.012, 14), (0.059, 0.002, 0.099, 0.029, 0.017, 13),
         (-0.026, -0.043, 0.069, 0.026, 0.017, 17), (0.034, -0.039, 0.074, 0.025, 0.009, 18),
         (-0.024, 0.046, 0.085, 0.027, 0.013, 14), (0.037, 0.04, 0.069, 0.022, 0.014, 17),
         (-0.072, 0.026, 0.051, 0.019, 0.012, 22), (0.072, -0.028, 0.048, 0.018, 0.009, 24))


@piece("MushroomCluster01")
def honey_tuft():
    """Nine honey fungus caps of different sizes on thin curved stems from one foot."""
    p = Prop("NT_MushroomCluster_01")
    shells = [tuft_foot(0.026, 0.024, 391, TAN)]
    for i, (x, y, z, radius, rise, lean) in enumerate(HONEY):
        out = Vector((x, y, 0))
        start = out.normalized() * 0.011 + Vector((0, 0, 0.008))
        end = Vector((x, y, z + rise * 0.45))
        bend = Vector((x * 0.85, y * 0.85, z * 0.42))
        path = curve(start, bend, end, 2)
        shells.append(stem(path, (0.0062, 0.0049, 0.005), 5, 392 + i, "straw" if i % 2 else TAN))
        shells.append(honey_cap((x, y, z), radius, rise, 401 + i, lean))
    return wood.place(p, shells, (0.2, None, 0.14))


def _ink_colour(segment, k, _half):
    """An ink cap from its top down: a tan crown, pale sides, a dark edge, then dark and pale gills."""
    if segment < 3:
        return LINEN if segment else TAN
    if segment == 3:
        return DARK
    return FLOOR if k % 2 else DARK


def ink_bell(at, radius, tall, seed):
    """A tall bell with a ragged dark lower edge and a few scales."""
    x, y, z = at
    rng = Random(seed)
    levels = [(radius * 0.52, z + tall * 0.9), (radius * 0.84, z + tall * 0.64), (radius * 0.94, z + tall * 0.27),
              (radius * 1.08, z)]
    rings = [[Vector((x, y, z + tall))]] + cap_rings(8, levels, seed, at=(x, y), rough=0.05)
    for row, amount in ((3, 0.05), (4, 0.11)):
        for k, pt in enumerate(rings[row]):
            pt.z += tall * (amount if k % 2 else -amount)
    rings.append([Vector((x, y, z + tall * 0.3))])

    shell = nat.Shell()
    made = turned(shell, rings, _ink_colour)
    for index in scatter(shell, made[1] + made[2], 2, rng, radius):
        spot(shell, index, rng, TAN, size=0.95)
    return shell


# (x, y of the cap, height of its lower edge, radius, height of the bell, lean in degrees)
INK = ((0.004, 0.008, 0.108, 0.027, 0.068, 3), (-0.05, -0.008, 0.075, 0.023, 0.058, 16), (0.056, -0.006, 0.073, 0.024, 0.061, 18),
       (-0.01, -0.044, 0.034, 0.019, 0.047, 13), (0.021, 0.047, 0.062, 0.02, 0.05, 9))


@piece("MushroomCluster02")
def ink_caps():
    """Five ink caps: tall pale bells with dark ragged edges, two of the stems leaning well out."""
    p = Prop("NT_MushroomCluster_02")
    shells = [tuft_foot(0.022, 0.015, 411, LINEN)]
    for i, (x, y, z, radius, tall, lean) in enumerate(INK):
        start = Vector((x, y, 0)).normalized() * 0.009 + Vector((0, 0, 0.005))
        end = Vector((x, y, z + tall * 0.45))
        path = curve(start, (x * 0.8, y * 0.8, z * 0.45), end, 2)
        cap = ink_bell((x, y, z), radius, tall, 421 + i)
        tilted([cap], end, lean, atan2(y, x) * 180 / pi)
        shells += [stem(path, (0.0068, 0.0056, 0.0052), 5, 431 + i, WHITE), cap]
    return wood.place(p, shells, (0.16, None, 0.18))


if __name__ == "__main__":
    lib.run(PIECES, "Nature")
