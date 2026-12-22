"""A compost bin, a newspaper box, a kerbside recycling tub and a street litter bin (docs/assets/briefs/containers-street.md).

Run through tools/build_site_assets.py, group "street_bins".
"""

from math import radians
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_inlay as inlay
import fresh_lib as lib
import furniture_shapes as shapes
from fresh_lib import Prop, block, chamfered, frame, lathe, prism, sweep
from mathutils import Matrix, Vector

BIN, IRON, STEEL, BLACK = "roof_green", "metal_dark", "metal_galv", "black"
LID = BLACK
NEWS, PAPER, PRINT, GLASS = "label_blue", "paper", "fabric_grey", "clear_glass"
TUB, CAN, CAP = "truck_blue", "metal_galv", "golden"
CARD, TAPE = "tan", "crust"
SLATS, LINER = "tractor_green", BLACK
HINGE = "hinge"

PIECES, piece = lib.registry()


def _square(u, hx, hy):
    """A point round a rectangle: u in 0..4, one unit a side, from the front left corner counter-clockwise."""
    side = int(u) % 4
    t = u - int(u)
    corners = ((-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy))
    a, b = Vector(corners[side]), Vector(corners[(side + 1) % 4])
    return a.lerp(b, t)


def _sides(cuts):
    """The u positions round all four sides, each side cut at `cuts`."""
    return [side + c for side in range(4) for c in cuts] + [4.0]


# ===== Compost bin ==============================================================================================
def _half(z):
    """Half the width of the compost bin's outside at height z."""
    return 0.35 - 0.08 * z / 0.86


def _compost_walls(p):
    """Four tapering walls with rows of slots through them and the opening for the hatch at the foot of the front."""
    cuts = (0.0, 0.12, 0.44, 0.56, 0.88)
    us = _sides(cuts)
    vs = [0.0, 0.04, 0.24, 0.36, 0.4, 0.5, 0.54, 0.64, 0.68, 0.86]
    slots = {3, 5, 7}

    def solid(i, j):
        side, k = divmod(i, len(cuts))
        if side == 0 and k in (1, 2, 3) and j == 1:
            return False
        return not (j in slots and k in (1, 3))

    def place(u, v, w):
        h = _half(v) - w * 0.012
        q = _square(u, h, h)
        return (q.x, q.y, v)

    inlay.lattice(p, BIN, us, vs, place, solid, wrap=True)


@piece("CompostBin")
def compost_bin():
    """A tapered, slotted compost bin with a hinged lid and a hatch at the foot that opens onto the hollow."""
    p = Prop("GC_CompostBin_01")
    _compost_walls(p)
    hinge_y, hinge_z = -_half(0.022) - 0.008, 0.022
    for a, b in ((-0.15, -0.11), (0.11, 0.15)):
        lathe(p, IRON, [(a, 0.006), (b, 0.006)], centre=(hinge_y, hinge_z), axis="x", n=8)
        block(p, IRON, (a, hinge_y, 0.012), (b, hinge_y + 0.012, 0.032))
    with p.part("Hatch", pivot=(0.0, hinge_y, hinge_z), kind=HINGE, axis="x", limit=90):
        door = [(-_half(0.028) - 0.012, 0.028), (-_half(0.028) - 0.0006, 0.028), (-_half(0.256) - 0.0006, 0.256), (-_half(0.256) - 0.012, 0.256)]
        prism(p, LID, door, -0.275, 0.275, plane="x")
        lathe(p, IRON, [(-0.11, 0.006), (0.11, 0.006)], centre=(hinge_y, hinge_z), axis="x", n=8)
        block(p, IRON, (-0.045, -_half(0.22) - 0.03, 0.21), (0.045, -_half(0.22) - 0.01, 0.226))
    pivot_y, pivot_z = 0.292, 0.867
    for x in (-0.16, 0.16):
        block(p, IRON, (x - 0.04, _half(0.83) - 0.004, 0.81), (x + 0.04, pivot_y, 0.8605))         # under the lid's edge
        block(p, IRON, (x - 0.04, 0.287, 0.855), (x - 0.0155, pivot_y + 0.001, pivot_z))            # up to the pin, behind it
        lathe(p, IRON, [(x - 0.04, 0.006), (x - 0.015, 0.006)], centre=(pivot_y, pivot_z), axis="x", n=8)
    with p.part("Lid", pivot=(0.0, pivot_y, pivot_z), kind=HINGE, axis="x", limit=-105):
        prism(p, LID, chamfered(0, 0, 0.285, 0.285, 0.03), 0.861, 0.885, bevel=0.006)
        prism(p, LID, chamfered(0, 0, 0.21, 0.21, 0.04), 0.882, 0.9, bevel=0.006)
        block(p, IRON, (-0.06, -0.275, 0.884), (0.06, -0.245, 0.9), cut=0.005)
        for x in (-0.16, 0.16):
            lathe(p, IRON, [(x - 0.015, 0.006), (x + 0.015, 0.006)], centre=(pivot_y, pivot_z), axis="x", n=8)
            block(p, IRON, (x - 0.015, 0.275, 0.864), (x + 0.015, pivot_y, 0.874))
    return p


