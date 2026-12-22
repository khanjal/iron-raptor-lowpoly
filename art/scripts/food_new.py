"""Models added with the food redraw: donut shapes, cereal, cut fruit, peppers, croissants and fries."""
import math
from random import Random

from food_kit import (BARK, BERRY, BLUE_MOULD, CREAM, CRUST, DARK, DOUGH, GREEN, LABEL_WHITE, ORANGE, PAPER,
                      PINK, RED, TAU, V, WHITE_MOULD, YELLOW)
from food_produce import melon_slice

ICING = "dark_brown"
SEAM = "fabric_brown"
BOWL = "cloth_red"
LEMON = "lemon"
FRY = "corn_cob"
SPOILT_FRY = ("tan", "fabric_brown", "tan", "mould", "fabric_mustard")


# ===== Donut shapes ============================================================================================
def _filled(f):
    f.lathe(lambda i, _k: DOUGH if i == 2 else CRUST,
            [(0, 0.026), (0.006, 0.040), (0.018, 0.047), (0.024, 0.047), (0.037, 0.039), (0.045, 0.024), (0.048, 0.008)], n=14)
    f.lathe(LABEL_WHITE, [(0.0455, 0.022), (0.0487, 0.007)], n=9, wave=lambda _i, k: 1.0 + 0.15 * (k % 2), bottom=False)
    f.disc(SEAM, (0.0, -0.047, 0.022), (0, -1, 0), 0.0102, n=10, lift=0.0006)          # the hole it was filled through
    f.ico(BERRY, (0.0, -0.0475, 0.0205), 0.0100, sub=2, scale=(1.0, 0.55, 0.85))
    f.ico(BERRY, (0.0012, -0.0478, 0.0135), 0.0062, sub=2, scale=(0.9, 0.6, 1.1))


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


def _long_john_skin(x, a, shape):
    """The point of the bar's surface at x, angle a round it (a = 90 degrees on top)."""
    for (x0, *one), (x1, *two) in zip(shape, shape[1:]):
        if x0 <= x <= x1:
            t = (x - x0) / (x1 - x0)
            hw, z0, z1 = (u + (w - u) * t for u, w in zip(one, two))
            c, s = math.cos(a), math.sin(a)
            return V((x, math.copysign(hw * abs(c) ** 0.7, c), (z0 + z1) / 2 + math.copysign((z1 - z0) / 2 * abs(s) ** 0.7, s)))
    return None


def _long_john(f):
    shape = [(-0.075, 0.010, 0.010, 0.026), (-0.068, 0.022, 0.003, 0.032), (-0.045, 0.027, 0.000, 0.036), (0.045, 0.027, 0.000, 0.036),
             (0.068, 0.022, 0.003, 0.032), (0.075, 0.010, 0.010, 0.026)]
    f.loft(lambda _i, k: DOUGH if k in (0, 5) else CRUST, [_pill(*s) for s in shape])
    across, rows = 8, []
    for i in range(17):                                       # the icing: a thin coat with a wavy edge, following the bar
        x = -0.069 + 0.138 * i / 16
        edge = math.radians(38 + 13 * math.sin(i * 1.9) + 5 * math.sin(i * 4.1) + (22 if i in (0, 16) else 0))
        row = []
        for k in range(across + 1):
            a = edge + (math.pi - 2 * edge) * k / across
            out = V((0, math.cos(a), math.sin(a)))
            rise = -0.0006 if i in (0, 16) or k in (0, across) else 0.0022
            row.append(_long_john_skin(x, a, shape) + out * rise)
        rows.append(row)
    for one, two in zip(rows, rows[1:]):
        for k in range(across):
            f.face(ICING, [one[k], two[k], two[k + 1], one[k + 1]][::-1])


def long_john(f):
    """Reads by: a long rounded bar with a coat of chocolate icing."""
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


