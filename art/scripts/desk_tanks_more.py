"""The second set of small animals in a tank on a desk: an axolotl, a tree frog, a chameleon, a young iguana, a ball python, a tortoise, two seahorses and
a hermit crab (docs/assets/briefs/desk-tanks.md, with sizes and parts).

The tanks and the ways to make a skin, a shell or a branch are those of desk_tanks.py. Run through tools/build_site_assets.py, group "desk_tanks_more".
"""

from math import cos, pi, radians, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import decor_shapes as shapes
import desk_tanks as base
import fresh_lib as lib
from desk_lib import Vector
from desk_tanks import BLACK, BODY, DEEP, HEAD, LEAF, ROCK, TAIL, TALL, WIDE, along, hide, smooth, stones, tank, weed
from fresh_lib import Prop

SIZE = (WIDE, DEEP, TALL)
CAGE = (0.260, DEEP, 0.312)                                  # the chameleon's: a tall one, as it lives in bushes
UP = Vector((0, 0, 1))

PIECES, piece = lib.registry()


# ===== shapes =======================================================================================================
def bowl(p, x, y, bed, r=0.026, colour="terracotta", filled="water_blue"):
    """A low dish on the ground with water in it."""
    lib.lathe(p, colour, [(bed - 0.003, r * 0.86), (bed + 0.009, r), (bed + 0.009, r * 0.84), (bed + 0.003, r * 0.72)], centre=(x, y), n=10)
    lib.lathe(p, filled, [(bed + 0.002, r * 0.74), (bed + 0.0062, r * 0.79)], centre=(x, y), n=10)


def leaf(p, colour, root, tip, wide, lift=0.006):
    """A broad pointed leaf from root to tip, a little arched and as thick as a card."""
    root, tip = Vector(root), Vector(tip)
    way = tip - root
    side = way.cross(UP).normalized()
    up = side.cross(way).normalized()
    edge = [(0.0, 0.10), (0.25, 0.85), (0.50, 1.0), (0.78, 0.60), (1.0, 0.04)]
    rings = []
    for along_it, share in edge:
        spine = root + way * along_it + up * (lift * 4 * along_it * (1 - along_it))
        half = side * (wide * share)
        droop = up * (wide * share * 0.25)
        rings.append([spine - half - droop, spine + up * 0.0006, spine + half - droop, spine - up * 0.0010])
    p.loft_rings(colour, rings)


def claws(p, colour, foot, way, across, long=0.008, thick=0.0020, count=3):
    """Toes that reach forward over a branch or a stone."""
    for k in range(count):
        turn = -0.55 + 1.1 * k / (count - 1)
        lib.sweep(p, colour, [foot, foot + (way + across * turn).normalized() * long - UP * 0.0015], [thick, thick * 0.35], n=3)


# ===== in water =====================================================================================================
def axolotl_coat(_band, side):
    return "skin_pale" if side in (3, 4) else "pink"


def gills(p, x, y, z):
    """Three feathery gills on each side of the head, red, swept back."""
    for side in (-1, 1):
        for back, out, up in ((-0.35, 0.55, 0.95), (-0.75, 0.85, 0.50), (-0.90, 0.95, 0.02)):
            root = Vector((x, y + side * 0.016, z + 0.004))
            way = Vector((back, side * out, up)).normalized()
            lib.sweep(p, "pink", [root, root + way * 0.015, root + way * 0.028 + UP * 0.001], [0.0034, 0.0024, 0.0008], n=5)
            frill = way.cross(Vector((0, side, 0.2))).normalized()
            for k in range(1, 5):
                at = root + way * 0.006 * k
                for turn in (-1, 1):
                    lib.sweep(p, "label_red", [at, at + (frill * turn + way * 0.7).normalized() * (0.0098 - 0.0012 * k)], [0.0016, 0.0004], n=3)


@piece("AxolotlTank")
def axolotl_tank():
    """A pink axolotl with red gills on dark sand, with a smooth cave, stones and plants in cool water."""
    p = Prop("GD_AxolotlTank_01")
    tank(p, SIZE, "office_grey", 0.036, base.deep_blue(SIZE), water=0.226)
    bed = 0.036
    arch = [(cos(pi * k / 8), sin(pi * k / 8)) for k in range(9)]                          # half a clay pot to hide in
    outer = [(-0.132 + 0.046 * u, bed - 0.004 + 0.062 * v) for u, v in arch]
    inner = [(-0.132 + 0.038 * u, bed - 0.004 + 0.053 * v) for u, v in reversed(arch)]
    lib.prism(p, "terracotta", outer + inner, 0.026, 0.090, plane="y")
    lib.prism(p, "shadow", [(-0.132 + 0.039 * u, bed - 0.004 + 0.054 * v) for u, v in arch], 0.070, 0.088, plane="y")
    weed(p, 0.160, 0.062, bed, 0.165, 6)
    weed(p, 0.110, 0.078, bed, 0.120, 5, "corn_green")
    weed(p, -0.045, 0.080, bed, 0.140, 6, "fabric_green")
    weed(p, 0.030, 0.082, bed, 0.080, 5)
    stones(p, ((-0.160, -0.060, 0.015, ROCK), (0.150, -0.062, 0.018, "fabric_grey"), (0.126, -0.072, 0.010, "concrete"), (0.175, 0.010, 0.013, ROCK)), bed)
    y, z = -0.018, bed + 0.019
    with p.part(BODY, pivot=(0.0, y, bed), kind="slide", axis="x", limit=0.02):
        spine = smooth([(-0.040, y, z - 0.002), (-0.014, y, z), (0.014, y, z + 0.001), (0.040, y, z)], 3)
        hide(p, spine, along([0.010, 0.0165, 0.0185, 0.0150], len(spine)), along([0.0115, 0.0145, 0.0155, 0.0120], len(spine)), axolotl_coat)
        for x, side, ahead in ((0.030, -1, 0.5), (0.030, 1, 0.5), (-0.028, -1, -0.45), (-0.028, 1, -0.45)):
            hip = Vector((x, y + side * 0.012, z - 0.004))
            foot = Vector((x + ahead * 0.020, y + side * 0.034, bed + 0.0024))
            lib.sweep(p, "pink", [hip, hip.lerp(foot, 0.55) + UP * 0.003, foot], [0.0056, 0.0044, 0.0030], n=5)
            claws(p, "skin_pale", foot, Vector((ahead, side * 0.9, 0)).normalized(), Vector((side * 0.9, -ahead, 0)).normalized(), 0.0095, 0.0016, 4 if ahead > 0 else 5)
    with p.part(TAIL, pivot=(-0.038, y, z), kind="hinge", axis="z", limit=25, on=BODY):
        tail = smooth([(-0.036, y, z - 0.002), (-0.066, y, z - 0.001), (-0.098, y, z), (-0.126, y, z + 0.001)], 2)
        hide(p, tail, along([0.0100, 0.0062, 0.0036, 0.0010], len(tail)), along([0.0115, 0.0095, 0.0065, 0.0016], len(tail)), axolotl_coat)
        base.fin(p, "fabric_pink", [(-0.030, y, z + 0.008), (-0.058, y, z + 0.021), (-0.090, y, z + 0.022), (-0.118, y, z + 0.012), (-0.138, y, z + 0.001), (-0.116, y, z - 0.010),
                                    (-0.086, y, z - 0.0155), (-0.058, y, z - 0.0135)], 0.0016)
    with p.part(HEAD, pivot=(0.040, y, z), kind="hinge", axis="z", limit=20, on=BODY):
        path = [(0.037, y, z), (0.048, y, z + 0.0005), (0.062, y, z + 0.0005), (0.077, y, z - 0.001), (0.087, y, z - 0.003)]
        hide(p, path, [0.0142, 0.0205, 0.0240, 0.0200, 0.0092], [0.0115, 0.0130, 0.0125, 0.0092, 0.0042], axolotl_coat)
        gills(p, 0.050, y, z)
        for side in (-1, 1):
            shapes.blob(p, BLACK, (0.0745, y + side * 0.0155, z + 0.0062), (0.0021, 0.0019, 0.0021), n=6, rings=1)
        mouth = [(0.068, y - 0.0207, z - 0.0023), (0.0785, y - 0.0159, z - 0.0042), (0.0868, y - 0.0078, z - 0.0044), (0.0872, y, z - 0.0044)]
        lib.sweep(p, "fabric_pink", [*mouth, *((x, 2 * y - q, h) for x, q, h in reversed(mouth[:-1]))], 0.0008, n=3)      # the line of its smile
    return p