# ===== Newspaper box ============================================================================================
def _front_page(p, x0, x1, z0, z1, y):
    """The paper on show: a headline bar, a picture and grey lines for the text."""
    marks = [(PRINT, inlay.rect(x0 + 0.025, z1 - 0.07, x1 - 0.025, z1 - 0.035)), (PRINT, inlay.rect(x0 + 0.025, z1 - 0.21, x0 + 0.13, z1 - 0.095))]
    for k in range(9):
        z = z1 - 0.105 - 0.027 * k
        left = x0 + 0.15 if k < 4 else x0 + 0.025
        marks.append((PRINT, inlay.rect(left, z - 0.008, x1 - 0.025 - 0.02 * (k % 3 == 2), z)))
    inlay.slab(p, PAPER, inlay.rect(x0, z0, x1, z1), inlay.plane((0, y, 0), (1, 0, 0), (0, 0, 1)), 0.008, marks)


def _news_cabinet(p):
    """The open-fronted cabinet: floor, top, back, sides and the two fixed strips above and below the door."""
    for lo, hi in (((-0.22, -0.18, 0.45), (0.22, 0.18, 0.468)), ((-0.22, -0.18, 1.122), (0.22, 0.18, 1.14)),
                   ((-0.22, 0.162, 0.468), (0.22, 0.18, 1.122)), ((-0.22, -0.18, 0.468), (-0.202, 0.162, 1.122)),
                   ((0.202, -0.18, 0.468), (0.22, 0.162, 1.122)), ((-0.202, -0.18, 0.468), (0.202, -0.162, 0.52)),
                   ((-0.202, -0.18, 1.04), (0.202, -0.162, 1.122))):
        block(p, NEWS, lo, hi)


@piece("NewsBox")
def news_box():
    """A newspaper box on a pedestal: a door hinged at its lower edge with a clear window, papers behind it and a coin head on top."""
    p = Prop("GC_NewsBox_01")
    block(p, IRON, (-0.2, -0.16, 0.0), (0.2, 0.16, 0.014), cut=0.004)
    for x in (-0.16, 0.16):
        for y in (-0.125, 0.125):
            lathe(p, STEEL, [(0.012, 0.012), (0.022, 0.012)], centre=(x, y), n=6)
    block(p, NEWS, (-0.05, -0.05, 0.012), (0.05, 0.05, 0.452))
    _news_cabinet(p)
    block(p, PAPER, (-0.15, -0.15, 0.468), (0.15, 0.08, 0.54))
    for z in (0.486, 0.504, 0.522):
        inlay.face_towards(p, PRINT, [(-0.14, -0.1505, z), (0.14, -0.1505, z), (0.14, -0.1505, z + 0.004), (-0.14, -0.1505, z + 0.004)], (0, -1, 0))
    _front_page(p, -0.15, 0.15, 0.539, 0.99, -0.12)
    block(p, IRON, (-0.02, -0.113, 0.9), (0.02, 0.163, 0.93))
    block(p, NEWS, (-0.12, -0.11, 1.138), (0.12, 0.11, 1.163))
    block(p, NEWS, (-0.11, -0.085, 1.16), (0.11, 0.085, 1.165))
    slot = [(BLACK, inlay.rect(0.03, 1.19, 0.042, 1.232)), (STEEL, inlay.rect(-0.07, 1.185, -0.01, 1.235))]
    inlay.slab(p, NEWS, chamfered(0.0, 1.2, 0.105, 0.05, 0.02), inlay.plane((0, -0.085, 0), (1, 0, 0), (0, 0, 1)), 0.17, slot)
    pivot_y, pivot_z = -0.188, 0.52
    for x in (-0.15, 0.15):
        for a, b in ((x - 0.035, x - 0.012), (x + 0.012, x + 0.035)):
            lathe(p, STEEL, [(a, 0.006), (b, 0.006)], centre=(pivot_y, pivot_z), axis="x", n=8)
            block(p, STEEL, (a, -0.19, 0.497), (b, -0.179, 0.518))
    with p.part("Door", pivot=(0.0, pivot_y, pivot_z), kind=HINGE, axis="x", limit=95):
        outer, hole = chamfered(0.0, 0.782, 0.205, 0.256, 0.008), chamfered(0.0, 0.79, 0.165, 0.2, 0.008)
        frame(p, NEWS, outer, hole, -0.194, -0.1805, bevel=0.002, plane="y")
        prism(p, GLASS, chamfered(0.0, 0.79, 0.17, 0.205, 0.008), -0.189, -0.185, plane="y")
        for x in (-0.15, 0.15):
            lathe(p, STEEL, [(x - 0.012, 0.006), (x + 0.012, 0.006)], centre=(pivot_y, pivot_z), axis="x", n=8)
        for x in (-0.06, 0.06):
            block(p, STEEL, (x - 0.008, -0.214, 1.008), (x + 0.008, -0.192, 1.022))
        sweep(p, STEEL, [(-0.075, -0.214, 1.015), (0.075, -0.214, 1.015)], 0.008, n=8)
    return p