def _ridged_torus(f, paint, profile, n=30, depth=0.07):
    rings = []
    for r, z, ridge in profile:
        ring = []
        for k in range(n):
            s = r * (1.0 - ridge * depth * (k % 2))
            a = TAU * k / n + z * 14
            ring.append(V((s * math.cos(a), s * math.sin(a), z - ridge * 0.0028 * (k % 2))))
        rings.append(ring)
    f.loft(paint, rings, bottom=False, top=False)


def _crest(_band, k):
    """Every other stripe round a cruller is a golden crest, top and bottom alike."""
    return CRUST if k % 2 == 0 else DOUGH


def _cruller(f):
    _ridged_torus(f, _crest, [(0.018, 0.010, 0), (0.028, 0.000, 0), (0.043, 0.006, 1), (0.048, 0.018, 1)])
    _ridged_torus(f, _crest, [(0.048, 0.018, 1), (0.041, 0.032, 1), (0.030, 0.037, 1), (0.019, 0.030, 1), (0.014, 0.019, 0), (0.018, 0.010, 0)])


def cruller(f):
    """Reads by: a ring of deep twisted ridges with golden crests."""
    f.condition(_cruller, sag=0.14, mould=4, seed=431)


HOLE_SPOTS = ((-0.026, -0.008, 0.019, CRUST), (0.010, -0.022, 0.019, ICING), (0.034, 0.008, 0.019, PINK), (0.000, 0.022, 0.019, DOUGH),
              (-0.034, 0.028, 0.019, ICING), (0.006, 0.002, 0.048, LABEL_WHITE), (-0.022, 0.012, 0.045, PINK))


def _holes(f):
    for x, y, z, colour in HOLE_SPOTS:
        f.ball(colour, (x, y, z), 0.019, n=9, rings=4)
    f.freckle("label_white", 16, 0.0026, 133, rise=(0.3, 1.0))


def donut_holes(f):
    """Reads by: a little heap of round donut holes in different glazes."""
    f.condition(_holes, sag=0.08, mould=4, spore=WHITE_MOULD, seed=441)


def _mini(f, at, icing, turn):
    with f.moved(at=at, turn=turn, scale=0.56):
        f.lathe(CRUST, [(0.000, 0.030), (0.020, 0.045)], n=6, bottom=False, top=False)
        f.lathe(icing, [(0.020, 0.045), (0.040, 0.031), (0.030, 0.015)], n=6, bottom=False, top=False)
        f.lathe(DARK, [(0.030, 0.015), (0.000, 0.016)], n=6, bottom=False, top=False)      # listed downward: it faces the hole


def donut_box(f):
    """Reads by: an open pink box holding a dozen donuts in mixed icing."""
    f.box(PINK, (0, 0, 0.002), (0.236, 0.172, 0.004))
    for y in (-0.086, 0.086):
        f.box(PINK, (0, y, 0.016), (0.240, 0.004, 0.032))
    for x in (-0.118, 0.118):
        f.box(PINK, (x, 0, 0.016), (0.004, 0.168, 0.032))
    with f.moved(at=(0, 0.0855, 0.0312), tilt=0, roll=-18):
        f.box(PINK, (0, 0.002, 0.084), (0.240, 0.004, 0.168))
        f.box(PAPER, (0, -0.0006, 0.084), (0.150, 0.0016, 0.070))
    icings = (RED, ICING, LABEL_WHITE, YELLOW)
    for i in range(12):
        col, row = i % 4, i // 4
        _mini(f, ((col - 1.5) * 0.056, (row - 1) * 0.054, 0.004), icings[(i + row) % 4], i * 23)


# ===== Cereal ==================================================================================================
def _oh(f, at, tilt, turn, r=0.0085):
    """One ring of cereal."""
    with f.moved(at=at, turn=turn, tilt=tilt):
        rings = []
        for reach, z in ((1.0, 0.0), (1.0, 0.62), (0.40, 0.62), (0.40, 0.0), (1.0, 0.0)):
            rings.append([V((r * reach * math.cos(TAU * k / 5), r * reach * math.sin(TAU * k / 5), r * (z - 0.31))) for k in range(5)])
        f.loft(CRUST, rings, bottom=False, top=False)


