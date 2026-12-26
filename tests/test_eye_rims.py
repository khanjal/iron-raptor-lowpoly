"""The rim round an iris is closed all the way: a kitten's once opened at a corner, and a husky's went under the fur along the bottom."""
import unittest

from tests.eyerim import narrowest, rims

SHARE = 0.6                     # of the rim's usual width: the narrowest it may be anywhere
# name: (the iris' colour, whether to look above the middle: a goat's eyelid covers it there)
EYES = {"Opossum": ("dark_brown", True), "Skunk": ("dark_brown", True), "CatTabby": ("corn_green", True), "CatTuxedo": ("paint_yellow", True), "CatCalico": ("corn_green", True), "CatSiamese": ("tile_blue", True),
        "CatKitten": ("tile_blue", True), "CatOrange": ("corn_green", True), "CatBlack": ("paint_yellow", True), "CatGrey": ("corn_green", True), "DogHusky": ("tile_blue", True), "Fox": ("paint_yellow", True), "Sheep": ("paint_yellow", True), "Goat": ("paint_yellow", False)}


# the deer's, the bear's and the raccoon's: a paler ring round a dark eye. name: (the iris' colour, the rim's)
PALE = {"DeerDoe": ("black", "cream"), "DeerBuck": ("black", "cream"), "DeerFawn": ("black", "brown_coat"), "Bear": ("dark_brown", "brown_coat"),
        "Raccoon": ("dark_brown", "paint_white")}


class EyeRims(unittest.TestCase):
    def closed(self, name, sides):
        for side, widths in sides.items():
            with self.subTest(name, side=side):
                low, usual = narrowest(widths)
                self.assertGreater(usual, 0.001, "no rim to speak of")
                self.assertGreaterEqual(low, SHARE * usual, "the rim thins out or opens")

    def test_every_dark_rim_is_closed(self):
        for name, (iris, above) in EYES.items():
            self.closed(name, rims(name, iris, above))

    def test_every_pale_rim_is_closed(self):
        for name, (iris, rim) in PALE.items():
            self.closed(name, rims(name, iris, rim=(rim,)))


if __name__ == "__main__":
    unittest.main()
