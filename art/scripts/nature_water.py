"""Ground cover and the water's edge: group 10 of docs/assets/briefs/nature-terrain.md.

Run:  blender --python art/scripts/nature_water.py
Every part is one closed solid (a `nature_lib.Shell`). Lichen, foam and wet sand are colour in a surface, nothing raised.
Water is its own see-through solid (`clear_water`), in the pools sunk 5 mm into the walls of an opaque basin, its floor at least 3 cm under it.
On the shore it is a 6 mm sheet at the surface, so that two pieces meet in a hair and not in two walls.
The shore pieces are one cross-section by the distance from the land (`PROFILE`): straight, or bent round a corner, so that both
end outlines of both pieces are the same points.

Parts of each kind (part, size in m, what it rests on or attaches to):
  Lichen       a flat stone 0.4 x 0.35 x 0.12, or an upright boulder 0.55 x 0.45 x 0.5 (ground); crusts of small patches 2-9 cm in two tones, crumbs (its faces and one edge)
  Sapling 01   stem 1.6 high, 2.8 cm thick at the foot (ground); 6 alternate branches (stem); single leaves 15-21 cm (stem, branches)
  Sapling 02   stem 0.215 (ground); two oval seed leaves, two crosswise pairs of pointed true leaves, a shoot of two leaflets (stem)
  Stepping     01 five flat stones 0.34 x 0.36 x 0.06 at a 0.5 pace (ground); 02 three rocks 0.5 x 0.5 x 0.3, dark wet foot (ground)
  RockPool     bedrock basin (ground); boulders (sunk into its rim); water (basin); weed, anemone, pebbles (floor); limpets (slab top)
  Shore        sand bed 0.30 falling to 0.02 (ground); water sheet with a foam strip in its top (its edge on the wet sand); skirt on the sea sides
               (floor to sheet)
  BeaverDam    lumpy mud 0.45 high on the upstream (+Y) side (ground); sticks 3-10 cm thick, 0.5-2 m long, one end gnawed, one broken
               (in the mud, lying on two others, or leaning on the dam from downstream)
"""

from math import cos, pi, radians, sin
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
# nature_lib imports bpy before mathutils, and reloads common and props_lib
import nature_lib as nat
import scatter_lib as sc
import fresh_lib as lib
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt

ROCK, PALE_ROCK, DARK_ROCK = "rock", "hair_grey", "shingle"
DRY, WET, SHALLOW, DEEP = "stucco", "tan_uniform", "wallpaper", "tile_green"
WATER, FOAM = "clear_water", "label_white"
MUD, EARTH = "dark_brown", "dirt"
UP = Vector((0, 0, 1))
DOWN = Vector((0, 0, -1))

PIECES, piece = lib.registry()


# ---- lichen -----------------------------------------------------------------------------------------------------------------------------

# the two close tones of a crust
GREY_GREEN = ("alien_grey", "siding_green")
OCHRE = ("tan_uniform", "hay")
ORANGE = ("food_orange", "food_orange")


def _to_loop(point, loop):
    """The distance from a 2D point to the nearest edge of `loop`."""
    best = 1e9
    for a, b in zip(loop, loop[1:] + loop[:1]):
        edge = b - a
        share = max(0.0, min(1.0, (point - a).dot(edge) / max(edge.length_squared, 1e-12)))
        best = min(best, (point - a - edge * share).length)
    return best


def _edge_distance(point, loop):
    """The distance from a 2D point inside `loop` to its nearest edge; -1 outside."""
    inside = False
    for a, b in zip(loop, loop[1:] + loop[:1]):
        if (a.y > point.y) != (b.y > point.y) and point.x < a.x + (b.x - a.x) * (point.y - a.y) / ((b.y - a.y) or 1e-12):
            inside = not inside
    return _to_loop(point, loop) if inside else -1.0


def _normal(points, middle):
    """The outward normal of a face of a convex stone."""
    total = Vector()
    for a, b in zip(points, points[1:] + points[:1]):
        total += a.cross(b)
    total.normalize()
    return total if total.dot(points[0] - middle) >= 0 else -total


class Patch:
    """One scale of lichen: a small irregular outline on the plane through `centre` across `axis`, laid onto the stone along
    `axis`."""

    def __init__(self, centre, axis, radius, colour, rng):
        self.centre, self.axis, self.radius, self.colour = centre, axis, radius, colour
        self.side = axis.orthogonal().normalized()
        self.over = axis.cross(self.side)
        count = rng.randint(6, 9) if radius > 0.01 else 5
        first, second = rng.uniform(0, 2 * pi), rng.uniform(0, 2 * pi)
        self.outline = []
        for k in range(count):
            a = 2 * pi * (k + rng.uniform(-0.25, 0.25)) / count
            reach = radius * (1 + 0.2 * sin(2 * a + first) + 0.14 * sin(3 * a + second) + rng.uniform(-0.14, 0.14))
            self.outline.append(Vector((cos(a) * reach, sin(a) * reach)))

    def flat(self, point):
        return Vector(((point - self.centre).dot(self.side), (point - self.centre).dot(self.over)))

    def applies(self, origin, normal):
        """Whether the face (through `origin`, facing `normal`) is one this patch is painted on: turned its way, and near."""
        return self.axis.dot(normal) >= 0.3 and abs((self.centre - origin).dot(normal)) < self.radius

    def lay(self, spot, origin, normal):
        """The point of the face (through `origin`, facing `normal`) under the outline's point `spot`."""
        start = self.centre + self.side * spot.x + self.over * spot.y
        return start - self.axis * ((start - origin).dot(normal) / max(self.axis.dot(normal), 0.2))

    def colour_at(self, point):
        """The patch's colour at `point` of the stone, or None outside it."""
        return self.colour if _edge_distance(self.flat(point), self.outline) >= 0 else None


def _crossing(a, b, c, d):
    """The share of a-b at which it crosses c-d (2D), or None."""
    ab, cd = b - a, d - c
    turn = ab.x * cd.y - ab.y * cd.x
    if abs(turn) < 1e-12:
        return None
    share = ((c.x - a.x) * cd.y - (c.y - a.y) * cd.x) / turn
    other = ((c.x - a.x) * ab.y - (c.y - a.y) * ab.x) / turn
    return share if 0.0 < share < 1.0 and 0.0 <= other <= 1.0 else None


def _edge_cuts(a, b, patches):
    """Where the outlines cross the stone's edge a-b: the points both faces on it must share, from a to b."""
    shares = []
    for patch in patches:
        for c, d in zip(patch.outline, patch.outline[1:] + patch.outline[:1]):
            share = _crossing(patch.flat(a), patch.flat(b), c, d)
            if share is not None:
                shares.append(share)
    out = []
    for share in sorted(shares):
        point = a.lerp(b, share)
        if all((point - other).length > 2e-4 for other in out + [a, b]):
            out.append(point)
    return out


