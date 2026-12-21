"""Shared shapes for the food models: faces gathered per palette colour, option groups, and food gone off.

A model is a function that draws on a Food; `draw` turns it into a props_lib.Prop (which contents.py finishes and exports), keeping the model's real
size. Option choices (toppings, Fresh and Rotten) are separate meshes, made by `finish_options` after Prop.finish()."""
import math
from random import Random

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon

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
TOPPING = "Topping"                                                # the option group of what goes on top
GONE_OFF = {CRUST: BROWN, DOUGH: TAN, CREAM: TAN, BROWN: DARK, YELLOW: DRIED, BANANA: BROWN, GOLD: BROWN, ORANGE: RUST, TAN: BROWN,
            RED: SPOILT, BERRY: SPOILT, BARN: SPOILT, PINK: TAN, MEAT: BROWN, RUST: DARK, GREEN: OLIVE, LEAF: "dirt",
            GRASS: OLIVE, STEM: DRIED, BLADE: DRIED, HEART: "straw", CHEESE: DRIED, "cheese_rind": BROWN,
            "apple_green": OLIVE, "apple_yellow": DRIED, "lemon": DRIED, "pear_green": OLIVE, "grape_green": OLIVE,
            "corn_cob": DRIED, "lettuce_heart": "straw", "fabric_grey": OLIVE, "label_white": TAN}

GREEN_MOULD = ("siding_green", "fabric_green")
WHITE_MOULD = (PAPER, "siding_green")
BLUE_MOULD = ("siding_blue", "fabric_green")
BRUISE = (BROWN, DARK)


class Food:
    """Faces gathered per palette colour. Each face is a list of points running counter-clockwise seen from outside."""

    def __init__(self):
        self.faces = {}
        self.matrix = Matrix.Identity(4)
        self.choices = []                                    # (group, choice, default, none, Food)
        self.parts = []                                      # (role, pivot, axis, limit, rest, Food): moving parts

    def face(self, colour, pts):
        self.faces.setdefault(colour, []).append([self.matrix @ V(p) for p in pts])

    def two_sided(self, colour, pts, back=None):
        """A thin sheet seen from both sides: the back stands a hair behind, so the two are never welded into one face."""
        for i in range(1, len(pts) - 1):
            tri = [V(pts[0]), V(pts[i]), V(pts[i + 1])]
            behind = (tri[1] - tri[0]).cross(tri[2] - tri[0]).normalized() * -0.0007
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
        """A flat round mark lying just off a surface."""
        normal = V(normal).normalized()
        u = normal.orthogonal().normalized()
        w = normal.cross(u)
        c = V(at) + normal * lift
        self.face(colour, [c + (u * math.cos(TAU * k / n) + w * math.sin(TAU * k / n)) * r for k in range(n)])

    # ----- groups
    def option(self, group, choice, build, default=False, none=None):
        other = Food()
        build(other)
        self.choices.append((group, choice, default, none, other))

    def part(self, role, pivot, axis, limit, rest, build):
        other = Food()
        build(other)
        self.parts.append((role, V(pivot), axis, limit, rest, other))

    def condition(self, build, sag=0.12, mould=4, bruise=2, spore=GREEN_MOULD, seed=1):
        """Draw `build` as the Fresh choice of a Condition group, and again gone off as the Rotten one."""
        self.option("Condition", "Fresh", build, default=True)
        self.option("Condition", "Rotten", _rotten(build, sag, mould, bruise, spore, seed))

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


def _bounds(pts):
    lo = V([min(p[i] for p in pts) for i in range(3)])
    hi = V([max(p[i] for p in pts) for i in range(3)])
    return lo, hi


