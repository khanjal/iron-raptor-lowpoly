"""Things for a desk, a wall or a hand in an office of the neon future (docs/assets/briefs/future-things.md, with each one's parts and sizes): a holographic
globe, a see-through side screen, a clock of glow tubes, a hovering bonsai, holographic koi, a helper robot, data crystals, a plasma globe, a projected
keyboard, a city in a box, a porthole to space, noodles, a lit drink and a clear umbrella with a lit shaft, open and furled.

Run through tools/build_site_assets.py, group "desk_future". The user sits at -Y and the front of each faces -Y.
"""

from math import cos, pi, radians, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import holiday_lib as hol
import worn_lib as worn
from decor_shapes import blob, paint
from fresh_lib import Prop, block, chamfered, lathe, prism, rod, skin, sweep
from mathutils import Vector

CYAN, VIOLET, AMBER, GREEN, RED, LIT, WARM = "glow_cyan", "glow_violet", "glow_amber", "glow_green", "glow_red", "glow_white", "glow_warm"
GLASS, CLEAR, HAZE = "clear_glass", "clear_cyan", "clear_violet"
CASE, DARK, STEEL, SHELL, SCREEN, BLACK, WALNUT, GOLD = "alien_dark", "metal_dark", "metal_galv", "enamel_white", "screen", "black", "wood_dark", "gold"
NAVY, LEAF, MOSS, BARK, PINK, CREAM, LACQUER = "navy", "leaf_dark", "plant_green", "bark", "pink", "cream", "berry_red"
UP, SPIN = (0, 0, 1), "spin"

PIECES, piece = lib.registry()


def around(turn, radius, z):
    return Vector((radius * cos(turn), radius * sin(turn), z))


def hoop(p, colour, radius, z, thick, n=20, centre=(0.0, 0.0)):
    """A thin lit ring lying level."""
    lathe(p, colour, [(z - thick, radius - thick), (z - thick, radius + thick), (z + thick, radius + thick), (z + thick, radius - thick)], centre=centre, n=n, wrap=True)


def over(lat, lon, radius, mid):
    """A point of a globe; 180 degrees of longitude, counted from its edge, lie at the front."""
    a, b = radians(lat), radians(lon - 270)
    return around(b, radius * cos(a), mid + radius * sin(a))


def puck(p, radius, tall, colour=CASE, light=CYAN, n=16):
    """A projector's round foot: a dark body with a line of light let into its rim and a lit eye on top."""
    lathe(p, colour, [(0, radius * .94), (tall * .30, radius)], n=n)
    lathe(p, light, [(tall * .28, radius * .985), (tall * .46, radius * .985)], n=n)
    lathe(p, colour, [(tall * .44, radius), (tall * .70, radius * .94), (tall, radius * .70)], n=n)
    lathe(p, light, [(tall - .002, radius * .50), (tall + .002, radius * .46)], n=n)


# ===== Projected ==================================================================================================================
# The land in squares of 10 degrees, a row for each 10 degrees from 80 north down: runs of columns, counted from 180 west
LAND = (((6, 10), (12, 15), (27, 29)), ((2, 10), (13, 13), (16, 16), (19, 35)), ((2, 2), (5, 11), (17, 17), (19, 31), (34, 34)), ((6, 10), (18, 31)),
        ((6, 9), (17, 17), (20, 29), (31, 31)), ((7, 8), (17, 23), (25, 26), (28, 29)), ((8, 9), (16, 22), (25, 26), (28, 28), (30, 30)),
        ((10, 12), (17, 22), (28, 29)), ((10, 13), (19, 21), (28, 32)), ((11, 13), (19, 22), (31, 32)), ((11, 13), (19, 20), (29, 32)),
        ((11, 12), (20, 20), (29, 29), (32, 32)), ((11, 11), (35, 35)), ((11, 11),))