SNAP = 1e-3
FLAT = 1e-9                                                   # m2: a triangle smaller than this has no area


class Painted(nat.Shell):
    """A shell that takes a point once, however many faces bring it."""

    def point(self, at):
        for n, other in enumerate(self.verts):
            if (other - at).length < SNAP:     # nearer than this would make a needle triangle
                return n
        return self.vert(at)


def _constraints(boundary2d, patches, flat, origin, normal):
    """The points and edges a face is triangulated from: its own boundary, then each patch's outline laid onto it."""
    points = list(boundary2d)
    edges = [(n, (n + 1) % len(points)) for n in range(len(points))]
    for patch in patches:
        base, count = len(points), len(patch.outline)
        points.extend([flat(patch.lay(spot, origin, normal)) for spot in patch.outline])
        edges.extend([(base + n, base + (n + 1) % count) for n in range(count)])
    return points, edges


def _paint_face(out, corners, boundary, normal, stone, patches):
    """Triangulate one face with the outlines of the patches that look at it, and colour each triangle."""
    origin = corners[0]
    u = (corners[1] - origin).normalized()
    v = normal.cross(u)

    def flat(point):
        return Vector(((point - origin).dot(u), (point - origin).dot(v)))
    rim = [flat(pt) for pt in boundary]
    points, edges = _constraints(rim, patches, flat, origin, normal)
    verts, _, triangles, *_ = delaunay_2d_cdt(points, edges, [], 0, 1e-5)

    def solid(at):
        """The stone's own point where the face has one, so that a face a hair off flat still meets its neighbours."""
        own = next((n for n, pt in enumerate(rim) if (pt - at).length < 1e-4), None)
        return origin + u * at.x + v * at.y if own is None else boundary[own]
    for tri in triangles:
        a, b, c = (verts[i] for i in tri)
        centre = (a + b + c) / 3
        # slivers along an edge with cuts in it belong to the face, though their middle is as good as on the edge
        outside = _edge_distance(centre, rim) < 0 and _to_loop(centre, rim) > 2e-5
        face = [out.point(solid(at)) for at in (a, b, c)]
        if outside or len(set(face)) < 3 or abs((b - a).cross(c - a)) <= 1e-8:
            continue
        where = origin + u * centre.x + v * centre.y
        found = [colour for colour in (patch.colour_at(where) for patch in patches) if colour]
        out.face(face, found[-1] if found else stone)


def _close_flat(shell):
    """A triangle with no area (three points in a line) is taken out and the triangle across its long side is cut in two at the
    middle point, so that the surface stays closed."""
    def area(loop):
        a, b, c = (shell.verts[i] for i in loop)
        return (b - a).cross(c - a).length / 2

    def side(loop, k):
        return (shell.verts[loop[k]] - shell.verts[loop[(k + 1) % 3]]).length
    for flat in [face for face in shell.faces if area(face[0]) < FLAT]:
        loop = flat[0]
        lengths = [side(loop, n) for n in range(3)]
        k = lengths.index(max(lengths))
        a, b, middle = loop[k], loop[(k + 1) % 3], loop[(k + 2) % 3]
        shell.faces.remove(flat)
        other, n = next((face, n) for face in shell.faces for n in range(3) if (face[0][n], face[0][(n + 1) % 3]) == (b, a))
        far = other[0][(n + 2) % 3]
        other[0] = [b, middle, far]
        shell.face((middle, a, far), other[1])


def paint_lichen(shell, patches):
    """The stone with the patches in its surface: every face is made anew, round them and across the edges. Later patches lie
    over earlier ones."""
    middle = sum(shell.verts, Vector()) / len(shell.verts)
    out = Painted()
    faces = [([shell.verts[i] for i in loop], loop, stone) for loop, stone in shell.faces]
    on = []
    for corners, _, _ in faces:
        normal = _normal(corners, middle)
        on.append((normal, [patch for patch in patches if patch.applies(corners[0], normal)]))
    for n, (corners, loop, stone) in enumerate(faces):
        normal, mine = on[n]
        boundary = []
        for a, b in zip(loop, loop[1:] + loop[:1]):
            # the same cuts whichever of the two faces asks, so walk every edge from its lower vertex
            shared = {patch for m, (_, other, _) in enumerate(faces) if a in other and b in other for patch in on[m][1]}
            cuts = _edge_cuts(shell.verts[min(a, b)], shell.verts[max(a, b)], [patch for patch in patches if patch in shared])
            boundary.append(shell.verts[a])
            boundary.extend(cuts if a < b else cuts[::-1])
        _paint_face(out, corners, boundary, normal, stone, mine)
    _close_flat(out)
    return out


def _face_toward(shell, direction):
    """The largest face of a convex stone that looks along `direction`."""
    direction = Vector(direction).normalized()
    middle = sum(shell.verts, Vector()) / len(shell.verts)

    def score(index):
        pts = [shell.verts[i] for i in shell.faces[index][0]]
        area = sum(((a - pts[0]).cross(b - pts[0]) for a, b in zip(pts[1:], pts[2:])), Vector()).length
        return area if _normal(pts, middle).dot(direction) > 0.8 else 0.0
    return max(range(len(shell.faces)), key=score)


class Face:
    """Where crusts grow on one face of a stone: places are (corner, share of the way from the face's middle to it)."""

    def __init__(self, shell, index, rng):
        self.shell, self.index, self.rng = shell, index, rng
        self.middle = sum(shell.verts, Vector()) / len(shell.verts)
        self.pts = [shell.verts[i] for i in shell.faces[index][0]]
        self.normal = _normal(self.pts, self.middle)
        self.u = self.normal.orthogonal().normalized()
        self.v = self.normal.cross(self.u)

    def spot(self, corner, share):
        centre = sum(self.pts, Vector()) / len(self.pts)
        return centre.lerp(self.pts[corner % len(self.pts)], share)

    def patch(self, at, radius, colour, axis=None):
        return Patch(at, axis or self.normal, radius, colour, self.rng)

    def crust(self, at, radii, tones, turn, crumbs=3):
        """Patches lying against each other, each a little onto one before it, in two tones, and crumbs just off them."""
        rng = self.rng
        placed = [(at, radii[0])]
        for n, radius in enumerate(radii[1:]):
            near, size = placed[rng.randrange(max(0, n - 1), n + 1)]
            angle = turn + rng.uniform(-1.3, 1.3)
            placed.append((near + (self.u * cos(angle) + self.v * sin(angle)) * (size + radius) * 0.84, radius))
        out = [self.patch(spot, radius, tones[n % 2]) for n, (spot, radius) in enumerate(placed)]
        for n in range(crumbs):
            near, size = placed[rng.randrange(len(placed))]
            angle = turn + 2 * pi * (n + 0.4) / max(crumbs, 1)
            spot = near + (self.u * cos(angle) + self.v * sin(angle)) * (size * 1.25 + 0.012)
            out.append(self.patch(spot, rng.uniform(0.006, 0.01), tones[n % 2]))
        return out

    def over_edge(self, corner, share, radius, colour):
        """A patch on the edge from `corner` to the next, mostly on this face, turned over onto the one beyond."""
        loop = self.shell.faces[self.index][0]
        k = corner % len(loop)
        pair = {loop[k], loop[(k + 1) % len(loop)]}
        beyond = next(f for n, (f, _) in enumerate(self.shell.faces) if n != self.index and pair <= set(f))
        axis = (self.normal + _normal([self.shell.verts[i] for i in beyond], self.middle)).normalized()
        edge = self.pts[k].lerp(self.pts[(k + 1) % len(loop)], share)
        return self.patch(edge.lerp(self.spot(k, 0.0), 0.04), radius, colour, axis)


