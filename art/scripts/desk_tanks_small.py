"""The third set of small animals at a desk: cherry shrimp, a fire-bellied newt, two blue dart frogs, a jumping spider, a giant snail, a stick insect,
an ant farm, a gerbil, a mouse in its wheel and a budgie in a cage (docs/assets/briefs/desk-tanks.md, with sizes and parts).

The tanks and the ways to make a skin, a leaf or a shell are those of desk_tanks.py and desk_tanks_more.py. Run through tools/build_site_assets.py,
group "desk_tanks_small".
"""

from math import acos, cos, pi, radians, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import decor_shapes as shapes
import desk_tanks as base
import desk_tanks_more as more
import fresh_inlay as inlay
import fresh_lib as lib
from desk_lib import Vector
from desk_tanks import BLACK, BODY, DEEP, HEAD, LEAF, ROCK, TAIL, hide, smooth, stones, tank, weed
from desk_tanks_more import CAGE, SIZE, UP, bowl, leaf
from fresh_lib import Prop

CUBE = base.CUBE

PIECES, piece = lib.registry()


# ===== shapes =======================================================================================================
def frame_of(here, bearing, scale=1.0):
    """put(ahead, left, up): a point about an animal that stands at `here` and looks toward `bearing` (degrees from +X)."""
    a = radians(bearing)
    way = Vector((cos(a), sin(a), 0))
    left = UP.cross(way)
    here = Vector(here)
    return lambda u, v, w: here + (way * u + left * v + UP * w) * scale


def bush(p, x, y, z, reach, tall, count, turn=0.4, wide=0.014, colours=(LEAF, "leaf_dark"), edge=0.088):
    """A plant with broad leaves on stalks; `edge` is how far back a leaf may reach."""
    for k in range(count):
        a = 2 * pi * k / count + turn
        knee = Vector((x + reach * 0.30 * cos(a), y + reach * 0.20 * sin(a), z + tall * (0.60 + 0.20 * (k % 3))))
        tip = Vector((x + reach * cos(a), min(edge, y + reach * 0.60 * sin(a)), knee.z + 0.008 - 0.012 * (k % 2)))
        lib.sweep(p, LEAF, [(x, y, z - 0.003), knee], [0.0022, 0.0014], n=4)
        leaf(p, colours[k % 2], knee, tip, wide)


# ===== in and by the water ==========================================================================================
SHRIMP = ((-0.0150, 0.0035, 0.0012), (-0.0115, 0.0065, 0.0024), (-0.0060, 0.0098, 0.0034), (0.0000, 0.0100, 0.0038), (0.0070, 0.0078, 0.0036), (0.0120, 0.0066, 0.0022), (0.0165, 0.0070, 0.0006))


def shrimp(p, role, at, bearing, coat="label_red", band="cloth_red"):
    """A cherry shrimp: a bent, banded back, a fan for a tail, thin legs and long feelers."""
    put = frame_of(at, bearing, 1.15)
    with p.part(role, pivot=tuple(put(0, 0, 0.007)), kind="hinge", axis="z", limit=30):
        for k, ((u0, w0, r0), (u1, w1, r1)) in enumerate(zip(SHRIMP, SHRIMP[1:])):
            lib.sweep(p, band if k % 2 else coat, [put(u0, 0, w0), put(u1, 0, w1)], [r0 * 1.2, r1 * 1.15], n=6)
        for turn in (-1, 0, 1):
            lib.sweep(p, band, [put(-0.0148, 0, 0.0036), put(-0.0200, turn * 0.0035, 0.0010)], [0.0014, 0.0011], n=4)
        for side in (-1, 1):
            shapes.blob(p, BLACK, tuple(put(0.0122, side * 0.0024, 0.0088)), (0.0013, 0.0013, 0.0013), n=6, rings=1)
            lib.sweep(p, coat, [put(0.0140, side * 0.0010, 0.0075), put(0.0230, side * 0.0060, 0.0120), put(0.0330, side * 0.0110, 0.0100)], [0.0005, 0.0004, 0.0002], n=3)
            for u in (0.0085, 0.0040, -0.0005):
                lib.sweep(p, coat, [put(u, side * 0.0018, 0.0080), put(u + 0.0015, side * 0.0052, 0.0002)], [0.0007, 0.0004], n=3)


@piece("ShrimpTank")
def shrimp_tank():
    """Four red cherry shrimp on moss, wood and dark sand, in a cube."""
    p = Prop("GD_ShrimpTank_01")
    tank(p, CUBE, "grey_suit", 0.034, base.deep_blue(CUBE), water=0.196)
    bed = 0.034
    lib.sweep(p, "fabric_brown", [(-0.090, 0.040, bed + 0.004), (-0.030, 0.034, bed + 0.030), (0.030, 0.044, bed + 0.066), (0.062, 0.050, bed + 0.110)], [0.0130, 0.0115, 0.0085, 0.0040], n=7)
    lib.sweep(p, "fabric_brown", [(0.000, 0.040, bed + 0.046), (0.000, 0.060, bed + 0.084), (-0.024, 0.066, bed + 0.116)], [0.0070, 0.0050, 0.0022], n=6)
    for x, y, z, r in ((0.062, 0.050, bed + 0.110, 0.018), (-0.024, 0.066, bed + 0.116, 0.015), (0.064, -0.040, bed + 0.014, 0.020)):                # moss, and a moss ball
        shapes.blob(p, "grass", (x, y, z), (r, r * 0.9, r * 0.82), n=9, rings=2)
    weed(p, -0.078, 0.070, bed, 0.120, 6, "corn_green")
    weed(p, 0.084, 0.074, bed, 0.090, 5)
    stones(p, ((-0.078, -0.060, 0.013, ROCK), (-0.056, -0.074, 0.008, "concrete")), bed)
    shrimp(p, "Shrimp1", (-0.030, -0.044, bed + 0.0002), 20)
    shrimp(p, "Shrimp2", (0.018, -0.006, bed + 0.0002), 165)
    shrimp(p, "Shrimp3", (-0.036, -0.020, bed + 0.070), -12)
    shrimp(p, "Shrimp4", (0.044, -0.014, bed + 0.104), 190)
    return p


def newt_coat(band, side):
    """Black above, orange below with dark spots."""
    if side in (3, 4):
        return ("basket_orange", BLACK) if band % 2 else "basket_orange"
    return "basket_orange" if side in (2, 5) and band % 3 == 1 else "hair_black"