@piece("HoloGlobe")
def holo_globe():
    """The world as a ball of light over a projector: lines of longitude and latitude and the land in lit squares; it turns."""
    p = Prop("GO_HoloGlobe_01")
    puck(p, .078, .030)
    mid, r = .168, .090
    lathe(p, CLEAR, [(.031, .034), (.092, .052)], n=12)
    with p.part("Globe", pivot=(0, 0, mid), kind=SPIN, axis="z", limit=360):
        lathe(p, CLEAR, [(mid + r * sin(t), max(.002, r * cos(t))) for t in (radians(a) for a in range(-90, 91, 30))], n=14)
        for k in range(3):
            turn = pi * k / 3
            sweep(p, CYAN, [around(turn, r * 1.004 * cos(2 * pi * s / 16), mid + r * 1.004 * sin(2 * pi * s / 16)) for s in range(16)], .0011, n=3, closed=True)
        for lat in (-40, 0, 40):
            hoop(p, CYAN, r * 1.004 * cos(radians(lat)), mid + r * 1.004 * sin(radians(lat)), .0010, n=16)

        for i, runs in enumerate(LAND):
            for first, last in runs:
                for j in range(first, last + 1):
                    hol.facet(p, GREEN, [over(70 - 10 * i + up, 10 * j + on, r * 1.022, mid) for up, on in ((1, 1), (1, 9), (9, 9), (9, 1))])
    return p


def fish(p, turn, radius, z, colours):
    """A koi bent along a circle of `radius`, its head leading: a back in two colours, side fins and a forked tail, all of light."""
    body = [(-.50, .002, .006), (-.30, .007, .010), (-.05, .013, .015), (.18, .015, .016), (.34, .012, .013), (.46, .005, .007)]
    long = .110

    def at(share, off=0.0, up=0.0):
        sway = .006 * sin(share * 5.0)
        return around(turn + share * long / radius, radius + off + sway, z + up)
    rings = [[at(s, w * cos(2 * pi * k / 6), h * sin(2 * pi * k / 6)) for k in range(6)] for s, w, h in body]
    for k in range(len(rings) - 1):
        skin(p, colours[k % len(colours)], rings[k:k + 2][::-1])
    for side in (1, -1):
        worn.two_sided(p, LIT, [at(.20, side * .012), at(.10, side * .034, -.004), at(.02, side * .030, -.006), at(.06, side * .012)])
        worn.two_sided(p, LIT, [at(-.48, 0), at(-.62, side * .007, .002), at(-.80, side * .020, .004), at(-.66, 0)])
    worn.two_sided(p, LIT, [at(.12, 0, .014), at(.00, 0, .027), at(-.14, 0, .020), at(-.12, 0, .012)])


@piece("HoloKoi")
def holo_koi():
    """Two koi of light circling over a dark dish with ripples in it."""
    p = Prop("GD_HoloKoi_01")
    lathe(p, CASE, [(0, .092), (.010, .112), (.024, .118), (.026, .112), (.018, .104), (.016, .004)], n=20)
    lathe(p, CLEAR, [(.0165, .104), (.0215, .1065)], n=20)
    for radius in (.030, .062, .094):
        hoop(p, CYAN, radius, .0222, .0009)
    with p.part("Koi", pivot=(0, 0, .03), kind=SPIN, axis="z", limit=360):
        fish(p, 0, .062, .070, (LIT, AMBER, LIT, AMBER, RED))
        fish(p, pi, .062, .088, (AMBER, LIT, RED, LIT, LIT))
    return p


@piece("HoloKeys")
def holo_keys():
    """A keyboard of light on the desk top, thrown by a small projector behind it."""
    p = Prop("GO_HoloKeys_01")
    block(p, CASE, (-.045, .090, 0), (.045, .122, .030), cut=.006)
    paint(p, CASE, [(CYAN, chamfered(0, .016, .030, .0045, .002))], where=lambda c: c.y < .092)
    for row, (count, shift) in enumerate(((11, 0), (11, .010), (10, .016))):
        y = .050 - .030 * row
        for k in range(count):
            x = -.158 + shift + .0300 * k
            colour = VIOLET if k == count - 1 or (row == 0 and k == 0) else CYAN
            block(p, colour, (x, y - .024, 0), (x + .025, y, .0014))
    for x, wide, colour in ((-.158, .050, VIOLET), (-.103, .190, CYAN), (.092, .050, VIOLET)):
        block(p, colour, (x, -.064, 0), (x + wide, -.040, .0014))
    return p


