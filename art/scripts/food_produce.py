"""Fruit and vegetables. Each function draws one model on a food_kit.Food; its docstring says what makes it read at 256 px."""
import math
from random import Random

from food_kit import (BANANA, BARK, BERRY, BLACK, BLADE, BLUE_MOULD, GOLD, GRASS, GREEN, HEART, LEAF, ORANGE, RED, STEM, TAN, TAU, V, WHITE_MOULD,
                      YELLOW)

RIB = "siding_green"
DRY = "dead_wood"
EYE = "dirt"
KERNEL = "corn_cob"
GRAPE = "grape_green"
PEAR = "pear_green"
LEMON = "lemon"
NECK = "banana_green"
PITH = "lettuce_heart"


def _ridged(lobes, depth, per=4):
    """A wave for lathe: `lobes` shallow ribs round the body, each `per` columns wide."""
    shape = [1.0 - depth] + [1.0] * (per - 1)
    return lambda _i, k: shape[k % per] if lobes else 1.0


def _stalk(f, base, height, r, lean=0.006, colour=BARK, n=5):
    x, y, z = base
    f.tube(colour, [(x, y, z), (x + lean * 0.3, y, z + height * 0.6), (x + lean, y, z + height)], [r, r * 0.8, r * 0.9], n=n)


def apple_body(f, colour):
    profile = [(0.004, 0.014), (0.000, 0.023), (0.012, 0.035), (0.034, 0.042), (0.056, 0.040), (0.071, 0.030), (0.074, 0.016), (0.066, 0.002)]
    f.lathe(colour, profile, n=15, wave=_ridged(5, 0.05, 3))


def _apple(colour, seed):
    def build(f):
        apple_body(f, colour)
        _stalk(f, (0, 0, 0.064), 0.024, 0.0026)
        f.leaf(GREEN, (0.003, 0, 0.078), (0.036, -0.008, 0.084), 0.018)

    def draw(f):
        f.condition(build, sag=0.16, mould=3, seed=seed)
    return draw


apple = _apple(RED, 201)
apple_green = _apple("apple_green", 202)
apple_yellow = _apple("apple_yellow", 203)


def _orange(f):
    f.lathe(ORANGE, [(0.001, 0.010), (0.006, 0.024), (0.020, 0.036), (0.038, 0.039), (0.056, 0.035), (0.069, 0.024), (0.074, 0.010),
                     (0.072, 0.001)], n=14, wave=lambda i, k: 1 - 0.018 * ((i + k) % 2))
    f.lathe(GREEN, [(0.071, 0.008), (0.076, 0.004)], n=5, bottom=False)
    f.leaf(GREEN, (0.002, 0, 0.074), (0.034, 0.006, 0.079), 0.017)


def orange(f):
    """Reads by: a dimpled orange ball with a single leaf."""
    f.condition(_orange, sag=0.18, mould=4, spore=BLUE_MOULD, seed=211)


def _banana_path(y=0.0, rise=1.0):
    xs = [-0.094, -0.084, -0.052, -0.012, 0.030, 0.064, 0.084]
    return [V((x, y, 0.016 + rise * 3.4 * (x + 0.012) ** 2)) for x in xs]


def _banana_one(f, path, neck=True):
    radii = [0.0045, 0.0105, 0.0165, 0.0175, 0.0160, 0.0105, 0.0065]
    f.tube(BANANA, path, radii, n=5)
    f.tube(BLACK, [path[0] + (path[0] - path[1]) * 0.35, path[0]], [0.0022, 0.0048], n=5)
    if neck:
        way = (path[-1] - path[-2]).normalized()
        f.tube(STEM, [path[-1], path[-1] + way * 0.016], [0.0068, 0.0055], n=5)
        f.tube(BARK, [path[-1] + way * 0.016, path[-1] + way * 0.024], [0.0057, 0.0045], n=5)
    for i in (2, 3, 4):
        f.disc(BARK, path[i] + V((0, -0.0150 - 0.001 * (i == 3), 0.002 * (i - 3))), (0, -1, 0.2), 0.0017, n=4, lift=0.0006)


def _banana(f):
    _banana_one(f, _banana_path())


def banana(f):
    """Reads by: a yellow crescent with five flat sides, a green neck and a black tip."""
    f.condition(_banana, sag=0.1, mould=2, bruise=4, seed=221)


