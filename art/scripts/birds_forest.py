"""The forest birds (docs/assets/briefs/forest-animals.md), as species dicts for bird_kit.py. The great horned owl: 0.50 m to the crown on its perch, 0.53 to the
tufts, 1.25 m wingspan.

Run in Blender:  import runpy; runpy.run_path(r"<repo>/art/scripts/birds_forest.py", run_name="__main__")  (builds GN_GreatHornedOwl_01)
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bird_kit
import common

# the letters that are used more than once in the outlines below
_BROWN, _DARK, _BARK = "A", "D", "B"


def _disc(cx, cz, rx, rz, n=8):
    return [(cx + rx * math.cos(math.tau * i / n), cz + rz * math.sin(math.tau * i / n)) for i in range(n)]


def _face():
    """The face disc (x > 0 half, mirrored): a thin black edge with the rust half disc in it, and the pale V whose arms are the brows, running into the tufts."""
    return [(_disc(4.1, 43.7, 4.1, 4.6), "K", True),
            (_disc(3.95, 43.7, 3.6, 4.15), "R", True),
            ([(-0.5, 40.4), (0.5, 40.4), (0.65, 45.2), (3.4, 47.3), (6.0, 49.1), (4.5, 49.4), (0.0, 46.7), (-4.5, 49.4), (-6.0, 49.1), (-3.4, 47.3), (-0.65, 45.2)], "W", False)]


# The folded wing's rows, top to bottom: (height, front angle, back angle, lift, notch, the colour of the stretch below). Angles round the trunk from its side (0)
# to its back (90). The coverts, a pale edge, the secondaries, a pale edge and the primaries down to the point.
_SHIELD = ((36.4, -6, 58, -0.3, 0.0, _BROWN), (34.0, -18, 66, 0.9, 0.0, _BROWN), (29.5, -24, 72, 1.3, 0.0, _BROWN), (24.6, -18, 76, 1.4, 1.3, "H"),
           (23.2, -17, 76, 1.5, 1.3, _BARK), (18.0, -4, 78, 1.3, 0.0, _DARK), (14.4, 16, 80, 1.4, 1.2, "H"), (13.2, 18, 80, 1.5, 1.2, _DARK), (9.4, 46, 80, 1.9, 0.0, _DARK))

# The open wing drawn full size (left side): stations from the root to the hand as (x, leading edge y, trailing edge y, thickness), then five primaries as
# (leading y, trailing y at their base, tip x, tip y)
_STATIONS = ((4.5, -4.0, 13.0, 2.6), (14.0, -7.5, 16.5, 2.6), (22.0, -9.0, 17.0, 2.3), (31.0, -10.0, 16.0, 1.8), (40.0, -11.0, 14.0, 1.3), (48.0, -9.0, 11.5, 0.9))
_FINGERS = ((-9.0, -4.4, 60.5, -10.5), (-5.2, -0.4, 62.5, -5.0), (-1.2, 3.8, 61.5, 1.0), (3.0, 7.8, 58.5, 7.0), (6.8, 11.3, 54.0, 12.0))
# per stretch: the upper coverts, greater coverts and flight feathers; beneath, pale and barred
_UPPER = ("ABA", "ABD", "ABA", "ADD", "DDB")
_LOWER = ("CCC", "HHH", "CCC", "HHH", "CCC")

OWL = {
    "name": "GreatHornedOwl",
    "colours": {"A": "brown_coat", "D": "dark_brown", "B": "bark", "C": "cream", "W": "egg_white", "R": "rust", "K": "black", "Y": "paint_yellow", "P": "rubber",
                "G": "enamel_white", "H": "tan", "T": "hair_grey"},
    # the lower body set back: the bird sits upright but leaning, its back one curve from the crown to the tail
    "body_y": -2.5,
    "profile": ((7.0, 6.6, 4.8, 4.0, 4.6), (9.4, 5.9, 8.2, 6.8, 6.8), (12.5, 4.8, 9.9, 8.4, 8.2), (17.0, 3.2, 11.0, 9.6, 9.3), (23.0, 1.2, 11.5, 10.4, 10.4),
                (29.0, -0.3, 11.3, 10.1, 10.2), (34.0, -1.0, 10.7, 9.6, 9.8), (38.4, -1.0, 9.7, 9.3, 9.7)),
    "trunk_ends": (7.0,), "collar_in": (36.6, 0.82),
    # (height, depth of the band, its zigzag, the columns left pale): the rows get finer and closer downwards
    "bars": ((12.2, 0.6, 0.45, (11,)), (15.4, 0.7, 0.5, (0, 10)), (18.8, 0.85, 0.55, (1, 9)), (22.6, 0.95, 0.6, (11,)), (26.6, 1.1, 0.65, (0, 10)), (31.0, 1.2, 0.7, (1, 9))),
    "bib_z": (34.0, 1.0), "collar_z": (38.4, 0.7),
    "trunk_letter": "C", "bar_letter": _DARK, "bib_letter": "G", "back_letter": _BROWN, "back_block": _DARK,
    "blocks": {(3, 4), (7, 3), (9, 5), (11, 4), (5, 5)},
    "blend": (10.0, 20.0, 33.0, 38.0),
    "head": ((35.0, -1.0, 8.3, 8.3, 8.3), (38.4, -1.0, 9.0, 9.0, 9.0), (40.2, -1.0, 9.5, 9.4, 9.5), (43.0, -1.0, 9.6, 9.4, 9.4), (46.0, -1.0, 9.2, 9.2, 8.3),
             (48.3, -1.0, 7.9, 8.4, 6.1), (49.6, -0.9, 5.4, 6.4, 3.5), (50.2, -0.8, 2.4, 3.0, 1.4)),
    "head_letter": "H", "face_from": 40.0, "face_y": -9.8,
    "face": _face(), "head_edge": ((-4.2, 50.0), (3.2, 37.6)),   # (y, z): the brown of the back of the head begins behind one line from the ear tuft down to the neck
    "eyes": {"x": 3.9, "z": 44.1, "r": 1.8, "rim": 0.42, "pupil": 1.08, "letter": "Y", "ring_letter": "K", "pupil_letter": "P", "glint": "G"},
    "bill": ((0.3, 42.4, 0.8, 0.7), (-0.9, 41.8, 0.7, 0.7), (-1.35, 40.3, 0.12, 0.14)), "bill_letter": "P",
    "tufts": ((5.8, -7.2, 47.6, 2.7, 1.9), (7.15, -6.05, 50.4, 1.6, 1.2), (8.5, -4.5, 52.6, 0.12, 0.12)), "tuft_letters": "DHA",
    "shield": _SHIELD, "shield_tip": (2.4, 17.4, 6.0), "shield_free": 9.5, "shield_pivot": (0.5, 1.0, 23.0),
    "wing": {"pivot": (4.5, -1.0, 31.0), "stations": _STATIONS, "camber": 0.6, "scallop": 2.4, "fingers": _FINGERS, "finger_base": 45.0, "finger_letters": (("D", "B"), "H"),
             "upper": _UPPER, "lower": _LOWER, "bones": ((22.0, -1.0), (40.0, -1.0), (57.0, -0.5)), "blend": ((17.0, 27.0), (35.0, 45.0)),
             "swept": ((35, 15, -65), (-15, 18, -65), (50, 22, -65))},
    "tail": {"base": (9.6, 13.5), "tip": (18.8, 1.8), "widths": (7.0, 9.0), "thick": (3.6, 2.2), "letters": "ADADAD"},
    "legs": {"foot_x": 4.5, "letter": "C", "knee": 6.0, "toe_letter": "T", "claw_letter": "K", "talon": 1.0,
             "rings": ((4.0, 0.8, 11.0, 3.4), (4.5, 0.2, 5.4, 2.9), (4.5, -0.2, 1.6, 1.4)),
             "toes": (("Toes", -6.0, 4.4), ("Toes", 30.0, 4.0), ("HindToes", 148.0, 3.8), ("HindToes", 195.0, 3.4))},
    "spine": (((0, 6.0, 13.0), (0, 1.4, 23.0)), ((0, 1.4, 23.0), (0, -1.0, 33.0)), ((0, -1.0, 33.0), (0, -1.0, 38.0)), ((0, -1.0, 38.0), (0, -1.0, 48.0))),
}

BIRDS = {"great_horned_owl": OWL}


if __name__ == "__main__":
    built, _, _ = bird_kit.build(OWL)
    print(common.stats(built))
