"""Prepared food, bakery and dairy. Each function draws one model on a food_kit.Food; its docstring says what makes it read at 256 px."""
import math
from random import Random

from mathutils.geometry import tessellate_polygon

from mathutils import Matrix

from food_kit import (LABEL_RED, Food, SAUCE_CHEESE, KETCHUP, BEAN, CHILI, TOPPING, BARN, BERRY, BLACK, BLUE_MOULD, BROWN, CHEESE, CREAM, CRUST, DARK, DOUGH, GREEN, HORN, LABEL_BLUE, LABEL_WHITE, LEAF,
                      MEAT, METAL, ORANGE, PINK, RED, RUST, TAN, TAU, V, WHITE, WHITE_MOULD, YELLOW, GREEN_MOULD, _grow)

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
    """One square slice lying on the patty, its four corners folding down over the side."""
    rings = [[], [], []]                                      # flat on the patty, the shoulder, the edge
    for k in range(16):
        a = TAU * k / 16
        half = 0.047 / max(abs(math.cos(a)), abs(math.sin(a)))
        over = max(half - 0.049, 0.0)
        for ring, r, z in ((rings[0], 0.038, 0.0335), (rings[1], min(half - 0.003, 0.0520), 0.0334 - over * 0.12),
                           (rings[2], min(half, 0.0540), 0.0330 - over * 0.80)):
            turn = a + 0.39
            ring.append(V((r * math.cos(turn), r * math.sin(turn), z)))
    under = [[V((v.x * 0.975, v.y * 0.975, v.z - 0.0022)) for v in ring] for ring in rings]
    f.loft(YELLOW, under + rings[::-1])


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


def _zigzag(f, colour, fat=0.0028):
    path = []
    for i in range(21):
        x = -0.060 + 0.006 * i
        y = (0.0, 0.0058, 0.0, -0.0058)[i % 4]
        path.append((x, y, SAUSAGE_Z + _lift(x) + math.sqrt(0.0108 ** 2 - y * y)))
    f.tube(colour, path, [fat] * len(path), n=4)


def _ketchup(f):
    """A squeezed zigzag lying on the sausage from end to end."""
    path = []
    for i in range(25):
        x = -0.066 + 0.0055 * i
        y = (0.0, 0.0070, 0.0, -0.0070)[i % 4]
        path.append((x, y, SAUSAGE_Z + _lift(x) + math.sqrt(0.0106 ** 2 - y * y) + 0.0008))
    f.tube(KETCHUP, path, [0.0022] + [0.0034] * 23 + [0.0022], n=4)


def _drip(f, colour, top, out, drop, fat):
    """A thick run of sauce from `top`, leaning `out` in y and ending in a bead `drop` below."""
    x, y, z = top
    path = [(x, y - out, z), (x, y + out * 0.2, z - drop * 0.35), (x, y + out * 0.45, z - drop * 0.8), (x, y + out * 0.45, z - drop)]
    f.tube(colour, path, [fat, fat * 0.8, fat * 0.95, fat * 0.45], n=5)


# the top of bun and sausage across the hot dog: (y, height), which the cheese sauce lies on
POURED = ((-0.0213, 0.0354), (-0.0150, 0.0358), (-0.0110, 0.0350), (-0.0075, 0.0352), (-0.0040, 0.0366), (0.0, 0.0371), (0.0040, 0.0366),
          (0.0075, 0.0352), (0.0110, 0.0350), (0.0150, 0.0358), (0.0213, 0.0354))


