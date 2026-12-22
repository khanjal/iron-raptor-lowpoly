"""A footlocker, a rolling tool chest and a wheeled recycling cart, all with moving lids or drawers.

Part of group "street_boxes": fresh_boxes.py runs it.
"""

from math import cos, hypot, pi, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_inlay as inlay
import fresh_lib as lib
import furniture_shapes as shapes
import props_lib
from fresh_lib import Prop, block, chamfered, frame, lathe, prism

ARMY = "fabric_green"
TRIM = "metal_galv"
IRON = "metal_dark"
LEATHER = "dark_brown"
RED = "cloth_red"
BLACK = "black"
RUBBER = "rubber"
CART = "truck_blue"
CART_LID = "label_blue"
ARROW = "paint_white"
HINGE = "hinge"

PIECES, piece = lib.registry()


def _box_ring(hx, hy, z, cy=0.0):
    return [(-hx, cy - hy, z), (hx, cy - hy, z), (hx, cy + hy, z), (-hx, cy + hy, z)]


def _open_top(p, colour, hx, hy, z0, z1, wall, floor):
    """A hollow case, open upwards."""
    rings = [_box_ring(hx, hy, z0), _box_ring(hx, hy, z1), _box_ring(hx - wall, hy - wall, z1), _box_ring(hx - wall, hy - wall, floor)]
    inlay.shell(p, rings, lambda i, k: colour, caps=(colour, colour))


def _open_bottom(p, colour, hx, hy, z0, z1, wall, ceiling):
    """A hollow lid, open downwards."""
    rings = [_box_ring(hx - wall, hy - wall, ceiling), _box_ring(hx - wall, hy - wall, z0), _box_ring(hx, hy, z0), _box_ring(hx, hy, z1)]
    inlay.shell(p, rings, lambda i, k: colour, caps=(colour, colour))


def _band(p, z0, z1):
    """A metal edging strip right round the footlocker."""
    frame(p, TRIM, inlay.rect(-0.404, -0.204, 0.404, 0.204), inlay.rect(-0.394, -0.194, 0.394, 0.194), z0, z1)


def _corners(p, z0, z1):
    """Upright edging on the four corners."""
    for x in (-1, 1):
        for y in (-1, 1):
            block(p, TRIM, (min(x * 0.38, x * 0.403), min(y * 0.18, y * 0.203), z0), (max(x * 0.38, x * 0.403), max(y * 0.18, y * 0.203), z1))


def _caps(p, z0, z1):
    """The pressed corner caps."""
    for x in (-1, 1):
        for y in (-1, 1):
            block(p, TRIM, (min(x * 0.362, x * 0.408), min(y * 0.162, y * 0.208), z0),
                  (max(x * 0.362, x * 0.408), max(y * 0.162, y * 0.208), z1), cut=0.01)


