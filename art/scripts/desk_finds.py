"""Small collectibles for a desk or a shelf: a snow globe, nesting dolls, a model rocket, a ship in a bottle, a geode and a toy dinosaur
(docs/assets/briefs/desk-decor.md, with each one's parts and sizes).

Run through tools/build_site_assets.py, group "desk_finds".
"""

from math import asin, cos, pi, radians, sin, sqrt
from pathlib import Path
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import decor_shapes as shapes
import desk_lib as desk
import fresh_inlay as inlay
import fresh_lib as lib
from desk_lib import Vector, polar, thorn
from fresh_lib import Prop, lathe, prism, sweep

RED, WHITE, BLACK, YELLOW, BLUE, TEAL, PINE = "label_red", "enamel_white", "black", "paint_yellow", "book_blue", "trailer_teal", "pine"
STEEL, BRASS, OAK, WALNUT, GLASS, SKIN = "metal_galv", "gold", "wood_light", "wood_dark", "clear_glass", "skin_pale"
ROCK, VIOLET, LILAC, CANVAS, GREEN = "rock", "grape_purple", "alien_violet", "linen", "apple_green"
DARK = "dark_brown"

PIECES, piece = lib.registry()


# ===== Snow globe ===================================================================================================
@piece("SnowGlobe")
def snow_globe():
    """A snow globe: a red cabin with a lit window and two snowy pines on a white mound, flakes in the water, a turned wooden foot."""
    p = Prop("GD_SnowGlobe_01")
    lathe(p, WALNUT, [(0.0, 0.041), (0.008, 0.043), (0.014, 0.038), (0.026, 0.0345), (0.032, 0.036), (0.034, 0.033)], n=12)
    lathe(p, BRASS, [(0.0165, 0.0385), (0.0175, 0.0395), (0.0215, 0.0382), (0.0225, 0.037)], n=12)
    radius, mid = 0.045, 0.07
    levels = (-52, -24, 0, 24, 48, 70)
    lathe(p, GLASS, [(mid + radius * sin(radians(a)), radius * cos(radians(a))) for a in levels], n=12)
    ground = 0.043
    lathe(p, WHITE, [(0.0335, 0.0262), (0.041, 0.0305), (0.0475, 0.022), (0.05, 0.01)], n=10)
    x, y, z = -0.008, -0.002, ground + 0.002
    lib.block(p, RED, (x - 0.0115, y - 0.009, z), (x + 0.0115, y + 0.009, z + 0.0175))
    shapes.paint(p, RED, [("glow_warm", inlay.rect(x + 0.0015, z + 0.0085, x + 0.0085, z + 0.0145)), (WALNUT, inlay.rect(x - 0.008, z + 0.0035, x - 0.0025, z + 0.0145))])
    gable = [(x - 0.0113, z + 0.0172), (x + 0.0113, z + 0.0172), (x, z + 0.0285)]
    prism(p, RED, gable, y - 0.0088, y + 0.0088, plane="y")
    for side in (-1, 1):
        a, b = (x + side * 0.0148, z + 0.0148), (x - side * 0.0012, z + 0.0305)
        prism(p, WHITE, [a, b, (b[0], b[1] + 0.0042), (a[0], a[1] + 0.0042)], y - 0.0115 - 0.0004 * side, y + 0.0115 + 0.0004 * side, plane="y")
    lib.block(p, ROCK, (x + 0.004, y + 0.001, z + 0.022), (x + 0.0085, y + 0.0055, z + 0.0365))
    for px, py, size in ((0.0165, 0.006, 1.0), (0.011, 0.0175, 1.25), (-0.0215, 0.011, 0.85)):
        _pine(p, px, py, ground - 0.001, size)
    # the scatter of a fixed seed, nothing secret
    rng = random.Random(3)  # NOSONAR
    for k in range(16):
        share = 0.95 - 1.15 * k / 15
        # the scatter of a fixed seed, nothing secret
        spread = sqrt(1.0 - share * share) * rng.uniform(0.55, 0.85) * radius  # NOSONAR
        at = polar(137.5 * k, spread, mid + 0.01 + share * radius * 0.72)
        thorn(p, WHITE, at, (0.3, 0.2, 1.0), 0.0028, 0.0016)
    return p


