"""Prepared food, bakery and dairy. Each function draws one model on a food_kit.Food; its docstring says what makes it read at 256 px."""
import math
from random import Random

from mathutils.geometry import tessellate_polygon

from food_kit import (LABEL_RED, Food, SAUCE_CHEESE, KETCHUP, BEAN, CHILI, TOPPING, BARN, BERRY, BLACK, BLUE_MOULD, BROWN, CHEESE, CREAM, CRUST, DARK, DOUGH, GREEN, HORN, LABEL_BLUE, LABEL_WHITE, LEAF,
                      MEAT, METAL, ORANGE, PINK, RED, RUST, TAU, V, WHITE, WHITE_MOULD, YELLOW)

AMBER = "glow_amber"
HOLE = "cheese_hole"
RIND = "cheese_rind"
JAR_GLASS = "clear_glass"
TERRACOTTA = "terracotta"


def _ring(n, r, z, at=(0, 0), sx=1.0, sy=1.0):
    return [V((at[0] + sx * r * math.cos(TAU * k / n), at[1] + sy * r * math.sin(TAU * k / n), z)) for k in range(n)]


def _scatter(f, spots, colour, r, normal=(0, 0, 1), n=6):
    for at in spots:
        f.disc(colour, at, normal, r, n=n)


# ===== Burger ==================================================================================================
def _cheese_slice(f):
    """One slice whose corners droop over the patty."""
    ring = []
    for k in range(8):
        a = TAU * k / 8 + 0.25
        r, z = (0.0575, 0.0145) if k % 2 == 0 else (0.037, 0.0325)
        ring.append((r * math.cos(a), r * math.sin(a), z, a))
    top = [V((x, y, z + 0.0022)) for x, y, z, _ in ring]
    low = [V((x, y, z - 0.0006)) for x, y, z, _ in ring]
    mid = [V((0.034 * math.cos(a), 0.034 * math.sin(a), 0.0338)) for *_, a in ring]
    under = [V((v.x, v.y, 0.031)) for v in mid]
    for k in range(8):
        j = (k + 1) % 8
        f.face(YELLOW, [mid[k], top[k], top[j], mid[j]])
        f.face(YELLOW, [low[k], under[k], under[j], low[j]])
        f.face(YELLOW, [low[k], low[j], top[j], top[k]])
    f.face(YELLOW, mid)
    f.face(YELLOW, under[::-1])


def _frill(f, z):
    n = 18
    lift = (0.0045, 0.001, -0.0035, 0.001)
    out, inner = [], []
    for k in range(n):
        r = 0.054 if k % 2 == 0 else 0.046
        out.append(V((r * math.cos(TAU * k / n), r * math.sin(TAU * k / n), z - 0.0025 + lift[k % 4])))
        inner.append(V((0.040 * math.cos(TAU * k / n), 0.040 * math.sin(TAU * k / n), z)))
    rings = [inner, [v + V((0, 0, -0.002)) for v in inner], out, [v + V((0, 0, 0.0028)) for v in out], [v + V((0, 0, 0.004)) for v in inner]]
    f.loft(GREEN, rings, bottom=False, top=True)


def _sesame(f, dome):
    rng = Random(3)
    for ring_i, count, turn in ((2, 9, 0.1), (3, 6, 0.5), (4, 3, 1.0)):
        (z0, r0), (z1, r1) = dome[ring_i], dome[ring_i + 1]
        for k in range(count):
            a = TAU * k / count + turn + rng.uniform(-0.12, 0.12)
            t = rng.uniform(0.25, 0.65)
            z, r = z0 + (z1 - z0) * t, (r0 + (r1 - r0) * t) * math.cos(math.pi / 14) ** 0.5
            radial = V((math.cos(a), math.sin(a), 0))
            normal = (radial * (z1 - z0) + V((0, 0, r0 - r1))).normalized()
            along = normal.cross(V((-math.sin(a), math.cos(a), 0))).normalized()
            across = normal.cross(along)
            c = f.snap(radial * r + V((0, 0, z))) - normal * 0.0006
            quad = [c + along * 0.0042, c + across * 0.0022, c - along * 0.0042, c - across * 0.0022]
            for j in range(4):
                f.face(WHITE, [quad[j], quad[(j + 1) % 4], c + normal * 0.0022])


def _burger(f):
    f.lathe(CRUST, [(0, 0.043), (0.005, 0.050), (0.016, 0.048)])
    f.lathe(BROWN, [(0.0145, 0.045), (0.019, 0.0505), (0.027, 0.0495), (0.031, 0.044)], wave=lambda i, k: 1 + 0.035 * ((k * 5 + i) % 3 - 1))
    _cheese_slice(f)
    f.lathe(BERRY, [(0.033, 0.050), (0.0405, 0.050)], n=10, phase=0.3)
    _frill(f, 0.041)
    dome = [(0.0425, 0.046), (0.048, 0.053), (0.060, 0.049), (0.071, 0.036), (0.077, 0.020), (0.0795, 0.005)]
    f.lathe(CRUST, dome, n=14)
    _sesame(f, dome)


def hamburger(f):
    """Reads by: a seeded dome over a ragged stack of green, yellow, red and brown."""
    f.condition(_burger, sag=0.1, mould=4, seed=11)


# ===== Hot dog =================================================================================================
def _lift(x):
    return 2.0 * x * x


def _bun(f):
    """A V-shaped split bun: crust outside, pale crumb in the opening."""
    section = [(-0.008, 0), (0.008, 0), (0.0175, 0.010), (0.022, 0.026), (0.0205, 0.034), (0.0145, 0.0345), (0.0045, 0.0145),
               (-0.0045, 0.0145), (-0.0145, 0.0345), (-0.0205, 0.034), (-0.022, 0.026), (-0.0175, 0.010)]
    rings = []
    for x, s in ((-0.069, 0.55), (-0.062, 0.86), (-0.045, 1), (0, 1.02), (0.045, 1), (0.062, 0.86), (0.069, 0.55)):
        rings.append([V((x, y * s, 0.017 + (z - 0.017) * s + _lift(x))) for y, z in section])
    f.loft(lambda _i, k: CREAM if k in (4, 5, 6, 7, 8) else DOUGH, rings)


