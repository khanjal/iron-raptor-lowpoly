"""More lamps for a desk (docs/assets/briefs/desk-lamps.md, with each one's parts and sizes): a gooseneck lamp, a reading lamp with a brass arm, a leaded glass
lamp, a wooden tripod, the moon on a cradle, a salt crystal, jellyfish in a tube, a bunny, a rocket lifting off, a lighthouse, and a fiber optic fountain.

Run through tools/build_site_assets.py, group "desk_lamps". The user sits at -Y and the front of each faces -Y. Lit parts are glow swatches, with a Light
marker where the light is (desk_light.lit).
"""

from math import cos, pi, radians, sin
from pathlib import Path
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import holiday_lib as hol
from decor_shapes import blob, paint, recolour
from desk_kit import arc, disc, move, placed, turn
from desk_light import lit
from fresh_lib import Prop, block, lathe, prism, rod, skin, sweep
from mathutils import Vector

BLACK, DARK, BRASS, WHITE, WARM, COLD, AMBER = "black", "metal_dark", "gold", "paint_white", "glow_warm", "glow_white", "glow_amber"
WALNUT, OAK, GREEN, TEAL, PINK, RED, SHADE = "wood_dark", "wood_light", "pine", "trailer_teal", "pink", "berry_red", "lamp_shade"

SLATE, VIOLET, CYAN = "alien_dark", "glow_violet", "glow_cyan"

PIECES, piece = lib.registry()


def foot(p, colour, radius, tall, centre=(0, 0), n=18):
    """A round weighted foot with a rounded edge."""
    lathe(p, colour, [(0, radius * .96), (tall * .2, radius), (tall * .6, radius), (tall, radius * .80)], centre=centre, n=n)


def bulb(p, colour, at, radius, down=True):
    """A light bulb: a pear that hangs from `at`, or stands on it."""
    way = -1 if down else 1
    lathe(p, colour, [(at[2] + way * radius * k, radius * r) for k, r in ((0, .42), (.55, .50), (1.35, .96), (2.0, .96), (2.6, .45))], centre=at[:2], n=8)


# ===== For reading =================================================================================================================
@piece("LampGooseneck")
def gooseneck():
    """A fifties gooseneck lamp: a heavy round foot with a push button, a ribbed bent neck, a bell shade that looks down in front."""
    p = Prop("GO_Lamp_Gooseneck_01")
    foot(p, GREEN, .082, .026, centre=(0, .045))
    lathe(p, BRASS, [(.024, .012), (.034, .010)], centre=(0, -.008), n=10)
    lathe(p, BRASS, [(.022, .018), (.034, .015), (.046, .009)], centre=(0, .070), n=12)
    path = [(.070, .040), (.072, .120), (.074, .200), (.066, .262), (.040, .306), (.002, .322), (-.036, .310), (-.056, .288)]
    neck = []
    for (y0, z0), (y1, z1) in zip(path, path[1:]):
        neck += [(0, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t) for t in (0, .25, .5, .75)]
    neck.append((0, *path[-1]))
    sweep(p, BRASS, neck, [.0074 if k % 2 else .0056 for k in range(len(neck))], n=6)
    with placed(p, move(0, -.054, .290), turn(-26, "X")):
        lathe(p, GREEN, [(.014, .010), (.008, .018), (-.018, .024), (-.034, .046), (-.066, .066), (-.092, .072), (-.092, .069), (-.066, .063), (-.036, .042), (-.022, .020)], n=16)
        recolour(p, GREEN, WHITE, lambda c, normal: c.z < -.0215 and normal.x * c.x + normal.y * c.y < 0)
        bulb(p, WARM, (0, 0, -.020), .021)
    lit(p, "Bulb", (0, -.082, .228), shape="spot", aim=(0, -.44, -.90))
    return p