def _pine(p, x, y, z, size):
    """A little fir: a stub of trunk and two tiers, each with snow on its point."""
    lathe(p, WALNUT, [(z, 0.0016 * size), (z + 0.006 * size, 0.0016 * size)], centre=(x, y), n=4)
    for low, r, high in ((0.005, 0.0085, 0.02), (0.014, 0.0065, 0.0295)):
        lathe(p, PINE, [(z + low * size, r * size), (z + (low * 0.45 + high * 0.55) * size, r * 0.5 * size)], centre=(x, y), n=6)
        lathe(p, WHITE, [(z + (low * 0.47 + high * 0.53) * size, r * 0.58 * size), (z + high * size, 0.0003)], centre=(x, y), n=6)


# ===== Nesting dolls ================================================================================================
@piece("NestingDolls")
def nesting_dolls():
    """Three nesting dolls in a row from tall to small, in different scarves: painted face, blond hair, a shawl and an apron with a flower."""
    p = Prop("GD_NestingDolls_01")
    plan = ((-0.06, 0.012, 0.11, RED, YELLOW), (0.008, 0.0, 0.085, TEAL, "fabric_pink"), (0.064, -0.008, 0.064, BLUE, "food_orange"))
    for x, y, height, scarf, apron in plan:
        _doll(p, x, y, height, scarf, apron)
    return desk.centred(p)


def _doll(p, x, y, h, scarf, apron):
    """One doll `h` tall: a turned body with its paint cut into it and the seam where it opens."""
    shape = ((0.0, 0.2), (0.03, 0.225), (0.24, 0.262), (0.46, 0.2425), (0.62, 0.16), (0.78, 0.183), (0.92, 0.14), (1.0, 0.03))
    body = [(z * h, r * h) for z, r in shape]
    lathe(p, apron, body[:4], centre=(x, y), n=10, phase=pi / 10)
    lathe(p, scarf, body[3:], centre=(x, y), n=10, phase=pi / 10)
    front = y - 0.05 * h

    def near(c, left=x - 0.3 * h, right=x + 0.3 * h):
        return left < c.x < right and c.y < front
    face = [(x + u * h, v * h) for u, v in inlay.regular(6, 0.11, 0.0, 0.775, turn=30.0)]
    shapes.paint(p, scarf, [(SKIN, face)], where=near)
    hair = [[(x + s * u * h, v * h) for u, v in ((0.0, 0.89), (0.0, 0.85), (0.1, 0.8), (0.1, 0.83))] for s in (-1, 1)]
    marks = [("hair_blond", half) for half in hair]
    marks += [(BLACK, inlay.regular(4, 0.0155 * h, x + s * 0.038 * h, 0.782 * h)) for s in (-1, 1)]
    marks += [(RED, inlay.rect(x - 0.022 * h, 0.717 * h, x + 0.022 * h, 0.732 * h))]
    shapes.paint(p, SKIN, marks, where=near)
    shapes.paint(p, apron, [(WHITE, [(x + u * h, v * h) for u, v in inlay.regular(6, 0.13, 0.0, 0.25, turn=30.0)])], where=near)
    petals = [(scarf, inlay.regular(4, 0.036 * h, x + 0.052 * h * cos(radians(a)), (0.25 + 0.052 * sin(radians(a))) * h)) for a in (90, 210, 330)]
    shapes.paint(p, WHITE, petals, where=near)