SEAHORSE = ((-0.0010, 0.0745, 0.0052), (-0.0040, 0.0670, 0.0058), (0.0005, 0.0590, 0.0076), (0.0045, 0.0490, 0.0104), (0.0035, 0.0390, 0.0102), (-0.0010, 0.0300, 0.0074),
            (-0.0045, 0.0215, 0.0050), (-0.0040, 0.0120, 0.0038), (0.0005, 0.0040, 0.0032), (0.0070, -0.0010, 0.0027), (0.0135, 0.0010, 0.0023), (0.0158, 0.0060, 0.0019),
            (0.0125, 0.0100, 0.0015), (0.0066, 0.0095, 0.0010))              # (ahead, up, half width) from the neck to the curl of the tail
CURL = (0.0, 0.0008, 0.0062, 0.0094, 0.0094)                  # how far its last points go behind the blade it holds


def seahorse(p, role, at, way, coat, ring):
    """A seahorse that looks along +-X: a ringed body, a belly, a long snout, a crown and a curled tail. `at` is the lowest point of its tail."""
    x, y, z = at
    place = lambda u, v, w=0.0: Vector((x + way * u, y + w, z + v))  # noqa: E731
    blade = [(0.0098, -z + 0.030, 0.0046), (0.0098, -0.002, 0.0046), (0.0098, 0.0070, 0.0050), (0.0100, 0.030, 0.0140), (0.0080, 0.085, 0.0200)]
    lib.sweep(p, LEAF, [place(u, v, w) for u, v, w in blade], [0.0020, 0.0018, 0.0018, 0.0016, 0.0005], n=4)      # the grass: through the curl, then up behind the body
    with p.part(role, pivot=tuple(place(0.0070, 0.0030)), kind="hinge", axis="z", limit=20):
        behind = dict(zip(((u, v) for u, v, _r in SEAHORSE[-len(CURL):]), CURL))
        fine = []
        for (u0, v0, r0), (u1, v1, r1) in zip(SEAHORSE, SEAHORSE[1:]):
            fine.append((u0, v0, r0))
            if r0 > 0.0035:                                                                        # the thin end of the tail has fewer rings
                fine.append(((u0 + u1) / 2, (v0 + v1) / 2, (r0 + r1) / 2))
        fine.append(SEAHORSE[-1])
        for k, ((u0, v0, r0), (u1, v1, r1)) in enumerate(zip(fine, fine[1:])):                     # the bony rings: each segment starts wide and ends narrower
            lib.sweep(p, ring if k % 2 else coat, [place(u0, v0, behind.get((u0, v0), 0.0)), place(u1, v1, behind.get((u1, v1), 0.0))], [r0 * 1.04, r1 * 0.93], n=5)
        lib.sweep(p, coat, [place(-0.0050, 0.0760), place(0.0030, 0.0790), place(0.0110, 0.0775), place(0.0165, 0.0755)], [0.0042, 0.0070, 0.0056, 0.0028], n=7)
        lib.sweep(p, coat, [place(0.0150, 0.0757), place(0.0260, 0.0728), place(0.0275, 0.0725)], [0.0024, 0.0020, 0.0030], n=6)
        for u, v, h in ((-0.0010, 0.0845, 0.0070), (0.0028, 0.0850, 0.0085), (-0.0042, 0.0815, 0.0055)):
            lib.sweep(p, ring, [place(u, v - 0.003), place(u - 0.001, v + h - 0.003)], [0.0017, 0.0005], n=4)
        for side in (-1, 1):
            shapes.blob(p, "enamel_white", tuple(place(0.0068, 0.0795, side * 0.0052)), (0.0024, 0.0016, 0.0024), n=6, rings=1)
            shapes.blob(p, BLACK, tuple(place(0.0071, 0.0795, side * 0.0064)), (0.0014, 0.0010, 0.0014), n=6, rings=1)
            shapes.blob(p, ring, tuple(place(0.0000, 0.0735, side * 0.0050)), (0.0036, 0.0009, 0.0024), n=6, rings=1)   # the small fin behind the cheek
        back = [(-0.0045, 0.0465), (-0.0155, 0.0480), (-0.0180, 0.0400), (-0.0150, 0.0325), (-0.0060, 0.0325)]
        base.fin(p, "cream", [tuple(place(u, v)) for u, v in back], 0.0010)


