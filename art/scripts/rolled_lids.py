"""Eyelids of an eye that stands a little out of the side of the head (pet_lids: the farm animals and the fox).

A lid is a piece of a surface of revolution about the line its bone turns on, which lies deep in the head behind the eye: turning, the lid slides along itself,
close over the eyeball and a fixed upper lid, as a real one does. Open, it is rolled up into the head above the eye.

Shut, it is a low mound over the eye. Its upper edge runs into the head, a skirt closes the gap round the rest of it. It is cut along the edges of the head's own
flat faces and each piece has the colour of the face under it and is lit as that face is (custom normals), so that mainly the lash line, low on it, shows.

e["roll"], from the animal's drawing: deep, how far behind the eye's seat the line lies (cm); turn, the degrees that shut it; back, cm it is set back besides
while open (it comes forward as "ahead" does, see pet_lids); sunk, how far the lash line lies towards the lid's own edge (1: on it; 0, if not said: as LINE has
it). Three more, for an eye the head falls away behind, where the lid would come out beside the eye before it is over it: out, how far outward of its place
the line lies (cm; the lid then turns further, close over the top of the eye); gap, how far the lid clears the eye besides CLEAR (cm); plain, the whole lid
has the fur's colour, where scraps of a marking at its edge would show as splinters on its way."""

import math

import pet_lids

CM = 0.01
CLEAR = 0.05                   # how far the lid stands off the eyeball, as a share of the eye's half height
# the columns, as shares of the half width of the eye with its rim, and how far each comes down, of the half height: just round the rim, an octagon
COLUMNS = ((-1.12, 0.36), (-0.96, 0.46), (-0.70, 0.76), (-0.41, 1.02), (0.0, 1.03), (0.41, 1.02), (0.70, 0.76), (0.96, 0.46), (1.12, 0.36))
LINE = ((0.21, 0.0), (0.35, 0.11), (0.60, 0.14), (0.78, 0.16), (0.86, 0.17), (0.78, 0.16), (0.60, 0.14), (0.35, 0.11), (0.21, 0.0))      # the lash line at each: how low, how wide (its ends are points)
MIDDLE = 0.5                   # the one line between the lash line and the top, of the way up
TOP = 1.6                      # the highest an eye or its fixed lid is looked for, of the half height
BROW = 0.8                     # below this, of the half height, the lid passes over all that stands out; above it, it comes out of a fixed lid as out of the skin
OVER = 0.06                    # how far the lid goes past them, of the half height
WELD = 0.03                    # points of the shut lid closer than this share of the half height are one, so that none of its triangles is a sliver
UNDER = 0.1                    # cm: how far an edge goes under the head's skin
STEPS = 12                     # places looked at between two columns


def _raise(values, i, t, short, least=0.5):
    """Bring the line between the values i and i + 1 up by `short` at the share t of the way: at the outer of the two, or the inner one where the outer has less
    than `least` of a say in it."""
    right = i >= len(values) // 2
    if ((t if right else 1 - t) > least) == right:
        values[i + 1] += short / t
    else:
        values[i] += short / (1 - t)