SAUSAGE_Z = 0.0265
SCORCH = "rust_dark"
FRANK = "brick"


def _frank(f):
    _bun(f)
    xs = [-0.085, -0.080, -0.062, -0.03, 0, 0.03, 0.062, 0.080, 0.085]
    f.tube(FRANK, [(x, 0, SAUSAGE_Z + _lift(x)) for x in xs], [0.004, 0.0085, 0.0105, 0.0105, 0.0105, 0.0105, 0.0105, 0.0085, 0.004], n=8)


def _zigzag(f, colour):
    path = []
    for i in range(21):
        x = -0.060 + 0.006 * i
        y = (0.0, 0.0058, 0.0, -0.0058)[i % 4]
        path.append((x, y, SAUSAGE_Z + _lift(x) + math.sqrt(0.0108 ** 2 - y * y)))
    f.tube(colour, path, [0.0028] * len(path), n=4)


def _ketchup(f):
    """A fat raised zigzag that swings from one lip of the bun to the other."""
    path = []
    for i in range(17):
        x = -0.060 + 0.0075 * i
        y = (0.0, 0.0105, 0.0, -0.0105)[i % 4]
        path.append((x, y, SAUSAGE_Z + _lift(x) + 0.0118 + 0.0022 * (i % 2 == 0)))
    f.tube(KETCHUP, path, [0.0024] + [0.0042] * 15 + [0.0024], n=5)


def _drip(f, colour, top, out, drop, fat):
    """A thick run of sauce from `top`, leaning `out` in y and ending in a bead `drop` below."""
    x, y, z = top
    path = [(x, y - out, z), (x, y + out * 0.2, z - drop * 0.35), (x, y + out * 0.45, z - drop * 0.8), (x, y + out * 0.45, z - drop)]
    f.tube(colour, path, [fat, fat * 0.8, fat * 0.95, fat * 0.45], n=5)


def _cheese_pour(f):
    """A wide band of cheese sauce over the sausage and both lips of the bun, running down the sides."""
    section = [(-0.0235, 0.031), (-0.0195, 0.0400), (-0.009, 0.0425), (0, 0.0440), (0.009, 0.0425), (0.0195, 0.0400), (0.0235, 0.031),
               (0.017, 0.032), (0.008, 0.034), (0, 0.035), (-0.008, 0.034), (-0.017, 0.032)]
    rings = []
    for x, wide in ((-0.056, 0.45), (-0.046, 0.95), (-0.028, 0.86), (-0.008, 1.04), (0.014, 0.88), (0.034, 1.02), (0.048, 0.90), (0.057, 0.45)):
        rings.append([V((x, y * wide, z + _lift(x))) for y, z in section])
    f.loft(SAUCE_CHEESE, [r[::-1] for r in rings])
    for x, side, drop in ((-0.040, -1, 0.017), (-0.008, -1, 0.022), (0.034, -1, 0.014), (-0.026, 1, 0.015), (0.022, 1, 0.020)):
        _drip(f, SAUCE_CHEESE, (x, side * 0.0222, 0.0345 + _lift(x)), side * 0.0028, drop, 0.0046)


def _chili(f):
    """One mound of chili the length of the sausage, with beans bedded in it and a little cheese on top."""
    rings = []
    for i in range(12):
        x = -0.058 + 0.01055 * i
        swell = (0.55 if i in (0, 11) else 1.0) * (1.0 + 0.09 * (-1) ** i)
        arc = ((-0.0165, 0.033), (-0.0150, 0.043), (-0.007, 0.050), (0.001, 0.052), (0.009, 0.049), (0.0160, 0.042), (0.0170, 0.033), (0, 0.031))
        rings.append([V((x, y * swell, 0.033 + (z - 0.033) * swell + _lift(x))) for y, z in arc])
    f.loft(CHILI, [r[::-1] for r in rings])
    for i, (x, y, z) in enumerate(((-0.042, -0.010, 0.0465), (-0.022, 0.005, 0.0515), (-0.004, -0.012, 0.0465), (0.020, -0.002, 0.0525),
                                   (0.036, -0.011, 0.0455), (0.008, 0.012, 0.0465), (-0.034, 0.011, 0.0465))):
        f.ico(BEAN, (x, y, z + _lift(x)), 0.0042, scale=(1.5, 1, 0.8), turn=i * 1.3)
    for i, x in enumerate((-0.032, -0.012, 0.008, 0.028, 0.045)):
        with f.moved(at=(x, 0.002 * (-1) ** i, 0.0525 + _lift(x)), turn=50 * (-1) ** i + 15 * i):
            f.box(YELLOW, (0, 0, 0), (0.013, 0.0024, 0.0022))


def hot_dog(f):
    """Reads by: a sausage longer than the V-split bun it sits down in, with a topping along the top."""
    f.condition(_frank, sag=0.0, mould=4, bruise=1, spore=WHITE_MOULD, seed=21)
    f.option(TOPPING, "Mustard", lambda q: _zigzag(q, YELLOW), default=True, none="Plain")
    f.option(TOPPING, "Ketchup", _ketchup)
    f.option(TOPPING, "Cheese sauce", _cheese_pour)
    f.option(TOPPING, "Chili", _chili)


# ===== Donut ===================================================================================================
DONUT_R = 0.029


def _circle(n, r, z_of):
    return [V((r * math.cos(TAU * k / n), r * math.sin(TAU * k / n), z_of(k))) for k in range(n)]


def _level(n, r, z):
    return _circle(n, r, lambda _k: z)