@piece("SeahorseTank")
def seahorse_tank():
    """Two seahorses, one yellow and one orange, that hold on to sea grass beside a coral, over white sand."""
    p = Prop("GD_SeahorseTank_01")
    tank(p, SIZE, "enamel_cream", 0.034, base.deep_blue(SIZE), water=0.232)
    bed = 0.034
    for x, y, up, r, colour in ((0.130, 0.046, 0.014, 0.040, ROCK), (0.166, 0.058, 0.010, 0.030, "concrete"), (0.104, 0.062, 0.010, 0.030, "fabric_grey"), (0.140, 0.064, 0.040, 0.030, ROCK)):  # the reef
        shapes.blob(p, colour, (x, y, bed + up), (r, r * 0.8, r * 0.8), n=7, rings=2)
    for x, y, z, colour, tall in ((0.128, 0.040, bed + 0.040, "label_red", 0.070), (0.160, 0.044, bed + 0.030, "fabric_pink", 0.056), (0.102, 0.050, bed + 0.030, "alien_violet", 0.050)):
        for k in range(4):                                                                                                                       # branching corals
            a = 2 * pi * k / 4 + x * 50
            knee = Vector((x + 0.010 * cos(a), y + 0.008 * sin(a), z + tall * 0.45))
            tip = Vector((x + 0.020 * cos(a), y + 0.014 * sin(a), z + tall * (0.85 + 0.15 * (k % 2))))
            lib.sweep(p, colour, [(x, y, z - 0.006), knee, tip], [0.0052, 0.0042, 0.0030], n=4)
            lib.sweep(p, colour, [knee, knee + Vector((0.010 * cos(a + 1.2), 0.008 * sin(a + 1.2), tall * 0.28))], [0.0036, 0.0026], n=4)
    weed(p, -0.160, 0.064, bed, 0.170, 5)
    weed(p, -0.020, 0.080, bed, 0.120, 4, "fabric_green")
    stones(p, ((-0.165, -0.060, 0.013, ROCK), (0.085, -0.066, 0.012, "concrete"), (0.160, -0.056, 0.016, "stucco")), bed)
    lib.lathe(p, "horn_cream", [(bed, 0.010), (bed + 0.006, 0.0085), (bed + 0.012, 0.0055), (bed + 0.020, 0.001)], centre=(0.122, -0.070), n=8)    # a shell
    for x, y, tall in ((-0.1030, 0.008, 0.120), (-0.1260, 0.010, 0.100), (0.0050, 0.010, 0.105)):
        lib.sweep(p, LEAF, [(x, y, bed - 0.003), (x + 0.001, y, bed + tall * 0.5), (x + 0.006, y + 0.006, bed + tall)], [0.0022, 0.0020, 0.0006], n=4)      # more of the grass
    seahorse(p, "Seahorse1", (-0.1256, -0.014, bed + 0.062), 1, "banana_yellow", "golden")
    seahorse(p, "Seahorse2", (0.0268, -0.014, bed + 0.042), -1, "orange_cat", "basket_orange")
    return p


# ===== on land ======================================================================================================
def frog_coat(band, side):
    """Green above, blue bars on its sides, a pale belly."""
    if side in (3, 4):
        return "enamel_cream"
    if side in (2, 5) and band in (1, 2, 3):
        return "truck_blue" if band % 2 else "paint_yellow"
    return "corn_leaf"


FROG = 1.3                                                   # how much larger than life, 7 cm, the frog is


def frog_legs(p, put):
    """Folded hind legs and straight front ones, with orange feet and round pads. put(ahead, left, up): a point about the frog."""
    for side in (-1, 1):
        hip, knee, heel, toe = put(-0.022, side * 0.010, 0.012), put(0.004, side * 0.027, 0.019), put(-0.021, side * 0.028, 0.004), put(-0.004, side * 0.032, 0.0020)
        lib.sweep(p, "corn_leaf", [hip, hip.lerp(knee, 0.5) + UP * 0.001, knee], [x * FROG for x in [0.0070, 0.0072, 0.0046]], n=6)
        lib.sweep(p, "corn_leaf", [knee, knee.lerp(heel, 0.5), heel], [x * FROG for x in [0.0046, 0.0042, 0.0028]], n=5)
        lib.sweep(p, "food_orange", [heel, toe], [x * FROG for x in [0.0028, 0.0022]], n=5)
        shoulder, elbow, hand = put(0.014, side * 0.008, 0.013), put(0.013, side * 0.024, 0.008), put(0.023, side * 0.026, 0.0022)
        lib.sweep(p, "corn_leaf", [shoulder, elbow], [x * FROG for x in [0.0046, 0.0034]], n=5)
        lib.sweep(p, "food_orange", [elbow, hand], [x * FROG for x in [0.0032, 0.0022]], n=5)
        for root, (u, v) in ((toe, (-0.004, 0.032)), (hand, (0.023, 0.026))):
            for du, dv in ((0.011, -0.004), (0.0115, 0.002), (0.0075, 0.0085)):
                tip = put(u + du, side * (v + dv), 0.0016)
                lib.sweep(p, "food_orange", [root, tip], [x * FROG for x in [0.0016, 0.0010]], n=3)
                shapes.blob(p, "food_orange", tuple(tip), (0.0030, 0.0030, 0.0017), n=6, rings=1)


