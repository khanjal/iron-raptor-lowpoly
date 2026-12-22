"""Gym pieces: the folding (telescopic) bleachers, pulled out.

Run:  blender --python art/scripts/school_gym.py
Sizes are in docs/assets/briefs/school.md. Front is -Y (the lowest row); the back stands against a wall at +Y.

Bleachers_02 is the same, folded.
Bleachers_01 (3.66 x 3.05 x 1.45 to the top seat, back rail to 2.0)
Five rows, each a unit 0.58 behind and 0.245 above the one before. A unit is:
  seat      two wooden planks, top at 0.43 + 0.245 i                     on the riser and two brackets
  riser     steel board under the seat's front                           down to just over the row below
  deck      footboard behind the seat, the feet of the row above         at the foot of the riser, on the beams
  beams     four under the deck, back to the posts                       deck to posts
  posts     four, at the rear, each on a wheel, braced with an X         beams to floor
Row1..Row4 (front first) slide back (+Y) under the rows above until all five risers stand in one wall. The rows' posts are set
at different depths and widths so that they pass each other. The top row is fixed and carries the back rail.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import furniture_shapes as furniture
import school_lib as school
from mathutils import Matrix

SEAT, DECK, RISER, FRAME, WHEEL = "wood_light", "wood_grey", "metal_galv", "metal_dark", "rubber"

ROWS, PITCH, RISE, FIRST = 5, 0.58, 0.245, 0.43
FRONT = -1.54
HALF = 1.83
WHEEL_R = 0.05
# a footboard reaches 4 cm under the riser of the row behind, so no slot shows between the rows from above; the posts stand behind
# that again, or the folded rows' footboards would pass through them. The top row has no row behind it.
DECK_END, TOP_DECK = 0.63, 0.56
POST_Y = 0.616
FOLDED_DEPTH = 0.80                # from the top row's front to the back of its wheels

PIECES, piece = school.registry()


def _post_places(row):
    """The x of a row's four posts: each row's pairs are 10 cm further in than the row in front."""
    outer, inner = 1.76 - 0.1 * row, 0.62 - 0.1 * row
    return (-outer, -inner, inner, outer)


def _boards(p, y, top, deck_end):
    for near, far in ((0.0, 0.128), (0.132, 0.26)):
        school.kit.block(p, SEAT, (-HALF, y + near, top - 0.045), (HALF, y + far, top), r=0.01, bev=0.006, axis="x")
    school.block(p, RISER, (-HALF + 0.02, y + 0.012, top - 0.244), (HALF - 0.02, y + 0.032, top - 0.04))
    school.block(p, DECK, (-HALF + 0.012, y + 0.028, top - 0.211), (HALF - 0.012, y + deck_end, top - 0.185))


def _supports(p, row, y, top):
    """Beams, posts, wheels and braces of one row."""
    post_y = y + POST_Y + 0.032 * row
    places = _post_places(row)
    for x in places:
        school.block(p, FRAME, (x - 0.018, y + 0.03, top - 0.235), (x + 0.018, post_y + 0.01, top - 0.207))
        school.block(p, FRAME, (x - 0.02, post_y - 0.0125, WHEEL_R), (x + 0.02, post_y + 0.0125, top - 0.222))
        school.kit.disc(p, WHEEL, (x, post_y, WHEEL_R), WHEEL_R, 0.052, n=8, axis="x")
    for x in places[1:3]:                                               # the seat's rear brackets, on the inner beams
        school.block(p, FRAME, (x - 0.015, y + 0.19, top - 0.19), (x + 0.015, y + 0.22, top - 0.043))
    high = top - 0.25
    for first, second in (places[:2], places[2:]):
        if high < 0.3:
            school.block(p, FRAME, (first, post_y - 0.008, 0.12), (second, post_y + 0.008, 0.15))
            continue
        school.lib.rod(p, FRAME, (first, post_y - 0.006, 0.13), (second, post_y - 0.006, high), 0.011, n=4)
        school.lib.rod(p, FRAME, (first, post_y + 0.006, high), (second, post_y + 0.006, 0.13), 0.011, n=4)


def _front_legs(p, y, top):
    """The first row has nothing in front of it to lean on, so it gets short legs under its beams' front ends."""
    for x in _post_places(0):
        school.block(p, FRAME, (x - 0.02, y + 0.05, 0.02), (x + 0.02, y + 0.078, top - 0.22))
        school.glide(p, x, y + 0.064, 0.03, 0.03)


def _back_rail(p, y, top):
    rail_y = y + 0.54
    for x in (-1.8, -0.9, 0.0, 0.9, 1.8):
        school.bent_tube(p, FRAME, [(x, rail_y, top - 0.21), (x, rail_y, top + 0.56)], 0.021)
    for z in (top + 0.28, top + 0.57):
        school.bent_tube(p, FRAME, [(-1.82, rail_y, z), (1.82, rail_y, z)], 0.022)


def _row(p, row):
    y, top = FRONT + PITCH * row, FIRST + RISE * row
    _boards(p, y, top, TOP_DECK if row == ROWS - 1 else DECK_END)
    _supports(p, row, y, top)
    if row == 0:
        _front_legs(p, y, top)
    if row == ROWS - 1:
        _back_rail(p, y, top)


@piece("Bleachers01")
def bleachers():
    p = school.Prop("SL_Bleachers_01")
    for row in range(ROWS - 1):
        with p.part(f"Row{row + 1}", pivot=(0.0, FRONT + PITCH * row, 0.0), kind="slide", axis="y",
                    limit=PITCH * (ROWS - 1 - row)):
            _row(p, row)
    _row(p, ROWS - 1)
    return p


@piece("Bleachers02")
def bleachers_folded():
    """The same five rows pushed back under the top one, one wall of boards, with nothing that moves."""
    p = school.Prop("SL_Bleachers_02")
    middle = FRONT + PITCH * (ROWS - 1) + FOLDED_DEPTH / 2
    for row in range(ROWS):
        before = furniture.snapshot(p)
        _row(p, row)
        furniture.move_since(p, before, Matrix.Translation((0.0, PITCH * (ROWS - 1 - row) - middle, 0.0)))
    return p


if __name__ == "__main__":
    school.run(PIECES, "School")
