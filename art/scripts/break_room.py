"""What makes an office break room worth the walk: a foosball table, and treats with something to put them on, a bakery box and a serving tray
(docs/assets/briefs/break-room.md).

Run through tools/build_site_assets.py, group "break_room". Origin on the floor, or under the middle of what stands on a counter; the front faces -Y.
"""

from math import cos, pi, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
from appliance_kit import disc, painted, prop, rrect
from appliance_kit import block as plate
from fresh_lib import Prop, block, circle, lathe, rod, skin

CHROME, DARK, BLACK, WHITE, PORCELAIN = "metal_galv", "metal_dark", "black", "paint_white", "porcelain"
WOOD, FIELD, RED, BLUE, AMBER = "wood_dark", "fabric_green", "cloth_red", "label_blue", "paint_yellow"
CRUST, CAKE, CHOCOLATE, VANILLA, PINK, CHERRY, BERRY = "crust", "dough", "dark_brown", "cream", "fabric_pink", "berry_red", "navy"

PIECES, piece = lib.registry()


# ===== Foosball =====================================================================================================
TOP, GRASS, AXLE, SKIRT = 0.875, 0.705, 0.790, 0.620                     # the rim, the field, the rods' middle, the cabinet's lower edge
LONG, WIDE, WALL = 0.630, 0.340, 0.036                                   # half the field each way, and how thick the walls are
GAP = 0.150                                                              # from rod to rod
GOAL, MOUTH, POCKET = 0.100, 0.785, 0.060                                # half the goal's width, its top, and how deep it goes
TEAMS = ((RED, -1, ((0, 1), (1, 2), (3, 5), (5, 3))), (BLUE, 1, ((7, 1), (6, 2), (4, 5), (2, 3))))      # color, handle side, (rod, players)
SPREAD = {1: 0.0, 2: 0.220, 3: 0.180, 5: 0.115}                          # from player to player


