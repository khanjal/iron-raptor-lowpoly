"""What people wear far from an office: a trapper hat, a bush hat, a captain's cap, a sailor's cap, a rain hat, a hat with a net against insects, a glass space helmet,
ski goggles, glacier glasses, a trekking pack, a life-support pack, snowshoes on the back, a knitted collar, binoculars, a compass, three patches, a radio and a
rope bracelet (docs/assets/briefs/worn.md, "Explorer").

Run:  python art/scripts/worn_explorer.py
Each item's origin is its wear point, as in worn_hats.py, worn_head.py and worn_body.py.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import explorer_shapes as shapes
import fresh_lib as lib
import holiday_lib as hol
import worn_body as body
import worn_forms as forms
import worn_hats as hats
import worn_head as head
import worn_lib as worn
from fresh_lib import Prop
from mathutils import Vector

PIECES, piece = lib.registry()
WHITE, BLACK, RED, GOLD, STEEL, DARK, CREAM, NAVY = "paint_white", "black", "berry_red", "gold", "metal_galv", "metal_dark", "cream", "navy"
YELLOW, ORANGE, BLUE, GREEN, TAN, TEDDY, PINE, BROWN, LINEN = "paint_yellow", "food_orange", "label_blue", "fabric_green", "tan", "teddy", "pine", "dark_brown", "linen"
LEATHER = "leather_brown"


def rings(*rows):
    return [worn.ring(s, z) for s, z in rows]


# ---- heads ---------------------------------------------------------------------------------------------------------------------------

def x_of(turn, scale):
    """Across, on the head's outline: turn goes from the front towards the wearer's left."""
    return forms.HEAD_X * scale * sin(turn) * 1.03


def y_of(turn, scale):
    return -forms.HEAD_Y * scale * cos(turn) * 1.03


@piece("TrapperHat")
def trapper_hat():
    """A winter hat with a turned-up fur front and long fur flaps over the ears."""
    p = Prop("GW_TrapperHat_01")
    worn.shell(p, rings((1.06, -.012), (1.10, .030), (1.09, .076), (.94, .120), (.64, .150), (.24, .166)), TEDDY, BROWN, top=(0, 0, .170))
    fur = []
    for k in range(11):
        a, puff = pi * (k / 10 - .5) * .80, .004 * (k % 2)
        fur.append([(x_of(a, r), -.004 + y_of(a, r), z) for r, z in ((1.02, .002 + puff), (1.20, -.004 + puff), (1.27 + puff, .030), (1.22, .078 - puff), (1.06, .086 - puff))])
    lib.skin(p, CREAM, fur)
    turns = [.30 * pi + 1.40 * pi * k / 14 for k in range(15)]

    def flap(a, r, share):
        """A place on the cloth that hangs over ears and neck: share of the way down, longest at the ears."""
        drop = .085 + .085 * max(0.0, 1 - abs(abs(sin(a)) - 1) * 9)
        return Vector((x_of(a, r), .004 + y_of(a, r), .024 - drop * share))
    out, inside = ([[flap(a, r - .05 * share, share) for a in turns] for share in (1, .5, 0)] for r in (1.15, 1.10))
    for rows, colour, turn in ((out, TEDDY, False), (inside, CREAM, True)):
        for low, high in zip(rows, rows[1:]):
            for k in range(len(turns) - 1):
                face = (low[k], low[k + 1], high[k + 1], high[k])
                hol.facet(p, colour, face[::-1] if turn else face)
    hem = [out[2][0], out[1][0], *out[0], out[1][-1], out[2][-1]]
    lib.sweep(p, CREAM, [q * .985 for q in hem], [.013 if k % 2 else .016 for k in range(len(hem))], n=6)
    return p


@piece("BushHat")
def bush_hat():
    """A wide-brimmed hat with its left side pinned up, a plaited band and a cord under the chin."""
    p = Prop("GW_BushHat_01")
    rim = worn.ring(1.05, .002)

    def out(k, rise):
        """A ring of the brim: turned up against the crown on the wearer's left."""
        row = []
        for q in rim:
            up = max(0.0, min(1.0, (q.x - .055) / .060))
            row.append(Vector((q.x * (1 + (k - 1) * (1 - .78 * up)), q.y * (1 + (k - 1) * .94), .004 - .016 * (k - 1) + rise * up)))
        return row
    worn.brim(p, rim, [out(1.22, .026), out(1.56, .098)], TEDDY, TEDDY)
    worn.shell(p, rings((1.05, -.004), (1.045, .034), (1.00, .084), (.90, .124), (.62, .146)), lambda i, _j: BROWN if i == 0 else TEDDY, TEDDY, top=(0, .01, .144))
    lib.lathe(p, GOLD, [(.156, .013), (.171, .013), (.174, .008)], centre=(0, .078), axis="x", n=10)
    for side in (1, -1):
        lib.sweep(p, BLACK, [(side * .148, .010, .002), (side * .134, -.010, -.100), (side * .118, -.020, -.138), (side * .086, -.050, -.216), (side * .010, -.070, -.262)], .0036, n=4)
    lib.sweep(p, GOLD, [(0, -.070, -.252), (0, -.071, -.282)], [.0080, .0070], n=6)
    return p


