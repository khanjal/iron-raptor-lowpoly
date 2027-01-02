"""What holds for every set of far pieces that came with a brief: its table is right, they are light, stand round the origin on the ground, and have no holes, flicker
or loose parts. A test module mixes `FarSet` into its own TestCase and says which brief, which ids and what is allowed."""

import json
import re
from math import pi

from tests import touching
from tests.glbflicker import flicker
from tests.shellview import holes
from tests.test_elevated import MODELS, ROOT, SWATCHES, VIEWS
from tests.test_flush_marks import triangles

ROW = re.compile(r"^\| (\w+_0\d) \| ([\d.]+) x ([\d.]+) x ([\d.]+) \| ([\d,]+) \|", re.M)
BACKS, MARK = 0.0015, 0.03


def span(tris, axis):
    values = [q[axis] for _, tri in tris for q in tri]
    return min(values), max(values)


class FarSet:
    brief = ""                    # its file in docs/assets/briefs
    ids = ()
    others = ()                   # what the same brief lists for another class
    most = {}                     # triangles, where more than `limit` are allowed
    limit = 900
    off = {}                      # m the middle may be off the origin along x and z, where more than 5 cm are allowed
    low = {}                      # where its lowest point is, when that is not the ground
    mark = MARK
    grow = 0.0                    # by how much the grid of the look for holes gets coarser per meter of the model's longest side: 1 / 15 for ships, 1 / 20 for boats and a pier of 60 m

    @classmethod
    def setUpClass(cls):
        doc = json.loads((ROOT / "site/manifest.json").read_text(encoding="utf-8"))
        cls.assets = {a["id"]: a for a in doc["assets"] if a["id"] in cls.ids}
        cls.tris = {aid: triangles(MODELS / f"{aid}.glb") for aid in cls.assets}

    def each(self, check):
        for aid, tris in self.tris.items():
            with self.subTest(aid):
                check(aid, tris)

    def at(self, aid, *names):
        """The corners of everything in these colors."""
        wanted = {SWATCHES.index(name) for name in names}
        return [q for swatch, tri in self.tris[aid] if swatch in wanted for q in tri]

    def test_the_brief_lists_them_all_with_their_sizes(self):
        text = (ROOT / "docs/assets/briefs" / self.brief).read_text(encoding="utf-8")
        rows = {aid: (*map(float, size), int(count.replace(",", ""))) for aid, *size, count in ROW.findall(text)}
        self.assertEqual((set(rows), set(self.assets)), ({*self.ids, *self.others}, set(self.ids)))

        def check(aid, tris):
            *size, count = rows[aid]
            for axis, want in enumerate(size):
                low, high = span(tris, axis)
                self.assertAlmostEqual(high - low, want, delta=0.01)
            self.assertEqual((len(tris), self.assets[aid]["triangles"]), (count, count))
        self.each(check)

    def test_they_are_light_and_stand_on_the_ground_round_the_origin(self):
        def check(aid, tris):
            self.assertLessEqual(len(tris), self.most.get(aid, self.limit))
            self.assertAlmostEqual(span(tris, 1)[0], self.low.get(aid, 0.0), delta=0.003)
            for axis, most in zip((0, 2), self.off.get(aid, (0.05, 0.05))):
                low, high = span(tris, axis)
                self.assertLess(abs(low + high) / 2, most)
        self.each(check)

    def test_no_backs_of_faces_show(self):
        def check(_, tris):
            solid = [tri for _, tri in tris]
            high = max(y for tri in solid for _, y, _ in tri)
            long = max(b - a for a, b in (span(tris, 0), span(tris, 2)))
            for turn, tilt in VIEWS:
                share, where = holes(solid, turn % (2 * pi), tilt, self.mark * max(1.0, high / 12, self.grow * long))
                self.assertLessEqual(share, BACKS, f"{turn:.1f} round, {tilt} up: {where}")
        self.each(check)

    def test_no_two_colours_lie_in_one_plane(self):
        self.each(lambda _, tris: self.assertFalse(flicker(tris)))

    def test_nothing_floats(self):
        def check(aid, tris):
            drop = self.low.get(aid, 0.0)
            pieces = touching.split("", [tuple((x, -z, y - drop) for x, y, z in tri) for _, tri in tris])
            self.assertFalse([pieces[i].box for i in touching.loose(pieces, touching.FLOOR)])
        self.each(check)
