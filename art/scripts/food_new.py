"""Models added with the food redraw: donut shapes, cereal, cut fruit, peppers, croissants and fries."""
import math
from random import Random

from food_kit import (SAUCE_CHEESE, KETCHUP, BEAN, CHILI, TOPPING, BARK, BERRY, BLUE_MOULD, CHEESE, CREAM, CRUST, DARK, DOUGH, GREEN, LABEL_WHITE, ORANGE, PAPER,
                      PINK, RED, TAU, V, WHITE_MOULD, YELLOW)
from food_produce import melon_slice

ICING = "dark_brown"
BOWL = "cloth_red"
LEMON = "lemon"
FRY = "corn_cob"


# ===== Donut shapes ============================================================================================
def _filled(f):
    f.lathe(lambda i, _k: DOUGH if i == 2 else CRUST,
            [(0, 0.026), (0.006, 0.040), (0.018, 0.047), (0.024, 0.047), (0.037, 0.039), (0.045, 0.024), (0.048, 0.008)], n=14)
    f.lathe(LABEL_WHITE, [(0.0455, 0.022), (0.0487, 0.007)], n=9, wave=lambda _i, k: 1.0 + 0.15 * (k % 2), bottom=False)
    f.ico(BERRY, (0.004, -0.046, 0.022), 0.011, scale=(1.1, 0.8, 0.9))
    f.ico(BERRY, (0.009, -0.049, 0.012), 0.006)


def donut_filled(f):
    """Reads by: a puffed sugared round with a pale waist and red jam squeezing from the side."""
    f.condition(_filled, sag=0.18, mould=4, spore=WHITE_MOULD, seed=401)


def _pill(x, hw, z0, z1, n=12):
    out = []
    for k in range(n):
        a = TAU * k / n
        c, s = math.cos(a), math.sin(a)
        out.append(V((x, math.copysign(hw * abs(c) ** 0.7, c), (z0 + z1) / 2 + math.copysign((z1 - z0) / 2 * abs(s) ** 0.7, s))))
    return out


def _long_john(f):
    shape = [(-0.075, 0.010, 0.010, 0.026), (-0.068, 0.022, 0.003, 0.032), (-0.045, 0.027, 0.000, 0.036), (0.045, 0.027, 0.000, 0.036),
             (0.068, 0.022, 0.003, 0.032), (0.075, 0.010, 0.010, 0.026)]
    f.loft(lambda _i, k: DOUGH if k in (0, 5) else CRUST, [_pill(*s) for s in shape])
    top = [(-0.068, 0.010, 0.029, 0.037), (-0.052, 0.021, 0.029, 0.042), (0.052, 0.021, 0.029, 0.042), (0.068, 0.010, 0.029, 0.037)]
    f.loft(ICING, [_pill(*s) for s in top])
    for x, side in ((-0.040, -1), (0.012, -1), (0.046, 1), (-0.014, 1)):
        f.tube(ICING, [(x, side * 0.016, 0.040), (x, side * 0.0272, 0.031), (x, side * 0.0276, 0.022)], [0.006, 0.0042, 0.0022], n=5)


def long_john(f):
    """Reads by: a long rounded bar with a slab of chocolate icing."""
    f.condition(_long_john, sag=0.1, mould=4, seed=411)


def _twist(f):
    for phase in (0, math.pi):
        path, radii = [], []
        for i in range(17):
            x = -0.070 + 0.00875 * i
            a = i * 0.775 + phase
            path.append((x, 0.0095 * math.cos(a), 0.022 + 0.0085 * math.sin(a)))
            radii.append(0.0125 if 0 < i < 16 else 0.006)
        f.tube(CRUST if phase else DOUGH, path, radii, n=6)
    for i in range(14):
        x = -0.060 + 0.0092 * i
        f.disc(LABEL_WHITE, (x, 0.008 * math.sin(i * 2.1), 0.0405), (0, 0, 1), 0.0026, n=4, lift=0.0016)


def twist(f):
    """Reads by: two ropes of dough wound round each other, dusted with sugar."""
    f.condition(_twist, sag=0.1, mould=4, spore=BLUE_MOULD, seed=421)


def _ridged_torus(f, colour, profile, n=30, depth=0.07):
    rings = []
    for r, z, ridge in profile:
        ring = []
        for k in range(n):
            s = r * (1.0 - ridge * depth * (k % 2))
            a = TAU * k / n + z * 14
            ring.append(V((s * math.cos(a), s * math.sin(a), z - ridge * 0.0028 * (k % 2))))
        rings.append(ring)
    f.loft(colour, rings, bottom=False, top=False)