# ===== Model rocket =================================================================================================
@piece("ModelRocket")
def model_rocket():
    """A storybook rocket in white and red standing on its three fins on a wooden base, with a brass porthole."""
    p = Prop("GD_ModelRocket_01")
    lathe(p, WALNUT, [(0.0, 0.053), (0.004, 0.055), (0.014, 0.051), (0.016, 0.046)], n=12)
    foot = 0.016
    hull = ((0.046, 0.0165), (0.06, 0.0225), (0.1, 0.0285), (0.135, 0.027), (0.165, 0.0205))
    lathe(p, WHITE, [(foot + z, r) for z, r in hull], n=12, phase=pi / 12)
    lathe(p, RED, [(foot + 0.1649, 0.0207), (foot + 0.19, 0.0115), (foot + 0.205, 0.0045), (foot + 0.226, 0.001)], n=12, phase=pi / 12)
    lathe(p, STEEL, [(foot + 0.03, 0.0155), (foot + 0.0465, 0.0105)], n=10)
    shapes.paint(p, WHITE, [(RED, inlay.rect(-0.04, foot + 0.07, 0.04, foot + 0.079))])
    for turn in (120, 240):
        a = radians(turn)
        shapes.paint(p, WHITE, [(RED, inlay.rect(-0.04, foot + 0.07, 0.04, foot + 0.079))], view=(sin(a), -cos(a), 0))
    lathe(p, BRASS, [(-0.0265, 0.0115), (-0.0305, 0.0105)], centre=(0.0, foot + 0.122), axis="y", n=10)
    lathe(p, "tile_blue", [(-0.0303, 0.0078), (-0.0312, 0.0072)], centre=(0.0, foot + 0.122), axis="y", n=10)
    for bearing in (90, 210, 330):
        out = polar(bearing, 1.0)
        side = Vector((-out.y, out.x, 0.0))
        fin = [(0.02, foot + 0.096), (0.034, foot + 0.086), (0.05, foot + 0.05), (0.052, foot - 0.001), (0.043, foot - 0.001), (0.036, foot + 0.03), (0.017, foot + 0.048)]
        lib.skin(p, RED, [[out * r + side * w + Vector((0.0, 0.0, z)) for r, z in fin] for w in (-0.0022, 0.0022)])
    return p


# ===== Ship in a bottle =============================================================================================
@piece("ShipInBottle")
def ship_in_bottle():
    """A two-masted ship on a painted sea inside a corked bottle lying on a wooden cradle, its neck to the right."""
    p = Prop("GD_ShipInBottle_01")
    mid, r = 0.056, 0.042
    outline = ((-0.125, 0.03), (-0.12, 0.039), (-0.108, r), (0.045, r), (0.066, 0.034), (0.082, 0.0165), (0.128, 0.0145), (0.129, 0.0175), (0.138, 0.0175))
    lathe(p, GLASS, outline, centre=(0.0, mid), axis="x", n=12, phase=pi / 12)
    lathe(p, "golden", [(0.112, 0.0115), (0.137, 0.0128), (0.15, 0.0138)], centre=(0.0, mid), axis="x", n=8)
    for x in (-0.085, 0.035):
        top = [(-0.046, 0.05), (-0.0405, 0.05), (-0.033, 0.0305), (-0.012, 0.0165), (0.012, 0.0165), (0.033, 0.0305), (0.0405, 0.05), (0.046, 0.05)]
        prism(p, WALNUT, top + [(0.046, 0.0), (-0.046, 0.0)], x - 0.006, x + 0.006, plane="x")
    for y in (-0.03, 0.03):
        lib.block(p, WALNUT, (-0.08, y - 0.006, 0.002), (0.03, y + 0.006, 0.011))
    _sea(p, mid, r - 0.0022)
    _ship(p, mid - 0.0165)
    return desk.centred(p)


def _sea(p, mid, r):
    """The putty sea: the bottom of the bottle filled to a rippled level."""
    level = -0.0165
    wave = [(-0.116, 0.0), (-0.09, 0.0022), (-0.06, -0.0008), (-0.03, 0.002), (0.0, -0.0008), (0.025, 0.002), (0.045, 0.0)]
    rows = []
    for k, (x, rise) in enumerate(wave):
        h = level + rise
        reach = r if 0 < k < len(wave) - 1 else r * 0.93
        start = pi + asin(-h / reach)
        end = 2 * pi - asin(-h / reach)
        rows.append([(x, reach * cos(start + (end - start) * j / 6), mid + reach * sin(start + (end - start) * j / 6)) for j in range(7)])
    lib.skin(p, "truck_blue", rows)