@piece("CaptainCap")
def captain_cap():
    """A ship captain's cap: a flat white top wider than its band, a black peak, a gold cord and a gold anchor."""
    p = Prop("GW_CaptainCap_01")

    def tipped(scale, z, rise):
        """A ring whose front stands higher than its back."""
        return [Vector((q.x, q.y, z - rise * q.y / .16)) for q in worn.ring(scale, 0)]
    rows = [worn.ring(1.05, -.012), worn.ring(1.055, .044), tipped(1.24, .082, .016), tipped(1.30, .100, .020), tipped(1.20, .118, .022), tipped(.60, .140, .012)]
    worn.shell(p, rows, lambda i, _j: NAVY if i == 0 else WHITE, NAVY, top=(0, 0, .144))
    hats.peak(p, BLACK, BLACK, .074, half=5, drop=.030, start=(1.06, -.004))
    arc = worn.ring(1.085, .012)
    lib.sweep(p, GOLD, [arc[k % 16] for k in range(-4, 5)], .0052, n=5)
    for k in (-4, 4):
        hol.ball(p, GOLD, arc[k % 16], .0085, n=6)
    shapes.anchor(p, GOLD, .046, lambda x, z: Vector((x, -.1755 - .14 * max(0.0, z - .046), z + .046)), .006)
    return p


@piece("SailorCap")
def sailor_cap():
    """A sailor's round white cap with its brim turned up all round."""
    p = Prop("GW_SailorCap_01")
    worn.shell(p, rings((1.05, -.008), (1.05, .050), (.99, .100), (.80, .134), (.40, .152)), LINEN, LINEN, top=(0, 0, .156))
    outer, inner = rings((1.06, -.010), (1.13, .000), (1.20, .066), (1.19, .072)), rings((1.165, .068), (1.07, .010))
    hol.surface(p, [*outer, *inner, outer[0]], lambda i, _j: NAVY if i == 2 else WHITE)
    for k in range(16):
        q = worn.ring(1.20, .066)[k]
        if k in (4, 12):
            lib.sweep(p, LINEN, [Vector((q.x * .945, q.y, .002)), Vector((q.x * 1.002, q.y, .066))], .0030, n=4)
    return p


