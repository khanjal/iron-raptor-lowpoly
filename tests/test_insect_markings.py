"""Markings on the insects and arachnids are colour in the surface: the same on both sides, in the same places, no spot or patch standing off the body
(as a piece of its own or as part of it), and every surface closed.

Reads the GLBs in the rest pose (standard library only). The last test makes bad models out of a good one and checks that they are caught.
"""
import json
import math
import sys
import unittest
from pathlib import Path

from tests import glbrig as g

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import paints  # noqa: E402

MODELS = ROOT / "site" / "models"
GROUP_TYPES = ("animals/insect", "animals/arachnid")

ONE_SIDED = 0.03            # how far apart (as a share of a colour's whole area) its left and right may be
ASYMMETRIC = {("GN_Cockroach_01", "rust_dark")}      # really one-sided: its right wing cover lies over its left one

SMALL = 0.3                 # a piece this big (share of the model) is a body part, not a marking
# lengths below are shares of the model's largest extent, so that a 8 mm mosquito and an 80 mm butterfly are held to the same look
THIN = 0.03                 # a marking built as a piece is a flat cone, block or plate no thicker than this
THICKEST = 0.0008           # metres: nor than this, however big the animal
STAND = 0.05                # and stands no further off the surface than this (a limb does)
RAISED = 0.012              # how far a colour inside a surface may stand above the other colours round it
PLACE = 0.012               # how far from its mirror image a colour may be
MISPLACED = 0.02            # the share of a colour's area that may have no mirror image
TOUCH = 0.00005             # metres
WELD = 0.000005             # metres: corners this close are one
SLIVER = 0.000001           # metres: a triangle thinner than this hides a T-junction
LIMBS = ("Leg_", "Shin_", "Antenna_")
# (model, colour, triangles): small thin parts that are real, not markings
ALLOWED = {("GN_JumpingSpider_01", "paint_white", 20),       # the white palps
           ("GN_Spider_01", "black", 10),                    # fangs
           ("GN_WolfSpider_01", "black", 10),
           ("GN_Ant_01", "rust_dark", 14),                   # jaws
           ("GN_Aphid_01", "leaf_dark", 8),                  # beak
           ("GN_Aphid_01", "black", 16),                     # cornicles
           ("GN_Caterpillar_01", "dark_brown", 8),           # true legs
           ("GN_Housefly_01", "black", 12)}                  # proboscis


def models():
    assets = json.loads((MODELS.parent / "manifest.json").read_text(encoding="utf-8"))["assets"]
    return [a["id"] for a in assets if a["type"].startswith(GROUP_TYPES)]


def triangles(model_id):
    """(bone name, three corners, swatch name) of every triangle."""
    names = [name for name, _ in paints.palette_entries()]
    doc, binary = g.read(MODELS / f"{model_id}.glb")
    bones = [doc["nodes"][j]["name"] for j in doc["skins"][0]["joints"]]
    for mesh in doc["meshes"]:
        for prim in mesh["primitives"]:
            at = prim["attributes"]
            position, uv, joints, weights = (g.accessor(doc, binary, at[a]) for a in ("POSITION", "TEXCOORD_0", "JOINTS_0", "WEIGHTS_0"))
            index = [i[0] for i in g.accessor(doc, binary, prim["indices"])]
            for k in range(0, len(index), 3):
                corners = index[k:k + 3]
                u, v = uv[corners[0]]
                bone = bones[joints[corners[0]][max(range(4), key=weights[corners[0]].__getitem__)]]
                yield bone, [position[i] for i in corners], names[int(u * paints.GRID) + paints.GRID * int(v * paints.GRID)]


def area(poly):
    total = (0.0, 0.0, 0.0)
    for i in range(1, len(poly) - 1):
        c = g.cross(g.sub(poly[i], poly[0]), g.sub(poly[i + 1], poly[0]))
        total = tuple(a + b for a, b in zip(total, c))
    return math.sqrt(g.dot(total, total)) / 2


def side_of(poly, sign):
    """The part of a polygon on the sign side of x = 0."""
    out = []
    for a, b in zip(poly, poly[1:] + poly[:1]):
        if a[0] * sign >= 0:
            out.append(a)
        if a[0] * b[0] < 0:
            t = a[0] / (a[0] - b[0])
            out.append(tuple(a[i] + (b[i] - a[i]) * t for i in range(3)))
    return out


