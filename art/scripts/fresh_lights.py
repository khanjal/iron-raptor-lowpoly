"""Street lights and a double meter: an arm lamp, a lamp with two globes, a signal on a mast arm, a signal hung from a wire and two
meters on a yoke (docs/assets/briefs/containers-street.md). The signal head and the meter head are those of fresh_street.py.

Run through tools/build_site_assets.py, group "street_lights".
"""

from math import cos, pi, radians, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_inlay as inlay
import fresh_lib as lib
import furniture_shapes as shapes
from fresh_lib import Prop, block, chamfered, frame, lathe
from fresh_signs import stroke
from fresh_street import HEAD, POLE, _bolts, meter_head, signal_head
from mathutils import Matrix, Vector

BLACK, IRON, GALV, PANE, BULB = "black", "metal_dark", "metal_galv", "clear_glass", "glow_amber"
HAND = "food_orange"

PIECES, piece = lib.registry()


def _moved(p, build, offset):
    """Build a thing about its own origin and set it at `offset`."""
    before = shapes.snapshot(p)
    build()
    shapes.move_since(p, before, Matrix.Translation(Vector(offset)))


def _flange(p, radius, at, colour=POLE):
    """A round foot plate with four bolts."""
    lathe(p, colour, [(0.0, radius), (0.04, radius)], n=16)
    corners = [(at * cos(a), at * sin(a)) for a in (pi / 4, 3 * pi / 4, 5 * pi / 4, 7 * pi / 4)]
    _bolts(p, GALV, corners, 0.04, 0.022)


@piece("ArmLamp")
def arm_lamp():
    """A road lamp: a tapered pole, the arm rising out of it and levelling off, a flat head with its lens underneath."""
    p = Prop("GR_StreetLamp_Arm_01")
    _flange(p, 0.19, 0.145)
    lathe(p, POLE, [(0.035, 0.125), (0.5, 0.11), (7.3, 0.062)], n=14)
    block(p, IRON, (-0.045, -0.118, 0.35), (0.045, -0.1, 0.62), cut=0.006)
    inlay.bar(p, POLE, [(0.0, 0.0, 7.25), (0.0, -0.12, 7.56), (0.0, -0.4, 7.79), (0.0, -0.85, 7.9), (0.0, -2.05, 7.91)],
              (0.06, 0.052, 0.045, 0.04, 0.037), n=8)
    lathe(p, IRON, [(7.22, 0.072), (7.34, 0.066)], n=14)
    block(p, POLE, (-0.17, -2.52, 7.87), (0.17, -1.98, 7.975), cut=0.035)
    block(p, POLE, (-0.09, -2.34, 7.96), (0.09, -2.0, 8.0), cut=0.012)
    block(p, BULB, (-0.105, -2.45, 7.852), (0.105, -2.16, 7.876), cut=0.01)
    return p


def _globe(p, x, z):
    """A hollow glass globe standing open on its collar, the bulb inside."""
    lathe(p, POLE, [(z - 0.19, 0.035), (z - 0.17, 0.085), (z - 0.135, 0.118), (z - 0.112, 0.112)], centre=(x, 0.0), n=12)
    outer = [(z + 0.165 * sin(radians(a)), 0.165 * cos(radians(a))) for a in range(-48, 91, 23)]
    inner = [(z + 0.155 * sin(radians(a)), 0.155 * cos(radians(a))) for a in range(-48, 91, 23)]
    lathe(p, PANE, outer + inner[::-1], centre=(x, 0.0), n=14, wrap=True)
    lathe(p, IRON, [(z - 0.118, 0.026), (z - 0.04, 0.02)], centre=(x, 0.0), n=8)
    lathe(p, BULB, [(z - 0.045, 0.016), (z - 0.01, 0.042), (z + 0.035, 0.045), (z + 0.075, 0.028), (z + 0.09, 0.006)], centre=(x, 0.0),
          n=10)
    lathe(p, POLE, [(z + 0.155, 0.05), (z + 0.175, 0.032), (z + 0.205, 0.008)], centre=(x, 0.0), n=10)


@piece("DoubleLamp")
def double_lamp():
    """A fluted post carrying two globe lamps on a crossbar."""
    p = Prop("GR_StreetLamp_Double_01")
    lathe(p, POLE, [(0.0, 0.2), (0.09, 0.2), (0.11, 0.15), (0.5, 0.135), (0.55, 0.1), (0.62, 0.085)], n=16)
    lib.tube(p, POLE, "z", [(0.6, 0.075, 0.075, 0, 0), (3.5, 0.048, 0.048, 0, 0)], n=16, flute=0.86)
    for z, radius in ((0.63, 0.1), (1.2, 0.088), (3.22, 0.068), (3.49, 0.062)):
        lathe(p, POLE, [(z - 0.03, radius * 0.82), (z - 0.015, radius), (z + 0.015, radius), (z + 0.03, radius * 0.82)], n=12)
    lathe(p, POLE, [(3.51, 0.03), (3.7, 0.022), (3.75, 0.045), (3.8, 0.02), (3.87, 0.006)], n=10)
    lathe(p, POLE, [(-0.47, 0.026), (0.47, 0.026)], centre=(0.0, 3.49), axis="x", n=10)
    for side in (-1, 1):
        inlay.bar(p, POLE, [(side * 0.045, 0.0, 3.15), (side * 0.11, 0.0, 3.34), (side * 0.22, 0.0, 3.43), (side * 0.36, 0.0, 3.485)],
                  0.016, n=6)
        _globe(p, side * 0.47, 3.69)
    return p