def _cheese_pour(f):
    """A soft coat of cheese sauce a few millimetres thick over the sausage and both lips of the bun, wavy at its edge, with drips."""
    rings = []
    for i in range(17):
        x = -0.060 + 0.0075 * i
        ripple = math.sin(i * 1.7) + 0.5 * math.sin(i * 3.9)
        thin = 0.35 if i in (0, 16) else 1.0
        wide = 0.6 if i in (0, 16) else 1.0
        over = [(y * wide, z + 0.0028 * thin) for y, z in POURED]
        under = [(y * wide, z - 0.0016) for y, z in POURED]
        edges = [(side * 0.0224 * wide, 0.0314 - 0.0010 * ripple * side) for side in (-1, 1)]
        section = [edges[0], *over, edges[1], *under[::-1]]
        rings.append([V((x, y, z + _lift(x))) for y, z in section])
    f.loft(SAUCE_CHEESE, [r[::-1] for r in rings])
    for x, side, drop in ((-0.038, -1, 0.010), (-0.004, -1, 0.007), (0.030, -1, 0.012), (0.012, 1, 0.009)):
        top = 0.0325 + _lift(x)
        path = [(x, side * 0.0214, top), (x, side * 0.0223, top - drop * 0.5), (x, side * 0.0222, top - drop)]
        f.tube(SAUCE_CHEESE, path, [0.0034, 0.0027, 0.0033], n=6)
        f.ico(SAUCE_CHEESE, (x, side * 0.0222, top - drop - 0.001), 0.0034, scale=(1, 0.75, 1))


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


SHRIVELLED = "mould"                                          # the sausage's dull grey-green skin


def _sagged(x, s, y, z, slump):
    """A point of the gone-off bun's section: its outer wall pushed out by `bulge`, its end drooped by `droop`."""
    bulge, droop = slump
    low = 0.0 < z < 0.030 and abs(y) > 0.015                               # the outer walls
    wide = y * s * (bulge if low else 1.0)
    high = 0.017 + (z - 0.017) * s + _lift(x)
    up = high * (droop if z > 0 else 0.0) * (1.25 - 0.25 * bulge if low else 1.0)
    return V((x, wide, max(up, 1.2 * _lift(x) + (0.004 if droop < 1.0 else 0.0))))     # the ends curl up off the floor


def _split_bun(f):
    """The bun gone off: its lips still where they were, its walls sagged out in lumps below them, its ends drooped, the crust blotched."""
    section = [(-0.008, 0), (0.008, 0), (0.0175, 0.010), (0.022, 0.026), (0.0205, 0.034), (0.0145, 0.0345), (0.0045, 0.0145),
               (-0.0045, 0.0145), (-0.0145, 0.0345), (-0.0205, 0.034), (-0.022, 0.026), (-0.0175, 0.010)]
    rings = []
    for i, (x, s) in enumerate(((-0.069, 0.55), (-0.062, 0.86), (-0.045, 1), (-0.022, 1.02), (0, 1.02), (0.022, 1.02), (0.045, 1), (0.062, 0.86),
                                (0.069, 0.55))):
        bulge = (1.10, 1.34, 1.12, 1.42, 1.16, 1.30, 1.10, 1.36, 1.05)[i]
        droop = 0.55 if i in (0, 8) else 1.0
        rings.append([_sagged(x, s, y, z, (bulge, droop)) for y, z in section])
    f.loft(_stale_bun_skin, rings)


def _stale_bun_skin(i, k):
    """Small dark blotches scattered over a dried crust; the crumb in the opening turned brown."""
    if k in (5, 7):
        return "rust"
    return "fabric_brown" if (i * 3 + k * 5) % 9 == 0 else "tan"


def _rotten_frank(f):
    """Reads by: a sagging bun and a shrivelled grey-green sausage, pinched in places, its ends curled, under flat mould."""
    _split_bun(f)
    xs = (-0.078, -0.072, -0.058, -0.044, -0.030, -0.014, 0.0, 0.016, 0.030, 0.045, 0.058, 0.070, 0.076)
    radii = (0.0030, 0.0058, 0.0104, 0.0090, 0.0105, 0.0091, 0.0105, 0.0090, 0.0105, 0.0092, 0.0103, 0.0056, 0.0028)
    path = []
    for x, r in zip(xs, radii):
        bent = max(abs(x) - 0.062, 0.0)
        shrunk = 0.0105 - r if abs(x) < 0.062 else 0.0                     # thinner from underneath: the top stays where the toppings lie
        path.append((x, bent * (1.1 if x > 0 else -0.8), SAUSAGE_Z + _lift(x) + shrunk - bent * (0.9 if x < 0 else -0.5)))
    f.tube(lambda i, k: "rust_dark" if (i * 3 + k) % 11 == 0 else SHRIVELLED, path, radii, n=8)
    f.clumps(WHITE_MOULD[1], 2, 0.0040, 24, balls=3)
    _grow(f, 5, 2, WHITE_MOULD, 21)


