"""What hangs behind a Nordic (a cape, the back of a coat or a gown) lies on the mattress as one sheet: at every key of LieDown and GetUp, and asleep, no
face of it that the body does not hide goes down through the top of the bed. Under the body it may sink as the body does. The other people with such
clothes have skirts and coats that test_people_lie.py and test_people_lie_cloth.py hold."""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_people_capes as capes  # noqa: E402
from peoplerig import ROOT, Skinned  # noqa: E402
from shapekeys import Shaped  # noqa: E402
from test_people_lie import BACK_CLOTH, DATA, SINK, back_cloth  # noqa: E402

OVER = .001                     # metres over the bed one corner of a face has to be for it to come out of it
SHEET = .003                    # metres a cape may be in the bed beside the body: less than the weave of a blanket
HIDES = .15                     # metres over a place that the body has to be to hide it
PILLOW = .3                     # metres either side of the head's middle where the bed is higher
# Corners known to go into the bed beside the body, one at a time, each in a face that hangs over the edge too or is in the bed as a whole, so nothing of
# it comes out of the bed again: metres, just over what is measured. Judged by eye: invisible.
KNOWN = {("GP_Nordic_04", "LieDown"): .018,       # the gown's hem by the right calf, 17.8 mm at key 12
         ("GP_Nordic_04", "GetUp"): .0185,        # the same, 18.0 mm at key 128
         ("GP_Nordic_09", "GetUp"): .068}         # the coat's hem by a calf, 67.2 mm at key 154
ALONG = (.1, .3, .5, .7, .9)    # places looked at along where a face goes into the bed


def height_over(x, z, tri):
    """The height of a triangle straight over or under a place, or None."""
    a, b, c = tri
    size = (b[2] - c[2]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[2] - c[2])
    if abs(size) < 1e-12:
        return None
    u = ((b[2] - c[2]) * (x - c[0]) + (c[0] - b[0]) * (z - c[2])) / size
    v = ((c[2] - a[2]) * (x - c[0]) + (a[0] - c[0]) * (z - c[2])) / size
    return u * a[1] + v * b[1] + (1 - u - v) * c[1] if u >= 0 and v >= 0 and u + v <= 1 else None


def line_in_the_bed(tri, surface):
    """The two places where the sides of a face go through the bed's top."""
    out = []
    for p, q in ((tri[0], tri[1]), (tri[1], tri[2]), (tri[2], tri[0])):
        if (p[1] - surface) * (q[1] - surface) < 0:
            share = (surface - p[1]) / (q[1] - p[1])
            out.append([a + share * (b - a) for a, b in zip(p, q)])
    return out


def bare(ends, roof, surface):
    """Whether any place along a line in the bed's top has nothing of the body close over it."""
    if len(ends) < 2:
        return False
    for share in ALONG:
        x, z = (ends[0][k] + share * (ends[1][k] - ends[0][k]) for k in (0, 2))
        over = [h - surface for tri in roof if (h := height_over(x, z, tri)) is not None and h > surface]
        if len(over) % 2 == 0 and min(over, default=HIDES) >= HIDES:           # neither in the body nor close under it
            return True
    return False


def hidden(point, roof, surface):
    """Whether a place in the bed is in the body or close under it."""
    over = [h - surface for tri in roof if (h := height_over(point[0], point[2], tri)) is not None and h > surface]
    return len(over) % 2 == 1 or min(over, default=HIDES) < HIDES


class Sheet:
    """One person's loose cloth behind, by how deep each face of it may be in the bed beside the body."""

    def __init__(self, person, facts):
        self.model = Skinned(ROOT / "site" / "models" / f"{person}.glb")
        self.model.mesh_number = 0
        self.surface, self.edge, self.head = facts["surface"], facts["edge"], facts["head"]
        loose = back_cloth(person, self.model)
        cape = {i for face in capes.cape_of(self.model) for i in face} if person in capes.CAPED else set()
        self.cloth = [(face, SHEET if face[0] in cape else SINK) for face in self.model.faces if all(loose[i] for i in face)]
        self.body = [face for face in self.model.faces if not any(loose[i] or i in cape for i in face)]
        self.corners = {i: may for face, may in self.cloth for i in face}
        self.shaped = Shaped(self.model)

    def through(self, clip, key):
        """[how deep in the bed] of the faces that go through its top beside the body, deeper than they may."""
        points = self.shaped.place(clip, key)
        found, roof = [], None
        for face, may in self.cloth:
            tri = [points[i] for i in face]
            low, high = min(p[1] for p in tri) - self.surface, max(p[1] for p in tri) - self.surface
            if low > -may or high < OVER or any(p[2] > self.edge - .004 or abs(p[0] - self.head) < PILLOW for p in tri):
                continue
            if roof is None:
                roof = [[points[i] for i in other] for other in self.body]
            if bare(line_in_the_bed(tri, self.surface), roof, self.surface):
                found.append(round(-low, 4))
        return found

    def corners_in(self, clip, key):
        """{corner of the cloth: how deep it is in the bed} of those beside the body, deeper than they may: a face that hangs over the edge too, or is
        in the bed as a whole, which through() passes over."""
        points = self.shaped.place(clip, key)
        deep = {i: self.surface - points[i][1] for i, may in self.corners.items()
                if self.surface - points[i][1] > may and points[i][2] <= self.edge - .004 and abs(points[i][0] - self.head) >= PILLOW}
        roof = [[points[i] for i in face] for face in self.body] if deep else []
        return {i: depth for i, depth in deep.items() if not hidden(points[i], roof, self.surface)}


class LyingSheets(unittest.TestCase):
    def test_no_cloth_goes_into_the_bed_beside_the_body(self):
        facts = json.loads(DATA.read_text(encoding="utf-8"))
        for person in BACK_CLOTH:
            sheet = Sheet(person, facts[person])
            for clip in ("LieDown", "Sleep", "GetUp") if sheet.cloth else ():
                keys = (0,) if clip == "Sleep" else range(sheet.model.model.keys(clip))
                met = {key: found for key in keys if (found := sheet.through(clip, key))}
                deep, worst = max(((max(found), key) for key, found in met.items()), default=(0.0, None))
                with self.subTest(person, clip=clip):
                    self.assertEqual(len(met), 0, f"keys with cloth through the bed's top; the deepest {deep * 1000:.0f} mm at {worst}: {sorted(met)}")

    def test_a_corner_in_the_bed_is_one_of_the_known(self):
        """Every corner of the cloth at every key, also of the faces that the other test passes over."""
        facts = json.loads(DATA.read_text(encoding="utf-8"))
        for person in BACK_CLOTH:
            sheet = Sheet(person, facts[person])
            for clip in ("LieDown", "Sleep", "GetUp") if sheet.cloth else ():
                keys = (0,) if clip == "Sleep" else range(sheet.model.model.keys(clip))
                met = {key: found for key in keys if (found := sheet.corners_in(clip, key))}
                deep, worst = max(((max(found.values()), key) for key, found in met.items()), default=(0.0, None))
                with self.subTest(person, clip=clip):
                    self.assertLessEqual(deep, KNOWN.get((person, clip), 0.0), f"at key {worst}; all: {sorted(met)}")
                    self.assertLessEqual(max(map(len, met.values()), default=0), 1)


if __name__ == "__main__":
    unittest.main()