def cereal_bowl(f):
    """Reads by: a bowl of milk full of little rings, a spoon standing in it."""
    f.lathe(BOWL, [(0, 0.040), (0.006, 0.046), (0.030, 0.072), (0.058, 0.085), (0.062, 0.082), (0.056, 0.078),
                   (0.030, 0.068), (0.010, 0.046)], n=18)
    f.lathe(LABEL_WHITE, [(0.045, 0.0736), (0.050, 0.0756)], n=18, bottom=False)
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
        tilt, turn = rng.uniform(-6, 6), rng.uniform(0, 60)
        f.rest(lambda q, at=(r * math.cos(a), r * math.sin(a), 0), tilt=tilt, turn=turn: _oh(q, at, tilt, turn, r=0.0105))
    for (x, y), low, tilt in (((0.000, 0.004), 0.0, 0), ((0.004, 0.000), 0.0052, 12), ((-0.012, -0.012), 0.0, 50)):
        turn = rng.uniform(0, 60)
        f.rest(lambda q, x=x, y=y, tilt=tilt, turn=turn: _oh(q, (x, y, 0), tilt, turn, r=0.0105), floor=low)


def cereal_bag(f):
    """Reads by: an open liner bag standing with rings heaped at the mouth and spilled beside it."""
    stations = [(0.0, 0.055, 0.030), (0.015, 0.064, 0.040), (0.090, 0.062, 0.038), (0.150, 0.055, 0.028), (0.175, 0.064, 0.034)]
    rings = []
    for z, hx, hy in stations:
        rings.append([V((x, y, z)) for x, y in ((-hx, -hy), (0, -hy * 1.15), (hx, -hy), (hx * 1.05, 0), (hx, hy), (0, hy * 1.15), (-hx, hy),
                                                (-hx * 1.05, 0))])
    inner = [[V((p.x * 0.975, p.y * 0.96, max(p.z, 0.0015))) for p in ring] for ring in rings]
    f.loft(PAPER, rings + inner[::-1])
    f.decal(BOWL, [(-0.042, 0.040), (0.042, 0.040), (0.042, 0.100), (-0.042, 0.100)])
    for colour, r in ((CRUST, 0.018), (PAPER, 0.007)):
        f.decal(colour, [(r * math.cos(TAU * k / 8), 0.070 + r * math.sin(TAU * k / 8)) for k in range(8)])
    f.box(CRUST, (0, 0, 0.142), (0.110, 0.057, 0.012))       # the cereal filling it, which the top rings lie on
    rng = Random(14)
    for i in range(12):
        low, col = i // 6, i % 6
        x, y = -0.040 + 0.016 * col + 0.004 * low, rng.uniform(-0.003, 0.003) + (0.010 if col % 2 else -0.010) * (1 - low * 0.3)
        turn, tilt = rng.uniform(0, 60), rng.uniform(-7, 7)
        f.rest(lambda q, x=x, y=y, tilt=tilt, turn=turn: _oh(q, (x, y, 0), tilt, turn, r=0.0100), floor=0.1470 + 0.0048 * low)
    for x, y in ((0.066, -0.040), (0.084, -0.028), (0.052, -0.054), (0.090, -0.052)):
        f.rest(lambda q, x=x, y=y: _oh(q, (x, y, 0), 0, x * 900, r=0.0100))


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
            tip = V((r * math.cos(a), r * math.sin(a), 0.0004))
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