def donut_ring(f, n=18, icing=PINK):
    """A ring donut: cake, a pale band where it floated in the oil, and icing that runs down the side."""
    drip = [0, 0, 1, 0, 0, 0.5, 0, 0, 0.9, 0, 0, 0, 0.7, 0, 0, 0, 0.4, 0]
    foot = [_level(n, DONUT_R - 0.013, 0.010), _level(n, DONUT_R - 0.007, 0.000), _level(n, DONUT_R + 0.010, 0.006)]
    f.loft(CRUST, foot, bottom=False, top=False)
    band = [foot[-1], _level(n, DONUT_R + 0.0145, 0.013), _level(n, DONUT_R + 0.015, 0.018)]
    f.loft(lambda i, _k: DOUGH if i == 0 else CRUST, band, bottom=False, top=False)
    edge = _circle(n, 0.0455, lambda k: 0.027 - 0.014 * drip[k % len(drip)])
    f.loft(CRUST, [band[-1], edge], bottom=False, top=False)
    crown = [edge, _circle(n, 0.042, lambda _k: 0.033), _level(n, DONUT_R + 0.006, 0.041), _level(n, DONUT_R - 0.003, 0.042),
             _level(n, DONUT_R - 0.011, 0.036), _level(n, DONUT_R - 0.014, 0.027)]
    f.loft(icing, crown, bottom=False, top=False)
    f.loft(CRUST, [crown[-1], foot[0]], bottom=False, top=False)


def _sprinkles(f):
    rng = Random(7)
    colours = (LABEL_WHITE, YELLOW)
    for i in range(24):
        a = TAU * i / 24 + rng.uniform(-0.1, 0.1)
        r = DONUT_R + rng.choice((-0.004, 0.003, 0.008))
        z = 0.0416 if r < DONUT_R + 0.007 else 0.0386
        c = V((r * math.cos(a), r * math.sin(a), z))
        t = rng.uniform(0, math.pi)
        d = V((math.cos(t), math.sin(t), 0)) * 0.0042
        f.tube(colours[i % 2], [c - d, c + d], [0.0013, 0.0013], n=3)


def _drizzle(f):
    """A white line zigzagging round the icing: a low ridge whose edges are sunk into the ring under it."""
    under = Food()
    donut_ring(under)
    tree = under.tree()

    def on(a, r, rise):
        x, y = r * math.cos(a), r * math.sin(a)
        return V((x, y, tree.ray_cast(V((x, y, 1.0)), V((0, 0, -1)))[0].z + rise))

    def centre(k):
        a = TAU * k / 72
        r = DONUT_R + 0.007 * (0, 0.7, 1, 0.7, 0, -0.7, -1, -0.7)[k % 8]
        return a, r, V((r * math.cos(a), r * math.sin(a), 0))

    rows = []
    for k in range(73):
        a, r, here = centre(k)
        along = (centre(k + 1)[2] - centre(k - 1)[2]).normalized()
        side = V((-along.y, along.x, 0)) * 0.0021
        row = []
        for offset, rise in ((side, -0.0004), (V(), 0.0017), (-side, -0.0004)):
            p = here + offset
            row.append(on(math.atan2(p.y, p.x), math.hypot(p.x, p.y), rise))
        rows.append(row)
    for one, two in zip(rows, rows[1:]):
        for j in range(2):
            f.face(LABEL_WHITE, [one[j + 1], two[j + 1], two[j], one[j]])


def donut(f):
    """Reads by: a fat ring with dripping icing."""
    f.condition(donut_ring, sag=0.0, mould=4, bruise=1, seed=31)
    f.option(TOPPING, "Sprinkles", _sprinkles, default=True, none="Plain glaze")
    f.option(TOPPING, "Drizzle", _drizzle)


# ===== Cheese ==================================================================================================
def _holed_face(f, corners, holes, depth=0.006):
    """A flat face with round dents: holes are (along, up, radius) measured from its first corner."""
    o = corners[0]
    ex = (corners[1] - o).normalized()
    normal = (corners[1] - o).cross(corners[2] - o).normalized()
    ey = normal.cross(ex)
    loops = [[V(((c - o).dot(ex), (c - o).dot(ey), 0)) for c in corners]]
    for hx, hy, r in holes:
        loops.append([V((hx + r * math.cos(-TAU * k / 7), hy + r * math.sin(-TAU * k / 7), 0)) for k in range(7)])
    every = [v for loop in loops for v in loop]

    def world(v):
        return o + ex * v.x + ey * v.y

    for tri in tessellate_polygon(loops):
        a, b, c = (every[i] for i in tri)
        if (b - a).cross(c - a).z < 0:
            b, c = c, b
        f.face(CHEESE, [world(a), world(b), world(c)])
    for loop, (hx, hy, _r) in zip(loops[1:], holes):
        centre = V((hx, hy, 0))
        floor = [world(centre + (v - centre) * 0.6) - normal * depth for v in loop]
        rim = [world(v) for v in loop]
        for k in range(7):
            j = (k + 1) % 7
            f.face(HOLE, [rim[j], rim[k], floor[k], floor[j]])
        f.face(HOLE, floor[::-1])


def _wedge(f):
    tip = V((-0.049, -0.004, 0))
    arc = [V((0.047 - 0.016 * (s * s), 0.045 * s, 0)) for s in (-1, -0.5, 0, 0.5, 1)]
    up = V((0, 0, 0.052))
    _holed_face(f, [tip, arc[0], arc[0] + up, tip + up], [(0.030, 0.022, 0.010), (0.062, 0.035, 0.0085), (0.073, 0.013, 0.0065), (0.050, 0.010, 0.0045)])
    _holed_face(f, [arc[-1], tip, tip + up, arc[-1] + up], [(0.020, 0.030, 0.007), (0.052, 0.018, 0.011), (0.078, 0.036, 0.006)])
    _holed_face(f, [tip + up] + [a + up for a in arc], [(0.052, 0.022, 0.008), (0.072, 0.048, 0.0095), (0.040, 0.009, 0.0045), (0.078, 0.016, 0.005)])
    for a, b in zip(arc, arc[1:]):
        f.face(RIND, [a, b, b + up, a + up])
    f.face(RIND, ([tip] + arc)[::-1])
    f.freckle("cheese_rind", 3, 0.006, 123, rise=(0.6, 1.0))