def _hand(f):
    crown = V((0.092, 0, 0.066))
    for i, turn in enumerate((-33, -16, 1, 18, 35)):
        a = math.radians(turn)
        path = []
        for t, x, z in ((0.0, -0.170, 0.066), (0.08, -0.158, 0.048), (0.3, -0.120, 0.022), (0.52, -0.078, 0.016), (0.72, -0.044, 0.026),
                        (0.9, -0.018, 0.048), (1.0, -0.004, 0.062)):
            path.append(V((crown.x + x * math.cos(a), x * math.sin(a) * (1.15 - 0.15 * t), z + 0.005 * (i % 2))))
        radii = [0.004, 0.010, 0.0155, 0.0165, 0.015, 0.011, 0.0075]
        f.tube(YELLOW, path, radii, n=5)
        f.tube(BLACK, [path[0] + (path[0] - path[1]) * 0.3, path[0]], [0.002, 0.0044], n=5)
    f.tube(NECK, [(0.074, 0, 0.064), (0.096, 0, 0.074), (0.112, 0, 0.088)], [0.022, 0.016, 0.0105], n=6)


def banana_bunch(f):
    """Reads by: a fanned hand of curved yellow fingers joined at a green crown."""
    f.condition(_hand, sag=0.1, mould=2, bruise=6, seed=231)


def _carrot(f):
    profile = [(0.000, 0.0012), (0.030, 0.0065), (0.070, 0.0115), (0.074, 0.0103), (0.110, 0.0160), (0.114, 0.0148), (0.140, 0.0195),
               (0.152, 0.0180), (0.156, 0.0070)]
    f.lathe(ORANGE, profile, n=8)
    for x, y, h, spread in ((0.000, 0.000, 0.205, 0.000), (-0.006, 0.000, 0.192, -0.016), (0.006, 0.002, 0.196, 0.016), (0.000, -0.006, 0.185, 0.003)):
        f.tube(GREEN, [(x * 0.6, y, 0.153), (x + spread * 0.4, y, 0.174), (x + spread, y, h - 0.012)], [0.0026, 0.0022, 0.0016], n=4)
        for side in (-1, 1):
            f.leaf(GREEN, (x + spread * 0.6, y, h - 0.026), (x + spread + side * 0.012, y + side * 0.004, h), 0.009)


def carrot(f):
    """Reads by: a ringed orange taper standing under a feathery green top."""
    f.condition(_carrot, sag=0.1, mould=4, spore=WHITE_MOULD, seed=241)


def _star(f, at, r, colour, points=5, lift=0.004):
    for k in range(points):
        a = TAU * k / points + 0.3
        tip = (at[0] + r * math.cos(a), at[1] + r * math.sin(a), at[2] - lift)
        f.leaf(colour, at, tip, r * 0.42, fold=0.15)


def _tomato(f):
    profile = [(0.003, 0.014), (0.000, 0.024), (0.012, 0.036), (0.028, 0.040), (0.044, 0.035), (0.052, 0.022), (0.050, 0.008), (0.047, 0.001)]
    f.lathe(RED, profile, n=15, wave=_ridged(5, 0.07, 3))
    _star(f, (0, 0, 0.0535), 0.028, GREEN)
    _stalk(f, (0, 0, 0.047), 0.018, 0.0028, colour=GREEN)


def tomato(f):
    """Reads by: a squat lobed red fruit with a green star on top."""
    f.condition(_tomato, sag=0.28, mould=4, spore=WHITE_MOULD, seed=251)


def _along_x(f, colour, stations, n, cz, wave=1.0):
    rings = []
    for x, r in stations:
        ring = []
        for k in range(n):
            s = r * (wave if k % 2 else 1.0)
            ring.append(V((x, s * math.cos(TAU * k / n), cz + s * math.sin(TAU * k / n))))
        rings.append(ring)
    f.loft(colour, rings)


def _lemon(f):
    stations = [(-0.0375, 0.0025), (-0.032, 0.006), (-0.028, 0.015), (-0.018, 0.025), (0.000, 0.029), (0.018, 0.025), (0.028, 0.015),
                (0.033, 0.0065), (0.0375, 0.004)]
    _along_x(f, LEMON, stations, 12, 0.029, wave=0.975)
    f.disc(GREEN, (0.0375, 0, 0.029), (1, 0, 0), 0.0042)