@piece("NewtTank")
def newt_tank():
    """A fire-bellied newt at the edge of a mossy bank, half of its tank land and half of it water."""
    p = Prop("GD_NewtTank_01")
    tank(p, SIZE, "office_grey", 0.032, base.forest(SIZE), water=0.074, mesh=True)
    bed, land = 0.032, 0.080
    lib.prism(p, "dirt", [(-0.010, -0.0965), (0.1960, -0.0965), (0.1960, 0.0950), (-0.050, 0.0950), (-0.060, 0.050), (-0.016, 0.006)], bed - 0.004, land, bevel=0.005)
    for x, y, rx, ry in ((0.060, -0.040, 0.066, 0.046), (0.140, 0.020, 0.046, 0.060), (0.020, 0.060, 0.056, 0.030)):
        shapes.blob(p, "grass", (x, y, land - 0.001), (rx, ry, 0.0060), n=10, rings=1)
    for x, y, r, colour in ((-0.046, -0.010, 0.022, ROCK), (-0.086, 0.060, 0.026, "fabric_grey"), (-0.018, -0.070, 0.016, "concrete")):                           # stones from the water to the bank
        shapes.blob(p, colour, (x, y, bed + r * 0.6), (r, r * 0.9, r), n=8, rings=2)
    weed(p, -0.160, 0.060, bed, 0.085, 6)
    for x, y, r in ((-0.130, -0.048, 0.022), (-0.160, -0.020, 0.018), (-0.100, 0.014, 0.016)):                                                                    # floating leaves
        lib.lathe(p, LEAF, [(0.0735, r), (0.0752, r * 0.94)], centre=(x, y), n=9)
    bush(p, 0.150, 0.056, land, 0.044, 0.100, 6)
    bush(p, 0.030, 0.070, land, 0.040, 0.070, 5, 1.0)
    y, z = -0.034, land + 0.0155
    with p.part(BODY, pivot=(0.060, y, land + 0.004), kind="slide", axis="x", limit=0.01):
        spine = smooth([(0.022, y, z - 0.001), (0.046, y - 0.004, z), (0.070, y - 0.002, z + 0.001), (0.092, y + 0.002, z + 0.003)], 3)
        hide(p, spine, base.along([0.0075, 0.0115, 0.0118, 0.0088], len(spine)), base.along([0.0080, 0.0105, 0.0105, 0.0082], len(spine)), newt_coat)
        for x, ahead in ((0.084, 1), (0.032, -1)):
            for side in (-1, 1):
                hip = Vector((x, y + side * 0.007, z - 0.003))
                foot = Vector((x + ahead * 0.010, y + side * 0.027, land + 0.0028))
                lib.sweep(p, "hair_black", [hip, hip.lerp(foot, 0.5) + UP * 0.004, foot], [0.0046, 0.0036, 0.0026], n=5)
                more.claws(p, "hair_black", foot, Vector((ahead * 0.6, side * 0.8, 0)), Vector((side * 0.8, -ahead * 0.6, 0)), 0.0080, 0.0015, 4)
    with p.part(TAIL, pivot=(0.024, y, z - 0.001), kind="hinge", axis="z", limit=12, on=BODY):
        tail = smooth([(0.026, y, z - 0.001), (0.004, y + 0.004, z - 0.002), (-0.018, y + 0.012, z - 0.0025), (-0.036, y + 0.016, z - 0.004)], 2)
        hide(p, tail, base.along([0.0072, 0.0044, 0.0026, 0.0008], len(tail)), base.along([0.0080, 0.0090, 0.0078, 0.0022], len(tail)), newt_coat)
    with p.part(HEAD, pivot=(0.090, y + 0.002, z + 0.003), kind="hinge", axis="z", limit=25, on=BODY):
        path = [(0.088, y + 0.002, z + 0.002), (0.099, y + 0.003, z + 0.004), (0.110, y + 0.003, z + 0.0045), (0.120, y + 0.003, z + 0.0035), (0.126, y + 0.003, z + 0.0025)]
        hide(p, path, [0.0084, 0.0112, 0.0112, 0.0082, 0.0036], [0.0078, 0.0086, 0.0082, 0.0058, 0.0028], newt_coat)
        for side in (-1, 1):
            at = (0.1135, y + 0.003 + side * 0.0088, z + 0.0080)
            shapes.blob(p, "golden", at, (0.0024, 0.0022, 0.0024), n=6, rings=1)
            shapes.blob(p, BLACK, (at[0] + 0.0004, at[1] + side * 0.0012, at[2]), (0.0014, 0.0013, 0.0015), n=6, rings=1)
    return p


# ===== a small frog =================================================================================================
def dart_coat(band, side):
    """Bright blue, paler at the sides, with black spots on its back."""
    if side in (3, 4):
        return "truck_blue"
    return ("wing_blue", BLACK) if (band + side) % 2 and side not in (2, 5) else "wing_blue"


def dart_frog(p, role, here, bearing, scale):
    """A dart frog: small and slim, its back bent at the hips, on thin dark blue legs with small pads."""
    put = frame_of(here, bearing, scale)
    thick = lambda *values: [v * scale for v in values]  # noqa: E731
    with p.part(role, pivot=tuple(Vector(here)), kind="hinge", axis="z", limit=15):
        path = [put(u, 0, w) for u, w in ((-0.026, 0.0080), (-0.018, 0.0125), (-0.006, 0.0185), (0.007, 0.0200), (0.018, 0.0205), (0.026, 0.0190), (0.031, 0.0165))]
        hide(p, path, thick(0.0045, 0.0090, 0.0108, 0.0105, 0.0102, 0.0078, 0.0034), thick(0.0045, 0.0080, 0.0095, 0.0092, 0.0082, 0.0062, 0.0030), dart_coat)
        for side in (-1, 1):
            shapes.blob(p, BLACK, tuple(put(0.0195, side * 0.0092, 0.0236)), thick(0.0030, 0.0026, 0.0030), n=7, rings=2)
            hip, knee, heel, toe = put(-0.020, side * 0.006, 0.010), put(0.000, side * 0.019, 0.014), put(-0.018, side * 0.020, 0.004), put(-0.003, side * 0.023, 0.0016)
            lib.sweep(p, "truck_blue", [hip, knee], thick(0.0048, 0.0038), n=5)
            lib.sweep(p, "truck_blue", [knee, heel], thick(0.0036, 0.0024), n=4)
            lib.sweep(p, "truck_blue", [heel, toe], thick(0.0023, 0.0018), n=4)
            shoulder, elbow, hand = put(0.011, side * 0.006, 0.015), put(0.010, side * 0.016, 0.009), put(0.017, side * 0.018, 0.0016)
            lib.sweep(p, "truck_blue", [shoulder, elbow, hand], thick(0.0034, 0.0026, 0.0018), n=4)
            for root, (u, v) in ((toe, (-0.003, 0.023)), (hand, (0.017, 0.018))):
                for du, dv in ((0.0085, -0.002), (0.0065, 0.0055)):
                    tip = put(u + du, side * (v + dv), 0.0013)
                    lib.sweep(p, "truck_blue", [root, root.lerp(tip, 0.7), tip], thick(0.0012, 0.0010, 0.0019), n=3)                     # a toe and its pad


@piece("DartFrogTank")
def dart_frog_tank():
    """Two blue poison dart frogs on moss, by a cork tunnel and a red-hearted plant."""
    p = Prop("GD_DartFrogTank_01")
    tank(p, SIZE, "bark", 0.040, base.forest(SIZE), mesh=True)
    bed = 0.040
    lib.prism(p, "grass", [(0.030 + 0.125 * cos(2 * pi * k / 12), -0.030 + 0.058 * sin(2 * pi * k / 12)) for k in range(12)], bed - 0.002, bed + 0.005, bevel=0.003)
    dome = [(cos(pi * k / 8), sin(pi * k / 8)) for k in range(9)]
    lib.prism(p, "dark_brown", [(-0.120 + 0.050 * u, bed - 0.004 + 0.054 * v) for u, v in dome] + [(-0.120 + 0.041 * u, bed - 0.004 + 0.045 * v) for u, v in reversed(dome)], 0.010, 0.084, plane="y")
    lib.prism(p, "shadow", [(-0.120 + 0.042 * u, bed - 0.004 + 0.046 * v) for u, v in dome], 0.056, 0.082, plane="y")
    for k in range(6):                                                                                                                # a bromeliad: a rosette, red in the middle
        a = 2 * pi * k / 6
        root = Vector((0.110 + 0.008 * cos(a), 0.050 + 0.006 * sin(a), bed - 0.001))
        leaf(p, LEAF if k % 2 else "corn_green", root, root + Vector((0.060 * cos(a), 0.036 * sin(a), 0.056 - 0.012 * (k % 2))), 0.0090)
    for k in range(4):
        a = 2 * pi * k / 4 + 0.3
        root = Vector((0.110 + 0.003 * cos(a), 0.050 + 0.003 * sin(a), bed - 0.001))
        leaf(p, "label_red", root, root + Vector((0.022 * cos(a), 0.016 * sin(a), 0.060)), 0.0065)
    weed(p, -0.030, 0.080, bed, 0.130, 5, lean=0.040)
    bowl(p, -0.150, -0.060, bed, 0.022)
    for x, y, turn, colour in ((0.150, -0.060, 0.4, "crust"), (-0.090, -0.070, 2.2, "rust")):   # dead leaves
        way = Vector((cos(turn), sin(turn) * 0.5, 0))
        leaf(p, colour, Vector((x, y, bed + 0.0010)) - way * 0.018, Vector((x, y, bed + 0.0016)) + way * 0.018, 0.0085, 0.003)
    dart_frog(p, "Frog1", (-0.004, -0.036, bed + 0.0050), -24, 1.15)
    dart_frog(p, "Frog2", (0.082, -0.024, bed + 0.0050), 200, 0.95)
    return p