@piece("FrogTank")
def frog_tank():
    """A red-eyed tree frog, green with blue and yellow sides and orange feet, on a mossy stump among broad leaves."""
    p = Prop("GD_FrogTank_01")
    tank(p, SIZE, "dirt", 0.040, base.forest(SIZE), mesh=True)
    bed, top = 0.040, 0.100
    lib.lathe(p, "log", [(bed - 0.004, 0.077), (bed + 0.010, 0.072), (top - 0.004, 0.070), (top, 0.067)], centre=(0.020, -0.012), n=11)             # the stump
    lib.lathe(p, "wood_light", [(top - 0.001, 0.065), (top + 0.0008, 0.065)], centre=(0.020, -0.012), n=11)
    for x, y, r in ((0.070, 0.026, 0.017), (0.024, 0.046, 0.014)):
        shapes.blob(p, "grass", (x, y, top - 0.003), (r, r * 0.8, 0.0065), n=8, rings=1)
    for x, y, rx, ry in ((-0.110, 0.030, 0.060, 0.046), (0.150, -0.020, 0.036, 0.050), (0.050, -0.076, 0.050, 0.016)):
        shapes.blob(p, "grass", (x, y, bed), (rx, ry, 0.010), n=8, rings=1)
    for x, y, reach, tall, count in ((-0.125, 0.050, 0.062, 0.120, 6), (0.140, 0.052, 0.050, 0.130, 5)):                                          # two plants with broad leaves
        for k in range(count):
            a = 2 * pi * k / count + 0.4
            knee = Vector((x + reach * 0.30 * cos(a), y + reach * 0.22 * sin(a), bed + tall * (0.55 + 0.25 * (k % 3) / 2)))
            tip = Vector((x + reach * cos(a), max(-0.085, min(0.088, y + reach * 0.62 * sin(a))), knee.z + 0.004 - 0.014 * (k % 2)))
            lib.sweep(p, LEAF, [(x, y, bed - 0.003), knee], [0.0022, 0.0014], n=4)
            leaf(p, "leaf_dark" if k % 2 else LEAF, knee, tip, 0.015)
    bowl(p, -0.140, -0.058, bed)
    stones(p, ((0.165, -0.070, 0.013, ROCK), (-0.085, -0.074, 0.009, "concrete")), bed)
    way = Vector((cos(radians(-32)), sin(radians(-32)), 0))
    left = UP.cross(way)
    here = Vector((0.018, -0.014, top + 0.0008))
    put = lambda u, v, w: here + (way * u + left * v + UP * w) * FROG  # noqa: E731
    with p.part(BODY, pivot=tuple(here), kind="hinge", axis="z", limit=10):
        path = [put(-0.032, 0, 0.0095), put(-0.022, 0, 0.0125), put(-0.006, 0, 0.0170), put(0.010, 0, 0.0200), put(0.022, 0, 0.0220), put(0.032, 0, 0.0210), put(0.0385, 0, 0.0185)]
        hide(p, path, [x * FROG for x in [0.0060, 0.0125, 0.0155, 0.0145, 0.0150, 0.0125, 0.0050]], [x * FROG for x in [0.0055, 0.0100, 0.0130, 0.0120, 0.0100, 0.0078, 0.0036]], frog_coat)
        frog_legs(p, put)
        for side in (-1, 1):
            at = put(0.0215, side * 0.0115, 0.0300)
            shapes.blob(p, "corn_leaf", tuple(at - UP * 0.0029), (0.0086, 0.0086, 0.0068), n=7, rings=1)
            shapes.blob(p, "label_red", tuple(at), (0.0075, 0.0075, 0.0075), n=8, rings=2)
            look = (left * side + way * 0.35).normalized()
            shapes.blob(p, BLACK, tuple(at + look * 0.0052), (0.0029, 0.0029, 0.0052), n=6, rings=1)
    return p


def chameleon_coat(band, side):
    """Green with yellow bars down its sides, darker along the back."""
    if side in (0, 7):
        return "corn_green"
    return "paint_yellow" if band % 3 == 1 else "corn_leaf"


def chameleon_legs(p, y, z, perch):
    """Four thin legs, each foot in two halves round the branch."""
    for x, ahead in ((0.026, 1), (-0.026, -1)):
        for side in (-1, 1):
            hip = Vector((x, y + side * 0.006, z - 0.006))
            knee = Vector((x + ahead * 0.016 * (1 if side < 0 else 0.4), y + side * 0.016, z - 0.014))
            foot = Vector((x + ahead * 0.007 + side * 0.006, y + side * 0.0055, perch + 0.0060))
            lib.sweep(p, "corn_leaf", [hip, knee, foot], [0.0046, 0.0034, 0.0030], n=5)
            for grip in (-1, 1):                                                                                          # the two halves of a foot, round the branch
                lib.sweep(p, "corn_green", [foot, foot + Vector((grip * 0.0035, side * 0.0035, -0.004)), foot + Vector((grip * 0.0035, side * 0.0040, -0.0095))], [0.0028, 0.0022, 0.0012], n=4)