@piece("LampReading")
def reading():
    """A brass reading lamp: a round foot, a pole, and an arm that slides on it with a half-round shade at its end."""
    p = Prop("GO_Lamp_Reading_01")
    pole = (.0, .085)
    foot(p, BRASS, .092, .020, centre=pole)
    lathe(p, BRASS, [(.018, .016), (.030, .010), (.036, .0062), (.400, .0062), (.404, .011), (.416, .012), (.424, .005)], centre=pole, n=12)
    block(p, BRASS, (-.011, pole[1] - .013, .322), (.011, pole[1] + .013, .350), cut=.003)                     # the sliding collar and its screw
    lathe(p, BLACK, [(.010, .004), (.022, .004), (.022, .010), (.030, .010)], centre=(pole[1], .336), axis="x", n=10)
    lathe(p, BRASS, [(-.070, .0052), (pole[1] - .008, .0052)], centre=(0, .336), axis="y", n=8)
    centre, half = (-.110, .318), .105
    outer, inner = arc(.046, 0, 180, 9, *centre), arc(.043, 180, 0, 9, *centre)
    prism(p, BRASS, outer + inner, -half, half, plane="x")
    recolour(p, BRASS, WHITE, lambda c, normal: abs(normal.x) < .5 and c.y < -.06 and normal.y * (c.y - centre[0]) + normal.z * (c.z - centre[1]) < 0 and (c.y - centre[0]) ** 2 + (c.z - centre[1]) ** 2 > .0016)
    for s in (-1, 1):
        prism(p, BRASS, arc(.0458, 0, 180, 9, *centre), *sorted((s * half, s * (half - .003))), plane="x")
    lathe(p, WARM, [(-.103, .010), (-.080, .013), (.080, .013), (.103, .010)], centre=(centre[0], centre[1] + .014), axis="x", n=8)
    lit(p, "Tube", (0, centre[0], centre[1]), shape="spot", aim=(0, 0, -1))
    return p


GLASS_ROWS = ((GREEN, RED, GREEN, GREEN), (RED, "golden", RED, GREEN), (SHADE, RED, SHADE, SHADE), (SHADE,) * 4, ("tile_green",) * 4)       # from the rim up, every four pieces a flower


@piece("LampLeaded")
def leaded():
    """A table lamp with a shade of colored glass pieces held in dark lead lines, on a bronze tree-like foot. The pattern is our own."""
    p = Prop("GO_Lamp_Leaded_01")
    foot(p, DARK, .078, .014, n=16)
    lathe(p, DARK, [(.012, .060), (.030, .030), (.060, .016), (.150, .012), (.230, .016), (.300, .010)], n=10, phase=.2)
    for k in range(5):                                   # roots that run up the stem
        a = 2 * pi * k / 5
        sweep(p, DARK, [(.072 * cos(a), .072 * sin(a), .012), (.034 * cos(a + .2), .034 * sin(a + .2), .034), (.012 * cos(a + .5), .012 * sin(a + .5), .100)], [.007, .008, .004], n=5)
    n, shape = 16, ((.262, .150), (.288, .146), (.320, .128), (.350, .098), (.374, .060), (.386, .026))
    rings = [[Vector((r * cos(2 * pi * k / n), r * sin(2 * pi * k / n), z)) for k in range(n)] for z, r in shape]
    hol.surface(p, rings, lambda row, k: GLASS_ROWS[row][k % 4])
    inner = [[q - Vector((q.x, q.y, 0)).normalized() * .003 - Vector((0, 0, .001 if i else 0)) for q in ring] for i, ring in enumerate(rings)]
    hol.surface(p, inner, lambda _row, _k: WARM, flip=True)
    hol.surface(p, [inner[0], rings[0]], lambda _row, _k: DARK)
    for z, r in shape[1:-1]:                             # the lead: rings, and ribs between the pieces
        sweep(p, DARK, [(r * cos(2 * pi * k / n), r * sin(2 * pi * k / n), z) for k in range(n)], .0022, n=3, closed=True)
    for k in range(0, n, 2):
        sweep(p, DARK, [(r * cos(2 * pi * k / n), r * sin(2 * pi * k / n), z) for z, r in shape], .0022, n=3)
    lathe(p, DARK, [(.380, .030), (.390, .028), (.396, .008), (.404, .010), (.414, .004)], n=10)
    sweep(p, DARK, [(0, 0, .296), (0, 0, .384)], .006, n=6)
    bulb(p, WARM, (0, 0, .350), .016)
    lit(p, "Bulb", (0, 0, .300))
    return p