# ===== with six legs, eight or none =================================================================================
def spider_legs(p, put, which):
    """Short strong legs in bands of gray and black. which: (bearing, reach, how high the knee is)."""
    for bearing, reach, lift in which:
        for side in (-1, 1):
            a = radians(bearing)
            u, v = cos(a), side * sin(a)
            points = [put(0.006 + 0.008 * u, 0.008 * v, 0.011), put(0.006 + reach * 0.40 * u, reach * 0.40 * v, lift), put(0.006 + reach * 0.74 * u, reach * 0.74 * v, 0.009), put(0.006 + reach * u, reach * v, 0.0008)]
            for (a0, a1), colour, thick in zip(zip(points, points[1:]), ("fur_grey", "hair_black", "fur_grey"), ((0.0042, 0.0040), (0.0038, 0.0030), (0.0028, 0.0016))):
                lib.sweep(p, colour, [a0, a1], list(thick), n=6)


def spider_back(band, side):
    """Gray, with a dark mark in the middle of the back and smaller ones beside it."""
    return ("fur_grey", "hair_black") if (band in (1, 3) and side in (0, 7)) or (band == 2 and side in (1, 6)) else "fur_grey"


@piece("JumpingSpiderTank")
def jumping_spider_tank():
    """A regal jumping spider, furry and gray, with two big front eyes and green jaws, on a stump in a cube. Larger than life, to be seen from a chair."""
    p = Prop("GD_JumpingSpiderTank_01")
    tank(p, CUBE, "dirt", 0.034, ("siding_green", base.hills(CUBE, (("fabric_green", 0.130, 1.5, 1), ("leaf_dark", 0.080, 1.0, 0)))), mesh=True)
    bed, top = 0.034, 0.076
    lib.lathe(p, "log", [(bed - 0.004, 0.058), (bed + 0.008, 0.052), (top - 0.004, 0.050), (top, 0.047)], centre=(-0.008, -0.020), n=11)
    lib.lathe(p, "wood_light", [(top - 0.001, 0.045), (top + 0.0008, 0.045)], centre=(-0.008, -0.020), n=11)
    lib.sweep(p, "log", [(0.076, 0.050, bed - 0.004), (0.066, 0.056, 0.110), (0.020, 0.064, 0.164)], [0.0080, 0.0060, 0.0030], n=6)
    for root, tip in (((0.020, 0.064, 0.164), (-0.030, 0.060, 0.158)), ((0.024, 0.064, 0.160), (0.050, 0.040, 0.184)), ((0.066, 0.056, 0.110), (0.080, 0.020, 0.130)), ((0.060, 0.056, 0.120), (0.014, 0.066, 0.110))):
        leaf(p, LEAF, root, tip, 0.013)
    weed(p, -0.076, 0.068, bed, 0.100, 6, "corn_green", 0.024)
    shapes.blob(p, "grass", (0.060, -0.050, bed), (0.036, 0.034, 0.008), n=8, rings=1)
    stones(p, ((-0.082, -0.066, 0.012, ROCK),), bed)
    here = Vector((-0.012, -0.020, top + 0.0008))
    put = frame_of(here, -90, 1.15)
    coat, dark = "fur_grey", "hair_black"
    with p.part(BODY, pivot=tuple(here), kind="hinge", axis="z", limit=15):
        belly = ((-0.0345, 0.0050), (-0.0310, 0.0110), (-0.0250, 0.0160), (-0.0180, 0.0170), (-0.0110, 0.0150), (-0.0050, 0.0095), (-0.0030, 0.0050))
        hide(p, [put(u, 0, 0.0165) for u, _r in belly], [r * 1.1 for _u, r in belly], [r for _u, r in belly], spider_back)                                      # the round abdomen
        hide(p, [put(u, 0, w) for u, w in ((-0.006, 0.0135), (0.000, 0.0145), (0.008, 0.0155), (0.015, 0.0155), (0.0185, 0.0150))],
             [0.0090, 0.0132, 0.0142, 0.0132, 0.0112], [0.0085, 0.0108, 0.0112, 0.0102, 0.0085], lambda band, side: dark if band == 1 and side in (0, 7) else coat)
        for side in (-1, 1):
            for v, w, r in ((0.0040, 0.0175, 0.0042), (0.0098, 0.0180, 0.0025)):                                                            # two big eyes and two small ones in a row
                shapes.blob(p, BLACK, tuple(put(0.0178, side * v, w)), (r * 1.1, r * 1.1, r * 1.1), n=8, rings=2)
                shapes.blob(p, "enamel_white", tuple(put(0.0178 + r * 0.82, side * v - r * 0.2, w + r * 0.45)), (r * 0.25, r * 0.25, r * 0.25), n=5, rings=1)
            shapes.blob(p, BLACK, tuple(put(0.0050, side * 0.0088, 0.0232)), (0.0018, 0.0018, 0.0018), n=6, rings=1)
            shapes.blob(p, "beetle_green", tuple(put(0.0175, side * 0.0030, 0.0088)), (0.0036, 0.0036, 0.0050), n=7, rings=2)
        spider_legs(p, put, ((90, 0.0280, 0.0165), (118, 0.0280, 0.0165), (146, 0.0330, 0.0170)))
    with p.part("FrontLegs", pivot=tuple(put(0.010, 0, 0.011)), kind="hinge", axis="x", limit=20, on=BODY):
        spider_legs(p, put, ((62, 0.0330, 0.0160),))
        for side in (-1, 1):
            lib.sweep(p, "enamel_white", [put(0.0130, side * 0.0096, 0.0090), put(0.0220, side * 0.0096, 0.0100), put(0.0250, side * 0.0084, 0.0045)], [0.0024, 0.0026, 0.0018], n=5)   # the pale feelers
    return p