def _side_colours(shell):
    """The top of a stone paler than its sides."""
    middle = sum(shell.verts, Vector()) / len(shell.verts)
    for face in shell.faces:
        pts = [shell.verts[i] for i in face[0]]
        normal = (pts[1] - pts[0]).cross(pts[2] - pts[0]).normalized()
        if normal.dot(pts[0] - middle) < 0:
            normal = -normal
        face[1] = ROCK if normal.z > 0.45 else DARK_ROCK


@piece("Lichen01")
def lichen_flat():
    """A flat stone, its top crowded with grey-green and orange rosettes."""
    p = lib.Prop("NT_Lichen_01")
    points = nat.weld(nat.rock_points((0.4, 0.35, 0.162), 5, 9, depth=(0.9, 1.05), sink=0.28), 0.03)
    points = nat.clip(points, (0, 0, 0.12), (0, 0, 1))
    shell = nat.shell_of(points, ROCK, flatten=0.5)
    _side_colours(shell)
    top = Face(shell, _face_toward(shell, (0, 0, 1)), Random(21))
    patches = top.crust(top.spot(0, 0.22), (0.042, 0.03, 0.022, 0.033, 0.02), GREY_GREEN, 2.4, crumbs=3)
    patches += top.crust(top.spot(3, 0.5), (0.03, 0.022, 0.026, 0.015), OCHRE, 5.2, crumbs=2)
    patches.append(top.over_edge(1, 0.5, 0.021, OCHRE[0]))
    patches += [top.patch(top.spot(5, share), radius, ORANGE[0]) for share, radius in ((0.62, 0.009), (0.5, 0.007))]
    paint_lichen(shell, patches).commit(p)
    return p


@piece("Lichen02")
def lichen_boulder():
    """A small upright boulder: rosettes on its flat top and on the face it turns to the front."""
    p = lib.Prop("NT_Lichen_02")
    points = nat.weld(nat.rock_points((0.55, 0.51, 0.57), 12, 8, depth=(0.88, 1.04), sink=0.2), 0.05)
    points = nat.clip(points, (0, -0.15, 0.25), (0.12, -1, 0.22))
    points = nat.foot(nat.clip(points, (0, 0, 0.5), (0.1, 0.08, 1)))
    height = max(pt.z for pt in points)
    for pt in points:
        pt.z *= 0.5 / height
    shell = nat.shell_of(points, ROCK, flatten=0.5)
    _side_colours(shell)
    rng = Random(8)
    front = Face(shell, _face_toward(shell, (0.12, -1, 0.22)), rng)
    top = Face(shell, _face_toward(shell, (0.1, 0.08, 1)), rng)
    patches = front.crust(front.spot(0, 0.3), (0.045, 0.033, 0.026, 0.036), GREY_GREEN, 4.0, crumbs=2)
    patches += front.crust(front.spot(3, 0.55), (0.028, 0.022, 0.018, 0.014), OCHRE, 1.0, crumbs=1)
    patches += top.crust(top.spot(1, 0.3), (0.038, 0.028, 0.022, 0.018), GREY_GREEN, 1.8, crumbs=1)
    patches += [front.patch(front.spot(1, share), radius, ORANGE[0]) for share, radius in ((0.68, 0.01), (0.58, 0.007))]
    paint_lichen(shell, patches).commit(p)
    return p


# ---- saplings ---------------------------------------------------------------------------------------------------------------------------

# half an ovate leaf: (share along the midrib, half width, lift)
OVATE = ((0.1, 0.55, 0.08), (0.3, 1.0, 0.18), (0.55, 0.92, 0.16), (0.8, 0.5, 0.06))
SEED_LEAF = ((0.25, 0.95), (0.75, 0.9))                        # a smooth oval
TRUE_LEAF = ((0.18, 0.72), (0.45, 1.0), (0.72, 0.62))          # an oval drawn out to a point
GREENS = (("plant_green", "plant_green", "corn_leaf", "corn_leaf"), ("plant_green", "grass", "corn_leaf", "corn_leaf"),
          ("grass", "corn_green", "corn_leaf", "corn_leaf"))


def one_leaf(p, start, azimuth, rise, long, wide, colours, outline=OVATE, mids=(0.3, 0.65)):
    """A leaf from `start` going out towards `azimuth`, first rising by `rise` (radians), its tip hanging a little."""
    out = sc.bearing(azimuth)
    start = Vector(start)
    first = out * cos(rise) + UP * sin(rise)
    second = out * cos(rise - 0.55) + UP * sin(rise - 0.55)
    points = [start, start + first * long * 0.5, start + first * long * 0.5 + second * long * 0.5]
    sc.leaf(points, outline, wide, colours, mids=mids, fold=0.22).commit(p)


