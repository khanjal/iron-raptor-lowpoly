"""An animal's skin is clean: no triangle without area, next to none thinner than a pin, and no more triangles than its brief allows. Cutting markings into a head
once left a thousand slivers in it that looked right and weighed three times as much."""
import math
import unittest

from tests.glbflicker import flicker
from tests.test_flush_marks import triangles
from tests.test_paw_slide import Skin, path_of

FLAT = 1e-10                    # m2: no area to speak of
THIN = 0.0003                   # m: a triangle lower than this over its longest side is a sliver
SHARE = 0.005                   # of a model's triangles may be slivers (the tips of real points)
# The most triangles the brief (docs/assets/briefs/animals.md) allows.
LIMITS = {name: 3000 for name in ("Sheep", "Cow", "Horse", "Pig", "Goat", "CatTabby", "CatTuxedo", "CatCalico", "CatSiamese", "CatKitten", "CatOrange", "CatBlack", "CatGrey", "DogCollie", "DogHusky",
                                  "DogRetriever", "DogShepherd", "DogBeagle", "DogBulldog", "DogDachshund", "DogStray", "Fox",
                                  "DeerDoe", "DeerBuck", "DeerFawn", "Bear", "Raccoon", "Opossum", "Skunk")}
# the collie with its markings cut into the skin (art/scripts/collie_marks.py) has the cuts' triangles on top
CUT_COAT_LIMITS = {"DogCollieMerle": 3000, "DogCollieBrindle": 3300}
LIMITS.update(CUT_COAT_LIMITS)


def shape(a, b, c):
    """(area, the height over the longest side) of a triangle."""
    area = math.hypot(*_cross([q - p for p, q in zip(a, b)], [q - p for p, q in zip(a, c)])) / 2
    longest = max(math.dist(a, b), math.dist(b, c), math.dist(c, a))
    return area, 2 * area / longest if longest else 0.0


def _cross(u, v):
    return u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]


class CleanMesh(unittest.TestCase):
    def test_skins_are_clean_and_within_their_budget(self):
        for name, limit in LIMITS.items():
            with self.subTest(name):
                skin = Skin(path_of(name))
                shapes = [shape(*(skin.vertices[i][0] for i in t)) for t in skin.triangles]
                self.assertLessEqual(len(shapes), limit, "more triangles than the brief allows")
                self.assertEqual(sum(area < FLAT for area, _ in shapes), 0, "triangles without area")
                self.assertLessEqual(sum(low < THIN for _, low in shapes), SHARE * len(shapes), "slivers")

    def test_no_animal_flickers(self):
        for name in LIMITS:
            with self.subTest(name):
                self.assertEqual(flicker(triangles(path_of(name))), [])


if __name__ == "__main__":
    unittest.main()
