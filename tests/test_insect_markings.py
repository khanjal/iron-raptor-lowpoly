"""Markings on the insects and arachnids are colour in the surface: the same on both sides, in the same places, no spot or patch standing off the body
(as a piece of its own or as part of it), and every surface closed.

Reads the GLBs in the rest pose (standard library only). The last test makes bad models out of a good one and checks that they are caught.
"""
import json
import math
import re
import sys
import unittest
from itertools import product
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
# shares of the model's largest extent, so that a 8 mm mosquito and an 80 mm butterfly are held to the same look
STAND = 0.003               # how far a marking's faces may stand off the body round them ...
STAND_LEAST = 0.0001        # metres: ... or this, whichever is more
TOUCH = 0.00005             # metres
MARK = 0.25                 # a patch of one colour with more of its piece's area than this is the body, not a marking
MIRROR_WITHIN = 0.0001      # metres: a colour may be this much further from its mirrored place than the surface is
NEARBY = 0.0005             # metres: how far round a mirrored place the surface is looked for
MIRROR_LOST = 0.3           # mm2 of a colour that may have no mirror image (the smallest ladybug spot is 1.35)
# (model, colour) -> mm2: wing covers and wings that really lie one over the other, and the small mismatches of their edges
MIRROR_ALLOWED = {("GN_Butterfly_01", "black"): 1.3, ("GN_Butterfly_01", "paint_white"): 1.3, ("GN_Moth_01", "linen"): 3.0,
                  ("GN_StinkBug_01", "tan"): 1.0, ("GN_Cockroach_01", "rust_dark"): 80.0, ("GN_Cockroach_01", "dark_brown"): 0.5,
                  ("GN_Cricket_01", "fabric_brown"): 30.0, ("GN_Grasshopper_01", "corn_leaf"): 110.0, ("GN_Grasshopper_01", "fabric_brown"): 12.0,
                  ("GN_Mantis_01", "leaf_dark"): 125.0, ("GN_Mantis_01", "plant_green"): 4.0}

UP = (0.0001, 1.0, 0.0001)  # a ray upwards, a little aslant so that it does not run along edges
WELD = 0.000005             # metres: corners this close are one
SLIVER = 0.000001           # metres: a triangle thinner than this hides a T-junction
LIMBS = ("Leg_", "Shin_", "Antenna_")           # bones of real parts
# (model, colour, triangles) -> what it is: real parts that stick out of the body and are not on a limb bone
PARTS = {
    ("GN_JumpingSpider_01", "paint_white", 20): "palps",
    ("GN_OrbWeaver_01", "fabric_brown", 14): "palps",
    ("GN_Scorpion_01", "tan", 36): "tail segments", ("GN_Scorpion_01", "black", 10): "eyes", ("GN_Scorpion_01", "dark_brown", 14): "pincer fingers and jaws", ("GN_Scorpion_01", "dark_brown", 46): "sting",
    ("GN_Spider_01", "dark_brown", 14): "palps", ("GN_Spider_01", "black", 10): "fangs",
    ("GN_WolfSpider_01", "dark_brown", 4): "spinnerets", ("GN_WolfSpider_01", "black", 10): "eyes",
    ("GN_Ant_01", "black", 62): "head", ("GN_Ant_01", "rust_dark", 32): "waist", ("GN_Ant_01", "rust_dark", 76): "thorax", ("GN_Ant_01", "rust_dark", 14): "mandibles",
    ("GN_Aphid_01", "leaf_dark", 8): "beak", ("GN_Aphid_01", "black", 16): "cornicles",
    ("GN_Honeybee_01", "black", 20): "legs",
    ("GN_Beetle_01", "black", 44): "head",
    ("GN_Caterpillar_01", "dark_brown", 8): "true legs", ("GN_Caterpillar_01", "dark_brown", 10): "horns",
    ("GN_Cockroach_01", "dark_brown", 4): "cerci",
    ("GN_Cricket_01", "dark_brown", 60): "head", ("GN_Cricket_01", "fabric_brown", 4): "cerci", ("GN_Cricket_01", "black", 44): "collar", ("GN_Cricket_01", "dark_brown", 46): "hind thighs",
    ("GN_Dragonfly_01", "black", 44): "mouth", ("GN_Dragonfly_01", "black", 14): "legs", ("GN_Dragonfly_01", "trailer_teal", 44): "face",
    ("GN_Earwig_01", "dark_brown", 60): "collar",
    ("GN_Housefly_01", "fabric_grey", 32): "neck", ("GN_Housefly_01", "black", 12): "proboscis", ("GN_Housefly_01", "black", 20): "legs",
    ("GN_Grasshopper_01", "corn_leaf", 60): "head", ("GN_Grasshopper_01", "fabric_brown", 44): "mouthparts",
    ("GN_Mantis_01", "plant_green", 44): "head", ("GN_Mantis_01", "plant_green", 20): "forelegs", ("GN_Mantis_01", "corn_leaf", 12): "forelegs", ("GN_Mantis_01", "leaf_dark", 6): "claws", ("GN_Mantis_01", "leaf_dark", 4): "spines",
    ("GN_Mosquito_01", "wood_grey", 44): "neck",
    ("GN_Moth_01", "dead_wood", 60): "thorax", ("GN_Moth_01", "dead_wood", 32): "head", ("GN_Moth_01", "dead_wood", 14): "legs", ("GN_Moth_01", "linen", 44): "collar",
    ("GN_Weevil_01", "rust_dark", 24): "head", ("GN_Weevil_01", "dark_brown", 32): "collar",
}
# (model, colour) -> metres: colour that follows a real fold of the surface, so it may stand this far above its neighbours
FOLDS = {("GN_Caterpillar_01", "corn_leaf"): 0.00013,        # the back stripe over the segments
         ("GN_Grasshopper_01", "fabric_brown"): 0.0006,      # the veins of the wing covers
         ("GN_Grasshopper_01", "black"): 0.0006}             # the knees