@piece("LampTripod")
def tripod():
    """A table lamp on three splayed wooden legs, with a cloth drum for a shade."""
    p = Prop("GO_Lamp_Tripod_01")
    for k in range(3):
        a = pi / 2 + 2 * pi * k / 3
        sweep(p, OAK, [(.104 * cos(a), .104 * sin(a), .0023), (.060 * cos(a), .060 * sin(a), .110), (.014 * cos(a), .014 * sin(a), .222)], [.0066, .0092, .0078], n=6)
    lathe(p, BRASS, [(.206, .022), (.211, .026), (.222, .026), (.230, .014), (.262, .011)], n=12)
    low, high = (.222, .112), (.376, .090)
    lathe(p, SHADE, [low, high, (high[0], high[1] - .003), (low[0], low[1] - .003)], n=20, wrap=True)
    recolour(p, SHADE, WARM, lambda c, normal: normal.x * c.x + normal.y * c.y < 0)
    for z, r in (low, high):
        lathe(p, TEAL, [(z - .004, r + .0012), (z + .004, r + .0006), (z + .004, r - .004), (z - .004, r - .004)], n=20, wrap=True)
    for k in range(3):                                   # the ring that carries the shade
        a = pi / 6 + 2 * pi * k / 3
        sweep(p, BRASS, [(.008 * cos(a), .008 * sin(a), .258), (.100 * cos(a), .100 * sin(a), .290)], .0018, n=4)
    bulb(p, WARM, (0, 0, .260), .020, down=False)
    lit(p, "Bulb", (0, 0, .300))
    return p


# ===== For the mood ================================================================================================================
@piece("LampMoon")
def moon():
    """A lit moon with its darker seas, on a small wooden cradle."""
    p = Prop("GO_Lamp_Moon_01")
    middle, radius = (0, 0, .112), .082
    lathe(p, COLD, [(middle[2] - radius * cos(pi * k / 12), max(.0012, radius * sin(pi * k / 12))) for k in range(13)], n=18, phase=.1)

    def sea(u, v, wide, tall, phase):
        """A sea with an uneven shore."""
        return "fabric_grey", [(u + wide * (.88 + .12 * sin(3 * a + phase)) * cos(a), middle[2] + v + tall * (.88 + .12 * cos(2 * a + phase)) * sin(a)) for a in (2 * pi * k / 11 for k in range(11))]
    near = [sea(-.026, .030, .027, .021, 0), sea(.016, .034, .014, .012, 1), sea(.034, .014, .012, .016, 2), sea(-.046, -.004, .012, .027, 3), sea(-.014, -.028, .016, .010, 4), sea(.052, -.010, .007, .009, 5), sea(.012, -.052, .006, .005, 1)]
    paint(p, COLD, near, view=(0, -1, 0), where=lambda c: c.y < 0)
    paint(p, COLD, [sea(.030, .018, .009, .008, 1), sea(-.024, -.016, .007, .009, 2)], view=(0, 1, 0), where=lambda c: c.y > 0)             # the far side has few
    for s in (-1, 1):                                    # two crossed boards, hollowed for the ball
        across = [(-.075, .0), (-.052, 0), (-.046, .012), (.046, .012), (.052, 0), (.075, 0), (.078, .030), (.070, .058)] + [(.0812 * sin(radians(a)), .112 - .0812 * cos(radians(a))) for a in (46, 30, 15, 0, -15, -30, -46)] + [(-.070, .058), (-.078, .030)]
        with placed(p, turn(45 * s, "Z")):
            prism(p, WALNUT, across, -.006 - .0002 * (s > 0), .006 + .0002 * (s > 0), plane="y")
    lit(p, "Moon", middle, colour="cool")
    return p


