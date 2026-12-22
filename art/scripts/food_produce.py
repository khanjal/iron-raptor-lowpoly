"""Fruit and vegetables. Each function draws one model on a food_kit.Food; its docstring says what makes it read at 256 px."""
import math
from random import Random

from food_kit import (BANANA, BARK, BERRY, BLACK, BLADE, BLUE_MOULD, GOLD, GRASS, GREEN, HEART, LEAF, ORANGE, RED, STEM, TAN, TAU, V, WHITE_MOULD,
                      YELLOW)

RIB = "siding_green"
APPLE_GREEN, CUT_END = "apple_green", "cream"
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


def _blushed(colour, blush, bands, columns, n):
    """A lathe paint: a ragged patch of `blush` on one cheek."""
    def pick(band, k):
        near = min(abs(k - columns), n - abs(k - columns))
        reach = 2 if band == bands[len(bands) // 2] else 1
        return blush if band in bands and near <= reach else colour
    return pick


def apple_body(f, colour, blush=None):
    profile = [(0.004, 0.014), (0.000, 0.023), (0.012, 0.035), (0.034, 0.042), (0.056, 0.040), (0.071, 0.030), (0.074, 0.016), (0.066, 0.002)]
    f.lathe(_blushed(colour, blush, (2, 3, 4), 11, 15) if blush else colour, profile, n=15, wave=_ridged(5, 0.05, 3))


BLUSH = {"cloth_red": "berry_red", APPLE_GREEN: "pear_green"}


def _apple(colour, seed):
    def build(f):
        apple_body(f, colour, BLUSH.get(colour, "golden"))
        _stalk(f, (0, 0, 0.064), 0.024, 0.0026)
        f.leaf(GREEN, (0.003, 0, 0.078), (0.036, -0.008, 0.084), 0.018)

    def draw(f):
        f.condition(build, sag=0.16, mould=3, seed=seed)
    return draw


apple = _apple(RED, 201)
apple_green = _apple(APPLE_GREEN, 202)
apple_yellow = _apple("apple_yellow", 203)


def _pores(skin, pore):
    """A lathe or loft paint: peel with a few faces a shade darker."""
    return lambda i, k: pore if i in (1, 2, 3, 4) and (i * 5 + k * 3) % 17 == 0 else skin


def _orange(f):
    f.lathe(_pores(ORANGE, "basket_orange"), [(0.001, 0.010), (0.006, 0.024), (0.020, 0.036), (0.038, 0.039), (0.056, 0.035), (0.069, 0.024), (0.074, 0.010),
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
        f.spot(BARK, path[i] + V((0.006 * (i - 3), -0.0165, 0.002 * (i - 3))), 0.0019)


def _banana(f):
    _banana_one(f, _banana_path())


def banana(f):
    """Reads by: a yellow crescent with five flat sides, a green neck and a black tip."""
    f.condition(_banana, sag=0.1, mould=2, bruise=4, seed=221)


FINGERS = ((0.0, -0.170, 0.066), (0.08, -0.158, 0.048), (0.3, -0.120, 0.022), (0.52, -0.078, 0.016), (0.72, -0.044, 0.026), (0.9, -0.018, 0.048),
           (1.0, -0.004, 0.062))


def _finger(turn, i, crown):
    a = math.radians(turn)
    return [V((crown.x + x * math.cos(a), x * math.sin(a) * (1.15 - 0.15 * t), z + 0.005 * (i % 2))) for t, x, z in FINGERS]


def _hand(f):
    crown = V((0.092, 0, 0.066))
    for i, turn in enumerate((-33, -16, 1, 18, 35)):
        path = _finger(turn, i, crown)
        radii = [0.004, 0.010, 0.0155, 0.0165, 0.015, 0.011, 0.0075]
        f.tube(YELLOW, path, radii, n=5)
        f.tube(BLACK, [path[0] + (path[0] - path[1]) * 0.3, path[0]], [0.002, 0.0044], n=5)
    f.tube(NECK, [(0.074, 0, 0.064), (0.096, 0, 0.074), (0.112, 0, 0.088)], [0.022, 0.016, 0.0105], n=6)


SOFT = (BLACK, "dark_brown", "fabric_brown", "dark_brown", BLACK)


def _black_hand(f):
    """The same bunch gone soft: black, slumped flat, each finger shrunken and out of line, the neck dried brown and furred."""
    crown = V((0.092, 0, 0.040))
    for i, turn in enumerate((-40, -15, 4, 17, 44)):
        path = []
        for k, p in enumerate(_finger(turn, i, crown)):
            low = 0.012 + max(p.z - 0.016, 0.0) * (0.15 + 0.1 * (i % 3))
            path.append(V((p.x + 0.012 * (k < 3), p.y * (1.0 + 0.06 * (k % 2)), low if k < 6 else crown.z)))
        radii = [0.0022, 0.0062, 0.0135, 0.0100, 0.0128, 0.0075, 0.0055]
        f.tube(lambda band, k, i=i: SOFT[(band * 2 + k + i) % len(SOFT)], path, radii, n=5)
    f.tube("dirt", [(0.074, 0, 0.040), (0.094, 0, 0.042), (0.108, 0.004, 0.038)], [0.018, 0.012, 0.0070], n=6)
    f.clumps(WHITE_MOULD[0], 3, 0.0060, 232)
    f.clumps(WHITE_MOULD[1], 2, 0.0055, 233)


def banana_bunch(f):
    """Reads by: a fanned hand of curved yellow fingers joined at a green crown."""
    f.option("Condition", "Fresh", _hand, default=True)
    f.option("Condition", "Rotten", _black_hand)


def _carrot(f):
    f.rest(_lying_carrot)


def _lying_carrot(f):
    with f.moved(tilt=90):
        _upright_carrot(f)


def _upright_carrot(f):
    profile = [(0.000, 0.0012), (0.030, 0.0065), (0.070, 0.0115), (0.074, 0.0103), (0.110, 0.0160), (0.114, 0.0148), (0.140, 0.0195),
               (0.152, 0.0180), (0.156, 0.0070)]
    f.lathe(ORANGE, profile, n=8)
    for x, y, h, spread in ((0.000, 0.000, 0.205, 0.000), (-0.006, 0.000, 0.192, -0.016), (0.006, 0.002, 0.196, 0.016), (0.000, -0.006, 0.185, 0.003)):
        f.tube(GREEN, [(x * 0.6, y, 0.153), (x + spread * 0.4, y, 0.174), (x + spread, y, h - 0.012)], [0.0026, 0.0022, 0.0016], n=4)
        for side in (-1, 1):
            f.leaf(GREEN, (x + spread * 0.6, y, h - 0.026), (x + spread + side * 0.012, y + side * 0.004, h), 0.009)


def carrot(f):
    """Reads by: a ringed orange taper lying with its feathery green top."""
    f.condition(_carrot, sag=0.1, mould=4, spore=WHITE_MOULD, seed=241)


def _star(f, at, r, colour, points=5, lift=0.004):
    for k in range(points):
        a = TAU * k / points + 0.3
        tip = (at[0] + r * math.cos(a), at[1] + r * math.sin(a), at[2] - lift)
        f.leaf(colour, at, tip, r * 0.42, fold=0.15)


def _tomato(f):
    profile = [(0.003, 0.014), (0.000, 0.024), (0.012, 0.036), (0.028, 0.040), (0.044, 0.035), (0.052, 0.022), (0.050, 0.008), (0.047, 0.001)]
    f.lathe(RED, profile, n=15, wave=_ridged(5, 0.07, 3))
    _star(f, (0, 0, 0.0545), 0.028, GREEN, lift=0.0025)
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
    _along_x(f, _pores(LEMON, GOLD), stations, 12, 0.029, wave=0.975)
    f.disc(GREEN, (0.0375, 0, 0.029), (1, 0, 0), 0.0042)


def lemon(f):
    """Reads by: a bright yellow oval with a nipple at each end."""
    f.condition(_lemon, sag=0.18, mould=4, spore=BLUE_MOULD, seed=261)


def _pear(f):
    profile = [(0.003, 0.014), (0.000, 0.022), (0.014, 0.034), (0.033, 0.037), (0.052, 0.030), (0.068, 0.019), (0.084, 0.0145), (0.096, 0.011),
               (0.102, 0.003)]
    f.lathe(_blushed(PEAR, GOLD, (1, 2, 3), 8, 11), profile, n=11)
    _stalk(f, (0, 0, 0.098), 0.024, 0.0024, lean=0.009)
    f.leaf(GREEN, (0.002, 0, 0.108), (0.032, -0.006, 0.112), 0.016)
    for x, y, z in ((-0.020, -0.028, 0.024), (0.012, -0.033, 0.040), (-0.006, -0.026, 0.060), (0.026, -0.022, 0.018), (0.030, 0.012, 0.035),
                    (-0.028, 0.014, 0.046), (0.004, 0.030, 0.022)):
        f.spot("dead_wood", (x, y, z), 0.0019)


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
            f.spot(GOLD, (r * math.cos(a), r * math.sin(a), z), 0.0015)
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
        f.spot(EYE, (x, 1.22 * r * math.cos(a), 0.026 + r * math.sin(a)), 0.0034, dent=0.0014)
    for x, y, z in ((-0.012, -0.030, 0.030), (0.026, -0.022, 0.044), (-0.030, 0.008, 0.050), (0.014, 0.030, 0.022), (-0.004, 0.012, 0.052),
                    (0.034, 0.014, 0.014)):
        f.spot("fabric_brown", (x, y, z), 0.0050)


def potato(f):
    """Reads by: a lumpy tan oval with dark eyes."""
    f.condition(_potato, sag=0.15, mould=4, spore=WHITE_MOULD, seed=291)


PAPERY = "crust"
SAVOY, SAVOY_PALE, SAVOY_DEEP = "fabric_green", "siding_green", "roof_green"       # a cabbage's blue-greens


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


def _ear_ring(x, r, lift, pinch):
    """A ring round the ear (which lies along X): nine rows of kernels, each a crest between two grooves."""
    out = []
    for k in range(18):
        a = TAU * k / 18
        s = r * pinch * (1.0 if k % 2 else 0.89)
        out.append(V((x, s * math.cos(a), lift + s * math.sin(a))))
    return out


def _ear(f):
    rings, shades = [], []
    for i in range(10):
        x = -0.090 + 0.0185 * i
        r = 0.0265 * (1.0 - (max(i - 5, 0) / 6.0) ** 2)
        lift = 0.027 + 0.012 * i / 9
        rings.append(_ear_ring(x, r, lift, 0.92))
        shades.append(i)
        if i < 9:
            rings.append(_ear_ring(x + 0.0092, r * 0.98, lift + 0.0007, 1.03))
            shades.append(i)
    f.loft(lambda band, k: KERNEL if (((k + 1) // 2) + shades[band]) % 2 else GOLD, rings)
    f.ball(GOLD, (0.0765, 0, 0.039), 0.0105, n=9, rings=2)


def _husk(f, colour, path):
    """A husk leaf: (x, y, z, half width) from the foot of the ear to its tip, folded along its middle."""
    rows = []
    for x, y, z, half in path:
        rows.append([V((x, y - half, z)), V((x, y, z + half * 0.22)), V((x, y + half, z))])
    for a, b in zip(rows, rows[1:]):
        for j in range(2):
            f.two_sided(colour, [a[j], b[j], b[j + 1], a[j + 1]])


SILK = "hay"


def _corn(f):
    _ear(f)
    for side, colour, end in ((-1, BLADE, 0.012), (1, STEM, -0.010)):
        _husk(f, colour, ((-0.090, side * 0.008, 0.026, 0.016), (-0.060, side * 0.031, 0.024, 0.024), (-0.018, side * 0.040, 0.010, 0.023),
                          (end + 0.030, side * 0.050, 0.003, 0.004)))
    _husk(f, STEM, ((-0.090, 0.000, 0.022, 0.014), (-0.066, 0.002, 0.004, 0.026), (-0.030, 0.004, 0.002, 0.021), (0.000, 0.012, 0.001, 0.003)))
    f.tube(STEM, [(-0.118, 0, 0.016), (-0.102, 0, 0.022), (-0.086, 0, 0.027)], [0.0085, 0.0095, 0.019], n=7)
    for y, z in ((-0.014, 0.036), (-0.003, 0.049), (0.013, 0.040)):          # the silk hangs from the tip
        f.tube(SILK, [(0.082, y * 0.2, 0.040), (0.096, y, z + 0.003), (0.112, y * 1.6, z - 0.008)], [0.0016, 0.0012, 0.0004], n=3)


def _lying_corn(f):
    with f.moved(turn=-22):
        _corn(f)


def corn(f):
    """Reads by: a long ear lying down, straight rows of two-yellow kernels, pale husks peeled back from a short stalk."""
    f.condition(_lying_corn, sag=0.08, mould=4, spore=WHITE_MOULD, seed=311)


def _shell_point(at, radius, squash, turn, rise):
    x, y, z = at
    return V((x + radius * math.cos(rise) * math.cos(turn), y + radius * math.cos(rise) * math.sin(turn), z + radius * squash * math.sin(rise)))


def _leaf_points(turn, at, radius, squash, half, low, high):
    """The surface of a leaf lying round a head: u from its foot to its rim, v from one side to the other."""
    def point(u, v):
        narrow = 1.0 - 0.30 * u ** 4 - 0.40 * (1.0 - u) ** 2
        rise = math.radians(low + (high - low) * u * (1.0 - 0.22 * v * v))
        return _shell_point(at, radius, squash, math.radians(turn + v * half * narrow), rise)
    return point


def _wrap(f, colour, turn, at, radius, squash, half, low, high, vein=None):
    """A broad leaf from elevation `low` to `high` (degrees), `half` degrees to each side of `turn`, lying round a head."""
    rows, cols = 4, 6
    point = _leaf_points(turn, at, radius, squash, half, low, high)
    grid = [[point(i / rows, j / cols * 2 - 1) for j in range(cols + 1)] for i in range(rows + 1)]
    for a, b in zip(grid, grid[1:]):
        for j in range(cols):
            f.two_sided(colour, [a[j], a[j + 1], b[j + 1], b[j]])
    if vein:
        _veins(f, vein, grid, at)


def _on_leaf(grid, u, v):
    """The point of a leaf's faceted surface at u (foot to rim) and v (-1..1 across), on the triangle two_sided drew there."""
    rows, cols = len(grid) - 1, len(grid[0]) - 1
    i, j = min(int(u * rows), rows - 1), min(int((v + 1) / 2 * cols), cols - 1)
    s, t = (v + 1) / 2 * cols - j, u * rows - i
    foot, side, far, up = grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j]
    if s >= t:
        return foot + (side - foot) * (s - t) + (far - foot) * t
    return foot + (far - foot) * s + (up - foot) * (t - s)


def _ribbon(f, colour, grid, at, path, width):
    """A flat stripe lying on a leaf along `path` [(u, v)], tapering to nothing at its end."""
    steps = []
    for (u0, v0), (u1, v1) in zip(path, path[1:]):
        steps += [(u0 + (u1 - u0) * k / 8, v0 + (v1 - v0) * k / 8) for k in range(8)]
    steps.append(path[-1])
    edges = []
    for n, (u, v) in enumerate(steps):
        wide = width * (1.0 - n / len(steps))
        across = [_on_leaf(grid, u, v + side * wide) for side in (-1, 0, 1)]      # the middle one rides over the crease between facets
        edges.append([p + (p - V(at)).normalized() * 0.0008 for p in across])
    for lower, upper in zip(edges, edges[1:]):
        for j in (0, 1):
            quad = [lower[j], lower[j + 1], upper[j + 1], upper[j]]
            outward = (quad[1] - quad[0]).cross(quad[3] - quad[0]).dot(quad[0] - V(at)) > 0
            f.face(colour, quad if outward else quad[::-1])


def _veins(f, colour, grid, at):
    """A midrib up the middle of a leaf with a rib branching to each side, all of it flat and inside the leaf's edge."""
    _ribbon(f, colour, grid, at, [(0.04, 0.0), (0.45, 0.0), (0.82, 0.0)], 0.125)
    for side in (-1, 1):
        _ribbon(f, colour, grid, at, [(0.36, 0.0), (0.58, side * 0.34), (0.74, side * 0.62)], 0.075)


def _cabbage(f):
    centre = (0, 0, 0.072)
    f.lathe(SAVOY_PALE, [(0.000, 0.028), (0.012, 0.048)] + [(0.072 - 0.068 * math.cos(math.radians(d)), 0.0695 * math.sin(math.radians(d)))
                                                             for d in (55, 80, 105, 130, 155)] + [(0.140, 0.004)], n=16)
    for turn in (-30, 90, 210):
        _wrap(f, SAVOY, turn, centre, 0.0736, 0.96, 66, -62, 46)
    for turn in (-90, 30, 150):
        _wrap(f, SAVOY_DEEP, turn, centre, 0.0768, 0.96, 54, -70, 44, vein=HEART)


def cabbage(f):
    """Reads by: a tight smooth blue-green ball, its leaves hugging it, with bold pale veins."""
    f.condition(_cabbage, sag=0.18, mould=4, spore=WHITE_MOULD, seed=321)


LEAF_ACROSS = (-1.0, -0.62, -0.18, 0.18, 0.62, 1.0)
LEAF_SPINE = ((0.00, 0.12), (0.26, 0.40), (0.55, 0.86), (0.80, 1.00), (0.95, 0.86), (1.00, 0.56))


def _leaf_row(u, half, foot, length, lean, curl, phase):
    """One row across an upright leaf: the two sides fall away towards the tip, which rounds it off, and the rim waves in and out."""
    row = []
    for k, v in enumerate(LEAF_ACROSS):
        wave = math.sin(k * 2.2 + u * 7.0 + phase) * u ** 2
        out = foot + length * u * math.sin(lean) + curl * u ** 3 + 0.006 * wave - 0.010 * v * v * u
        rise = 0.006 + length * u * math.cos(lean) * (1.0 - 0.26 * v * v * u ** 3) - curl * 0.6 * u ** 4
        row.append(V((out, v * half, rise + 0.003 * wave * abs(v))))
    return row


def _frilled_leaf(f, turn, foot, length, width, lean, curl, phase):
    """One upright leaf of a loose lettuce: a narrow pale stalk end opening into a broad bright blade with a waved edge."""
    rows = [_leaf_row(u, width * share / 2, foot, length, lean, curl, phase) for u, share in LEAF_SPINE]
    with f.moved(turn=turn):
        for i, (a, b) in enumerate(zip(rows, rows[1:])):
            for j in range(len(LEAF_ACROSS) - 1):
                f.two_sided(_leaf_colour(i, j), [a[j], b[j], b[j + 1], a[j + 1]])


def _leaf_colour(row, column):
    """Pale by the stalk and along the midrib, bright along the frilly edge."""
    if row == 0 or (column == 2 and row < 3):
        return HEART
    if row >= 3 or (row > 1 and column in (0, 4)):
        return APPLE_GREEN
    return BLADE


def _lettuce(f):
    f.lathe(CUT_END, [(0.000, 0.016), (0.006, 0.018), (0.024, 0.012)], n=10)          # the cut stem
    for k in range(8):
        _frilled_leaf(f, 45 * k, 0.010, 0.122 + 0.010 * (k % 3), 0.092, math.radians(34 + 8 * (k % 2)), 0.014, k * 1.7)
    for k in range(5):
        _frilled_leaf(f, 72 * k + 20, 0.004, 0.142 - 0.010 * (k % 2), 0.076, math.radians(12 + 4 * (k % 2)), 0.008, k * 2.3 + 1)


def lettuce(f):
    """Reads by: an open bunch of upright frilled leaves, bright at the waved edge and pale towards the ribs and the cut stem."""
    f.condition(_lettuce, sag=0.2, mould=3, spore=WHITE_MOULD, seed=331)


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
STRIPE, GROUND = "plant_green", "corn_leaf"
STRIPES = 9


def _striped(_band, k):
    return STRIPE if k % 3 == 0 else GROUND


def _jag(i):
    return (0.085, -0.075, 0.035, -0.095, 0.070)[i % 5]


def _melon_ring(x, a, b, c, centre_y, jag, n=STRIPES * 3):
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
    rings = [_melon_ring(x, a, b, c, centre_y, _jag(i)) for i, x in enumerate(xs)]
    f.loft(_striped, rings, bottom=False, top=True)
    outer = rings[0]
    mid = V((x0, centre_y, c))
    pith = [mid + (v - mid) * 0.92 + V((-0.0005, 0, 0)) for v in outer]
    flesh = [mid + (v - mid) * 0.80 + V((-0.001, 0, 0)) for v in outer]
    for k in range(len(outer)):
        j = (k + 1) % len(outer)
        f.face(GROUND, [outer[j], outer[k], pith[k], pith[j]])
        f.face(PITH, [pith[j], pith[k], flesh[k], flesh[j]])
        f.face(BERRY, [flesh[j], flesh[k], mid + V((-0.006, 0, 0))])
    for k in range(8):
        t = TAU * k / 8 + 0.3
        radial = V((0, math.cos(t), math.sin(t)))
        at = mid + V((-0.0036, b * 0.45 * math.cos(t), c * 0.45 * math.sin(t)))
        _seed(f, f.snap(at), -radial, radial.cross(V((1, 0, 0))), V((-1, 0, 0)))
    f.tube(BARK, [(a - 0.006, centre_y, c), (a + 0.012, centre_y, c + 0.004), (a + 0.018, centre_y - 0.010, c + 0.016)], [0.006, 0.0045, 0.0035], n=5)


def melon_slice(f, apex, y0, y1, radius=0.150, spread=38):
    """A slice standing on its rind: red flesh with seeds, a pale band and the green skin."""
    angles = [math.radians(spread * (k / 3 - 1)) for k in range(7)]

    def arc(r, y):
        return [V((apex.x + r * math.sin(t), y, apex.z - r * math.cos(t))) for t in angles]

    shares = (1.0, 0.90, 0.82)
    before = {colour: len(faces) for colour, faces in f.faces.items()}
    front = [arc(radius * s, y0) for s in shares]
    back = [arc(radius * s, y1) for s in shares]
    top0, top1 = V((apex.x, y0, apex.z)), V((apex.x, y1, apex.z))
    for i, colour in enumerate((GRASS, PITH)):
        for k in range(6):
            f.face(colour, [front[i + 1][k], front[i + 1][k + 1], front[i][k + 1], front[i][k]])
            f.face(colour, [back[i][k], back[i][k + 1], back[i + 1][k + 1], back[i + 1][k]])
    for k in range(6):
        f.face(BERRY, [front[2][k + 1], front[2][k], top0])
        f.face(BERRY, [back[2][k], back[2][k + 1], top1])
        f.face(LEAF, [front[0][k], front[0][k + 1], back[0][k + 1], back[0][k]])
    for end, flip in ((0, True), (6, False)):
        near = [front[0][end], front[1][end], front[2][end], top0]
        far = [back[0][end], back[1][end], back[2][end], top1]
        for i, colour in enumerate((GRASS, PITH, BERRY)):
            quad = [near[i], near[i + 1], far[i + 1], far[i]]
            f.face(colour, quad[::-1] if flip else quad)
    for colour, faces in f.faces.items():                    # wound from inside above: turn the skin of the slice outward
        for face in faces[before.get(colour, 0):]:
            face.reverse()
    k = radius / 0.150
    for dx, drop in ((-0.030, 0.100), (0, 0.108), (0.030, 0.100), (-0.016, 0.072), (0.016, 0.072), (0, 0.045)):
        _seed(f, V((apex.x + dx * k, y0 - 0.0002, apex.z - drop * k)), V((0, 0, 1)), V((1, 0, 0)), V((0, -1, 0)))


def _whole_melon(f):
    a, b, c = 0.180, 0.126, 0.124
    xs = [-a + 0.0005, -0.165, -0.132, -0.095, -0.058, -0.020, 0.020, 0.058, 0.095, 0.132, 0.165, a - 0.0005]
    rings = [_melon_ring(x, a, b, c, 0, _jag(i)) for i, x in enumerate(xs)]
    f.loft(_striped, rings)
    f.paint(PITH, [(-0.020 + 0.075 * math.cos(TAU * k / 9), -0.020 + 0.050 * math.sin(TAU * k / 9)) for k in range(9)], "bottom")  # where it lay
    stalk = [(a - 0.006, 0, c), (a + 0.010, 0, c + 0.004)]
    for k in range(9):                                          # the dry tendril curls
        turn, r = k * 1.35, 0.009 - 0.0006 * k
        stalk.append((a + 0.013 + 0.0022 * k, r * math.sin(turn), c + 0.012 + r * math.cos(turn)))
    f.tube(BARK, stalk, [0.0062, 0.0046] + [0.0032 - 0.0002 * k for k in range(9)], n=5)


def watermelon(f):
    """Reads by: a big uncut oval striped light and dark green, with a pale field spot and a stalk."""
    f.condition(_whole_melon, sag=0.08, mould=5, spore=WHITE_MOULD, seed=351)


def _half_melon(f):
    with f.moved(turn=62):
        _cut_melon(f)


def watermelon_cut(f):
    """Reads by: half a melon, its round face of red flesh, black seeds and white rind turned out."""
    f.condition(_half_melon, sag=0.08, mould=5, spore=WHITE_MOULD, seed=353)