@piece("Sapling01")
def sapling():
    """A young broadleaf: one thin stem, few alternate branches, every leaf large and single."""
    p = lib.Prop("NT_Sapling_01")
    stem = sc.Line([Vector(pt) for pt in ((0, 0, 0), (0, 0, 0.3), (0.03, -0.01, 0.65), (0.0, 0.02, 1.0), (0.025, 0, 1.3), (0.01, 0, 1.5))])
    sc.stalk(stem.points, 0.014, "bark", sides=4, taper=0.35).commit(p)
    one_leaf(p, stem.at(0.99), 0.6, 0.85, 0.25, 0.16, GREENS[2])
    one_leaf(p, stem.at(0.975), 3.7, 0.55, 0.24, 0.15, GREENS[1])
    rng = Random(31)
    for n, (share, reach) in enumerate(((0.34, 0.34), (0.47, 0.36), (0.6, 0.3), (0.71, 0.27), (0.8, 0.22), (0.89, 0.16))):
        azimuth = 2.5 * n + rng.uniform(-0.3, 0.3)
        out = sc.bearing(azimuth)
        base = stem.at(share)
        bend = base + out * reach * 0.55 + UP * reach * 0.34
        tip = base + out * reach + UP * reach * 0.82
        sc.stalk((base, bend, tip), 0.0065, "bark", taper=0.4).commit(p)
        one_leaf(p, tip.lerp(bend, 0.1), azimuth, 0.35, rng.uniform(0.25, 0.28), 0.17, GREENS[n % 3])
        one_leaf(p, bend, azimuth + (1.4 if n % 2 else -1.4), 0.3, rng.uniform(0.21, 0.24), 0.14, GREENS[(n + 1) % 3])
    _raise_to(p, 1.6)
    return p


@piece("Sapling02")
def seedling():
    """A young tree plant: two smooth pale seed leaves, two pairs of pointed true leaves crosswise above them, and the stem
    ending in a shoot of two upright leaflets."""
    p = lib.Prop("NT_Sapling_02")
    face = 1.3                              # the first pair's azimuth: no pair is seen end on from the front quarter
    stem = sc.Line([Vector(pt) for pt in ((0, 0, 0), (0, 0, 0.07), (0.005, 0, 0.14), (0.003, 0, 0.215))])
    sc.stalk(stem.points, 0.0055, "corn_green", taper=0.5).commit(p)
    for turn in (face, face + pi):
        one_leaf(p, stem.at(0.32), turn, 0.22, 0.056, 0.042, ("corn_leaf",) * 4, outline=SEED_LEAF, mids=(0.5,))
    # (height on the stem, first azimuth, first rise, length, width, colours)
    for share, first, rise, long, wide, colours in ((0.61, face + pi / 2, 0.88, 0.07, 0.04, GREENS[0]),
                                                    (0.83, face, 1.02, 0.052, 0.031, GREENS[1])):
        for turn in (first, first + pi):
            one_leaf(p, stem.at(share), turn, rise, long, wide, colours, outline=TRUE_LEAF, mids=(0.45,))
    tip = stem.points[-1]
    for turn in (face + pi / 2, face + 3 * pi / 2):
        end = tip + sc.bearing(turn) * 0.011 + UP * 0.033
        sc.leaf((tip - UP * 0.004, end), ((0.5, 1.0),), 0.011, ("grass",) * 4, keel=False).commit(p)
    _raise_to(p, 0.25)
    return p


def _raise_to(p, height):
    """Scale the whole model about the floor so that its highest point is at `height`."""
    top = max(v.co.z for bm in p.parts.values() for v in bm.verts)
    for bm in p.parts.values():
        for vert in bm.verts:
            vert.co *= height / max(top, 1e-6)


# ---- stepping stones ----------------------------------------------------------------------------------------------------------------------

def _stone_rings(sides, seed, centre, radii, levels):
    """Rings of an irregular stone: `levels` are (share of the radii, z)."""
    shape = nat.outline(sides, Random(seed), 0.2)
    return [nat.ring(shape, z, radii[0] * share, radii[1] * share, centre=centre) for share, z in levels]


@piece("SteppingStones01")
def path_stones():
    """Five flat stones at a walking pace, zigzag."""
    p = lib.Prop("NT_SteppingStones_01")
    stones = []
    for n, (x, rx, ry) in enumerate(((-0.07, 0.17, 0.19), (0.08, 0.16, 0.17), (-0.05, 0.18, 0.18), (0.09, 0.15, 0.18), (-0.06, 0.17, 0.19))):
        top = 0.06 - 0.008 * (n % 2)
        stones.append(_stone_rings(8, 40 + n, (x, (n - 2) * 0.5), (rx, ry), ((0.94, 0.0), (1.0, top * 0.6), (0.86, top))))
    nat.fit([pt for rings in stones for ring in rings for pt in ring], (0.5, 2.4, 0.06))
    for n, rings in enumerate(stones):
        side, top = ((ROCK, PALE_ROCK), ("fur_grey", "concrete"), (ROCK, "concrete"))[n % 3]
        nat.Shell().loft(rings, side, caps=(side, top)).commit(p)
    return p


@piece("SteppingStones02")
def river_stones():
    """Three tall flat-topped rocks to cross water on, dark and wet at the foot."""
    p = lib.Prop("NT_SteppingStones_02")
    stones = []
    for n, (x, rx, ry, top) in enumerate(((-0.04, 0.27, 0.26, 0.3), (0.05, 0.25, 0.24, 0.27), (-0.02, 0.28, 0.25, 0.29))):
        stones.append(_stone_rings(9, 60 + n, (x, (n - 1) * 0.66), (rx, ry),
                                   ((0.88, 0.0), (1.0, 0.1), (0.94, top - 0.05), (0.8, top))))
    nat.fit([pt for rings in stones for ring in rings for pt in ring], (0.6, 1.8, 0.3))
    for n, rings in enumerate(stones):
        nat.Shell().loft(rings, (DARK_ROCK, ROCK, ROCK), caps=(DARK_ROCK, (PALE_ROCK, "concrete", PALE_ROCK)[n])).commit(p)
    return p


# ---- rock pools -------------------------------------------------------------------------------------------------------------------------

class Basin:
    """A bedrock basin round an irregular outline, and its water. Shares are of the outline's radius."""

    def __init__(self, sides, seed, radii, floor, crest, shares, rough=0.13, shift=(0.0, 0.0)):
        rng = Random(seed)
        shape = nat.outline(sides, rng, rough)
        widest = [max(abs(pt[i]) for pt in shape) or 1.0 for i in range(2)]
        self.shape = [(u / widest[0], v / widest[1]) for u, v in shape]
        self.radii = radii
        self.floor = floor
        self.crest = [crest * rng.uniform(0.9, 1.06) for _ in self.shape]
        self.foot, self.shoulder, self.lip, self.inner = shares
        self.shift = Vector((shift[0], shift[1], 0.0))

    def at(self, k, share, z):
        u, v = self.shape[k % len(self.shape)]
        inward = max(0.0, min(1.0, (self.foot - share) / max(self.foot - self.lip, 0.01)))
        return Vector((u * self.radii[0] * share, v * self.radii[1] * share, z)) + self.shift * inward

    def _ring(self, share, height):
        return [self.at(k, share, height(k)) for k in range(len(self.shape))]

    def build(self, p, rock, sand):
        """Foot, shoulder, crest, inner wall and the floor: one solid."""
        rings = [self._ring(self.foot, lambda k: 0.0), self._ring(self.shoulder, lambda k: self.crest[k] * 0.55),
                 self._ring(self.lip, lambda k: self.crest[k]), self._ring(self.inner, lambda k: self.floor)]
        shell = nat.Shell()
        shell.loft(rings, lambda band, k: rock[(band + k) % len(rock)] if band < 2 else rock[0], caps=(rock[0], sand))
        shell.commit(p)

    def water(self, p, surface):
        """The water: its sides 5 mm into the inner wall, its bottom 5 mm into the floor."""
        def ring(height):
            out = []
            for k, crest in enumerate(self.crest):
                share = self.inner + (self.lip - self.inner) * (height - self.floor) / max(crest - self.floor, 0.01)
                reach = max((self.at(k, 1.0, 0.0) - self.at(k, 0.0, 0.0)).length, 0.01)
                out.append(self.at(k, share + 0.006 / reach, height))
            return out
        nat.Shell().loft([ring(self.floor - 0.005), ring(surface)], WATER).commit(p)


