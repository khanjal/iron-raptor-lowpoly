"""The strands of hair that come down over a collar onto the chest keep their shape: one bend, an even width and no face folded over.

A strand is a tube of rings of five (art/scripts/nordic_body.py, lock). The rings are read back from the exported GLB: from an end of the tube, the
next ring is whatever a face joins to the ones already read. Standard library only:
    python -m unittest tests.test_people_locks
"""
import itertools
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glbrig  # noqa: E402
from peoplerig import PEOPLE  # noqa: E402
from test_people_hair import DOWN_THE_CHEST, hair_of  # noqa: E402

ROUND = 5            # points in a ring
EVEN = .7            # a ring is at least this share of as wide as the two beside it are on average
BEND = 50            # degrees the strand may turn from one stretch to the next
CREASE = 75          # degrees a side of the strand may turn at a ring
TIP = 3              # rings at the lower end that taper to the tip
STRANDS = {"GP_Nordic_02": 1, "GP_Nordic_05": 1, "GP_Nordic_07": 2}


def rings_from(seed, near, count):
    """The rings of a tube read from its end ring, or None where the seed is not one."""
    rings, seen = [set(seed)], set(seed)
    while len(seen) < count:
        following = set().union(*(near[v] for v in rings[-1])) - seen
        if len(following) != ROUND:
            return None
        rings.append(following)
        seen |= following
    return rings


def ends(triangles):
    """Sets of five corners that three faces joined edge to edge cover: the two ends of a tube are among them."""
    for first, second in itertools.combinations(triangles, 2):
        if len(first & second) == 2:
            for third in triangles:
                if len(third & (first | second)) == 2 and len(first | second | third) == ROUND:
                    yield first | second | third


def tube(faces):
    """The rings of places of a piece of hair that is one tube, from the top down; None where the piece is something else."""
    triangles = [frozenset(f) for f in faces]
    near = {}
    for triangle in triangles:
        for v in triangle:
            near.setdefault(v, set()).update(triangle - {v})
    if len(near) % ROUND:
        return None
    for seed in ends(triangles):
        rings = rings_from(seed, near, len(near))
        if rings:
            return rings
    return None


def middle(points):
    return tuple(sum(axis) / len(points) for axis in zip(*points))


def strands(model, pieces):
    """(the rings of places, the faces in places) of each strand, top first."""
    for piece in pieces:
        places = {}
        faces = [tuple(places.setdefault(tuple(round(c, 4) for c in model.points[i]), len(places)) for i in f) for f in piece]
        rings = tube(faces)
        if rings:
            at = list(places)
            if middle([at[v] for v in rings[0]])[1] < middle([at[v] for v in rings[-1]])[1]:
                rings.reverse()
            yield [[at[v] for v in ring] for ring in rings], [[at[v] for v in f] for f in faces]


def width(ring):
    return max(math.dist(a, b) for a, b in itertools.combinations(ring, 2))


def turn(a, b, c):
    """Degrees between the stretch from a to b and the one from b to c."""
    u, v = glbrig.sub(b, a), glbrig.sub(c, b)
    size = math.hypot(*u) * math.hypot(*v)
    return math.degrees(math.acos(max(-1.0, min(1.0, glbrig.dot(u, v) / size)))) if size > 0 else 0.0


def creased(rings, faces):
    """The sharpest folds along a strand: (ring, degrees) where the face above an edge of a ring and the face below it turn further than CREASE."""
    level = {p: n for n, ring in enumerate(rings) for p in ring}
    edges = {}
    for a, b, c in faces:
        normal = glbrig.cross(glbrig.sub(b, a), glbrig.sub(c, a))
        for p, q in ((a, b), (b, c), (c, a)):
            if level[p] == level[q]:
                edges.setdefault((frozenset((p, q)), level[p]), []).append(normal)
    found = []
    for (_edge, n), normals in edges.items():
        if 0 < n < len(rings) - 1 and len(normals) == 2:
            u, v = normals
            size = math.hypot(*u) * math.hypot(*v)
            angle = math.degrees(math.acos(max(-1.0, min(1.0, glbrig.dot(u, v) / size)))) if size > 0 else 0.0
            if angle > CREASE:
                found.append((n, round(angle)))
    return sorted(found)


class Locks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.strands = {a["id"]: list(strands(*hair_of(a))) for a in PEOPLE if a["id"] in DOWN_THE_CHEST}

    def test_every_strand_is_looked_at(self):
        self.assertEqual({pid: len(found) for pid, found in self.strands.items()}, STRANDS)

    def test_a_strand_has_an_even_width(self):
        for pid, found in self.strands.items():
            for rings, _faces in found:
                wide = [width(ring) for ring in rings]
                for n in range(1, len(wide) - TIP):
                    with self.subTest(person=pid, ring=n):
                        self.assertGreaterEqual(wide[n], EVEN * (wide[n - 1] + wide[n + 1]) / 2)

    def test_a_strand_bends_smoothly(self):
        for pid, found in self.strands.items():
            for rings, _faces in found:
                middles = [middle(ring) for ring in rings]
                for n in range(2, len(middles) - 1):                     # from the second ring: the first stretch leaves the temple
                    with self.subTest(person=pid, ring=n):
                        self.assertLessEqual(turn(*middles[n - 1:n + 2]), BEND)

    def test_no_face_of_a_strand_is_folded_over(self):
        for pid, found in self.strands.items():
            for rings, faces in found:
                with self.subTest(person=pid):
                    self.assertEqual(creased(rings, faces), [])


if __name__ == "__main__":
    unittest.main()
