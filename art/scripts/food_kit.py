"""Shared shapes for the food models: faces gathered per palette colour, option groups, and food gone off.

A model is a function that draws on a Food; `draw` turns it into a props_lib.Prop (which contents.py finishes and exports), keeping the model's real
size. Option choices (toppings, Fresh and Rotten) are separate meshes, made by `finish_options` after Prop.finish()."""
import math
from contextlib import contextmanager
from random import Random

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform, tessellate_polygon

import common
import props_lib

TAU = math.tau
V = Vector

CRUST = "crust"
DOUGH = "dough"
CREAM = "cream"
BROWN = "fabric_brown"
DARK = "dark_brown"
BARK = "bark"
BLACK = "black"
WHITE = "paint_white"
PAPER = "paper"
LABEL_WHITE = "label_white"
LABEL_BLUE = "label_blue"
LABEL_RED = "label_red"
RED = "cloth_red"
BERRY = "berry_red"
BARN = "roof_red"
PINK = "fabric_pink"
YELLOW = "paint_yellow"
BANANA = "banana_yellow"
GOLD = "golden"
ORANGE = "food_orange"
TAN = "tan"
HORN = "horn_cream"
MEAT = "meat_red"
RUST = "rust"
GREEN = "plant_green"
LEAF = "leaf_dark"
GRASS = "grass"
STEM = "corn_green"
BLADE = "corn_leaf"
HEART = "lettuce_heart"
METAL = "metal_galv"
STEEL = "metal_dark"
CHEESE = "cheese_cut"
TRAY = "porcelain"

# what each colour of food turns into when it goes off (colours not listed, trays and tins among them, keep theirs)
DRIED, SPOILT, OLIVE = "fabric_mustard", "rust_dark", "mould"      # what yellows, reds and greens turn
KETCHUP, SAUCE_CHEESE, CHILI, BEAN = "berry_red", "food_orange", "rust_dark", "meat_red"        # sauces
TOPPING = "Topping"
SINK = 0.0009                                                      # how far a mark's edge goes into what carries it
GONE_OFF = {CRUST: BROWN, DOUGH: TAN, CREAM: TAN, BROWN: DARK, YELLOW: DRIED, BANANA: BROWN, GOLD: BROWN, ORANGE: RUST, TAN: BROWN,
            RED: SPOILT, BERRY: SPOILT, BARN: SPOILT, PINK: TAN, MEAT: BROWN, RUST: DARK, GREEN: OLIVE, LEAF: "dirt",
            GRASS: OLIVE, "fabric_green": OLIVE, "siding_green": "dirt", STEM: DRIED, BLADE: DRIED, HEART: "straw", CHEESE: DRIED, "cheese_rind": BROWN,
            "apple_green": OLIVE, "apple_yellow": DRIED, "lemon": DRIED, "pear_green": OLIVE, "grape_green": OLIVE,
            "corn_cob": DRIED, "lettuce_heart": "straw", "fabric_grey": OLIVE, "label_white": TAN}

GREEN_MOULD = ("siding_green", "fabric_green")
WHITE_MOULD = (PAPER, "siding_green")
BLUE_MOULD = ("siding_blue", "fabric_green")
BRUISE = (BROWN, DARK)