def weed(p, foot, seed, fronds, long, colour):
    """A tuft of wavy fronds from one point just inside the floor."""
    rng = Random(seed)
    foot = Vector(foot)
    wavy = ((0.25, 0.9), (0.5, 0.5), (0.72, 0.95))
    for n in range(fronds):
        out = sc.bearing(2 * pi * n / max(fronds, 1) + rng.uniform(-0.4, 0.4))
        size = long * rng.uniform(0.75, 1.0)
        points = (foot, foot + out * size * 0.35 + UP * size * 0.5, foot + out * size * 0.75 + UP * size * 0.62)
        sc.leaf(points, wavy, size * 0.32, (colour, colour, colour, colour), mids=(0.5,), fold=0.15, keel=False).commit(p)


def anemone(p, centre, radius, arms):
    """A squat column with a crown of tentacles, standing on `centre`."""
    centre = Vector(centre)
    shape = nat.outline(7, Random(3), 0.05)
    rings = [nat.ring(shape, centre.z + z, radius * share, centre=(centre.x, centre.y))
             for z, share in ((0.0, 1.0), (radius * 0.55, 0.78), (radius * 0.95, 0.9))]
    nat.Shell().loft(rings, "berry_red", caps=("berry_red", "food_orange")).commit(p)
    for n in range(arms):
        out = sc.bearing(2 * pi * n / max(arms, 1))
        lift = 0.55 if n % 2 else 1.15
        base = centre + out * radius * 0.6 + UP * radius * 0.85
        sc.needle(base, base + (out + UP * lift).normalized() * radius * 1.35, radius * 0.45, "pink").commit(p)


def boulder(p, centre, size, seed, turn, colour):
    """One stone of the ring, turned and stood at `centre`."""
    points = nat.weld(nat.rock_points(size, seed, 7, depth=(0.95, 1.12), sink=0.24), 0.01)   # no needle faces
    spin = Matrix.Rotation(radians(turn), 3, "Z")
    nat.add_stone(p, [spin @ pt + Vector(centre) for pt in points], colour, top="fur_grey" if colour == ROCK else ROCK)


def _pebble(p, centre, radius, colour):
    sc.ball(Vector(centre), radius, (colour,), long=0.6).commit(p)


@piece("RockPool01")
def tide_pool():
    """A ring of rocks round clear water; through it a sandy floor, weed, an anemone and pebbles."""
    p = lib.Prop("NT_RockPool_01")
    basin = Basin(12, 7, (0.74, 0.59), 0.045, 0.2, (1.0, 0.97, 0.82, 0.57))
    basin.build(p, (ROCK, "fur_grey", DARK_ROCK), DRY)
    # (which corner of the outline, width, depth, height, turn)
    for n, (k, w, d, h, turn) in enumerate(((0.0, 0.36, 0.3, 0.23, 10), (1.9, 0.34, 0.3, 0.19, -35), (3.6, 0.48, 0.34, 0.28, 5),
                                            (5.8, 0.3, 0.27, 0.16, 40), (7.6, 0.42, 0.3, 0.2, 80), (9.9, 0.36, 0.3, 0.15, -20))):
        low, share = int(k), k - int(k)
        spot = basin.at(low, 0.83, 0.0).lerp(basin.at(low + 1, 0.83, 0.0), share)
        boulder(p, (spot.x, spot.y, 0.35 - 0.28), (w, d, h), 20 + n, turn, ROCK if n % 3 else DARK_ROCK)
    weed(p, (-0.19, 0.09, 0.04), 1, 4, 0.17, "corn_green")
    weed(p, (0.23, 0.13, 0.04), 2, 3, 0.14, "rust_dark")
    weed(p, (0.04, 0.2, 0.04), 5, 2, 0.12, "corn_green")
    anemone(p, (0.1, -0.11, 0.043), 0.065, 9)
    radius = 0.036
    _pebble(p, (-0.2, -0.13, 0.045 + radius * 0.4), radius, "fur_grey")
    basin.water(p, 0.14)
    return p


def limpet(p, centre, radius, seed):
    """A ribbed cone, low and a little off its middle."""
    shape = nat.outline(6, Random(seed), 0.06)
    shell = nat.Shell()
    ids = [shell.vert(pt) for pt in nat.ring(shape, centre[2], radius, centre=centre[:2])]
    top = shell.vert((centre[0] + radius * 0.15, centre[1], centre[2] + radius * 0.65))
    shell.face(ids, "horn_cream")
    for k in range(6):
        shell.face((ids[k], ids[(k + 1) % 6], top), "horn_cream" if k % 2 else "fabric_brown")
    shell.commit(p)


@piece("RockPool02")
def slab_pool():
    """A basin worn into one slab: limpets on the stone, an anemone under the water."""
    p = lib.Prop("NT_RockPool_02")
    basin = Basin(13, 23, (0.51, 0.365), 0.06, 0.19, (0.93, 1.0, 0.66, 0.42), rough=0.24, shift=(-0.06, 0.035))
    basin.crest = [max(0.165, z - 0.025 * (k % 3 == 1)) for k, z in enumerate(basin.crest)]
    basin.crest[9] = 0.2
    basin.build(p, (ROCK, "fur_grey", ROCK, DARK_ROCK), "laminate")
    # limpets on the flat between the basin's lip and the slab's edge: (corner of the outline, share of the radius, size)
    for n, (k, share, r) in enumerate(((8.5, 0.8, 0.042), (9.4, 0.82, 0.032), (10.2, 0.78, 0.026), (2.5, 0.8, 0.036), (4.6, 0.79, 0.03))):
        low, along = int(k), k - int(k)
        spot = basin.at(low, share, 0.0).lerp(basin.at(low + 1, share, 0.0), along)
        edge = basin.crest[low] * (1 - along) + basin.crest[(low + 1) % 13] * along
        z = edge - edge * 0.45 * (share - 0.66) / 0.34
        limpet(p, (spot.x, spot.y, z - r * 0.3), r, n)
    anemone(p, (-0.04, 0.02, 0.058), 0.042, 11)
    weed(p, (0.1, 0.04, 0.056), 9, 4, 0.11, "plant_green")
    _pebble(p, (0.05, -0.07, 0.07), 0.022, "tan")
    _pebble(p, (-0.11, -0.05, 0.068), 0.016, PALE_ROCK)
    basin.water(p, 0.145)
    _raise_to(p, 0.2)
    for bm in p.parts.values():             # the slab reaches further right than left: its middle goes to the origin
        for vert in bm.verts:
            vert.co.x -= 0.061
    return p