# ===== Recycling tub ============================================================================================
def _tub_walls(p):
    """Tapering walls with a hand hole through each end."""
    cuts = (0.0, 0.3, 0.7)
    vs = [0.0, 0.255, 0.3, 0.34]

    def solid(i, j):
        side, k = divmod(i, len(cuts))
        return not (side % 2 == 1 and k == 1 and j == 1)

    def place(u, v, w):
        q = _square(u, 0.27 + 0.11 * v - w * 0.009, 0.175 + 0.09 * v - w * 0.009)
        return (q.x, q.y, v)

    inlay.lattice(p, TUB, _sides(cuts), vs, place, solid, wrap=True)


# what lies in the tub, as (along its axis, radius) pairs
_BOTTLE_KIND, _CAN_KIND = "bottle", "can"
_BOTTLE = ((0.0, 0.035), (0.006, 0.039), (0.2, 0.039), (0.25, 0.016), (0.318, 0.014))
_BIG = ((0.0, 0.043), (0.012, 0.05), (0.262, 0.05), (0.338, 0.017), (0.374, 0.015))
_JUG = ((0.0, 0.064), (0.014, 0.074), (0.19, 0.074), (0.255, 0.022), (0.295, 0.019))
_SHAPES = {_BOTTLE_KIND: _BOTTLE, "big": _BIG, "jug": _JUG}


# the flattened box stands on its edge against the back wall
def _card_matrix():
    return Matrix.Translation(Vector((-0.02, 0.163, 0.167))) @ Matrix.Rotation(radians(-5), 4, "X")


# Each bottle and can where it came to rest when let into the tub against the others: (kind, colour, where its foot is, heading,
# tilt from upright in degrees).
_LOAD = (
    ("jug", "clear_water", (-0.0799999982, -0.0450000018, 0.0120000001), 0, 0),
    ("jug", "clear_glass", (0.0659999996, -0.0250000004, 0.0120000001), 0, 0),
    ("big", "clear_green", (-0.00999999978, 0.0869999975, 0.0120000001), 0, 0),
    (_BOTTLE_KIND, "glass_brown", (-0.209999993, 0.0599999987, 0.0285133999), 0, 27.78125),
    (_BOTTLE_KIND, "clear_brown", (0.219999999, -0.0500000007, 0.0205653552), 180, 13.828125),
    (_BOTTLE_KIND, "glass_green", (-0.155000001, -0.0500000007, 0.353562504), 8, 93),
    (_CAN_KIND, "label_red", (-0.0500000007, 0.00499999989, 0.397312492), 40, 81),
    (_CAN_KIND, "label_blue", (0.0900000036, -0.0599999987, 0.390812486), 150, 63),
    (_CAN_KIND, "paint_yellow", (0.0500000007, -0.131999999, 0.0450000018), 0, 90),
    (_CAN_KIND, "tractor_green", (0.228, 0.108000003, 0.0120000001), 0, 0),
    (_CAN_KIND, "food_orange", (-0.214000002, -0.134000003, 0.0120000001), 0, 0),
)