@piece("RainHat")
def rain_hat():
    """A fisherman's rain hat: seams over the crown, a brim that is short in front and runs far down the neck."""
    p = Prop("GW_RainHat_01")
    worn.shell(p, rings((1.05, -.006), (1.07, .034), (1.02, .086), (.82, .130), (.46, .154)), YELLOW, NAVY, top=(0, 0, .164))
    rim = worn.ring(1.05, .002)

    def out(share):
        return [Vector((q.x * (1 + .34 * share), q.y * (1 + share * (.30 if q.y < 0 else .62)), .002 - share * (.016 + .046 * max(0.0, q.y / .16) + .010 * abs(q.x) / .14))) for q in rim]
    worn.brim(p, rim, [out(.5), out(1)], YELLOW, NAVY)
    lib.sweep(p, YELLOW, out(1), .0050, n=4, closed=True)
    for k in range(0, 16, 2):
        lib.sweep(p, YELLOW, [worn.ring(s, z)[k] for s, z in ((1.065, .006), (1.085, .034), (1.035, .088), (.832, .134), (.466, .159))] + [Vector((0, 0, .166))], .0042, n=4)
    hol.ball(p, YELLOW, (0, 0, .166), .011, n=6)
    return p


@piece("NetHat")
def net_hat():
    """A hat against insects: a round brim with a fine dark net that hangs to the shoulders, drawn together by a cord."""
    p = Prop("GW_NetHat_01")
    rim = worn.ring(1.05, .002)
    edge = [Vector((q.x * 1.52, q.y * 1.42, -.006)) for q in rim]
    worn.brim(p, rim, edge, TAN, TAN)
    worn.shell(p, rings((1.05, -.004), (1.045, .030), (1.00, .080), (.84, .122), (.48, .144)), lambda i, _j: PINE if i == 0 else TAN, TAN, top=(0, 0, .150))
    fall = [[Vector((q.x * k, q.y * k + back, z)) for q in edge] for k, back, z in ((1.0, 0, -.006), (1.03, 0, -.090), (.99, .004, -.165), (.80, .010, -.236))]
    hol.surface(p, fall[::-1], lambda _i, _j: "clear_tint")
    lib.sweep(p, TAN, edge, .0050, n=3, closed=True)
    lib.sweep(p, PINE, fall[-1], .0046, n=4, closed=True)
    for row in fall[1:3]:
        lib.sweep(p, "khaki_dark", [q * 1.002 for q in row], .0015, n=3, closed=True)
    for k in (2, 6, 10, 14):
        lib.sweep(p, "khaki_dark", [row[k] * 1.004 for row in fall], .0015, n=3)
    return p


@piece("BubbleHelmet")
def bubble_helmet():
    """A clear space helmet on a ring that rests on the shoulders, with two hose sockets, a light and a red catch."""
    p = Prop("GW_BubbleHelmet_01")
    middle = (0, .012)
    lib.lathe(p, "clear_glass", [(-.262, .172), (-.212, .202), (-.110, .234), (.000, .242), (.095, .216), (.165, .154), (.204, .078), (.216, .020)], centre=middle, n=18)
    lib.lathe(p, WHITE, [(-.296, .186), (-.290, .204), (-.264, .208), (-.248, .196), (-.248, .172), (-.296, .168)], centre=middle, n=18, wrap=True)
    lib.lathe(p, STEEL, [(-.252, .190), (-.240, .189), (-.240, .176), (-.252, .175)], centre=middle, n=18, wrap=True)
    for side in (1, -1):
        lib.sweep(p, ORANGE, [(side * .136, -.130, -.274), (side * .150, -.145, -.276), (side * .160, -.156, -.279)], [.020, .020, .015], n=8)
        lib.sweep(p, DARK, [(side * .158, -.154, -.2785), (side * .166, -.162, -.2805)], .0110, n=8)
    lib.block(p, RED, (-.020, -.208, -.286), (.020, -.188, -.262), cut=.004)
    lib.block(p, WHITE, (.236, -.022, .020), (.268, .040, .068), cut=.006)
    lib.lathe(p, "glow_white", [(-.0215, .017), (-.0275, .014)], centre=(.252, .044), axis="y", n=8)
    lib.sweep(p, WHITE, [(.250, .012, .026), (.251, .012, -.060), (.240, .012, -.150), (.210, .012, -.236), (.198, .012, -.262)], .0080, n=5)
    return p