def hot_dog(f):
    """Reads by: a sausage longer than the V-split bun it sits down in, with a topping along the top."""
    f.option("Condition", "Fresh", _frank, default=True)
    f.option("Condition", "Rotten", _rotten_frank)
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


def _slumped_ring(p):
    """A donut gone off: the crown the toppings lie on stays put, and under it one side sags out like a puddle while the other caves in."""
    weight = min(max((0.0408 - p.z) / 0.011, 0.0), 1.0)
    radius = math.hypot(p.x, p.y)
    if weight <= 0.0 or radius < 1e-6:
        return p
    a = math.atan2(p.y, p.x)
    lop = math.cos(a + 0.6)
    if radius > DONUT_R:
        out = radius + weight * (0.012 * lop - 0.005 + 0.0035 * math.sin(5 * a))
    else:
        out = radius - weight * (0.004 + 0.003 * math.sin(4 * a))
    return V((p.x * out / radius, p.y * out / radius, p.z * (1.0 - 0.5 * weight * max(lop, 0.0))))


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
    """Little rods half sunk in the icing."""
    under = Food()
    donut_ring(under)
    tree = under.tree()
    rng = Random(7)
    colours = (LABEL_WHITE, YELLOW)

    def on(x, y):
        return V((x, y, tree.ray_cast(V((x, y, 1.0)), V((0, 0, -1)))[0].z + 0.0002))

    for i in range(30):
        a = TAU * i / 30 + rng.uniform(-0.08, 0.08)
        r = DONUT_R + rng.choice((-0.006, 0.0, 0.007))
        x, y = r * math.cos(a), r * math.sin(a)
        t = rng.uniform(0, math.pi)
        dx, dy = math.cos(t) * 0.0036, math.sin(t) * 0.0036
        f.tube(colours[i % 2], [on(x - dx, y - dy), on(x + dx, y + dy)], [0.0012, 0.0012], n=4)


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
        _, _, here = centre(k)
        along = (centre(k + 1)[2] - centre(k - 1)[2]).normalized()
        side = V((-along.y, along.x, 0)) * 0.0021
        row = []
        for offset, rise in ((side, -0.0004), (V(), 0.0011), (-side, -0.0004)):
            p = here + offset
            row.append(on(math.atan2(p.y, p.x), math.hypot(p.x, p.y), rise))
        rows.append(row)
    for one, two in zip(rows, rows[1:]):
        for j in range(2):
            f.face(LABEL_WHITE, [one[j + 1], two[j + 1], two[j], one[j]])


def donut(f):
    """Reads by: a fat ring with dripping icing."""
    f.condition(donut_ring, blotch=-0.55, sag=0.0, mould=5, bruise=2, seed=31, shape=0.0, warp=_slumped_ring)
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