def lemon(f):
    """Reads by: a bright yellow oval with a nipple at each end."""
    f.condition(_lemon, sag=0.18, mould=4, spore=BLUE_MOULD, seed=261)


def _pear(f):
    profile = [(0.003, 0.014), (0.000, 0.022), (0.014, 0.034), (0.033, 0.037), (0.052, 0.030), (0.068, 0.019), (0.084, 0.0145), (0.096, 0.011),
               (0.102, 0.003)]
    f.lathe(PEAR, profile, n=11)
    _stalk(f, (0, 0, 0.098), 0.024, 0.0024, lean=0.009)
    f.leaf(GREEN, (0.002, 0, 0.108), (0.032, -0.006, 0.112), 0.016)


def pear(f):
    """Reads by: a narrow neck over a fat bottom, green, with a crooked stalk."""
    f.condition(_pear, sag=0.14, mould=3, spore=WHITE_MOULD, seed=271)


def _strawberry(f):
    profile = [(0.000, 0.0025), (0.008, 0.0100), (0.022, 0.0190), (0.038, 0.0240), (0.049, 0.0215), (0.054, 0.0130), (0.052, 0.0030)]
    f.lathe(BERRY, profile, n=10)
    for (z0, r0), (z1, r1), turn in zip(profile[1:4], profile[2:5], (0, 0.31, 0)):
        for k in range(5):
            a = TAU * k / 5 + turn + 0.31
            z, r = (z0 + z1) / 2, (r0 + r1) / 2 * math.cos(math.pi / 10) ** 0.3
            normal = V((math.cos(a) * (z1 - z0), math.sin(a) * (z1 - z0), r0 - r1))
            f.disc(GOLD, (r * math.cos(a), r * math.sin(a), z), normal, 0.0020, n=4, lift=0.0006)
    _star(f, (0, 0, 0.0555), 0.022, GREEN, points=6, lift=0.001)
    _stalk(f, (0, 0, 0.051), 0.015, 0.0022, colour=GREEN)


def strawberry(f):
    """Reads by: a red cone full of seeds under a ruff of green leaves."""
    f.condition(_strawberry, sag=0.18, mould=4, spore=WHITE_MOULD, seed=281)


def _lump(seed):
    rng = Random(seed)
    table = [rng.uniform(0.90, 1.08) for _ in range(97)]
    return lambda i, k: table[(i * 13 + k * 7) % 97]


def _potato(f):
    stations = [(-0.046, 0.006), (-0.038, 0.019), (-0.020, 0.026), (0.004, 0.024), (0.026, 0.026), (0.040, 0.018), (0.047, 0.005)]
    wave = _lump(5)
    rings = []
    for i, (x, r) in enumerate(stations):
        rings.append([V((x, 1.25 * r * wave(i, k) * math.cos(TAU * k / 9), 0.026 + r * wave(i, k) * math.sin(TAU * k / 9))) for k in range(9)])
    f.loft(TAN, rings)
    for x, a in ((-0.026, 100), (0.012, 62), (0.030, 140), (-0.004, 190), (0.002, 120), (-0.032, 30), (0.022, -20)):
        a = math.radians(a)
        r = 0.0262 if abs(x) < 0.03 else 0.0225
        f.disc(EYE, (x, 1.22 * r * math.cos(a), 0.026 + r * math.sin(a)), (0, math.cos(a), math.sin(a)), 0.0036, n=5, lift=0.0012)


def potato(f):
    """Reads by: a lumpy tan oval with dark eyes."""
    f.condition(_potato, sag=0.15, mould=4, spore=WHITE_MOULD, seed=291)


PAPERY = "crust"


def _onion(f):
    profile = [(0.004, 0.014), (0.000, 0.026), (0.012, 0.040), (0.030, 0.047), (0.048, 0.044), (0.063, 0.031), (0.074, 0.014), (0.086, 0.005)]
    f.lathe(lambda _i, k: PAPERY if k % 3 == 0 else GOLD, profile, n=15)
    for k, (dx, dy, h) in enumerate(((0.008, 0.002, 0.099), (-0.006, 0.004, 0.095), (0.000, -0.005, 0.092))):
        f.tube(DRY, [(0, 0, 0.083), (dx, dy, h)], [0.0038 - 0.0006 * k, 0.0006], n=4)
    for k in range(7):
        a = TAU * k / 7
        f.tube(DRY, [(0.008 * math.cos(a), 0.008 * math.sin(a), 0.004), (0.022 * math.cos(a + 0.3), 0.022 * math.sin(a + 0.3), 0.001)],
               [0.0016, 0.0006], n=3)