def models():
    assets = json.loads((MODELS.parent / "manifest.json").read_text(encoding="utf-8"))["assets"]
    return [a["id"] for a in assets if a["type"].startswith(GROUP_TYPES)]


JOINT = re.compile(r"^(?:Shin_|Tip_|HindShin_|HindTip_)")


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
                bone = JOINT.sub("Hind_" if bone.startswith("Hind") else "Leg_", bone)                   # a jointed leg is one piece: its knee and ankle bones are the leg's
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


def balls(faces):
    """(centre, radius, face) of each face, a face being (corners, anything)."""
    out = []
    for face in faces:
        centre = middle_of(face[0])
        out.append((centre, max(math.dist(centre, p) for p in face[0]), face))
    return out


def nearest(p, among):
    """(distance, face) of the face of balls() closest to p."""
    best, found = math.inf, None
    for centre, radius, face in among:
        if math.dist(p, centre) - radius < best:
            d = distance(p, face[0])
            if d < best:
                best, found = d, face
    return best, found


def inside(p, faces):
    return sum(1 for tri, _ in faces if (t := g.hit(p, g.RAY, tri)) is not None and t > 0.0) % 2 == 1


def extent(pieces):
    boxes = [box(faces) for _, faces in pieces]
    return max(max(hi[k] for _, hi in boxes) - min(lo[k] for lo, _ in boxes) for k in range(3))


def box(faces):
    points = [p for tri, _ in faces for p in tri]
    return [min(c) for c in zip(*points)], [max(c) for c in zip(*points)]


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


def stands(patch, faces):
    """How far the patch's corners lie above the body round it: above the plane of the nearest face of another colour that looks the same way."""
    swatch = patch[0][1]
    ways = {}
    for tri, _ in patch:
        n, area_of = normal(tri)
        for p in tri:
            if n:
                ways[tuple(p)] = moved(ways.get(tuple(p), (0.0, 0.0, 0.0)), area_of, n)
    round_it = balls([(tri, n) for tri, s in faces if s != swatch for n in [normal(tri)[0]] if n])
    high = 0.0
    for p, way in ways.items():
        length = math.sqrt(g.dot(way, way))
        _, face = nearest(p, [ball for ball in round_it if g.dot(ball[2][1], way) > 0.5 * length])
        if face:
            high = max(high, g.dot(g.sub(p, face[0][0]), face[1]))
    return high


def raised_patches(faces, limit):
    """(swatch, mm) of each small patch of colour in one piece that stands off it."""
    total = sum(normal(tri)[1] for tri, _ in faces)
    for patch in patches(faces):
        if sum(normal(tri)[1] for tri, _ in patch) <= MARK * total:
            off = stands(patch, faces)
            if off > limit:
                yield patch[0][1], round(off * 1000, 2)