def _turn(heading, tilt):
    return Matrix.Rotation(radians(heading), 4, "Z") @ Matrix.Rotation(radians(tilt), 4, "Y")


def _bottle(p, profile, colour, matrix):
    before = shapes.snapshot(p)
    inlay.turned(p, colour, profile, 10)
    top = profile[-1][0]
    lathe(p, CAP, [(top - 0.002, 0.017), (top + 0.012, 0.017)], n=8)
    shapes.move_since(p, before, matrix)


def _can(p, label, matrix):
    """A drinks can with a label band."""
    before = shapes.snapshot(p)
    rings = [inlay.ring(10, r, t) for t, r in ((0.0, 0.028), (0.008, 0.033), (0.022, 0.033), (0.095, 0.033), (0.108, 0.033), (0.116, 0.028))]
    inlay.shell(p, rings, lambda i, k: label if i == 2 else CAN, caps=(CAN, CAN))
    shapes.move_since(p, before, matrix)


@piece("RecyclingTub")
def recycling_tub():
    """An open kerbside tub with hand holes in its ends, heaped with bottles, cans and a flattened box."""
    p = Prop("GC_RecyclingTub_01")
    _tub_walls(p)
    block(p, TUB, (-0.262, -0.167, 0.0), (0.262, 0.167, 0.012))
    frame(p, TUB, chamfered(0, 0, 0.318, 0.213, 0.012), chamfered(0, 0, 0.297, 0.194, 0.004), 0.33, 0.352, bevel=0.003)
    before = shapes.snapshot(p)
    fold = [(TAPE, inlay.rect(-0.012, -0.155, 0.012, 0.155))]
    inlay.slab(p, CARD, inlay.rect(-0.15, -0.155, 0.15, 0.155), inlay.plane((0, -0.008, 0), (1, 0, 0), (0, 0, 1)), 0.016, fold)
    shapes.move_since(p, before, _card_matrix())
    for kind, colour, foot, heading, tilt in _LOAD:
        matrix = Matrix.Translation(Vector(foot)) @ _turn(heading, tilt)
        if kind == _CAN_KIND:
            _can(p, colour, matrix)
        else:
            _bottle(p, _SHAPES[kind], colour, matrix)
    return p


# ===== Litter bin ===============================================================================================
def _slat(p, deg):
    """One flat upright slat of the bin's side, from the foot ring to the top ring."""
    turn = Matrix.Rotation(radians(deg), 4, "Z")
    before = shapes.snapshot(p)
    block(p, SLATS, (0.272, -0.024, 0.065), (0.284, 0.024, 0.815))
    shapes.move_since(p, before, turn)


@piece("LitterBin")
def litter_bin():
    """A street litter bin of upright steel slats round a liner, under a domed top with an opening."""
    p = Prop("GR_LitterBin_01")
    lathe(p, SLATS, [(0.0, 0.25), (0.0, 0.29), (0.012, 0.3), (0.075, 0.3), (0.075, 0.25)], n=20, wrap=True)
    lathe(p, IRON, [(0.012, 0.0005), (0.012, 0.252), (0.03, 0.252), (0.03, 0.0005)], n=20)
    for k in range(20):
        _slat(p, 18 * k)
    lathe(p, SLATS, [(0.8, 0.262), (0.8, 0.292), (0.865, 0.3), (0.865, 0.262)], n=20, wrap=True)
    lathe(p, LINER, [(0.028, 0.0005), (0.028, 0.222), (0.855, 0.245), (0.872, 0.262), (0.872, 0.236), (0.855, 0.232), (0.04, 0.212),
                     (0.04, 0.0005)], n=20)
    dome = ((0.865, 0.262), (0.865, 0.3), (0.93, 0.287), (0.99, 0.24), (1.035, 0.175), (1.05, 0.138), (1.038, 0.13), (1.022, 0.166),
            (0.978, 0.228), (0.922, 0.272))
    lathe(p, SLATS, dome, n=20, wrap=True)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Props")