@piece("ClearScreen")
def clear_screen():
    """A see-through side screen standing in a lit foot, with a ring, bars, a line and rows of text on it."""
    p = Prop("GO_ClearScreen_01")
    block(p, CASE, (-.130, -.050, 0), (.130, .050, .016), cut=.008)
    block(p, CYAN, (-.110, -.012, .014), (.110, .012, .019))
    block(p, CLEAR, (-.220, -.004, .018), (.220, .004, .300))
    for lo, hi in (((-.223, -.005, .018), (-.217, .005, .303)), ((.217, -.005, .018), (.223, .005, .303)), ((-.217, -.005, .297), (.217, .005, .303))):
        block(p, CASE, lo, hi)
    front = -.0049

    def lit(colour, outline):
        prism(p, colour, outline, front, -.0036, plane="y")
    ring, hole = lib.circle(16, .046, -.140, .225), lib.circle(16, .032, -.140, .225)
    lib.frame(p, CYAN, ring, hole, front, -.0036, plane="y")
    lit(VIOLET, lib.circle(12, .018, -.140, .225))
    for k, tall in enumerate((.030, .052, .040, .074, .060, .092)):
        x = .030 + .028 * k
        lit(AMBER if k == 5 else CYAN, [(x, .050), (x + .018, .050), (x + .018, .050 + tall), (x, .050 + tall)])
    line = [(.030, .185), (.066, .215), (.100, .198), (.140, .248), (.190, .262)]
    for stretch in worn.stroke(line, .0050):
        lit(GREEN, stretch)
    for k, long in enumerate((.110, .080, .100, .050, .090)):
        z = .140 - .020 * k
        lit(LIT if k else VIOLET, [(-.190, z), (-.190 + long, z), (-.190 + long, z + .007), (-.190, z + .007)])
    return p


# ===== Machines ===================================================================================================================
DIGITS = {"0": [[(-1, 2), (1, 2), (1, -2), (-1, -2), (-1, 2)]], "1": [[(-.7, 1.2), (0, 2), (0, -2)]], "2": [[(-1, 1.4), (-.4, 2), (.5, 2), (1, 1.3), (-1, -2), (1, -2)]],
          "4": [[(.4, -2), (.4, 2), (-1, -.6), (1, -.6)]]}


@piece("TubeClock")
def tube_clock():
    """A clock of four glass tubes with a glowing wire digit in each, on a walnut block: 10:42."""
    p = Prop("GO_TubeClock_01")
    block(p, WALNUT, (-.150, -.042, .004), (.150, .042, .036), cut=.008)
    for x in (-.120, .120):
        lathe(p, BLACK, [(0, .012), (.006, .012)], centre=(x, 0), n=8)
    for digit, x in zip("1042", (-.108, -.044, .044, .108)):
        lathe(p, GOLD, [(.034, .0275), (.042, .0275), (.044, .0250)], centre=(x, 0), n=14)
        lathe(p, GLASS, [(.042, .0240), (.116, .0240), (.130, .0170), (.136, .0050), (.144, .0020)], centre=(x, 0), n=12)
        lathe(p, BLACK, [(.043, .0170), (.049, .0150)], centre=(x, 0), n=8)
        for stroke in DIGITS[digit]:
            sweep(p, AMBER, [(x + u * .0100, -.002, .084 + v * .0125) for u, v in stroke], .0025, n=5)
        rod(p, STEEL, (x, .004, .046), (x, .004, .112), .0009, n=4)
        rod(p, STEEL, (x, .004, .062), (x, -.002, .060), .0009, n=4)
    for z in (.060, .084):
        hol.ball(p, AMBER, (0, 0, z), .0050, n=7)
    rod(p, GOLD, (0, 0, .034), (0, 0, .082), .0018, n=5)
    return p