@piece("SnailTank")
def snail_tank():
    """A giant African snail with a striped pointed shell, on soil with cucumber and lettuce."""
    p = Prop("GD_SnailTank_01")
    tank(p, SIZE, "dark_brown", 0.046, base.forest(SIZE), mesh=True)
    bed = 0.046
    for x, y, rx, ry in ((-0.110, 0.030, 0.070, 0.050), (0.120, 0.050, 0.060, 0.036), (0.040, -0.080, 0.050, 0.014)):
        shapes.blob(p, "grass", (x, y, bed - 0.001), (rx, ry, 0.009), n=9, rings=1)
    base.log(p, (-0.180, 0.060, bed + 0.012), (-0.060, 0.076, bed + 0.018), 0.016)
    bush(p, 0.140, 0.060, bed, 0.050, 0.100, 6)
    weed(p, -0.020, 0.080, bed, 0.120, 6, "corn_green", 0.036)
    for x, y in ((0.136, -0.052), (0.160, -0.030)):                                                                                       # cucumber
        lib.lathe(p, "leaf_dark", [(bed - 0.001, 0.0175), (bed + 0.0060, 0.0175)], centre=(x, y), n=11)
        lib.lathe(p, "lettuce_heart", [(bed + 0.0055, 0.0158), (bed + 0.0068, 0.0158)], centre=(x, y), n=11)
    for turn, colour in ((0.3, "corn_leaf"), (1.5, "lettuce_heart"), (2.6, "corn_leaf")):
        way = Vector((cos(turn), sin(turn) * 0.7, 0))
        leaf(p, colour, Vector((-0.136, -0.050, bed + 0.003)) - way * 0.020, Vector((-0.136, -0.050, bed + 0.008)) + way * 0.022, 0.014, 0.006)
    stones(p, ((0.178, -0.078, 0.011, ROCK), (-0.085, -0.078, 0.009, "concrete")), bed)
    y, foot, skin = -0.022, bed, "fabric_brown"
    with p.part(BODY, pivot=(0.0, y, foot), kind="slide", axis="x", limit=0.03):
        path = [(-0.066, y, foot + 0.0026), (-0.040, y, foot + 0.0060), (-0.006, y, foot + 0.0090), (0.030, y, foot + 0.0100), (0.050, y, foot + 0.0130), (0.064, y, foot + 0.0170), (0.072, y, foot + 0.0175)]
        hide(p, path, [0.0020, 0.0120, 0.0165, 0.0150, 0.0118, 0.0092, 0.0050], [0.0024, 0.0058, 0.0088, 0.0098, 0.0100, 0.0086, 0.0050], lambda band, side: "tan" if side in (2, 3, 4, 5) else skin)
        more.whorls(p, (-0.002, y, foot + 0.0330), 0.0290, ("brown_coat", "dough"), 180, 0.42)
    with p.part("Feelers", pivot=(0.064, y, foot + 0.0200), kind="hinge", axis="y", limit=15, on=BODY):
        for side in (-1, 1):
            tip = Vector((0.0840, y + side * 0.0110, foot + 0.0440))
            lib.sweep(p, skin, [(0.0640, y + side * 0.0044, foot + 0.0215), (0.0740, y + side * 0.0080, foot + 0.0340), tip], [0.0024, 0.0016, 0.0012], n=5)
            shapes.blob(p, BLACK, tuple(tip), (0.0021, 0.0021, 0.0021), n=6, rings=1)
            lib.sweep(p, skin, [(0.0690, y + side * 0.0030, foot + 0.0150), (0.0790, y + side * 0.0060, foot + 0.0125)], [0.0017, 0.0010], n=5)
    return p


def stick_insect(p, a, b, out):
    """A body like a twig from a to b, held off the stem by six thin legs; `out` is away from the stem."""
    way = (b - a).normalized()
    across = way.cross(out)
    at = lambda t, off=0.0, lift=0.0: a.lerp(b, t) + across * off + out * lift  # noqa: E731
    coat, joint = "tan", "dark_brown"
    with p.part(BODY, pivot=tuple(at(0.60)), kind="hinge", axis="y", limit=4):
        for k in range(8):                                                                                                               # a twig in joints
            t0, t1 = k / 8, (k + 1) / 8
            lib.sweep(p, coat, [at(t0), at(t1 - 0.006)], [0.0030 if k else 0.0014, 0.0033 if k < 7 else 0.0026], n=6)
            lib.sweep(p, joint, [at(t1 - 0.008), at(t1)], [0.0036 if k < 7 else 0.0026, 0.0030 if k < 7 else 0.0024], n=6)
        lib.sweep(p, coat, [at(1.0), at(1.03), at(1.06)], [0.0026, 0.0036, 0.0020], n=6)                                                 # the head
        for side in (-1, 1):
            shapes.blob(p, BLACK, tuple(at(1.035, side * 0.0030, 0.0008)), (0.0011, 0.0011, 0.0011), n=5, rings=1)
            lib.sweep(p, joint, [at(1.06, side * 0.0012), at(1.18, side * 0.0100, 0.004), at(1.30, side * 0.0160, 0.002)], [0.0007, 0.0005, 0.0003], n=3)
            for root, knee, toe in ((0.94, 1.10, 1.22), (0.66, 0.74, 0.58), (0.50, 0.36, 0.20)):                                         # each foot back on the stem
                lib.sweep(p, coat, [at(root, side * 0.0024), at(knee, side * 0.0260, 0.0100)], [0.0014, 0.0012], n=4)
                lib.sweep(p, coat, [at(knee, side * 0.0260, 0.0100), at(toe, side * 0.0010, -0.0090)], [0.0012, 0.0007], n=4)


@piece("StickInsectTank")
def stick_insect_tank():
    """A stick insect that climbs a bramble in a tall cage: a thin body like a twig, on six long thin legs."""
    p = Prop("GD_StickInsectTank_01")
    h = CAGE[2]
    tank(p, CAGE, "bark", 0.034, ("siding_yellow", base.hills(CAGE, (("siding_green", h * 0.66, 1.5, 0.5), ("fabric_green", h * 0.40, 2.0, 2)))), mesh=True)
    bed = 0.034
    lib.lathe(p, "terracotta", [(bed - 0.002, 0.026), (bed + 0.034, 0.034), (bed + 0.040, 0.036), (bed + 0.040, 0.031), (bed + 0.034, 0.029)], centre=(0.046, 0.034), n=11)      # a pot
    lib.lathe(p, "dirt", [(bed + 0.030, 0.030), (bed + 0.0355, 0.030)], centre=(0.046, 0.034), n=11)
    stem = [Vector(q) for q in ((0.046, 0.034, bed + 0.030), (0.044, 0.032, 0.110), (-0.040, 0.014, 0.246))]
    lib.sweep(p, "leaf_dark", stem, [0.0042, 0.0038, 0.0024], n=6)
    side_stem = [stem[1], Vector((0.072, 0.040, 0.190)), Vector((0.088, 0.036, 0.250))]
    lib.sweep(p, "leaf_dark", side_stem, [0.0034, 0.0028, 0.0016], n=5)
    low_stem = [Vector((0.044, 0.034, 0.098)), Vector((-0.010, 0.046, 0.130)), Vector((-0.070, 0.050, 0.140))]
    lib.sweep(p, "leaf_dark", low_stem, [0.0032, 0.0026, 0.0014], n=5)
    for root, tips in ((stem[2], ((-0.084, 0.020, 0.262), (-0.050, 0.050, 0.276), (-0.020, 0.030, 0.284))), (side_stem[2], ((0.106, 0.020, 0.280), (0.060, 0.050, 0.276), (0.110, 0.050, 0.246))),
                       (side_stem[1], ((0.106, 0.020, 0.200), (0.050, 0.064, 0.222))), (low_stem[2], ((-0.106, 0.040, 0.156), (-0.094, 0.066, 0.122), (-0.064, 0.070, 0.168))), (low_stem[1], ((-0.016, 0.070, 0.164), (-0.022, 0.030, 0.104)))):
        for k, tip in enumerate(tips):
            leaf(p, LEAF if k % 2 else "corn_green", root, tip, 0.015)
    weed(p, -0.090, -0.010, bed, 0.060, 5, lean=0.022)
    stones(p, ((-0.060, -0.062, 0.013, ROCK), (0.086, -0.060, 0.010, "concrete")), bed)
    way = (stem[2] - stem[1]).normalized()
    out = Vector((0, -1, 0)) - way * Vector((0, -1, 0)).dot(way)
    out = out.normalized()
    stick_insect(p, *(stem[1].lerp(stem[2], t) + out * 0.0120 for t in (0.06, 0.80)), out)                                          # it runs beside the stem
    return p