# ---- face ----------------------------------------------------------------------------------------------------------------------------

@piece("SkiGoggles")
def ski_goggles():
    """Ski goggles: one broad curved lens with a streak of light on it, a soft frame and a wide strap."""
    p = Prop("GW_SkiGoggles_01")

    def at(x, z, ahead=0.0):
        """A place on the curved front."""
        return Vector((x, head.LENS_Y - .020 - ahead + 3.2 * x * x + 90 * x ** 4, z))
    half = [(0, -.012), (.018, -.020), (.034, -.034), (.064, -.032), (.084, -.014), (.088, .014), (.074, .036), (.038, .044), (0, .045)]
    outline = half + [(-x, z) for x, z in half[-2:0:-1]]
    columns = (-.082, -.060, -.036, -.014, .014, .036, .060, .082)

    def edge(x, upper):
        """The height of the outline over (upper) or under x."""
        rows = sorted((a, b) for a, b in (half[4:] if upper else half[:6]))
        return forms.table(rows, abs(x))
    low, high = ([at(x, edge(x, upper)) for x in columns] for upper in (False, True))
    lens = [low, [a.lerp(b, .5) for a, b in zip(low, high)], high]
    for a, b in zip(lens, lens[1:]):
        for j in range(len(columns) - 1):
            hol.facet(p, ORANGE, (a[j], a[j + 1], b[j + 1], b[j]))
    for x, wide in ((.026, .012), (.048, .005)):
        corners = [(x, -.014), (x + wide, -.014), (x + wide + .016, .030), (x + .016, .030)]
        hol.facet(p, CREAM, [at(a, b, .0016) for a, b in corners])
    ring = [at(x, z) for x, z in outline]
    lib.sweep(p, WHITE, ring, .0074, n=6, closed=True)
    hol.surface(p, [[q + Vector((0, .026 - 1.1 * q.x * q.x, 0)) for q in ring], ring], lambda _i, _j: DARK)
    for side in (1, -1):
        path = [(side * .088, .004, .006), (side * .116, .036, .008), (side * .137, .110, .010), (side * .134, .190, .012), (side * .082, .262, .014), (0, .276, .014)]
        worn.ribbon(p, BLUE, path, [(side, -.8, 0), (side, -.5, 0), (side, 0, 0), (side, .4, 0), (side * .5, 1, 0), (0, 1, 0)], .034, .005)
    return p


@piece("GlacierGlasses")
def glacier_glasses():
    """Round dark glasses for snow and ice, with leather shields at the sides and over the nose."""
    p = Prop("GW_GlacierGlasses_01")
    y = head.LENS_Y
    head.rims(p, STEEL, BLACK, lib.oval(14, .035, .035), thick=.0036)
    head.temples(p, STEEL, thick=.0032)
    for side in (1, -1):
        front = [Vector((side * (head.EYE_X + .035 * cos(a)), y + .001, .035 * sin(a))) for a in (pi * (k / 8 - .5) * .80 for k in range(9))]
        back = [Vector((side * (.108 + .008 * cos(a)), y + .034, .024 * sin(a))) for a in (pi * (k / 8 - .5) for k in range(9))]
        over = [[q + Vector((side * .0022, 0, 0)) for q in row] for row in (front, back)]
        for k in range(8):
            for near, far, turn in ((front, back, side < 0), (over[0], over[1], side > 0)):
                face = (near[k], far[k], far[k + 1], near[k + 1])
                hol.facet(p, LEATHER, face if turn else face[::-1])
        lib.sweep(p, LEATHER, [q + Vector((side * .0011, 0, 0)) for q in back], .0024, n=4)
    worn.flat(p, LEATHER, [(-.016, -.014), (.016, -.014), (.011, .014), (-.011, .014)], y - .006, .005)
    return p