class Food:
    """Faces gathered per palette colour. Each face is a list of points running counter-clockwise seen from outside."""

    def __init__(self):
        self.plain = set()                                        # ids of the faces of dishes and tools
        self.faces = {}
        self.matrix = Matrix.Identity(4)
        self.choices = []                                    # (group, choice, default, none, Food)
        self.parts = []                                      # (role, pivot, axis, limit, rest, Food): moving parts

    def face(self, colour, pts):
        self.faces.setdefault(colour, []).append([self.matrix @ V(p) for p in pts])

    def put(self, colour, pts):
        """A face given in the drawing's coordinates, whatever moved() is in force."""
        self.faces.setdefault(colour, []).append([V(p) for p in pts])

    def two_sided(self, colour, pts, back=None):
        """A thin sheet seen from both sides: the back stands a hair behind, so the two are never welded into one face."""
        for i in range(1, len(pts) - 1):
            tri = [V(pts[0]), V(pts[i]), V(pts[i + 1])]
            behind = (tri[1] - tri[0]).cross(tri[2] - tri[0]).normalized() * -0.0006
            self.face(colour, tri)
            self.face(back or colour, [p + behind for p in tri[::-1]])

    # ----- moving the pen
    def moved(self, at=(0, 0, 0), turn=0.0, tilt=0.0, roll=0.0, scale=1.0):
        """A context in which everything drawn is scaled, rolled about X, tilted about Y, turned about Z and then moved (degrees)."""
        return _Moved(self, Matrix.Translation(V(at)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Rotation(math.radians(tilt), 4, "Y")
                      @ Matrix.Rotation(math.radians(roll), 4, "X") @ Matrix.Scale(scale, 4))

    # ----- solids
    def loft(self, paint, rings, bottom=True, top=True):
        """Skin rings that run counter-clockwise about the direction they advance in. paint may be fn(band, column)."""
        pick = paint if callable(paint) else _flat(paint)
        n = len(rings[0])
        for i, (a, b) in enumerate(zip(rings, rings[1:])):
            for k in range(n):
                quad = _distinct([a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]])
                if len(quad) > 2:
                    self.face(pick(i, k), quad)
        if bottom:
            self.face(pick(0, 0), rings[0][::-1])
        if top:
            self.face(pick(len(rings) - 2, 0), rings[-1])

    def lathe(self, paint, profile, n=12, at=(0, 0, 0), sx=1.0, sy=1.0, wave=None, phase=0.0, bottom=True, top=True):
        """profile: (z, radius) pairs going up the outside. wave(band, column) scales a ring's radius."""
        rings = []
        for i, (z, r) in enumerate(profile):
            ring = []
            for k in range(n):
                a = TAU * k / n + phase
                s = r * (wave(i, k) if wave else 1.0)
                ring.append(V((at[0] + sx * s * math.cos(a), at[1] + sy * s * math.sin(a), at[2] + z)))
            rings.append(ring)
        self.loft(paint, rings, bottom, top)

    def ball(self, colour, at, r, n=8, rings=3, squash=1.0):
        profile = []
        for i in range(rings + 2):
            a = math.pi * i / (rings + 1)
            profile.append((-r * squash * math.cos(a), max(r * math.sin(a), 0.00002)))
        self.lathe(colour, profile, n=n, at=at, bottom=False, top=False)

    def ico(self, colour, at, r, sub=1, scale=(1, 1, 1), turn=0.0):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
        m = Matrix.Translation(V(at)) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Diagonal((*scale, 1.0)) @ Matrix.Rotation(turn * 1.7, 4, "X")
        for f in bm.faces:
            self.face(colour, [m @ v.co for v in f.verts])
        bm.free()

    def prism(self, colour, poly, z0, z1, side=None):
        """A counter-clockwise outline in XY (it may be concave) pushed from z0 to z1."""
        lo = [V((x, y, z0)) for x, y in poly]
        hi = [V((x, y, z1)) for x, y in poly]
        n = len(poly)
        for k in range(n):
            self.face(side or colour, [lo[k], lo[(k + 1) % n], hi[(k + 1) % n], hi[k]])
        for a, b, c in tessellate_polygon([[V((x, y, 0)) for x, y in poly]]):
            if (lo[b] - lo[a]).cross(lo[c] - lo[a]).z < 0:
                b, c = c, b
            self.face(colour, [hi[a], hi[b], hi[c]])
            self.face(colour, [lo[a], lo[c], lo[b]])

    def box(self, colour, at, size, turn=0.0, taper=1.0):
        hx, hy, hz = (s / 2 for s in size)
        rings = []
        for z, s in ((-hz, 1.0), (hz, taper)):
            rings.append([V((x * s, y * s, z)) for x, y in ((-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy))])
        with self.moved(at=at, turn=turn):
            self.loft(colour, rings)

    def tube(self, paint, path, radii, n=6, bottom=True, top=True):
        """A round tube along a polyline."""
        rings = []
        side = None
        for i, p in enumerate(path):
            t = (V(path[min(i + 1, len(path) - 1)]) - V(path[max(i - 1, 0)])).normalized()
            side = t.orthogonal().normalized() if side is None else (side - t * side.dot(t)).normalized()
            up = t.cross(side)
            rings.append([V(p) + (side * math.cos(TAU * k / n) + up * math.sin(TAU * k / n)) * radii[i] for k in range(n)])
        self.loft(paint, rings, bottom, top)

    def leaf(self, colour, base, tip, width, fold=0.25, thick=0.0012):
        """A folded leaf: two halves about a midrib, with a flat underside."""
        base, tip = V(base), V(tip)
        side = (tip - base).cross(V((0, 0, 1))).normalized() * width / 2
        mid = base.lerp(tip, 0.45)
        rib = mid + V((0, 0, width * fold))
        left, right = mid - side, mid + side
        down = V((0, 0, -thick))
        for tri in ((base, right, rib), (rib, right, tip), (base, rib, left), (left, rib, tip)):
            self.face(colour, list(tri))
        for tri in ((base, rib + down, right), (rib + down, tip, right), (base, left, rib + down), (left, tip, rib + down)):
            self.face(colour, list(tri))

    def disc(self, colour, at, normal, r, n=6, lift=0.0004):
        """A round mark on a surface: its rim sunk a millimetre into it, its middle standing `lift` proud (and no less than half a millimetre)."""
        normal = (self.matrix.to_3x3() @ V(normal)).normalized()
        c = self.matrix @ V(at)
        if self.faces:
            hit, facing, _, _ = self.tree().find_nearest(c, 0.008)
            if hit is not None:
                c, normal = hit, facing if facing.dot(normal) > 0.3 else normal
        u = normal.orthogonal().normalized()
        w = normal.cross(u)
        rim = [c - normal * SINK + (u * math.cos(TAU * k / n) + w * math.sin(TAU * k / n)) * r for k in range(n)]
        crown = c + normal * max(lift, 0.0005)
        for k in range(n):
            self.put(colour, [rim[k], rim[(k + 1) % n], crown])

    def snap(self, point, reach=0.008):
        """The point of what is drawn so far nearest to `point`, or `point` itself when nothing is that close."""
        if not self.faces:
            return V(point)
        hit = self.tree().find_nearest(self.matrix @ V(point), reach)[0]
        return self.matrix.inverted() @ hit if hit is not None else V(point)

    def rest(self, build, floor=0.0):
        """Draws build(food) lifted or dropped until its lowest point stands on `floor`."""
        other = Food()
        build(other)
        drop = V((0, 0, floor - min(p.z for p in other.points())))
        for colour, faces in other.faces.items():
            for face in faces:
                self.face(colour, [p + drop for p in face])

    @contextmanager
    def dish(self):
        """What the food is served on or cut with: rot and speckles leave it alone."""
        before = {colour: len(faces) for colour, faces in self.faces.items()}
        try:
            yield
        finally:
            for colour, faces in self.faces.items():
                self.plain.update(id(face) for face in faces[before.get(colour, 0):])

    def paint(self, colour, outline, view="front"):
        """A marking that is part of the surface, with no height: the faces seen from the front (or from the top) are cut along the convex
        `outline` ((x, z) from the front, (x, y) from the top) and what is inside takes `colour`."""
        look = _VIEWS[view]
        shift = (self.matrix.translation[look.along], self.matrix.translation[look.across])       # markings are moved, never turned
        outline = [(u + shift[0], v + shift[1]) for u, v in outline]
        if _area_signed(outline) < 0:
            outline = outline[::-1]
        tree = self.tree()
        marked = []
        for key, faces in self.faces.items():
            kept = []
            for face in faces:
                cut = _cut_face(face, outline, look, tree)
                if cut is None:
                    kept.append(face)
                    continue
                inside, outside = cut
                marked.append((id(face) in self.plain, inside))
                kept.extend(outside)
                if id(face) in self.plain:
                    self.plain.update(id(part) for part in outside)
            self.faces[key] = kept
        for plain, inside in marked:
            self.faces.setdefault(colour, []).append(inside)
            if plain:
                self.plain.add(id(inside))

    def spot(self, colour, at, r, dent=0.0):
        """A round mark in the surface itself: the face nearest to `at` is cut up round a spot of `colour`, with no height; `dent`
        sinks the middle of it."""
        point = self.matrix @ V(at)
        faces = [(colour_, i, face) for colour_, group in self.faces.items() for i, face in enumerate(group)]
        verts, polys = [], []
        for _, _, face in faces:
            polys.append(list(range(len(verts), len(verts) + len(face))))
            verts.extend(face)
        hit, normal, index, _ = BVHTree.FromPolygons(verts, polys).find_nearest(point)
        old, i, face = faces[index]
        middle = sum(face, V()) / len(face)
        room = min(_from_edge(middle, a, b) for a, b in zip(face, face[1:] + face[:1]))
        centre = hit
        for _ in range(8):                                   # pull the spot in from the edges until it has room
            if min(_from_edge(centre, a, b) for a, b in zip(face, face[1:] + face[:1])) >= min(r, room * 0.7):
                break
            centre = centre.lerp(middle, 0.3)
        r = min(r, 0.9 * min(_from_edge(centre, a, b) for a, b in zip(face, face[1:] + face[:1])))
        n = len(face)
        corners = [centre + (p - centre).normalized() * r for p in face]
        mids = [centre + ((face[k] + face[(k + 1) % n]) / 2 - centre).normalized() * r for k in range(n)]
        del self.faces[old][i]
        ring = []
        for k in range(n):
            j = (k + 1) % n
            for part in ((face[k], mids[k], corners[k]), (face[k], face[j], mids[k]), (face[j], corners[j], mids[k])):
                self.put(old, list(part))
            ring += [corners[k], mids[k]]
        sunk = centre - normal * dent
        for k, p in enumerate(ring):
            self.put(colour, [p, ring[(k + 1) % len(ring)], sunk])

    def paint_end(self, colour, x, outline):
        """paint() for a flat cut end facing along X at `x`: a (y, z) outline."""
        self.paint(colour, outline, "right" if x > 0 else "left")

    def decal(self, colour, outline):
        """A label printed on the front: see paint()."""
        self.paint(colour, outline)

    def clumps(self, colour, count, radius, seed, balls=4):
        """Fuzzy tufts of mould: little clusters of balls half sunk into what faces up."""
        tree = self.tree()
        lo, hi = _bounds(self.points())
        rng = Random(seed)
        placed = 0
        for _ in range(count * 30):
            if placed == count:
                return
            x, y = rng.uniform(lo.x, hi.x), rng.uniform(lo.y, hi.y)
            hit, normal, _, _ = tree.ray_cast(V((x, y, hi.z + 0.1)), V((0, 0, -1)))
            if hit is None or normal.z < 0.4:
                continue
            placed += 1
            self.ico(colour, hit, radius, scale=(1, 1, 0.75), turn=rng.uniform(0, TAU))
            for i in range(balls - 1):
                a = TAU * i / (balls - 1) + rng.uniform(-0.5, 0.5)
                near = tree.find_nearest(hit + V((math.cos(a), math.sin(a), 0)) * radius * 1.1)[0]
                self.ico(colour, near, radius * rng.uniform(0.45, 0.7), turn=a)

    def freckle(self, colour, count, radius, seed, rise=(0.2, 1.0)):
        """Patches of another colour lying on what has been drawn so far: skin spots, browning, flour."""
        tree = _tree(self)
        lo, hi = _bounds(self.points())
        mid, size = (lo + hi) / 2, max(hi - lo)
        rng = Random(seed)
        placed = []
        for _ in range(count * 40):
            if len(placed) == count:
                break
            turn, up = rng.uniform(0, TAU), rng.uniform(*rise)
            flat = math.sqrt(max(1.0 - up * up, 0.0))
            out = V((math.cos(turn) * flat, math.sin(turn) * flat - 0.3, up)).normalized()
            aim = mid + V((rng.uniform(-0.35, 0.35) * (hi.x - lo.x), rng.uniform(-0.35, 0.35) * (hi.y - lo.y), 0))
            hit, normal, _, _ = tree.ray_cast(aim + out * size * 2, -out)
            if hit is not None and normal.dot(out) > 0.35 and all((hit - other).length > radius * 2.2 for other in placed):
                placed.append(hit)
                _patch(self, tree, hit, normal, radius * rng.uniform(0.75, 1.2), (colour, colour), 0.0006, rng, n=6)

    # ----- groups
    def option(self, group, choice, build, default=False, none=None):
        other = Food()
        build(other)
        self.choices.append((group, choice, default, none, other))

    def part(self, role, pivot, axis, limit, rest, build):
        other = Food()
        build(other)
        self.parts.append((role, V(pivot), axis, limit, rest, other))

    def condition(self, build, blotch=-0.2, sag=0.12, mould=4, bruise=2, spore=GREEN_MOULD, seed=1, shape=1.0, planes=False, warp=None, rigid=False):
        """Draw `build` as the Fresh choice of a Condition group, and again gone off as the Rotten one: shrunken, wrinkled, bent and caved
        in by `shape` (0 where a topping has to go on lying on it), dulled in patches and furred with mould. `planes` keeps the faces whole
        `warp(point)` replaces the slumping with a shape of the model's own and `rigid` moves standing pieces (candles) whole."""
        self.option("Condition", "Fresh", build, default=True)
        self.option("Condition", "Rotten", _rotten(build, sag, mould, bruise, spore, seed, blotch, shape, warp, (planes, rigid)))

    def tree(self):
        """What can be lain on: this drawing and, when a choice is built over one, the drawing under it."""
        under = getattr(self, "under", None)
        return _tree(self, under) if under else _tree(self)

    def points(self):
        return [p for faces in self.faces.values() for f in faces for p in f]