class Roll:
    """The shape of one shut lid, in cm from the eye's seat: x across, z up, o out of the head. eyes: what it has to pass over; heads: the skin of the
    left side and of the right one mirrored, whose bent faces differ a little; all as trees."""

    def __init__(self, at, n, side, e, heads, eyes):
        self.at, self.n, self.side, self.up, self.heads, self.eyes = at, n, side, n.cross(side), heads, eyes
        rim = e.get("rim", 0.35)
        self.wide, self.high, self.deep = e["w"] + rim, e["h"] + rim, e["roll"]["deep"]
        self.sunk = e["roll"].get("sunk", 0.0)
        self.gap = e["roll"].get("gap", 0.0)
        self.x = [x * self.wide for x, _ in COLUMNS]
        self.low = [-z * self.high for _, z in COLUMNS]
        self.standing = [(i, k / STEPS, *seen) for i, (a, b) in enumerate(zip(self.x, self.x[1:])) for k in range(STEPS + 1)
                         for seen in self._standing(a + (b - a) * k / STEPS)]
        self.standing.sort(key=lambda place: min(place[1], 1.0 - place[1]))          # what lies on a column first: it says what that column needs itself
        self.radius = self._radii()
        self.lines = self._lines()
        self.lift = [0.0] * len(self.x)
        self.lift = self._lifts()
        self._clear_the_flats()

    def place(self, x, z, o):
        return self.at + (self.side * x + self.up * z + self.n * o) * CM

    def out(self, trees, x, z):
        """How far out of the seat the furthest of the surfaces lies there, or None."""
        hits = [tree.ray_cast(self.place(x, z, 8.0), -self.n, 0.16)[0] for tree in trees]
        return max(((hit - self.at).dot(self.n) / CM for hit in hits if hit is not None), default=None)

    def _standing(self, x):
        """[(z, how far out)] of what stands out of the skin at x: the eye with its rim, and a fixed upper lid."""
        out = []
        for k in range(-40, 41):
            z = TOP * self.high * k / 40
            eye = self.out(self.eyes, x, z)
            if eye is not None and eye > self.skin(x, z):
                out.append((z, eye))
        return out

    def skin(self, x, z):
        """How far out the head lies there, on the side where it lies deeper; well in past its edge."""
        depths = [self.out([head], x, z) for head in self.heads]
        return min(-0.5 * self.high if depth is None else depth for depth in depths)

    def _radii(self):
        """The radius at each column: just under the skin, then raised until the lid stands clear of the eye and bulges nowhere inwards."""
        gap = CLEAR * self.high + self.gap
        samples = [(i, t, math.hypot(z, out + self.deep)) for i, t, z, out in self.standing if z < BROW * self.high]
        radii = [max([r + gap for i, t, r in samples if i + t == k] + [self.deep + self.skin(x, 0.5 * self.low[k]) - UNDER]) for k, x in enumerate(self.x)]
        for _ in range(60):
            for i, t, r in samples:
                short = r + gap - radii[i] * (1 - t) - radii[i + 1] * t
                if short > 0.0:
                    _raise(radii, i, t, short, 0.25)          # the outer one, so that the middle stays low
            for i in range(1, len(radii) - 1):
                t = (self.x[i] - self.x[i - 1]) / (self.x[i + 1] - self.x[i - 1])
                radii[i] = max(radii[i], radii[i - 1] * (1 - t) + radii[i + 1] * t)
        return radii

    def _lines(self):
        """The lid's five lines from the lower edge up, as the height of each column: its edge, the lash line's two, one between, the top, which goes over
        the eye and its fixed lid as far as they reach on the way to the columns beside it."""
        low = [((edge * self.sunk - z * (1.0 - self.sunk)) * self.high, wide * self.high) for (z, wide), (_, edge) in zip(LINE, ((x, -down) for x, down in COLUMNS))]
        top = [max((z for i, t, z, _ in self.standing if abs(i + t - k) < 1), default=0.0) + OVER * self.high for k in range(len(self.x))]
        lash = [z + wide for z, wide in low]
        return [self.low, [z for z, _ in low], lash, [a + (b - a) * MIDDLE for a, b in zip(lash, top)], top]

    def _between(self, x):
        i = max(k for k in range(len(self.x) - 1) if k == 0 or self.x[k] <= x)
        t = (x - self.x[i]) / (self.x[i + 1] - self.x[i])
        return lambda values: values[i] + (values[i + 1] - values[i]) * t

    def lid(self, x, z):
        """How far out the shut lid's surface lies at (x, z)."""
        at = self._between(x)
        radius, middle, top = at(self.radius), at(self.lines[3]), at(self.lines[4])
        return math.sqrt(radius * radius - z * z) - self.deep + at(self.lift) * max(0.0, min(1.0, (z - middle) / (top - middle)))

    def flat(self, x, z):
        """How far out the lid lies there as it is built, with straight faces from line to line."""
        at = self._between(x)
        heights = sorted(at(line) for line in self.lines)
        z = max(heights[0], min(heights[-1], z))
        low, high = next((a, b) for a, b in zip(heights, heights[1:]) if z <= b)
        share = (z - low) / (high - low) if high > low else 0.0
        return self.lid(x, low) * (1 - share) + self.lid(x, high) * share

    def _clear_the_flats(self):
        """Raise the lid where its flat faces, which lie a little inside the round surface, would let the eye through."""
        for _ in range(20):
            for i, t, z, out in self.standing:
                short = out + 1.2 * CLEAR * self.high + self.gap - self.flat(self.x[i] * (1 - t) + self.x[i + 1] * t, z)
                if short > 0.0 and self.low[4] < z:
                    _raise(self.radius, i, t, short)

    def _lifts(self):
        """How far the top of each column leaves the surface of revolution to run into the head: down to the skin, unless the eye is in the way."""
        lifts = [self.skin(x, z) - UNDER - self.lid(x, z) for x, z in zip(self.x, self.lines[4])]
        for _ in range(60):
            for i, t, z, out in self.standing:
                middle, top = (v[i] * (1 - t) + v[i + 1] * t for v in self.lines[3:])
                share = min(1.0, (z - middle) / (top - middle))
                short = out + 0.5 * CLEAR * self.high + self.gap - self.lid(self.x[i] * (1 - t) + self.x[i + 1] * t, z) - share * (lifts[i] * (1 - t) + lifts[i + 1] * t)
                if short > 0.0 and share > 0.0 and z >= BROW * self.high:
                    _raise(lifts, i, t, short / share)
                elif short > 0.0 and share > 0.0:                     # here the surface of revolution clears the eye by itself
                    lifts[i:i + 2] = (max(v, min(0.0, v + short / share)) for v in lifts[i:i + 2])
        return lifts

    def grid(self):
        return [list(zip(self.x, line)) for line in self.lines]

    def cells(self):
        """(row, corners) of each cell of the shut lid, anticlockwise as the eye is looked at; row 0 is the lid, row 1 the lash line, as pet_lids._colours has them."""
        lines = self.grid()
        for j, (lower, upper) in enumerate(zip(lines, lines[1:])):
            for i in range(len(lower) - 1):
                yield (1 if j == 1 else 0), [lower[i], lower[i + 1], upper[i + 1], upper[i]]