def _ship(p, water):
    """The ship: a dark hull with a pale stripe, a bowsprit to the left, two masts with two square sails each and a red pennant."""
    sections = ((-0.083, 0.0008, 0.017, 0.011), (-0.066, 0.0075, 0.0145, 0.003), (-0.035, 0.0105, 0.012, -0.003), (-0.004, 0.0095, 0.0135, -0.003), (0.014, 0.0065, 0.018, 0.002))
    lib.skin(p, DARK, [[(x, -w, water + top), (x, -w * 0.85, water + (top + low) / 2), (x, 0.0, water + low), (x, w * 0.85, water + (top + low) / 2), (x, w, water + top)]
                               for x, w, top, low in sections])
    for view in (-1, 1):
        stripe = [(view * -x, water + z) for x, z in ((-0.072, 0.0105), (0.012, 0.0105), (0.012, 0.0128), (-0.072, 0.0128))]
        shapes.paint(p, DARK, [(YELLOW, [(-u, v) for u, v in stripe])], view=(0, view, 0))
    sweep(p, OAK, [(-0.076, 0.0, water + 0.0145), (-0.101, 0.0, water + 0.0225)], 0.0011, n=4)
    for x, height in ((-0.052, 0.05), (-0.018, 0.054)):
        sweep(p, OAK, [(x, 0.0, water + 0.008), (x, 0.0, water + height)], 0.0012, n=4)
        for low, high, half in ((0.0185, 0.0325, 0.0165), (0.034, 0.0455, 0.0125)):
            sweep(p, OAK, [(x - 0.0008, -half, water + high), (x - 0.0008, half, water + high)], 0.0009, n=4)
            rows = [[(x - 0.0015 - 0.005 * sin(pi * v) * (1 - 0.35 * abs(u)), u * half * (1.08 - 0.13 * v), water + low + (high - low) * v) for u in (-1, 0, 1)]
                    for v in (0.0, 0.5, 1.0)]
            p.quads(CANVAS, rows, thick=0.0007, facing=(-1, 0, 0))
        flag = [(x + 0.0005, water + height - 0.0035), (x + 0.012, water + height - 0.0022), (x + 0.0005, water + height)]
        prism(p, RED, flag, -0.0004, 0.0004, plane="y")
    jib = [(-0.098, water + 0.022), (-0.0535, water + 0.0165), (-0.0535, water + 0.044)]
    prism(p, CANVAS, jib, -0.0004, 0.0004, plane="y")


# ===== Geode ========================================================================================================
@piece("Geode")
def geode():
    """Half an amethyst geode set upright: rough grey rind, a pale band inside it, and a hollow lined with violet crystals."""
    p = Prop("GD_Geode_01")
    # the scatter of a fixed seed, nothing secret
    rng = random.Random(14)  # NOSONAR
    n, hx, hz, mid = 14, 0.058, 0.068, 0.063
    # the scatter of a fixed seed, nothing secret
    rough = [rng.uniform(0.93, 1.05) for _ in range(n)]  # NOSONAR

    def ring(share, y, wobble=1.0, drop=0.0):
        pts = []
        for k in range(n):
            a = 2 * pi * k / n
            r = share * (1.0 + (rough[k] - 1.0) * wobble)
            pts.append(Vector((hx * r * cos(a), y, max(0.0, mid + drop + hz * r * sin(a)))))
        return pts
    face, rim, lip = ring(1.0, -0.022), ring(0.86, -0.0225, 0.7), ring(0.74, -0.019, 0.5)
    rings = [ring(0.3, 0.05, drop=-0.014), ring(0.68, 0.036, drop=-0.008), ring(0.95, 0.008, drop=-0.002), face, rim, lip, ring(0.62, -0.002, 0.4), ring(0.34, 0.009, 0.3)]
    colours = (ROCK, ROCK, ROCK, "horn_cream", LILAC, VIOLET, VIOLET)
    inlay.shell(p, rings, lambda band, k: "concrete" if band < 3 and (3 * band + k) % 4 == 0 else colours[band], caps=(ROCK, VIOLET))
    for tier, (share, y, count, size) in enumerate(((0.68, -0.011, 14, 0.02), (0.5, 0.0035, 10, 0.024), (0.28, 0.0095, 6, 0.026), (0.02, 0.0095, 1, 0.03))):
        for k in range(count):
            a = 2 * pi * (k + 0.5 * (tier % 2)) / count
            root = Vector((hx * share * cos(a), y, mid + hz * share * sin(a)))
            # the scatter of a fixed seed, nothing secret
            way = Vector((-cos(a) * share * 1.25 + rng.uniform(-0.18, 0.18), -1.0, -sin(a) * share * 1.25 + rng.uniform(-0.18, 0.18)))  # NOSONAR
            _crystal(p, (LILAC, VIOLET, "alien_violet", "wallpaper")[(k + tier) % 3], root, way, size * rng.uniform(0.8, 1.15))  # NOSONAR
    return desk.centred(p)