def cheese(f):
    """Reads by: a yellow wedge full of holes with an orange rind on the round end."""
    f.condition(_wedge, sag=0.08, mould=5, bruise=0, spore=BLUE_MOULD, seed=41)


# ===== Pie =====================================================================================================
def _flute(n, radius, z, amp, rise):
    out = []
    for k in range(n):
        s = 1 if k % 2 == 0 else -1
        r = radius + amp * s
        out.append(V((r * math.cos(TAU * k / n), r * math.sin(TAU * k / n), z + rise * s)))
    return out


def _strip(f, axis, offset, z, w=0.0085):
    half = math.sqrt(0.099 ** 2 - (abs(offset) + w) ** 2)
    poly = [(-half, offset - w), (half, offset - w), (half, offset + w), (-half, offset + w)]
    if axis:
        poly = [(offset - w, -half), (offset + w, -half), (offset + w, half), (offset - w, half)]
    f.prism(DOUGH, poly, z, z + 0.0055, side=CRUST)


def _pie(f):
    f.lathe(METAL, [(0, 0.088), (0.032, 0.109), (0.034, 0.120), (0.037, 0.120)], n=20)
    n = 36
    rim = [_flute(n, 0.110, 0.035, 0, 0), _flute(n, 0.114, 0.046, 0.0045, 0), _flute(n, 0.106, 0.057, 0.004, 0.0035),
           _flute(n, 0.095, 0.051, 0, 0), _flute(n, 0.093, 0.042, 0, 0)]
    f.loft(CRUST, rim, bottom=False, top=False)
    f.lathe(BERRY, [(0.036, 0.096), (0.0485, 0.096), (0.052, 0.060)], n=20, bottom=False)
    for off in (-0.062, -0.021, 0.021, 0.062):
        _strip(f, 0, off, 0.0515)
        _strip(f, 1, off, 0.0545)


def pie(f):
    """Reads by: a fluted crust round a lattice over red filling, in a flared tin."""
    f.condition(_pie, sag=0.15, mould=5, seed=51)


# ===== Cake ====================================================================================================
def _drips(f, colour, radius, z_top, lengths, turn=0.0):
    """An icing cap whose lower edge runs down the side here and there."""
    angles = [TAU * k / len(lengths) + turn for k in range(len(lengths))]

    def ring(r, zs):
        return [V((r * math.cos(t), r * math.sin(t), z)) for t, z in zip(angles, zs)]

    level = [z_top] * len(lengths)
    rings = [ring(radius - 0.001, [z_top - d - 0.002 for d in lengths]), ring(radius + 0.003, [z_top - d for d in lengths]),
             ring(radius + 0.004, [z + 0.001 for z in level]), ring(radius - 0.006, [z + 0.007 for z in level])]
    f.loft(colour, rings, bottom=False, top=True)


def _candle(f, at):
    f.lathe(YELLOW, [(0.190, 0.007), (0.232, 0.007)], n=4, at=at, bottom=False)
    f.lathe(AMBER, [(0.232, 0.002), (0.239, 0.007), (0.256, 0.0004)], n=4, at=at, top=False)


def _cake(f):
    f.lathe(METAL, [(0, 0.075), (0.010, 0.060), (0.018, 0.026), (0.036, 0.022), (0.044, 0.070), (0.048, 0.150), (0.058, 0.160)])
    f.lathe(WHITE, [(0.057, 0.120), (0.128, 0.120)], n=16)
    _drips(f, PINK, 0.120, 0.126, [0.012, 0.040, 0.012, 0.018, 0.012, 0.030, 0.010, 0.014, 0.046, 0.012, 0.020, 0.012, 0.034, 0.012])
    f.lathe(PINK, [(0.130, 0.078), (0.188, 0.078)], bottom=False, top=False)
    _drips(f, WHITE, 0.078, 0.186, [0.008, 0.028, 0.008, 0.036, 0.008, 0.010, 0.022, 0.008, 0.016, 0.008, 0.030, 0.010], turn=0.15)
    for k in range(8):
        a = TAU * k / 8
        f.lathe(PINK, [(0.056, 0.019), (0.066, 0.015), (0.072, 0.004)], n=4, at=(0.129 * math.cos(a), 0.129 * math.sin(a), 0), bottom=False, phase=a)
    f.ico(RED, (0, 0, 0.208), 0.021)
    f.tube(LEAF, [(0, 0, 0.222), (0.006, 0, 0.236), (0.018, 0, 0.242)], [0.0022, 0.002, 0.002], n=4)
    for k in range(5):
        a = TAU * k / 5 + 0.6
        _candle(f, (0.050 * math.cos(a), 0.050 * math.sin(a), 0))


def cake(f):
    """Reads by: two tiers with dripping icing on a stand, lit candles and a cherry."""
    f.condition(_cake, sag=0.14, mould=5, seed=61)


# ===== Roast turkey ============================================================================================
def _bird_section(x, hw, z0, z1, n=10):
    cz, hh = (z0 + z1) / 2, (z1 - z0) / 2
    out = []
    for k in range(n):
        t = TAU * k / n + math.pi / n
        c, s = math.cos(t), math.sin(t)
        out.append(V((x, math.copysign(hw * abs(c) ** 0.8, c), cz + math.copysign(hh * abs(s) ** 0.85, s))))
    return out