# ---- back ----------------------------------------------------------------------------------------------------------------------------

@piece("TrekPack")
def trek_pack():
    """A tall pack for a long walk: a lid, a front pocket, side pockets with a bottle, a rolled mat below and a cup on the strap."""
    p = Prop("GW_TrekPack_01")
    body.straps(p, BLACK)

    def level(z, wide, near, far, cut=.026):
        return [(x, y, z) for x, y in lib.chamfered(0, (near + far) / 2, wide, (far - near) / 2, cut)]
    lib.skin(p, PINE, [level(-.412, .120, .008, .112), level(-.394, .138, .002, .126), level(-.200, .142, .002, .130), level(-.030, .136, .004, .126), level(-.006, .128, .008, .120)])
    lib.skin(p, GREEN, [level(-.020, .146, .004, .138), level(.018, .142, .006, .136), level(.040, .110, .016, .112), level(.046, .080, .030, .096)])
    lib.skin(p, GREEN, [level(-.378, .088, .122, .160, .012), level(-.364, .096, .122, .170, .014), level(-.230, .096, .122, .166, .014), level(-.212, .082, .122, .150, .010)])
    for x in (.056, -.056):
        lib.sweep(p, BLACK, [(x, .137, .024), (x, .142, -.030), (x, .134, -.120), (x, .134, -.218)], .0062, n=4)
        lib.block(p, STEEL, (x - .011, .130, -.100), (x + .011, .1445, -.078))
    for side in (1, -1):
        lib.skin(p, GREEN, [level_at(side, *row) for row in ((-.384, .024, .034), (-.370, .030, .042), (-.280, .032, .044))])
    lib.lathe(p, ORANGE, [(-.300, .024), (-.190, .024), (-.172, .015), (-.160, .015)], centre=(-.166, .066), n=8)
    lib.lathe(p, WHITE, [(-.164, .017), (-.146, .017)], centre=(-.166, .066), n=8)
    lib.lathe(p, YELLOW, [(-.190, .046), (-.184, .050), (.184, .050), (.190, .046)], centre=(.068, -.456), axis="x", n=10)
    for x in (.090, -.090):
        lib.lathe(p, BLACK, [(x - .010, .0530), (x + .010, .0530)], centre=(.068, -.456), axis="x", n=10)
        lib.block(p, BLACK, (x - .010, .050, -.418), (x + .010, .086, -.400))
    lib.lathe(p, RED, [(-.246, .028), (-.196, .032), (-.196, .028), (-.238, .024)], centre=(.168, .100), n=8)
    lib.sweep(p, RED, [(.196, .100, -.204), (.214, .100, -.212), (.212, .100, -.234), (.194, .100, -.240)], .0040, n=5)
    lib.sweep(p, BLACK, [(.138, .100, -.150), (.156, .100, -.172), (.166, .100, -.200)], .0036, n=4)
    return p


def level_at(side, z, wide, deep):
    """A ring of a side pocket of the trekking pack."""
    ring = [(side * (.136 + x), .066 + y, z) for x, y in lib.chamfered(wide / 2, 0, wide / 2 + .006, deep, .010)]
    return ring if side > 0 else ring[::-1]


