"""Five more desk chairs: a racing-style gaming chair, a mesh task chair, a padded executive chair, a wooden banker's chair and a ball chair.

Run:  python art/scripts/cube_chairs.py
Front is -Y, origin on the floor under the column. Seat and arms are where GO_Chair_Office_01 has them (seat 0.53 m high at its top, arm pads
0.70 m high and 0.30 m out), so that whoever sits in that one sits in these. Parts tables: docs/assets/briefs/workspace-decor.md.
"""

from math import cos, pi, radians, sin
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import cube_lib as cube
from cube_lib import Prop
import fresh_lib as lib
from decor_shapes import paint
from furniture_shapes import pad
from mathutils import Vector

PIECES, piece = lib.registry()

BLACK, TYRE, CHROME = "black", "office_dark", "metal_galv"
BASE = "black_b"                # black as well, so that the base can be painted apart from the padding
HUB = (0.0, -0.02)
SEAT = 0.53                     # the top of the seat
ARM_X, ARM_TOP = 0.30, 0.697    # the arm pads of GO_Chair_Office_01
PLATE = 0.425                   # the plate under the seat, on top of the column


def _under(p, colour=BASE, rod=CHROME, reach=0.30, tyre=TYRE):
    """What is under the seat: star, column and plate."""
    cube.star_base(p, colour, tyre, HUB, reach)
    cube.gas_lift(p, colour, rod, HUB, 0.16, PLATE)
    pad(p, colour, (0, 0, PLATE), (0.26, 0.24, 0.044), c=0.05, e=0.008)


def _shell(p, colour, rows):
    """An upright pad, wings forward: each row is (height, half width, front of its middle, how far the wings come forward, thickness)."""
    rings = []
    for z, w, y, wing, thick in rows:
        front = [(-w, y - wing), (-w * 0.58, y), (w * 0.58, y), (w, y - wing)]
        rear = [(w, y - wing + thick * 0.55), (w * 0.58, y + thick), (-w * 0.58, y + thick), (-w, y - wing + thick * 0.55)]
        rings.append([Vector((x, d, z)) for x, d in front + rear])
    p.loft_rings(colour, rings)


def _cushion_seat(p, colour, half, front, back, low, top, wing=0.0, crown=0.0):
    """A seat pad with a rolled front edge; `wing` raises its two sides, `crown` its middle."""
    def ring(y, k, drop):
        w = half * k
        return [Vector((x, y, z)) for x, z in (
            (-w * 0.9, low), (w * 0.9, low), (w, low + 0.03), (w * 0.97, top + wing - drop), (w * 0.72, top + wing * 0.25 - drop),
            (w * 0.4, top + crown - drop), (-w * 0.4, top + crown - drop), (-w * 0.72, top + wing * 0.25 - drop),
            (-w * 0.97, top + wing - drop), (-w, low + 0.03))]

    depth = back - front
    p.loft_rings(colour, [ring(front, 0.86, (top - low) * 0.5), ring(front + depth * 0.1, 0.97, 0.008), ring(front + depth * 0.4, 1.0, 0.0),
                          ring(back - depth * 0.08, 0.96, 0.0), ring(back, 0.86, (top - low) * 0.35)])


def _t_arm(p, post, rest, root, soft=0.27):
    """A post from under the seat up to a flat arm pad."""
    for s in (-1, 1):
        lib.sweep(p, post, [(s * 0.12, 0.03, root), (s * 0.272, 0.03, root + 0.006), (s * ARM_X, 0.03, root + 0.05), (s * ARM_X, 0.02, ARM_TOP - 0.03)],
                  [0.018, 0.02, 0.024, 0.022], n=4)
        pad(p, rest, (s * ARM_X, -0.015, ARM_TOP - 0.017), (0.085, soft, 0.034), c=0.026, e=0.01)


# ---- gaming chair --------------------------------------------------------------------------------------------------------------------

def _gaming_back(p, y):
    """The bucket back: shoulders that come forward, two slots for a harness, a head piece above them."""
    _shell(p, BLACK, [(0.50, 0.19, y(0.50), 0.03, 0.07), (0.62, 0.225, y(0.62), 0.065, 0.085), (0.78, 0.215, y(0.78), 0.07, 0.08),
                      (0.98, 0.265, y(0.98), 0.065, 0.075), (1.06, 0.262, y(1.06), 0.05, 0.07), (1.105, 0.235, y(1.105), 0.03, 0.055)])
    for x, w in ((-0.172, 0.066), (0.0, 0.085), (0.172, 0.066)):                      # what is left between and beside the slots
        p.box(BLACK, (x, y(1.13) + 0.024, 1.13), (w, 0.04, 0.075), rot=(-9, 0, 0))
    _shell(p, BLACK, [(1.155, 0.222, y(1.155), 0.022, 0.055), (1.19, 0.215, y(1.19), 0.02, 0.06), (1.29, 0.155, y(1.29), 0.01, 0.055),
                      (1.325, 0.12, y(1.325), 0.006, 0.035)])