def _cruller(f):
    _ridged_torus(f, CRUST, [(0.018, 0.010, 0), (0.028, 0.000, 0), (0.043, 0.006, 1), (0.048, 0.018, 1)])
    _ridged_torus(f, DOUGH, [(0.048, 0.018, 1), (0.041, 0.032, 1), (0.030, 0.037, 1), (0.019, 0.030, 1), (0.014, 0.019, 0), (0.018, 0.010, 0)])


def cruller(f):
    """Reads by: a ring of deep twisted ridges with golden crests."""
    f.condition(_cruller, sag=0.14, mould=4, seed=431)


HOLE_SPOTS = ((-0.026, -0.008, 0.019, CRUST), (0.010, -0.022, 0.019, ICING), (0.034, 0.008, 0.019, PINK), (0.000, 0.022, 0.019, DOUGH),
              (-0.034, 0.028, 0.019, ICING), (0.006, 0.002, 0.048, LABEL_WHITE), (-0.022, 0.012, 0.045, PINK))


def _holes(f):
    for x, y, z, colour in HOLE_SPOTS:
        f.ball(colour, (x, y, z), 0.019, n=9, rings=4)


def donut_holes(f):
    """Reads by: a little heap of round donut holes in different glazes."""
    f.condition(_holes, sag=0.08, mould=4, spore=WHITE_MOULD, seed=441)


def _mini(f, at, icing, turn):
    with f.moved(at=at, turn=turn, scale=0.56):
        f.lathe(CRUST, [(0.000, 0.030), (0.020, 0.045)], n=6, bottom=False, top=False)
        f.lathe(icing, [(0.020, 0.045), (0.040, 0.031), (0.030, 0.015)], n=6, bottom=False, top=False)
        f.lathe(DARK, [(0.000, 0.016), (0.030, 0.015)], n=6, bottom=False, top=False)


def donut_box(f):
    """Reads by: an open pink box holding a dozen donuts in mixed icing."""
    f.box(PINK, (0, 0, 0.002), (0.236, 0.172, 0.004))
    for y in (-0.086, 0.086):
        f.box(PINK, (0, y, 0.016), (0.240, 0.004, 0.032))
    for x in (-0.118, 0.118):
        f.box(PINK, (x, 0, 0.016), (0.004, 0.168, 0.032))
    with f.moved(at=(0, 0.088, 0.032), tilt=0, roll=-18):
        f.box(PINK, (0, 0.004, 0.084), (0.240, 0.004, 0.168))
        f.box(PAPER, (0, 0.0012, 0.084), (0.150, 0.0016, 0.070))
    icings = (PINK, ICING, LABEL_WHITE, YELLOW)
    for i in range(12):
        col, row = i % 4, i // 4
        _mini(f, ((col - 1.5) * 0.056, (row - 1) * 0.054, 0.004), icings[(i + row) % 4], i * 23)


# ===== Cereal ==================================================================================================
def _oh(f, at, tilt, turn, r=0.0085):
    """One ring of cereal."""
    with f.moved(at=at, turn=turn, tilt=tilt):
        rings = []
        for reach, z in ((1.0, 0.0), (1.0, 0.62), (0.40, 0.62), (0.40, 0.0)):
            rings.append([V((r * reach * math.cos(TAU * k / 5), r * reach * math.sin(TAU * k / 5), r * (z - 0.31))) for k in range(5)])
        f.loft(CRUST, rings, bottom=False, top=False)


def cereal_bowl(f):
    """Reads by: a bowl of milk full of little rings, a spoon standing in it."""
    f.lathe(BOWL, [(0, 0.040), (0.006, 0.046), (0.030, 0.072), (0.058, 0.085), (0.062, 0.082), (0.056, 0.078)], n=18, top=False)
    f.lathe(LABEL_WHITE, [(0.046, 0.070), (0.050, 0.0745)], n=18, bottom=False)
    rng = Random(12)
    spots = [(0.0, 0.0)] + [(0.028 * math.cos(TAU * k / 6), 0.028 * math.sin(TAU * k / 6)) for k in range(6)]
    spots += [(0.055 * math.cos(TAU * k / 11 + 0.3), 0.055 * math.sin(TAU * k / 11 + 0.3)) for k in range(11)]
    for x, y in spots:
        _oh(f, (x, y, 0.0525), rng.uniform(-18, 18), rng.uniform(0, 60), r=0.0115)
    f.tube("metal_galv", [(0.030, 0.004, 0.044), (0.072, 0.008, 0.066), (0.118, 0.012, 0.092)], [0.004, 0.0035, 0.0055], n=6)


