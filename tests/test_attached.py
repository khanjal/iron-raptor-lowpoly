"""Every part of every animal touches or enters the rest of it: no ear, eye, claw or tail floats with daylight round it (standard library only)."""
import unittest
from pathlib import Path

from tests import glbrig

ROOT = Path(__file__).resolve().parents[1]
NEAR = 0.0003                              # metres: two shells no further apart touch
ANIMALS = sorted(p.stem for p in (ROOT / "site" / "models").glob("GN_*_faceted_01.glb")
                 if p.stem.split("_")[1].startswith(("Cat", "Dog", "Cow", "Horse", "Sheep", "Pig", "Goat", "Fox", "Deer", "Bear", "Raccoon", "Opossum", "Skunk", "Chicken", "Turkey"))) + ["GN_Hamster_01"]


def _lids(doc, binary, primitive):
    """The vertices of the dogs' open eyelids, which lie inside the skull on purpose (tests/test_dog_eyelids.py holds them there)."""
    if "JOINTS_0" not in primitive["attributes"]:
        return set()
    names = [doc["nodes"][j]["name"] for j in doc["skins"][0]["joints"]]
    held = glbrig.accessor(doc, binary, primitive["attributes"]["JOINTS_0"])
    weights = glbrig.accessor(doc, binary, primitive["attributes"]["WEIGHTS_0"])
    return {i for i, (joints, share) in enumerate(zip(held, weights)) if names[joints[share.index(max(share))]].startswith("eyelid")}


def shells(name):
    """The connected pieces of a model at rest, each a list of triangles (three corners each)."""
    doc, binary = glbrig.read(ROOT / "site" / "models" / f"{name}.glb")
    triangles = []
    for primitive in doc["meshes"][0]["primitives"]:
        places = [tuple(round(c, 5) for c in p) for p in glbrig.accessor(doc, binary, primitive["attributes"]["POSITION"])]
        lids = _lids(doc, binary, primitive)
        corners = [places[i[0]] for i in glbrig.accessor(doc, binary, primitive["indices"]) if i[0] not in lids]
        triangles += [t for t in zip(corners[::3], corners[1::3], corners[2::3]) if len(set(t)) == 3]
    parent = {}

    def root(p):
        while parent.setdefault(p, p) != p:
            parent[p] = parent[parent[p]]
            p = parent[p]
        return p

    for a, b, c in triangles:
        parent[root(a)] = root(b)
        parent[root(b)] = root(c)
    groups = {}
    for t in triangles:
        groups.setdefault(root(t[0]), []).append(t)
    return list(groups.values())


def _along(a, b, t):
    return [a[k] + (b[k] - a[k]) * t for k in range(3)]


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _to_segment(p, a, b):
    ab = glbrig.sub(b, a)
    t = max(0.0, min(1.0, _dot(glbrig.sub(p, a), ab) / (_dot(ab, ab) or 1.0)))
    return sum((x - y) ** 2 for x, y in zip(p, _along(a, b, t))) ** 0.5


def distance(p, triangle):
    """From a point to a triangle."""
    a, b, c = triangle
    ab, ac, ap = glbrig.sub(b, a), glbrig.sub(c, a), glbrig.sub(p, a)
    d00, d01, d11, d20, d21 = _dot(ab, ab), _dot(ab, ac), _dot(ac, ac), _dot(ap, ab), _dot(ap, ac)
    whole = d00 * d11 - d01 * d01
    if whole > 0:
        v, w = (d11 * d20 - d01 * d21) / whole, (d00 * d21 - d01 * d20) / whole
        if v >= 0 and w >= 0 and v + w <= 1:
            foot = [a[k] + v * ab[k] + w * ac[k] for k in range(3)]
            return sum((x - y) ** 2 for x, y in zip(p, foot)) ** 0.5
    return min(_to_segment(p, a, b), _to_segment(p, b, c), _to_segment(p, c, a))


def _box(triangles):
    points = [p for t in triangles for p in t]
    return [(min(c) - NEAR, max(c) + NEAR) for c in zip(*points)]


def _meet(a, b):
    return all(a[k][0] <= b[k][1] and b[k][0] <= a[k][1] for k in range(3))


def _pierces(a, b):
    for i in range(3):
        t = glbrig.hit(a[i], glbrig.sub(a[(i + 1) % 3], a[i]), b)
        if t is not None and 0.0 <= t <= 1.0:
            return True
    return False


def touches(first, second):
    """Whether a triangle of one shell crosses, or comes within NEAR of, one of the other."""
    boxes = [(t, _box([t])) for t in second]
    for a in first:
        box = _box([a])
        for b, other in boxes:
            if _meet(box, other) and (_pierces(a, b) or _pierces(b, a) or any(distance(p, b) <= NEAR for p in a) or any(distance(p, a) <= NEAR for p in b)):
                return True
    return False


def loose(name):
    """The shells that nothing connects to the largest one, as (their height range in metres, their triangle count)."""
    parts = shells(name)
    boxes = [_box(p) for p in parts]
    joined, left = [max(range(len(parts)), key=lambda i: len(parts[i]))], set(range(len(parts)))
    left.remove(joined[0])
    for i in joined:                                                         # grows as it is walked
        found = [j for j in left if _meet(boxes[i], boxes[j]) and touches(parts[i], parts[j])]
        joined += found
        left -= set(found)
    return [(boxes[j], len(parts[j])) for j in sorted(left)]


class Attached(unittest.TestCase):
    def test_nothing_floats(self):
        for name in ANIMALS:
            with self.subTest(name):
                self.assertEqual(loose(name), [], "a part with daylight round it")


if __name__ == "__main__":
    unittest.main()