def _old_wedge(f):
    """The wedge gone off: slumped to uneven heights, sweating and darkened, its rind split, mould lying on it."""
    tip = V((-0.052, -0.006, 0))
    arc = [V((0.047 - 0.016 * (s * s), 0.047 * s, 0)) for s in (-1, -0.5, 0, 0.5, 1)]
    top_tip = V((-0.046, -0.004, 0.026))
    tops = [a * 0.93 + V((0.004, 0, z)) for a, z in zip(arc, (0.040, 0.030, 0.043, 0.047, 0.031))]
    middle = V((0.010, 0.002, 0.022))
    ring = [tip, *arc]
    crown = [top_tip, *tops]
    colours = ("fabric_mustard", "tan", "fabric_mustard", "fabric_mustard", "tan", "fabric_mustard")
    for i in range(6):
        j = (i + 1) % 6
        f.face(colours[i], [crown[i], crown[j], middle])
        if 0 < i < 5:                                         # the round end: the rind, split open in two places
            a, b, c, d = ring[i], ring[j], crown[j], crown[i]
            if i % 2:
                low, left, right = a.lerp(d, 0.3).lerp(b.lerp(c, 0.3), 0.55), d.lerp(c, 0.36), d.lerp(c, 0.64)
                for part in ([a, low, left, d], [a, b, low], [b, c, right, low]):
                    f.face(RIND, part)
                f.face("dark_brown", [low, right, left])
            else:
                f.face(RIND, [a, b, c, d])
        else:                                                 # the two flat sides
            f.face(colours[i], [ring[i], ring[j], crown[j]])
            f.face("fabric_mustard", [ring[i], crown[j], crown[i]])
    f.face("tan", ring[::-1])
    for at, r in (((-0.004, -0.028, 0.016), 0.0085), ((0.022, -0.034, 0.022), 0.0065), ((0.004, 0.028, 0.018), 0.0075)):
        f.spot("rust", at, r, dent=0.004)
    _grow(f, 5, 1, BLUE_MOULD, 41)


def cheese(f):
    """Reads by: a yellow wedge full of holes with an orange rind on the round end."""
    f.option("Condition", "Fresh", _wedge, default=True)
    f.option("Condition", "Rotten", _old_wedge)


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
    with f.dish():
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
    with f.dish():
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
    f.condition(_cake, sag=0.14, mould=5, seed=61, rigid=True)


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


def _toasted(f, spots):
    """Darker baked patches, colour in the crust itself: (x, y, half length) seen from above."""
    for x, y, r in spots:
        f.paint(SCORCH, [(x - r, y), (x - r * 0.4, y - r * 0.5), (x + r * 0.6, y - r * 0.4), (x + r, y + r * 0.1), (x + r * 0.2, y + r * 0.5)], "top")


def _loaf(f):
    rings = [_loaf_ring(-0.118, 0.72), _loaf_ring(-0.108, 0.93), _loaf_ring(-0.06, 1.0), _loaf_ring(0.040, 1.0), _loaf_ring(0.100, 0.95),
             _loaf_ring(0.116, 0.74)]
    f.loft(CRUST, rings)
    for x in (-0.072, -0.022, 0.028, 0.076):
        f.paint(DOUGH, [(x - 0.013, -0.030), (x - 0.005, -0.031), (x + 0.020, 0.030), (x + 0.012, 0.031)], "top")   # the slashes opened in the oven
    _toasted(f, ((-0.046, 0.012, 0.012), (0.052, -0.014, 0.010)))
    f.freckle(LABEL_WHITE, 7, 0.0045, 93, rise=(0.8, 1.0))


def bread_loaf(f):
    """Reads by: a whole mushroom-topped loaf, slashed and dusted with flour."""
    f.condition(_loaf, sag=0.1, mould=5, seed=91)


def _slices(f):
    for x, lean, turn in ((-0.028, 8, -4), (-0.008, 18, 3), (0.014, 30, -2)):
        f.rest(lambda q, x=x, lean=lean, turn=turn: _slice(q, turn, lean, (x, 0, 0)))