# ===== ants =========================================================================================================
FARM = (0.300, 0.050, 0.216)                                                              # across, deep and high, without its feet
SURFACE = 0.128                                                                           # how high the sand stands
TUNNELS = (((-0.100, SURFACE), (-0.094, 0.104), (-0.056, 0.088), (0.000, 0.094), (0.052, 0.082), (0.096, 0.094)),
           ((-0.056, 0.088), (-0.070, 0.062), (-0.108, 0.050)), ((0.052, 0.082), (0.036, 0.056), (-0.020, 0.046)), ((0.096, 0.094), (0.104, SURFACE)), ((0.036, 0.056), (0.096, 0.048)))
ROOMS = ((-0.108, 0.050, 0.017, 0.009), (-0.020, 0.046, 0.019, 0.010), (0.098, 0.048, 0.016, 0.009), (0.000, 0.094, 0.014, 0.008))       # (x, z, half width, half height)


def strip(points, half):
    """The outline of a tunnel along a line, with its corners joined and its ends a little past the line's."""
    line = [Vector(q) for q in points]
    line[0] += (line[0] - line[1]).normalized() * half * 0.5
    line[-1] += (line[-1] - line[-2]).normalized() * half * 0.5
    ways = [(b - a).normalized() for a, b in zip(line, line[1:])]
    edge = []
    for k, q in enumerate(line):
        before, after = ways[max(k - 1, 0)], ways[min(k, len(ways) - 1)]
        out = Vector((-before.y - after.y, before.x + after.x)).normalized()
        edge.append(out * half / max(0.5, out.dot(Vector((-after.y, after.x)))))
    return [tuple(q - e) for q, e in zip(line, edge)] + [tuple(q + e) for q, e in reversed(list(zip(line, edge)))]


def ant(p, role, x, z, front):
    """An ant that walks on the cut of the sand: a head, a middle and a big abdomen, six legs and two feelers. It looks to +X; its back is toward you."""
    at = lambda u, v, lift=0.0: (x + u * 0.75, front - 0.0018 - lift, z + v * 0.75)  # noqa: E731
    with p.part(role, pivot=at(0, 0), kind="hinge", axis="y", limit=40):
        shapes.blob(p, "hair_black", at(-0.0062, 0), (0.0030, 0.0016, 0.0020), n=7, rings=1)
        shapes.blob(p, "hair_black", at(0.0, 0), (0.0022, 0.0012, 0.0012), n=6, rings=1)
        shapes.blob(p, "hair_black", at(0.0048, 0), (0.0018, 0.0013, 0.0016), n=7, rings=1)
        for side in (-1, 1):
            for root, knee, toe in ((0.0014, 0.0032, 0.0052), (0.0, 0.0004, 0.0004), (-0.0014, -0.0030, -0.0056)):
                lib.sweep(p, "hair_black", [at(root, side * 0.0008), at(knee, side * 0.0036, 0.0008), at(toe, side * 0.0056, -0.0014)], [0.0005, 0.0005, 0.0003], n=3)
            lib.sweep(p, "hair_black", [at(0.0064, side * 0.0008), at(0.0086, side * 0.0024), at(0.0108, side * 0.0020)], [0.0004, 0.0004, 0.0002], n=3)


@piece("AntFarm")
def ant_farm():
    """An ant farm: sand between two panes, tunnels and rooms in it, a small farm on the green back sheet, and six ants at work."""
    p = Prop("GD_AntFarm_01")
    w, d, h = FARM
    frame = "wood_light"
    for lo, hi in (((-w / 2, -d / 2, 0.012), (w / 2, d / 2, 0.028)), ((-w / 2, -d / 2, h - 0.014), (w / 2, d / 2, h)), ((-w / 2, -d / 2, 0.027), (-w / 2 + 0.013, d / 2, h - 0.013)), ((w / 2 - 0.013, -d / 2, 0.027), (w / 2, d / 2, h - 0.013))):
        lib.block(p, frame, lo, hi, cut=0.002)
    for x in (-0.110, 0.110):                                                                                                          # feet, so that it stands by itself
        lib.block(p, frame, (x - 0.010, -0.052, 0.0), (x + 0.010, 0.052, 0.013), cut=0.003)
    half, front, back = w / 2 - 0.012, -0.0120, 0.0160
    hills = [("fabric_green", [(-half, 0.026), (half, 0.026), (half, 0.150), (0.060, 0.158), (-0.010, 0.146), (-0.080, 0.156), (-half, 0.148)])]
    farm = [("barn_red", [(-0.090, 0.150), (-0.046, 0.150), (-0.046, 0.172), (-0.068, 0.188), (-0.090, 0.172)]), ("paint_white", [(-0.074, 0.150), (-0.062, 0.150), (-0.062, 0.164), (-0.074, 0.164)]),
            ("concrete", [(-0.040, 0.148), (-0.026, 0.148), (-0.026, 0.184), (-0.033, 0.190), (-0.040, 0.184)]), ("leaf_dark", [(0.050, 0.150), (0.078, 0.150), (0.070, 0.184), (0.058, 0.184)])]
    sheet = lambda u, v: Vector((u, back - 0.0015, v))  # noqa: E731
    inlay.inlay(p, "water_blue", [(-half, 0.026), (half, 0.026), (half, h - 0.013), (-half, h - 0.013)], sheet, hills + farm)
    lib.block(p, frame, (-half, back - 0.001, 0.026), (half, back + 0.002, h - 0.013))
    top = [(half, SURFACE), (0.118, SURFACE + 0.002), (0.104, SURFACE + 0.010), (0.088, SURFACE + 0.002), (0.020, SURFACE - 0.002), (-0.082, SURFACE + 0.001), (-0.098, SURFACE + 0.012), (-0.116, SURFACE + 0.002), (-half, SURFACE)]
    marks = [("fabric_brown", strip(line, 0.0052)) for line in TUNNELS]
    marks += [("fabric_brown", [(x + a * cos(2 * pi * k / 10), z + b * sin(2 * pi * k / 10)) for k in range(10)]) for x, z, a, b in ROOMS]
    sand = [(-half, 0.026), (half, 0.026), *top]
    inlay.inlay(p, "dough", sand, lambda u, v: Vector((u, front, v)), marks)
    for (x0, z0), (x1, z1) in zip(top, top[1:]):                                                                                     # the surface of the sand, from the front to the sheet
        inlay.face(p, "dough", [Vector((x0, front, z0)), Vector((x0, back - 0.002, z0)), Vector((x1, back - 0.002, z1)), Vector((x1, front, z1))])
    for x0, x1, colour in ((-half, -half + 0.004, base.GLASS), (half - 0.004, half, base.GLASS), (-0.090, -0.074, "clear_white"), (-0.066, -0.060, "clear_white")):   # the pane, at its edges and as light
        lean = 0.024 if colour == "clear_white" else 0.0
        low = 0.150 if lean else 0.027
        inlay.face(p, colour, [Vector((x0, -0.0165, low)), Vector((x1, -0.0165, low)), Vector((x1 + lean, -0.0165, h - 0.014)), Vector((x0 + lean, -0.0165, h - 0.014))])
    for k, (x, z) in enumerate(((-0.050, 0.0886), (0.002, 0.0940), (0.066, 0.0860), (-0.108, 0.0500), (-0.020, 0.0460), (0.098, 0.0480))):
        ant(p, f"Ant{k + 1}", x, z, front)
    return p