def _drumstick_up(f, side):
    f.ico(CRUST, (-0.045, side * 0.090, 0.065), 0.050, scale=(1.35, 0.8, 0.95), turn=side * 0.2)
    path = [(-0.040, side * 0.095, 0.060), (-0.082, side * 0.096, 0.086), (-0.118, side * 0.070, 0.125), (-0.142, side * 0.044, 0.158)]
    f.tube(CRUST, path, [0.030, 0.040, 0.024, 0.0115], n=7)
    end = V(path[-1])
    d = (end - V(path[-2])).normalized()
    f.tube(WHITE, [end - d * 0.004, end + d * 0.030], [0.0085, 0.0085], n=5, bottom=False)
    across = d.orthogonal().normalized()
    other = d.cross(across)
    rings = []
    for at, r in ((0.008, 0.011), (0.022, 0.024), (0.040, 0.015)):
        ring = []
        for k in range(8):
            reach = r if k % 2 == 0 else r * 0.66
            ring.append(end + d * at + (across * math.cos(TAU * k / 8) + other * math.sin(TAU * k / 8)) * reach)
        rings.append(ring)
    f.loft(WHITE, rings)


def _garnish(f):
    rng = Random(5)
    for k in range(9):
        a = TAU * k / 9 + 0.2
        c = V((0.172 * math.cos(a), 0.160 * math.sin(a), 0.0158))
        d = V((math.cos(a), math.sin(a), 0))
        s = V((-d.y, d.x, 0))
        tip = c + d * 0.040 + V((0, 0, 0.016))
        left, right, base = c + s * 0.030 + V((0, 0, 0.006)), c - s * 0.030 + V((0, 0, 0.006)), c - d * 0.030
        ridge = c + d * 0.004 + V((0, 0, 0.016))
        for tri in ((base, right, ridge), (right, tip, ridge), (tip, left, ridge), (left, base, ridge)):
            f.face(GREEN, list(tri))
        f.face(GREEN, [base, left, tip, right])
        if k % 3 == 0 and k:
            for j in range(2):
                q = c - d * 0.006 + s * (j - 0.5) * 0.020
                f.ico(BERRY, (q.x, q.y, 0.0275 + 0.008 * j), 0.011, turn=rng.uniform(0, 3))


def _turkey(f):
    with f.dish():
        f.lathe(METAL, [(0, 0.140), (0.010, 0.170), (0.024, 0.212), (0.030, 0.220), (0.027, 0.198), (0.016, 0.172)], n=16, sy=0.95)
    with f.moved(turn=128):                                  # legs to the front, turned a little so both show
        shape = [(-0.100, 0.040, 0.030, 0.085), (-0.075, 0.085, 0.018, 0.125), (-0.030, 0.110, 0.015, 0.158), (0.030, 0.112, 0.015, 0.172),
                 (0.085, 0.095, 0.018, 0.162), (0.125, 0.065, 0.025, 0.130), (0.147, 0.028, 0.040, 0.092)]
        f.loft(CRUST, [_bird_section(*s) for s in shape])
        for side in (-1, 1):
            _drumstick_up(f, side)
            f.tube(CRUST, [(0.092, side * 0.086, 0.082), (0.052, side * 0.122, 0.060), (0.012, side * 0.124, 0.036), (0.052, side * 0.128, 0.030)],
                   [0.024, 0.023, 0.014, 0.006], n=5)
    _garnish(f)


def turkey_roast(f):
    """Reads by: a golden domed breast and two drumsticks in the air with paper frills, on an oval platter."""
    f.condition(_turkey, sag=0.14, mould=5, seed=71)


# ===== Sandwich ================================================================================================
def _layer(f, colour, x0, x1, out, wave, crust):
    """One layer of a diagonal-cut half, standing on a short side: the cut side slopes up from the front."""
    front, back, peak = V((-0.045, 0)), V((0.045, 0)), V((0.045, 0.063))
    normal = V((-0.063, 0.09)).normalized()
    cut = []
    for i in range(7):
        p = front.lerp(peak, i / 6)
        bulge = out + (wave * (-1) ** i if 0 < i < 6 else 0)
        cut.append((p.x + normal.x * bulge, max(p.y + normal.y * bulge, 0.0)))
    poly = [(back.x, back.y)] + cut[::-1]                    # (y, z), counter-clockwise seen from +x
    lo = [V((x0, y, z)) for y, z in poly]
    hi = [V((x1, y, z)) for y, z in poly]
    n = len(poly)
    for k in range(n):
        f.face(CRUST if crust and k in (0, n - 1) else colour, [lo[k], lo[(k + 1) % n], hi[(k + 1) % n], hi[k]])
    for a, b, c in tessellate_polygon([[V((y, z, 0)) for y, z in poly]]):
        if (lo[b] - lo[a]).cross(lo[c] - lo[a]).x < 0:
            b, c = c, b
        f.face(colour, [hi[a], hi[b], hi[c]])
        f.face(colour, [lo[a], lo[c], lo[b]])


LAYERS = ((DOUGH, 0.0, 0.012, 0, 0), (GREEN, 0.0115, 0.017, 0.004, 0.0028), (MEAT, 0.0172, 0.027, 0.0015, 0.0015),
          (CHEESE, 0.027, 0.031, 0.0035, 0.001), (BERRY, 0.031, 0.037, 0.0008, 0.0008), (DOUGH, 0.037, 0.049, 0, 0))


def _sandwich(f):
    for at, turn in ((-0.055, 7), (0.006, -5)):
        with f.moved(at=(at + 0.0245, 0, 0), turn=turn):
            for colour, x0, x1, out, wave in LAYERS:
                _layer(f, colour, x0 - 0.0245, x1 - 0.0245, out, wave, colour == DOUGH)


def sandwich(f):
    """Reads by: two triangles side by side, their stripy overfilled cut sides to the front."""
    f.condition(_sandwich, sag=0.0, mould=4, seed=81)


