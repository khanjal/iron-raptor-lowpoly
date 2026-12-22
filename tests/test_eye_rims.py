"""The dark rim round a coloured iris is closed all the way: a kitten's once opened at a corner, and a husky's went under the fur along the bottom."""
import unittest

from tests.eyerim import narrowest, rims

SHARE = 0.6                     # of the rim's usual width: the narrowest it may be anywhere
# name: (the iris' colour, whether to look above the middle: a goat's eyelid covers it there)
EYES = {"CatTabby": ("corn_green", True), "CatTuxedo": ("paint_yellow", True), "CatCalico": ("corn_green", True), "CatSiamese": ("tile_blue", True),
        "CatKitten": ("tile_blue", True), "DogHusky": ("tile_blue", True), "Fox": ("paint_yellow", True), "Sheep": ("paint_yellow", True), "Goat": ("paint_yellow", False)}


class EyeRims(unittest.TestCase):
    def test_every_rim_is_closed(self):
        for name, (iris, above) in EYES.items():
            for side, widths in rims(name, iris, above).items():
                with self.subTest(name, side=side):
                    low, usual = narrowest(widths)
                    self.assertGreater(usual, 0.001, "no rim to speak of")
                    self.assertGreaterEqual(low, SHARE * usual, "the rim thins out or opens")


if __name__ == "__main__":
    unittest.main()
