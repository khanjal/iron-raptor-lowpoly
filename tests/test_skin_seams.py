"""A cut made into a skin splits both faces beside each edge it crosses: a point on one face's edge only is shut at rest and opens as the two bend
apart (art/scripts/fresh_mesh.py). The bodies with cut-in details, but the Reptilians, which tests/test_reptilian.py looks at; add an id to SKINS."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from peoplerig import PEOPLE, ROOT, Skinned  # noqa: E402
from test_reptilian import junctions  # noqa: E402

SKINS = ("GP_Nordic_01", "GP_Nordic_02", "GP_Nordic_03", "GP_Nordic_04", "GP_Nordic_05",
         "GP_Nordic_06", "GP_Nordic_07", "GP_Nordic_08", "GP_Nordic_09")


class Seams(unittest.TestCase):
    def test_no_point_lies_on_another_faces_edge(self):
        models = [(a["id"], Skinned(ROOT / "site" / a["glb"])) for a in PEOPLE if a["id"] in SKINS]
        self.assertEqual(len(models), len(SKINS))
        for aid, model in models:
            with self.subTest(aid):
                found = junctions(model)
                self.assertEqual(len(found), 0, f"{len(found)} points on an edge, the first at {[model.points[v] for v, _a, _b in found[:3]]}")


if __name__ == "__main__":
    unittest.main()