def shells(tris):
    """(bone, [(corners, swatch)]) for each welded piece of one bone."""
    welded, faces, root = {}, [], []
    for bone, corners, swatch in tris:
        ids = []
        for p in corners:
            key = (bone,) + tuple(round(c, 6) for c in p)
            if key not in welded:
                welded[key] = len(root)
                root.append(len(root))
            ids.append(welded[key])
        faces.append((ids, bone, corners, swatch))

    def find(a):
        while root[a] != a:
            root[a] = root[root[a]]
            a = root[a]
        return a

    for ids, *_ in faces:
        root[find(ids[1])] = find(ids[0])
        root[find(ids[2])] = find(ids[0])
    out = {}
    for ids, bone, corners, swatch in faces:
        out.setdefault(find(ids[0]), (bone, []))[1].append((corners, swatch))
    return list(out.values())


def distance(p, tri):
    a, b, c = tri
    ab, ac, ap = g.sub(b, a), g.sub(c, a), g.sub(p, a)
    n = g.cross(ab, ac)
    nn = g.dot(n, n)
    if nn and g.dot(g.cross(ap, ac), n) >= 0 and g.dot(g.cross(ab, ap), n) >= 0 and g.dot(g.cross(ap, ac), n) + g.dot(g.cross(ab, ap), n) <= nn:
        return abs(g.dot(ap, n)) / math.sqrt(nn)
    best = math.inf
    for x, y in ((a, b), (b, c), (c, a)):
        d = g.sub(y, x)
        t = max(0.0, min(1.0, g.dot(g.sub(p, x), d) / (g.dot(d, d) or 1.0)))
        best = min(best, math.dist(p, [x[i] + d[i] * t for i in range(3)]))
    return best


def inside(p, faces):
    return sum(1 for tri, _ in faces if (t := g.hit(p, g.RAY, tri)) is not None and t > 0.0) % 2 == 1


def thickness(faces):
    """The least the piece measures across any of its own faces."""
    points = [p for tri, _ in faces for p in tri]
    best = math.inf
    for tri, _ in faces:
        n = g.cross(g.sub(tri[1], tri[0]), g.sub(tri[2], tri[0]))
        length = math.sqrt(g.dot(n, n))
        if length:
            along = [g.dot(p, n) / length for p in points]
            best = min(best, max(along) - min(along))
    return best


def box(faces):
    points = [p for tri, _ in faces for p in tri]
    return [min(c) for c in zip(*points)], [max(c) for c in zip(*points)]


def extent(pieces):
    boxes = [box(faces) for _, faces in pieces]
    return max(max(hi[k] for _, hi in boxes) - min(lo[k] for lo, _ in boxes) for k in range(3))


def small_thin(bone, faces, whole):
    lo, hi = box(faces)
    return (len({s for _, s in faces}) == 1 and not bone.startswith(LIMBS) and max(hi[k] - lo[k] for k in range(3)) <= SMALL * whole
            and thickness(faces) <= min(THIN * whole, THICKEST))


def host_of(pieces, i, whole):
    """The colour under piece i if it lies on the surface (sunk a little into it, or resting on it), else None."""
    lo, hi = box(pieces[i][1])
    boxes = [box(faces) for _, faces in pieces]
    near = [j for j, (a, b) in enumerate(boxes) if j != i and all(a[k] <= hi[k] + TOUCH and lo[k] <= b[k] + TOUCH for k in range(3))]
    under = [face for j in near for face in pieces[j][1]]
    points = list({p for tri, _ in pieces[i][1] for p in tri})
    gaps = [min((distance(p, tri) for tri, _ in under), default=math.inf) for p in points]
    sunk = [any(inside(p, pieces[j][1]) for j in near) for p in points]
    resting = any(distance(p, tri) < TOUCH for tri, _ in pieces[i][1] for face in under for p in face[0])
    touching = any(sunk) or resting or min(gaps) < TOUCH
    if not touching or any(gap > STAND * whole for gap, under_it in zip(gaps, sunk) if not under_it):
        return None
    middle = [(lo[k] + hi[k]) / 2 for k in range(3)]
    return min(under, key=lambda face: distance(middle, face[0]))[1]


def loose_markings(model_id, tris):
    """(swatch, triangles) of each small thin piece of its own colour sitting on the surface."""
    pieces = shells(tris)
    whole = extent(pieces)
    found = []
    for i, (bone, faces) in enumerate(pieces):
        if not small_thin(bone, faces, whole):
            continue
        swatch = faces[0][1]
        if host_of(pieces, i, whole) not in (None, swatch) and (model_id, swatch, len(faces)) not in ALLOWED:
            found.append((swatch, len(faces)))
    return found