def _crystal(p, colour, root, way, length):
    """A quartz point: a four-sided prism with a pyramid on its end."""
    way = way.normalized()
    sweep(p, colour, [root - way * length * 0.25, root + way * length * 0.45, root + way * length * 0.8], [length * 0.2, length * 0.22, length * 0.015], n=4)


# ===== Dinosaur =====================================================================================================
@piece("DinoFigure")
def dino_figure():
    """A rubber toy long-necked dinosaur, standing: a green body with a pale belly, darker back spots, four stout legs and a small smile."""
    p = Prop("GD_DinoFigure_01")
    skin, belly = GREEN, "lettuce_heart"
    line = [((0.0, 0.118, 0.014), 0.002), ((0.006, 0.098, 0.02), 0.0065), ((0.006, 0.072, 0.034), 0.012), ((0.0, 0.045, 0.049), 0.0205), ((0.0, 0.015, 0.056), 0.027),
            ((0.0, -0.015, 0.056), 0.0265), ((0.0, -0.04, 0.062), 0.0195), ((0.0, -0.055, 0.08), 0.0125), ((0.0, -0.062, 0.102), 0.0095), ((0.0, -0.069, 0.121), 0.009)]
    n = 10
    rings = []
    pts = [Vector(q) for q, _ in line]
    for i, (here, (_, r)) in enumerate(zip(pts, line)):
        way = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        across = way.cross(Vector((0.0, 0.0, 1.0)) if abs(way.z) < 0.97 else Vector((0.0, 1.0, 0.0))).normalized()
        up = across.cross(way)
        rings.append([here + across * r * cos(2 * pi * (k + 0.5) / n) + up * r * sin(2 * pi * (k + 0.5) / n) for k in range(n)])
    under = range(6, 9)
    inlay.shell(p, [ring[::-1] for ring in rings], lambda band, k: belly if (n - 2 - k) % n in under and band > 1 else skin, caps=(skin, skin))
    _dino_head(p, skin, pts[-1])
    for x, y in ((-0.0165, 0.026), (0.0165, 0.026), (-0.0155, -0.022), (0.0155, -0.022)):
        sweep(p, skin, [(x * 0.85, y, 0.05), (x * 1.1, y, 0.026), (x * 1.15, y - 0.002, 0.006), (x * 1.15, y - 0.002, 0.0)], [0.0125, 0.0095, 0.0098, 0.0105], n=8)
    spots = ((0.004, 0.034, 0.007), (-0.009, 0.012, 0.0075), (0.008, -0.006, 0.0065), (-0.005, -0.027, 0.006), (0.003, 0.058, 0.0045))
    shapes.paint(p, skin, [("grass", inlay.regular(6, r, x, y)) for x, y, r in spots], view=(0, 0, 1), where=lambda c: c.z > 0.035 and c.y > -0.045)
    return desk.centred(p)


def _dino_head(p, skin, neck):
    """A blunt head held level, with painted eyes and mouth line on both sides."""
    x, y, z = neck
    stations = ((0.008, 0.0062, 0.0062, 0.001), (0.0, 0.0102, 0.0102, 0.003), (-0.012, 0.0102, 0.0095, 0.003), (-0.0225, 0.0082, 0.007, 0.0008), (-0.029, 0.0045, 0.004, 0.0))
    lib.tube(p, skin, "y", [(y + dy, hx, hz, x, z + up) for dy, hx, hz, up in stations], n=10)
    for side in (-1, 1):
        left, right = sorted((side * (y - 0.026), side * (y - 0.01)))
        eye = [(WHITE, inlay.regular(7, 0.0036, side * (y - 0.0065), z + 0.0062)), (DARK, inlay.rect(left, z - 0.0026, right, z - 0.0014))]

        def near(c):
            return c.y < y + 0.006 and c.z > z - 0.012
        shapes.paint(p, skin, eye, view=(side, 0, 0), where=near)
        shapes.paint(p, WHITE, [(BLACK, inlay.regular(5, 0.0019, side * (y - 0.0072), z + 0.006))], view=(side, 0, 0), where=near)


if __name__ == "__main__":
    lib.run(PIECES, "Decor")
