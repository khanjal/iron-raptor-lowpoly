"""Cafeteria pieces: the mobile folding lunch table with its twelve stools, open.

Run:  blender --python art/scripts/school_canteen.py
Sizes are in docs/assets/briefs/school.md. The table runs along x; the sitters face each other across y.

LunchTable_01 (3.66 x 1.50 x 0.74)
  tops      two laminate halves, 0.76 wide, a seam and hinge in the middle    on the rails
  tower     four uprights on swivel casters round the fold, cross tubes       under the middle of the top
  hinge     a pin across under the seam with a knuckle for each half          between the tower and the top rails
  struts    a diagonal from each upright out to the rails under each half      what folds the table up
  rails     a long tube under each half's two sides, a lower one for stools    from the tower to the end legs
  end legs  an inverted U with two glides under each half                      under the rails
  stools    six a side, 0.33 across and 0.43 high, each pair on one bent tube  the tube is welded under the low rails
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import school_lib as school

TOP, EDGE, FRAME, STOOL, UNDER = "laminate", "dark_brown", "metal_galv", "truck_blue", "wood_grey"
PIN = "metal_dark"

LENGTH, WIDTH, HEIGHT, THICK = 3.66, 0.76, 0.74, 0.035
SEAM = 0.003
UNDERSIDE = HEIGHT - THICK
RAIL_Z, RAIL_Y = UNDERSIDE - 0.018, 0.27
LOW_Z, LOW_Y = 0.24, 0.20
STOOL_Z, STOOL_Y, STOOL_R = 0.43, 0.585, 0.165
STOOL_XS = (0.33, 0.92, 1.51)
END_X, TOWER_X = 1.24, 0.085
CASTER_TOP, CASTER_R = 0.13, 0.05

PIECES, piece = school.registry()


def _stool_pair(p, x):
    """Two round seats and the one bent tube that carries them both."""
    under = LOW_Z - 0.029                       # welded to the low rails: the tube's top sinks into them
    path = [(x, -STOOL_Y, STOOL_Z - 0.03), (x, -STOOL_Y + 0.07, under), (x, STOOL_Y - 0.07, under),
            (x, STOOL_Y, STOOL_Z - 0.03)]
    school.bent_tube(p, FRAME, path, 0.019, bend=0.07, n=5, seg=1)
    for s in (-1, 1):
        # a rounded edge and a seat that dips 7 mm to its middle
        school.lib.lathe(p, STOOL, [(STOOL_Z - 0.045, STOOL_R - 0.016), (STOOL_Z - 0.016, STOOL_R), (STOOL_Z, STOOL_R - 0.015),
                                    (STOOL_Z - 0.007, STOOL_R * 0.55)], centre=(x, s * STOOL_Y), n=12)


def _half(p, s):
    """One half of the table (s = -1 left, +1 right): top, rails, end legs, struts and stools."""
    inner, outer = s * SEAM, s * LENGTH / 2
    school.laminate_top(p, ((inner + outer) / 2, 0.0), (abs(outer - inner), WIDTH), HEIGHT, thick=THICK, top=TOP, edge=EDGE,
                        under=UNDER, radius=0.03, band=0.018, seg=2)
    for y in (-RAIL_Y, RAIL_Y):
        lo, hi = sorted((s * 0.03, s * (LENGTH / 2 - 0.08)))
        school.block(p, FRAME, (lo, y - 0.018, RAIL_Z - 0.018), (hi, y + 0.018, RAIL_Z + 0.019))
    for y in (-LOW_Y, LOW_Y):
        school.bent_tube(p, FRAME, [(s * TOWER_X, y, LOW_Z), (s * (STOOL_XS[-1] + 0.015), y, LOW_Z)], 0.02)
    # the end leg frame: up one side, across under the top, down the other
    x = s * END_X
    school.bent_tube(p, FRAME, [(x, -RAIL_Y - 0.03, 0.0), (x, -RAIL_Y, RAIL_Z - 0.01), (x, RAIL_Y, RAIL_Z - 0.01),
                                (x, RAIL_Y + 0.03, 0.0)], 0.022, bend=0.06, seg=1)
    for y in (-RAIL_Y - 0.03, RAIL_Y + 0.03):
        school.glide(p, x, y, 0.032, 0.03)
    school.bent_tube(p, FRAME, [(x, -RAIL_Y - 0.02, LOW_Z), (x, RAIL_Y + 0.02, LOW_Z)], 0.018, n=4)
    for y in (-RAIL_Y, RAIL_Y):
        school.bent_tube(p, FRAME, [(s * TOWER_X, y, 0.34), (s * 0.52, y, RAIL_Z)], 0.018, n=6)
    for stool_x in STOOL_XS:
        _stool_pair(p, s * stool_x)


def _tower(p):
    """The middle that the halves fold up about: four uprights on casters, cross tubes and the hinge pin."""
    pin_z = RAIL_Z - 0.035
    for x in (-TOWER_X, TOWER_X):
        for y in (-RAIL_Y, RAIL_Y):
            school.bent_tube(p, FRAME, [(x, y, CASTER_TOP - 0.004), (x, y, pin_z + 0.01)], 0.024)
            school.caster(p, x, y, CASTER_TOP, radius=CASTER_R, yaw=90 if x > 0 else -90)
        school.bent_tube(p, FRAME, [(x, -RAIL_Y, LOW_Z), (x, RAIL_Y, LOW_Z)], 0.02)
    for y in (-RAIL_Y, RAIL_Y):
        school.bent_tube(p, FRAME, [(-TOWER_X, y, CASTER_TOP + 0.02), (TOWER_X, y, CASTER_TOP + 0.02)], 0.018)
        school.kit.disc(p, PIN, (0.0, y, pin_z), 0.03, 0.06, n=8, axis="y")
        for s in (-1, 1):
            # each half's hinge ear, from its rail down to the pin, and the tower's arm up to it
            school.block(p, FRAME, (min(s * 0.012, s * 0.06), y - 0.014, pin_z - 0.012), (max(s * 0.012, s * 0.06), y + 0.014, RAIL_Z))
            school.bent_tube(p, FRAME, [(s * TOWER_X, y, pin_z), (s * 0.022, y, pin_z)], 0.018, n=4)
    school.bent_tube(p, PIN, [(0.0, -RAIL_Y - 0.04, pin_z), (0.0, RAIL_Y + 0.04, pin_z)], 0.011)


@piece("LunchTable01")
def lunch_table():
    p = school.Prop("SL_LunchTable_01")
    for s in (-1, 1):
        _half(p, s)
    _tower(p)
    return p


if __name__ == "__main__":
    school.run(PIECES, "School")