def _apple_half(f):
    _half(f, (-0.030, 0, 0.030), 0.040, 0.030, RED, RED, CREAM, roll=24)
    with f.moved(at=(-0.030, 0, 0.030), roll=24):
        f.disc(DOUGH, (0, 0, 0), (0, 0, 1), 0.015, n=8, lift=0.0008)
        for x in (-0.006, 0.006):
            f.disc(BARK, (x, 0, 0), (0, 0, 1), 0.0042, n=5, lift=0.0016)
        f.tube(BARK, [(0, 0.030, 0.001), (0.001, 0.042, 0.006), (0.006, 0.047, 0.014)], [0.0018, 0.0018, 0.0022], n=4)


def _apple_cut(f):
    f.rest(_apple_half)
    f.rest(lambda q: _half_moon(q, (0.042, -0.012, 0.0), 0.030, RED, CREAM, CREAM, -32))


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
    f.rest(lambda q: melon_slice(q, V((-0.020, 0, 0.150)), -0.030, 0.004))

    def lying(q):
        with q.moved(at=(0.092, 0.040, 0.006), turn=24, roll=-90):
            melon_slice(q, V((0, 0, 0.138)), -0.030, 0.000, radius=0.132)

    f.rest(lying)


def watermelon_slice(f):
    """Reads by: a red triangle with black seeds standing on its green rind, another lying by it."""
    f.condition(_two_slices, blotch=-2.0, sag=0.16, mould=4, spore=WHITE_MOULD, seed=487, planes=True)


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


# half the cross-section of the folded pastry, from the floor up: (share of the half width, share of the height, a groove between layers)
FOLD = ((0.90, 0.00, False), (1.00, 0.13, False), (0.99, 0.27, True), (0.89, 0.32, True), (1.00, 0.38, False), (0.99, 0.52, True),
        (0.89, 0.57, True), (0.99, 0.63, False), (0.93, 0.76, False), (0.76, 0.91, False), (0.42, 0.985, False))


def _fold_ring(x, hy, high):
    right = [V((x, hy * w, high * h)) for w, h, _ in FOLD]
    return right + [V((x, 0.0, high))] + [V((x, -p.y, p.z)) for p in right[::-1]]


def _cut_end(f, ring, side):
    """A cut end: the layers of dough seen edge on, pale, with a darker line at each fold."""
    count = len(FOLD)
    top, mirror = ring[count], ring[count + 1:][::-1]
    for i in range(count):
        upper = [ring[i + 1], mirror[i + 1]] if i + 1 < count else [top]
        strip = [ring[i], *upper, mirror[i]]                    # seen from outside at the far end: right, then left
        colour = CRUST if FOLD[i][2] and FOLD[min(i + 1, count - 1)][2] else DOUGH
        f.face(colour, strip[::-1] if side < 0 else strip)


def _choc(f):
    """A flat pillow of laminated dough: golden on top with fine darker cuts, three layers down each side, flared ends cut open on
    two sticks of chocolate."""
    half, high = 0.053, 0.037
    stations = [(-half, 0.0360, high), (-0.044, 0.0345, high * 1.04), (-0.022, 0.0320, high), (0.022, 0.0320, high),
                (0.044, 0.0345, high * 1.04), (half, 0.0360, high)]
    rings = [_fold_ring(*at) for at in stations]
    grooves = [a[2] and b[2] for a, b in zip(FOLD, FOLD[1:])]
    columns = len(rings[0])
    seam = columns - 1                                          # the column across the floor

    def paint(_band, k):
        if k == seam:
            return CRUST
        side = min(k, columns - 2 - k)
        return DOUGH if side < len(grooves) and grooves[side] else CRUST

    f.loft(paint, rings, bottom=False, top=False)
    _cut_end(f, rings[0], -1)
    _cut_end(f, rings[-1], 1)
    for x in (-0.024, 0.0, 0.024):                              # fine cuts across the glossy top
        f.paint(SEAM, [(x - 0.0007, -0.022), (x + 0.0007, -0.022), (x + 0.0025, 0.022), (x + 0.0011, 0.022)], "top")
    f.paint(SEAM, [(-0.046, -0.001), (0.046, -0.001), (0.046, 0.003), (-0.046, 0.003)], "bottom")
    for y in (-0.0125, 0.0125):
        f.box(ICING, (0, y, 0.0150), (2 * half + 0.0044, 0.0125, 0.0085))