@piece("Footlocker")
def footlocker():
    """A footlocker: hollow case and lid with metal edging and corner caps, a hasp over a lock, two draw latches, strap handles, hinges at the back."""
    p = Prop("GC_Footlocker_01")
    _open_top(p, ARMY, 0.4, 0.2, 0.006, 0.26, 0.012, 0.022)
    _band(p, 0.003, 0.022)
    _band(p, 0.244, 0.2595)
    _corners(p, 0.02, 0.245)
    _caps(p, 0.0, 0.044)
    keyhole = [(-0.002, 0.202), (0.002, 0.202), (0.002, 0.209), (0.004, 0.212), (0.0, 0.216), (-0.004, 0.212), (-0.002, 0.209)]
    inlay.slab(p, IRON, inlay.rect(-0.03, 0.194, 0.03, 0.256), inlay.plane((0, -0.208, 0), (1, 0, 0), (0, 0, 1)), 0.01, [("black", keyhole)])
    for x in (-0.24, 0.24):
        block(p, IRON, (x - 0.03, -0.21, 0.19), (x + 0.03, -0.198, 0.232))
        block(p, IRON, (x - 0.012, -0.218, 0.214), (x + 0.012, -0.206, 0.259))
    for x in (-1, 1):
        for y in (-0.075, 0.075):
            block(p, TRIM, (min(x * 0.397, x * 0.414), y - 0.018, 0.156), (max(x * 0.397, x * 0.414), y + 0.018, 0.19))
        inlay.bar(p, LEATHER, [(x * 0.408, -0.075, 0.173), (x * 0.432, -0.045, 0.155), (x * 0.432, 0.045, 0.155), (x * 0.408, 0.075, 0.173)], 0.011, n=4)
    hinge_y = 0.207
    for x in (-0.25, 0.25):
        shapes.lid_hinge(p, IRON, hinge_y, 0.26, x, 0)
    with p.part("Lid", pivot=(0, hinge_y, 0.26), kind=HINGE, axis="x", limit=-105):
        _open_bottom(p, ARMY, 0.4, 0.2, 0.26, 0.335, 0.012, 0.322)
        _band(p, 0.2605, 0.277)
        _band(p, 0.321, 0.337)
        _corners(p, 0.276, 0.322)
        _caps(p, 0.296, 0.34)
        block(p, IRON, (-0.02, -0.213, 0.262), (0.02, -0.199, 0.286))                               # the hasp, hung in front of the lock case
        block(p, IRON, (-0.02, -0.213, 0.222), (0.02, -0.2086, 0.264))
        for x in (-0.24, 0.24):
            block(p, IRON, (x - 0.018, -0.214, 0.261), (x + 0.018, -0.2, 0.29))
        for x in (-0.25, 0.25):
            shapes.lid_hinge(p, IRON, hinge_y, 0.26, x, 1)
    return p


def _castor(p, x, y, swivel):
    """A castor under the chest; the front pair swivel and carry a brake tab."""
    lib.tube(p, RUBBER, "x", [(x - 0.022, 0.048, 0.048, y, 0.055), (x - 0.014, 0.055, 0.055, y, 0.055),
                             (x + 0.014, 0.055, 0.055, y, 0.055), (x + 0.022, 0.048, 0.048, y, 0.055)], n=12)
    lib.tube(p, TRIM, "x", [(x - 0.032, 0.012, 0.012, y, 0.055), (x + 0.032, 0.012, 0.012, y, 0.055)], n=8)
    for side in (-1, 1):
        block(p, IRON, (x + side * 0.0265 - 0.004, y - 0.02, 0.045), (x + side * 0.0265 + 0.004, y + 0.02, 0.118))
    block(p, IRON, (x - 0.04, y - 0.04, 0.114), (x + 0.04, y + 0.04, 0.131))
    if swivel:
        lathe(p, TRIM, [(0.106, 0.032), (0.116, 0.032)], centre=(x, y), n=10)
        block(p, IRON, (x - 0.03, y - 0.075, 0.085), (x + 0.03, y - 0.035, 0.095))
        block(p, IRON, (x - 0.03, y - 0.042, 0.088), (x + 0.03, y - 0.018, 0.1135))


def _drawer(p, number, z, height):
    """One drawer of the tool chest: a front with a full-width pull, a hollow box behind it, runners on its sides."""
    z0, z1 = z - height / 2, z + height / 2
    with p.part(f"Drawer{number}", pivot=(0, -0.234, z), kind="slide", axis="y", limit=-0.28):
        block(p, RED, (-0.3225, -0.234, z0), (0.3225, -0.216, z1))
        block(p, TRIM, (-0.29, -0.252, z1 - 0.026), (0.29, -0.232, z1 - 0.012), cut=0.004)
        rings = [[(x, y, zz) for x, y in ((-hx, y0), (hx, y0), (hx, y1), (-hx, y1))]
                 for hx, y0, y1, zz in ((0.306, -0.218, 0.2, z0 + 0.008), (0.306, -0.218, 0.2, z1 - 0.016),
                                        (0.298, -0.214, 0.192, z1 - 0.016), (0.298, -0.214, 0.192, z0 + 0.016))]
        inlay.shell(p, rings, lambda i, k: IRON, caps=(IRON, IRON))
        for side in (-1, 1):
            block(p, BLACK, (min(side * 0.305, side * 0.316), -0.214, z - 0.012), (max(side * 0.305, side * 0.316), 0.19, z + 0.012))


