"""Things for holidays that the library had nothing for: a kinara, a clay lamp for Diwali, a Ramadan lantern, a dreidel, a mooncake, a gingerbread
person, a candy cane, a sugar skull, a small tangerine tree and a bowl of sprouts for Nowruz (docs/assets/briefs/holiday.md, "Around the world").

Run through tools/build_site_assets.py, group "holiday_world". Origin under the middle; the front faces -Y. What is eaten lies flat, its top to +Y.
"""

from math import cos, pi, sin
from pathlib import Path
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import holiday_lib as hol
import leaf_lib
from appliance_kit import painted
from decor_shapes import paint
from fresh_lib import Prop, lathe, skin, sweep
from mathutils import Vector

PIECES, piece = lib.registry()
GOLD, RED, WHITE, CREAM, CLAY, FLAME = "gold", "cloth_red", "paint_white", "cream", "terracotta", "glow_amber"
BRIGHT_RED, BLUE, GREEN, BROWN, BARK, GOLDEN, ORANGE, BLACK = "label_red", "label_blue", "tractor_green", "leather_brown", "bark", "golden", "basket_orange", "black"
FLAMES = "Flames"                                                          # the part that burns


def _flame(p, x, y, z, size=1.0):
    """A flame whose foot is at z."""
    lathe(p, FLAME, [(z, 0.002 * size), (z + 0.009 * size, 0.0052 * size), (z + 0.026 * size, 0.0004)], centre=(x, y), n=5)


def _lit(p, at, intensity=0.05):
    p.emit("light", FLAMES, pos=at, colour="warm", range=1.2, intensity=intensity, flicker=True, when="on", shape="point", part=FLAMES, shine=hol.SHINE)


# ===== Candles and lamps ============================================================================================
@piece("Kinara")
def kinara():
    """A kinara for Kwanzaa: a stepped wooden holder with seven candles, three red on the viewer's left, a black one in the middle and highest, three green."""
    p = Prop("GD_Kinara_01")
    pitch, step, base, tall = 0.046, 0.016, 0.030, 0.115
    lib.block(p, "wood_dark", (-0.172, -0.036, 0.0), (0.172, 0.036, 0.014), cut=0.004)
    def stair(z):                                                         # the outline of the steps, seen from the front
        right = []
        for k in range(4):
            right += [(pitch * (k + 0.5), base + step * (3 - k)), (pitch * (k + 0.5), base + step * (2 - k) if k < 3 else z)]
        return [(-x, h) for x, h in right] + right[::-1]
    lib.prism(p, "wood_light", lib.counter_clockwise(stair(0.012)), -0.024, 0.024, plane="y")
    tops = []
    for k in range(-3, 4):
        x, z = pitch * k, base + step * (3 - abs(k))
        lathe(p, GOLD, [(z - 0.002, 0.0150), (z + 0.005, 0.0150), (z + 0.008, 0.0125)], centre=(x, 0), n=10)
        colour = RED if k < 0 else GREEN if k else BLACK
        lathe(p, colour, [(z + 0.004, 0.0098), (z + tall - 0.006, 0.0088), (z + tall, 0.0050)], centre=(x, 0), n=8)
        tops.append((x, z + tall - 0.003))
    with p.part(FLAMES, pivot=(0, 0, 0), kind="lamp", limit=0):
        for x, z in tops:
            _flame(p, x, 0, z)
    _lit(p, (0, 0, tops[3][1] + 0.01))
    return p


