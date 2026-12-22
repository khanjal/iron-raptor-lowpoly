"""Markings on the insects and arachnids are colour in the surface: the same on both sides, and no spot or patch standing on the body as a piece of its own.

Both tests read the GLBs in the rest pose (standard library only).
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
THIN = 0.00065              # metres: a marking built as a piece is a flat cone, block or plate no thicker than this
STAND = 0.002               # metres: and stands no further off the surface than this (a limb does)
LIMBS = ("Leg_", "Shin_", "Antenna_")
# (model, colour, triangles): small thin parts that are real, not markings
ALLOWED = {("GN_JumpingSpider_01", "paint_white", 20),       # the white palps
           ("GN_Spider_01", "black", 10),                    # fangs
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


def shells(model_id):
    """(bone, [(corners, swatch)]) for each welded piece of one bone."""
    welded, faces, root = {}, [], []
    for bone, corners, swatch in triangles(model_id):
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


def loose_markings(model_id):
    """(swatch, triangles) of each small thin piece of its own colour sitting on the surface."""
    pieces = shells(model_id)
    boxes = [box(faces) for _, faces in pieces]
    whole = max(max(hi[k] for _, hi in boxes) - min(lo[k] for lo, _ in boxes) for k in range(3))
    found = []
    for i, (bone, faces) in enumerate(pieces):
        swatches = {s for _, s in faces}
        lo, hi = boxes[i]
        if len(swatches) != 1 or bone.startswith(LIMBS) or max(hi[k] - lo[k] for k in range(3)) > SMALL * whole or thickness(faces) > THIN:
            continue
        near = [j for j, (a, b) in enumerate(boxes) if j != i and all(a[k] <= hi[k] and lo[k] <= b[k] for k in range(3))]
        points = list({p for tri, _ in faces for p in tri})
        out = [p for p in points if not any(inside(p, pieces[j][1]) for j in near)]
        under = [face for j in near for face in pieces[j][1]]
        if not under or len(out) == len(points) or any(min(distance(p, tri) for tri, _ in under) > STAND for p in out):
            continue
        middle = [(lo[k] + hi[k]) / 2 for k in range(3)]
        host = min(under, key=lambda face: distance(middle, face[0]))[1]
        swatch = swatches.pop()
        if host != swatch and (model_id, swatch, len(faces)) not in ALLOWED:
            found.append((swatch, len(faces)))
    return found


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

    def test_no_marking_is_a_piece_standing_on_the_body(self):
        for model_id in models():
            with self.subTest(model_id):
                self.assertEqual(loose_markings(model_id), [])


if __name__ == "__main__":
    unittest.main()