@piece("ChairGaming")
def gaming():
    p = Prop("GO_Chair_Gaming_01")
    red = "cloth_red"

    def y(z):
        return 0.185 + (z - 0.50) * 0.16

    _under(p, reach=0.315)
    _cushion_seat(p, BLACK, 0.262, -0.275, 0.20, 0.445, SEAT, wing=0.045)
    _gaming_back(p, y)
    for s in (-1, 1):                                                                 # the recline joints beside the seat
        lib.lathe(p, TYRE, [(s * 0.185, 0.05), (s * 0.245, 0.05)], centre=(0.165, 0.50), axis="x", n=8)
    # the coloured panels are in the cover: down the seat's sides, down the back's sides and over the head
    paint(p, BLACK, [(red, [(s * 0.115, -0.30), (s * 0.19, -0.30), (s * 0.19, 0.16), (s * 0.115, 0.16)]) for s in (-1, 1)],
          view=(0, 0, 1), where=lambda c: 0.5 < c.z < 0.6 and c.y < 0.17)
    for s in (-1, 1):
        stripe = [(s * 0.128, 0.60), (s * 0.19, 0.60), (s * 0.205, 1.03), (s * 0.15, 1.09), (s * 0.128, 1.09)]
        paint(p, BLACK, [(red, stripe)], where=lambda c: 0.55 < c.z < 1.11 and c.y > 0.1)
    paint(p, BLACK, [(red, [(-0.06, 1.20), (0.06, 1.20), (0.085, 1.31), (-0.085, 1.31)])], where=lambda c: c.z > 1.17)
    lumbar, neck = y(0.68) - 0.028, y(1.135) - 0.022
    pad(p, red, (0, lumbar, 0.675), (0.25, 0.085, 0.15), c=0.03, e=0.028)
    pad(p, red, (0, neck, 1.14), (0.24, 0.07, 0.105), c=0.025, e=0.024)
    _t_arm(p, BASE, TYRE, 0.425)
    return p


# ---- mesh task chair ----------------------------------------------------------------------------------------------------------------

def _mesh_line(z):
    """Where the mesh is at height z: (half width, middle, how far its sides come forward)."""
    t = (z - 0.60) / 0.50
    return 0.205 + 0.05 * sin(pi * min(1.0, t * 0.75)) - 0.04 * max(0.0, t - 0.7), 0.222 - 0.03 * sin(pi * t * 0.9) + 0.045 * t, 0.045


@piece("ChairMesh")
def mesh():
    p = Prop("GO_Chair_Mesh_01")
    frame, weave = "office_grey", TYRE
    _under(p, frame, CHROME, reach=0.315, tyre="rubber")
    _cushion_seat(p, weave, 0.25, -0.275, 0.20, 0.447, SEAT, wing=0.006, crown=-0.004)
    # the frame of the back: a closed loop, with the mesh stretched across it as level bands
    levels = [0.60 + 0.50 * k / 5 for k in range(6)]
    right = [Vector((w, y - side, z)) for z in levels for w, y, side in (_mesh_line(z),)]
    left = [Vector((-v.x, v.y, v.z)) for v in reversed(right)]
    low, high = (Vector((0, _mesh_line(z)[1], z + off)) for z, off in ((levels[0], -0.022), (levels[-1], 0.022)))
    lib.sweep(p, frame, [low, *right, high, *left], 0.017, n=5, closed=True)
    for k in range(11):
        z = 0.622 + 0.456 * k / 10
        w, y, side = _mesh_line(z)
        across = [(-w, y - side), (-w * 0.5, y - side * 0.2), (w * 0.5, y - side * 0.2), (w, y - side)]
        lib.skin(p, weave, [[Vector((x, d + off, z + up)) for off, up in ((-0.003, -0.012), (0.003, -0.012), (0.003, 0.012), (-0.003, 0.012))]
                            for x, d in across])
    spine = [(0, 0.08, 0.432), (0, 0.27, 0.45), (0, 0.325, 0.60), (0, 0.31, 0.84), (0, _mesh_line(1.10)[1] + 0.02, 1.10)]
    lib.sweep(p, frame, spine, [0.03, 0.03, 0.026, 0.022, 0.018], n=4)
    lib.sweep(p, frame, [(-0.244, 0.172, 0.79), (-0.14, 0.25, 0.78), (-0.05, 0.277, 0.775), (0.05, 0.277, 0.775), (0.14, 0.25, 0.78), (0.244, 0.172, 0.79)], 0.014, n=4)      # the lumbar bar
    p.box(frame, (0, 0.285, 0.775), (0.05, 0.07, 0.05))                                 # which the spine holds
    # the head rest on its stalk
    top = spine[-1][1]
    lib.sweep(p, frame, [(0, top, 1.09), (0, top + 0.02, 1.15), (0, top - 0.012, 1.215)], 0.014, n=4)
    _shell(p, weave, [(1.165, 0.12, top - 0.045, 0.015, 0.03), (1.19, 0.145, top - 0.045, 0.028, 0.04), (1.26, 0.145, top - 0.035, 0.028, 0.04),
                      (1.285, 0.115, top - 0.03, 0.015, 0.03)])
    _t_arm(p, frame, BLACK, 0.425)
    return p