def normal(tri):
    """(unit normal or None, area)."""
    n = g.cross(g.sub(tri[1], tri[0]), g.sub(tri[2], tri[0]))
    length = math.sqrt(g.dot(n, n))
    return (tuple(c / length for c in n), length / 2) if length > 1e-14 else (None, 0.0)


def middle_of(tri):
    return tuple(sum(p[k] for p in tri) / 3 for k in range(3))


def patches(faces):
    """The faces of one piece in runs of one colour joined edge to edge."""
    edges = {}
    for i, (tri, _) in enumerate(faces):
        ids = [tuple(round(c, 6) for c in p) for p in tri]
        for x, y in ((0, 1), (1, 2), (2, 0)):
            edges.setdefault(tuple(sorted((ids[x], ids[y]))), []).append(i)
    near = {}
    for shared in edges.values():
        for i in shared:
            near.setdefault(i, set()).update(j for j in shared if faces[j][1] == faces[i][1])
    seen = set()
    for first in range(len(faces)):
        if first in seen:
            continue
        patch, todo = [], [first]
        seen.add(first)
        while todo:
            i = todo.pop()
            patch.append(faces[i])
            for j in near[i] - seen:
                seen.add(j)
                todo.append(j)
        yield patch


def stands(tri, others):
    """How far the triangle's middle lies above the nearest face of another colour that looks much the same way (the surface around it)."""
    n, _ = normal(tri)
    if n is None:
        return 0.0
    c = middle_of(tri)
    alike = [(other, m) for other, m in others if g.dot(m, n) > 0.5]
    if not alike:
        return 0.0
    other, m = min(alike, key=lambda face: distance(c, face[0]))
    return g.dot(g.sub(c, other[0]), m)


def raised_markings(tris):
    """(bone, swatch, how far in mm) of each small patch of colour standing off the surface round it, though part of it."""
    pieces = shells(tris)
    whole = extent(pieces)
    found = []
    for bone, faces in pieces:
        if bone.startswith(LIMBS):
            continue
        total = sum(normal(tri)[1] for tri, _ in faces)
        for patch in patches(faces):
            swatch = patch[0][1]
            if sum(normal(tri)[1] for tri, _ in patch) > 0.25 * total:
                continue
            others = [(tri, normal(tri)[0]) for tri, s in faces if s != swatch and normal(tri)[0]]
            off = max(stands(tri, others) for tri, _ in patch)
            if off > RAISED * whole:
                found.append((bone, swatch, round(off * 1000, 2)))
    return found


def misplaced(model_id, tris):
    """swatch -> share of its area with nothing of its colour at the mirrored place."""
    place = PLACE * extent(shells(tris))
    colours = {}
    for _, corners, swatch in tris:
        colours.setdefault(swatch, []).append(corners)
    found = {}
    for swatch, mine in colours.items():
        if (model_id, swatch) in ASYMMETRIC:
            continue
        total = lost = 0.0
        for tri in mine:
            area_of = normal(tri)[1]
            c = middle_of(tri)
            total += area_of
            if all(distance((-c[0], c[1], c[2]), other) > place for other in mine):
                lost += area_of
        if lost > MISPLACED * total:
            found[swatch] = round(lost / total, 2)
    return found


def open_edges(tris):
    """(bone, edges left open, triangles thinner than a micrometre) of each piece, corners within 5 um welded."""
    found = []
    for bone, faces in shells(tris):
        points, edges, slivers = [], {}, 0
        for tri, _ in faces:
            ids = [welded(points, p) for p in tri]
            if len(set(ids)) < 3:
                continue
            a, b, c = (points[i] for i in ids)
            longest = max(math.dist(a, b), math.dist(b, c), math.dist(c, a))
            slivers += normal((a, b, c))[1] * 2 < SLIVER * longest
            for x, y in ((0, 1), (1, 2), (2, 0)):
                key = tuple(sorted((ids[x], ids[y])))
                edges[key] = edges.get(key, 0) + 1
        loose = sum(1 for n in edges.values() if n % 2)           # two pieces may share a seam: four is closed too
        if loose or slivers:
            found.append((bone, loose, slivers))
    return found