def _curled_slice(f, turn, lean, at, seed):
    """A stale slice: shrunken, its corners curled away from the flat, the crumb gone grey and brown in patches."""
    rng = Random(seed)

    def curl(x, y, z):
        away = (y / 0.05) ** 2 + ((z - 0.042) / 0.045) ** 2
        return V((x * 0.8 + 0.015 * away, y * 0.9, z * 0.9))

    with f.moved(at=at, turn=turn, tilt=lean):
        sides = [[curl(x, y * 0.97, z * 0.97) for y, z in LOAF] for x in (-0.006, 0.006)]
        f.loft(lambda _i, k: "dirt" if k % 3 == 0 else BROWN, sides, bottom=False, top=False)
        for x, way in ((-0.006, -1), (0.006, 1)):
            edge = [curl(x, y * 0.97, z * 0.97) for y, z in LOAF]
            inner = [curl(x, y * 0.5, 0.042 + (z - 0.042) * 0.5) for y, z in LOAF]
            heart = curl(x, 0.0, 0.042)
            for k in range(len(LOAF)):
                j = (k + 1) % len(LOAF)
                for pts in ((edge[k], edge[j], inner[j]), (edge[k], inner[j], inner[k]), (inner[k], inner[j], heart)):
                    f.face(rng.choice((TAN, TAN, TAN, "fabric_grey", "mould", BROWN)), pts[::way])


def _stale_slices(f):
    for i, (x, lean, turn) in enumerate(((-0.030, 10, -9), (-0.006, 20, 7), (0.018, 34, -5))):
        f.rest(lambda q, x=x, lean=lean, turn=turn, i=i: _curled_slice(q, turn, lean, (x, 0, 0), 96 + i))
    f.clumps(WHITE_MOULD[0], 3, 0.0066, 97)
    f.clumps(WHITE_MOULD[1], 3, 0.0060, 98)


def bread_slices(f):
    """Reads by: three slices with pale crumb and a brown crust, leaning on one another."""
    f.option("Condition", "Fresh", _slices, default=True)
    f.option("Condition", "Rotten", _stale_slices)


BAGUETTE = ((-0.350, 0.006), (-0.335, 0.019), (-0.29, 0.029), (-0.18, 0.031), (0.0, 0.032), (0.18, 0.031), (0.29, 0.029), (0.335, 0.019),
            (0.350, 0.006))
SLASHES = (-0.20, -0.10, 0.0, 0.10, 0.20)


def _thick(y):
    for (y0, r0), (y1, r1) in zip(BAGUETTE, BAGUETTE[1:]):
        if y0 <= y <= y1:
            return r0 + (r1 - r0) * (y - y0) / (y1 - y0)
    return BAGUETTE[-1][1]


def _baguette(f):
    """A long loaf whose slanting slashes are cut down into the crust and have opened pale."""
    cuts = []                                                 # (station along the loaf, how deep, whether the band from it is open crumb)
    for y in SLASHES:
        cuts += [(y - 0.020, 0.0, False), (y - 0.013, -0.0012, True), (y, 0.0055, True), (y + 0.013, -0.0012, False), (y + 0.020, 0.0, False)]
    stations = [(y, 0.0, False) for y, _ in BAGUETTE if not any(abs(y - s) < 0.03 for s in SLASHES)] + cuts
    stations.sort()
    n, rings = 16, []
    for y, deep, _ in stations:
        ring = []
        for k in range(n):
            a = TAU * k / n
            r = _thick(y) - (deep * math.sin(a) if math.sin(a) > 0.5 else 0.0)
            x = r * math.cos(a)
            ring.append(V((x, y + 1.3 * x, 0.030 - r * math.sin(a) * -1.0)))
        rings.append(ring[::-1])
    f.loft(lambda i, k: DOUGH if stations[i][2] and math.sin(TAU * (n - 1.5 - k) / n) > 0.6 else CRUST, rings)


def _browned_baguette(f):
    _baguette(f)
    ends = sorted((SLASHES[0] - 0.045, SLASHES[-1] + 0.045))
    _toasted(f, ((0.0, ends[0], 0.011), (0.0, ends[1], 0.011)))