@piece("ChameleonTank")
def chameleon_tank():
    """A veiled chameleon on a branch in a tall leafy cage: a high crest, eyes on turrets and the tail rolled up."""
    p = Prop("GD_ChameleonTank_01")
    _w, _d, h = CAGE
    tank(p, CAGE, "dirt", 0.036, ("siding_green", base.hills(CAGE, (("fabric_green", h * 0.66, 2.0, 0.5), ("leaf_dark", h * 0.42, 1.5, 2), (base.PINE, h * 0.22, 2.0, 1)))), mesh=True)
    bed, perch = 0.036, 0.142
    lib.sweep(p, "log", [(-0.1245, 0.010, perch - 0.012), (-0.060, 0.006, perch - 0.004), (0.020, 0.0, perch), (0.080, 0.006, perch + 0.004), (0.1245, 0.016, perch + 0.016)],
              [0.0075, 0.0070, 0.0066, 0.0062, 0.0055], n=7)
    lib.sweep(p, "log", [(0.070, 0.070, bed - 0.004), (0.074, 0.050, 0.100), (0.080, 0.010, perch + 0.003)], [0.0090, 0.0075, 0.0058], n=6)             # what holds it up
    lib.sweep(p, "log", [(0.074, 0.050, 0.100), (0.030, 0.066, 0.190), (-0.020, 0.072, 0.262)], [0.0066, 0.0050, 0.0030], n=6)
    for k, (root, tip) in enumerate((((-0.020, 0.072, 0.262), (-0.070, 0.066, 0.246)), ((-0.018, 0.072, 0.260), (0.030, 0.060, 0.276)), ((0.010, 0.068, 0.220), (-0.050, 0.064, 0.200)),
                                     ((0.030, 0.066, 0.190), (0.088, 0.060, 0.212)), ((0.100, 0.014, perch + 0.010), (0.112, -0.040, perch + 0.026)), ((-0.105, 0.010, perch - 0.008), (-0.108, 0.066, perch + 0.020)),
                                     ((0.060, 0.056, 0.130), (0.006, 0.066, 0.112)), ((0.072, 0.056, 0.100), (0.112, 0.020, 0.088)))):
        leaf(p, LEAF if k % 2 else "leaf_dark", root, tip, 0.016)
    for x, y, tall in ((-0.085, 0.058, 0.100), (0.020, 0.070, 0.080)):
        weed(p, x, y, bed, tall, 6, lean=0.026)
    stones(p, ((-0.070, -0.060, 0.014, ROCK), (0.080, -0.066, 0.011, "concrete")), bed)
    shapes.blob(p, "grass", (0.030, -0.040, bed), (0.060, 0.040, 0.009), n=8, rings=1)
    y, z = 0.001, perch + 0.033
    with p.part(BODY, pivot=(0.0, y, z), kind="slide", axis="x", limit=0.005):
        spine = smooth([(-0.046, y, z - 0.008), (-0.026, y, z + 0.001), (0.0, y, z + 0.005), (0.022, y, z + 0.003), (0.040, y, z + 0.002)], 3)
        hide(p, spine, along([0.0045, 0.0085, 0.0105, 0.0095, 0.0070], len(spine)), along([0.0070, 0.0180, 0.0225, 0.0190, 0.0120], len(spine)), chameleon_coat)
        for k in range(9):                                                                                                   # the small teeth of its back
            q = spine[2 + k] + UP * (along([0.0070, 0.0180, 0.0225, 0.0190, 0.0120], len(spine))[2 + k] - 0.001)
            lib.sweep(p, "corn_green", [q, q + Vector((-0.002, 0, 0.0042))], [0.0018, 0.0004], n=3)
        chameleon_legs(p, y, z, perch)
    with p.part(TAIL, pivot=(-0.044, y, z - 0.008), kind="hinge", axis="y", limit=8, on=BODY):
        centre = Vector((-0.066, y - 0.018, perch - 0.026))
        curl = [Vector((-0.043, y, z - 0.0075)), Vector((-0.064, y - 0.006, z - 0.018)), Vector((-0.084, y - 0.014, perch + 0.000))]
        for k in range(13):
            a, r = radians(165 + 42 * k), 0.0245 - 0.0016 * k
            curl.append(centre + Vector((r * cos(a), 0, r * sin(a))))
        lib.sweep(p, "corn_leaf", curl, along([0.0066, 0.0050, 0.0042, 0.0036, 0.0030, 0.0022, 0.0014], len(curl)), n=6)
    with p.part(HEAD, pivot=(0.040, y, z + 0.004), kind="hinge", axis="z", limit=15, on=BODY):
        path = [(0.036, y, z + 0.003), (0.048, y, z + 0.006), (0.060, y, z + 0.006), (0.072, y, z + 0.003), (0.080, y, z + 0.0005)]
        hide(p, path, [0.0070, 0.0105, 0.0098, 0.0066, 0.0030], [0.0120, 0.0140, 0.0112, 0.0070, 0.0036], lambda band, side: "corn_green" if band == 1 and side in (1, 6) else "corn_leaf")
        crest = [(0.034, z + 0.012), (0.026, z + 0.038), (0.032, z + 0.046), (0.046, z + 0.034), (0.063, z + 0.014), (0.056, z + 0.008)]
        lib.prism(p, "corn_leaf", crest, y - 0.0034, y + 0.0034, bevel=0.0012, plane="y")
        lib.prism(p, "paint_yellow", [(0.0345, z + 0.020), (0.0312, z + 0.036), (0.0350, z + 0.0385), (0.0440, z + 0.029)], y - 0.0038, y + 0.0038, plane="y")
        lib.sweep(p, "corn_green", [(0.064, y - 0.0088, z + 0.0010), (0.074, y - 0.0058, z - 0.0012), (0.0812, y, z - 0.0012), (0.074, y + 0.0058, z - 0.0012), (0.064, y + 0.0088, z + 0.0010)], 0.0009, n=3)
    for side, name in ((-1, "Eye_R"), (1, "Eye_L")):
        root = Vector((0.0615, y + side * 0.0085, z + 0.0090))
        with p.part(name, pivot=tuple(root), kind="hinge", axis="z", limit=30, on=HEAD):
            shapes.blob(p, "corn_green", tuple(root + Vector((0, side * 0.0012, 0))), (0.0056, 0.0052, 0.0056), n=8, rings=2)
            shapes.blob(p, "paint_yellow", tuple(root + Vector((0.0008, side * 0.0050, 0))), (0.0026, 0.0018, 0.0026), n=7, rings=1)
            shapes.blob(p, BLACK, tuple(root + Vector((0.0009, side * 0.0062, 0))), (0.0015, 0.0013, 0.0015), n=6, rings=1)
    return p


IGUANA, STRIPE = "apple_green", "tractor_green"


def iguana_coat(band, side):
    if side in (3, 4):
        return "lettuce_heart"
    return STRIPE if band % 4 == 2 and side not in (2, 5) else IGUANA


def iguana_spikes(p, points, heights):
    """The comb of soft spines from the neck to the tail."""
    for q, tall in zip(points, heights):
        lib.sweep(p, "corn_leaf", [q, q + UP * tall - Vector((tall * 0.5, 0, 0))], [0.0020, 0.0004], n=3)


def iguana_head(p, neck, way, across):
    """A blunt head with a flap under the chin and the round scale below its ear."""
    out = (way + UP * 0.12).normalized()
    path = [neck - out * 0.004, neck + out * 0.010, neck + out * 0.022, neck + out * 0.034, neck + out * 0.042]
    hide(p, path, [0.0088, 0.0125, 0.0115, 0.0085, 0.0045], [0.0095, 0.0118, 0.0112, 0.0085, 0.0048], lambda band, side: "lettuce_heart" if side in (3, 4) else IGUANA)
    flap = [neck + out * 0.026 - UP * 0.009, neck + out * 0.019 - UP * 0.0185, neck + out * 0.008 - UP * 0.0185, neck - out * 0.006 - UP * 0.0105, neck - UP * 0.004]
    thick = across * 0.0011
    p.loft_rings("corn_leaf", [[q - thick for q in flap], [q + thick for q in flap]])
    for side in (-1, 1):
        for ahead, up, wide, r, colour in ((0.011, -0.0035, 0.0106, 0.0038, "enamel_cream"), (0.0075, 0.0040, 0.0100, 0.0022, STRIPE)):             # the round scale, and the ear above it
            disc = neck + out * ahead + UP * up + across * side * wide
            lib.sweep(p, colour, [disc, disc + across * side * 0.0016], [r, r * 0.8], n=8)
        at = neck + out * 0.024 + across * side * 0.0098 + UP * 0.0045
        shapes.blob(p, "food_orange", tuple(at), (0.0032, 0.0024, 0.0030), n=6, rings=1)
        shapes.blob(p, BLACK, tuple(at + across * side * 0.0016), (0.0017, 0.0016, 0.0019), n=6, rings=1)
        shapes.blob(p, BLACK, tuple(neck + out * 0.0395 + across * side * 0.0042 + UP * 0.0022), (0.0009, 0.0009, 0.0009), n=5, rings=1)