# ===== Bread ===================================================================================================
LOAF = [(-0.036, 0), (0.036, 0), (0.040, 0.040), (0.050, 0.052), (0.046, 0.068), (0.028, 0.079), (0, 0.082), (-0.028, 0.079), (-0.046, 0.068),
        (-0.050, 0.052), (-0.040, 0.040)]


def _loaf_ring(x, s):
    return [V((x, y * s, z * s)) for y, z in LOAF]


def _slice(f, turn, lean, at):
    """A cut slice: the loaf's outline, crust round the edge and crumb faces."""
    with f.moved(at=at, turn=turn, tilt=lean):
        rings = [_loaf_ring(-0.006, 0.97), _loaf_ring(0.006, 0.97)]
        f.loft(CRUST, rings, bottom=False, top=False)
        f.face(DOUGH, rings[0][::-1])
        f.face(DOUGH, rings[1])


def _loaf(f):
    rings = [_loaf_ring(-0.118, 0.72), _loaf_ring(-0.108, 0.93), _loaf_ring(-0.06, 1.0), _loaf_ring(0.040, 1.0), _loaf_ring(0.100, 0.95),
             _loaf_ring(0.116, 0.74)]
    f.loft(CRUST, rings)
    for x in (-0.072, -0.022, 0.028, 0.076):
        f.tube(DOUGH, [(x - 0.010, -0.030, 0.0776), (x + 0.004, 0.0, 0.0814), (x + 0.018, 0.030, 0.0776)], [0.001, 0.0064, 0.001], n=4)
    f.freckle(SCORCH, 6, 0.011, 92, rise=(0.0, 0.6))
    f.freckle(LABEL_WHITE, 7, 0.0045, 93, rise=(0.8, 1.0))


def bread_loaf(f):
    """Reads by: a whole mushroom-topped loaf, slashed and dusted with flour."""
    f.condition(_loaf, sag=0.1, mould=5, seed=91)


def _slices(f):
    for x, lean, turn in ((-0.028, 8, -4), (-0.008, 18, 3), (0.014, 30, -2)):
        f.rest(lambda q, x=x, lean=lean, turn=turn: _slice(q, turn, lean, (x, 0, 0)))


def bread_slices(f):
    """Reads by: three slices with pale crumb and a brown crust, leaning on one another."""
    f.condition(_slices, sag=0.0, mould=4, seed=95)


def _baguette(f):
    ys = [-0.350, -0.335, -0.29, -0.18, -0.06, 0.06, 0.18, 0.29, 0.335, 0.350]
    radii = [0.006, 0.019, 0.029, 0.031, 0.032, 0.032, 0.031, 0.029, 0.019, 0.006]
    f.tube(CRUST, [(0, y, 0.030) for y in ys], radii, n=8)
    for y in (-0.24, -0.12, 0.0, 0.12, 0.24):
        path = [(-0.018, y - 0.045, 0.0545), (0, y, 0.0625), (0.018, y + 0.045, 0.0545)]
        f.tube(DOUGH, path, [0.002, 0.0095, 0.002], n=4)
    f.freckle(SCORCH, 8, 0.013, 102, rise=(0.0, 0.7))
    f.freckle(LABEL_WHITE, 7, 0.005, 103, rise=(0.6, 1.0))


def baguette(f):
    """Reads by: a very long golden stick with pale diagonal ears."""
    f.condition(_baguette, sag=0.1, mould=5, bruise=1, spore=BLUE_MOULD, seed=101)


# ===== Butter and cookies ======================================================================================
def _butter(f):
    f.prism(WHITE, [(-0.050, -0.025), (0.050, -0.025), (0.050, 0.025), (-0.050, 0.025)], 0, 0.002)
    for x, turn, flap in ((-0.047, 0, 30), (0.047, 180, 30)):
        with f.moved(at=(x, 0, 0.002), turn=turn, tilt=flap):
            f.two_sided(WHITE, [(-0.012, -0.024, 0), (0, -0.024, 0), (0, 0.024, 0), (-0.012, 0.024, 0)])
    f.box(YELLOW, (0, 0, 0.0215), (0.090, 0.040, 0.040), taper=0.94)
    f.box(WHITE, (0.012, 0, 0.0218), (0.036, 0.0424, 0.0418), taper=0.94)
    f.box(LABEL_RED, (0.012, -0.0209, 0.020), (0.026, 0.0024, 0.012))
    for x in (-0.030, -0.018):
        f.tube("golden", [(x - 0.004, -0.012, 0.0410), (x + 0.004, 0.012, 0.0410)], [0.0015, 0.0015], n=4)


def butter(f):
    """Reads by: a yellow block with two pats cut off it, on its opened paper."""
    f.condition(_butter, sag=0.15, mould=3, bruise=1, seed=111)


def _cookie(f, at, lean, seed):
    rng = Random(seed)
    with f.moved(at=at, tilt=lean):
        f.lathe(CRUST, [(-0.008, 0.030), (-0.002, 0.038), (0.005, 0.033), (0.007, 0.020)], n=8)
        for _ in range(4):
            a, r = rng.uniform(0, TAU), rng.uniform(0.004, 0.018)
            f.disc(DARK, (r * math.cos(a), r * math.sin(a), 0.0074), (0, 0, 1), 0.0062, n=5, lift=0.0006)


def cookie_jar(f):
    """Reads by: a bellied glass jar of chocolate chip cookies under a terracotta lid."""
    f.lathe(JAR_GLASS, [(0, 0.060), (0.012, 0.082), (0.060, 0.090), (0.140, 0.086), (0.165, 0.062), (0.178, 0.062)], top=False)
    for i in range(10):                                       # a pile from the floor of the jar, each cookie resting on the one below
        a, r = i * 2.4, 0.028 if i % 3 else 0.014
        _cookie(f, (r * math.cos(a), r * math.sin(a), 0.0085 + 0.0122 * i), 6 * (i % 3 - 1), i)
    f.lathe(TERRACOTTA, [(0.176, 0.070), (0.192, 0.072), (0.204, 0.050), (0.210, 0.018), (0.215, 0.016), (0.230, 0.022), (0.240, 0.004)])