@piece("ToolChest")
def tool_chest():
    """A rolling tool chest: four castors, a steel case with five drawers on runners, a push handle and an open till under a lid."""
    p = Prop("GC_ToolChest_01")
    for x in (-0.28, 0.28):
        _castor(p, x, -0.17, True)
        _castor(p, x, 0.17, False)
    for side in (-1, 1):
        block(p, RED, (min(side * 0.325, side * 0.34), -0.23, 0.13), (max(side * 0.325, side * 0.34), 0.23, 0.9))
    block(p, RED, (-0.325, 0.215, 0.13), (0.325, 0.23, 0.9))
    block(p, RED, (-0.325, -0.23, 0.13), (0.325, 0.215, 0.147))
    block(p, RED, (-0.325, -0.23, 0.883), (0.325, 0.215, 0.9))
    fronts, joints = props_lib.stack_fronts(0.149, 0.881, [1.6, 1.35, 1.15, 1.0, 0.9], reveal=0.004)
    for z in joints:
        block(p, RED, (-0.325, -0.214, z - 0.006), (0.325, -0.202, z + 0.006))
    for number, (z, height) in enumerate(reversed(fronts), start=1):
        _drawer(p, number, z, height)
        for side in (-1, 1):
            block(p, BLACK, (min(side * 0.316, side * 0.326), -0.214, z - 0.012), (max(side * 0.316, side * 0.326), 0.215, z + 0.012))
    frame(p, RED, inlay.rect(-0.34, -0.23, 0.34, 0.23), inlay.rect(-0.325, -0.215, 0.325, 0.215), 0.9, 0.975)
    inlay.bar(p, TRIM, [(0.335, -0.13, 0.8), (0.385, -0.13, 0.8), (0.385, 0.13, 0.8), (0.335, 0.13, 0.8)], 0.013, n=8)
    for x in (-0.23, 0.23):
        shapes.lid_hinge(p, IRON, 0.234, 0.975, x, 0)
    with p.part("Lid", pivot=(0, 0.234, 0.975), kind=HINGE, axis="x", limit=-100):
        _open_bottom(p, RED, 0.34, 0.23, 0.975, 1.02, 0.015, 1.006)
        inlay.bar(p, TRIM, [(-0.12, -0.226, 0.998), (-0.12, -0.246, 0.998), (0.12, -0.246, 0.998), (0.12, -0.226, 0.998)], 0.007, n=6)
        for x in (-0.23, 0.23):
            shapes.lid_hinge(p, IRON, 0.234, 0.975, x, 1)
    return p


def _front_y(z):
    return -0.265 - 0.05 * z / 0.97


def _half_x(z):
    return 0.23 + 0.06 * z / 0.97


def _recycle_arrows(cu, cv):
    """Three arrows chasing round a triangle: one bent band with its head, turned a third of the way round twice."""
    radius, half, barb = 0.11, 0.015, 0.033
    corners = [(radius * cos(pi / 2 + 2 * pi * i / 3), radius * sin(pi / 2 + 2 * pi * i / 3)) for i in range(3)]

    def along(i, t, out):
        """A point t of the way along side i, `out` away from the triangle's centre line."""
        a, b = corners[i], corners[(i + 1) % 3]
        length = hypot(b[0] - a[0], b[1] - a[1])
        normal = ((b[1] - a[1]) / length, (a[0] - b[0]) / length)
        return (a[0] + (b[0] - a[0]) * t + normal[0] * out, a[1] + (b[1] - a[1]) * t + normal[1] * out)

    def corner(out):
        grow = (radius + 2 * out) / radius
        return (corners[0][0] * grow, corners[0][1] * grow)

    arrow = [along(2, 0.6, half), corner(half), along(0, 0.32, half), along(0, 0.32, barb), along(0, 0.52, 0.0), along(0, 0.32, -barb),
             along(0, 0.32, -half), corner(-half), along(2, 0.6, -half)]
    marks = []
    for k in range(3):
        c, s = cos(2 * pi * k / 3), sin(2 * pi * k / 3)
        marks.append((ARROW, [(cu + x * c - y * s, cv + x * s + y * c) for x, y in arrow]))
    return marks