def welded(points, p):
    for i, q in enumerate(points):
        if math.dist(p, q) < WELD:
            return i
    points.append(p)
    return len(points) - 1


def moved(p, by, along):
    return tuple(p[k] + by * along[k] for k in range(3))


def block_on_the_back(tris, size=0.00075):
    """A cube resting on the highest point of the body."""
    top = max((p for bone, corners, _ in tris if bone == "Body" for p in corners), key=lambda p: p[1])
    h = size / 2
    corner = [(top[0] + x * h, top[1] + y * size, top[2] + z * h) for x in (-1, 1) for y in (0, 1) for z in (-1, 1)]
    quads = ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))
    return tris + [("Body", [corner[q[i]] for i in three], "paint_white") for q in quads for three in ((0, 1, 2), (0, 2, 3))]


def raised_spots(tris, swatch, by=0.001, walls=None):
    """The faces of one colour pushed out of the skin, with walls (of the skin's colour unless given) round them."""
    spots = [(bone, corners, normal(corners)[0]) for bone, corners, colour in tris if colour == swatch and normal(corners)[0]]
    out = [face for face in tris if face[2] != swatch]
    walls = walls or out[0][2]
    pushes, edges = {}, set()
    for bone, corners, n in spots:
        for a, b in zip(corners, corners[1:] + corners[:1]):
            edges.add((bone, tuple(a), tuple(b)))
            total = pushes.get((bone, tuple(a)), (0.0, 0.0, 0.0))
            pushes[(bone, tuple(a))] = moved(total, 1.0, n)

    def high(bone, p):
        push = pushes[(bone, tuple(p))]
        return moved(p, by / math.sqrt(g.dot(push, push)), push)

    out += [(bone, [high(bone, p) for p in corners], swatch) for bone, corners, _ in spots]
    for bone, a, b in edges:
        if (bone, b, a) not in edges:
            out += [(bone, [a, b, high(bone, b)], walls), (bone, [a, high(bone, b), high(bone, a)], walls)]
    return out


def shifted_spots(tris, swatch, by=0.003):
    """The right-hand spots slid along the body."""
    return [(bone, [moved(p, by, (0, 0, 1)) for p in corners] if colour == swatch and middle_of(corners)[0] < -0.0005 else corners, colour)
            for bone, corners, colour in tris]


class Markings(unittest.TestCase):
    def test_every_colour_is_the_same_left_and_right(self):
        for model_id in models():
            sides = {}
            for _, corners, swatch in triangles(model_id):
                both = sides.setdefault(swatch, [0.0, 0.0])
                for n, sign in enumerate((1, -1)):
                    both[n] += area(side_of(corners, sign))
            for swatch, (left, right) in sides.items():
                if (model_id, swatch) in ASYMMETRIC:
                    continue
                with self.subTest(model_id, colour=swatch):
                    self.assertLessEqual(abs(left - right), ONE_SIDED * (left + right), f"left {left:.3g} m2, right {right:.3g} m2")

    def test_every_colour_is_in_the_mirrored_place(self):
        for model_id in models():
            with self.subTest(model_id):
                self.assertEqual(misplaced(model_id, list(triangles(model_id))), {})

    def test_every_surface_is_closed(self):
        for model_id in models():
            with self.subTest(model_id):
                self.assertEqual(open_edges(list(triangles(model_id))), [])

    def test_no_marking_is_a_piece_standing_on_the_body(self):
        for model_id in models():
            with self.subTest(model_id):
                self.assertEqual(loose_markings(model_id, list(triangles(model_id))), [])

    def test_no_marking_stands_off_the_skin(self):
        for model_id in models():
            with self.subTest(model_id):
                self.assertEqual(raised_markings(list(triangles(model_id))), [])

    def test_bad_markings_are_caught(self):
        model_id, spots = "GN_OrbWeaver_01", "skin"
        good = list(triangles(model_id))
        with self.subTest("a block on the back"):
            self.assertTrue(loose_markings(model_id, block_on_the_back(good)))
        with self.subTest("spots standing 1 mm proud"):
            self.assertTrue(raised_markings(raised_spots(good, spots)))
            self.assertTrue(raised_markings(raised_spots(good, spots, walls=spots)))
        with self.subTest("right-hand spots moved 3 mm"):
            self.assertIn(spots, misplaced(model_id, shifted_spots(good, spots)))


if __name__ == "__main__":
    unittest.main()
