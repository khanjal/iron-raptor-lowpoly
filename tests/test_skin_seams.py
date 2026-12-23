"""A cut made into a skin splits both faces beside each edge it crosses: a point on one face's edge only is shut at rest and opens as the two bend
apart (art/scripts/fresh_mesh.py). For every body whose details are cut into it; add its id to SKINS."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glbrig  # noqa: E402
from peoplerig import PEOPLE, ROOT, Skinned  # noqa: E402

SKINS = ("GP_Nordic_01",)


def junctions(model):
    """[(vertex, end, end)]: a vertex lying on the edge a face has no partner for. Vertices of one place are one, whatever they are painted."""
    spots = {}
    at = [spots.setdefault(tuple(round(c, 5) for c in p), i) for i, p in enumerate(model.points)]
    sides = {(at[f[k]], at[f[(k + 1) % 3]]) for f in model.faces for k in range(3)}
    lone = [(a, b) for a, b in sides if (b, a) not in sides]
    corners = sorted(set(at))
    out = []
    for a, b in lone:
        along = glbrig.sub(model.points[b], model.points[a])
        length = glbrig.dot(along, along)
        for v in corners:
            way = glbrig.sub(model.points[v], model.points[a])
            t = glbrig.dot(way, along) / length
            if .001 < t < .999 and sum((w - d * t) ** 2 for w, d in zip(way, along)) < (2e-5) ** 2:
                out.append((v, a, b))
    return out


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