def _cart_body(p):
    """The tapered hollow body: rounded-off corners, the back cut in above the wheels, the arrows on its flat front."""
    def ring(z, back, inset):
        hx, front = _half_x(z) - inset, _front_y(z) + inset
        return [(x, y, z) for x, y in chamfered(0, (front + back - inset) / 2, hx, (back - inset - front) / 2, 0.04)]

    levels = ((0.0, 0.17), (0.25, 0.235), (0.97, 0.3))
    outer = [ring(z, back, 0.0) for z, back in levels]
    inner = [ring(z, back, 0.01) for z, back in ((0.97, 0.3), (0.25, 0.235), (0.015, 0.175))]
    rings = outer + inner
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        for k in range(8):
            if i < 2 and k == 6:
                continue                                  # the front: one inlaid face below
            inlay.face(p, CART, [a[k], a[(k + 1) % 8], b[(k + 1) % 8], b[k]])
    for row, step, z in ((rings[0], -1, 0.0), (rings[-1], 1, 0.015)):
        inlay.face(p, CART, row[::step])
    ends = [(z, _half_x(z) - 0.04) for z, _ in levels]
    outline = [(x, z) for z, x in ends] + [(-x, z) for z, x in reversed(ends)]
    inlay.inlay(p, CART, [outline[-1]] + outline[:-1], lambda a, z: inlay.Vector((a, _front_y(z), z)), _recycle_arrows(0.0, 0.6))


@piece("RecyclingBin")
def recycling_bin():
    """A 65 gallon recycling cart: tapered hollow body, rim and catch bar, two wheels on an axle, a lid hinged on the back handle."""
    p = Prop("GC_RecyclingBin_01")
    _cart_body(p)
    frame(p, CART, chamfered(0, -0.008, 0.305, 0.327, 0.045), chamfered(0, -0.008, 0.28, 0.298, 0.04), 0.94, 0.975, bevel=0.005)
    inlay.bar(p, IRON, [(-0.2, -0.305, 0.915), (-0.2, -0.345, 0.915), (0.2, -0.345, 0.915), (0.2, -0.305, 0.915)], 0.012, n=8)
    lib.tube(p, IRON, "x", [(-0.305, 0.012, 0.012, 0.23, 0.125), (0.305, 0.012, 0.012, 0.23, 0.125)], n=8)
    for x in (-0.19, 0.19):
        block(p, CART, (x - 0.035, 0.18, 0.1), (x + 0.035, 0.242, 0.15), cut=0.008)
    for x in (-0.28, 0.28):
        lib.tube(p, RUBBER, "x", [(x - 0.028, 0.11, 0.11, 0.23, 0.125), (x - 0.014, 0.125, 0.125, 0.23, 0.125),
                                 (x + 0.014, 0.125, 0.125, 0.23, 0.125), (x + 0.028, 0.11, 0.11, 0.23, 0.125)], n=14)
        lib.tube(p, IRON, "x", [(x - 0.033, 0.05, 0.05, 0.23, 0.125), (x + 0.033, 0.05, 0.05, 0.23, 0.125)], n=10)
    for x in (-0.255, 0.255):
        block(p, CART, (x - 0.022, 0.29, 0.945), (x + 0.022, 0.35, 0.974), cut=0.008)              # under the lid's edge
        block(p, CART, (x - 0.022, 0.3185, 0.965), (x + 0.022, 0.35, 0.985), cut=0.005)            # up to the rod, behind it
    lib.tube(p, IRON, "x", [(-0.275, 0.015, 0.015, 0.34, 0.99), (0.275, 0.015, 0.015, 0.34, 0.99)], n=8)
    with p.part("Lid", pivot=(0, 0.34, 0.99), kind=HINGE, axis="x", limit=-214):
        prism(p, CART_LID, chamfered(0, -0.016, 0.315, 0.332, 0.05), 0.975, 1.012, bevel=0.008)
        prism(p, CART_LID, chamfered(0, -0.03, 0.26, 0.26, 0.05), 1.008, 1.04, bevel=0.012)
        for x in (-0.13, 0.13):
            block(p, CART_LID, (x - 0.035, 0.3, 0.977), (x + 0.035, 0.345, 1.008))
            lib.tube(p, CART_LID, "x", [(x - 0.035, 0.022, 0.022, 0.34, 0.99), (x + 0.035, 0.022, 0.022, 0.34, 0.99)], n=10)
    return p