@piece("LampSalt")
def salt():
    """A lamp of rough salt crystal, orange from the light in it, on a round wooden foot."""
    p = Prop("GO_Lamp_Salt_01")
    lathe(p, WALNUT, [(0, .062), (.004, .066), (.014, .066), (.020, .060)], n=14)
    rng, n = random.Random(8), 9
    rows = []
    for z, r in ((.018, .050), (.045, .061), (.085, .058), (.125, .049), (.160, .037), (.186, .020)):
        rows.append([Vector((r * rng.uniform(.84, 1.10) * cos(2 * pi * (k + .35 * rng.random()) / n), r * rng.uniform(.84, 1.10) * sin(2 * pi * (k + .35 * rng.random()) / n), z + rng.uniform(-.007, .007) * (z > .03))) for k in range(n)])
    tones = (AMBER, AMBER, "food_orange", WARM, AMBER, "basket_orange")
    for low, high in zip(rows, rows[1:]):
        for k in range(n):
            a, b, c, d = low[k], low[(k + 1) % n], high[(k + 1) % n], high[k]
            for three in ((a, b, c), (a, c, d)):
                hol.facet(p, rng.choice(tones), three)
    hol.fan(p, WARM, rows[-1], Vector((.004, -.003, .204)))
    hol.fan(p, AMBER, rows[0], Vector((0, 0, .018)), flip=True)
    sweep(p, BLACK, [(0, .060, .008), (.010, .092, .004), (.030, .120, .0035), (.052, .140, .0035)], .0032, n=5)
    block(p, BLACK, (.046, .134, .0), (.062, .160, .011), cut=.003)
    lit(p, "Crystal", (0, 0, .100), colour="amber")
    return p


@piece("LampJellyfish")
def jellyfish():
    """Three glowing jellyfish drifting in a tube of water between a dark foot and a dark lid."""
    p = Prop("GO_Lamp_Jellyfish_01")
    lathe(p, SLATE, [(0, .060), (.004, .063), (.036, .063), (.046, .054), (.046, .046)], n=18)
    lathe(p, COLD, [(.0445, .044), (.0475, .044)], n=14)
    lathe(p, SLATE, [(.306, .054), (.310, .057), (.326, .057), (.332, .050)], n=18)
    lathe(p, "clear_water", [(.046, .050), (.308, .050)], n=18)
    for x, y, z, r, colour, lean in ((-.010, -.006, .258, .034, VIOLET, .005), (.014, .006, .172, .028, CYAN, -.005), (-.014, .002, .098, .021, AMBER, .004)):
        lathe(p, colour, [(z + r * .80, r * .25), (z + r * .62, r * .66), (z + r * .22, r * .96), (z - r * .10, r), (z - r * .02, r * .70), (z + r * .30, r * .20)], centre=(x, y), n=10)
        for k in range(5):
            a = 2 * pi * k / 5
            u, v, long = x + r * .62 * cos(a), y + r * .62 * sin(a), r * (2.1 + .35 * (k % 3))
            sweep(p, colour, [(u, v, z + r * .08), (u + lean, v - lean, z - long * .35), (u - lean, v + lean * .5, z - long * .7), (u + lean, v, z - long)], [.0016, .0014, .0011, .0006], n=3)
    for x, y, z, r in ((.036, -.008, .100, .0032), (.031, -.014, .122, .0024), (.034, -.006, .236, .0034), (-.036, -.006, .150, .0026), (-.032, -.014, .190, .0030)):
        hol.ball(p, "clear_white", (x, y, z), r, n=5)                                                              # bubbles
    lit(p, "Water", (0, 0, .180), colour="violet")
    return p