@piece("LifePack")
def life_pack():
    """An astronaut's life-support pack: a white box with two tanks, a panel of lights and two hoses."""
    p = Prop("GW_LifePack_01")
    body.straps(p, "office_grey")

    def level(z, wide, near, far, cut=.030):
        return [(x, y, z) for x, y in lib.chamfered(0, (near + far) / 2, wide, (far - near) / 2, cut)]
    lib.skin(p, WHITE, [level(-.430, .136, .010, .100), level(-.412, .152, .002, .114), level(-.070, .152, .002, .114), level(-.044, .132, .010, .096)])
    for side in (1, -1):
        lib.lathe(p, "office_grey", [(-.400, .020), (-.384, .034), (-.150, .034), (-.122, .014)], centre=(side * .080, .132), n=8)
        for z in (-.350, -.200):
            lib.lathe(p, ORANGE, [(z, .0365), (z + .024, .0365)], centre=(side * .080, .132), n=8)
        lib.sweep(p, DARK, [(side * .080, .132, -.124), (side * .080, .134, -.098), (side * .062, .120, -.082), (side * .050, .100, -.090)], .0070, n=5)
        lib.sweep(p, BLUE if side > 0 else RED, [(side * .070, .060, -.052), (side * .080, .060, -.024), (side * .124, .056, -.014), (side * .166, .052, -.060), (side * .176, .052, -.180), (side * .166, .054, -.280), (side * .148, .056, -.300)], .0105, n=5)
    lib.block(p, DARK, (-.036, .108, -.330), (.036, .1240, -.160), cut=.005)
    for z, colour in ((-.186, "glow_green"), (-.212, "glow_amber"), (-.238, "glow_red")):
        lib.lathe(p, colour, [(.1235, .0085), (.1275, .0070)], centre=(-.014, z), axis="y", n=6)
        lib.block(p, WHITE, (.004, .1230, z - .003), (.026, .1250, z + .003))
    lib.lathe(p, WHITE, [(.1235, .022), (.1265, .020)], centre=(0, -.290), axis="y", n=8)
    lib.block(p, RED, (-.0018, .1255, -.290), (.0018, .1280, -.273))
    return p


@piece("BackSnowshoes")
def back_snowshoes():
    """A pair of snowshoes carried side by side on the back."""
    p = Prop("GW_BackSnowshoes_01")
    body.thin_straps(p, BROWN)
    for side in (1, -1):
        turn = side * .10

        def spot(a, b, out, side=side, turn=turn):
            return Vector((side * .096 + a * cos(turn) + b * sin(turn), .056 + out, -.215 - a * sin(turn) + b * cos(turn)))
        shapes.snowshoe(p, TAN, CREAM, BROWN, spot, .54)
    for z in (-.262, -.120):
        lib.block(p, BROWN, (-.150, .008, z - .010), (.150, .050, z + .010), cut=.002)
    return p


# ---- neck and chest ------------------------------------------------------------------------------------------------------------------

@piece("KnitCollar")
def knit_collar():
    """A thick knitted collar in three loose rolls."""
    p = Prop("GW_KnitCollar_01")
    n = 16
    for z, r, thick, colour, lean in ((.000, .126, .030, TEDDY, .010), (.025, .119, .029, CREAM, -.008), (.046, .113, .026, TEDDY, .006)):
        path = [Vector((r * sin(2 * pi * k / n), .016 - r * .96 * cos(2 * pi * k / n), z - lean * sin(2 * pi * k / n) - .012 * cos(2 * pi * k / n))) for k in range(n)]
        lib.sweep(p, colour, path, [thick * (1 if k % 2 else .90) for k in range(n)], n=7, closed=True)
    return p


SIDE_STRAND = (*forms.STRAND[:5], (.074, -.110, -.050), (.066, -.142, -.100), (.054, -.166, -.150), (.044, -.182, -.200), (.040, -.190, -.246))