def _player(p, colour, x, y):
    """A player on a rod at x: a foot like a wedge, legs in one, a chest the rod goes through, and a head."""
    def ring(z, half, deep):
        return [(x + deep * u, y + half * v, AXLE + z) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    skin(p, WHITE, [ring(-0.069, 0.0105, 0.0090), ring(-0.055, 0.0105, 0.0075), ring(-0.018, 0.0110, 0.0085)])
    skin(p, colour, [ring(-0.022, 0.0125, 0.0110), ring(0.016, 0.0170, 0.0125), ring(0.021, 0.0080, 0.0080)])
    lathe(p, "skin", [(AXLE + 0.019, 0.0060), (AXLE + 0.026, 0.0100), (AXLE + 0.036, 0.0095), (AXLE + 0.042, 0.0045)], centre=(x, y), n=5)


def _rods(p):
    """Eight rods, each a part that spins: the team's color on its players and its handles all on the team's own side."""
    for colour, side, rows in TEAMS:
        for k, players in rows:
            x = (k - 3.5) * GAP
            with p.part(f"Rod{k + 1}", (x, 0, AXLE), "spin", "y", 360):
                lathe(p, CHROME, [(-side * 0.450, 0.0075), (side * 0.545, 0.0075)], centre=(x, AXLE), axis="y", n=6)
                lathe(p, BLACK, [(-side * 0.447, 0.0110), (-side * 0.462, 0.0110)], centre=(x, AXLE), axis="y", n=8)
                grip = [(0.455, 0.0120), (0.462, 0.0165), (0.490, 0.0150), (0.535, 0.0165), (0.560, 0.0175), (0.566, 0.0120)]
                lathe(p, BLACK, [(side * y, r) for y, r in grip], centre=(x, AXLE), axis="y", n=7)
                for i in range(players):
                    y = (i - (players - 1) / 2) * SPREAD[players]
                    _player(p, colour, x, y)
                    for s in (-1, 1):
                        lathe(p, DARK, [(y + s * 0.0165, 0.0105), (y + s * 0.0220, 0.0105)], centre=(x, AXLE), axis="y", n=5)


def _field(p):
    """The playing field with its lines painted in."""
    def box(x, y, half, deep):
        return [(x - half, y - deep), (x + half, y - deep), (x + half, y + deep), (x - half, y + deep)]
    marks = [(WHITE, circle(20, 0.112)), (FIELD, circle(20, 0.105)), (WHITE, box(0, 0, 0.0035, WIDE)), (WHITE, circle(10, 0.012))]
    for s in (-1, 1):
        for reach, half in ((0.170, 0.190), (0.080, 0.135)):
            marks += [(WHITE, box(s * (LONG - reach / 2), 0, reach / 2, half)), (FIELD, box(s * (LONG - reach / 2 + 0.0035), 0, reach / 2 - 0.0035, half - 0.007))]
    painted(p, FIELD, box(0, 0, LONG + 0.004, WIDE + 0.004), marks, lambda x, y: (x, y, GRASS), (0, 0, 1), depth=(0, 0, -0.030))
    block(p, WOOD, (-LONG - 0.005, -WIDE - 0.005, GRASS - 0.040), (LONG + 0.005, WIDE + 0.005, GRASS - 0.029))        # the board under it


def _goal_end(p, s):
    """One end: the wall round the goal's mouth, and the pocket behind it: a scored ball drops to its floor and is taken out through the gap at the back."""
    inner, outer = LONG, LONG + WALL
    def wall(y0, y1, z0, z1):
        block(p, WOOD, (min(s * inner, s * outer), y0, z0), (max(s * inner, s * outer), y1, z1))
    wall(-WIDE - 0.001, WIDE + 0.001, SKIRT, GRASS - 0.001)
    wall(-WIDE - 0.001, -GOAL, GRASS - 0.002, TOP - 0.0125)
    wall(GOAL, WIDE + 0.001, GRASS - 0.002, TOP - 0.0125)
    wall(-GOAL - 0.001, GOAL + 0.001, MOUTH, TOP - 0.0125)
    def pocket(x0, x1, y0, y1, z0, z1):
        block(p, BLACK, (min(s * x0, s * x1), y0, z0), (max(s * x0, s * x1), y1, z1))
    deep = outer + POCKET
    low = GRASS - 0.084                                                   # the floor of the pocket, where a scored ball ends up
    pocket(outer - 0.001, deep, -GOAL - 0.008, GOAL + 0.008, MOUTH, MOUTH + 0.010)
    pocket(deep - 0.008, deep + 0.001, -GOAL - 0.0065, GOAL + 0.0065, low + 0.056, MOUTH + 0.009)
    for side in (-1, 1):
        pocket(outer - 0.001, deep + 0.001, *sorted((side * GOAL, side * (GOAL + 0.007))), low + 0.001, MOUTH + 0.001)
    pocket(outer - 0.001, deep + 0.0005, -GOAL - 0.0065, GOAL + 0.0065, low, low + 0.008)
    pocket(deep - 0.007, deep + 0.002, -GOAL - 0.006, GOAL + 0.006, low + 0.0015, low + 0.017)
    # the score: ten beads on a wire over the end
    y0, z = 0.155, TOP + 0.030
    for y in (-y0, y0):
        rod(p, CHROME, (s * (inner + WALL / 2), y, TOP - 0.004), (s * (inner + WALL / 2), y, z + 0.004), 0.0045, n=6)
    lathe(p, CHROME, [(-y0, 0.0028), (y0, 0.0028)], centre=(s * (inner + WALL / 2), z), axis="y", n=6)
    for k in range(10):
        y = -y0 + 0.018 + 0.0205 * k + (0.070 if k > 6 else 0.0)
        lathe(p, RED if s < 0 else BLUE, [(y - 0.0085, 0.0070), (y - 0.0040, 0.0120), (y + 0.0040, 0.0120), (y + 0.0085, 0.0070)],
              centre=(s * (inner + WALL / 2), z), axis="y", n=6)


@piece("Foosball")
def foosball():
    """A table football game: a wooden cabinet on four legs, a lined field, a goal in each end, and eight rods of players, red against blue."""
    p = prop("GH_Foosball_01")
    _field(p)
    _rods(p)
    for s in (-1, 1):
        y = sorted((s * WIDE, s * (WIDE + WALL)))
        block(p, WOOD, (-LONG - WALL, y[0], SKIRT), (LONG + WALL, y[1], TOP - 0.0125))
        block(p, BLACK, (-LONG - WALL - 0.006, min(y) - 0.006 * (s < 0) - 0.003, TOP - 0.013), (LONG + WALL + 0.006, max(y) + 0.006 * (s > 0) + 0.003, TOP))
        _goal_end(p, s)
        x = sorted((s * (LONG - 0.003), s * (LONG + WALL + 0.006)))
        block(p, BLACK, (x[0], -WIDE + 0.002, TOP - 0.0132), (x[1], WIDE - 0.002, TOP - 0.0002))
        for k in range(8):                                                # a bearing where each rod goes through
            for face in (WIDE - 0.004, WIDE + WALL + 0.003):
                disc(p, CHROME, ((k - 3.5) * GAP, s * face, AXLE), 0.0170, 0.009, n=7)
        for t in (-1, 1):
            a, b = s * (LONG - 0.035), t * (WIDE - 0.022)
            p.box(WOOD, (a, b, 0.335), (0.082, 0.082, 0.610), taper=1.12)
            disc(p, BLACK, (a, b, 0.016), 0.032, 0.032, n=8, axis="z")
    with p.part("Ball", (0.030, 0.045, GRASS + 0.0175), "spin", "y", 360):
        lathe(p, WHITE, [(GRASS + 0.0175 + 0.0172 * sin(a * pi / 8), max(0.0172 * cos(a * pi / 8), 0.0008)) for a in range(-4, 5)], centre=(0.030, 0.045), n=10)
    p.slot("Ball", (0.0, 0.0, GRASS + 0.0175), (0.035, 0.035, 0.035))
    for k, s in enumerate((-1, 1)):
        p.slot(f"Player_{k + 1}", (0.0, s * 0.800, 0.0), (1.000, 0.450, 1.700))
    return p


# ===== Treats =======================================================================================================
def _wrapper(p, colour, high, foot, rim, n=32):
    """A pleated paper cup, a little narrower at the foot."""
    def ring(z, r):
        return [(r * (1.0 if k % 2 else 0.93) * cos(2 * pi * k / n), r * (1.0 if k % 2 else 0.93) * sin(2 * pi * k / n), z) for k in range(n)]
    skin(p, colour, [ring(0.0, foot), ring(high, rim)])


TIERS = ((-0.004, 0.0290), (0.002, 0.0375), (0.010, 0.0375), (0.014, 0.0300), (0.022, 0.0295), (0.026, 0.0215), (0.032, 0.0205), (0.040, 0.0070), (0.043, 0.0015))
SIDES, LIFT = 14, 0.0450


def _icing(i, k):
    """The icing's corner k on tier i: soft tiers that get smaller, each turned a little on the one below."""
    h, r = TIERS[i]
    r *= 1.05 if k % 2 == 0 else 0.95
    angle = 2 * pi * k / SIDES + 0.16 * i
    return r * cos(angle), r * sin(angle), LIFT + h


def _cupcake(name, paper, icing):
    p = Prop(name)
    _wrapper(p, paper, 0.0420, 0.0250, 0.0345)
    lathe(p, CAKE, [(0.0410, 0.0315), (0.0460, 0.0325)], n=14)
    skin(p, icing, [[_icing(i, k) for k in range(SIDES)] for i in range(len(TIERS))])
    return p


def _sprinkle(p, colours, count):
    """Sugar strands, each half sunk in the middle of one of the icing's upward faces."""
    for n in range(count):
        i, k = (2, 4, 6)[n % 3], (3 * (n // 3) + 5 * (n % 3)) % SIDES        # spread round each tier
        corners = [_icing(a, b) for a in (i, i + 1) for b in (k, k + 1)]
        x, y, z = (sum(c[axis] for c in corners) / 4 for axis in range(3))
        way = 2.1 * n
        dx, dy = 0.0032 * cos(way), 0.0032 * sin(way)
        rod(p, colours[n % len(colours)], (x - dx, y - dy, z), (x + dx, y + dy, z + 0.0005), 0.0014, n=4)


@piece("CupcakeCherry")
def cupcake_cherry():
    """A pink cupcake with a cherry on top."""
    p = _cupcake("FD_Cupcake_01", WHITE, PINK)
    lathe(p, CHERRY, [(0.0840, 0.0040), (0.0865, 0.0088), (0.0920, 0.0102), (0.0975, 0.0080), (0.0990, 0.0030)], n=9)
    rod(p, "plant_green", (0, 0, 0.0975), (0.006, -0.002, 0.1120), 0.0009, n=4)
    return p


@piece("CupcakeChocolate")
def cupcake_chocolate():
    """A chocolate cupcake with colored sprinkles."""
    p = _cupcake("FD_Cupcake_02", AMBER, CHOCOLATE)
    _sprinkle(p, (WHITE, PINK, "trailer_teal"), 14)
    return p


@piece("CupcakeVanilla")
def cupcake_vanilla():
    """A vanilla cupcake in a blue paper cup with red and yellow sprinkles."""
    p = _cupcake("FD_Cupcake_03", BLUE, VANILLA)
    _sprinkle(p, (RED, AMBER), 14)
    return p


@piece("Cookie")
def cookie():
    """A chocolate chip cookie: a low uneven round with chips standing a little out of it."""
    p = Prop("FD_Cookie_01")
    n, rings = 16, []
    for z, r in ((0.0, 0.0360), (0.0035, 0.0405), (0.0080, 0.0375), (0.0115, 0.0250), (0.0120, 0.0100)):
        rings.append([(r * (1 + 0.025 * sin(3 * a + 1) + 0.018 * sin(5 * a)) * cos(a), r * (1 + 0.025 * sin(3 * a + 1) + 0.018 * sin(5 * a)) * sin(a),
                       z + (0.0006 * sin(4 * a) if z > 0.003 else 0)) for a in (2 * pi * k / n for k in range(n))])
    skin(p, CRUST, rings)
    for k, (x, y) in enumerate(((0.002, 0.003), (0.019, 0.006), (-0.016, 0.011), (-0.011, -0.017), (0.012, -0.019), (0.004, 0.023), (0.028, -0.008), (-0.028, -0.004))):
        z = 0.0122 if x * x + y * y < 0.022 ** 2 else 0.0104
        lathe(p, CHOCOLATE, [(z - 0.004, 0.0048), (z, 0.0044), (z + 0.0022, 0.0018)], centre=(x, y), n=6, phase=0.5 * k)
    return p


@piece("Muffin")
def muffin():
    """A blueberry muffin: a dome that has risen over its paper cup."""
    p = Prop("FD_Muffin_01")
    _wrapper(p, CHOCOLATE, 0.0420, 0.0260, 0.0345)
    n, rings = 14, []
    for i, (z, r) in enumerate(((0.0390, 0.0320), (0.0430, 0.0425), (0.0500, 0.0430), (0.0610, 0.0330), (0.0680, 0.0170), (0.0695, 0.0050))):
        rings.append([(r * (1 + 0.03 * sin(5 * a + i)) * cos(a), r * (1 + 0.03 * sin(5 * a + i)) * sin(a), z) for a in (2 * pi * k / n for k in range(n))])
    skin(p, CRUST, rings)
    for x, y, z in ((0.010, -0.008, 0.0665), (-0.016, 0.004, 0.0645), (0.004, 0.021, 0.0635), (-0.008, -0.026, 0.0595), (0.029, 0.005, 0.0590), (0.024, -0.028, 0.0510),
                    (-0.033, -0.012, 0.0540), (-0.021, 0.029, 0.0530)):
        lathe(p, BERRY, [(z - 0.0055, 0.0030), (z - 0.0025, 0.0056), (z + 0.0015, 0.0052), (z + 0.0040, 0.0022)], centre=(x, y), n=7)
    return p


@piece("Bagel")
def bagel():
    """A bagel with seeds: a fat ring, flat underneath, with a small hole."""
    p = Prop("FD_Bagel_01")
    n, rings = 18, []
    for r, z in ((0.020, 0.002), (0.040, 0.000), (0.052, 0.008), (0.054, 0.018), (0.047, 0.030), (0.034, 0.0355), (0.021, 0.031), (0.0125, 0.020), (0.0130, 0.008)):
        rings.append([(r * cos(2 * pi * k / n), r * sin(2 * pi * k / n), z) for k in range(n)])
    skin(p, CRUST, rings, wrap=True)
    for k in range(26):
        angle, r = 2.4 * k, (0.030, 0.038, 0.045)[k % 3]
        z = (0.0345, 0.0340, 0.0312)[k % 3]
        x, y, way = r * cos(angle), r * sin(angle), angle * 1.7
        rod(p, VANILLA, (x - 0.0020 * cos(way), y - 0.0020 * sin(way), z), (x + 0.0020 * cos(way), y + 0.0020 * sin(way), z), 0.0013, n=4)
    return p


# ===== What they come in ============================================================================================
@piece("BakeryBox")
def bakery_box():
    """An open bakery box of pink card with a sheet of paper in it: room for eight donuts. The lid hinges at the back and stands open;
    it shuts over what is at most 55 mm high, so cupcakes and muffins belong on the tray."""
    p = Prop("FD_BakeryBox_01")
    half, deep, tall, card = 0.220, 0.145, 0.062, 0.0035
    outer = [(-half, -deep), (half, -deep), (half, deep), (-half, deep)]
    inner = [(-half + card, -deep + card), (half - card, -deep + card), (half - card, deep - card), (-half + card, deep - card)]
    lib.frame(p, PINK, outer, inner, 0.0, tall)
    block(p, PINK, (-half + 0.001, -deep + 0.001, 0.0005), (half - 0.001, deep - 0.001, 0.0040))
    block(p, WHITE, (-half + 0.014, -deep + 0.014, 0.0035), (half - 0.014, deep - 0.014, 0.0052))
    with p.part("Lid", (0, deep - 0.001, tall + 0.002), "hinge", "x", -115, rest=-105):
        rod(p, PINK, (-half + 0.004, deep - 0.001, tall + 0.002), (half - 0.004, deep - 0.001, tall + 0.002), 0.0024, n=6)        # the fold it turns on
        block(p, PINK, (-half - 0.0045, -deep - 0.0045, tall + 0.0005), (half + 0.0045, deep - 0.0005, tall + 0.0040))
        block(p, PINK, (-half - 0.0045, -deep - 0.0045, tall - 0.0340), (half + 0.0045, -deep - 0.0010, tall + 0.0010))
        for s in (-1, 1):
            x = sorted((s * (half + 0.0010), s * (half + 0.0045)))
            block(p, PINK, (x[0], -deep - 0.0015, tall - 0.0340), (x[1], deep - 0.0150, tall + 0.0010))
    p.slot("Inside", (0, 0, 0.0052), (0.400, 0.260, 0.055))
    return p


@piece("ServingTray")
def serving_tray():
    """A white serving tray with a raised rim and a grip at each end."""
    p = Prop("GH_ServingTray_01")
    half, deep = 0.220, 0.145
    def ring(z, by):
        return [(x, y, z) for x, y in rrect(-half + by, half - by, -deep + by, deep - by, max(0.045 - by, 0.02), seg=3)]
    skin(p, PORCELAIN, [ring(0.0, 0.034), ring(0.0030, 0.027), ring(0.0160, 0.006), ring(0.0200, 0.000), ring(0.0222, 0.0015), ring(0.0222, 0.0060), ring(0.0180, 0.0110),
                        ring(0.0065, 0.030)])
    for s in (-1, 1):
        plate(p, PORCELAIN, (min(s * 0.212, s * 0.246), -0.045, 0.0172), (max(s * 0.212, s * 0.246), 0.045, 0.0228), r=0.012, bev=0.002, axis="z")
    p.slot("Top", (0, 0, 0.0065), (0.360, 0.220, 0.120))
    return p


if __name__ == "__main__":
    lib.run(PIECES, "BreakRoom")