@piece("Diya")
def diya():
    """A clay oil lamp for Diwali: a small bowl pinched to a spout at the front, oil in it, a wick in the spout and a flame on its end."""
    p = Prop("GD_Diya_01")
    n = 20
    def ring(z, r, out):
        """A round that is drawn out to a spout towards the front."""
        points = []
        for k in range(n):
            a = 2 * pi * k / n - pi / 2
            pull = max(0.0, cos(a + pi / 2)) ** 6
            points.append((r * cos(a) * (1 - 0.25 * pull), r * sin(a) - out * pull, z + 0.05 * out * pull))
        return points
    shape = ((0.0, 0.020, 0.0), (0.003, 0.023, 0.001), (0.0145, 0.0355, 0.008), (0.0190, 0.0380, 0.0110), (0.0240, 0.0402, 0.0145), (0.0285, 0.0410, 0.0165),
             (0.0285, 0.0375, 0.0145), (0.016, 0.031, 0.006))
    rows = [[Vector(q) for q in ring(z, r, out)] for z, r, out in shape]
    hol.surface(p, rows, lambda i, j: (RED, GOLD)[j % 2] if i == 3 else CLAY)      # a painted band of squares
    hol.fan(p, CLAY, rows[0], Vector((0, 0, 0)), flip=True)
    skin(p, GOLDEN, [ring(0.017, 0.0325, 0.006), ring(0.0205, 0.0345, 0.0095)])
    spout = -0.041 - 0.016
    sweep(p, CREAM, [(0, -0.012, 0.0205), (0, -0.034, 0.0235), (0, spout + 0.004, 0.0300)], 0.0028, n=5)
    with p.part(FLAMES, pivot=(0, spout + 0.004, 0.030), kind="lamp", limit=0):
        _flame(p, 0, spout + 0.004, 0.0290, 1.15)
    _lit(p, (0, spout + 0.004, 0.045))
    return p


PANES = (BRIGHT_RED, "glow_amber", BLUE, BRIGHT_RED, "glow_amber", GREEN)


@piece("Fanous")
def fanous():
    """A fanous, the lantern of Ramadan: six sides of colored glass that widen upward in a brass frame, a foot, a domed top and a crescent."""
    p = Prop("GD_Fanous_01")
    n, turn = 6, pi / 6
    def ring(r, z):
        return [Vector((r * cos(2 * pi * k / n + turn - pi / 2), r * sin(2 * pi * k / n + turn - pi / 2), z)) for k in range(n)]
    low, high, foot, head = 0.050, 0.074, 0.040, 0.200
    skin(p, GOLD, [ring(0.066, 0.0), ring(0.066, 0.010), ring(0.050, 0.016), ring(0.046, 0.030), ring(0.058, 0.034), ring(0.058, foot)])
    with p.part("Glass", pivot=(0, 0, 0), kind="lamp", limit=0):
        rows = [ring(low, foot - 0.003), ring(low + (high - low) * 0.5, (foot + head) / 2), ring(high, head + 0.003)]
        hol.surface(p, rows, lambda i, k: PANES[(k + 2 * i) % 6])
        for cap, flip in ((rows[0], True), (rows[-1], False)):
            hol.fan(p, GOLD, cap, Vector((0, 0, cap[0].z)), flip)
    for a, b in zip(ring(low + 0.001, foot - 0.002), ring(high + 0.001, head + 0.002)):
        sweep(p, GOLD, [a, b], 0.0042, n=4)
    sweep(p, GOLD, ring((low + high) / 2 + 0.0005, (foot + head) / 2), 0.0034, n=4, closed=True)
    skin(p, GOLD, [ring(0.084, head), ring(0.088, head + 0.006), ring(0.084, head + 0.014), ring(0.060, head + 0.020), ring(0.060, head + 0.026)])
    dome = [ring(0.058, head + 0.024), ring(0.062, head + 0.044), ring(0.050, head + 0.068), ring(0.026, head + 0.088), ring(0.010, head + 0.098)]
    skin(p, GOLD, dome)
    hol.ball(p, GOLD, (0, 0, head + 0.102), 0.009, n=8)
    # a crescent that stands on the ball, its points upward
    horns = [(0.019 * cos(a), 0.0, head + 0.130 + 0.019 * sin(a)) for a in (pi * 0.62 + (pi * 1.76) * t / 10 for t in range(11))]
    sweep(p, GOLD, horns, [0.0012, 0.0028, 0.004, 0.0048, 0.0052, 0.0054, 0.0052, 0.0048, 0.004, 0.0028, 0.0012], n=5)
    p.emit("light", "Glass", pos=(0, 0, (foot + head) / 2), colour="warm", range=1.6, intensity=0.08, flicker=True, when="on", shape="point", part="Glass", shine=hol.SHINE)
    return p