def _rotten(build, sag, mould, bruise, spore, seed):
    def make(q):
        build(q)
        lo, hi = _bounds(q.points())
        mid, size = (lo + hi) / 2, max(hi - lo)
        lean = Random(seed).uniform(0, TAU)

        def slump(p):
            side = ((p.x - mid.x) * math.cos(lean) + (p.y - mid.y) * math.sin(lean)) / size
            drop = 1.0 - sag * min(max(0.5 + side * 1.6, 0.0), 1.0)
            return V((p.x, p.y, lo.z + (p.z - lo.z) * drop))

        faces = {}
        for colour, polys in q.faces.items():
            for poly in polys:
                off = _blotch(sum(poly, V()) / len(poly), seed, 9.0 / size) > 0.15
                new = GONE_OFF.get(colour, colour) if off else colour
                faces.setdefault(new, []).append([slump(p) for p in poly])
        q.faces = faces
        _grow(q, mould, bruise, spore, seed)
    return make


def _tree(q):
    verts, polys = [], []
    for faces in q.faces.values():
        for f in faces:
            polys.append(list(range(len(verts), len(verts) + len(f))))
            verts.extend(f)
    return BVHTree.FromPolygons(verts, polys)


def _grow(q, mould, bruise, spore, seed):
    """Bruises and mould patches lying on whatever the upper surface is."""
    tree = _tree(q)
    lo, hi = _bounds(q.points())
    mid, size = (lo + hi) / 2, max(hi - lo)
    rng = Random(seed + 7)
    wanted = [(BRUISE, 0.12, 0.0009)] * bruise + [(spore, 0.092, 0.0016)] * mould
    placed = []
    for colours, share, lift in wanted:
        for _ in range(30):
            turn, rise = rng.uniform(0, TAU), rng.uniform(0.25, 1.0)
            out = V((math.cos(turn) * (1 - rise * 0.5), math.sin(turn) * (1 - rise * 0.5) - 0.25, rise)).normalized()
            aim = mid + V((rng.uniform(-0.3, 0.3) * (hi.x - lo.x), rng.uniform(-0.3, 0.3) * (hi.y - lo.y), 0))
            hit, normal, _, _ = tree.ray_cast(aim + out * size * 2, -out)
            clear = hit is not None and normal.dot(out) > 0.2 and hit.z > lo.z + (hi.z - lo.z) * 0.15
            if clear and all((hit - other).length > size * 0.16 for other in placed):
                placed.append(hit)
                _patch(q, tree, hit, normal, size * share * rng.uniform(0.75, 1.1), colours, lift * max(size / 0.1, 0.6), rng)
                break


def _patch(q, tree, centre, normal, radius, colours, lift, rng):
    """A rounded two-tone patch that follows the surface it lies on."""
    u = normal.orthogonal().normalized()
    w = normal.cross(u)
    n = 9

    def settle(angle, reach, height):
        for shrink in (1.0, 0.7, 0.45, 0.2):
            offset = (u * math.cos(angle) + w * math.sin(angle)) * reach * shrink
            point, _, _, _ = tree.ray_cast(centre + offset + normal * radius, -normal, radius * 2)
            if point is not None and abs((point - centre).dot(normal)) < reach * 0.7:
                return point + normal * height
        return centre + normal * height

    reach = [radius * rng.uniform(0.85, 1.15) for _ in range(n)]
    outer = [settle(TAU * k / n, reach[k], lift * 0.5) for k in range(n)]
    inner = [settle(TAU * k / n, reach[k] * 0.55, lift) for k in range(n)]
    top = centre + normal * lift * 1.4
    for k in range(n):
        j = (k + 1) % n
        for colour, pts in ((colours[0], [outer[k], outer[j], inner[j], inner[k]]), (colours[1], [inner[k], inner[j], top])):
            pts = _distinct(pts)
            if len(pts) > 2:
                q.face(colour, pts)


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
        bm.faces.new([bm.verts.new((0.004 * math.cos(-TAU * k / 6), 0.004 * math.sin(-TAU * k / 6), 0.0002)) for k in range(6)])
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
        meshes = []
        for colour, bm in parts.items():
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
            meshes.append(common.new_mesh_object(f"{node}_{colour}", bm, coll, colour, flat=True))
        obj = common.join(meshes, node)
        obj["option_group"], obj["option"], obj["option_default"], obj["option_order"] = group, choice, default, order
        if none:
            obj["option_none"] = none
