"""The fish bowl leaves the room its notes promise: the goldfish swims round the middle of it and may not meet the plant, the stones or the water line."""
import unittest
from math import hypot
from pathlib import Path

from tests import glbrig

BOWL = Path(__file__).resolve().parents[1] / "site" / "models" / "GD_FishBowl_01.glb"
FREE_RADIUS, FREE_FROM, FREE_TO = 0.082, 0.05, 0.155
STEPS = 12


def face_points(path):
    """Points spread over every triangle of the GLB, in glTF axes (y up)."""
    doc, binary = glbrig.read(path)
    for mesh in doc["meshes"]:
        for prim in mesh["primitives"]:
            points = glbrig.accessor(doc, binary, prim["attributes"]["POSITION"])
            order = [i[0] if isinstance(i, (tuple, list)) else i for i in glbrig.accessor(doc, binary, prim["indices"])]
            for k in range(0, len(order), 3):
                a, b, c = (points[i] for i in order[k:k + 3])
                for u in range(STEPS + 1):
                    for v in range(STEPS + 1 - u):
                        w = STEPS - u - v
                        yield tuple((u * p + v * q + w * r) / STEPS for p, q, r in zip(a, b, c))


class FishBowl(unittest.TestCase):
    def test_nothing_stands_where_the_fish_swims(self):
        level = [p for p in face_points(BOWL) if FREE_FROM <= p[1] <= FREE_TO]
        self.assertGreater(len(level), 1000, "looked at nothing")
        nearest = min(hypot(x, z) for x, _, z in level)
        self.assertGreaterEqual(nearest, FREE_RADIUS)


if __name__ == "__main__":
    unittest.main()