@piece("NeckBinoculars")
def neck_binoculars():
    """Binoculars hanging on the chest from a strap."""
    p = Prop("GW_NeckBinoculars_01")
    path = [Vector(q) + Vector((0, -.003 if k > 2 else 0, .003 if k < 4 else 0)) for k, q in enumerate(SIDE_STRAND)]
    for run in (path, worn.mirror(path)):
        worn.ribbon(p, TEDDY, run, [Vector((q.x, q.y - .02, max(q.z, 0) * 2)) for q in map(Vector, run)], .016, .003)
    for side in (1, -1):
        at = (side * .036, -.226)
        lib.lathe(p, BLACK, [(-.248, .0165), (-.240, .0190), (-.226, .0190), (-.222, .0165)], centre=at, n=10)
        lib.lathe(p, PINE, [(-.392, .0285), (-.388, .0300), (-.340, .0280), (-.300, .0250), (-.262, .0210), (-.244, .0170)], centre=at, n=10)
        lib.lathe(p, BLACK, [(-.396, .0285), (-.395, .0312), (-.376, .0312), (-.374, .0285)], centre=at, n=10)
        lib.lathe(p, "glass", [(-.3975, .0235), (-.394, .0250)], centre=at, n=10)
        lib.sweep(p, STEEL, [(side * .040, -.190, -.240), (side * .042, -.198, -.252), (side * .040, -.210, -.262)], .0044, n=5)
    lib.block(p, BLACK, (-.024, -.236, -.330), (.024, -.214, -.268), cut=.004)
    lib.lathe(p, STEEL, [(-.272, .0100), (-.256, .0100), (-.254, .0080)], centre=(0, -.226), n=10)
    return p


@piece("NeckCompass")
def neck_compass():
    """A brass compass on a cord round the neck."""
    p = Prop("GW_NeckCompass_01")
    x, y, z = body.strands(p, LEATHER, width=.007, thick=.0030)
    lib.sweep(p, GOLD, [(x + .010 * sin(pi * k / 3), y - .004, z - .006 + .010 * cos(pi * k / 3)) for k in range(6)], .0022, n=4, closed=True)
    at = z - .046
    lib.lathe(p, GOLD, [(y + .002, .027), (y, .0300), (y - .011, .0300), (y - .013, .0280), (y - .013, .0240), (y - .009, .0240)], centre=(x, at), axis="y", n=16)
    face = y - .0095
    worn.flat(p, CREAM, lib.circle(16, .0245, x, at), face + .003, .004)
    face -= .001
    for turn in range(4):
        a = pi / 2 * turn
        worn.mark(p, DARK, [(x + .0200 * sin(a) + .0016 * cos(a), at + .0200 * cos(a) - .0016 * sin(a)), (x + .0200 * sin(a) - .0016 * cos(a), at + .0200 * cos(a) + .0016 * sin(a)),
                            (x + .0140 * sin(a) - .0016 * cos(a), at + .0140 * cos(a) + .0016 * sin(a)), (x + .0140 * sin(a) + .0016 * cos(a), at + .0140 * cos(a) - .0016 * sin(a))], worn.front(face))
    way, across = Vector((.38, .92)).normalized(), Vector((.92, -.38)).normalized()
    for colour, share in ((RED, 1), (NAVY, -1)):
        tip = way * .0165 * share
        worn.flat(p, colour, [(x + q.x, at + q.y) for q in ((tip, -across * .0042, across * .0042) if share > 0 else (tip, across * .0042, -across * .0042))], face + .0004, .0022)
    lib.lathe(p, GOLD, [(face, .0032), (face - .0032, .0026)], centre=(x, at), axis="y", n=6)
    return p


def patch(key, edge, ground, *layers):
    """A round stitched patch: a thick rim, a ground and what is stitched on it, (colour, outline) each: a second layer only for what lies over the first."""
    p = Prop(key)
    lib.lathe(p, edge, [(0, .0345), (-.0040, .0350), (-.0052, .0335), (-.0052, .0305), (-.0036, .0300)], axis="y", n=18)
    worn.flat(p, ground, lib.circle(18, .0305), -.0005, .0035)
    for k, marks in enumerate(layers):
        for colour, outline in marks:
            worn.mark(p, colour, outline, worn.front(-.0040 - .0002 * k))
    return p