def _faces(mesh, at, n):
    """The faces of the head round the eye, flat neighbors of one colour as one, split into triangles: (corners, the whole face's normal, palette colour)."""
    import bmesh
    import common
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(0.1), verts=bm.verts[:], edges=bm.edges[:], delimit={"UV"})
    bm.normal_update()
    whole, uv = bm.faces.layers.float_vector.new("whole"), bm.loops.layers.uv.active
    for f in bm.faces:
        f[whole] = f.normal
    bmesh.ops.triangulate(bm, faces=bm.faces[:])          # each keeps the layer's value
    out = [([v.co.copy() for v in f.verts], f[whole].copy(), common.PALETTE[common.swatch_of_uv(*f.loops[0][uv].uv)][0]) for f in bm.faces
           if f[whole].dot(n) > 0.1 and min(((v.co - at).length for v in f.verts)) < 0.5]
    bm.free()
    return out


class _Skin:
    """The head's faces round one eye, flat as the eye is looked at."""

    def __init__(self, roll, faces):
        self.roll = roll
        self.flat = [([self.across(c) for c in corners], normal, colour) for corners, normal, colour in faces
                     if any((c - roll.at).dot(roll.n) > -roll.deep * CM for c in corners)]

    def across(self, point):
        return (point - self.roll.at).dot(self.roll.side) / CM, (point - self.roll.at).dot(self.roll.up) / CM

    def beside(self, x, z):
        """(normal, colour) of the face at (x, z), or of the nearest one past the head's edge."""
        def away(face):
            return max(0.0, *(-pet_lids._inside((x, z), a, b) / math.dist(a, b) for a, b in zip(face, face[1:] + face[:1])))
        return min(self.flat, key=lambda f: away(f[0]))[1:]


def _outline(roll, skin):
    """Every edge the shut lid is cut along, as (points as (x, z), pairs of them): its own lines and columns first, then the edges of the head's flat faces."""
    points, edges = [], []

    def run(corners, closed):
        first = len(points)
        points.extend(corners)
        edges.extend((first + i, first + i + 1) for i in range(len(corners) - 1))
        if closed:
            edges.append((len(points) - 1, first))

    lines = roll.grid()
    for line in [*lines, *zip(*lines)]:
        run(line, False)
    cells = [cell for _, cell in roll.cells()]
    for face, *_ in skin.flat:
        if any(pet_lids._area(pet_lids._clipped(face, cell) or [(0.0, 0.0)]) > 1e-3 for cell in cells):
            run(face, True)
    return points, edges


def _front(bm, roll, skin):
    """The shut lid's own faces; returns {face: (row, normal, colour)}. All its edges are cut into one net of triangles, so that neighbors share whole edges."""
    from mathutils import Vector
    from mathutils.geometry import delaunay_2d_cdt
    points, edges = _outline(roll, skin)
    points, _, triangles, *_ = delaunay_2d_cdt([Vector(p) for p in points], edges, [], 0, WELD * roll.high)
    cells, verts, faces = list(roll.cells()), {}, {}
    for corners in triangles:
        middle = tuple(sum(points[i][k] for i in corners) / 3 for k in range(2))
        row = next((row for row, cell in cells if all(pet_lids._inside(middle, a, b) >= 0 for a, b in zip(cell, cell[1:] + cell[:1]))), None)
        if row is None:                                      # outside the lid
            continue
        for i in corners:
            if i not in verts:
                verts[i] = bm.verts.new(roll.place(*points[i], roll.flat(*points[i])))
        if pet_lids._area([points[i] for i in corners]) < 0.0:
            corners = corners[::-1]
        faces[bm.faces.new([verts[i] for i in corners])] = row, *skin.beside(*middle)
    return faces


