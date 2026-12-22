"""No face of a container or street piece flickers against another of a different colour in the same plane (see tests/glbflicker.py)."""
import unittest

from tests.glbflicker import flicker
from tests.test_containers_street import pieces
from tests.test_flush_marks import MODELS, triangles


class StreetFlicker(unittest.TestCase):
    def test_no_piece_flickers(self):
        for aid in pieces():
            with self.subTest(aid):
                self.assertEqual(flicker(triangles(MODELS / f"{aid}.glb")), [])


if __name__ == "__main__":
    unittest.main()