def onion(f):
    """Reads by: a round golden bulb with papery stripes, a dry twisted neck and whiskery roots."""
    f.condition(_onion, sag=0.14, mould=4, seed=301)


def _cob(f):
    """A long ear: every other column of kernels a deeper yellow, each kernel a bump."""
    zs = [0.030 + 0.0125 * i for i in range(13)]
    profile = [(z, 0.0285 * (1.0 - (max(i - 6, 0) / 8.0) ** 2)) for i, z in enumerate(zs)]
    f.lathe(lambda _i, k: KERNEL if k % 2 else GOLD, profile + [(0.190, 0.006)], n=14, wave=lambda i, _k: 1.0 - 0.10 * (i % 2))


def _husk(f, colour, turn, reach, drop):
    """A husk leaf peeled back from the foot of the ear, its tip lying low and out."""
    with f.moved(turn=turn):
        path = ((0.022, 0.026, 0.012), (0.034, 0.062, 0.021), (reach * 0.72, 0.056, 0.019), (reach, drop, 0.002))
        rows = [[V((r - 0.004, -half, z)), V((r, 0, z + 0.002)), V((r - 0.004, half, z))] for r, z, half in path]
        for a, b in zip(rows, rows[1:]):
            for j in range(2):
                f.two_sided(colour, [a[j], a[j + 1], b[j + 1], b[j]])


def _corn(f):
    _cob(f)
    for turn, reach, drop in ((10, 0.074, 0.010), (130, 0.070, 0.016), (250, 0.072, 0.006)):
        _husk(f, BLADE, turn, reach, drop)
    for turn, reach, drop in ((70, 0.062, 0.028), (190, 0.058, 0.022), (310, 0.064, 0.034)):
        _husk(f, STEM, turn, reach, drop)
    f.lathe(STEM, [(0.000, 0.012), (0.018, 0.022), (0.036, 0.031)], n=8, top=False)
    for dx, dy in ((0.012, 0.000), (-0.008, 0.008), (-0.002, -0.011)):
        f.tube(GOLD, [(0, 0, 0.188), (dx * 0.6, dy * 0.6, 0.206), (dx * 1.6, dy * 1.6, 0.214)], [0.0022, 0.0014, 0.0005], n=3)


def corn(f):
    """Reads by: rows of bumpy yellow kernels in peeled-back green husks, with silk."""
    f.condition(_corn, sag=0.08, mould=4, spore=WHITE_MOULD, seed=311)


def _cup_row(r, z, half, wave, droop):
    """Five points round an arc: one row of a cupped leaf, its corners dropped to round the tip off."""
    out = []
    for j in (-2, -1, 0, 1, 2):
        t = half * j / 2
        out.append(V((r * math.cos(t), r * math.sin(t), z + wave * (-1) ** j - droop * (j / 2) ** 2)))
    return out


def _cup(f, colour, turn, reach, high, wide, rib=None, frill=0.0):
    """A cupped leaf wrapping up from the foot of a head."""
    with f.moved(turn=turn):
        path = ((0.010, 0.006, 0.45), (reach * 0.86, high * 0.22, 1.05), (reach, high * 0.62, 1.05), (reach * 0.86, high * 0.90, 0.85), (reach * 0.70, high, 0.55))
        half = min(wide / reach, 1.05)
        rows = [_cup_row(r, z, half * w, frill * (-1) ** i if i > 1 else 0.0, 0.12 * high * (i == len(path) - 1)) for i, (r, z, w) in enumerate(path)]
        for i, (a, b) in enumerate(zip(rows, rows[1:])):
            for j in range(4):
                stripe = rib if rib and j == 1 and i < 2 else colour
                f.two_sided(stripe, [a[j], a[j + 1], b[j + 1], b[j]])


def _cabbage(f):
    f.ball(BLADE, (0, 0, 0.078), 0.064, n=10, rings=4, squash=0.95)
    f.lathe(RIB, [(0.000, 0.022), (0.022, 0.030)], n=8)
    for k in range(3):
        _cup(f, STEM, 120 * k + 15, 0.072, 0.142, 0.050)
    for k in range(3):
        _cup(f, GRASS, 120 * k + 75, 0.078, 0.118, 0.052, rib=RIB)
    for k in range(4):
        _cup(f, LEAF, 90 * k + 40, 0.090, 0.072, 0.055, rib=RIB, frill=0.004)