def proud(pieces, i, whole):
    """(colour under it, how far it stands out) of piece i if it rests on or is sunk into another, else None."""
    lo, hi = box(pieces[i][1])
    boxes = [box(faces) for _, faces in pieces]
    near = [j for j, (a, b) in enumerate(boxes) if j != i and all(a[k] <= hi[k] + TOUCH and lo[k] <= b[k] + TOUCH for k in range(3))]
    if not near:
        return None
    under = balls([face for j in near for face in pieces[j][1]])
    points = list({p for tri, _ in pieces[i][1] for p in tri})
    gaps = [nearest(p, under)[0] for p in points]
    sunk = [any(inside(p, pieces[j][1]) for j in near) for p in points]
    mine = balls(pieces[i][1])
    if not any(sunk) and min(gaps) >= TOUCH and all(nearest(p, mine)[0] >= TOUCH for _, _, face in under for p in face[0]):
        return None
    middle = [(lo[k] + hi[k]) / 2 for k in range(3)]
    return nearest(middle, under)[1][1], max((gap for gap, is_sunk in zip(gaps, sunk) if not is_sunk), default=0.0)


def standing_pieces(model_id, pieces, whole, limit):
    """(swatch, triangles, mm) of each small closed piece of its own colour that sticks out of another and is not a named real part."""
    for i, (bone, faces) in enumerate(pieces):
        lo, hi = box(faces)
        swatches = {s for _, s in faces}
        if bone.startswith(LIMBS) or len(swatches) != 1 or max(hi[k] - lo[k] for k in range(3)) > SMALL * whole:
            continue
        found = proud(pieces, i, whole)
        swatch = swatches.pop()
        if found and found[0] != swatch and found[1] > limit and (model_id, swatch, len(faces)) not in PARTS:
            yield swatch, len(faces), round(found[1] * 1000, 2)


def standing_markings(model_id, tris):
    """Every marking standing off the body: patches of a surface and small pieces on it."""
    pieces = shells(tris)
    whole = extent(pieces)
    limit = max(STAND_LEAST, STAND * whole)
    found = [(bone, swatch, mm) for bone, faces in pieces if not bone.startswith(LIMBS) for swatch, mm in raised_patches(faces, limit)
             if mm > FOLDS.get((model_id, swatch), 0.0) * 1000]
    return found + list(standing_pieces(model_id, pieces, whole, limit))