# ---- the shore ----------------------------------------------------------------------------------------------------------------------------

SURFACE = 0.14
# stations of the sand bed: (distance from the back edge, height, the line it wanders with, the colour from here to the next)
PROFILE = ((0.0, 0.30, None, DRY), (0.95, 0.23, "tide", WET), (1.5, 0.145, "edge", WET), (1.55, 0.105, "edge", SHALLOW),
           (2.3, 0.06, "deep", DEEP), (3.0, 0.02, None, DEEP))
# the water is a sheet at the surface: (distance, line) of its stations. Its landward edge lies on the face of the little step it
# laps, so that no end of the sheet lies over the sand's
SHEET = 0.006
SEA = 1.4995                                     # the skirt's outer face, a hair inside the sheet's edge
WATER_LINES = ((1.50625, "edge"), (1.61, "foam"), (3.0, None))


def _under(distance):
    """Where the sheet's underside is at a station: further out at the step, whose face slopes (0.05 out for 0.04 down)."""
    return distance + SHEET * 1.25 if distance < 1.55 else distance


def _wander(line, t):
    """How far a line of the shore lies from its place at share `t` of the piece's length: nothing at both ends."""
    if line is None or t in (0.0, 1.0):
        return 0.0
    a = 2 * pi * t
    edge = 0.15 * sin(a) + 0.08 * sin(2 * a) - 0.04 * sin(3 * a)
    waves = {"tide": -0.14 * sin(a) + 0.07 * sin(3 * a), "edge": edge, "deep": 0.1 * sin(2 * a) - 0.12 * sin(a),
             "foam": edge + 0.035 * sin(5 * a) + 0.025 * sin(2 * a)}
    return waves[line]


class Welded(nat.Shell):
    """A shell that gives one place one vertex, and drops what shrinks to nothing."""

    def __init__(self):
        super().__init__()
        self.known = {}

    def vert(self, point):
        key = tuple(round(c, 5) for c in point)
        if key not in self.known:
            self.known[key] = super().vert(point)
        return self.known[key]

    def face(self, indices, colour):
        unique = list(dict.fromkeys(indices))
        if len(unique) > 2:
            return super().face(unique, colour)
        return None


def _bed_solid(p, top, bed, colours, feet):
    """A closed solid between two grids of points, each a list of stations of the same number of columns. `colours` are
    (per station of the top, the rest); `feet` are the columns of the top that the bed has, in order."""
    shell = Welded()
    upper = [[shell.vert(pt) for pt in row] for row in top]
    lower = [[shell.vert(pt) for pt in row] for row in bed]
    tops, rest = colours
    last = len(upper[0]) - 1
    # floor and water bed are cut into triangles along the same diagonal, so that the one stays under the other
    for n, (a, b) in enumerate(zip(upper, upper[1:])):
        for k in range(last):
            shell.face((a[k], a[k + 1], b[k + 1]), tops[n])
            shell.face((a[k], b[k + 1], b[k]), tops[n])
    for a, b in zip(lower, lower[1:]):
        for k in range(len(a) - 1):
            shell.face((a[k], b[k + 1], a[k + 1]), rest)
            shell.face((a[k], b[k], b[k + 1]), rest)
    for n, (i, j) in enumerate(zip(feet, feet[1:])):
        shell.face(upper[0][i:j + 1] + [lower[0][n + 1], lower[0][n]], rest)
        shell.face(upper[-1][i:j + 1][::-1] + [lower[-1][n], lower[-1][n + 1]], rest)
    for k, low in ((0, 0), (last, -1)):
        shell.face([row[k] for row in upper] + [row[low] for row in lower][::-1], rest)
    shell.commit(p)


def _shore(p, place, columns, feet):
    """The sand and the water of a shore piece; `place(distance, shift, t)` is the floor point at share `t` of its length. `feet` are the columns that reach the bottom."""
    shares = [k / max(columns, 1) for k in range(columns + 1)]

    def row(distance, z, line):
        out = []
        for t in shares:
            x, y = place(distance, _wander(line, t), t)
            out.append(Vector((x, y, z)))
        return out
    _bed_solid(p, [row(d, z, line) for d, z, line, _ in PROFILE], [[row(d, 0.0, None)[k] for k in feet] for d in (0.0, 3.0)],
               ([c for *_, c in PROFILE[:-1]], DRY), feet)
    _bed_solid(p, [row(d, SURFACE, line) for d, line in WATER_LINES], [row(_under(d), SURFACE - SHEET, line) for d, line in WATER_LINES],
               ((FOAM, WATER), WATER), range(columns + 1))


def _skirt(p, outer, inner):
    """A see-through wall 6 mm thick along a sea side, between its `outer` and `inner` lines (plans, from one end to the other),
    its foot 0.1 mm into the floor, which rises inward, and its head against the water sheet."""
    (far, low), (near, high) = ((d, z) for d, z, _, _ in PROFILE[-2:])
    rise = (low - high) / max(near - far, 0.01)
    feet, heads = [], []
    for line, inset in ((outer, 1.5 - SEA), (inner[::-1], 1.5 - SEA + SHEET)):
        for x, y in line:
            feet.append(Vector((x, y, PROFILE[-1][1] + rise * inset - 0.0001)))
            heads.append(Vector((x, y, SURFACE - SHEET)))
    nat.Shell().loft([feet, heads], WATER).commit(p)


def _straight_place(distance, shift, t):
    return -1.5 + 3.0 * t, 1.5 - distance - shift