def _skirt(bm, roll, skin, faces):
    """Close the gap between the lid's edge and the head, straight back from the edge to just under the skin."""
    feet = {}

    def foot(v):
        if v not in feet:
            deep = (v.co - roll.at).dot(roll.n) / CM - roll.skin(*skin.across(v.co)) + UNDER
            feet[v] = bm.verts.new(v.co - roll.n * max(deep, 0.0) * CM) if deep > UNDER else None
        return feet[v]

    edge = [(faces[face][0], loop.vert, loop.link_loop_next.vert) for face in faces for loop in face.loops if len(loop.edge.link_faces) == 1]
    for row, a, b in edge:
        corners = [b, a, *(f for f in (foot(a), foot(b)) if f)]
        if len(corners) > 2:
            faces[bm.faces.new(corners)] = row, *skin.beside(*skin.across((a.co + b.co) / 2))


def _shut(bm, roll, skin):
    """The whole lid as it looks shut; returns {face: (row, normal, colour)}."""
    faces = _front(bm, roll, skin)
    _skirt(bm, roll, skin, faces)
    for v in [v for v in bm.verts if not v.link_faces]:
        bm.verts.remove(v)
    return faces


def _tree(mesh, mirrored):
    from mathutils.bvhtree import BVHTree
    mesh.calc_loop_triangles()
    return BVHTree.FromPolygons([pet_lids._mirror(v.co) if mirrored else v.co for v in mesh.vertices], [t.vertices[:] for t in mesh.loop_triangles])


def _light(me, looks):
    """Give each face of me its own normal, at all its corners."""
    for poly in me.polygons:
        poly.use_smooth = True
    me.normals_split_custom_set([looks[poly.index][:] for poly in me.polygons for _ in poly.loop_indices])


def _colour(face, lash, plain=None):
    row, _, colour = face
    return lash if row else plain or colour


def _open(bm, roll, skin, opened, turned):
    """The whole lid as it lies open, made shut and moved by `opened`, its normals turned by `turned`; returns each face's (row, normal, colour)."""
    faces = _shut(bm, roll, skin)
    bm.faces.index_update()
    for v in bm.verts:
        v.co = opened(v.co)
    return [(row, turned(normal), colour) for row, normal, colour in (faces[face] for face in bm.faces)]


def make(ctx, seats, e, fur, eyeballs):
    """The pair of lids, one shape and its mirror image, half way between the left eye's seat and the right one's mirrored; eyeballs: the parts they pass over."""
    from mathutils import Matrix
    how = e["roll"]
    head = pet_lids._head(ctx)[0]
    where = {s: (at, n) for s, at, n in seats}
    at = (where[1][0] + pet_lids._mirror(where[-1][0])) / 2
    n = (where[1][1] + pet_lids._mirror(where[-1][1])).normalized()
    side, _ = pet_lids._axes(n)
    roll = Roll(at, n, side, e, [_tree(head, flip) for flip in (False, True)], [_tree(o.data, flip) for o in eyeballs for flip in (False, True)])
    skin = _Skin(roll, _faces(head, at, n))
    lash, plain = pet_lids._lash(fur[1], e), fur[1] if how.get("plain") else None
    undone = Matrix.Rotation(math.radians(-how["turn"]), 3, side)
    out = n * how.get("out", 0.0) * CM
    hinge, back = at - n * roll.deep * CM + out, n * how["back"] * CM
    for s, name in pet_lids.NAMES.items():
        turns = (lambda v: v) if s > 0 else pet_lids._mirror
        made = []

        def build(bm, s=s, turns=turns, made=made):
            import bmesh
            made.extend(_open(bm, roll, skin, lambda p: turns(hinge - back + undone @ (p - hinge)), lambda normal: turns(undone @ normal)))
            if s < 0:
                bmesh.ops.reverse_faces(bm, faces=bm.faces[:])

        pet_lids.lid_bone(ctx.rig, name, turns(hinge - back), turns(at - back + out), turns(n))
        pet_lids._note(ctx.rig, how["turn"], how["back"] * CM, "ahead")
        obj = ctx.make(name, build, lambda _centre, _normal, left=iter(made): _colour(next(left), lash, plain), [name], sub=0, smooth=False)
        _light(obj.data, [normal for _, normal, _ in made])