def cabbage(f):
    """Reads by: a pale tight ball wrapped in darker veined leaves that flare at the foot."""
    f.condition(_cabbage, sag=0.18, mould=4, spore=WHITE_MOULD, seed=321)


def _lettuce(f):
    f.ball(HEART, (0, 0, 0.050), 0.040, n=9, rings=3, squash=1.2)
    for k in range(5):
        _cup(f, BLADE, 72 * k, 0.052, 0.126, 0.038, rib=HEART, frill=0.004)
    for k in range(5):
        _cup(f, STEM, 72 * k + 36, 0.080, 0.090, 0.050, rib=BLADE, frill=0.005)
    f.lathe(HEART, [(0.000, 0.020), (0.016, 0.028)], n=8)


def lettuce(f):
    """Reads by: an open rosette of frilled leaves, dark at the edge, pale in the heart."""
    f.condition(_lettuce, sag=0.3, mould=3, spore=WHITE_MOULD, seed=331)


def _pumpkin(f):
    profile = [(0.020, 0.035), (0.000, 0.085), (0.035, 0.135), (0.095, 0.150), (0.155, 0.132), (0.188, 0.085), (0.190, 0.035), (0.175, 0.006)]
    f.lathe(ORANGE, profile, n=32, wave=lambda _i, k: (0.86, 0.97, 1.0, 0.97)[k % 4])
    f.tube(GREEN, [(0, 0, 0.170), (0.000, 0, 0.205), (0.016, 0.004, 0.232), (0.040, 0.008, 0.237)], [0.030, 0.019, 0.016, 0.015], n=6)


def pumpkin(f):
    """Reads by: deep ribs round a squat orange globe and a curled stalk."""
    f.condition(_pumpkin, sag=0.22, mould=5, seed=341)


# ===== Grapes ==================================================================================================
BR = 0.0142
FULL = ((-0.069, 1, 0, 0, 0.004), (-0.050, 4, 0.012, 0.75, 0), (-0.029, 6, 0.019, 0.2, 0), (-0.006, 7, 0.023, 0.55, 0), (0.017, 7, 0.023, 0.05, 0),
        (0.040, 5, 0.018, 0.4, 0))
def _berries(rows, colour):
    def build(f):
        rng = Random(11)
        for x, count, ring, turn, lift in rows:
            for k in range(count):
                a = TAU * k / count + turn
                at = (-x - rng.uniform(-0.004, 0.004), ring * math.cos(a), BR + ring * (1 + math.sin(a)) + lift)
                f.ico(colour, at, BR * rng.uniform(0.93, 1.05), scale=(1.1, 1, 1), turn=rng.uniform(0, 3))
        f.ico(colour, (-rows[-1][0] - 0.012, -0.002, 0.028), BR, turn=1.0)
    return build


def _bunch(f, colour):
    """Reads by: a tapering heap of round berries on a woody stalk with one small leaf."""
    def build(q):
        q.tube(BARK, [(-0.038, 0, 0.038), (-0.060, 0, 0.046), (-0.070, -0.004, 0.058), (-0.082, -0.010, 0.062)], [0.0050, 0.0044, 0.0036, 0.0034], n=5)
        q.leaf(GREEN, (-0.064, -0.004, 0.050), (-0.072, -0.036, 0.030), 0.022, fold=0.2)
        _berries(FULL, colour)(q)

    f.condition(build, sag=0.12, mould=4, spore=WHITE_MOULD, seed=351)


def grapes(f):
    _bunch(f, GRAPE)


def grapes_purple(f):
    _bunch(f, "grape_purple")


# ===== Watermelon ==============================================================================================
def _melon_ring(x, a, b, c, centre_y, jag, n=20):
    s = math.sqrt(max(1 - (x / a) ** 2, 0.0004))
    out = []
    for k in range(n):
        t = TAU * k / n + jag
        out.append(V((x, centre_y + b * s * math.cos(t), max(c + c * s * math.sin(t), 0.004))))
    return out