# ===== small mammals ================================================================================================
def rodent(p, put, scale, coat, under, ear, small, ground=lambda u: 0.0):
    """A small rodent without its tail: a body with its back bent, and a head that turns. small: its ears are small and furry, as a gerbil's. ground: how high the
    floor is under a foot at u. Returns where the tail begins."""
    thick = lambda *values: [v * scale for v in values]  # noqa: E731
    skin = lambda band, side: under if side in (3, 4) else coat  # noqa: E731
    with p.part(BODY, pivot=tuple(put(0, 0, 0)), kind="slide", axis="z", limit=0.002):
        path = [put(u, 0, w) for u, w in ((-0.034, 0.0110), (-0.027, 0.0155), (-0.014, 0.0190), (0.002, 0.0190), (0.015, 0.0175), (0.024, 0.0175))]
        hide(p, path, thick(0.0050, 0.0130, 0.0172, 0.0160, 0.0128, 0.0096), thick(0.0055, 0.0130, 0.0165, 0.0155, 0.0125, 0.0098), skin)
        for side in (-1, 1):
            shapes.blob(p, coat, tuple(put(-0.018, side * 0.0125, 0.0110)), thick(0.0095, 0.0055, 0.0090), n=7, rings=2)                       # the haunch
            for u, v, long in ((-0.014, 0.0135, 0.0090), (0.0150, 0.0085, 0.0055)):
                lib.sweep(p, "pink", [put(u - long * 0.5, side * v, 0.0024 + ground(u - long * 0.5)), put(u + long, side * (v + 0.001), 0.0017 + ground(u + long))], thick(0.0024, 0.0014), n=5)
            lib.sweep(p, coat, [put(0.0130, side * 0.0080, 0.0120), put(0.0135, side * 0.0085, 0.0025 + ground(0.0135))], thick(0.0040, 0.0022), n=5)
    with p.part(HEAD, pivot=tuple(put(0.021, 0, 0.0180)), kind="hinge", axis="z", limit=25, on=BODY):
        path = [put(u, 0, w) for u, w in ((0.018, 0.0180), (0.027, 0.0205), (0.036, 0.0200), (0.044, 0.0180), (0.0495, 0.0165))]
        hide(p, path, thick(0.0090, 0.0115, 0.0104, 0.0066, 0.0026), thick(0.0090, 0.0112, 0.0100, 0.0066, 0.0028), skin)
        shapes.blob(p, "pink", tuple(put(0.0500, 0, 0.0172)), thick(0.0016, 0.0018, 0.0014), n=6, rings=1)
        big = 0.0046 if small else 0.0074
        for side in (-1, 1):
            root = put(0.0265, side * 0.0078, 0.0285)
            out = (put(0.010, side * 0.55, 0.75) - put(0, 0, 0)).normalized()
            ahead = (put(1, side * 0.25, 0.10) - put(0, 0, 0)).normalized()
            middle = root + out * big * scale * 0.70
            shell = [middle + (out * cos(2 * pi * k / 9) + ahead.cross(out).normalized() * sin(2 * pi * k / 9)) * big * scale for k in range(9)]
            p.loft_rings(ear, [[q - ahead * 0.0008 for q in shell], [q + ahead * 0.0008 for q in shell]])
            shapes.blob(p, BLACK, tuple(put(0.0365, side * 0.0086, 0.0232)), thick(0.0024, 0.0020, 0.0024), n=7, rings=2)
            for lift in (-0.0020, 0.0015):
                lib.sweep(p, "fur_grey", [put(0.0470, side * 0.0024, 0.0165), put(0.0425, side * 0.0155, 0.0180 + lift * 2)], [0.0004, 0.0002], n=3)
    return put(-0.033, 0, 0.0115)


@piece("GerbilTank")
def gerbil_tank():
    """A sandy gerbil on deep bedding with a burrow, a cardboard tube and some seeds."""
    p = Prop("GD_GerbilTank_01")
    tank(p, SIZE, "dough", 0.080, ("siding_yellow", base.hills(SIZE, (("dough", 0.170, 1.5, 1), ("crust", 0.125, 1.0, 0)))), mesh=True)
    bed = 0.080
    front = lambda u, v: Vector((u, -DEEP / 2 + base.LIP + 0.0008, v))  # noqa: E731
    burrow = strip([(-0.153, 0.0780), (-0.132, 0.055), (-0.080, 0.042), (-0.037, 0.042)], 0.0125)
    den = [(0.004 + 0.040 * cos(radians(a)), 0.042 + 0.020 * sin(radians(a))) for a in range(-135, 136, 30)]
    inlay.face(p, "fabric_brown", [front(u, min(v, bed - 0.0004)) for u, v in (*burrow[:4], *den, *burrow[4:])])                                          # a burrow that ends in a den, seen through the glass
    lib.lathe(p, "fabric_brown", [(bed - 0.001, 0.0115), (bed + 0.0006, 0.0115)], centre=(-0.155, -0.0830), n=10)                        # its way in
    lib.tube(p, "crust", "x", [(0.050, 0.030, 0.030, 0.052, bed + 0.024), (0.176, 0.030, 0.030, 0.052, bed + 0.024), (0.176, 0.026, 0.026, 0.052, bed + 0.024), (0.050, 0.026, 0.026, 0.052, bed + 0.024)], n=12, wrap=True)
    for lo, hi in (((-0.180, 0.024, bed - 0.003), (-0.096, 0.088, bed + 0.046)),):                                                    # a wooden house with a round door
        lib.block(p, "wood_light", lo, hi, cut=0.003)
    lib.block(p, "wood_dark", (-0.187, 0.018, bed + 0.045), (-0.089, 0.092, bed + 0.053), cut=0.002)
    lib.lathe(p, "shadow", [(0.0228, 0.017), (0.0245, 0.017)], centre=(-0.138, bed + 0.018), axis="y", n=12)
    lib.lathe(p, "tile_blue", [(bed - 0.002, 0.018), (bed + 0.012, 0.021), (bed + 0.012, 0.017), (bed + 0.006, 0.014)], centre=(0.150, -0.050), n=10)
    lib.lathe(p, "crust", [(bed + 0.004, 0.0145), (bed + 0.0095, 0.0165)], centre=(0.150, -0.050), n=10)
    for x, y, colour in ((0.110, -0.064, "hair_black"), (0.118, -0.050, "hay"), (0.104, -0.044, "hay"), (-0.120, -0.060, "hair_black")):
        shapes.blob(p, colour, (x, y, bed + 0.0015), (0.0042, 0.0024, 0.0018), n=6, rings=1)
    lib.sweep(p, "food_orange", [(-0.150, -0.040, bed + 0.007), (-0.118, -0.024, bed + 0.004)], [0.0075, 0.0018], n=8)                           # a piece of carrot
    put = frame_of((0.008, -0.030, bed), -14, 1.18)
    root = rodent(p, put, 1.18, "tan", "cream", "teddy", True)
    with p.part(TAIL, pivot=tuple(root), kind="hinge", axis="z", limit=15, on=BODY):
        line = smooth([root, put(-0.050, 0.004, 0.0060), put(-0.070, 0.012, 0.0050), put(-0.088, 0.016, 0.0070)], 2)
        lib.sweep(p, "tan", line, base.along([0.0034, 0.0026, 0.0024, 0.0030], len(line)), n=6)
        lib.sweep(p, "hair_black", [line[-1], put(-0.096, 0.017, 0.0090), put(-0.101, 0.018, 0.0100)], [0.0034, 0.0032, 0.0008], n=6)                     # its tuft
    return p