# ===== Small things =================================================================================================
# The four letters, as strokes on a field from -1 to 1 each way: (from, to) pairs.
LETTERS = {"nun": (((-0.15, 0.7), (0.3, 0.7)), ((0.3, 0.7), (0.3, -0.7)), ((-0.45, -0.7), (0.42, -0.7))),
           "gimel": (((-0.1, 0.7), (0.25, 0.7)), ((0.25, 0.7), (0.38, -0.75)), ((0.3, -0.15), (-0.4, -0.75))),
           "hei": (((-0.55, 0.65), (0.55, 0.65)), ((0.45, 0.65), (0.45, -0.75)), ((-0.42, 0.18), (-0.42, -0.75))),
           "shin": (((-0.6, -0.65), (0.5, -0.65)), ((-0.6, 0.7), (-0.5, -0.65)), ((0.0, 0.7), (-0.1, -0.6)), ((0.6, 0.7), (0.45, -0.65)))}


@piece("Dreidel")
def dreidel():
    """A painted wooden dreidel lying on one side: a cube with a letter painted on each face, a point at one end and a handle at the other."""
    p = Prop("GD_Dreidel_01")
    half, size = 0.0225, 0.0155
    faces = ((0, -1, 0), (0, 0, -1), (0, 1, 0), (0, 0, 1))                  # the next letter is on the left of the one before, as Hebrew is read
    for facing, name in zip(faces, LETTERS):
        # its stem is up when it spins: here that is -X, so the letters stand with their heads to the stem
        n, across = Vector(facing), Vector((-1, 0, 0)).cross(Vector(facing))
        marks = []
        for a, b in LETTERS[name]:
            a, b = Vector(a) * size, Vector(b) * size
            way = (b - a).normalized()
            side = Vector((-way.y, way.x)) * 0.0024
            a, b = a - way * 0.0012, b + way * 0.0012
            marks.append((WHITE, [tuple(a - side), tuple(b - side), tuple(b + side), tuple(a + side)]))
        def place(u, v, n=n, across=across):
            return Vector((-v, 0, half)) + n * half + across * u
        painted(p, BLUE, [(-half, -half), (half, -half), (half, half), (-half, half)], marks, place, facing)
    def square(x, h):
        return [Vector((x, h * a, half + h * b)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    skin(p, BLUE, [square(half, half), square(half + 0.0225, 0.0015)])
    skin(p, BLUE, [square(-half, half), square(-half - 0.004, half - 0.005)])
    lathe(p, GOLD, [(-half - 0.032, 0.0042), (-half - 0.030, 0.0056), (-half - 0.024, 0.0056), (-half - 0.021, 0.0036), (-half - 0.002, 0.0036)], centre=(0, half), axis="x", n=8)
    return p


@piece("SugarSkull")
def sugar_skull():
    """A sugar skull for the Day of the Dead: white, with flowers for eyes, a heart for a nose, a row of teeth and a marigold on its brow, all painted."""
    p = Prop("GD_SugarSkull_01")
    n = 20
    rows = ((0.000, 0.029, 0.030, -0.010), (0.006, 0.034, 0.036, -0.009), (0.022, 0.037, 0.039, -0.007), (0.034, 0.0425, 0.045, -0.002), (0.046, 0.046, 0.050, 0.002),
            (0.062, 0.050, 0.055, 0.005), (0.078, 0.0485, 0.055, 0.007), (0.092, 0.040, 0.047, 0.009), (0.101, 0.026, 0.031, 0.011), (0.105, 0.010, 0.012, 0.012))
    skin(p, WHITE, [[(rx * cos(2 * pi * (k + 0.5) / n), y + ry * sin(2 * pi * (k + 0.5) / n), z) for k in range(n)] for z, rx, ry, y in rows])
    front = {"where": lambda c: c.y < 0.0}
    def spot(colour, x, z, r, sides=8, squash=1.0, level=1):
        paint(p, None, [(colour, [(x + r * cos(2 * pi * k / sides + pi / sides), z + r * squash * sin(2 * pi * k / sides + pi / sides)) for k in range(sides)])], level=level, **front)
    for s in (-1, 1):
        for k in range(8):                                                 # petals round each eye
            a = 2 * pi * k / 8
            spot("fabric_pink" if s < 0 else ORANGE, s * 0.0195 + 0.0118 * cos(a), 0.0585 + 0.0118 * sin(a), 0.0046, 6)
        spot(BLACK, s * 0.0195, 0.0585, 0.0100, 10, level=2)
        spot("tile_blue", s * 0.0285, 0.0335, 0.0032, 6)
        paint(p, None, [("tile_green", [(s * x, z) for x, z in ((0.012, 0.079), (0.020, 0.086), (0.030, 0.084), (0.021, 0.0805))])], **front)
        paint(p, None, [(BLACK, [(s * x, z) for x, z in ((0.0004, 0.0385), (0.0052, 0.0410), (0.0048, 0.0455), (0.0004, 0.0490))])], level=2, **front)
    for k in range(6):                                                    # a flower on the brow
        a = 2 * pi * k / 6
        spot(BRIGHT_RED, 0.0062 * cos(a), 0.0860 + 0.0062 * sin(a), 0.0040, 6)
    spot("paint_yellow", 0, 0.0860, 0.0040, 6, level=2)
    paint(p, None, [(BLACK, [(-0.021, 0.0205), (0.021, 0.0205), (0.021, 0.0222), (-0.021, 0.0222)])], level=2, **front)
    for k in range(-3, 4):
        x = 0.0062 * k
        paint(p, None, [(BLACK, [(x - 0.0007, 0.0150), (x + 0.0007, 0.0150), (x + 0.0007, 0.0280), (x - 0.0007, 0.0280)])], level=2, **front)
    return p


@piece("TangerineTree")
def tangerine_tree():
    """A potted tangerine tree for Lunar New Year, knee high: a red glazed pot with gold bands, a round crown full of small fruit, red envelopes hung in it."""
    p = Prop("GD_TangerineTree_01")
    lathe(p, BRIGHT_RED, [(0.0, 0.085), (0.010, 0.092), (0.080, 0.118), (0.140, 0.128), (0.152, 0.136), (0.168, 0.136), (0.168, 0.122), (0.140, 0.116)], n=16)
    for z, r in ((0.024, 0.0985), (0.128, 0.1275)):
        lathe(p, GOLD, [(z - 0.006, r - 0.0035), (z - 0.005, r), (z + 0.005, r + 0.002), (z + 0.006, r - 0.002)], n=16)
    lathe(p, "dirt", [(0.120, 0.100), (0.150, 0.118), (0.156, 0.020)], n=16)
    sweep(p, BARK, [(0, 0, 0.145), (0.008, 0.004, 0.23), (-0.004, 0, 0.31), (0, 0, 0.42)], [0.016, 0.012, 0.011, 0.008], n=6)
    for k in range(5):
        a = 2 * pi * k / 5 + 0.3
        sweep(p, BARK, [(0, 0, 0.27 + 0.012 * k), (0.11 * cos(a), 0.11 * sin(a), 0.37 + 0.02 * k)], [0.007, 0.004], n=4)
    lobes = ((0, 0, 0.47, 0.175, 0.175, 0.150), (0.02, -0.01, 0.60, 0.125, 0.125, 0.105))
    rng = random.Random(8)  # NOSONAR: the scatter of a fixed seed, nothing secret
    leaf_lib.heap(p, lobes, rng, leaf_lib.Foliage(count=62, length=0.090, width=0.046, tones=("leaf_dark", "pine", "leaf_dark", "plant_green"), floor=-10.0, base=0.30,
                                                 stems=None, core_sides=9))
    hung = []
    for a, z in ((-1.9, 0.44), (-0.9, 0.52), (-1.35, 0.62), (0.6, 0.46), (2.0, 0.50)):
        out = Vector((cos(a), sin(a), 0))
        across = Vector((-sin(a), cos(a), 0))
        r = 0.176 if z < 0.56 else 0.130
        c = out * r + Vector((0, 0, z))
        hung += [c, c + Vector((0, 0, 0.045)) - out * 0.03]
        def place(u, v, c=c, across=across):
            return c + across * u + Vector((0, 0, v))
        w, h = 0.019, 0.034
        painted(p, BRIGHT_RED, [(-w, -h), (w, -h), (w, h), (-w, h)], [(GOLD, [(0.008 * cos(q), 0.008 * sin(q)) for q in (pi * 2 * j / 8 for j in range(8))])], place, tuple(out), depth=tuple(out * -0.004))
        sweep(p, GOLD, [tuple(c + Vector((0, 0, h - 0.004)) - out * 0.002), tuple(c + Vector((0, 0, h + 0.022)) - out * 0.110)], 0.0016, n=3)
    for k in range(34):                                                   # the fruit, evenly round the crown, half out of the leaves
        h = 1 - 1.75 * (k + 0.5) / 34
        a, flat = 2.39996 * k, (1 - h * h) ** 0.5
        x, y, z, rx, ry, rz = lobes[1] if h > 0.28 else lobes[0]
        centre = (x + rx * 0.90 * flat * cos(a), y + ry * 0.90 * flat * sin(a), z + rz * 0.93 * h)
        if any((Vector(centre) - c).length < 0.060 for c in hung):          # an envelope hangs here
            continue
        r = 0.0215 + 0.003 * (k % 3)
        hol.ball(p, ORANGE, centre, r, n=8, squash=0.9)
        sweep(p, BARK, [centre, tuple(Vector((x, y, z)).lerp(Vector(centre), 0.45))], 0.0025, n=3)
    return p


@piece("Sabzeh")
def sabzeh():
    """Sabzeh for Nowruz: a blue bowl of sprouted wheat, tied round with a red ribbon and a bow."""
    p = Prop("GD_Sabzeh_01")
    lathe(p, "tile_blue", [(0.0, 0.048), (0.006, 0.050), (0.012, 0.046), (0.030, 0.078), (0.050, 0.092), (0.056, 0.092), (0.052, 0.086), (0.040, 0.078)], n=18)
    lathe(p, "dirt", [(0.034, 0.066), (0.048, 0.085), (0.050, 0.030)], n=18)
    rng = random.Random(3)  # NOSONAR: the scatter of a fixed seed, nothing secret
    # the blades stand so close that a dark form between them is all one sees of the middle
    lathe(p, "leaf_dark", [(0.046, 0.060), (0.086, 0.062), (0.092, 0.055), (0.096, 0.030)], n=14)
    blades = 230
    for k in range(blades):
        r = 0.080 * ((k + 0.5) / blades) ** 0.40                          # most of them stand at the edge, where one looks
        a = 2.39996 * k
        high = 0.150 + rng.uniform(-0.018, 0.016)
        lean, w = 1.14 + rng.uniform(0, 0.16), 0.0044
        corners = [(cos(a + q), sin(a + q)) for q in (0, 2 * pi / 3, 4 * pi / 3)]
        skin(p, ("plant_green", "corn_green", "lettuce_heart", "plant_green")[k % 4],
             [[(r * cos(a) * grow + half * u, r * sin(a) * grow + half * v, z) for u, v in corners] for z, grow, half in ((0.046, 1.0, w), (high, lean, 0.0006))])
    lathe(p, BRIGHT_RED, [(0.078, 0.082), (0.078, 0.0915), (0.094, 0.0935), (0.094, 0.082)], n=18, wrap=True)
    hol.bow(p, BRIGHT_RED, (0, -0.0900, 0.086), 0.066, thick=0.0042)
    return p


# ===== Sweets =======================================================================================================
@piece("Mooncake")
def mooncake():
    """A baked mooncake: a fluted round with a pressed pattern on top, a flower in a ring, a little darker where it stands up."""
    p = Prop("FD_Mooncake_01")
    n, lobes = 60, 12
    def ring(z, r, deep):
        """A round of twelve full lobes with a narrow groove between two."""
        out = []
        for k in range(n):
            a = 2 * pi * k / n
            reach = r - deep * (1 - abs(sin(lobes * a / 2)))
            out.append(Vector((reach * cos(a), reach * sin(a), z)))
        return out
    rows = [ring(0.0, 0.0335, 0.0036), ring(0.0025, 0.0362, 0.0042), ring(0.0270, 0.0368, 0.0042), ring(0.0300, 0.0346, 0.0040)]
    hol.surface(p, rows, lambda i, j: GOLDEN if i < 2 else BROWN)
    hol.fan(p, GOLDEN, rows[0], Vector((0, 0, 0)), flip=True)
    inner = [lib.circle(n, r) for r in (0.0288, 0.0268)]
    top = [[Vector((u, v, z)) for u, v in c] for c, z in ((inner[0], 0.0300), (inner[0], 0.0283))]
    hol.surface(p, [rows[-1], top[0]], lambda i, j: BROWN)
    hol.surface(p, top, lambda i, j: GOLDEN)
    hol.fan(p, GOLDEN, top[1], Vector((0, 0, 0.0283)))
    for k in range(6):                                                    # petals that stand in the sunk field
        a = 2 * pi * k / 6
        c, s = cos(a), sin(a)
        outline = [(0.0065, 0), (0.0120, -0.0052), (0.0195, -0.0058), (0.0238, 0), (0.0195, 0.0058), (0.0120, 0.0052)]
        rings = [[(u * c - v * s, u * s + v * c, z) for u, v in lib.inset(outline, by)] for z, by in ((0.0278, 0.0), (0.0296, 0.0004), (0.0300, 0.0012))]
        skin(p, BROWN, rings)
    lathe(p, BROWN, [(0.0278, 0.0052), (0.0298, 0.0048), (0.0303, 0.0036)], n=10)
    return p


@piece("Gingerbread")
def gingerbread():
    """A gingerbread person lying on its back: a rounded cut-out cookie with icing round its wrists and ankles, a smile, eyes and buttons, all in its top."""
    p = Prop("FD_Gingerbread_01")
    right = [(0.000, 0.056), (0.0085, 0.0545), (0.0150, 0.0490), (0.0172, 0.0405), (0.0150, 0.0325), (0.0110, 0.0270), (0.0200, 0.0250), (0.0330, 0.0270), (0.0405, 0.0245),
             (0.0425, 0.0180), (0.0395, 0.0125), (0.0310, 0.0095), (0.0185, 0.0070), (0.0165, -0.0050), (0.0195, -0.0200), (0.0265, -0.0380), (0.0265, -0.0465), (0.0205, -0.0515),
             (0.0125, -0.0490), (0.0065, -0.0360), (0.0000, -0.0205)]
    outline = lib.counter_clockwise(right + [(-x, y) for x, y in right[1:-1]][::-1])
    low, high, soft = 0.0, 0.0085, 0.0018
    edge, rim = lib.inset(outline, soft), lib.inset(outline, 0.0)
    rings = [[(x, y, z) for x, y in o] for z, o in ((low, edge), (0.0022, rim), (high - 0.0022, rim), (high, edge))]
    skin_rings = [[Vector(q) for q in r] for r in rings]
    hol.surface(p, skin_rings, lambda i, j: BROWN)
    def dot(x, y, r, n=8):
        return [(x + r * cos(2 * pi * k / n), y + r * sin(2 * pi * k / n)) for k in range(n)]
    marks = [(WHITE, dot(-0.0062, 0.0430, 0.0020)), (WHITE, dot(0.0062, 0.0430, 0.0020)), (BRIGHT_RED, dot(0, 0.0165, 0.0030)), (GREEN, dot(0, 0.0045, 0.0030)),
             (BRIGHT_RED, dot(0, -0.0075, 0.0030))]
    smile = [(0.0078 * cos(a), 0.0405 + 0.0075 * sin(a)) for a in (pi * (1.15 + 0.70 * k / 6) for k in range(7))]
    for a, b in zip(smile, smile[1:]):
        marks.append((WHITE, [(a[0], a[1] - 0.0009), (b[0], b[1] - 0.0009), (b[0], b[1] + 0.0009), (a[0], a[1] + 0.0009)]))
    def zigzag(a, b, out, n=4):
        a, b = Vector(a), Vector(b)
        way = (b - a) / n
        side = Vector((-way.y, way.x)).normalized()
        pts = [a + way * k + side * (out if k % 2 else -out) for k in range(n + 1)]
        for q, r in zip(pts, pts[1:]):
            w = Vector((-(r - q).y, (r - q).x)).normalized() * 0.0009
            marks.append((WHITE, [tuple(q - w), tuple(r - w), tuple(r + w), tuple(q + w)]))
    for s in (-1, 1):
        zigzag((s * 0.0335, 0.0120), (s * 0.0335, 0.0248), 0.0014)
        zigzag((s * 0.0115, -0.0395), (s * 0.0235, -0.0365), 0.0014)
    painted(p, BROWN, edge, marks, lambda u, v: (u, v, high), (0, 0, 1))
    painted(p, BROWN, edge, [], lambda u, v: (u, v, low), (0, 0, -1))
    return p


@piece("CandyCane")
def candy_cane():
    """A candy cane lying flat: a round stick with a hook, a broad and a thin red stripe wound round the white."""
    p = Prop("FD_CandyCane_01")
    r, bend, n, turn = 0.0055, 0.0185, 10, 2 * pi / 0.034                   # the stripe goes round once in 34 mm
    leg, hook, tip = 0.100, pi * bend, 0.014
    def at(s):
        if s < leg:
            return Vector((bend, -0.070 + s, r))
        if s < leg + hook:
            a = (s - leg) / bend
            return Vector((bend * cos(a), 0.030 + bend * sin(a), r))
        return Vector((-bend, 0.030 - (s - leg - hook), r))
    whole = leg + hook + tip
    steps = round(whole * turn * n / (2 * pi))                             # each row stands one corner further round than the last
    rows = []
    for i in range(steps + 1):
        s = whole * i / steps
        way = (at(min(s + 0.001, whole)) - at(max(s - 0.001, 0))).normalized()
        side = way.cross(Vector((0, 0, 1)))
        angles = [-2 * pi * (k + i) / n for k in range(n)]
        rows.append([at(s) + (side * cos(a) + Vector((0, 0, 1)) * sin(a)) * r for a in angles])
    for low, high in zip(rows, rows[1:]):                                 # cut along the stick, or the slanted faces fold into a saw
        for j in range(n):
            k = (j + 1) % n
            colour = BRIGHT_RED if j in (0, 1, 2, 5) else WHITE
            hol.facet(p, colour, [low[j], low[k], high[j]])
            hol.facet(p, colour, [low[k], high[k], high[j]])
    for row, flip in ((rows[0], True), (rows[-1], False)):
        hol.fan(p, WHITE, row, sum(row, Vector()) / n + Vector((0, -0.0022, 0)), flip)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Decor")