# ---- executive chair ----------------------------------------------------------------------------------------------------------------

@piece("ChairExecutive")
def executive():
    p = Prop("GO_Chair_Executive_01")
    hide, wood = "leather_brown", "wood_dark"
    _under(p, wood, CHROME, reach=0.315)
    _cushion_seat(p, hide, 0.265, -0.285, 0.21, 0.447, SEAT - 0.006, crown=0.008)
    p.box(BLACK, (0, 0.2, 0.452), (0.3, 0.12, 0.03))                                    # the bracket from the plate to the back
    # the back: a flat shell behind, plump rolls of hide in front, one over the other
    _shell(p, hide, [(0.445, 0.225, 0.245, 0.0, 0.03), (0.62, 0.265, 0.25, 0.0, 0.035), (1.02, 0.275, 0.285, 0.0, 0.035), (1.145, 0.225, 0.31, 0.0, 0.025)])
    rolls = ((0.525, 0.645, 0.235), (0.645, 0.765, 0.25), (0.765, 0.885, 0.255), (0.885, 1.005, 0.255), (1.005, 1.15, 0.245))
    for low, high, w in rolls:
        middle, deep = (low + high) / 2, (high - low) / 2
        rest = 0.25 + (middle - 0.62) * 0.088
        rings = []
        for x, k in ((-w, 0.55), (-w + 0.035, 0.94), (0, 1.0), (w - 0.035, 0.94), (w, 0.55)):
            lean = 0.018 * (abs(x) / w) ** 2
            rings.append([Vector((x, rest - lean + out * 0.062 * k, middle + up * deep * (0.55 + 0.45 * k)))
                          for out, up in ((0.45, -1.0), (-0.55, -0.92), (-1.0, -0.4), (-1.0, 0.4), (-0.55, 0.92), (0.45, 1.0))])
        p.loft_rings(hide, rings)
    for s in (-1, 1):                                                                    # bent wooden arms with a hide pad
        arm = [(s * 0.225, -0.13, 0.452), (s * 0.292, -0.15, 0.50), (s * ARM_X, -0.16, 0.62), (s * ARM_X, -0.12, ARM_TOP - 0.032),
               (s * ARM_X, 0.10, ARM_TOP - 0.032), (s * 0.29, 0.22, 0.68), (s * 0.245, 0.285, 0.66)]
        lib.sweep(p, wood, arm, [0.022, 0.024, 0.024, 0.026, 0.026, 0.022, 0.018], n=4)
        pad(p, hide, (s * ARM_X, -0.015, ARM_TOP - 0.013), (0.07, 0.22, 0.026), c=0.02, e=0.009)
    return p


# ---- banker's chair -----------------------------------------------------------------------------------------------------------------