def _corner_place(distance, shift, t):
    """A quarter turn round the back left corner: round near the land, square at the piece's edge."""
    if distance >= 3.0:
        return (-1.5 + 6.0 * t, -1.5) if t <= 0.5 else (1.5, -1.5 + 6.0 * (t - 0.5))
    reach = distance + shift
    if t <= 0.0:
        return -1.5, 1.5 - reach
    if t >= 1.0:
        return -1.5 + reach, 1.5
    power = 1.0 if distance < 2.0 else 2.0 / 2.8
    a = t * pi / 2
    return -1.5 + reach * sin(a) ** power, 1.5 - reach * cos(a) ** power


@piece("Shore_Straight01")
def shore_straight():
    """Dry sand at the back, wet sand, a wavy foam line and shallow water getting deeper to the front."""
    p = lib.Prop("NT_Shore_Straight_01")
    _shore(p, _straight_place, 6, (0, 6))
    _skirt(p, ((-1.5, -SEA), (1.5, -SEA)), ((-1.5, -SEA + SHEET), (1.5, -SEA + SHEET)))
    return p


@piece("Shore_Corner01")
def shore_corner():
    """The outer corner of the shore: the same cross-section turned through 90 degrees, water to the front and the right."""
    p = lib.Prop("NT_Shore_Corner_01")
    _shore(p, _corner_place, 6, (0, 3, 6))
    _skirt(p, ((-1.5, -SEA), (SEA, -SEA), (SEA, 1.5)), ((-1.5, -SEA + SHEET), (SEA - SHEET, -SEA + SHEET), (SEA - SHEET, 1.5)))
    return p


# ---- beaver dam -------------------------------------------------------------------------------------------------------------------------
# the front (-Y) is downstream, where the sticks are; the mud is packed on the upstream side

# the mud's cross-section, downstream to upstream: (y, z)
BANK = ((-0.42, 0.0), (-0.3, 0.13), (-0.12, 0.27), (0.06, 0.4), (0.24, 0.45), (0.48, 0.3), (0.7, 0.0))
DAM_HEIGHT = 0.9
# the cross-section where two pieces of dam join: the same from both sides, so that an end piece turned round fits the other end
JOINT = ((-0.56, 0.0), (-0.38, 0.18), (-0.18, 0.36), (0.0, 0.45), (0.18, 0.36), (0.38, 0.18), (0.56, 0.0))


def _bank_point(rng, row, x, tall, wide, end):
    """One point of the bank's cross-section (row `row`) at x: inside the ends it is shaken, at a full-height end it is JOINT's."""
    y, z = JOINT[row] if end and tall >= 1.0 else BANK[row]
    shake, slip = 1.0, 0.0
    if not end:
        shake = rng.uniform(0.7, 1.2)
        spread = 1.0 if z <= 0 else 0.6
        slip = rng.uniform(-0.09, 0.09) * spread
    keel = 0.0015 if tall < 0.1 and row == 2 else 0.0                # off the line of its neighbours: no needle in the cap
    return Vector((x, max(-0.7, min(0.7, y * wide + slip)), z * tall * shake + keel))


def mud_bank(p, stations):
    """The packed mud: the cross-section carried along x, lumpy and uneven at its edges between the ends. `stations` are
    (x, height share, width share)."""
    rng = Random(5)
    rings = []
    for n, (x, tall, wide) in enumerate(stations):
        end = n in (0, len(stations) - 1)
        rings.append([_bank_point(rng, row, x, tall, wide, end) for row in range(len(BANK))])
    nat.Shell().loft(rings, lambda band, k: EARTH if (3 * band + 5 * k) % 11 == 4 else MUD, caps=(MUD, MUD)).commit(p)


class Pile:
    """Sticks laid one on another over what is already there."""

    def __init__(self, p, seed):
        self.p = p
        self.rng = Random(seed)

    def support(self, x, y):
        """The height of what lies under (x, y)."""
        best = 0.0
        for bm in self.p.parts.values():
            hit = BVHTree.FromBMesh(bm).ray_cast(Vector((x, y, 3.0)), DOWN)[0]
            if hit is not None:
                best = max(best, hit.z)
        return best

    def add(self, a, b, radius, look):
        """A stick from `a` (broken off) to `b` (gnawed to a blunt, uneven cone as long as the stick is thick). `look` is
        (bark, gnawed wood, broken wood). A long stick bends a little to one side."""
        a, b = Vector(a), Vector(b)
        way = (b - a).normalized()
        across = way.cross(UP)
        across = across.normalized() if across.length > 1e-6 else Vector((1, 0, 0))
        over = way.cross(across)
        sides = 5 if radius > 0.03 else 4
        turn = self.rng.uniform(0, 2 * pi)
        long = (b - a).length
        neck = b - way * min(radius * 2.0, long * 0.2)
        stations = [(a, radius), (neck, radius * 0.85)]
        if long > 1.0:
            bend = across * self.rng.choice((-1, 1)) * self.rng.uniform(0.03, 0.06)
            stations.insert(1, (a.lerp(neck, 0.5) + bend, radius * 0.94))
        shell = nat.Shell()
        rings = []
        for n, (at, r) in enumerate(stations):
            ring = []
            for k in range(sides):
                angle = turn + 2 * pi * k / sides
                ragged = way * self.rng.uniform(-0.6, 0.6) * r if n == 0 else Vector()
                ring.append(shell.vert(at + ragged + (across * cos(angle) + over * sin(angle)) * r))
            rings.append(ring)
        tip = shell.vert(b + (across * cos(turn) + over * sin(turn)) * radius * 0.4)
        for k in range(sides):
            j = (k + 1) % sides
            for low, high in zip(rings, rings[1:]):
                shell.face((low[k], low[j], high[j], high[k]), look[0])
            shell.face((tip, rings[-1][k], rings[-1][j]), look[1])
        shell.face(rings[0][::-1], look[2])
        for vert in shell.verts:
            vert.z = max(vert.z, 0.0)
        shell.commit(self.p)

    def place(self, a, b, radius, look):
        """A stick between `a` and `b`, gnawed at one end or the other."""
        if self.rng.random() < 0.5:
            a, b = b, a
        self.add(a, b, radius, look)

    def rest(self, x, y, azimuth, long, radius, look, hold=0.6):
        """Lay a stick across (x, y): it comes down until two places of it, one each side of its middle, are held. `hold` is how
        much of its radius stays above what holds it: less presses it in. False if it would stand too high there."""
        out = sc.bearing(azimuth)
        samples = []
        for n in range(11):
            s = n / 10
            at = Vector((x, y, 0)) + out * (s - 0.5) * long
            under = self.support(at.x, at.y)
            samples.append((s, under + radius * (hold if under else 0.5)))
        low, high = _bridge(samples)
        if max(low, high) + radius > DAM_HEIGHT - 0.14:
            return False
        start = Vector((x, y, 0)) - out * long / 2
        self.place(start + UP * max(low, radius * 0.5), start + out * long + UP * max(high, radius * 0.5), radius, look)
        return True

    def lean(self, foot_x, foot_y, top_x, top_y, radius, look):
        """A stick with its foot on the ground downstream and its upper end lying on the dam."""
        top = min(self.support(top_x, top_y) + radius * 0.7, DAM_HEIGHT - 0.2)
        self.place((foot_x, foot_y, radius * 0.6), (top_x, top_y, top), radius, look)