def _stale_skin(i, k):
    if (i * 7 + k) % 9 == 0:
        return "tan"
    return "dead_wood" if (i + k // 3) % 4 == 0 else "fabric_brown"


def _stale_ring(y, r, centre, torn):
    """One ring of the old loaf round station `y`, ragged where `torn`."""
    ring = []
    for k in range(10):
        a = TAU * k / 10
        ragged = 0.011 * ((k * 3) % 4 - 1.5) if torn else 0.0
        ring.append(centre(V((r * math.cos(a), y + ragged, r * 0.92 * math.sin(a)))))
    return ring[::-1]


def _stale_end(f, ring, torn, flip):
    """Closes an end of the loaf: pale dry crumb where it snapped, crust otherwise."""
    middle = sum(ring, V()) / len(ring)
    for k in range(len(ring)):
        tri = [ring[k], ring[(k + 1) % len(ring)], middle]
        crumb = "tan" if k % 3 else "straw"
        f.face(crumb if torn else _stale_skin(0, k), tri[::-1] if flip else tri)


def _stale_length(f, ys, centre, wrinkle, jag_at):
    """A run of the old loaf through stations `ys`, its end at station `jag_at` torn ragged and dry."""
    rings = [_stale_ring(y, _thick(y) * wrinkle[i % len(wrinkle)], centre, i == jag_at) for i, y in enumerate(ys)]
    f.loft(_stale_skin, rings, bottom=False, top=False)
    _stale_end(f, rings[0], jag_at == 0, True)
    _stale_end(f, rings[-1], jag_at != 0, False)


def _stale_baguette(f):
    """The loaf gone stale: sagged into a crooked bend, its ends lifting, one end snapped and hanging off at an angle."""
    fresh = Food()
    _browned_baguette(fresh)
    f.rest(_stale_loaf, floor=min(p.z for p in fresh.points()))                  # where the fresh loaf stands is the floor


def _stale_loaf(f):
    def bend(p):
        along = p.y / 0.35
        return V((p.x + 0.050 * along * along - 0.020, p.y, p.z + 0.030 + 0.034 * max(-along, 0.0) ** 2))

    main = (-0.350, -0.335, -0.29, -0.23, -0.17, -0.11, -0.05, 0.01, 0.07, 0.13, 0.20)
    _stale_length(f, main, bend, (1.0, 0.92, 1.04, 0.84, 1.0, 0.86, 0.98), len(main) - 1)
    pivot = bend(V((0, 0.190, 0)))
    turn = Matrix.Rotation(math.radians(-48), 3, "Z")

    def hang(p):
        out = turn @ V((p.x, p.y - 0.193, p.z))
        drop = min(max((p.y - 0.19) / 0.12, 0.0), 1.0)
        return V((pivot.x + out.x + 0.006, pivot.y + out.y, pivot.z * (1 - drop) + 0.026 * drop + out.z))

    _stale_length(f, (0.197, 0.24, 0.29, 0.335, 0.350), hang, (1.0, 0.88, 0.96, 0.9, 0.9), 0)
    _grow(f, 6, 2, BLUE_MOULD, 101)


def baguette(f):
    """Reads by: a very long golden stick with pale diagonal ears."""
    f.option("Condition", "Fresh", _browned_baguette, default=True)
    f.option("Condition", "Rotten", _stale_baguette)


# ===== Butter and cookies ======================================================================================
def _butter(f):
    f.prism(WHITE, [(-0.050, -0.025), (0.050, -0.025), (0.050, 0.025), (-0.050, 0.025)], 0, 0.002)
    for x, turn, flap in ((-0.047, 0, 30), (0.047, 180, 30)):
        with f.moved(at=(x, 0, 0.002), turn=turn, tilt=flap):
            f.two_sided(WHITE, [(-0.012, -0.024, 0), (0, -0.024, 0), (0, 0.024, 0), (-0.012, 0.024, 0)])
    f.box(YELLOW, (0, 0, 0.0215), (0.090, 0.040, 0.040), taper=0.94)
    f.box(WHITE, (0.012, 0, 0.0218), (0.036, 0.0424, 0.0418), taper=0.94)
    f.decal(LABEL_RED, [(-0.001, 0.014), (0.025, 0.014), (0.025, 0.026), (-0.001, 0.026)])
    for x in (-0.030, -0.018):
        f.tube("golden", [(x - 0.004, -0.012, 0.0410), (x + 0.004, 0.012, 0.0410)], [0.0015, 0.0015], n=4)


def _old_butter(f):
    """The block gone rancid: slumped and leaning in a few broad planes on its paper, dark and yellowed, with mould."""
    f.prism("tan", [(-0.054, -0.028), (0.052, -0.030), (0.056, 0.027), (-0.050, 0.030)], 0, 0.002)
    for x, turn, flap in ((-0.050, 6, 14), (0.052, 184, 48)):
        with f.moved(at=(x, 0, 0.002), turn=turn, tilt=flap):
            f.two_sided("tan", [(-0.012, -0.024, 0), (0, -0.024, 0), (0, 0.024, 0), (-0.012, 0.024, 0)])
    base = [V(p) for p in ((-0.049, -0.024, 0.0015), (0.004, -0.028, 0.0015), (0.047, -0.022, 0.0015), (0.049, 0.022, 0.0015),
                           (0.000, 0.025, 0.0015), (-0.046, 0.023, 0.0015))]
    top = [V(p) for p in ((-0.042, -0.012, 0.036), (0.006, -0.016, 0.022), (0.040, -0.010, 0.029), (0.044, 0.024, 0.026),
                          (0.002, 0.020, 0.019), (-0.041, 0.022, 0.033))]
    colours = ("fabric_mustard", "golden", "fabric_mustard", "golden", "fabric_mustard", "golden")
    for i in range(6):
        j = (i + 1) % 6
        f.face(colours[i], [base[i], base[j], top[j]])
        f.face(colours[(i + 3) % 6], [base[i], top[j], top[i]])
    for i in ((0, 1, 4), (0, 4, 5), (1, 2, 3), (1, 3, 4)):
        f.face("fabric_mustard" if i[0] == 0 else "golden", [top[k] for k in i])
    f.face("tan", base[::-1])
    _grow(f, 4, 2, GREEN_MOULD, 111)


def butter(f):
    """Reads by: a yellow block with two pats cut off it, on its opened paper."""
    f.option("Condition", "Fresh", _butter, default=True)
    f.option("Condition", "Rotten", _old_butter)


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
        _cookie(f, (r * math.cos(a), r * math.sin(a), 0.0135 + 0.0117 * i), 6 * (i % 3 - 1), i)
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
    for streak in (((-0.050, -0.008), (-0.026, 0.002), (-0.026, 0.006)), ((-0.022, 0.014), (0.010, 0.006), (0.012, 0.010)),
                   ((0.004, -0.016), (0.034, -0.010), (0.032, -0.006)), ((0.030, 0.010), (0.050, -0.004), (0.050, 0.000)),
                   ((-0.040, -0.022), (-0.014, -0.030), (-0.016, -0.025))):
        f.paint(CREAM, list(streak), "top")                   # marbling is in the meat, not on it
    _sprig(f, (0.030, -0.018, 0.0222), 30)


def steak(f):
    """Reads by: a thick raw red cut marbled with fat, a rim of fat down one side and a sprig of herb, on a white plate."""
    f.condition(_steak, sag=0.12, mould=4, seed=121)


def _sausages(f):
    _plate(f, WHITE, 0.100, 0.050, n=20)
    for i, y in enumerate((-0.024, 0.001, 0.026)):
        xs = [-0.070, -0.062, -0.035, 0, 0.035, 0.062, 0.070]
        path = [(x, y + 1.6 * x * x - 0.004, 0.0170 + 0.0002 * i) for x in xs]
        f.tube(RUST, path, [0.004, 0.0100, 0.0125, 0.0125, 0.0125, 0.0100, 0.004], n=8)
        for x in (-0.028, 0.0, 0.028):                        # sear marks: browned skin, flush
            at = y + 1.6 * x * x - 0.004
            f.paint(DARK, [(x - 0.006, at - 0.009), (x - 0.001, at - 0.009), (x + 0.006, at + 0.009), (x + 0.001, at + 0.009)], "top")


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


DARK_SKIN = "fabric_grey"


def _fish_ring(x, deep, thick, cz=0.0165):
    """A cross-section of a fish lying on its side: `deep` across (back to belly), `thick` up and down."""
    return [V((x, deep * math.cos(TAU * k / 10), cz + thick * math.sin(TAU * k / 10))) for k in range(10)]


def _fish(f):
    """A whole fish lying flat on its side: back towards +y, belly towards -y, the tail and fins in the same plane."""
    shape = [(-0.180, 0.004, 0.005), (-0.155, 0.024, 0.010), (-0.105, 0.047, 0.0155), (-0.040, 0.055, 0.0165), (0.040, 0.043, 0.0135),
             (0.100, 0.020, 0.0085), (0.122, 0.012, 0.0055)]
    rings = [_fish_ring(x, deep, thick) for x, deep, thick in shape]
    skin = (DARK_SKIN, DARK_SKIN, METAL, LABEL_WHITE, LABEL_WHITE, LABEL_WHITE, LABEL_WHITE, METAL, DARK_SKIN, DARK_SKIN)
    f.loft(lambda _i, k: skin[k], rings)
    for hook in (0.042, -0.042):
        f.two_sided(METAL, [(0.116, 0.0, 0.0165), (0.182, hook, 0.0165), (0.152, 0.0, 0.0168)][::1 if hook < 0 else -1])
    for x, side, out in ((-0.050, 1, 0.078), (-0.010, -1, 0.074)):
        root = 0.040 * side
        f.two_sided(METAL, [(x, root, 0.0165), (x + 0.052, root * 0.8, 0.0165), (x + 0.050, out * side, 0.0165)][::side])
    f.disc(WHITE, (-0.140, 0.008, 0.028), (-0.1, 0.1, 1), 0.0095, n=8, lift=0.0006)
    f.disc(BLACK, (-0.140, 0.008, 0.028), (-0.1, 0.1, 1), 0.0048, n=8, lift=0.0014)
    f.paint(DARK_SKIN, [(-0.116, 0.034), (-0.112, 0.034), (-0.100, 0.004), (-0.112, -0.030), (-0.116, -0.030), (-0.104, 0.004)][:3], "top")
    for x, y in ((-0.075, 0.012), (-0.045, 0.024), (-0.015, 0.010), (0.015, 0.020), (-0.060, -0.010), (-0.030, -0.002), (0.040, 0.004)):
        f.paint("metal_galv", [(x - 0.007, y), (x, y - 0.006), (x + 0.007, y), (x, y + 0.006)], "top")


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
    f.box(BROWN, (0, 0, 0.0364), (0.360, 0.360, 0.005))
    for colour, r in ((BARN, 0.128), (CRUST, 0.104), (CHEESE, 0.090)):        # the picture printed on the lid
        f.paint(colour, [(r * math.cos(TAU * k / 20), r * math.sin(TAU * k / 20)) for k in range(20)], "top")
    for x, y in ((0, 0.010), (0.046, 0.030), (-0.048, 0.022), (-0.020, -0.048), (0.040, -0.040)):
        f.paint("barn_red", [(x + 0.017 * math.cos(TAU * k / 8), y + 0.017 * math.sin(TAU * k / 8)) for k in range(8)], "top")


def _box_open(f):
    _pizza(f)
    with f.moved(at=(0, 0.1785, 0.0332), roll=-100):           # the lid stands up behind, print inside
        f.box(BROWN, (0, -0.180, 0.0025), (0.360, 0.360, 0.005))
        f.lathe(BARN, [(-0.0006, 0.085), (0.0003, 0.085)], n=16, at=(0, -0.180, 0), top=False)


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