@piece("IguanaTank")
def iguana_tank():
    """A young green iguana along a branch: a comb of spines, a flap under its chin and a long striped tail."""
    p = Prop("GD_IguanaTank_01")
    tank(p, SIZE, "fabric_brown", 0.036, base.forest(SIZE), mesh=True)
    base.lamp(p, 0.095)
    bed = 0.036
    a, b = Vector((-0.190, -0.004, 0.072)), Vector((0.158, -0.010, 0.118))
    base.log(p, a, b, 0.014, "log", "wood_light")
    lib.sweep(p, "log", [(0.128, 0.044, bed - 0.004), (0.130, 0.030, 0.080), (0.126, 0.000, 0.110)], [0.0120, 0.0105, 0.0085], n=6)
    lib.sweep(p, "log", [(-0.150, 0.036, bed - 0.004), (-0.146, 0.022, 0.058), (-0.150, 0.000, 0.074)], [0.0110, 0.0100, 0.0085], n=6)
    for x, y, reach, tall, count in ((-0.060, 0.066, 0.056, 0.130, 6), (0.060, 0.070, 0.046, 0.090, 5)):
        for k in range(count):
            turn = 2 * pi * k / count + 0.7
            knee = Vector((x + reach * 0.35 * cos(turn), y + reach * 0.10 * sin(turn), bed + tall * (0.60 + 0.20 * (k % 3))))
            tip = Vector((x + reach * cos(turn), y + reach * 0.35 * sin(turn), knee.z + 0.012))
            lib.sweep(p, LEAF, [(x, y, bed - 0.003), knee], [0.0022, 0.0014], n=4)
            leaf(p, "leaf_dark" if k % 2 else LEAF, knee, tip, 0.014)
    bowl(p, 0.150, -0.066, bed, 0.024)
    lib.lathe(p, "fabric_grey", [(bed - 0.003, 0.024), (bed + 0.009, 0.027), (bed + 0.009, 0.022), (bed + 0.004, 0.019)], centre=(-0.080, -0.066), n=10)           # greens and a strawberry
    for x, y, colour in ((-0.088, -0.062, "corn_green"), (-0.072, -0.072, LEAF), (-0.074, -0.060, "berry_red")):
        shapes.blob(p, colour, (x, y, bed + 0.010), (0.011, 0.009, 0.006), n=6, rings=1)
    stones(p, ((-0.150, -0.066, 0.013, ROCK),), bed)
    way = (b - a).normalized()
    across = UP.cross(way).normalized()
    top = lambda t, lift: a.lerp(b, t) + UP * (0.0140 + lift)  # noqa: E731  on the branch
    spine = smooth([top(0.52, 0.0070), top(0.60, 0.0095), top(0.69, 0.0115), top(0.77, 0.0140), top(0.82, 0.0185)], 3)
    with p.part(BODY, pivot=tuple(top(0.68, 0)), kind="slide", axis="z", limit=0.003):
        tall = along([0.0085, 0.0118, 0.0130, 0.0115, 0.0095], len(spine))
        hide(p, spine, along([0.0078, 0.0112, 0.0122, 0.0105, 0.0085], len(spine)), tall, iguana_coat)
        iguana_spikes(p, [q + UP * (t - 0.001) for q, t in zip(spine, tall)], along([0.0050, 0.0070, 0.0085, 0.0100], len(spine)))
        for t, ahead in ((0.765, 1), (0.560, -1)):
            for side in (-1, 1):
                hip = top(t, 0.010) + across * side * 0.008
                knee = hip + across * side * 0.014 + way * ahead * 0.002 + UP * 0.003
                foot = top(t, -0.0065) + across * side * 0.0125 + way * 0.014 * ahead
                lib.sweep(p, IGUANA, [hip, knee, foot], [0.0056, 0.0042, 0.0028], n=5)
                claws(p, STRIPE, foot, way, across, 0.011)
    tail = smooth([top(0.54, 0.0070), top(0.42, 0.0045), top(0.28, 0.0025), top(0.14, 0.0012), top(0.01, 0.0005)], 3)
    with p.part(TAIL, pivot=tuple(top(0.54, 0.0070)), kind="hinge", axis="z", limit=2, on=BODY):
        hide(p, tail, along([0.0075, 0.0054, 0.0038, 0.0025, 0.0010], len(tail)), along([0.0082, 0.0058, 0.0040, 0.0027, 0.0010], len(tail)),
             lambda band, side: STRIPE if band % 3 == 1 else IGUANA, n=6)
    neck = top(0.815, 0.0180)
    with p.part(HEAD, pivot=tuple(neck), kind="hinge", axis="z", limit=20, on=BODY):
        iguana_head(p, neck, way, across)
    return p


def python_coat(band, side):
    """Dark brown with tan patches on its sides, with a dark spot on the outer ones, and a pale belly."""
    if side in (3, 4):
        return "cream"
    step = band % 5
    if side in (0, 7) or step in (0, 4):
        return "dark_brown"
    return ("tan", "dark_brown") if step == 2 and side == 2 else "tan"


def python_face(_band, side):
    """Dark on top, a tan stripe along each jaw, pale below."""
    if side in (3, 4):
        return "cream"
    return "tan" if side in (2, 5) else "dark_brown"


@piece("PythonTank")
def python_tank():
    """A ball python, dark brown with tan patches, rolled up beside half a log, its head resting on its coils."""
    p = Prop("GD_PythonTank_01")
    tank(p, SIZE, "crust", 0.040, ("siding_yellow", base.hills(SIZE, (("straw", 0.150, 2.0, 0.5), ("mould", 0.105, 1.5, 2), ("leaf_dark", 0.070, 2.5, 1)))), mesh=True)
    bed = 0.040
    arch = [(cos(pi * k / 8), sin(pi * k / 8)) for k in range(9)]
    outer = [(-0.128 + 0.056 * u, bed - 0.004 + 0.064 * v) for u, v in arch]
    inner = [(-0.128 + 0.046 * u, bed - 0.004 + 0.053 * v) for u, v in reversed(arch)]
    lib.prism(p, "log", outer + inner, 0.000, 0.088, plane="y")
    lib.prism(p, "shadow", [(-0.128 + 0.047 * u, bed - 0.004 + 0.054 * v) for u, v in arch], 0.066, 0.086, plane="y")
    bowl(p, -0.140, -0.058, bed, 0.032, ROCK)
    weed(p, 0.176, 0.076, bed, 0.140, 6, "corn_green", 0.020)
    weed(p, -0.050, 0.080, bed, 0.100, 7, lean=0.030)
    stones(p, ((0.176, -0.076, 0.013, ROCK), (-0.060, -0.080, 0.009, "concrete")), bed)
    r, low, centre = 0.0130, bed + 0.0115, Vector((0.064, -0.004, 0))
    points = []
    for k in range(20):                                                                                   # one flat roll from the tail on the outside to the neck in the middle
        a, far = radians(200 + 32 * k), 0.0740 - 0.0027 * k
        points.append(centre + Vector((far * cos(a), far * 0.98 * sin(a), low)))
    points += [centre + Vector((0.016, 0.006, low + 0.006)), centre + Vector((0.010, -0.010, low + 0.0165)), centre + Vector((-0.008, -0.017, low + 0.0205)), centre + Vector((-0.024, -0.018, low + 0.0200))]
    spine = smooth(points, 2)
    count = len(spine)
    girth = [0.0016, 0.0060, 0.0095, 0.0120, r, r, r, r, r, 0.0125, 0.0115, 0.0095, 0.0078]
    hide(p, spine, along(girth, count), along(girth, count), python_coat)
    neck = Vector(spine[-1])
    with p.part(HEAD, pivot=tuple(neck), kind="hinge", axis="z", limit=15):
        way = Vector((-1, 0, 0))
        across = UP.cross(way)
        path = [neck + way * s + UP * u for s, u in ((-0.005, -0.0005), (0.004, 0.0), (0.014, 0.0005), (0.025, 0.0), (0.033, -0.0010))]
        hide(p, path, [0.0075, 0.0095, 0.0125, 0.0092, 0.0045], [0.0072, 0.0074, 0.0080, 0.0064, 0.0036], python_face)
        for side in (-1, 1):
            shapes.blob(p, BLACK, tuple(neck + way * 0.0225 + across * side * 0.0088 + UP * 0.0030), (0.0019, 0.0019, 0.0019), n=6, rings=1)
        tip = neck + way * 0.0320 - UP * 0.0016
        with p.part("Tongue", pivot=tuple(tip), kind="slide", axis="x", limit=0.010, on=HEAD):
            lib.sweep(p, "book_red", [tip, tip + way * 0.010], 0.0005, n=3)
            for side in (-1, 1):
                lib.sweep(p, "book_red", [tip + way * 0.0095, tip + way * 0.0145 + across * side * 0.0024], [0.0005, 0.0002], n=3)
    return p


