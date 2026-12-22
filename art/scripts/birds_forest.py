"""The forest birds (docs/assets/briefs/forest-animals.md), as species dicts for bird_kit.py. The great horned owl: 0.55 m bill to tail, 1.25 m wingspan.

Run in Blender:  import runpy; runpy.run_path(r"<repo>/art/scripts/birds_forest.py", run_name="__main__")  (builds GN_GreatHornedOwl_01)
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bird_kit
import common


def _disc(cx, cz, rx, rz, n=8):
    return [(cx + rx * math.cos(math.tau * i / n), cz + rz * math.sin(math.tau * i / n)) for i in range(n)]


def _face():
    """The face disc (x > 0 half, mirrored): a black edge with the rust half disc in it, a pale rim round the eye and the pale V running up to the tufts."""
    return [(_disc(3.7, 43.4, 3.7, 4.3), "K", True),
            (_disc(3.55, 43.4, 3.05, 3.65), "R", True),
            ([(-0.45, 40.4), (0.45, 40.4), (0.55, 44.6), (3.2, 47.4), (4.9, 49.4), (3.3, 49.4), (0.0, 46.4), (-3.3, 49.4), (-4.9, 49.4), (-3.2, 47.4), (-0.55, 44.6)], "W", False)]


def _bars():
    """Four irregular rows of dark bars across the chest, mirrored (x > 0, and a middle one at 0)."""
    rows = ((31.0, ((0.0, 1.8), (4.4, 1.7))), (26.0, ((2.4, 2.1), (6.6, 1.3))), (21.0, ((4.6, 2.2),)), (16.5, ((0.0, 2.0),)))
    return [(z + (0.35 if x > 3 else 0.0), x, hw, 0.65, "B") for z, row in rows for x, hw in row]


# The folded wing, as rows of (y, z) on the flank from the leading edge to the trailing edge: the shoulder coverts, the wing coverts, the secondaries with their
# notched edge and the primaries, whose fingers reach back past the tail's root. The same outlines, turned by the bones, are the open wing.
_SHOULDER = (((-3.6, 32.8), (0.4, 35.6), (7.0, 34.6), (13.0, 30.6)),
             ((-5.8, 28.6), (0.0, 28.6), (7.0, 27.6), (13.6, 25.4)),
             ((-4.6, 25.6), (0.4, 25.8), (7.0, 24.4), (13.4, 22.8)))
_COVERT = (((-6.2, 31.0), (-1.0, 32.0), (5.0, 31.6), (11.0, 29.6)),
           ((-7.0, 25.6), (-1.4, 25.0), (5.0, 24.2), (11.6, 23.8)),
           ((-5.6, 21.6), (-0.6, 20.4), (5.0, 19.8), (11.8, 20.4)))
_SECOND = (((-6.4, 27.0), (-1.6, 28.0), (3.4, 27.6), (8.4, 26.4), (13.0, 24.4)),
           ((-5.6, 19.6), (-0.8, 18.6), (4.2, 18.2), (9.6, 18.4), (14.0, 20.6)),
           ((-3.6, 16.0), (2.0, 13.4), (4.8, 16.0), (10.6, 13.6), (15.0, 18.4)))
_PRIMARY = (((-5.6, 29.8), (-0.6, 27.6), (4.6, 25.0), (10.4, 22.4), (15.0, 19.4)),
            ((-2.6, 18.6), (3.0, 17.6), (8.0, 17.2), (12.6, 17.2), (16.8, 17.8)),
            ((-0.6, 14.0), (5.6, 11.6), (9.0, 15.2), (15.0, 11.4), (19.0, 14.8)))

OWL = {
    "name": "GreatHornedOwl",
    "colours": {"A": "brown_coat", "D": "dark_brown", "B": "bark", "C": "cream", "W": "egg_white", "R": "rust", "K": "black", "Y": "paint_yellow", "P": "rubber",
                "G": "enamel_white", "H": "tan", "T": "hair_grey", "L": "black_b", "N": "black_c", "U": "tan_d"},
    "trunk": ((8.4, 2.6, 4.8, 4.6, 4.8), (10.4, 2.0, 8.0, 7.6, 7.4), (18.0, 1.2, 9.6, 9.0, 8.8), (25.0, 0.2, 10.0, 10.0, 9.2), (31.0, -0.6, 9.8, 9.6, 8.8),
              (37.5, -1.4, 8.2, 8.0, 7.4), (42.0, -2.0, 5.6, 5.4, 5.0)),
    "trunk_letter": "C", "back_letter": "A", "back_block": "D", "back_from": 1.6,
    "trunk_patches": (([(-4.8, 39.4), (4.8, 39.4), (5.4, 36.4), (2.6, 34.6), (0.0, 35.8), (-2.6, 34.6), (-5.4, 36.4)], "G"),),
    "trunk_marks": _bars(), "blend": (13.0, 24.0, 38.0),
    "head": ((37.2, -2.0, 5.8, 5.8, 5.8), (40.0, -2.4, 7.8, 7.6, 7.0), (43.2, -2.6, 8.6, 8.2, 7.4), (46.4, -2.4, 8.4, 7.8, 7.0), (48.8, -2.1, 7.0, 6.2, 5.8),
             (50.2, -1.8, 4.4, 3.8, 3.8)),
    "head_letter": "H", "head_back_y": 0.0, "face_y": -9.0,
    "face": _face(),
    "eyes": {"x": 3.4, "z": 44.0, "r": 1.75, "pupil": 1.05, "letter": "Y", "ring_letter": "K", "pupil_letter": "P", "glint": "G"},
    "bill": ((0.3, 42.4, 0.75, 0.65), (-0.8, 41.9, 0.65, 0.65), (-1.3, 40.6, 0.12, 0.14)), "bill_letter": "P",
    "tufts": ((5.4, -4.2, 47.2, 1.6, 1.1), (7.2, -4.0, 50.8, 1.05, 0.8), (8.9, -3.8, 54.0, 0.12, 0.12)), "tuft_letter": "D",
    "wings": {"shoulder": (-2.0, 34.0), "x": 10.0, "toe": 0.2, "hinge": 0.7,
              "bones": ((13.0, (0.98, -0.2), (0.97, -0.22)), (16.0, (-0.98, -0.2), (0.98, -0.15)), (22.0, (0.86, -0.51), (0.98, 0.18))),
              "plates": ({"bone": "Wing3", "layer": 0.0, "rows": _PRIMARY, "bands": ("D", "A")},
                         {"bone": "Wing2", "layer": 0.45, "rows": _SECOND, "bands": ("A", "D")},
                         {"bone": "Wing2", "layer": 0.9, "rows": _COVERT, "bands": ("H", "B")},
                         {"bone": "Wing1", "layer": 1.35, "rows": _SHOULDER, "bands": ("A", "D"), "root": True})},
    "tail": {"base": (5.0, 20.0), "tip": (14.0, 3.0),
             "feathers": ({"bone": "Tail", "x": 0.0, "width": 5.2, "layer": 0.45, "bands": "ADA"},
                          {"bone": "TailL", "x": 2.2, "width": 3.4, "layer": -0.15, "bands": "DAD"},
                          {"bone": "TailR", "x": -2.2, "width": 3.4, "layer": -0.15, "bands": "DAD"})},
    "legs": {"x": 4.5, "top": 13.0, "foot_z": 1.4, "radius": 2.3, "letter": "C", "toe_letter": "T", "claw_letter": "K", "talon": 1.0,
             "toes": (("Toes", -6.0, 4.4), ("Toes", 30.0, 4.0), ("HindToes", 148.0, 3.8), ("HindToes", 195.0, 3.4))},
    "spine": (((0, 4.0, 13.0), (0, 1.4, 22.0)), ((0, 1.4, 22.0), (0, -0.8, 33.0)), ((0, -0.8, 33.0), (0, -2.0, 38.0)), ((0, -2.0, 38.0), (0, -2.0, 48.0))),
}

BIRDS = {"great_horned_owl": OWL}


if __name__ == "__main__":
    built, _, _ = bird_kit.build(OWL)
    print(common.stats(built))