@piece("ChairBanker")
def banker():
    p = Prop("GO_Chair_Banker_01")
    wood, iron = "wood_light", "metal_dark"
    cube.star_base(p, wood, BLACK, HUB, 0.285, arms=4, hub_z=0.17, tip_z=0.085, thick=0.03, first=-45.0)
    lib.pin(p, iron, HUB, 0.018, 0.18, 0.45, n=8)                                        # the screw it is raised on
    lib.pin(p, iron, HUB, 0.045, 0.2, 0.225, n=8)
    p.box(iron, (0, 0, 0.452), (0.22, 0.3, 0.02))
    # a thick seat, hollowed for the sitter and rounded in front
    def outline(k, z):
        pts = [(-0.24, -0.16), (-0.19, -0.255), (0.19, -0.255), (0.24, -0.16), (0.235, 0.12), (0.15, 0.225), (-0.15, 0.225), (-0.235, 0.12)]
        return [Vector((x * k, y * k, z)) for x, y in pts]
    p.loft_rings(wood, [outline(0.9, 0.46), outline(1.0, 0.478), outline(1.0, SEAT - 0.006), outline(0.94, SEAT), outline(0.55, SEAT - 0.012)])
    # one bent rail for arms and back, on turned spindles
    rail = [(-0.285, -0.17, 0.675), (-ARM_X, -0.04, 0.682), (-0.295, 0.10, 0.69), (-0.225, 0.215, 0.725), (-0.1, 0.268, 0.755), (0.1, 0.268, 0.755),
            (0.225, 0.215, 0.725), (0.295, 0.10, 0.69), (ARM_X, -0.04, 0.682), (0.285, -0.17, 0.675)]
    rings = []
    for i, here in enumerate(rail):
        before, after = Vector(rail[max(i - 1, 0)]), Vector(rail[min(i + 1, len(rail) - 1)])
        side = (after - before).cross(Vector((0, 0, 1))).normalized()
        wide = 0.036 if i in (0, 1, 8, 9) else 0.03
        up = Vector((0, 0, 0.015))
        rings.append([Vector(here) + side * wide - up, Vector(here) + side * wide + up, Vector(here) - side * wide + up, Vector(here) - side * wide - up])
    lib.skin(p, wood, rings)
    crest = [(x, 0.305 - abs(x) * 0.42, z) for x, z in ((-0.19, 0.80), (-0.1, 0.835), (0.1, 0.835), (0.19, 0.80))]
    lib.skin(p, wood, [[Vector((x, y - 0.012, 0.735)), Vector((x, y + 0.014, 0.735)), Vector((x, y + 0.03, z)), Vector((x, y + 0.006, z))] for x, y, z in crest])
    spindles = [((-0.215, -0.13), (-0.288, -0.13, 0.679)), ((-0.215, 0.02), (-0.298, 0.03, 0.686)), ((-0.195, 0.13), (-0.262, 0.155, 0.707))]
    spindles += [((x * 0.72, 0.195), (x, 0.262 - abs(x) * 0.12, 0.745)) for x in (-0.15, -0.05)]
    for (x, y), (u, v, z) in spindles:
        for s in (-1, 1):
            foot, head = Vector((s * x, y, SEAT - 0.012)), Vector((s * u, v, z))
            lib.sweep(p, wood, [foot, foot.lerp(head, 0.4), head], [0.009, 0.015, 0.009], n=5)
    return p


# ---- ball chair ---------------------------------------------------------------------------------------------------------------------

@piece("ChairBall")
def ball_chair():
    """A 52 cm exercise ball in a ring on casters, with a low back bar: the ball gives a little under its own weight."""
    p = Prop("GO_Chair_Ball_01")
    ball, frame = "fabric_blue", TYRE
    middle, radius = 0.295, 0.26
    n = 14
    rings = []
    for k in range(9):
        a = -pi / 2 + pi * (k + 0.5) / 9
        rings.append([Vector((radius * cos(a) * cos(2 * pi * j / n), radius * cos(a) * sin(2 * pi * j / n), middle + radius * 0.94 * sin(a)))
                      for j in range(n)])
    lib.skin(p, ball, rings)
    low = 0.155                                                                          # the ring the ball lies in
    hold = (radius ** 2 * (1 - ((low + 0.012 - middle) / (radius * 0.94)) ** 2)) ** 0.5
    lib.lathe(p, frame, [(low - 0.03, hold + 0.055), (low + 0.004, hold + 0.05), (low + 0.014, hold - 0.002), (low - 0.03, hold - 0.045)], n=16, wrap=True)
    for k in range(5):
        a = radians(-90 + 72 * k)
        out = (cos(a), sin(a))
        root, tip = hold + 0.01, hold + 0.08
        lib.sweep(p, frame, [(out[0] * root, out[1] * root, low - 0.013), (out[0] * tip, out[1] * tip, 0.088)], [0.03, 0.022], n=4)
        cube.caster(p, (out[0] * (tip - 0.012), out[1] * (tip - 0.012), 0.09), out, BLACK, frame)
    for s in (-1, 1):                                                                    # two bars up to the back pad
        lib.sweep(p, frame, [(s * 0.1, hold + 0.02, low - 0.012), (s * 0.1, hold + 0.075, 0.2), (s * 0.095, 0.325, 0.5), (s * 0.085, 0.322, 0.72)], 0.013, n=5)
    _shell(p, frame, [(0.645, 0.15, 0.3, 0.03, 0.035), (0.675, 0.18, 0.295, 0.045, 0.045), (0.765, 0.18, 0.3, 0.045, 0.045), (0.795, 0.15, 0.31, 0.03, 0.035)])
    return p


if __name__ == "__main__":
    common.palette_image()
    lib.run(PIECES, "Furniture")