@piece("LampBunny")
def bunny():
    """A soft round bunny that glows, sitting up with its ears back, pink cheeks and a button nose."""
    p = Prop("GO_Lamp_Bunny_01")
    lathe(p, WARM, [(0, .046), (.006, .058), (.030, .068), (.062, .066), (.092, .050), (.106, .038)], n=16)
    blob(p, WARM, (0, -.004, .138), (.050, .046, .044), n=14, rings=5)
    for s in (-1, 1):
        skin(p, WARM, [[Vector((s * (.020 + .30 * t) + w * cos(a), .006 + .55 * t + d * sin(a), .168 + t * 1.0)) for a in [2 * pi * k / 8 for k in range(8)]] for t, w, d in ((0, .011, .008), (.022, .0155, .009), (.050, .015, .008), (.072, .008, .005))])
        hol.ball(p, WARM, (s * .030, -.056, .016), .0165, n=8, squash=.95)                                           # feet
        blob(p, WARM, (s * .040, -.046, .066), (.012, .016, .010), n=7, rings=2, rot=(25, 0, 0))                     # paws
        paint(p, WARM, [(PINK, [(s * u, v) for u, v in ((.0165, .174), (.0235, .174), (.0325, .196), (.0375, .214), (.0345, .222), (.0285, .216), (.0215, .196))][::s])], view=(0, -1, 0), where=lambda c, s=s: c.z > .1775 and c.x * s > 0)
    hol.ball(p, WARM, (0, .070, .034), .017, n=8)
    face = [(BLACK, disc(.0052, 8, s * .020, .146)) for s in (-1, 1)] + [(PINK, disc(.0070, 8, s * .0325, .131)) for s in (-1, 1)] + [(RED, [(-.0042, .1375), (0, .1325), (.0042, .1375)])]
    paint(p, WARM, face, view=(0, -1, 0), where=lambda c: c.y < -.008 and .110 < c.z < .170)
    lit(p, "Bunny", (0, 0, .080), reach=1.5)
    return p


@piece("LampRocket")
def rocket():
    """A rocket on its way up: it stands on a lit column of fire in a heap of glowing smoke."""
    p = Prop("GO_Lamp_Rocket_01")
    foot(p, SLATE, .078, .016, n=16)
    rng = random.Random(3)
    puffs = [(.050 * cos(2 * pi * k / 7), .050 * sin(2 * pi * k / 7), .030, .024 + .005 * rng.random()) for k in range(7)]
    puffs += [(.026 * cos(2 * pi * k / 4 + .4), .026 * sin(2 * pi * k / 4 + .4), .052, .023 + .004 * rng.random()) for k in range(4)]
    for k, (x, y, z, r) in enumerate(puffs):
        hol.ball(p, WARM if k % 3 else COLD, (x, y, z), r, n=7)
    lathe(p, AMBER, [(.040, .020), (.080, .014), (.118, .018), (.150, .012)], n=8)
    low = .140
    lathe(p, DARK, [(low, .013), (low + .010, .016), (low + .016, .010)], n=10)
    lathe(p, WHITE, [(low + .012, .016), (low + .030, .023), (low + .072, .026), (low + .110, .0205)], n=12)
    lathe(p, RED, [(low + .110, .0205), (low + .136, .0125), (low + .156, .0030)], n=12)
    lathe(p, RED, [(low + .034, .0228), (low + .036, .0252), (low + .044, .0258), (low + .046, .0240)], n=12)
    for k in range(3):                                   # the fins
        with placed(p, turn(90 + 120 * k, "Z")):
            prism(p, RED, [(.016, low + .060), (.022, low + .062), (.050, low + .018), (.050, low - .012), (.040, low + .002), (.015, low + .018)], -.0026, .0026, plane="y")
    lathe(p, BRASS, [(-.0305, .0075), (-.0285, .0100), (-.0200, .0100)], centre=(0, low + .082), axis="y", n=10)
    paint(p, BRASS, [(CYAN, disc(.0060, 8, 0, low + .082))], view=(0, -1, 0))
    lit(p, "Fire", (0, 0, .090), colour="amber")
    return p