@piece("TortoiseTank")
def tortoise_tank():
    """A small Hermann's tortoise, yellow and black, at its salad on dry soil, under a lamp."""
    p = Prop("GD_TortoiseTank_01")
    tank(p, SIZE, "teddy", 0.040, ("siding_blue", base.hills(SIZE, (("siding_yellow", 0.140, 1.5, 1), ("straw", 0.105, 2.0, 0), ("mould", 0.070, 2.5, 2)))))
    base.lamp(p, -0.030)
    for x in (-0.052, -0.008):                                                           # two rails across the open top carry the lamp
        lib.block(p, "metal_dark", (x - 0.004, -DEEP / 2 + 0.006, TALL - 0.008), (x + 0.004, DEEP / 2 - 0.006, TALL - 0.003))
    bed = 0.040
    for lo, hi in (((-0.184, 0.012, bed - 0.003), (-0.172, 0.086, 0.092)), ((-0.096, 0.012, bed - 0.003), (-0.084, 0.086, 0.092)), ((-0.174, 0.072, bed - 0.003), (-0.094, 0.084, 0.092))):
        lib.block(p, "wood_light", lo, hi, cut=0.003)                                                               # a small wooden house
    lib.block(p, "shadow", (-0.173, 0.056, bed - 0.002), (-0.095, 0.073, 0.091))
    lib.prism(p, "roof_red", [(-0.194, 0.090), (-0.074, 0.090), (-0.078, 0.099), (-0.190, 0.099)], 0.002, 0.090, plane="y")
    weed(p, 0.160, 0.072, bed, 0.085, 8, "corn_leaf", 0.034)
    weed(p, 0.060, 0.082, bed, 0.060, 7, "grass", 0.030)
    weed(p, -0.040, 0.080, bed, 0.075, 7, "corn_green", 0.030)
    lib.prism(p, "stucco", [(0.104, -0.078), (0.164, -0.084), (0.186, -0.050), (0.164, -0.018), (0.112, -0.024)], bed - 0.003, bed + 0.006, bevel=0.003)
    for x, y, turn, colour in ((0.130, -0.040, 0.3, "corn_leaf"), (0.136, -0.062, -0.5, "lettuce_heart"), (0.152, -0.050, 1.1, LEAF), (0.120, -0.052, 2.4, "corn_leaf")):
        way = Vector((cos(turn), sin(turn), 0))
        leaf(p, colour, Vector((x, y, bed + 0.010)) - way * 0.014, Vector((x, y, bed + 0.013)) + way * 0.016, 0.010, 0.005)
    for x, y in ((0.160, -0.034), (0.146, -0.072)):                                                                         # dandelions
        lib.lathe(p, "banana_yellow", [(bed + 0.008, 0.005), (bed + 0.014, 0.0085), (bed + 0.017, 0.006)], centre=(x, y), n=9)
    stones(p, ((-0.168, -0.064, 0.014, ROCK), (-0.140, -0.076, 0.009, "crust"), (0.176, 0.016, 0.012, "stucco")), bed)
    x, y, z = 0.016, -0.026, bed + 0.019
    shell, plate, skin = "hair_black", "cheese_rind", "mould"
    with p.part(BODY, pivot=(x, y, bed), kind="slide", axis="x", limit=0.02):
        tile = lambda k: shell if k % 3 == 1 else plate  # noqa: E731
        rim = base.dome(p, (x, y, z), (0.060, 0.046), 0.046, ((0.0, 1.0, lambda k: shell if k % 2 else plate), (0.17, 0.985, lambda k: shell), (0.21, 0.97, tile), (0.58, 0.80, lambda k: shell),
                                                              (0.63, 0.77, lambda k: shell if k % 3 == 1 else plate), (0.90, 0.44, lambda k: shell), (0.93, 0.38, lambda k: plate)), n=12)
        base.belly(p, rim, z - 0.011, "straw", shell)
        for side in (1, -1):
            for sx, ahead in ((0.036, 1), (-0.038, -1)):
                hide(p, [(x + sx, y + side * 0.027, z - 0.002), (x + sx + ahead * 0.008, y + side * 0.040, z - 0.008), (x + sx + ahead * 0.012, y + side * 0.042, bed + 0.0005)],
                     [0.0095, 0.0095, 0.0085], [0.009, 0.0085, 0.008], base.mirrored(lambda band, k: "straw" if k in (0, 3) and band == 1 else skin, side))
        lib.sweep(p, skin, [(x - 0.054, y, z - 0.003), (x - 0.067, y, z - 0.010)], [0.0045, 0.0010], n=5)
    with p.part(HEAD, pivot=(x + 0.044, y, z + 0.003), kind="hinge", axis="z", limit=25, on=BODY):
        base.turtle_head(p, (x + 0.044, y, z + 0.001), (x + 0.088, y, z + 0.010), 0.0135, lambda band, side: "straw" if side in (3, 4) else skin, BLACK)
    return p


CRAB, CLAW = "basket_orange", "alien_violet"