def _backed_head(p, base):
    """A signal head with its backplate, a black sheet just behind the visors."""
    signal_head(p, base)
    frame(p, BLACK, chamfered(0, base + 0.516, 0.27, 0.578, 0.05), chamfered(0, base + 0.516, 0.16, 0.5, 0.012), -0.11, -0.094,
          plane="y")


def _pedestrian(p):
    """The walk signal: a box with a raised hand in orange on its black face."""
    block(p, HEAD, (-0.19, -0.07, 0.0), (0.19, 0.07, 0.4), cut=0.016)
    hand = [[(-0.05, 0.08), (0.045, 0.08), (0.055, 0.19), (-0.048, 0.19)]]
    for x, top in ((-0.038, 0.29), (-0.01, 0.32), (0.018, 0.305), (0.045, 0.27)):
        hand += stroke([(x, 0.17), (x, top)], 0.02)
    hand += stroke([(-0.035, 0.11), (-0.09, 0.19)], 0.024)
    marks = [(HAND, poly) for poly in hand]
    inlay.slab(p, BLACK, inlay.rect(-0.15, 0.045, 0.15, 0.355), inlay.plane((0, -0.078, 0), (1, 0, 0), (0, 0, 1)), 0.01, marks)


@piece("MastArm")
def mast_arm():
    """A signal on a mast arm: two heads on the arm over the road, a third on the pole and a walk signal."""
    p = Prop("GR_TrafficLight_Arm_01")
    block(p, "concrete", (-0.34, -0.34, 0.0), (0.34, 0.34, 0.07), cut=0.02)
    _bolts(p, GALV, [(x, y) for x in (-0.23, 0.23) for y in (-0.23, 0.23)], 0.07, 0.035)
    lathe(p, POLE, [(0.06, 0.21), (0.12, 0.21), (0.14, 0.17), (6.17, 0.105)], n=16)
    lathe(p, POLE, [(6.15, 0.118), (6.19, 0.118), (6.2, 0.05)], n=16)
    inlay.bar(p, POLE, [(0.06, 0.0, 5.28), (0.5, 0.0, 5.48), (1.2, 0.0, 5.59), (5.05, 0.0, 5.62)], (0.09, 0.082, 0.074, 0.05), n=10)
    lathe(p, POLE, [(5.17, 0.15), (5.4, 0.147)], n=16)
    for x in (2.9, 4.82):
        _moved(p, lambda: _backed_head(p, 5.1), (x, 0.0, 0.0))
        block(p, IRON, (x - 0.07, -0.096, 5.52), (x + 0.07, 0.075, 5.72), cut=0.01)
    _moved(p, lambda: signal_head(p, 3.2), (0.0, -0.11, 0.0))
    for z in (3.32, 4.11):
        block(p, IRON, (-0.055, -0.212, z - 0.05), (0.055, -0.1, z + 0.05), cut=0.008)
    _moved(p, lambda: _pedestrian(p), (-0.36, -0.02, 2.35))
    for z in (2.43, 2.67):
        block(p, IRON, (-0.19, -0.04, z - 0.03), (-0.1, 0.02, z + 0.03))
    return p


@piece("Hanging")
def hanging():
    """A signal head hung from a span wire. Its origin is where the wire is held, so it drops straight onto a wire in a scene."""
    p = Prop("GR_TrafficLight_Hanging_01")
    lathe(p, IRON, [(-0.6, 0.008), (0.6, 0.008)], centre=(0.0, 0.0), axis="x", n=6)
    block(p, IRON, (-0.055, -0.028, -0.032), (0.055, 0.028, 0.032), cut=0.008)
    lathe(p, IRON, [(-0.19, 0.022), (-0.028, 0.022)], n=8)
    lathe(p, HEAD, [(-0.205, 0.07), (-0.175, 0.05), (-0.16, 0.026)], n=10)
    base = -0.2 - 3 * 0.3435 - 0.002
    _moved(p, lambda: signal_head(p, base), (0.0, 0.185, 0.0))
    return p


@piece("DoubleMeter")
def double_meter():
    """Two meter heads side by side on a yoke over one post."""
    p = Prop("GR_ParkingMeter_Double_01")
    lathe(p, IRON, [(0.0, 0.08), (0.02, 0.08)], n=12)
    _bolts(p, GALV, [(0.056 * cos(a), 0.056 * sin(a)) for a in (pi / 4, 3 * pi / 4, 5 * pi / 4, 7 * pi / 4)], 0.02, 0.009)
    lathe(p, IRON, [(0.015, 0.034), (1.14, 0.034)], n=10)
    lathe(p, IRON, [(1.09, 0.036), (1.12, 0.055), (1.155, 0.055)], n=10)
    block(p, IRON, (-0.22, -0.045, 1.148), (0.22, 0.055, 1.192), cut=0.01)
    for x in (-0.13, 0.13):
        _moved(p, lambda: meter_head(p), (x, 0.0, 0.02))
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Props")