def chocolate_croissant(f):
    """Reads by: a flat golden pillow of flaky pastry whose open ends show its layers and two sticks of chocolate."""
    f.condition(_choc, sag=0.14, mould=4, seed=521)


# ===== Fries ===================================================================================================
def _carton_ring(z, hx, hy, dip):
    """The carton's mouth is scooped: low at the front, high at the back."""
    pts = ((-hx, -hy, 0.3), (0, -hy * 1.06, 0.0), (hx, -hy, 0.3), (hx, 0, 0.75), (hx, hy, 1.0), (0, hy * 1.06, 1.1), (-hx, hy, 1.0),
           (-hx, 0, 0.75))
    return [V((x, y, z + dip * lift)) for x, y, lift in pts]


def _wall(z, inset=0.0):
    """The carton's cross-section at height z: it widens upwards, and only the mouth is scooped."""
    t = z / 0.062
    return _carton_ring(z, 0.030 + 0.013 * t - inset, 0.017 + 0.008 * t - inset, 0.030 if z >= 0.0615 else 0.0)


def _carton(f):
    rings = [_wall(z) for z in (0.0, 0.014, 0.026, 0.062)]
    inner = [_wall(0.0015, 0.0015), _wall(0.0615, 0.0015)]
    f.loft(lambda i, _k: PAPER if i == 1 else RED, rings + inner[::-1])            # the band is printed on the wall


def _fry(f, x, y, z0, z1, lean_x, lean_y):
    f.tube(FRY, [(x, y, z0), (x + lean_x, y + lean_y, z1)], [0.0047, 0.0047], n=4)


def _carton_fries(f):
    _sticks(f, 15, 15, 0.090, 0.116)
    _sticks(f, 16, 9, 0.108, 0.132)


def _sticks(f, seed, count, low, high):
    """Fries standing in the carton, inside its walls all the way up to the mouth."""
    rng = Random(seed)
    for i in range(count):
        x = -0.021 + 0.042 * ((i * 7) % count) / count + rng.uniform(-0.002, 0.002)
        y = -0.008 + 0.008 * (i % 3) + rng.uniform(-0.001, 0.001)
        _fry(f, x, y, 0.0018, rng.uniform(low, high), x * 0.30 + rng.uniform(-0.003, 0.003), y * 0.3)


def _limp_fries(f):
    """The same serving gone off: shrivelled, bent over the mouth of the carton, grey, brown and furred with mould."""
    rng = Random(17)
    for i in range(20):
        x = -0.021 + 0.042 * ((i * 7) % 20) / 20
        y = -0.008 + 0.008 * (i % 3)
        out = 1.0 if x >= 0 else -1.0
        top = rng.uniform(0.084, 0.102)
        droop = rng.uniform(0.010, 0.030)
        x, y = x + rng.uniform(-0.0009, 0.0009), y + rng.uniform(-0.0012, 0.0012)
        path = [(x, y, 0.0018 + 0.00016 * i), (x * 1.3, y * 1.3, 0.070), (x * 1.5 + out * droop * 0.5, y * 1.4, top),
                (x * 1.5 + out * droop, y * 1.6, top - rng.uniform(0.006, 0.020))]
        f.tube(SPOILT_FRY[(i * 3) % len(SPOILT_FRY)], path, [0.0034, 0.0042, 0.0034, 0.0020], n=4)
    f.clumps(WHITE_MOULD[0], 4, 0.0048, 534, balls=6)
    f.clumps(WHITE_MOULD[1], 3, 0.0040, 535, balls=5)


def fries(f):
    """Reads by: yellow sticks fanning out of a scooped red carton."""
    _carton(f)
    f.option("Condition", "Fresh", _carton_fries, default=True)
    f.option("Condition", "Rotten", _limp_fries)