class _Moved:
    def __init__(self, food, matrix):
        self.food, self.matrix, self.before = food, matrix, None

    def __enter__(self):
        self.before = self.food.matrix
        self.food.matrix = self.before @ self.matrix

    def __exit__(self, *exc):
        self.food.matrix = self.before


def _flat(colour):
    return lambda _i, _k: colour


def _distinct(quad):
    return [p for j, p in enumerate(quad) if all((V(p) - V(q)).length > 1e-6 for q in quad[:j])]


# ===== Gone off ================================================================================================
def _blotch(point, seed, scale):
    """A smooth, repeatable value in -1..1 over space, so colours change in patches."""
    rng = Random(seed)
    total = 0.0
    for _ in range(3):
        axis = V((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))).normalized()
        total += math.sin(point.dot(axis) * scale * rng.uniform(0.7, 1.4) + rng.uniform(0, TAU))
    return total / 3


class _View:
    """Which way a marking is looked at: `across` is the second axis of its outline, `depth` the axis of the line of sight, `toward` its sign."""

    def __init__(self, across, depth, toward, along=0):
        self.along, self.across, self.depth, self.toward = along, across, depth, toward

    def flat(self, p):
        return p[self.along], p[self.across]

    def seen(self, point, tree):
        """Whether nothing drawn lies between the eye and `point`."""
        origin, direction = V(point), V((0, 0, 0))
        origin[self.depth] = self.toward
        direction[self.depth] = -self.toward
        hit = tree.ray_cast(origin, direction)[0]
        return hit is not None and abs(hit[self.depth] - point[self.depth]) < 0.0002