def _bridge(samples):
    """The heights at both ends of the straight stick that rests on `samples` (share, height): the edge of their upper hull
    that passes under the middle."""
    hull = []
    for s, z in samples:
        while len(hull) > 1 and (hull[-1][0] - hull[-2][0]) * (z - hull[-2][1]) >= (hull[-1][1] - hull[-2][1]) * (s - hull[-2][0]):
            hull.pop()
        hull.append((s, z))
    (s0, z0), (s1, z1) = next(((a, b) for a, b in zip(hull, hull[1:]) if b[0] >= 0.5), (hull[-2], hull[-1]))
    slope = (z1 - z0) / max(s1 - s0, 1e-6)
    return z0 - slope * s0, z0 + slope * (1 - s0)


# pale peeled and bark sticks in turn: (bark, gnawed wood, broken wood)
FRESH = (("laminate", "cream", "laminate"), ("bark", "laminate", "laminate"), ("laminate", "cream", "laminate"),
         ("bark", "laminate", "laminate"), ("laminate", "cream", "laminate"), ("wood_dark", "laminate", "laminate"))
WORN_STICKS = (("wood_grey", "hair_grey", "dead_wood"), ("dead_wood", "wood_grey", "wood_grey"), ("bark", "dead_wood", "dead_wood"),
               ("wood_grey", "hair_grey", "dead_wood"), ("bark", "dead_wood", "wood_grey"))


def _thickness(rng, n):
    """A radius of 1.5 to 5 cm, every third one a thick limb."""
    return rng.uniform(0.038, 0.05) if n % 3 == 0 else rng.uniform(0.022, 0.038)


def _leaners(pile, count, spread, looks):
    """Sticks up the downstream face, side by side along the dam, slanting one way and the other."""
    rng = pile.rng
    left, right = spread
    for n in range(count):
        x = left + (right - left) * (n + 0.5) / max(count, 1)
        run = (1 if n % 2 else -1) * rng.uniform(0.15, 0.5)
        foot_x = max(left + 0.06, min(right - 0.06, x - run / 2))
        top_x = max(left + 0.06, min(right - 0.06, x + run / 2))
        pile.lean(foot_x, rng.uniform(-0.68, -0.56), top_x, rng.uniform(-0.14, 0.08), _thickness(rng, n), looks[n % len(looks)])


def _lay(pile, count, spread, looks, lengths, across, hold=0.6):
    """Sticks lying within 35 degrees of the dam's length, between x = spread[0] and spread[1] and y = across[0] and across[1]."""
    rng = pile.rng
    left, right = spread
    for n in range(count):
        azimuth = radians((1 if n % 2 else -1) * rng.uniform(4, 34))
        long = min(rng.uniform(*lengths), (right - left - 0.12) / max(cos(azimuth), 0.5))
        half_x, half_y = long * abs(cos(azimuth)) / 2, long * abs(sin(azimuth)) / 2
        x = left + (right - left) * ((n * 0.618) % 1.0)
        x = max(left + half_x + 0.05, min(right - half_x - 0.05, x))
        radius = _thickness(rng, n)
        for _ in range(8):                   # where the heap is already full height, another place across it
            y = max(-0.64 + half_y, min(0.64 - half_y, rng.uniform(*across)))
            if pile.rest(x, y, azimuth, long, radius, looks[n % len(looks)], hold):
                break


def _jab(pile, places, looks):
    """A few sticks pushed into the mud that poke up out of it: (x, y of the foot, x, y, z of the tip)."""
    for n, (x, y, tip_x, tip_y, tip_z) in enumerate(places):
        pile.add((x, y, 0.2), (tip_x, tip_y, tip_z), 0.024 + 0.008 * (n % 2), looks[n % len(looks)])


@piece("BeaverDam01")
def beaver_dam():
    """Peeled and brown sticks heaped along the dam and up its downstream face, mud packed behind them; both ends butt."""
    p = lib.Prop("NT_BeaverDam_01")
    mud_bank(p, [(-1.5 + 0.375 * n, 1.0, 1.0) for n in range(9)])
    pile = Pile(p, 11)
    _lay(pile, 6, (-1.5, 1.5), FRESH, (0.9, 2.0), (0.12, 0.55), hold=0.35)
    _lay(pile, 8, (-1.5, 1.5), FRESH, (0.8, 1.9), (-0.45, -0.15))
    _leaners(pile, 17, (-1.5, 1.5), FRESH[1:] + FRESH[:1])
    _lay(pile, 14, (-1.5, 1.5), FRESH, (0.5, 1.5), (-0.4, 0.12))
    _jab(pile, ((-0.75, 0.12, -1.05, -0.2, 0.74), (0.2, 0.15, 0.42, -0.12, 0.9), (0.85, 0.2, 0.66, 0.5, 0.72)), FRESH)
    return p


@piece("BeaverDam02")
def broken_dam():
    """A broken end: the mud runs out on the right, its sticks grey and water-worn."""
    p = lib.Prop("NT_BeaverDam_02")
    mud_bank(p, ((-0.9, 1.0, 1.0), (-0.6, 0.98, 1.0), (-0.3, 0.9, 0.98), (0.0, 0.75, 0.92), (0.3, 0.55, 0.84),
                 (0.6, 0.3, 0.7), (0.9, 0.05, 0.4)))
    pile = Pile(p, 29)
    _lay(pile, 4, (-0.9, 0.6), WORN_STICKS, (0.6, 1.3), (0.1, 0.5), hold=0.35)
    _lay(pile, 5, (-0.9, 0.7), WORN_STICKS, (0.6, 1.4), (-0.45, -0.15))
    _leaners(pile, 9, (-0.9, 0.6), WORN_STICKS)
    _lay(pile, 6, (-0.9, 0.75), WORN_STICKS, (0.5, 1.0), (-0.4, 0.1))
    _jab(pile, ((-0.5, 0.1, -0.72, -0.2, 0.7), (0.05, 0.1, 0.45, -0.25, 0.6)), WORN_STICKS)
    pile.rest(0.6, -0.3, 0.45, 0.5, 0.03, WORN_STICKS[0])
    pile.rest(0.55, 0.3, -0.6, 0.55, 0.025, WORN_STICKS[1])
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Nature")