@piece("LampLighthouse")
def lighthouse():
    """A striped lighthouse on a rock in the sea: the light is in its lantern room, under a red cap."""
    p = Prop("GO_Lamp_Lighthouse_01")
    lathe(p, "fabric_blue", [(0, .070), (.004, .074), (.010, .072), (.014, .060)], n=14)
    rng = random.Random(5)
    for k in range(9):                                   # surf round the rock
        a = 2 * pi * k / 9
        hol.ball(p, WHITE, (.060 * cos(a), .060 * sin(a), .0125), .0062 + .002 * rng.random(), n=6, squash=.6)
    rows = [[Vector((r * rng.uniform(.88, 1.06) * cos(2 * pi * k / 9 + .2), r * rng.uniform(.88, 1.06) * sin(2 * pi * k / 9 + .2), z)) for k in range(9)] for z, r in ((.010, .060), (.028, .053), (.044, .040))]
    skin(p, "rock", rows)
    low, high, wide, thin = .042, .214, .0315, .0215

    def wall(z):
        return wide + (thin - wide) * (z - low) / (high - low)
    for k in range(5):
        a, b = low + (high - low) * k / 5, low + (high - low) * (k + 1) / 5
        lathe(p, (RED, WHITE)[k % 2], [(a, wall(a)), (b, wall(b))], n=14)
    paint(p, RED, [(WALNUT, [(-.007, .043), (.007, .043), (.007, .062), (0, .068), (-.007, .062)])], view=(0, -1, 0), where=lambda c: c.y < 0 and c.z < .075)
    for z in (.094, .163):
        paint(p, WHITE, [(SLATE, [(-.0035, z - .006), (.0035, z - .006), (.0035, z + .004), (0, z + .007), (-.0035, z + .004)])], view=(0, -1, 0), where=lambda c: c.y < 0)
    lathe(p, SLATE, [(.212, .024), (.216, .032), (.221, .032), (.221, .020)], n=14)                                    # the gallery with its rail
    lathe(p, SLATE, [(.236, .0305), (.2385, .0305), (.2385, .0285), (.236, .0285)], n=14, wrap=True)
    for k in range(7):
        a = 2 * pi * k / 7
        rod(p, SLATE, (.0295 * cos(a), .0295 * sin(a), .219), (.0295 * cos(a), .0295 * sin(a), .2375), .0011, n=4)
    lathe(p, WARM, [(.220, .0165), (.252, .0165)], n=10)
    for k in range(5):
        a = 2 * pi * k / 5
        rod(p, SLATE, (.0168 * cos(a), .0168 * sin(a), .220), (.0168 * cos(a), .0168 * sin(a), .253), .0015, n=4)
    lathe(p, RED, [(.250, .0200), (.254, .0215), (.268, .0120), (.276, .0030)], n=12)
    hol.ball(p, SLATE, (0, 0, .278), .0042, n=6)
    lit(p, "Lantern", (0, 0, .236))
    return p


@piece("LampFiber")
def fiber():
    """A fountain of thin glass fibers that bend outwards, each with a point of light at its tip, on a round dark foot."""
    p = Prop("GO_Lamp_Fiber_01")
    lathe(p, SLATE, [(0, .052), (.004, .056), (.040, .050), (.070, .030), (.084, .022), (.084, .015)], n=14)
    lathe(p, VIOLET, [(.0480, .0480), (.0520, .0468), (.0540, .0430), (.0460, .0430)], n=14, wrap=True)
    lathe(p, COLD, [(.078, .0155), (.0850, .0155)], n=10)
    colours = (CYAN, VIOLET, COLD)
    for k in range(30):
        a, far = 2.39996 * k, ((k + .5) / 30) ** .6
        high, reach = .335 - .150 * far ** 2.2, .018 + .135 * far
        way = Vector((cos(a), sin(a), 0))
        root = way * .010 * far + Vector((0, 0, .082))
        path = [root, way * reach * .22 + Vector((0, 0, .082 + (high - .082) * .55)), way * reach * .50 + Vector((0, 0, .082 + (high - .082) * .88)),
                way * reach * .78 + Vector((0, 0, high - .004 * far)), way * reach + Vector((0, 0, high - .030 * far))]
        sweep(p, "clear_tint", path, .0009, n=3)
        tip = path[-1]
        rod(p, colours[k % 3], tip - Vector((0, 0, .0036)), tip + Vector((0, 0, .0036)), .0046, n=5)
    lit(p, "Fibers", (0, 0, .250), colour="violet")
    return p


if __name__ == "__main__":
    import common
    common.palette_image()
    lib.run(PIECES, "Decor")