def cells(tris):
    """(corners, swatch, low, high) of the triangles, filed by the cubes of space within NEARBY of them."""
    size, found = 2 * NEARBY, {}
    for corners, swatch in tris:
        lo, hi = box([(corners, swatch)])
        low, high = [c - NEARBY for c in lo], [c + NEARBY for c in hi]
        for at in product(*(range(int(a // size), int(b // size) + 1) for a, b in zip(low, high))):
            found.setdefault(at, []).append((corners, swatch, low, high))
    return found


def mirrored(point, swatch, found):
    """Whether the colour is at the mirror image of the point, as near as the surface is."""
    other = (-point[0], point[1], point[2])
    same = surface = NEARBY
    for corners, colour, low, high in found.get(tuple(int(c // (2 * NEARBY)) for c in other), ()):
        if all(a <= c <= b for a, c, b in zip(low, other, high)):
            d = distance(other, corners)
            surface = min(surface, d)
            if colour == swatch:
                same = min(same, d)
    return same <= surface + MIRROR_WITHIN and same < NEARBY


def unmirrored(model_id, tris):
    """swatch -> mm2 of it (limbs aside) with something else, or nothing, at the mirrored place."""
    body = [(corners, swatch) for bone, corners, swatch in tris if not bone.startswith(LIMBS)]
    found, lost = cells(body), {}
    for corners, swatch in body:
        third = normal(corners)[1] / 3 * 1e6
        middle = middle_of(corners)
        for corner in corners:
            if not mirrored(tuple((corner[k] + 2 * middle[k]) / 3 for k in range(3)), swatch, found):
                lost[swatch] = lost.get(swatch, 0.0) + third
    return {swatch: round(mm2, 2) for swatch, mm2 in lost.items() if mm2 > MIRROR_ALLOWED.get((model_id, swatch), MIRROR_LOST)}


def shown_undersides(tris):
    """(bone, swatch) of the pieces with an underside that nothing of the piece covers: it has come through its own top."""
    found = set()
    for bone, faces in shells(tris):
        for tri, swatch in faces:
            n = normal(tri)[0]
            if not n or n[1] > -0.3:
                continue
            middle = middle_of(tri)
            for corner in tri:
                p = tuple((corner[k] + 2 * middle[k]) / 3 for k in range(3))
                if not any((t := g.hit(p, UP, other)) is not None and t > TOUCH / 50 for other, _ in faces):
                    found.add((bone, swatch))
    return sorted(found)


def open_from_above(tris, length=0.001):
    """How far ahead of the covers' tail, in mm, the floor still shows along the midline."""
    tail = min(p[2] for bone, corners, _ in tris for p in corners if (bone.startswith("Elytron") or bone == "Body") and abs(p[0]) < 0.0004 and p[1] > 0.0)
    seen = []
    for step in range(1, 11):
        z = tail + length * step / 10
        if not any(g.hit((0.000005, 1.0, z), (0.0, -1.0, 0.0), corners) is not None for _, corners, _ in tris):
            seen.append(round(step * length * 100, 2))
    return seen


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


def cube(at, size, swatch):
    """A cube resting with the middle of its underside at `at`."""
    h = size / 2
    corner = [(at[0] + x * h, at[1] + y * size, at[2] + z * h) for x in (-1, 1) for y in (0, 1) for z in (-1, 1)]
    quads = ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))
    return [("Body", [corner[q[i]] for i in three], swatch) for q in quads for three in ((0, 1, 2), (0, 2, 3))]


def top_of_the_body(tris, keep=lambda p: True):
    return max((p for bone, corners, _ in tris if bone == "Body" for p in corners if keep(p)), key=lambda p: p[1])


def block_on_the_back(tris, size=0.00075):
    return tris + cube(top_of_the_body(tris), size, "paint_white")


def cubes_in_a_pair(tris, size=0.001):
    top = top_of_the_body(tris, lambda p: p[0] > 0.001)
    return tris + cube(top, size, "paint_white") + cube((-top[0], top[1], top[2]), size, "paint_white")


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


def coned_spots(tris, swatch, by):
    """Every spot of one colour drawn up into a cone."""
    out = [face for face in tris if face[2] != swatch]
    for bone, faces in shells(tris):
        for patch in patches(faces):
            if patch[0][1] != swatch:
                continue
            edges = {(tuple(a), tuple(b)) for tri, _ in patch for a, b in zip(tri, tri[1:] + tri[:1])}
            rim = [(a, b) for a, b in edges if (b, a) not in edges]
            sums = [normal(tri) for tri, _ in patch]
            way = [sum(n[k] * area_of for n, area_of in sums if n) for k in range(3)]
            middle = [sum(a[k] for a, _ in rim) / len(rim) for k in range(3)]
            tip = moved(middle, by / math.sqrt(g.dot(way, way)), way)
            out += [(bone, [a, b, tip], swatch) for a, b in rim]
    return out


def one_spot_repainted(tris, swatch, paint):
    """One spot of one colour, on one side only, painted another."""
    pieces = shells(tris)
    bone, faces = next((b, f) for b, f in pieces if b == "Elytron_L")
    spot = [[tuple(p) for p in tri] for tri, _ in next(p for p in patches(faces) if p[0][1] == swatch)]
    return [(b, corners, paint if [tuple(p) for p in corners] in spot else colour) for b, corners, colour in tris]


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
                self.assertEqual(unmirrored(model_id, list(triangles(model_id))), {})

    def test_every_surface_is_closed(self):
        for model_id in models():
            with self.subTest(model_id):
                self.assertEqual(open_edges(list(triangles(model_id))), [])

    def test_no_underside_shows(self):
        for model_id in models():
            with self.subTest(model_id):
                self.assertEqual(shown_undersides(list(triangles(model_id))), [])

    def test_closed_wing_covers_hide_the_floor(self):
        for name in ("Ladybug", "Beetle", "Scarab", "StagBeetle"):
            with self.subTest(name):
                self.assertEqual(open_from_above(list(triangles(f"GN_{name}_01"))), [])

    def test_no_marking_stands_off_the_body(self):
        for model_id in models():
            with self.subTest(model_id):
                self.assertEqual(standing_markings(model_id, list(triangles(model_id))), [])

    def test_bad_markings_are_caught(self):
        orb, spots = "GN_OrbWeaver_01", "skin"
        good = list(triangles(orb))
        standing = {"a block on the back": block_on_the_back(good),
                    "a mirrored pair of 1 mm cubes": cubes_in_a_pair(good),
                    "spots 0.46 mm proud": raised_spots(good, spots, 0.00046),
                    "spots 1 mm proud with walls of their own colour": raised_spots(good, spots, walls=spots),
                    "cones 1.2 mm high": coned_spots(good, spots, 0.0012),
                    "cones 2.4 mm high": coned_spots(good, spots, 0.0024)}
        for what, bad in standing.items():
            with self.subTest(what):
                self.assertTrue(standing_markings(orb, bad))
        with self.subTest("right-hand spots moved 3 mm"):
            self.assertIn(spots, unmirrored(orb, shifted_spots(good, spots)))
        with self.subTest("one ladybug spot painted red"):
            ladybug = "GN_Ladybug_01"
            self.assertIn("cloth_red", unmirrored(ladybug, one_spot_repainted(list(triangles(ladybug)), "black", "cloth_red")))


if __name__ == "__main__":
    unittest.main()