# ===== Meat and fish ===========================================================================================
def _plate(f, colour, rx, ry, n=16):
    with f.dish():
        f.lathe(colour, [(0, 0.82), (0.006, 0.97), (0.010, 1.0), (0.008, 0.90), (0.005, 0.86)], n=n, sx=rx, sy=ry)


def _sprig(f, at, turn):
    with f.moved(at=at, turn=turn):
        f.tube(LEAF, [(-0.026, 0, 0.001), (0.022, 0, 0.0016)], [0.0012, 0.0008], n=3)
        for x in (-0.012, 0.0, 0.012, 0.022):
            for side in (-1, 1):
                f.leaf(LEAF, (x, 0, 0.0016), (x + 0.010, side * 0.008, 0.0018), 0.004, fold=0.1)


def _steak(f):
    _plate(f, WHITE, 0.090, 0.060)
    outline = [(-0.066, -0.010), (-0.050, -0.034), (-0.018, -0.040), (0.012, -0.030), (0.046, -0.036), (0.066, -0.012), (0.060, 0.020),
               (0.030, 0.040), (-0.012, 0.038), (-0.050, 0.026)]
    f.prism(MEAT, outline, 0.005, 0.020)
    f.prism(MEAT, [(x * 0.93, y * 0.9) for x, y in outline], 0.020, 0.023)
    f.tube(LABEL_WHITE, [(0.064, 0.010, 0.0175), (0.032, 0.041, 0.0175), (-0.012, 0.039, 0.0175), (-0.054, 0.024, 0.0175)], [0.003, 0.0068, 0.0068, 0.003], n=6)
    f.tube(CREAM, [(-0.016, 0.030, 0.0238), (0.018, 0.022, 0.0238), (0.048, 0.002, 0.0238)], [0.004, 0.0068, 0.004], n=6)
    f.tube(CREAM, [(0.016, 0.022, 0.0238), (0.004, -0.008, 0.0238)], [0.0062, 0.0035], n=6)
    for x in (-0.040, -0.014, 0.012, 0.038):
        with f.moved(at=(x, -0.004, 0.0233), turn=-35):
            f.box(DARK, (0, 0, 0), (0.007, 0.052, 0.0012))
    f.box(YELLOW, (-0.030, 0.004, 0.0272), (0.020, 0.020, 0.008), turn=20)
    _sprig(f, (0.030, -0.018, 0.0232), 30)
    f.freckle("horn_cream", 4, 0.0055, 122, rise=(0.7, 1.0))


def steak(f):
    """Reads by: a thick red-brown cut with a rim of fat and black grill stripes, butter melting on top, on a white plate."""
    f.condition(_steak, sag=0.12, mould=4, seed=121)


def _sausages(f):
    _plate(f, WHITE, 0.100, 0.050, n=20)
    for i, y in enumerate((-0.024, 0.001, 0.026)):
        xs = [-0.070, -0.062, -0.035, 0, 0.035, 0.062, 0.070]
        path = [(x, y + 1.6 * x * x - 0.004, 0.0185 + 0.0004 * i) for x in xs]
        f.tube(RUST, path, [0.004, 0.0100, 0.0125, 0.0125, 0.0125, 0.0100, 0.004], n=7)
        for x in (-0.028, 0.0, 0.028):
            with f.moved(at=(x, y + 1.6 * x * x - 0.004, 0.0308), turn=28):
                f.box(DARK, (0, 0, 0), (0.0045, 0.015, 0.0015))


def sausages(f):
    """Reads by: three curved browned links with sear marks side by side on a plate."""
    f.condition(_sausages, sag=0.08, mould=4, bruise=1, seed=131)


def _drumstick(f):
    xs = [-0.098, -0.090, -0.070, -0.040, -0.005, 0.030, 0.052]
    radii = [0.010, 0.028, 0.036, 0.035, 0.023, 0.013, 0.011]
    f.tube(CRUST, [(x, 0, 0.036) for x in xs], radii, n=9)
    f.tube(HORN, [(0.048, 0, 0.036), (0.086, 0, 0.037)], [0.0085, 0.0080], n=6)
    for y, z in ((-0.009, 0.033), (0.009, 0.041)):
        f.ico(HORN, (0.087, y, z), 0.011)
    f.freckle("rust_dark", 5, 0.009, 121)


def drumstick(f):
    """Reads by: a fat golden club of meat with a knuckled bone handle."""
    f.condition(_drumstick, sag=0.1, mould=4, bruise=1, seed=141)


def _fish_ring(x, hw, hz, cz=0.028):
    return [V((x, hw * math.cos(TAU * k / 8), cz + hz * math.sin(TAU * k / 8))) for k in range(8)]