@piece("MouseTank")
def mouse_tank():
    """A white mouse in its running wheel, with a small house and a water bottle."""
    p = Prop("GD_MouseTank_01")
    tank(p, SIZE, "enamel_cream", 0.040, ("egg_blue", base.hills(SIZE, (("tile_blue", 0.120, 1.5, 1), ("siding_green", 0.080, 1.0, 0)))), mesh=True)
    bed = 0.040
    x, y, r = 0.060, -0.006, 0.078
    z = bed + r + 0.006
    lib.block(p, "label_blue", (x - 0.046, 0.040, bed - 0.003), (x + 0.046, 0.066, bed + 0.005), cut=0.003)                              # the stand, behind the wheel
    lib.sweep(p, "label_blue", [(x, 0.053, bed + 0.002), (x, 0.053, z)], [0.0085, 0.0070], n=8)
    lib.sweep(p, "label_blue", [(x, 0.057, z), (x, 0.029, z)], 0.0055, n=8)
    with p.part("Wheel", pivot=(x, 0.030, z), kind="hinge", axis="y", limit=90):
        ring = [(y - 0.026, r), (y + 0.028, r), (y + 0.028, r - 0.003), (y - 0.026, r - 0.003)]
        lib.lathe(p, "paint_yellow", ring, centre=(x, z), axis="y", n=20, wrap=True)
        for k in range(20):                                                                                                                       # rungs
            a = 2 * pi * k / 20
            at = Vector((x + (r - 0.0034) * cos(a), 0, z + (r - 0.0034) * sin(a)))
            lib.sweep(p, "food_orange", [at + Vector((0, y - 0.025, 0)), at + Vector((0, y + 0.027, 0))], 0.0011, n=3)
        for k in range(5):
            a = 2 * pi * k / 5 + 0.3
            lib.sweep(p, "paint_yellow", [(x, 0.0235, z), (x + (r - 0.0015) * cos(a), 0.0195, z + (r - 0.0015) * sin(a))], [0.0044, 0.0030], n=5)
        lib.lathe(p, "food_orange", [(0.0195, 0.008), (0.0290, 0.010)], centre=(x, z), axis="y", n=10)
    put = frame_of((x + 0.002, y - 0.002, z - r + 0.0058), 0, 0.80)
    root = rodent(p, put, 0.80, "enamel_white", "paint_white", "pink", False, lambda u: 5.44 * u * u)                            # its feet follow the wheel
    with p.part(TAIL, pivot=tuple(root), kind="hinge", axis="z", limit=10, on=BODY):
        line = smooth([root, put(-0.048, 0.0, 0.0180), put(-0.062, 0.0, 0.0360), put(-0.064, 0.0, 0.0560)], 2)
        lib.sweep(p, "pink", line, base.along([0.0022, 0.0018, 0.0014, 0.0006], len(line)), n=5)
    lib.block(p, "cloth_red", (-0.176, 0.014, bed - 0.003), (-0.090, 0.086, bed + 0.046), cut=0.004)                                         # its house
    lib.prism(p, "enamel_cream", [(-0.186, bed + 0.044), (-0.080, bed + 0.044), (-0.133, bed + 0.082)], 0.008, 0.092, plane="y", bevel=0.002)
    lib.lathe(p, "shadow", [(0.0128, 0.017), (0.0150, 0.017)], centre=(-0.133, bed + 0.018), axis="y", n=12)
    lib.lathe(p, "clear_water", [(0.120, 0.013), (0.196, 0.013), (0.202, 0.008)], centre=(-0.030, 0.074), n=10)                                # the bottle at the back glass
    lib.lathe(p, "label_red", [(0.108, 0.008), (0.112, 0.0145), (0.121, 0.0145)], centre=(-0.030, 0.074), n=10)
    lib.sweep(p, "metal_galv", [(-0.030, 0.074, 0.110), (-0.030, 0.060, 0.086)], [0.0036, 0.0030], n=6)
    lib.block(p, "metal_dark", (-0.046, 0.085, 0.140), (-0.014, 0.097, 0.148))
    lib.lathe(p, "tile_green", [(bed - 0.002, 0.017), (bed + 0.011, 0.020), (bed + 0.011, 0.016), (bed + 0.005, 0.013)], centre=(-0.090, -0.050), n=10)
    lib.lathe(p, "hay", [(bed + 0.004, 0.0138), (bed + 0.0090, 0.0156)], centre=(-0.090, -0.050), n=10)
    for px, py, colour in ((-0.055, -0.060, "cheese_cut"), (-0.150, -0.050, "tan"), (-0.140, -0.064, "hair_black")):
        shapes.blob(p, colour, (px, py, bed + 0.002), (0.0050, 0.0036, 0.0026), n=6, rings=1)
    return p


# ===== a bird =======================================================================================================
PEN = (0.250, 0.190, 0.314)                                                               # the cage: across, deep, high


def arch(t):
    """The roof, seen from the front: from its left foot (0) over the top to its right foot (1)."""
    half, wall, top = PEN[0] / 2 - 0.008, PEN[2] - 0.080, PEN[2] - 0.012
    return -half * cos(pi * t), wall + (top - wall) * sin(pi * t)


def bars(p, colour, thick=0.0008):
    """A wire cage with an arched roof over a tray, its wires 12 mm apart, as a budgie needs: uprights all round, hoops, wires along the roof, and a door."""
    w, d, h = PEN
    half, deep, wall, foot = w / 2 - 0.008, d / 2 - 0.008, h - 0.080, 0.030
    for side in (-1, 1):
        for k in range(1, 19):
            x = -half + 2 * half * k / 19
            lib.sweep(p, colour, [(x, side * deep, foot), (x, side * deep, arch(acos(-x / half) / pi)[1])], thick, n=3)
        for y in (-deep + 2 * deep * k / 14 for k in range(1, 14) if k not in (2, 7, 12)):
            lib.sweep(p, colour, [(side * half, y, foot), (side * half, y, wall)], thick, n=3)
        lib.sweep(p, colour, [(-half, side * deep, foot), *((x, side * deep, z) for x, z in (arch(k / 12) for k in range(13))), (half, side * deep, foot)], 0.0018, n=4)
    for k in (2, 7, 12):
        y = -deep + 2 * deep * k / 14
        lib.sweep(p, colour, [(-half, y, foot), *((x, y, z) for x, z in (arch(j / 8) for j in range(9))), (half, y, foot)], thick * 1.3, n=3)
    for x, z in (arch(k / 20) for k in range(1, 20)):
        lib.sweep(p, colour, [(x, -deep, z), (x, deep, z)], thick, n=3)
    for z in (0.110, wall):
        lib.sweep(p, colour, [(-half, -deep, z), (half, -deep, z), (half, deep, z), (-half, deep, z)], 0.0013, n=4, closed=True)
    front = -deep - 0.0014
    lib.sweep(p, colour, [(-0.0308, front, 0.036), (0.0308, front, 0.036), (0.0308, front, 0.108), (-0.0308, front, 0.108)], 0.0017, n=4, closed=True)     # the door
    lib.sweep(p, "label_red", [(0.0308, front, 0.070), (0.0430, front, 0.070)], 0.0024, n=5)                                                           # and its catch
    lib.sweep(p, colour, [(-0.010, 0, h - 0.0135), (-0.007, 0, h - 0.003), (0.007, 0, h - 0.003), (0.010, 0, h - 0.0135)], 0.0016, n=5)                  # the handle