def under_arc(low, r=.0300, steps=8):
    """The lower part of a circle, up to a height."""
    reach = (r * r - low * low) ** .5
    return [(-reach, low)] + [(r * cos(a), r * sin(a)) for a in (pi + (pi * k / steps) for k in range(steps + 1)) if r * sin(a) < low - 1e-4] + [(reach, low)]


@piece("PatchPeak")
def patch_peak():
    """A snowy mountain under a yellow sun."""
    return patch("GW_Patch_01", RED, "tile_blue", [(YELLOW, lib.circle(10, .0065, .013, .015)), (NAVY, [(-.026, -.012), (.022, -.012), (-.003, .018)])], [(WHITE, [(-.0105, .009), (-.0055, .0060), (-.002, .0100), (.0042, .0094), (-.003, .018)]),
                                                     (PINE, under_arc(-.0115))])


@piece("PatchMoon")
def patch_moon():
    """A moon with craters and a small rocket beside it."""
    return patch("GW_Patch_02", WHITE, NAVY, [(CREAM, lib.circle(14, .0155, -.011, -.005)), (RED, [(.007, .001), (.019, .001), (.019, .013), (.013, .023), (.007, .013)]), (ORANGE, [(.008, 0), (.013, -.011), (.018, 0)])],
                 [("fur_grey", lib.circle(8, .0038, -.016, -.001)), ("fur_grey", lib.circle(8, .0030, -.007, -.011))])


@piece("PatchSea")
def patch_sea():
    """A white sail over blue waves."""
    return patch("GW_Patch_03", YELLOW, "water_blue", [(WHITE, [(.001, -.006), (.016, -.006), (.001, .022)]), (RED, [(-.001, -.006), (-.001, .017), (-.011, -.006)]), (LEATHER, [(-.016, -.008), (-.011, -.015), (.013, -.015), (.018, -.008)])],
                 [(BLUE, under_arc(-.0135))])


@piece("ChestRadio")
def chest_radio():
    """A walkie-talkie clipped to the chest."""
    p = Prop("GW_ChestRadio_01")
    lib.block(p, DARK, (-.014, -.006, -.016), (.014, .001, .030))
    lib.block(p, YELLOW, (-.026, -.028, -.056), (.026, -.004, .038), cut=.005)
    lib.block(p, BLACK, (-.0215, -.0300, -.050), (.0215, -.0265, .004), cut=.0015)
    for k in range(4):
        lib.block(p, STEEL, (-.014, -.0308, -.044 + .010 * k), (.014, -.0295, -.041 + .010 * k))
    lib.block(p, "glow_green", (-.017, -.0287, .012), (.010, -.0270, .030))
    lib.lathe(p, RED, [(-.0270, .0042), (-.0302, .0036)], centre=(.0185, .021), axis="y", n=8)
    lib.sweep(p, BLACK, [(-.015, -.016, .036), (-.015, -.016, .056), (-.015, -.016, .104)], [.0062, .0050, .0036], n=7)
    lib.lathe(p, BLACK, [(.037, .0070), (.049, .0065)], centre=(.013, -.016), n=8)
    return p


@piece("RopeBracelet")
def rope_bracelet():
    """A bracelet plaited from two cords, with a clasp."""
    p = Prop("GW_RopeBracelet_01")
    r, turns = forms.WRIST + .0085, 32
    for colour, phase in ((ORANGE, 0), (PINE, pi)):
        path = []
        for k in range(turns):
            a, b = 2 * pi * k / turns, phase + 2 * pi * k * 7 / turns
            path.append(((.0056 * sin(b)), (r + .0026 * cos(b)) * sin(a), (r + .0026 * cos(b)) * cos(a)))
        lib.sweep(p, colour, path, .0056, n=4, closed=True)
    lib.block(p, BLACK, (-.0125, -.012, r - .0045), (.0125, .012, r + .0080), cut=.003)
    return p


if __name__ == "__main__":
    common.palette_image()
    lib.run(PIECES, worn.FOLDER)