@piece("PlasmaGlobe")
def plasma_globe():
    """A glass ball with violet lightning running from its core to the glass."""
    p = Prop("GD_PlasmaGlobe_01")
    lathe(p, CASE, [(0, .062), (.012, .066), (.040, .050), (.052, .044)], n=16)
    lathe(p, VIOLET, [(.050, .0445), (.056, .0445)], n=16)
    mid, r = .138, .088
    lathe(p, GLASS, [(mid + r * sin(radians(a)), r * cos(radians(a))) for a in (-66, -50, -30, -10, 10, 30, 50, 70, 86)], n=16)
    lathe(p, DARK, [(.050, .012), (mid - .012, .005)], n=6)
    hol.ball(p, LIT, (0, 0, mid), .017, n=8)
    for k, (turn, lean) in enumerate(((20, 30), (80, -18), (135, 52), (190, 8), (245, 38), (300, -12), (345, 74))):
        a, b = radians(turn), radians(lean)
        way = Vector((cos(a) * cos(b), sin(a) * cos(b), sin(b)))
        side = way.cross(Vector((0, 0, 1)) if lean < 70 else Vector((1, 0, 0))).normalized()
        lift = side.cross(way)
        kink = [(.012, 0, 0), (.030, .006, .003), (.046, -.005, .006), (.062, .007, -.003), (.083, 0, 0)]
        path = [Vector((0, 0, mid)) + way * d + (side * u + lift * v) * (1 if k % 2 else -1) for d, u, v in kink]
        sweep(p, VIOLET, path, [.0026, .0021, .0018, .0016, .0024], n=4)
        sweep(p, VIOLET, [path[2], path[2].lerp(path[4], .5) + side * .013, Vector((0, 0, mid)) + (way + side * .32).normalized() * .083], .0011, n=3)
    return p


@piece("DataCrystals")
def data_crystals():
    """Three memory crystals standing in a rack, each with a core of light; the middle one is being read."""
    p = Prop("GO_DataCrystals_01")
    block(p, CASE, (-.090, -.036, 0), (.090, .036, .024), cut=.008)
    for x, glass, core, up in ((-.056, CLEAR, CYAN, 0), (0, HAZE, VIOLET, .012), (.056, GLASS, AMBER, 0)):
        lathe(p, core, [(.022, .0215), (.0265, .0200)], centre=(x, 0), n=6)
        lathe(p, glass, [(.026, .0110), (.040 + up, .0185), (.104 + up, .0185), (.136 + up, .0015)], centre=(x, 0), n=6)
        lathe(p, core, [(.0262, .0030), (.040 + up, .0085), (.096 + up, .0085), (.114 + up, .0010)], centre=(x, 0), n=6, phase=pi / 6)
    paint(p, CASE, [(colour, chamfered(x, .012, .014, .0030, .001)) for x, colour in ((-.056, CYAN), (0, VIOLET), (.056, AMBER))], where=lambda c: c.y < -.034)
    return p