WHORLS = ((-0.95, 0.30), (-0.62, 0.78), (-0.10, 1.00), (0.34, 0.90), (0.52, 0.70), (0.72, 0.72), (0.96, 0.58), (1.08, 0.44), (1.24, 0.45), (1.42, 0.33), (1.52, 0.23),
          (1.64, 0.22), (1.86, 0.02))                        # (along the axis, half width) in shares of the widest whorl; a groove where two whorls meet


def whorls(p, at, r, colours, aim, rise=0.55, n=10):
    """A sea snail's shell: a wide whorl and a spire of smaller ones with a groove between them. `aim`: the bearing its tip points to, in degrees."""
    at, a = Vector(at), radians(aim)
    axis = Vector((cos(a), sin(a), rise)).normalized()
    for k, ((t0, r0), (t1, r1)) in enumerate(zip(WHORLS, WHORLS[1:])):
        lib.sweep(p, colours[k % 2], [at + axis * t0 * r, at + axis * t1 * r], [r0 * r, r1 * r], n=n)


def crab_legs(p, x, y, bed):
    """Two pairs of walking legs, each bent at the knee, with dark tips."""
    for side in (-1, 1):
        for bearing, reach in ((60, 0.036), (90, 0.038)):
            a = radians(bearing * side)
            d = Vector((cos(a), sin(a), 0))
            root = Vector((x, y, bed + 0.010)) + d * 0.006
            knee, heel, tip = root + d * reach * 0.45 + UP * 0.012, root + d * reach * 0.80 + UP * 0.002, Vector((root.x, root.y, bed + 0.0006)) + d * reach
            lib.sweep(p, CRAB, [root, knee], [0.0034, 0.0032], n=5)
            lib.sweep(p, CRAB, [knee, heel], [0.0032, 0.0024], n=5)
            lib.sweep(p, "rust_dark", [heel, tip], [0.0024, 0.0006], n=5)


@piece("HermitCrabTank")
def hermit_crab_tank():
    """A hermit crab in a striped shell on beach sand, with a purple claw, and two empty shells to move into."""
    p = Prop("GD_HermitCrabTank_01")
    tank(p, SIZE, "dough", 0.048, ("water_blue", base.hills(SIZE, (("siding_blue", 0.150, 1.0, 1), ("trailer_teal", 0.110, 0.5, 0), ("hay", 0.072, 1.5, 2)))), mesh=True)
    bed = 0.048
    lib.sweep(p, "wood_grey", [(-0.180, 0.060, bed + 0.004), (-0.110, 0.050, bed + 0.036), (-0.040, 0.060, bed + 0.060), (0.020, 0.070, bed + 0.104)], [0.016, 0.014, 0.011, 0.006], n=7)   # driftwood
    lib.sweep(p, "wood_grey", [(-0.100, 0.050, bed + 0.040), (-0.120, 0.064, bed + 0.084), (-0.100, 0.072, bed + 0.118)], [0.009, 0.006, 0.003], n=6)
    lib.sweep(p, "wood_grey", [(-0.040, 0.060, bed + 0.058), (-0.030, 0.070, bed - 0.004)], [0.007, 0.008], n=6)
    bowl(p, 0.150, 0.046, bed, 0.036, "stucco")
    shapes.blob(p, "straw", (0.158, 0.050, bed + 0.011), (0.014, 0.011, 0.009), n=7, rings=2)                                     # a sponge in the water
    for k in range(5):
        a = radians(20 + 72 * k)
        leaf(p, "corn_green" if k % 2 else LEAF, (0.070, 0.074, bed + 0.050 + 0.012 * (k % 2)), (0.070 + 0.050 * cos(a), 0.074 + 0.016 * sin(a), bed + 0.086 - 0.018 * (k % 3)), 0.0075)
    lib.sweep(p, "crust", [(0.066, 0.076, bed - 0.004), (0.070, 0.074, bed + 0.062)], [0.0060, 0.0040], n=6)                      # a small palm
    stones(p, ((0.090, -0.074, 0.010, ROCK), (-0.060, -0.078, 0.008, "concrete"), (0.178, -0.020, 0.011, "stucco")), bed)
    whorls(p, (-0.142, -0.046, bed + 0.013), 0.018, ("fabric_pink", "enamel_white"), 150, 0.15, 7)
    whorls(p, (0.140, -0.056, bed + 0.011), 0.015, ("tile_green", "enamel_cream"), 20, 0.15, 7)
    x, y = 0.014, -0.020
    with p.part(BODY, pivot=(x, y, bed), kind="slide", axis="x", limit=0.03):
        whorls(p, (x - 0.004, y, bed + 0.027), 0.029, ("rust", "horn_cream"), 172)
        shapes.blob(p, CRAB, (x + 0.016, y, bed + 0.014), (0.016, 0.0115, 0.0095), n=8, rings=2)                                     # what looks out of the shell
        crab_legs(p, x + 0.018, y, bed)
        for side in (-1, 1):
            eye = Vector((x + 0.036, y + side * 0.0052, bed + 0.0305))
            lib.sweep(p, CRAB, [(x + 0.024, y + side * 0.0040, bed + 0.018), eye], [0.0017, 0.0015], n=5)
            shapes.blob(p, BLACK, tuple(eye), (0.0024, 0.0024, 0.0028), n=6, rings=1)
            lib.sweep(p, "leather_brown", [(x + 0.026, y + side * 0.0018, bed + 0.018), (x + 0.040, y + side * 0.0100, bed + 0.040), (x + 0.060, y + side * 0.0180, bed + 0.042)], [0.0009, 0.0007, 0.0003], n=3)
    with p.part("Claws", pivot=(x + 0.026, y, bed + 0.010), kind="hinge", axis="y", limit=-20, on=BODY):
        for side, big, colour in ((1, 1.0, CLAW), (-1, 0.66, CRAB)):                                                                  # the left claw is the big purple one
            root = Vector((x + 0.024, y + side * 0.0060, bed + 0.011))
            wrist = root + Vector((0.012, side * 0.0045, 0.001))
            lib.sweep(p, CRAB, [root, wrist], [0.0036, 0.0042 * big + 0.0008], n=6)
            palm = wrist + Vector((0.0070 * big, -side * 0.0010, 0.0004))
            shapes.blob(p, colour, tuple(palm), (0.0098 * big, 0.0068 * big, 0.0078 * big), n=8, rings=2)
            for lift in (1, -1):
                finger = palm + Vector((0.0070 * big, -side * 0.001, lift * 0.0035 * big))
                lib.sweep(p, colour, [finger, finger + Vector((0.0068 * big, -side * 0.0020, lift * 0.0004)), finger + Vector((0.0110 * big, -side * 0.0036, -lift * 0.0022 * big))],
                          [0.0038 * big, 0.0026 * big, 0.0006], n=5)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Decor")