def wing_bars(band, side):
    """Yellow with black bars, as on a budgie's wings and the back of its head."""
    return BLACK if band % 2 and side not in (3, 4) else "lemon"


def budgie_face(band, side):
    """Bars over the back of its head, a violet patch on each cheek and spots on its throat."""
    if band in (1, 3) and side in (0, 1, 6, 7):
        return BLACK
    if band == 4 and side in (2, 5):
        return ("lemon", "alien_violet")
    return ("lemon", BLACK) if (band == 5 and side in (2, 5)) or (band == 4 and side in (3, 4)) else "lemon"


@piece("BudgieCage")
def budgie_cage():
    """A green budgie on its perch in an arched wire cage, with a swing, a bell, a seed cup and a cuttlebone."""
    p = Prop("GD_BudgieCage_01")
    w, d, _h = PEN
    lib.prism(p, "label_blue", lib.chamfered(0, 0, w / 2, d / 2, 0.012), 0.0, 0.030, bevel=0.003)
    lib.prism(p, "dough", lib.chamfered(0, 0, w / 2 - 0.010, d / 2 - 0.010, 0.010), 0.028, 0.0315)
    bars(p, "metal_galv")
    lib.sweep(p, "wood_light", [(-0.1170, 0, 0.140), (0.1170, 0, 0.140)], 0.0050, n=8)                                                   # the perches
    lib.sweep(p, "wood_light", [(0.0431, -0.0870, 0.085), (0.0431, 0.0870, 0.085)], 0.0045, n=8)
    for x, y, colour, filled in ((-0.100, 0.030, "label_red", "hay"), (0.100, 0.040, "label_red", "water_blue")):
        lib.block(p, colour, (x - 0.017, y - 0.018, 0.108), (x + 0.017, y + 0.018, 0.128), cut=0.003)
        lib.block(p, filled, (x - 0.014, y - 0.015, 0.127), (x + 0.014, y + 0.015, 0.1295))
    lib.prism(p, "enamel_white", [(0.070, 0.172), (0.084, 0.166), (0.092, 0.186), (0.090, 0.214), (0.078, 0.222), (0.070, 0.200)], 0.0790, 0.0868, plane="y", bevel=0.002)                # the cuttlebone at the back bars
    hook = arch(13 / 20)[0]                                                                                                                                 # below a wire of the roof
    with p.part("Swing", pivot=(hook, 0.024, 0.2850), kind="hinge", axis="x", limit=15):
        for side in (-1, 1):
            lib.sweep(p, "metal_dark", [(hook, 0.024, 0.2850), (hook + side * 0.026, 0.024, 0.2450), (hook + side * 0.026, 0.024, 0.1900)], 0.0010, n=3)
        lib.sweep(p, "food_orange", [(hook - 0.032, 0.024, 0.1900), (hook + 0.032, 0.024, 0.1900)], 0.0040, n=7)
        lib.lathe(p, "gold", [(0.168, 0.0080), (0.172, 0.0072), (0.180, 0.0046), (0.1865, 0.0016)], centre=(hook, 0.024), n=9)                         # and a bell
    lib.sweep(p, "metal_dark", [(hook, 0.024, 0.2840), (hook, 0.024, 0.2946)], 0.0011, n=4)            # its hook
    perch = 0.1450
    put = frame_of((-0.034, 0, perch), -62, 1.0)
    coat = "alien_green"
    with p.part(BODY, pivot=tuple(put(0, 0, 0)), kind="hinge", axis="z", limit=12):
        path = [put(u, 0, v) for u, v in ((-0.0270, -0.0030), (-0.0190, 0.0110), (-0.0060, 0.0270), (0.0040, 0.0420), (0.0100, 0.0560))]
        hide(p, path, [0.0055, 0.0135, 0.0170, 0.0165, 0.0115], [0.0060, 0.0130, 0.0165, 0.0155, 0.0115], lambda band, side: "lemon" if side in (0, 7) and band > 1 else coat)
        for side in (-1, 1):
            fold = [put(u, side * v, w) for u, v, w in ((0.0010, 0.0150, 0.0480), (-0.0090, 0.0178, 0.0360), (-0.0200, 0.0150, 0.0190), (-0.0310, 0.0090, 0.0010), (-0.0400, 0.0042, -0.0140))]
            fold = smooth(fold, 2)
            hide(p, fold, base.along([0.0030, 0.0040, 0.0038, 0.0028, 0.0010], len(fold)), base.along([0.0075, 0.0120, 0.0110, 0.0070, 0.0020], len(fold)), base.mirrored(wing_bars, side, 6), n=6)
            shin = put(-0.0010, side * 0.0075, 0.0160)
            lib.sweep(p, "fabric_pink", [shin, put(0.0010, side * 0.0075, 0.0015)], [0.0036, 0.0020], n=5)
            for turn in (-0.0020, 0.0020):
                lib.sweep(p, "fabric_pink", [put(-0.0010, side * 0.0075 + turn, 0.0010), put(0.0050, side * 0.0075 + turn * 1.6, 0.0000), put(0.0066, side * 0.0075 + turn * 1.6, -0.0050)], [0.0017, 0.0015, 0.0007], n=4)
        for v in (-0.0022, 0.0022):
            lib.sweep(p, "truck_blue", [put(-0.0250, v, 0.0010), put(-0.0390, v * 0.9, -0.0250), put(-0.0520, v * 0.5, -0.0530)], [0.0042, 0.0034, 0.0008], n=5)                 # the long tail
    with p.part(HEAD, pivot=tuple(put(0.0095, 0, 0.0560)), kind="hinge", axis="z", limit=40, on=BODY):
        head = ((-0.0008, 0.0040), (0.0025, 0.0096), (0.0050, 0.0118), (0.0078, 0.0133), (0.0105, 0.0139), (0.0165, 0.0137), (0.0220, 0.0110), (0.0265, 0.0055))
        hide(p, [put(u, 0, 0.0655) for u, _r in head], [r for _u, r in head], [r for _u, r in head], budgie_face)
        lib.sweep(p, "crust", [put(0.0240, 0, 0.0665), put(0.0290, 0, 0.0640), put(0.0290, 0, 0.0580)], [0.0042, 0.0032, 0.0006], n=6)
        shapes.blob(p, "wing_blue", tuple(put(0.0246, 0, 0.0700)), (0.0034, 0.0034, 0.0020), n=6, rings=1)                                       # the blue skin over its beak
        for side in (-1, 1):
            shapes.blob(p, "enamel_white", tuple(put(0.0190, side * 0.0100, 0.0690)), (0.0026, 0.0026, 0.0027), n=7, rings=1)
            shapes.blob(p, BLACK, tuple(put(0.0198, side * 0.0110, 0.0690)), (0.0020, 0.0020, 0.0020), n=7, rings=1)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Decor")