@piece("HelperBot")
def helper_bot():
    """A desk robot on one ball: a round body, a screen for a face, an antenna, and a pencil held ready."""
    p = Prop("GD_HelperBot_01")
    blob(p, DARK, (0, 0, .029), (.030, .030, .029), n=10, rings=3)
    lathe(p, SHELL, [(.036, .030), (.046, .046), (.080, .054), (.112, .046), (.124, .028)], n=14)
    lathe(p, "label_blue", [(.056, .0520), (.060, .0530), (.066, .0535), (.070, .0530)], n=14)
    worn.disc(p, CYAN, (0, -.048, .092), .0085, .0040, n=8)
    lathe(p, DARK, [(.122, .012), (.136, .012)], n=8)
    with p.part("Head", pivot=(0, 0, .130), kind="hinge", axis="z", limit=35):
        prism(p, SHELL, chamfered(0, .172, .056, .038, .016), -.036, .036, bevel=.006, plane="y")
        prism(p, SCREEN, chamfered(0, .172, .044, .027, .011), -.0385, -.030, plane="y")
        marks = [(CYAN, [(side * .019 + u, .176 + v) for u, v in lib.oval(8, .0070, .0100)]) for side in (1, -1)]
        marks += [(CYAN, stretch) for stretch in worn.stroke([(-.010, .160), (-.004, .1565), (.004, .1565), (.010, .160)], .0028)]
        paint(p, SCREEN, marks, where=lambda c: c.y < -.038)
        for side in (1, -1):
            lathe(p, "label_blue", [(side * .054, .016), (side * .062, .014)], centre=(0, .172), axis="x", n=10)
        rod(p, STEEL, (0, 0, .206), (0, 0, .232), .0018, n=5)
        hol.ball(p, AMBER, (0, 0, .236), .0065, n=7)
    for side in (1, -1):
        hand = (side * .066, -.040, .082) if side > 0 else (side * .074, -.014, .062)
        sweep(p, DARK, [(side * .046, 0, .104), (side * .070, -.004, .092), hand], .0052, n=6)
        hol.ball(p, SHELL, hand, .0110, n=7)
    low, high = Vector((.066, -.046, .050)), Vector((.066, -.060, .150))
    sweep(p, "paint_yellow", [low.lerp(high, .16), high], .0040, n=6)
    sweep(p, CREAM, [low.lerp(high, .03), low.lerp(high, .17)], [.0008, .0040], n=6)
    sweep(p, PINK, [low.lerp(high, .99), low.lerp(high, 1.08)], .0042, n=6)
    return p


# ===== Small worlds ===============================================================================================================
@piece("HoverBonsai")
def hover_bonsai():
    """A bonsai in a dark bowl that floats and turns over a magnetic wooden foot with a ring of light."""
    p = Prop("GD_HoverBonsai_01")
    lathe(p, WALNUT, [(0, .076), (.006, .080), (.026, .080), (.032, .074)], n=20)
    hoop(p, WARM, .056, .0322, .0022)
    with p.part("Bowl", pivot=(0, 0, .09), kind=SPIN, axis="z", limit=360):
        lathe(p, CASE, [(.062, .014), (.070, .036), (.088, .054), (.108, .060), (.110, .055), (.102, .051)], n=14)
        lathe(p, MOSS, [(.100, .0535), (.112, .040), (.117, .012)], n=10)
        trunk = [(0, 0, .110), (.014, .002, .135), (.006, .004, .160), (-.018, 0, .182), (-.012, -.004, .208)]
        sweep(p, BARK, trunk, [.0125, .0100, .0085, .0070, .0050], n=6)
        sweep(p, BARK, [(.006, .004, .158), (.034, .002, .170), (.052, .002, .178)], [.0060, .0045, .0035], n=5)
        sweep(p, BARK, [(-.016, 0, .180), (-.044, .004, .180), (-.060, .004, .186)], [.0050, .0040, .0030], n=5)
        for centre, radii, turn in (((-.010, -.004, .222), (.040, .034, .018), 0), ((.058, .002, .188), (.030, .026, .014), 30), ((-.066, .004, .195), (.028, .025, .013), 10)):
            blob(p, LEAF, centre, radii, n=8, rings=2, rot=(0, 0, turn))
        hol.ball(p, "rock", (-.026, -.018, .114), .0090, n=6)
    return p


