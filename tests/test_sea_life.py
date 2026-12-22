"""The sea animals (site/models, art/scripts/sea_*.py): their clips, floor, shells that stay joined and face out, mirrored colours, size and budget."""
import copy
import itertools
import json
import unittest
from pathlib import Path

from tests import glbrig, glbskin

SITE = Path(__file__).resolve().parents[1] / "site"
TYPES = ("animals/fish/", "animals/sea/")
MOVE = {"Swim", "Walk"}
STARFISH = "animals/sea/starfish"
IDLE_ONLY = {STARFISH}
LENGTH = {"animals/fish/perch": 0.25, "animals/fish/trout": 0.40, "animals/fish/clownfish": 0.10, "animals/fish/blue-tang": 0.25,   # metres, nose to tail
          "animals/fish/great-white": 4.5, "animals/fish/hammerhead": 3.0, "animals/fish/manta": 2.85, "animals/sea/dolphin": 2.6,
          "animals/sea/orca": 7.0, "animals/sea/whale": 14.0, "animals/sea/seal": 1.75, "animals/sea/turtle": 1.33,
          "animals/sea/octopus": 0.89, "animals/sea/jellyfish": 0.307, "animals/sea/crab": 0.18, STARFISH: 0.20}
# these are measured across (the larger horizontal span: curled arms, bell, legs), the others nose to tail
ACROSS = {"animals/sea/octopus", "animals/sea/jellyfish", "animals/sea/crab", STARFISH}
# ids whose colours do not mirror left to right, and why
ONE_SIDED = {"GN_Octopus_01",            # the funnel is on one side, as in life
             "GN_ShoreCrab_01",          # one claw is larger than the other
             "GN_Shell_Whelk_01", "GN_Shell_Conch_01",                        # spiral shells
             "GN_Coral_Branch_01", "GN_Coral_Brain_01", "GN_Coral_Fan_01"}    # corals grow irregularly
TRIANGLES = 2700
MORE_TRIANGLES = {"GN_Octopus_01": 3000}     # eight separate arms, their web and suckers on the curled tips
FLOOR = 0.0005               # of the length, how far below y = 0 a key may dip
NEAR = 0.004                 # of the length, how close a mirrored face must be to one of its colour
SAMPLES = 6                  # poses of each clip looked at for parts coming apart


def rows(rigged=True):
    assets = json.loads((SITE / "manifest.json").read_text(encoding="utf-8"))["assets"]
    return [a for a in assets if a["type"].startswith(TYPES) and a["rigged"] == rigged]


def length_of(model):
    zs = [p[2] for part in model.parts for p in part.points]
    return max(zs) - min(zs)


def span_of(a, model):
    """The length the table gives: across the model for those in ACROSS, else nose to tail."""
    if a["type"] not in ACROSS:
        return length_of(model)
    return max(max(p[k] for part in model.parts for p in part.points) - min(p[k] for part in model.parts for p in part.points) for k in (0, 2))


def lowest(model, pose):
    return model.lowest(pose)


def inside_out(model):
    return [i for i, part in enumerate(model.parts) if not (part.closed and glbskin.volume(part) > 0)]


def _near(point, tri, tol):
    """Whether point lies within tol of the triangle's plane and inside it (in the plane, with the same slack)."""
    a, b, c = tri
    n = glbrig.cross(glbrig.sub(b, a), glbrig.sub(c, a))
    size = glbrig.dot(n, n) ** 0.5
    if size == 0 or abs(glbrig.dot(n, glbrig.sub(point, a))) / size > tol:
        return False
    for u, v in ((a, b), (b, c), (c, a)):
        edge = glbrig.sub(v, u)
        out = glbrig.cross(edge, n)
        if glbrig.dot(out, glbrig.sub(point, u)) > tol * glbrig.dot(out, out) ** 0.5:
            return False
    return True