def _fish(f):
    shape = [(-0.180, 0.004, 0.006), (-0.155, 0.022, 0.016), (-0.105, 0.040, 0.026), (-0.040, 0.044, 0.028), (0.040, 0.034, 0.023),
             (0.100, 0.018, 0.012), (0.122, 0.010, 0.007)]
    rings = [_fish_ring(x, w, h) for x, w, h in shape]
    skin = ("fabric_grey",) * 4 + (METAL, LABEL_WHITE, LABEL_WHITE, METAL)          # dark back, silver sides, pale belly
    f.loft(lambda _i, k: skin[k], rings)
    for hook in (0.040, -0.024):
        for y, order in ((0.0016, 1), (-0.0016, -1)):
            tail = [V((0.114, y, 0.028)), V((0.182, y * 0.3, 0.028 + hook)), V((0.158, y * 0.3, 0.028))]
            f.face(METAL, tail[::order if hook > 0 else -order])
    for x, h in ((-0.050, 0.054), (0.010, 0.050)):
        f.two_sided(METAL, [(x, 0, h), (x + 0.050, 0, h - 0.004), (x + 0.052, 0.006, h + 0.006)])
    for side in (-1, 1):
        f.disc(WHITE, (-0.146, side * 0.018, 0.0395), (-0.1, side * 0.5, 0.85), 0.0085, n=8, lift=0.0012)
        f.disc(BLACK, (-0.146, side * 0.018, 0.0395), (-0.1, side * 0.5, 0.85), 0.0045, n=8, lift=0.0024)
        f.tube(DARK, [(-0.122, side * 0.030, 0.043), (-0.112, side * 0.040, 0.030), (-0.118, side * 0.028, 0.012)], [0.001, 0.0022, 0.001], n=4)
    for row, z in enumerate((0.040, 0.030)):
        for i in range(5):
            x = -0.085 + 0.030 * i + 0.012 * row
            for side in (-1, 1):
                f.disc("metal_galv", (x, side * 0.0385 * (1.0 - abs(x + 0.04) * 2.2), z), (0, side, 0.45), 0.0062, n=5, lift=0.0012)


def fish(f):
    """Reads by: a silver-grey body lying flat, a forked tail and a round eye."""
    f.condition(_fish, sag=0.2, mould=4, bruise=2, seed=151)


# ===== Boxed meals =============================================================================================
def _round_slice(f, at, r, colour, n=8):
    f.lathe(colour, [(0, r), (0.0025, r * 0.92)], n=n, at=at, bottom=False)


def _pizza(f):
    f.lathe(CRUST, [(0.006, 0.150), (0.016, 0.152), (0.019, 0.138), (0.013, 0.128)], n=20, bottom=False, top=False)
    f.lathe(BARN, [(0.006, 0.130), (0.014, 0.128)], n=20, bottom=False)
    f.lathe(CHEESE, [(0.012, 0.114), (0.016, 0.110)], n=16, bottom=False)
    for x, y in ((0, 0), (0.060, 0.020), (-0.055, 0.035), (-0.030, -0.055), (0.042, -0.052), (0.010, 0.068), (-0.072, -0.018), (0.076, -0.022)):
        _round_slice(f, (x, y, 0.0155), 0.020, "barn_red")


def _tray_walls(f, half, h, colour):
    for s in (-1, 1):
        f.box(colour, (0, s * (half - 0.003), h / 2), (2 * half, 0.006, h))
        f.box(colour, (s * (half - 0.003), 0, h / 2), (0.006, 2 * half - 0.012, h))


def _box_base(f):
    f.box(BROWN, (0, 0, 0.003), (0.348, 0.348, 0.006))
    _tray_walls(f, 0.180, 0.034, BROWN)


def _box_shut(f):
    f.box(BROWN, (0, 0, 0.0375), (0.360, 0.360, 0.005))
    top = 0.040
    f.lathe(BARN, [(top, 0.128), (top + 0.0012, 0.128)], n=20, bottom=False)
    f.lathe(CRUST, [(top + 0.001, 0.104), (top + 0.0022, 0.104)], n=20, bottom=False)
    f.lathe(CHEESE, [(top + 0.002, 0.090), (top + 0.0032, 0.090)], n=20, bottom=False)
    for x, y in ((0, 0.010), (0.046, 0.030), (-0.048, 0.022), (-0.020, -0.048), (0.040, -0.040)):
        _round_slice(f, (x, y, top + 0.0028), 0.017, "barn_red")


def _box_open(f):
    _pizza(f)
    with f.moved(at=(0, 0.1785, 0.0332), roll=-100):           # the lid stands up behind, print inside
        f.box(BROWN, (0, -0.180, 0.0025), (0.360, 0.360, 0.005))
        f.lathe(BARN, [(-0.0012, 0.085), (0.0, 0.085)], n=16, at=(0, -0.180, 0), top=False)


def pizza_box(f):
    """Reads by: a flat square box with a pizza printed on the lid, or the lid up and the pizza showing."""
    _box_base(f)
    f.option("Box", "Closed", _box_shut, default=True)
    f.option("Box", "Open", _box_open)


def _tv_food(f):
    f.box(CRUST, (-0.042, -0.004, 0.0198), (0.072, 0.092, 0.018), turn=8, taper=0.8)
    for x, y in ((-0.058, -0.022), (-0.030, 0.018)):
        f.disc(BROWN, (x, y, 0.029), (0, 0, 1), 0.016, n=7)
    rng = Random(4)
    for i in range(9):
        x, y = 0.028 + 0.022 * (i % 3), 0.022 + 0.018 * (i // 3)
        f.box(ORANGE, (x, y, 0.0162), (0.013, 0.013, 0.012), turn=rng.uniform(0, 90))
    for i in range(9):
        x, y = 0.030 + 0.020 * (i % 3), -0.056 + 0.019 * (i // 3)
        f.ico(GREEN, (x, y, 0.0185), 0.0085)


def _tv_dinner(f):
    with f.dish():
        f.box(LABEL_BLUE, (0, 0, 0.0055), (0.188, 0.148, 0.011))
        for x, y, w, d in ((0, -0.077, 0.200, 0.006), (0, 0.077, 0.200, 0.006), (-0.097, 0, 0.006, 0.148), (0.097, 0, 0.006, 0.148)):
            f.box(LABEL_BLUE, (x, y, 0.015), (w, d, 0.030))
            f.box(METAL, (x, y, 0.0335), (w, d, 0.007))
        f.box(METAL, (0.010, 0, 0.0185), (0.004, 0.148, 0.015))
        f.box(METAL, (0.053, 0, 0.0183), (0.082, 0.004, 0.0146))
    _tv_food(f)


def tv_dinner(f):
    """Reads by: a tray split into compartments of meat, orange cubes and peas, with a foil rim."""
    f.condition(_tv_dinner, sag=0.05, mould=4, bruise=1, seed=161)