def tower(p, x, y, half, top, light, n_floor):
    """A tower with lit floors: dark and lit bands in turn, and a light on the roof."""
    low = .0215
    rows = []
    for k in range(2 * n_floor + 2):
        z = low + (top - low) * k / (2 * n_floor + 1)
        rows.append([Vector((x + u * half, y + v * half, z)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    hol.surface(p, rows, lambda i, j: light if i % 2 and (i + j) % 3 else NAVY)
    hol.fan(p, NAVY, rows[-1], Vector((x, y, top)))
    hol.fan(p, NAVY, rows[0], Vector((x, y, low)), flip=True)


@piece("TinyCity")
def tiny_city():
    """A neon city at night in a glass box: towers with lit floors, a street of light between them, a sign and a beacon."""
    p = Prop("GD_TinyCity_01")
    half = .080
    block(p, CASE, (-half, -half, 0), (half, half, .018), cut=.006)
    block(p, BLACK, (-.073, -.073, .016), (.073, .073, .022))
    for lo, hi, colour in (((-.072, -.006, .0215), (.072, -.003, .0228), AMBER), ((-.072, .003, .0215), (.072, .006, .0228), RED), ((-.006, -.072, .0215), (-.003, -.008, .0228), CYAN)):
        block(p, colour, lo, hi)
    towers = ((-.050, -.044, .014, .066, CYAN, 4), (-.022, -.038, .011, .092, VIOLET, 6), (.022, -.046, .012, .058, AMBER, 3), (.052, -.036, .015, .084, CYAN, 5),
              (-.052, .030, .014, .118, VIOLET, 7), (-.020, .040, .012, .096, WARM, 6), (.016, .034, .013, .136, CYAN, 9), (.050, .038, .014, .104, WARM, 6))
    for row in towers:
        tower(p, *row)
    rod(p, STEEL, (.016, .034, .134), (.016, .034, .148), .0012, n=4)
    hol.ball(p, RED, (.016, .034, .149), .0028, n=6)
    block(p, VIOLET, (.036, -.0545, .060), (.040, -.0505, .080))
    block(p, GREEN, (-.066, -.0620, .040), (-.046, -.0575, .050))
    block(p, GLASS, (-half + .004, -half + .004, .0175), (half - .004, half - .004, .160))
    for x in (-1, 1):
        for y in (-1, 1):
            block(p, CASE, (x * (half - .004) - .003, y * (half - .004) - .003, .017), (x * (half - .004) + .003, y * (half - .004) + .003, .1615))
    return p


@piece("SpacePorthole")
def space_porthole():
    """A round screen like a ship's window, for the wall: a ringed planet, its moon and stars. Its origin is the middle of its back."""
    p = Prop("GD_SpacePorthole_01")
    lathe(p, STEEL, [(0, .215), (-.020, .225), (-.040, .215), (-.046, .196), (-.040, .182), (-.016, .180)], axis="y", n=28)
    lathe(p, BLACK, [(-.004, .184), (-.018, .184)], axis="y", n=28)
    for k in range(10):
        a = 2 * pi * (k + .5) / 10
        lathe(p, DARK, [(-.042, .0090), (-.049, .0070)], centre=(.204 * cos(a), .204 * sin(a)), axis="y", n=6)
    planet = lib.circle(20, .078, -.030, -.024)
    marks = [("terracotta", planet)]
    marks += [(LIT, lib.circle(4, size, x, z, phase=.4)) for x, z, size in ((-.130, .060, .0028), (-.090, .118, .0036), (.030, .148, .0024), (.066, .092, .0026), (.150, .020, .0036),
                                                                           (.112, -.100, .0028), (-.120, -.096, .0024), (.030, -.150, .0034), (-.040, .090, .0022), (.136, -.046, .0022))]
    marks.append(("fabric_grey", lib.circle(12, .024, .094, .050)))
    paint(p, BLACK, marks, where=lambda c: c.y < -.016)
    band = [(-.108, .010, .000, "food_orange"), (-.108, -.034, -.020, CREAM), (-.108, -.072, -.056, "food_orange")]
    for left, z0, z1, colour in band:
        low, high = sorted((z0 - .004, z1 + .004))
        paint(p, "terracotta", [(colour, [(left, low), (.050, low), (.050, high), (left, high)])], where=lambda c: c.y < -.016)
    tilt = radians(-18)
    loop = []
    for k in range(24):
        u, v = .124 * cos(2 * pi * k / 24), .030 * sin(2 * pi * k / 24)
        y = -.0230 if v <= 0 else -.0192
        loop.append((-.030 + u * cos(tilt) - v * sin(tilt), y, -.024 + u * sin(tilt) + v * cos(tilt)))
    front = [q for k, q in enumerate(loop) if k >= 12 or k == 0]
    sweep(p, WARM, [*front[1:], front[0]], .0032, n=4)
    for stretch in (loop[0:4], loop[9:13]):
        sweep(p, WARM, stretch, .0030, n=4)
    return p


# ===== To eat, drink and carry ====================================================================================================
@piece("NoodleBowl")
def noodle_bowl():
    """A street-stall bowl of noodles: half an egg, a fish cake with a pink swirl, two sheets of seaweed, greens, and chopsticks over the rim."""
    p = Prop("FD_NoodleBowl_01")
    lathe(p, LACQUER, [(0, .040), (.008, .042), (.014, .040), (.034, .072), (.072, .090), (.073, .0870), (.052, .078), (.046, .060)], n=18)
    hoop(p, BLACK, .0886, .0735, .0022, n=18)
    lathe(p, "golden", [(.044, .070), (.0620, .0800)], n=18)
    for k in range(7):
        turn = 2 * pi * k / 7 + .3
        x, y, size = .034 * cos(turn), .034 * sin(turn), .024 + .006 * (k % 3)
        sweep(p, "dough", [(x + size * cos(2 * pi * s / 9 + k), y + size * .8 * sin(2 * pi * s / 9 + k), .0625 + .0035 * sin(2 * pi * s / 4.5 + k)) for s in range(9)], .0034, n=4, closed=True)
    blob(p, "egg_white", (-.036, -.030, .066), (.024, .019, .0075), n=10, rings=2)
    blob(p, "glow_amber", (-.036, -.030, .0722), (.0105, .0100, .0045), n=8, rings=2)
    lathe(p, SHELL, [(.062, .0190), (.0725, .0190)], centre=(.030, -.040), n=14, phase=.1)
    swirl = [(.030 + r * cos(a), -.040 + r * sin(a)) for a, r in ((radians(50 * k), .0135 - .0016 * k) for k in range(8))]
    paint(p, SHELL, [(PINK, s) for s in worn.stroke(swirl, .0036)], view=UP, where=lambda c: c.z > .072)
    for x, lean in ((-.030, 0), (-.004, .006)):
        skin(p, "pine", [[(x + u, .058 + lean + d + .012 * up, .056 + .052 * up) for u, d in ((-.018, -.0010), (.018, -.0010), (.018, .0010), (-.018, .0010))] for up in (0, 1)])
    for k in range(6):
        turn = 1.0 + k * 1.02
        lathe(p, "apple_green", [(.0655, .0052), (.0700, .0052)], centre=(.012 + .016 * cos(turn), .004 + .014 * sin(turn)), n=6, phase=turn)
    for y in (.018, .034):
        sweep(p, WALNUT, [(.020, y * .7 - .010, .0800), (.190, y + .012, .0790)], [.0024, .0040], n=5)
    return p


@piece("GlowDrink")
def glow_drink():
    """An eight-sided glass of something lit, from violet up to cyan, with ice, a slice of lemon on the rim and a dark straw."""
    p = Prop("FD_GlowDrink_01")
    turn = pi / 8
    lathe(p, GLASS, [(0, .0330), (.008, .0345), (.118, .0400), (.118, .0375), (.014, .0315), (.013, .004)], n=8, phase=turn)
    for low, high, colour in ((.0145, .044, VIOLET), (.044, .074, "alien_violet"), (.074, .098, CYAN)):
        lathe(p, colour, [(z, .0305 + (z - .0145) * .0560) for z in (low, high)], n=8, phase=turn)
    for x, y, z, lean in ((-.012, -.008, .099, .2), (.010, .010, .101, .9), (.012, -.014, .097, .5)):
        c, s = cos(lean) * .0105, sin(lean) * .0105
        prism(p, "clear_tint", [(x + c - s, y + s + c), (x - c - s, y - s + c), (x - c + s, y - s - c), (x + c + s, y + s - c)], z - .006, z + .012)
    lathe(p, "lemon", [(-.0030, .0210), (.0030, .0210)], centre=(.036, .122), axis="y", n=14)
    lathe(p, CREAM, [(-.0034, .0175), (.0034, .0175)], centre=(.036, .122), axis="y", n=14)
    wedges = [("lemon", [(.036 * side + r * cos(a), .122 + r * sin(a)) for a, r in ((pi * k / 3 - .38, .0155), (pi * k / 3, .0035), (pi * k / 3 + .38, .0155))]) for side in (1, -1) for k in range(6)]
    for side in (1, -1):                                                                                # seen from behind, left and right change places
        paint(p, CREAM, wedges[:6] if side > 0 else wedges[6:], view=(0, -side, 0))
    sweep(p, BLACK, [(.006, .004, .060), (-.018, .012, .176)], .0036, n=6)
    return p


RIBS = 8


def grip(p, foot, end):
    """A dark grip round the shaft from its foot to its free end, with a lit ring near the shaft."""
    way = 1 if end > foot else -1
    lathe(p, CASE, [(foot, .0100), (foot + way * .008, .0135), (end - way * .006, .0150), (end, .0120)], n=8)
    lathe(p, CYAN, [(foot + way * .022, .0148), (foot + way * .030, .0148)], n=8)


@piece("UmbrellaClear")
def umbrella_clear():
    """A clear dome umbrella whose shaft is a tube of light, its rim edged in light; for rain on a neon street."""
    p = Prop("GD_Umbrella_Clear_01")
    top = .880
    grip(p, .128, 0)
    rod(p, CYAN, (0, 0, .126), (0, 0, top), .0070, n=8)
    dome = [(.014, top), (.170, .862), (.310, .800), (.400, .700), (.440, .580)]
    n = RIBS * 2
    rings = [[around(2 * pi * k / n, r, z) for k in range(n)] for r, z in dome]
    inner = [[around(2 * pi * k / n, max(r - .002, .008), z - .004) for k in range(n)] for r, z in dome]
    skin(p, GLASS, rings + inner[::-1])
    hoop(p, CYAN, .441, .579, .0042, n=n)
    lathe(p, CASE, [(top - .010, .024), (top + .006, .018), (top + .040, .006)], n=8)
    slider = .640
    lathe(p, CASE, [(slider - .030, .012), (slider + .006, .012)], n=8)
    for k in range(RIBS):
        a = 2 * pi * k / RIBS
        sweep(p, STEEL, [around(a, r, z - .0055) for r, z in dome], .0024, n=3)
        rod(p, STEEL, around(a, .010, slider - .004), around(a, .250, .824), .0022, n=3)
    return p


@piece("UmbrellaClearFurled")
def umbrella_clear_furled():
    """The same umbrella closed, standing on its tip."""
    p = Prop("GD_Umbrella_Clear_02")
    lathe(p, CASE, [(0, .004), (.050, .009), (.062, .018)], n=8)
    rod(p, CYAN, (0, 0, .058), (0, 0, .790), .0070, n=8)
    n = RIBS * 2
    rolled = [(.060, .014), (.140, .030), (.360, .040), (.560, .036), (.660, .016)]
    skin(p, GLASS, [[around(2 * pi * k / n + z * 2, r * (1 - .18 * (k % 2)), z) for k in range(n)] for z, r in rolled])
    lathe(p, CYAN, [(.498, .0400), (.508, .0400)], n=12)
    for k in range(RIBS):                                                                               # the ribs lie along the folds
        sweep(p, STEEL, [around(2 * pi * k / RIBS + z * 2, r + .0005, z) for z, r in rolled], .0022, n=3)
    lathe(p, CASE, [(.640, .0100), (.648, .0190), (.676, .0170), (.684, .0100)], n=8)
    grip(p, .782, .910)
    return p


if __name__ == "__main__":
    import common
    common.palette_image()
    lib.run(PIECES, "Decor")