def _seed(f, at, up, side, normal):
    pts = [at + up * 0.0085, at - side * 0.0045 - up * 0.003, at - up * 0.006, at + side * 0.0045 - up * 0.003]
    for i in range(4):
        face = [pts[i], pts[(i + 1) % 4], at + normal * 0.003]
        if (face[1] - face[0]).cross(face[2] - face[0]).dot(normal) < 0:
            face.reverse()
        f.face(BLACK, face)


def _cut_melon(f):
    a, b, c, x0, centre_y = 0.225, 0.100, 0.120, -0.104, 0.030
    xs = [x0, -0.045, 0.025, 0.100, 0.160, 0.200, a - 0.0005]
    rings = [_melon_ring(x, a, b, c, centre_y, 0.06 if i % 2 else -0.06) for i, x in enumerate(xs)]
    f.loft(lambda _i, k: LEAF if k % 4 == 0 else GRASS, rings, bottom=False, top=True)
    outer = rings[0]
    mid = V((x0, centre_y, c))
    pith = [mid + (v - mid) * 0.92 + V((-0.0005, 0, 0)) for v in outer]
    flesh = [mid + (v - mid) * 0.80 + V((-0.001, 0, 0)) for v in outer]
    for k in range(len(outer)):
        j = (k + 1) % len(outer)
        f.face(GRASS, [outer[j], outer[k], pith[k], pith[j]])
        f.face(PITH, [pith[j], pith[k], flesh[k], flesh[j]])
        f.face(BERRY, [flesh[j], flesh[k], mid + V((-0.006, 0, 0))])
    for k in range(8):
        t = TAU * k / 8 + 0.3
        radial = V((0, math.cos(t), math.sin(t)))
        at = mid + V((-0.0052, b * 0.45 * math.cos(t), c * 0.45 * math.sin(t)))
        _seed(f, at, -radial, radial.cross(V((1, 0, 0))), V((-1, 0, 0)))
    f.tube(BARK, [(a - 0.006, centre_y, c), (a + 0.012, centre_y, c + 0.004), (a + 0.018, centre_y - 0.010, c + 0.016)], [0.006, 0.0045, 0.0035], n=5)


def melon_slice(f, apex, y0, y1, radius=0.150, spread=38):
    """A slice standing on its rind: red flesh with seeds, a pale band and the green skin."""
    angles = [math.radians(spread * (k / 3 - 1)) for k in range(7)]

    def arc(r, y):
        return [V((apex.x + r * math.sin(t), y, apex.z - r * math.cos(t))) for t in angles]

    shares = (1.0, 0.90, 0.82)
    front = [arc(radius * s, y0) for s in shares]
    back = [arc(radius * s, y1) for s in shares]
    top0, top1 = V((apex.x, y0, apex.z)), V((apex.x, y1, apex.z))
    for i, colour in enumerate((GRASS, PITH)):
        for k in range(6):
            f.face(colour, [front[i][k], front[i][k + 1], front[i + 1][k + 1], front[i + 1][k]])
            f.face(colour, [back[i + 1][k], back[i + 1][k + 1], back[i][k + 1], back[i][k]])
    for k in range(6):
        f.face(BERRY, [front[2][k], front[2][k + 1], top0])
        f.face(BERRY, [back[2][k + 1], back[2][k], top1])
        f.face(LEAF, [front[0][k], back[0][k], back[0][k + 1], front[0][k + 1]])
    for end, flip in ((0, True), (6, False)):
        near = [front[0][end], front[1][end], front[2][end], top0]
        far = [back[0][end], back[1][end], back[2][end], top1]
        for i, colour in enumerate((GRASS, PITH, BERRY)):
            quad = [near[i], near[i + 1], far[i + 1], far[i]]
            f.face(colour, quad[::-1] if flip else quad)
    k = radius / 0.150
    for dx, drop in ((-0.030, 0.100), (0, 0.108), (0.030, 0.100), (-0.016, 0.072), (0.016, 0.072), (0, 0.045)):
        _seed(f, V((apex.x + dx * k, y0 - 0.0002, apex.z - drop * k)), V((0, 0, 1)), V((1, 0, 0)), V((0, -1, 0)))


def _watermelon(f):
    _cut_melon(f)
    melon_slice(f, V((0.062, 0, 0.150)), -0.128, -0.088)


def watermelon(f):
    """Reads by: red flesh with black seeds inside a striped skin: the cut melon and one slice."""
    f.condition(_watermelon, sag=0.08, mould=5, spore=WHITE_MOULD, seed=351)