def _cells(tri, tol, cell):
    """The cells of a cube grid that a triangle's box, grown by tol, reaches into."""
    spans = [range(int((min(p[k] for p in tri) - tol) // cell), int((max(p[k] for p in tri) + tol) // cell) + 1) for k in range(3)]
    return itertools.product(*spans)


def _grid(model, tol, cell):
    """The faces as (swatch, triangle), and (swatch, cell) -> the triangles of that colour that reach into the cell."""
    faces = [(colour, [part.points[v] for v in face]) for part in model.parts for face, colour in zip(part.faces, part.swatches)]
    grid = {}
    for colour, tri in faces:
        for key in _cells(tri, tol, cell):
            grid.setdefault((colour, key), []).append(tri)
    return grid, faces


def unmirrored(model):
    """Faces whose mirror image (x -> -x) lies on no face of the same colour."""
    tol = NEAR * length_of(model)
    cell = 16 * tol
    grid, faces = _grid(model, tol, cell)
    bad = []
    for colour, tri in faces:
        mid = [sum(p[k] for p in tri) / 3 for k in range(3)]
        mid[0] = -mid[0]
        near = grid.get((colour, tuple(int(c // cell) for c in mid)), ())
        if not any(_near(mid, other, tol) for other in near):
            bad.append((colour, mid))
    return bad


class Group(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = rows()
        cls.models = {a["id"]: glbskin.Model(SITE / a["glb"]) for a in cls.rows}

    def test_every_one_has_idle_and_a_way_of_moving(self):
        self.assertTrue(self.rows)
        for a in self.rows:
            with self.subTest(a["id"]):
                clips = set(a["clips"])
                self.assertIn("Idle", clips)
                if a["type"] not in IDLE_ONLY:
                    self.assertTrue(clips & MOVE, clips)
                self.assertEqual(set(self.models[a["id"]].clips), clips)

    def test_nothing_sinks_below_the_floor_in_any_key(self):
        for name, model in self.models.items():
            floor = -FLOOR * length_of(model)
            for clip in model.clips:
                with self.subTest(name, clip=clip):
                    self.assertGreater(min(lowest(model, model.pose(clip, k)) for k in range(model.keys(clip))), floor)

    def test_no_shell_comes_loose_in_any_clip(self):
        for name, model in self.models.items():
            seen = {}
            for clip in model.clips:
                for key in range(0, model.keys(clip), max(1, model.keys(clip) // SAMPLES)):
                    with self.subTest(name, clip=clip, key=key):
                        self.assertEqual(glbrig.loose(glbskin.Posed(model, model.pose(clip, key)), seen), [])

    def test_every_shell_is_closed_and_faces_out(self):
        for name, model in self.models.items():
            with self.subTest(name):
                self.assertEqual(inside_out(model), [])

    def test_colours_mirror_left_to_right(self):
        for name, model in self.models.items():
            if name not in ONE_SIDED:
                with self.subTest(name):
                    self.assertEqual(unmirrored(model)[:5], [])

    def test_triangles_and_real_length(self):
        for a in self.rows:
            with self.subTest(a["id"]):
                self.assertLessEqual(a["triangles"], MORE_TRIANGLES.get(a["id"], TRIANGLES))
                real = LENGTH[a["type"]]
                self.assertAlmostEqual(span_of(a, self.models[a["id"]]), real, delta=0.05 * real)


class StillLife(unittest.TestCase):
    """The shells and corals: no rig, the same closed and facing-out shells, mirrored where they should be, on the floor and in budget."""

    @classmethod
    def setUpClass(cls):
        cls.rows = rows(False)
        cls.models = {a["id"]: glbskin.Static(SITE / a["glb"]) for a in cls.rows}

    def test_every_shell_is_closed_and_faces_out(self):
        self.assertTrue(self.rows)
        for name, model in self.models.items():
            with self.subTest(name):
                self.assertEqual(inside_out(model), [])

    def test_colours_mirror_left_to_right(self):
        for name, model in self.models.items():
            if name not in ONE_SIDED:
                with self.subTest(name):
                    self.assertEqual(unmirrored(model)[:5], [])

    def test_triangles_and_floor(self):
        for a in self.rows:
            with self.subTest(a["id"]):
                self.assertLessEqual(a["triangles"], TRIANGLES)
                low = min(p[1] for part in self.models[a["id"]].parts for p in part.points)
                self.assertAlmostEqual(low, 0.0, delta=FLOOR * 0.5)


class TheChecksCanFail(unittest.TestCase):
    """Each check is fed a broken copy of a real model and has to say so."""

    @classmethod
    def setUpClass(cls):
        cls.model = glbskin.Model(SITE / rows()[0]["glb"])

    def broken(self):
        model = copy.copy(self.model)
        model.parts = [copy.copy(p) for p in self.model.parts]
        return model

    def test_a_flipped_shell_is_inside_out(self):
        model = self.broken()
        model.parts[0].faces = [(a, c, b) for a, b, c in model.parts[0].faces]
        self.assertEqual(inside_out(model), [0])

    def test_a_shell_moved_away_is_loose(self):
        model = self.broken()
        small = min(range(len(model.parts)), key=lambda i: len(model.parts[i].faces))
        model.parts[small].points = [(x, y + length_of(model), z) for x, y, z in model.parts[small].points]
        self.assertIn(small, glbrig.loose(glbskin.Posed(model, model.pose()), {}))

    def test_a_repainted_side_does_not_mirror(self):
        model = self.broken()
        part = max(model.parts, key=lambda p: len(p.faces))
        left = next(i for i, f in enumerate(part.faces) if all(part.points[v][0] > 0.001 for v in f))
        part.swatches = list(part.swatches)
        part.swatches[left] = 255
        self.assertTrue(unmirrored(model))

    def test_a_dip_under_the_floor_is_seen(self):
        model = self.broken()
        model.parts[0].points = [(x, y - length_of(model), z) for x, y, z in model.parts[0].points]
        self.assertLess(lowest(model, model.pose()), -FLOOR * length_of(model))


if __name__ == "__main__":
    unittest.main()