def cereal_pieces(f):
    """Reads by: a scatter of little golden rings, some stacked."""
    rng = Random(13)
    for k in range(9):
        a, r = TAU * k / 9, 0.030 + 0.012 * (k % 3)
        _oh(f, (r * math.cos(a), r * math.sin(a), 0.0032), rng.uniform(-6, 6), rng.uniform(0, 60), r=0.0105)
    for at, tilt in (((0.000, 0.004, 0.0032), 0), ((0.004, 0.000, 0.010), 12), ((-0.012, -0.012, 0.005), 50)):
        _oh(f, at, tilt, rng.uniform(0, 60), r=0.0105)


def cereal_bag(f):
    """Reads by: an open liner bag standing with rings heaped at the mouth and spilled beside it."""
    stations = [(0.0, 0.055, 0.030), (0.015, 0.064, 0.040), (0.090, 0.062, 0.038), (0.150, 0.055, 0.028), (0.175, 0.064, 0.034)]
    rings = []
    for z, hx, hy in stations:
        rings.append([V((x, y, z)) for x, y in ((-hx, -hy), (0, -hy * 1.15), (hx, -hy), (hx * 1.05, 0), (hx, hy), (0, hy * 1.15), (-hx, hy),
                                                (-hx * 1.05, 0))])
    f.loft(PAPER, rings, top=False)
    f.lathe(PAPER, [(0.148, 0.95), (0.150, 0.93)], n=8, sx=0.055, sy=0.028, bottom=False)
    f.box(BOWL, (0, -0.0425, 0.070), (0.084, 0.006, 0.060))
    _oh(f, (0.000, -0.048, 0.070), 0, 0, r=0.001)
    rng = Random(14)
    for i in range(12):
        x, y = -0.040 + 0.016 * (i % 6), rng.uniform(-0.018, 0.018)
        _oh(f, (x, y, 0.158 + 0.008 * (i // 6)), rng.uniform(-40, 40), rng.uniform(0, 60), r=0.0100)
    for x, y in ((0.066, -0.040), (0.084, -0.028), (0.052, -0.054), (0.090, -0.052)):
        _oh(f, (x, y, 0.0032), 0, x * 900, r=0.0100)


# ===== Cut fruit ===============================================================================================
def _half(f, at, r, deep, skin, pith, flesh, n=14, roll=0.0, turn=0.0):
    """Half a round fruit with its cut face up (rolled towards the front): skin, a pith ring and the flesh."""
    with f.moved(at=at, turn=turn, roll=roll):
        profile = [(-deep, r * 0.28), (-deep * 0.82, r * 0.64), (-deep * 0.45, r * 0.92), (0, r)]
        f.lathe(skin, profile, n=n, top=False)
        for inner, outer, colour in ((0.88, 1.0, pith), (0.0, 0.88, flesh)):
            for k in range(n):
                a, b = TAU * k / n, TAU * (k + 1) / n
                quad = [V((r * s * math.cos(t), r * s * math.sin(t), 0)) for s, t in ((outer, a), (outer, b), (inner, b), (inner, a))]
                f.face(colour, quad if inner else quad[:3])


def _spokes(f, at, r, colour, count, roll, turn):
    with f.moved(at=at, turn=turn, roll=roll):
        for k in range(count):
            a = TAU * k / count
            tip = V((r * math.cos(a), r * math.sin(a), 0.0006))
            side = V((-math.sin(a), math.cos(a), 0)) * r * 0.035
            f.face(colour, [V((0, 0, 0.0006)), tip - side, tip + side])


def _half_moon(f, at, r, skin, pith, flesh, turn, thick=0.012):
    """A slice cut across, standing on its curved rind: skin, pith and flesh on both faces."""
    steps = [math.pi * (1 + k / 8) for k in range(9)]
    with f.moved(at=at, turn=turn):
        shells = []
        for share in (1.0, 0.90, 0.78):
            shells.append([(r * share * math.cos(a), r + r * share * math.sin(a)) for a in steps])
        for y, flip in ((-thick / 2, False), (thick / 2, True)):
            _moon_face(f, shells, r, y, flip, (skin, pith, flesh))
        outer = shells[0]
        for k in range(8):
            f.face(skin, [V((outer[k][0], -thick / 2, outer[k][1])), V((outer[k][0], thick / 2, outer[k][1])),
                          V((outer[k + 1][0], thick / 2, outer[k + 1][1])), V((outer[k + 1][0], -thick / 2, outer[k + 1][1]))])
        f.face(flesh, [V((-r, -thick / 2, r)), V((r, -thick / 2, r)), V((r, thick / 2, r)), V((-r, thick / 2, r))])
        for x in (-0.45, 0.0, 0.45):
            y = -thick / 2 - 0.0005
            f.face(pith, [V((0, y, r)), V((r * (x - 0.05), y, r * 0.38)), V((r * (x + 0.05), y, r * 0.38))])


def _moon_face(f, shells, r, y, flip, colours):
    def at(i, k):
        return V((shells[i][k][0], y, shells[i][k][1]))

    for k in range(8):
        for i in (0, 1):
            quad = [at(i, k), at(i, k + 1), at(i + 1, k + 1), at(i + 1, k)]
            f.face(colours[i], quad[::-1] if flip else quad)
        tri = [at(2, k), at(2, k + 1), V((0, y, r))]
        f.face(colours[2], tri[::-1] if flip else tri)


def _apple_cut(f):
    _half(f, (-0.030, 0, 0.030), 0.040, 0.030, RED, RED, CREAM, roll=24)
    with f.moved(at=(-0.030, 0, 0.030), roll=24):
        f.disc(DOUGH, (0, 0, 0), (0, 0, 1), 0.015, n=8, lift=0.0008)
        for x in (-0.006, 0.006):
            f.disc(BARK, (x, 0, 0), (0, 0, 1), 0.0042, n=5, lift=0.0016)
        f.tube(BARK, [(0, 0.030, 0.001), (0.001, 0.042, 0.006), (0.006, 0.047, 0.014)], [0.0018, 0.0018, 0.0022], n=4)
    _half_moon(f, (0.042, -0.012, 0.0), 0.030, RED, CREAM, CREAM, -32)


def apple_cut(f):
    """Reads by: a red half with its cream face, core and pips, and a wedge beside it."""
    f.condition(_apple_cut, sag=0.14, mould=4, bruise=3, spore=WHITE_MOULD, seed=451)


def _citrus(f, skin, flesh, r, deep):
    at = (-r * 0.7, 0.006, deep * 1.02)
    _half(f, at, r, deep, skin, PAPER, flesh, roll=26)
    _spokes(f, at, r * 0.86, PAPER, 9, 26, 0)
    _half_moon(f, (r * 0.95, -0.016, 0.0), r * 0.82, skin, PAPER, flesh, -32)


def orange_cut(f):
    """Reads by: an orange half showing its segments like a wheel, and a wedge."""
    f.condition(lambda q: _citrus(q, ORANGE, "basket_orange", 0.038, 0.032), sag=0.14, mould=4, spore=BLUE_MOULD, seed=461)


def lemon_cut(f):
    """Reads by: a bright lemon half with pale spokes, and a wedge."""
    f.condition(lambda q: _citrus(q, LEMON, "banana_yellow", 0.029, 0.030), sag=0.14, mould=4, spore=BLUE_MOULD, seed=471)


def _two_slices(f):
    melon_slice(f, V((-0.020, 0, 0.138)), -0.030, 0.004)
    with f.moved(at=(0.092, 0.040, 0.006), turn=24, roll=-90):
        melon_slice(f, V((0, 0, 0.138)), -0.030, 0.000, radius=0.132)


def watermelon_slice(f):
    """Reads by: a red triangle with black seeds standing on its green rind, another lying by it."""
    f.condition(_two_slices, sag=0.08, mould=4, spore=WHITE_MOULD, seed=481)


# ===== Peppers =================================================================================================
def _bell(f):
    profile = [(0.012, 0.012), (0.000, 0.026), (0.020, 0.041), (0.052, 0.045), (0.080, 0.042), (0.090, 0.028), (0.082, 0.008)]
    f.lathe(RED, profile, n=16, wave=lambda _i, k: (0.84, 0.98, 1.04, 0.98)[k % 4])
    f.lathe(GREEN, [(0.080, 0.016), (0.087, 0.012), (0.092, 0.006)], n=6, bottom=False)
    f.tube(GREEN, [(0, 0, 0.086), (0.003, 0, 0.104), (0.014, 0, 0.114)], [0.0065, 0.0052, 0.0058], n=6)


def bell_pepper(f):
    """Reads by: four fat lobes, a glossy box shape and a thick green stalk."""
    f.condition(_bell, sag=0.2, mould=4, spore=WHITE_MOULD, seed=491)


def _chili_one(f, at, turn, curl):
    with f.moved(at=at, turn=turn):
        path = [(-0.052, curl * 0.020, 0.0030), (-0.032, curl * 0.008, 0.0060), (-0.008, 0, 0.0095), (0.020, curl * 0.002, 0.0105),
                (0.040, curl * 0.006, 0.0105)]
        f.tube(RED, path, [0.0008, 0.0050, 0.0092, 0.0105, 0.0078], n=8)
        f.tube(GREEN, [(0.038, curl * 0.006, 0.0105), (0.048, curl * 0.008, 0.0112)], [0.0088, 0.0048], n=6)
        f.tube(GREEN, [(0.047, curl * 0.008, 0.0112), (0.060, curl * 0.010, 0.015), (0.068, curl * 0.004, 0.019)], [0.0030, 0.0022, 0.0024], n=5)


def _chilies(f):
    _chili_one(f, (-0.004, -0.022, 0), 14, 1)
    _chili_one(f, (0.006, 0.024, 0), -20, -1)


def chili_pepper(f):
    """Reads by: two slim curved red pods with green caps."""
    f.condition(_chilies, sag=0.18, mould=3, bruise=3, spore=WHITE_MOULD, seed=501)


# ===== Croissants ==============================================================================================
def _croissant_body(f):
    """A crescent of rolled layers: fat in the middle, horns curling forward."""
    n = 14
    for i, (turn, r, lift) in enumerate(((-84, 0.007, 0), (-60, 0.015, 0), (-34, 0.023, 0), (0, 0.031, 1), (34, 0.023, 0), (60, 0.015, 0),
                                         (84, 0.007, 0))):
        a = math.radians(turn)
        centre = V((0.060 * math.sin(a), 0.048 * math.cos(a) - 0.030, r * 0.92 + 0.002 * lift))
        along = V((math.cos(a), -0.8 * math.sin(a), 0)).normalized()
        across = V((-along.y, along.x, 0))
        rings = []
        for step, size in ((-1.0, 0.55), (-0.55, 0.96), (0.35, 1.0), (1.0, 0.62)):
            reach = max(r, 0.010) * 1.05
            rings.append([centre + along * step * reach + (across * math.cos(TAU * k / n) + V((0, 0, math.sin(TAU * k / n) * 0.92))) * r * size
                          for k in range(n)])
        f.loft(lambda band, _k, i=i: DOUGH if band == 2 and i < 6 else CRUST, rings)


def _croissant(f):
    _croissant_body(f)


def croissant(f):
    """Reads by: a crescent of puffed layers with curled horns."""
    f.condition(_croissant, sag=0.14, mould=4, spore=BLUE_MOULD, seed=511)


def _fold(f, colour, hx, hy, z0, z1):
    """One layer of the pastry: a rounded slab."""
    f.loft(colour, [_pill(-hx, hy * 0.90, z0, z1), _pill(-hx * 0.86, hy, z0, z1), _pill(hx * 0.86, hy, z0, z1), _pill(hx, hy * 0.90, z0, z1)])


def _choc(f):
    """Flat folded layers, crust and pale dough in turn, a domed top and two bars of chocolate out of each end."""
    for colour, hx, hy, z0, z1 in ((CRUST, 0.052, 0.040, 0.000, 0.013), (DOUGH, 0.050, 0.037, 0.011, 0.018),
                                   (CRUST, 0.053, 0.041, 0.016, 0.029), (DOUGH, 0.050, 0.037, 0.027, 0.034)):
        _fold(f, colour, hx, hy, z0, z1)
    f.loft(CRUST, [_pill(-0.050, 0.030, 0.032, 0.043), _pill(-0.034, 0.040, 0.031, 0.056), _pill(0.000, 0.034, 0.031, 0.050),
                   _pill(0.034, 0.040, 0.031, 0.056), _pill(0.050, 0.030, 0.032, 0.043)])
    for x in (-0.056, 0.056):
        for y in (-0.017, 0.017):
            f.box(ICING, (x, y, 0.022), (0.016, 0.017, 0.015))


def chocolate_croissant(f):
    """Reads by: a squared roll of flaky layers with two bars of dark chocolate out of each end."""
    f.condition(_choc, sag=0.14, mould=4, seed=521)


# ===== Fries ===================================================================================================
def _carton_ring(z, hx, hy, dip):
    """The carton's mouth is scooped: low at the front, high at the back."""
    pts = ((-hx, -hy, 0.3), (0, -hy * 1.06, 0.0), (hx, -hy, 0.3), (hx, 0, 0.75), (hx, hy, 1.0), (0, hy * 1.06, 1.1), (-hx, hy, 1.0),
           (-hx, 0, 0.75))
    return [V((x, y, z + dip * lift)) for x, y, lift in pts]


def _carton(f):
    rings = [_carton_ring(0, 0.030, 0.017, 0), _carton_ring(0.062, 0.043, 0.025, 0.030)]
    f.loft(RED, rings, top=False)
    f.loft(PAPER, [_carton_ring(0.014, 0.0322, 0.0195, 0.0), _carton_ring(0.026, 0.0348, 0.0210, 0.0)], bottom=False, top=False)


def _fry(f, x, y, z0, z1, lean_x, lean_y):
    f.tube(FRY, [(x, y, z0), (x + lean_x, y + lean_y, z1)], [0.0047, 0.0047], n=4)


def _fries(seed, count, low, high):
    def build(f):
        rng = Random(seed)
        for i in range(count):
            x = -0.028 + 0.056 * ((i * 7) % count) / count + rng.uniform(-0.003, 0.003)
            y = -0.012 + 0.012 * (i % 3) + rng.uniform(-0.002, 0.002)
            _fry(f, x, y, 0.030, rng.uniform(low, high), x * 0.42 + rng.uniform(-0.005, 0.005), y * 0.4)
    return build


TOP_FRIES = _fries(16, 9, 0.108, 0.132)


def _puddle(f, colour, z, rx, ry, thick):
    """One wavy-edged pool of sauce, domed, lying across whatever pokes up through it."""
    n = 14
    rings = []
    for level, reach in ((-0.45, 0.62), (0.0, 1.0), (0.55, 0.86), (1.0, 0.45)):
        ring = []
        for k in range(n):
            a = TAU * k / n
            wave = reach * (1.0 + 0.11 * math.sin(3 * a + 1) + 0.06 * math.sin(5 * a))
            ring.append(V((rx * wave * math.cos(a), ry * wave * math.sin(a), z + thick * level + 0.002 * math.sin(2 * a + level))))
        rings.append(ring)
    f.loft(colour, rings)


def _run(f, colour, x, side, drop):
    """A thick drip from the edge of the puddle down between the fries."""
    y = side * 0.0235
    path = [(x * 0.8, y * 0.55, 0.114), (x, y, 0.108), (x * 1.04, y * 1.12, 0.108 - drop * 0.6), (x * 1.04, y * 1.12, 0.108 - drop)]
    f.tube(colour, path, [0.0062, 0.0058, 0.0048, 0.0064], n=5)


def _sauce(f, colour):
    TOP_FRIES(f)
    _puddle(f, colour, 0.113, 0.041, 0.024, 0.012)
    for x, side, drop in ((-0.028, -1, 0.026), (-0.004, -1, 0.038), (0.022, -1, 0.022), (0.031, 1, 0.028), (-0.020, 1, 0.022)):
        _run(f, colour, x, side, drop)


def _fries_ketchup(f):
    _sauce(f, KETCHUP)


def _fries_cheese(f):
    _sauce(f, SAUCE_CHEESE)


def _fries_chili(f):
    _fries_cheese(f)
    _puddle(f, CHILI, 0.127, 0.027, 0.016, 0.012)
    for i, (x, y, z) in enumerate(((-0.014, -0.008, 0.1370), (0.002, 0.004, 0.1395), (0.015, -0.006, 0.1370), (-0.004, -0.011, 0.1345),
                                   (0.012, 0.008, 0.1360))):
        f.ico(BEAN, (x, y, z), 0.0046, scale=(1.5, 1, 0.8), turn=i * 1.4)


def fries(f):
    """Reads by: yellow sticks fanning out of a scooped red carton."""
    _carton(f)
    f.condition(_fries(15, 15, 0.090, 0.116), sag=0.0, mould=4, bruise=1, spore=WHITE_MOULD, seed=531)
    f.option(TOPPING, "Plain", TOP_FRIES, default=True)
    f.option(TOPPING, "Ketchup", _fries_ketchup)
    f.option(TOPPING, "Cheese sauce", _fries_cheese)
    f.option(TOPPING, "Chili cheese", _fries_chili)


