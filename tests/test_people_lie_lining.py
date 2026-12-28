"""The lining of a coat, a gown or a cape stays under it while a Nordic lies down, sleeps and gets up. Where the inner wall comes up through the outer one its
color shows in patches: looked at from above, the first cloth there is then the back of a face, in another color. Nor is the cloth gone into the mattress,
outer wall, lining and all, which leaves no lining to be seen either: that is what the shapes "Lying" and "Bed1", "Bed2", ... are for, and the second test
is shown to fail without the one and without the others. Every second key, on a grid over the whole person."""

import json
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from peoplerig import ROOT, Skinned  # noqa: E402
from shapekeys import Shaped, moved_points, names  # noqa: E402
from test_people_lie import CLIPS, DATA, SINK  # noqa: E402
from test_people_lie_shapes import NORDICS  # noqa: E402

GRID = .01                      # metres between the places looked at
CLEAR = .002                    # metres the lining has to be over the outer wall to show
PATCH = 10                      # places of lining that may show, more than sitting: 10 square centimetres
PATCH_OF = {"GP_Nordic_04": 95}   # a dark lining close to the color of the gown, at one bend of the hip as they sit up
PILLOW = .3                     # metres either side of the head's middle where the bed is higher
OFF = {"Lying": {"GP_Nordic_04": ("Sleep", 0, 600), "GP_Nordic_08": ("Sleep", 0, 250), "GP_Nordic_09": ("Sleep", 0, 350)},     # what is gone without a shape,
       "Bed": {"GP_Nordic_08": ("GetUp", 52, 90)}}                                                                       # at a key: more places than this
MOVED = .001                    # metres a lying shape moves a place that is loose cloth


def spans(points, face):
    """(place of the grid, height) of a face looked at from above, and whether its front is up."""
    (ax, ay, az), (bx, by, bz), (cx, cy, cz) = (points[i] for i in face)
    size = (bz - az) * (cx - ax) - (bx - ax) * (cz - az)
    found = []
    if abs(size) > 1e-7:
        for column in range(math.ceil(min(ax, bx, cx) / GRID), math.floor(max(ax, bx, cx) / GRID) + 1):
            for row in range(math.ceil(min(az, bz, cz) / GRID), math.floor(max(az, bz, cz) / GRID) + 1):
                x, z = column * GRID, row * GRID
                second = ((z - az) * (cx - ax) - (x - ax) * (cz - az)) / size
                third = ((bz - az) * (x - ax) - (bx - ax) * (z - az)) / size
                if second >= 0 and third >= 0 and second + third <= 1:
                    found.append(((column, row), ay + second * (by - ay) + third * (cy - ay)))
    return found, size > 0


class Lining:
    """One person's loose cloth, and how much of its lining shows."""

    def __init__(self, path):
        model = self.model = Skinned(path)
        model.mesh_number = 0
        shapes = [moved_points(model, name) for name in names(model) if name != "Seated"]
        loose = {i for i, p in enumerate(model.points) if not model.lead[i].startswith(("Head", "neck")) and any(math.dist(p, q[i]) > MOVED for q in shapes)}
        self.faces, self.colors = zip(*[(face, color) for face, color in zip(model.faces, model.swatches) if set(face) <= loose]) if loose else ((), ())
        self.others = [face for face in model.faces if not set(face) <= loose]
        self.shaped = Shaped(model, range(len(model.points)))
        self.facts = json.loads(DATA.read_text(encoding="utf-8"))[path.stem]

    def gone(self, clip, key, without=None):
        """How many places of the grid have all the cloth there deeper in the mattress than a body lies, with nothing of the person over it.
        without: the shapes whose names begin so are off."""
        points = self.shaped.place(clip, key, without=without)
        top = self.highest(points, self.faces)
        deep = self.facts["surface"] - SINK
        low = {(x, z): height for (x, z), height in top.items()
               if height < deep and z * GRID < self.facts["edge"] - .004 and abs(x * GRID - self.facts["head"]) > PILLOW}
        cover = self.highest(points, self.others) if low else {}
        return sum(cover.get(place, -9.0) < height for place, height in low.items())

    @staticmethod
    def highest(points, faces):
        """{place of the grid: the height of the highest face there}."""
        top = {}
        for face in faces:
            for place, height in spans(points, face)[0]:
                top[place] = max(height, top.get(place, -9.0))
        return top

    def shows(self, clip, key):
        """How many places of the grid have the back of a face over every front, in another color than theirs, with nothing else of the person over it."""
        points = self.shaped.place(clip, key)
        front, back = {}, {}
        for face, color in zip(self.faces, self.colors):
            places, up = spans(points, face)
            side = front if up else back
            for place, height in places:
                side[place] = max((height, color), side.get(place, (-9.0, color)))
        shown = {place: height for place, (height, color) in back.items() if place in front and height > front[place][0] + CLEAR and color != front[place][1]}
        cover = self.highest(points, self.others) if shown else {}
        return sum(height > cover.get(place, -9.0) for place, height in shown.items())


class LyingLining(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        found = {who: Lining(ROOT / "site" / "models" / f"{who}.glb") for who in NORDICS}
        cls.linings = {who: lining for who, lining in found.items() if lining.faces}

    def test_no_lining_shows_through(self):
        self.assertGreater(len(self.linings), 2)
        for who, lining in self.linings.items():
            sat = lining.shows("Sit", 0)
            for clip in CLIPS:
                keys = (0,) if clip == "Sleep" else range(0, lining.model.model.keys(clip), 2)
                most, key = max((lining.shows(clip, key), key) for key in keys)
                with self.subTest(who, clip=clip, key=key):
                    self.assertLessEqual(most, sat + PATCH_OF.get(who, PATCH))

    def test_no_cloth_is_gone_into_the_mattress(self):
        for who, lining in self.linings.items():
            for clip in CLIPS:
                keys = (0,) if clip == "Sleep" else range(0, lining.model.model.keys(clip), 2)
                most, key = max((lining.gone(clip, key), key) for key in keys)
                with self.subTest(who, clip=clip, key=key):
                    self.assertLessEqual(most, PATCH)

    def test_without_its_shapes_it_would_be(self):
        """The measure above bites: with one kind of shape off, much more than a patch is gone."""
        for shape, people in OFF.items():
            for who, (clip, key, more) in people.items():
                with self.subTest(who, without=shape, clip=clip, key=key):
                    self.assertGreater(self.linings[who].gone(clip, key, shape), more)


if __name__ == "__main__":
    unittest.main()