_VIEWS = {"front": _View(2, 1, -1.0), "back": _View(2, 1, 1.0), "top": _View(1, 2, 1.0), "bottom": _View(1, 2, -1.0), "left": _View(2, 0, -1.0, along=1), "right": _View(2, 0, 1.0, along=1)}


def _from_edge(p, a, b):
    way = b - a
    if way.length < 1e-9:
        return (p - a).length
    return (p - (a + way * max(0.0, min(1.0, (p - a).dot(way) / way.length_squared)))).length


def _area_signed(poly):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1])) / 2


def _split(points, flats, a, b):
    """A polygon (its points and their flat coordinates) cut by the line a-b: (the part to its left, the part to its right)."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    side = [dx * (v - a[1]) - dy * (u - a[0]) for u, v in flats]
    left, right = [], []
    for i, p in enumerate(points):
        j = (i + 1) % len(points)
        if side[i] >= -1e-12:
            left.append((p, flats[i]))
        if side[i] <= 1e-12:
            right.append((p, flats[i]))
        if side[i] * side[j] < -1e-24:
            t = side[i] / (side[i] - side[j])
            q = p.lerp(points[j], t)
            flat = (flats[i][0] + (flats[j][0] - flats[i][0]) * t, flats[i][1] + (flats[j][1] - flats[i][1]) * t)
            left.append((q, flat))
            right.append((q, flat))
    return left, right


def _cut_face(face, outline, look, tree):
    """(the part of `face` inside `outline`, the pieces outside it), or None where the marking does not touch what is seen of it."""
    normal = (face[1] - face[0]).cross(face[2] - face[0])
    if len(face) > 3:
        normal += (face[2] - face[0]).cross(face[3] - face[0])
    if normal.length < 1e-12 or normal.normalized()[look.depth] * look.toward < 0.2:
        return None
    points, flats = list(face), [look.flat(p) for p in face]
    outside = []
    for a, b in zip(outline, outline[1:] + outline[:1]):
        left, right = _split(points, flats, a, b)
        if len(right) > 2 and abs(_area_signed([f for _, f in right])) > 1e-8:
            outside.append([p for p, _ in right])
        if len(left) < 3:
            return None
        points, flats = [p for p, _ in left], [f for _, f in left]
    if abs(_area_signed(flats)) < 1e-7 or not look.seen(sum(points, V((0, 0, 0))) / len(points), tree):
        return None
    return points, outside


def _bounds(pts):
    lo = V([min(p[i] for p in pts) for i in range(3)])
    hi = V([max(p[i] for p in pts) for i in range(3)])
    return lo, hi


def _rotten(build, sag, mould, bruise, spore, seed, blotch, shape, warp, how):
    def make(q):
        build(q)
        _wither(q, sag, seed, blotch, shape, warp, how)
        _grow(q, mould, bruise, spore, seed)
    return make


def _wither(q, sag, seed, blotch, shape, warp, how):
    """Slumps, shrivels and dulls everything drawn that is not a dish."""
    planes, rigid = how
    food = [p for faces in q.faces.values() for f in faces if id(f) not in q.plain for p in f]
    lo, hi = _bounds(food)
    size = max(hi - lo)
    collapse = warp or _collapse(lo, hi, sag, seed, shape)
    small = _small_pieces(q, size * 0.36) if shape else set()
    loose = [(colour, poly) for colour, polys in q.faces.items() for poly in polys if id(poly) not in q.plain]
    carried = [(colour, part) for colour, poly in loose if id(poly) not in small
               for part in (_crumple(poly, size * 0.2) if shape and not planes else [poly])]
    follow = _Follow([part for _, part in carried], collapse, lo.z, planes)
    little = [(colour, poly) for colour, poly in loose if id(poly) in small]
    whole = _riders([poly for _, poly in little], follow) if rigid else {}
    moves = [(colour, part, collapse) for colour, part in carried] + [(colour, poly, whole.get(id(poly), follow)) for colour, poly in little]
    faces = {colour: [poly for poly in polys if id(poly) in q.plain] for colour, polys in q.faces.items()}
    plain = {id(poly) for polys in faces.values() for poly in polys}
    for colour, part, move in moves:
        off = _blotch(sum(part, V()) / len(part), seed, 9.0 / size) > blotch
        faces.setdefault(GONE_OFF.get(colour, colour) if off else colour, []).append([move(p) for p in part])
    q.faces, q.plain = {colour: polys for colour, polys in faces.items() if polys}, plain


def _riders(polys, follow):
    """For the polygons of pieces that stand up (over 8 mm tall, with whatever touches them): {id: a move that shifts the whole piece as
    its foot moves}."""
    groups = []
    for poly in polys:
        lo, hi = _bounds(poly)
        members = [poly]
        for other in [g for g in groups if all(lo[i] <= g[1][i] + 0.001 and g[0][i] <= hi[i] + 0.001 for i in range(3))]:
            groups.remove(other)
            lo, hi = _bounds([lo, hi, other[0], other[1]])
            members += other[2]
        groups.append((lo, hi, members))
    out = {}
    for lo, hi, members in groups:
        if hi.z - lo.z <= 0.008:
            continue
        foot = [p for poly in members for p in poly if p.z < lo.z + 0.002]
        anchor = sum(foot, V()) / len(foot)
        shift = follow(anchor) - anchor
        out.update({id(poly): lambda p, s=shift: p + s for poly in members})
    return out


def _small_pieces(q, limit):
    """The ids of the polygons of pieces smaller than `limit` (seeds, sprigs, stalks): they ride on the surface under them."""
    pieces = _pieces(q)
    small = [polys for polys in pieces if max(_extent(polys)) < limit]
    if len(small) == len(pieces):
        return set()
    return {id(poly) for polys in small for poly in polys}


def _extent(polys):
    lo, hi = _bounds([p for poly in polys for p in poly])
    return hi - lo


class _Follow:
    """Moves a point as the surface nearest to it moves, so what was touching that surface still is."""

    def __init__(self, parts, move, floor, tilt=False):
        self.floor, self.tilt = floor, tilt          # `tilt`: what rides turns with the face under it (faces kept whole)
        self.triangles = [(part[0], part[i], part[i + 1]) for part in parts for i in range(1, len(part) - 1)]
        self.move = move
        verts = [p for t in self.triangles for p in t]
        self.tree = BVHTree.FromPolygons(verts, [(i, i + 1, i + 2) for i in range(0, len(verts), 3)]) if verts else None

    def __call__(self, p):
        if self.tree is None:
            return self.move(p)
        point, _, index, _ = self.tree.find_nearest(p)
        a, b, c = self.triangles[index]
        on = p if self.tilt else point
        moved = barycentric_transform(on, a, b, c, *(self.move(v) for v in (a, b, c))) + (p - on)
        moved.z = max(moved.z, self.floor)
        return moved


def _crumple(poly, longest):
    """A face cut up wherever its edges are longer than `longest`, so that it has corners to wrinkle at. Neighbours cut the same edge alike."""
    ring = []
    for i, a in enumerate(poly):
        b = poly[(i + 1) % len(poly)]
        parts = max(math.ceil((b - a).length / longest), 1)
        ring += [a.lerp(b, k / parts) for k in range(parts)]
    if len(ring) == len(poly):
        return [poly]
    middle = sum(ring, V()) / len(ring)
    return [[ring[i], ring[(i + 1) % len(ring)], middle] for i in range(len(ring))]


def _collapse(lo, hi, sag, seed, shape):
    """Where a point of the fresh food ends up once it has gone off. The floor under it stays where it is."""
    mid, size = (lo + hi) / 2, max(hi - lo)
    height = max(hi.z - lo.z, 1e-6)
    lean = Random(seed).uniform(0, TAU)
    drop = max(sag, 0.2 * shape)

    def move(p):
        dx, dy = p.x - mid.x, p.y - mid.y
        lump = _blotch(p, seed + 3, 11.0 / size)
        spread = 1.0 - 0.09 * shape + 0.2 * shape * lump
        side = (dx * math.cos(lean) + dy * math.sin(lean)) / size
        up = (p.z - lo.z) / height
        cave = math.exp(-(dx * dx + dy * dy) / (0.28 * size) ** 2)
        down = 1.0 - drop * min(max(0.5 + side * 1.6, 0.0), 1.0) - 0.22 * shape * cave * up + 0.12 * shape * lump * up
        bend = shape * 0.13 * size * (4 * (dx / size) ** 2 - 0.35)
        return V((mid.x + dx * spread, mid.y + dy * spread + bend, lo.z + (p.z - lo.z) * down))

    return move


def _tree(*drawings):
    verts, polys = [], []
    for faces in (f for q in drawings for f in q.faces.values()):
        for f in faces:
            polys.append(list(range(len(verts), len(verts) + len(f))))
            verts.extend(f)
    return BVHTree.FromPolygons(verts, polys)


def _pieces(q):
    """The separate solids of a drawing, dishes left out: lists of polygons joined by shared corners."""
    polys = [poly for faces in q.faces.values() for poly in faces if id(poly) not in q.plain]
    owner = list(range(len(polys)))

    def find(i):
        while owner[i] != i:
            owner[i] = owner[owner[i]]
            i = owner[i]
        return i

    seen = {}
    for i, poly in enumerate(polys):
        for p in poly:
            key = (round(p.x, 4), round(p.y, 4), round(p.z, 4))
            if key in seen:
                owner[find(i)] = find(seen[key])
            else:
                seen[key] = i
    groups = {}
    for i, poly in enumerate(polys):
        groups.setdefault(find(i), []).append(poly)
    return list(groups.values())


def _solid(polys):
    verts, faces = [], []
    for poly in polys:
        faces.append(list(range(len(verts), len(verts) + len(poly))))
        verts.extend(poly)
    return BVHTree.FromPolygons(verts, faces)


def _grow(q, mould, bruise, spore, seed):
    """Bruises and mould patches, each lying on one piece of food where it faces upward."""
    whole = _tree(q)
    solids = [_solid(polys) for polys in _pieces(q)]
    food = [p for polys in _pieces(q) for p in polys]
    lo, hi = _bounds([p for poly in food for p in poly])
    mid, size = (lo + hi) / 2, max(hi - lo)
    rng = Random(seed + 7)
    wanted = [((BRUISE[(i + 1) % 2], BRUISE[(i + 1) % 2]), 0.13, 0.0003) for i in range(bruise)] + [((spore[1], spore[1]), 0.11, 0.0005)] * mould
    placed = []
    for colours, share, lift in wanted:
        for _ in range(60):
            turn, rise = rng.uniform(0, TAU), rng.uniform(0.25, 1.0)
            out = V((math.cos(turn) * (1 - rise * 0.5), math.sin(turn) * (1 - rise * 0.5) - 0.25, rise)).normalized()
            aim = mid + V((rng.uniform(-0.3, 0.3) * (hi.x - lo.x), rng.uniform(-0.3, 0.3) * (hi.y - lo.y), 0))
            hit, normal, _, _ = whole.ray_cast(aim + out * size * 2, -out)
            if not _room(hit, normal, out, placed, size * 0.16):
                continue
            tree = next((t for t in solids if (t.find_nearest(hit)[0] - hit).length < 1e-5), None)
            radius = size * share * rng.uniform(0.75, 1.1)
            if tree and _blot(q, tree, hit, normal, radius, colours, lift, rng):
                placed.append(hit)
                if colours[0] == spore[1]:
                    _fuzz(q, tree, hit, normal, radius, spore[0], rng)
                break


def _room(hit, normal, out, placed, apart):
    """Whether a ray landed squarely on something, clear of the patches already there."""
    return hit is not None and normal.dot(out) > 0.2 and all((hit - other).length > apart for other in placed)


def _blot(q, tree, hit, normal, radius, colours, lift, rng):
    """One patch, smaller if the full size will not lie there."""
    return any(_patch(q, tree, hit, normal, radius * s, colours, lift, rng, n=11) for s in (1.0, 0.65, 0.4))


def _fuzz(q, tree, centre, normal, radius, colour, rng):
    """The pale down round a mould patch: a few small ragged flecks just over its edge."""
    u = normal.orthogonal().normalized()
    w = normal.cross(u)
    for i in range(3):
        a = TAU * i / 3 + rng.uniform(-0.6, 0.6)
        near = tree.find_nearest(centre + (u * math.cos(a) + w * math.sin(a)) * radius * 0.85)
        if near[0] is not None:
            _patch(q, tree, near[0], near[1], radius * rng.uniform(0.35, 0.5), (colour, colour), 0.0008, rng, n=7)


def _patch(q, tree, centre, normal, radius, colours, lift, rng, n=9):
    """A rounded two-tone patch following the surface it lies on; nothing is drawn, and False returned, where that surface will not carry it."""
    u = normal.orthogonal().normalized()
    w = normal.cross(u)

    def settle(angle, reach, height):
        offset = (u * math.cos(angle) + w * math.sin(angle)) * reach
        point, facing, _, _ = tree.ray_cast(centre + offset + normal * radius, -normal, radius * 2)
        if point is None or facing.dot(normal) < 0.45 or abs((point - centre).dot(normal)) > reach * 0.6:
            return None
        return point + normal * height

    reach = [radius * rng.uniform(0.65, 1.25) for _ in range(n)]
    outer = [settle(TAU * k / n, reach[k], -SINK) for k in range(n)]
    inner = [settle(TAU * k / n, reach[k] * 0.55, lift) for k in range(n)]
    if None in outer or None in inner:
        return False
    # the middle of every outer edge must lie on the surface too, or the patch is stretched over a groove
    for k in range(n):
        middle = (outer[k] + outer[(k + 1) % n]) / 2
        if (tree.find_nearest(middle)[0] - middle).length > 0.0025:
            return False
    top = centre + normal * lift * 1.4
    for k in range(n):
        j = (k + 1) % n
        for colour, pts in ((colours[0], [outer[k], outer[j], inner[j], inner[k]]), (colours[1], [inner[k], inner[j], top])):
            pts = _distinct(pts)
            if len(pts) > 2:
                q.face(colour, pts)
    return True


# ===== Into a Prop =============================================================================================
def _fill(prop, food, move):
    for colour, polys in food.faces.items():
        bm = prop._bm(colour)
        for poly in polys:
            bm.faces.new([bm.verts.new(move(p)) for p in poly])


def _placing(food, fit):
    """The map from where a model was drawn to where it stands: origin on the floor at the centre of its base, sized to `fit` (x, y, z)."""
    pts = food.points()
    for _group, _choice, default, _none, other in food.choices:
        pts += other.points() if default else []
    for *_spec, other in food.parts:
        pts += other.points()
    lo, hi = _bounds(pts)
    scale = V((1, 1, 1))
    if fit:
        scale = V([fit[i] / (hi[i] - lo[i]) for i in range(3)])
    mid = V(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    return lambda p: V([(p[i] - mid[i]) * scale[i] for i in range(3)])


def draw(name, build, fit=None):
    """A Prop called `name` holding what build(food) draws."""
    food = Food()
    build(food)
    move = _placing(food, fit)
    prop = props_lib.Prop(name)
    _fill(prop, food, move)
    if not prop.parts:                                       # everything is a choice: the body is a mark under the food, on the floor
        first = next(iter(food.choices[0][4].faces))
        bm = prop._bm(first)
        bm.faces.new([bm.verts.new((0.0001 * math.cos(-TAU * k / 3), 0.0001 * math.sin(-TAU * k / 3), 0.0001)) for k in range(3)])
    for role, pivot, axis, limit, rest, other in food.parts:
        with prop.part(role, pivot=pivot, kind="hinge", axis=axis, limit=limit, rest=rest):
            _fill(prop, other, move)
    for group, choice, default, none, other in food.choices:
        held = props_lib.Prop(name)
        _fill(held, other, move)
        prop.__dict__.setdefault("choices", []).append((group, choice, default, none, held.parts))
    return prop


def finish_options(prop, coll):
    """Make the mesh of every choice of a finished prop, in its collection, with the custom properties common.describe reads."""
    for order, (group, choice, default, none, parts) in enumerate(prop.__dict__.get("choices", [])):
        node = f"{group}_{choice}".replace(" ", "_")
        old = bpy.data.objects.get(common.name_prefix() + node)
        if old is not None:                                  # the last model's: already exported, so only its name is wanted
            old.name = node + "__old"
            old.data.name = node + "__old"               # or the new mesh is numbered in the GLB
        meshes = []
        for colour, bm in parts.items():
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
            meshes.append(common.new_mesh_object(f"{node}_{colour}", bm, coll, colour, flat=True))
        obj = common.join(meshes, node)
        obj["option_group"], obj["option"], obj["option_default"], obj["option_order"] = group, choice, default, order
        if none:
            obj["option_none"] = none
