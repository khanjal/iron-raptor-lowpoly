"""Things from far away for a desk, a wall or a hand (docs/assets/briefs/explorer-things.md, with each one's parts and sizes): a sextant, a field journal, minerals in a tray,
a fossil, an ice core, a shortwave radio, a moon rock under glass, a penguin, a summit flag, a spyglass, rolled maps, a bottle of colored sand, food for space, marshmallows
over chocolate, a coconut; for the wall a barometer, a ship's wheel, a life ring, snowshoes and butterflies; on the floor a trunk and a sled; and to carry a butterfly net
and a hiking staff.

Run through tools/build_site_assets.py, group "desk_explorer". The user sits at -Y and the front of each faces -Y; what hangs has its origin in the middle of its back.
"""

from math import cos, pi, radians, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import explorer_shapes as shapes
import fresh_lib as lib
import holiday_lib as hol
from decor_shapes import blob, paint
from fresh_lib import Prop, block, lathe, prism, rod, skin, sweep
from mathutils import Vector

YELLOW, ORANGE, RED, BLUE, WHITE, BLACK, PINK, GREEN = "paint_yellow", "food_orange", "berry_red", "label_blue", "paint_white", "black", "pink", "apple_green"
STEEL, DARK, GOLD, WALNUT, OAK, CREAM, TAN, SKY = "metal_galv", "metal_dark", "gold", "wood_dark", "wood_light", "cream", "tan", "tile_blue"
GLASS, BROWN, NAVY, GREY, PINE, PAPER, LEATHER, ROCK, VIOLET = "clear_glass", "dark_brown", "navy", "office_grey", "pine", "paper", "leather_brown", "rock", "alien_violet"
FROST, ASH, CLAY, CRUST = "clear_white", "fur_grey", "terracotta", "crust"
UP = (0, 0, 1)

PIECES, piece = lib.registry()


def box(u0, v0, u1, v1):
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def round_path(r, n, at, flat="z"):
    """n places round a circle: lying down (z) or standing, facing the front (y)."""
    x, y, z = at
    turns = [2 * pi * k / n for k in range(n)]
    return [(x + r * cos(a), y + r * sin(a), z) if flat == "z" else (x + r * cos(a), y, z + r * sin(a)) for a in turns]


def front_of(y):
    """Faces in front of a depth."""
    return lambda c: c.y < y


def over(z):
    """Faces higher than z."""
    return lambda c: c.z > z


def nugget(p, colour, at, size, turn=0.0, tilt=.25):
    """A rough stone with few faces."""
    x, y, z = at
    rows = []
    for h, r, more in ((0, .78, 0), (.35, 1, .3), (.75, .74, .6), (1, .34, .9)):
        rows.append([(x + size * r * (1 + .16 * (k % 2)) * cos(turn + more + 2 * pi * k / 6) + tilt * size * h, y + size * r * .86 * sin(turn + more + 2 * pi * k / 6), z + size * 1.35 * h) for k in range(6)])
    skin(p, colour, rows)


def crystal(p, colour, foot, tip, r):
    """A six-sided crystal with a point."""
    a, b = Vector(foot), Vector(tip)
    sweep(p, colour, [a, a.lerp(b, .74), b], [r * .9, r, r * .08], n=6)


# ===== On the desk ================================================================================================================
@piece("Sextant")
def sextant():
    """A brass sextant standing on its wooden block: an arc with marks, an arm, a small telescope and two mirrors."""
    p = Prop("GD_Sextant_01")
    block(p, WALNUT, (-.085, -.045, 0), (.085, .045, .022), cut=.005)
    for x in (-.050, .050):
        block(p, WALNUT, (x - .010, -.014, .020), (x + .010, .014, .050), cut=.002)
    top = Vector((0, 0, .215))

    def at(turn, r, y=0.0):
        """A place on the frame: turn from straight down, distance from the pivot."""
        return Vector((top.x + r * sin(turn), y, top.z - r * cos(turn)))
    wide = .60
    turns = [wide * (k / 10 * 2 - 1) for k in range(11)]
    ring = [at(t, .176) for t in turns] + [at(t, .150) for t in turns[::-1]]
    prism(p, GOLD, [(q.x, q.z) for q in ring], -.006, .006, plane="y")
    marks = [(BROWN, [(q.x, q.z) for q in (at(t - .010, .172), at(t + .010, .172), at(t + .010, .158 if k % 2 else .153), at(t - .010, .158 if k % 2 else .153))]) for k, t in enumerate(wide * .92 * (j / 7 - 1) for j in range(15))]
    paint(p, GOLD, marks, where=front_of(-.0055))
    for side in (1, -1):
        sweep(p, GOLD, [at(0, 0), at(side * wide * .94, .156)], .0060, n=6)
    sweep(p, GOLD, [at(-wide * .52, .082), at(wide * .52, .082)], .0050, n=6)
    sweep(p, GOLD, [at(0, .078), at(0, .155)], .0050, n=6)
    lathe(p, GOLD, [(-.016, .012), (-.013, .016), (.008, .016), (.010, .012)], centre=(top.x, top.z), axis="y", n=12)
    sweep(p, STEEL, [at(0, 0, -.011), at(-.10, .184, -.011)], [.0055, .0045], n=4)
    block(p, STEEL, (-.029, -.016, .024), (-.007, .009, .040), cut=.002)
    lathe(p, GOLD, [(-.0155, .0075), (-.026, .0070)], centre=(-.018, .032), axis="y", n=8)
    block(p, STEEL, (-.014, -.028, .214), (.014, -.012, .246), cut=.002)
    paint(p, STEEL, [(SKY, box(-.010, .218, .010, .242))], where=lambda c: c.y < -.027)
    block(p, GOLD, (-.071, -.022, .124), (-.049, .004, .132))
    block(p, DARK, (-.0635, -.022, .130), (-.0565, .002, .158), cut=.001)
    paint(p, DARK, [(SKY, [(-.020, .134), (-.002, .134), (-.002, .154), (-.020, .154)])], view=(1, 0, 0), where=lambda c: c.x > -.057)
    sweep(p, GOLD, [(.016, -.031, .140), (.034, -.031, .142), (.082, -.031, .147), (.096, -.031, .1485)], [.0100, .0115, .0115, .0140], n=10)
    sweep(p, BLACK, [(.095, -.031, .1484), (.104, -.031, .1493)], [.0150, .0135], n=10)
    sweep(p, GOLD, [(.050, -.026, .142), (.049, 0, .141)], .0055, n=5)
    return p


@piece("FieldJournal")
def field_journal():
    """An open notebook: a pressed fern on the left, a drawing and notes on the right, a ribbon and a pencil."""
    p = Prop("GD_FieldJournal_01")
    block(p, LEATHER, (-.158, -.108, 0), (.158, .108, .005), cut=.001)
    for side in (1, -1):
        prism(p, PAPER, [(side * x, z) for x, z in ((0, .004), (.150, .004), (.150, .012), (.110, .017), (.050, .019), (.010, .015), (0, .009))], -.102, .102, plane="y")
    up = {"view": UP, "where": over(.0095)}
    fern = [(PINE, [(-.0815, -.070), (-.0785, -.070), (-.0795, .078), (-.0805, .078)])]
    for k in range(8):
        y, out = -.050 + .0155 * k, .040 * (1 - (k / 8.4) ** 1.7) + .004
        for side in (1, -1):
            fern.append((PINE, [(-.080, y), (-.080 + side * out * .5, y + .005), (-.080 + side * out, y + .014), (-.080 + side * out * .45, y + .0125)]))
    notes = [(GREY, box(.024, y, .024 + w, y + .0035)) for y, w in ((-.040, .108), (-.053, .100), (-.066, .110), (-.079, .070))]
    hill = [(TAN, [(.024, -.018), (.136, -.018), (.104, .030), (.088, .018), (.060, .052)]), (RED, lib.circle(10, .0115, .112, .060)), (SKY, [(.024, -.026), (.136, -.026), (.136, -.0185), (.024, -.0185)])]
    paint(p, PAPER, fern + notes + hill, **up)
    sweep(p, RED, [(.004, .104, .012), (.004, 0, .0135), (.006, -.104, .012), (.010, -.120, .003), (.018, -.138, .0022)], [.0026] * 5, n=4)
    a, b = Vector((.020, .094, .0235)), Vector((.146, .070, .0185))
    for colour, s, e, r in ((RED, 0, .07, (.0036, .0036)), (YELLOW, .065, .86, (.0038, .0038)), (OAK, .86, .96, (.0037, .0013)), (DARK, .955, 1, (.0013, .0003))):
        sweep(p, colour, [a.lerp(b, s), a.lerp(b, e)], list(r), n=6)
    return p


@piece("RockTray")
def rock_tray():
    """Six minerals in a wooden tray with a label under each."""
    p = Prop("GD_RockTray_01")
    block(p, OAK, (-.150, -.100, 0), (.150, .100, .007), cut=.002)
    for lo, hi in (((-.150, -.100), (.150, -.092)), ((-.150, .092), (.150, .100)), ((-.150, -.094), (-.142, .094)), ((.142, -.094), (.150, .094)), ((-.144, -.004), (.144, .004)),
                   ((-.052, -.094), (-.045, .094)), ((.045, -.094), (.052, .094))):
        block(p, OAK, (*lo, .005), (*hi, .028))
    for x0, x1 in ((-.142, -.052), (-.045, .045), (.052, .142)):
        for y0, y1 in ((-.092, -.004), (.004, .092)):
            block(p, CREAM, (x0 - .001, y0 - .001, .006), (x1 + .001, y1 + .001, .010))
            x = (x0 + x1) / 2
            block(p, WHITE, (x - .026, y0 + .006, .0095), (x + .026, y0 + .020, .0108))
            paint(p, WHITE, [(DARK, box(x - .018, y0 + .0115, x + .014, y0 + .0145))], view=UP, where=lambda c, y=y0: c.z > .0106 and c.y < y + .03)
    nugget(p, GOLD, (-.102, -.040, .0095), .021, .4)
    nugget(p, ROCK, (.092, .056, .0095), .024, 1.1)
    for k, (dx, dy, tall) in enumerate(((0, 0, .050), (.014, .006, .036), (-.014, .004, .038), (.004, -.012, .028), (-.007, .014, .032))):
        crystal(p, VIOLET, (.002 + dx * .6, -.040 + dy * .6, .0085), (.002 + dx * 1.5, -.040 + dy * 1.5, .0095 + tall), .0085 - .0006 * k)
    nugget(p, "alien_green", (.096, -.040, .0095), .020, .2)
    nugget(p, "trailer_teal", (.082, -.032, .0095), .012, .9)
    for dx, dy, size in ((-.008, -.004, .018), (.012, .006, .014), (.000, .016, .011)):
        block(p, STEEL, (-.100 + dx - size / 2, .054 + dy - size / 2, .0095), (-.100 + dx + size / 2, .054 + dy + size / 2, .0095 + size * 1.5), cut=.0008)
    nugget(p, RED, (-.006, .054, .0095), .016, .8)
    nugget(p, RED, (.014, .060, .0095), .011, .1)
    return p


@piece("Ammonite")
def ammonite():
    """A coiled fossil shell held upright on a small stand."""
    p = Prop("GD_Ammonite_01")
    block(p, WALNUT, (-.065, -.035, 0), (.065, .035, .016), cut=.004)
    for side in (1, -1):
        out = .054 if side > 0 else .039          # the coil is smaller on the left
        sweep(p, GOLD, [(side * .024, 0, .012), (side * (out - .008), 0, .032), (side * out, 0, .056), (side * (out + .002), -.020, .068)], .0032, n=5)
        sweep(p, GOLD, [(side * out, 0, .055), (side * (out + .002), .020, .068)], .0030, n=5)
    path, size, count = [], [], 46
    for k in range(count):
        turn, r = -.9 + 2 * pi * 2.6 * k / (count - 1), .060 * .33 ** (2.6 * k / (count - 1) * .62)
        path.append((r * cos(turn), 0, .101 + r * sin(turn)))
        size.append(r * .40 * (1.16 if k % 2 else .86))
    sweep(p, TAN, path, size, n=7)
    hol.ball(p, TAN, (0, 0, .101), .0125, n=7)
    sweep(p, BROWN, [Vector(path[0]).lerp(Vector(path[1]), -.10), Vector(path[0]).lerp(Vector(path[1]), .25)], [size[0] * .78, size[0] * .78], n=7)
    return p


@piece("IceCore")
def ice_core():
    """A drilled core of old ice in a cradle, with layers of ash in it and a depth label."""
    p = Prop("GD_IceCore_01")
    for side in (1, -1):
        prism(p, STEEL, [(-.046, 0), (.046, 0), (.046, .034), (.034, .050), (.026, .034), (0, .025), (-.026, .034), (-.034, .050), (-.046, .034)], side * .130 - .008, side * .130 + .008, plane="x")
    for y in (-.034, .034):
        rod(p, STEEL, (-.125, y, .010), (.125, y, .010), .0050, n=6)
    lathe(p, FROST, [(-.200, .034), (-.196, .038), (.194, .038), (.200, .033)], centre=(0, .063), axis="x", n=14)
    for x, wide, colour in ((-.150, .005, ASH), (-.072, .0025, SKY), (-.030, .008, ASH), (.036, .003, SKY), (.072, .004, ASH), (.158, .0025, SKY)):
        lathe(p, colour, [(x, .0384), (x + wide, .0384)], centre=(0, .063), axis="x", n=14)
    block(p, YELLOW, (-.040, -.052, .008), (.040, -.034, .028), cut=.002)
    paint(p, YELLOW, [(DARK, box(-.030, .020, .030, .0235)), (DARK, box(-.030, .013, .012, .0165))], where=front_of(-.0515))
    return p


@piece("RadioSet")
def radio_set():
    """A shortwave set for a hut far from anywhere: a lit dial, knobs, a speaker, a hand microphone on a coiled lead and an aerial."""
    p = Prop("GO_RadioSet_01")
    block(p, PINE, (-.170, -.090, .010), (.170, .090, .190), cut=.008)
    for x in (-.140, .140):
        for y in (-.065, .065):
            lathe(p, BLACK, [(0, .012), (.012, .014)], centre=(x, y), n=8)
    block(p, GREY, (-.158, -.0945, .024), (.158, -.086, .178), cut=.003)
    face = front_of(-.0940)
    paint(p, GREY, [(CREAM, box(-.032, .112, .144, .166))], where=face)
    paint(p, CREAM, [(DARK, box(-.022 + .0175 * k - .0009, .140, -.022 + .0175 * k + .0009, .158 if k % 3 == 0 else .151)) for k in range(10)] + [(DARK, box(-.022, .1355, .136, .1375)), (RED, box(.062, .116, .0655, .162))], where=face)
    lathe(p, DARK, [(-.0940, .050), (-.0975, .050), (-.0975, .044), (-.0950, .043)], centre=(-.098, .116), axis="y", n=16)
    paint(p, GREY, [(BLACK, lib.circle(16, .0425, -.098, .116))], where=face)
    for z in (.092, .108, .124, .140):
        half = (.043 ** 2 - (z - .116) ** 2) ** .5
        block(p, DARK, (-.098 - half, -.0970, z - .003), (-.098 + half, -.0935, z + .003))
    for x, r in ((.000, .020), (.056, .014), (.096, .014), (.134, .014)):
        lathe(p, BLACK, [(-.0940, r), (-.108, r * .92), (-.110, r * .80)], centre=(x, .068), axis="y", n=12)
        block(p, WHITE, (x - .0012, -.1108, .068), (x + .0012, -.1090, .068 + r * .74))
    for k, colour in enumerate(("glow_green", "glow_red")):
        lathe(p, colour, [(-.0940, .0048), (-.0980, .0040)], centre=(-.136 + .018 * k, .044), axis="y", n=8)
    sweep(p, BLACK, [(-.110, 0, .187), (-.104, 0, .214), (-.080, 0, .224), (.080, 0, .224), (.104, 0, .214), (.110, 0, .187)], .0075, n=6)
    lathe(p, STEEL, [(.186, .0080), (.200, .0070)], centre=(.145, .062), n=8)
    for z0, z1, r in ((.196, .300, .0044), (.298, .390, .0034), (.388, .470, .0024)):
        rod(p, STEEL, (.145, .062, z0), (.145, .062, z1), r)
    hol.ball(p, STEEL, (.145, .062, .472), .0055, n=6)
    path = [Vector((-.075, -.094, .046)), Vector((-.072, -.118, .034))]
    path += [Vector((-.068 + .0042 * k, -.128 - .006 * sin(.35 * k) + .0070 * cos(pi * k / 2), .0100 + .0070 * sin(pi * k / 2))) for k in range(21)]
    path += [Vector((.030, -.134, .012)), Vector((.044, -.136, .016))]
    sweep(p, BLACK, path, .0026, n=4)
    block(p, BLACK, (.040, -.158, 0), (.110, -.112, .026), cut=.006)
    paint(p, BLACK, [(STEEL, box(.052 + .010 * k, -.147, .056 + .010 * k, -.123)) for k in range(4)], view=UP, where=over(.0255))
    block(p, RED, (.066, -.1620, .006), (.092, -.156, .018), cut=.002)
    return p


@piece("MoonRock")
def moon_rock():
    """A grey stone from the moon on a pin under a glass dome."""
    p = Prop("GD_MoonRock_01")
    lathe(p, BLACK, [(0, .072), (.006, .076), (.022, .074), (.026, .068)], n=18)
    lathe(p, GLASS, [(.0255, .060), (.120, .060), (.152, .048), (.170, .026), (.176, .006)], n=16)
    lathe(p, GLASS, [(.174, .005), (.178, .009), (.186, .0095), (.191, .005)], n=8)
    lathe(p, STEEL, [(.0255, .016), (.029, .014), (.032, .0028), (.072, .0028)], n=8)
    rows = []
    for z, r in ((.062, .020), (.074, .035), (.096, .040), (.116, .030), (.126, .013)):
        rows.append([(r * (1 + .15 * sin(2.3 * k + z * 90)) * cos(2 * pi * k / 9), r * .84 * (1 + .12 * cos(1.7 * k + z * 70)) * sin(2 * pi * k / 9), z + .0035 * sin(3.1 * k)) for k in range(9)])
    skin(p, ASH, rows)
    paint(p, ASH, [(DARK, lib.circle(7, r, x, z)) for x, z, r in ((-.014, .094, .0085), (.012, .106, .0055), (.010, .080, .0065), (-.022, .078, .0040))], where=lambda c: c.y < 0)
    block(p, GOLD, (-.030, -.0775, .005), (.030, -.066, .020), cut=.002)
    paint(p, GOLD, [(BROWN, box(-.022, .0125, .022, .0155)), (BROWN, box(-.014, .0080, .014, .0105))], where=front_of(-.0770))
    return p


@piece("PenguinPlush")
def penguin_plush():
    """A soft penguin with a knitted scarf."""
    p = Prop("GD_PenguinPlush_01")
    lathe(p, NAVY, [(.002, .040), (.014, .064), (.050, .078), (.090, .074), (.126, .056), (.140, .050), (.162, .056), (.188, .050), (.206, .030), (.212, .008)], n=14)
    blob(p, WHITE, (0, -.030, .066), (.056, .056, .060), n=12, rings=5)
    for side in (1, -1):
        blob(p, WHITE, (side * .020, -.032, .172), (.024, .021, .026), n=10, rings=4)
        blob(p, BLACK, (side * .021, -.0525, .177), (.0062, .0040, .0072), n=8, rings=2)
        blob(p, WHITE, (side * .0195, -.0560, .1795), (.0022, .0014, .0022), n=6, rings=2)
        skin(p, NAVY, [[(side * (x + dx), y, z + dz) for y, dx, dz in ((-d, 0, 0), (0, .008, .003), (d, 0, 0), (0, -.008, -.003))][::side] for x, z, d in ((.056, .120, .016), (.086, .088, .024), (.098, .054, .019), (.099, .034, .008))])
        skin(p, ORANGE, [[(side * .030 + x, y, z) for x, y in lib.chamfered(0, -.056, w, .034, .012)] for z, w in ((0, .025), (.010, .025), (.017, .016))])
    skin(p, ORANGE, [[(-.014, -.050, .156), (.014, -.050, .156), (.010, -.050, .170), (-.010, -.050, .170)], [(-.003, -.080, .156), (.003, -.080, .156), (.002, -.080, .160), (-.002, -.080, .160)]])
    for k, colour in enumerate((YELLOW, WHITE, YELLOW)):
        sweep(p, colour, [(.0575 * cos(a), .0575 * sin(a), .127 + .0085 * k) for a in (2 * pi * j / 14 for j in range(14))], .0068, n=5, closed=True)
    lies = (-.062, -.068, -.073, -.073)          # how far forward the chest and belly are under the scarf's end
    for k, colour in enumerate((WHITE, YELLOW, WHITE)):
        ends = []
        for j in (k, k + 1):
            x, y, z = .018 + .004 * j, lies[j], .110 - .016 * j
            ends.append([(x, y - .010, z), (x + .026, y - .008, z), (x + .026, y + .008, z), (x, y + .008, z)])
        skin(p, colour, ends[::-1])
    block(p, YELLOW, (.016, -.0800, .106), (.046, -.050, .144), cut=.006)
    return p


@piece("SummitFlag")
def summit_flag():
    """A small flag planted on top of a snowy peak of stone."""
    p = Prop("GD_SummitFlag_01")
    lathe(p, WALNUT, [(0, .072), (.014, .070), (.018, .064)], n=14)

    def peak(rows, colour):
        skin(p, colour, [[(r * (1 + .17 * sin(2.6 * k + 1)) * cos(2 * pi * k / 9) + lean, r * (1 + .15 * cos(1.9 * k)) * sin(2 * pi * k / 9), z + (.010 * sin(2.2 * k) if wave else 0)) for k in range(9)] for z, r, lean, wave in rows])
    peak([(.016, .054, 0, 0), (.040, .046, .002, 0), (.076, .030, .006, 0), (.118, .010, .010, 0)], ROCK)
    peak([(.072, .0345, .005, 1), (.092, .0270, .007, 0), (.118, .0150, .010, 0), (.127, .005, .011, 0)], WHITE)
    rod(p, OAK, (.011, 0, .110), (.011, 0, .250), .0030, n=6)
    hol.ball(p, GOLD, (.011, 0, .252), .0055, n=6)
    steps = [(.011 + .0165 * k, .0070 * sin(1.15 * k) * min(1, k / 2)) for k in range(7)]
    for lift, flip in ((0, False), (.0012, True)):
        low, high = ([Vector((x, y + lift, .219 + up * .0265 * (1 - .96 * k / 6))) for k, (x, y) in enumerate(steps)] for up in (-1, 1))
        for k in range(6):
            face = (low[k], low[k + 1], high[k + 1], high[k])
            hol.facet(p, ORANGE, face[::-1] if flip else face)
    return p


@piece("Spyglass")
def spyglass():
    """A brass spyglass of three draws on a little stand."""
    p = Prop("GD_Spyglass_01")
    lathe(p, WALNUT, [(0, .060), (.012, .058), (.018, .050)], n=14)
    lathe(p, GOLD, [(.017, .018), (.022, .012), (.090, .0075), (.118, .0090)], n=10)
    sweep(p, GOLD, [(-.031, 0, .140), (-.029, 0, .124), (0, 0, .114), (.029, 0, .124), (.031, 0, .140)], .0052, n=6)
    foot, way = Vector((0, .010, .144)), Vector((0, -1, .24)).normalized()
    for colour, a, b, r in ((LEATHER, -.080, .100, .0265), (GOLD, .094, .116, .0285), (GOLD, -.090, -.074, .0275), (GOLD, -.170, -.085, .0205), (GOLD, -.182, -.165, .0225), (GOLD, -.245, -.176, .0155), (BLACK, -.258, -.240, .0185)):
        sweep(p, colour, [foot + way * a, foot + way * (a + .003), foot + way * (b - .003), foot + way * b], [r * .93, r, r, r * .93], n=12)
    sweep(p, SKY, [foot + way * .1135, foot + way * .1170], [.0235, .0225], n=12)
    for side in (1, -1):
        rod(p, GOLD, (side * .024, .008, .1445), (side * .036, .008, .1445), .0062, n=8)
    return p


@piece("MapRolls")
def map_rolls():
    """Rolled maps standing in a wooden tub with three hoops."""
    p = Prop("GD_MapRolls_01")
    lathe(p, TAN, [(0, .078), (.006, .084), (.230, .096), (.230, .088), (.014, .076)], n=16)
    for z, r in ((.030, .0865), (.120, .0910), (.222, .0960)):
        lathe(p, LEATHER, [(z, r - .002), (z + .002, r + .003), (z + .012, r + .0035), (z + .014, r - .0015)], n=16, wrap=True)
    for k, (x, y, tall, colour, tie) in enumerate(((-.040, .024, .400, CREAM, RED), (.036, .034, .440, PAPER, BLUE), (.004, -.044, .360, "linen", PINE), (.046, -.016, .330, CREAM, GOLD), (-.040, -.028, .340, PAPER, BROWN))):
        foot = Vector((x * .85, y * .85, .016))
        way = (Vector((x * 1.25, y * 1.25, .236)) - foot).normalized()
        sweep(p, colour, [foot, foot + way * tall], .0190 - .0010 * (k % 3), n=10)
        sweep(p, tie, [foot + way * (tall * .80), foot + way * (tall * .80 + .010)], .0200 - .0010 * (k % 3), n=10)
        tip = foot + way * tall
        sweep(p, BROWN, [tip - way * .001, tip + way * .0009], .0085, n=8)
    return p


@piece("SandBottle")
def sand_bottle():
    """A bottle filled with layers of colored desert sand, with a cork."""
    p = Prop("GD_SandBottle_01")
    lathe(p, GLASS, [(0, .040), (.005, .045), (.100, .045), (.124, .030), (.136, .016), (.158, .016), (.162, .019)], n=14)
    layers = ((RED, .0025), (CREAM, .016), (ORANGE, .030), (TAN, .044), (CREAM, .058), (VIOLET, .066), (YELLOW, .078), (CLAY, .092), (None, .108))

    def width(z):
        return .0464 if z <= .100 else .0464 - (z - .100) * .60

    def level(z, k):
        """A wavy seam between two colors, a hair wider than the glass so that they stay bright."""
        r = width(z)
        return [Vector((r * cos(2 * pi * j / 14), r * sin(2 * pi * j / 14), z + (.0045 * sin(2 * pi * j / 14 * 2 + k * 1.7) if 0 < k < 8 else 0))) for j in range(14)]
    rows = [level(z, k) for k, (_c, z) in enumerate(layers)]
    hol.surface(p, rows, lambda i, _j: layers[i][0])
    hol.fan(p, CLAY, rows[-1], Vector((0, 0, .112)))
    hol.fan(p, RED, rows[0], Vector((0, 0, .0020)), flip=True)
    lathe(p, OAK, [(.146, .0135), (.160, .0155), (.178, .0165), (.180, .0145)], n=10)
    return p


@piece("SpaceFood")
def space_food():
    """Lunch in orbit: a tray with three pouches and a tube, held down by straps, and a spoon."""
    p = Prop("FD_SpaceFood_01")
    block(p, GREY, (-.160, -.110, 0), (.160, .110, .010), cut=.005)
    for lo, hi in (((-.160, -.110), (.160, -.102)), ((-.160, .102), (.160, .110)), ((-.160, -.106), (-.152, .106)), ((.152, -.106), (.160, .106))):
        block(p, GREY, (*lo, .008), (*hi, .018))
    for x, colour, mark in ((-.100, WHITE, ORANGE), (0, WHITE, GREEN), (.100, WHITE, RED)):
        rows = [(.004, .040, .038), (.012, .042, .048), (.026, .036, .040), (.031, .026, .030)]
        skin(p, colour, [[(x + a, .046 + b, .0060 + z) for a, b in lib.chamfered(0, 0, w, d, .010)] for z, w, d in rows])
        for end in (-.0485, .0485):
            block(p, STEEL, (x - .040, .046 + end - .004, .0095), (x + .040, .046 + end + .004, .0185))
        paint(p, colour, [(mark, lib.chamfered(x, .050, .022, .018, .004)), (DARK, box(x - .018, .022, x + .018, .0255))], view=UP, where=over(.030))
        lathe(p, BLUE, [(.036, .0060), (.045, .0055)], centre=(x + .018, .068), n=8)
    skin(p, SKY, [[(x, -.055 + y, .0265 + z) for y, z in lib.chamfered(0, 0, d, h, min(.006, h * .8))] for x, d, h in ((-.140, .024, .003), (-.100, .021, .011), (-.040, .018, .0165), (-.030, .012, .012))])
    sweep(p, WHITE, [(-.031, -.055, .0265), (-.014, -.055, .0265)], [.0100, .0085], n=8)
    paint(p, SKY, [(WHITE, lib.chamfered(-.090, -.055, .020, .010, .003))], view=UP, where=over(.030))
    block(p, NAVY, (-.153, .034, .0375), (.153, .046, .0395))
    for side in (1, -1):
        block(p, NAVY, (side * .1530 - .0012, .034, .0160), (side * .1530 + .0012, .046, .0395))
    block(p, NAVY, (-.084, -.0790, .0400), (-.070, -.0310, .0420))
    for y in (-.0790, -.0322):
        block(p, NAVY, (-.084, y, .0095), (-.070, y + .0012, .0420))
    sweep(p, NAVY, [(.018, -.056, .0128), (.100, -.054, .0128)], [.0038, .0030], n=5)
    blob(p, NAVY, (.118, -.0535, .0135), (.021, .0125, .0040), n=10, rings=2)
    return p


@piece("Smores")
def smores():
    """Three biscuits with chocolate and toasted marshmallow on a slab of wood."""
    p = Prop("FD_Smores_01")
    lathe(p, BROWN, [(0, .108), (.004, .112), (.016, .112), (.020, .108)], n=16)
    lathe(p, OAK, [(.0195, .102), (.0215, .101)], n=16)
    spots = ((-.046, .028, 10), (.046, .034, -18), (-.002, -.046, 32))
    for x, y, turn in spots:
        def put(half, z0, z1, colour, cut=.004, x=x, y=y, turn=turn):
            a = radians(turn)
            prism(p, colour, [(x + u * cos(a) - v * sin(a), y + u * sin(a) + v * cos(a)) for u, v in lib.chamfered(0, 0, half, half, cut)], z0, z1, bevel=min(.002, (z1 - z0) * .3))
        put(.032, .0210, .0290, CRUST)
        put(.027, .0285, .0350, BROWN, .002)
        blob(p, WHITE, (x, y, .0440), (.0300, .0295, .0130), n=10, rings=4, rot=(0, 0, turn))
        put(.032, .0520, .0600, CRUST)
        a = radians(turn)
        dots = [lib.circle(5, .0021, x + u * cos(a) - v * sin(a), y + u * sin(a) + v * cos(a)) for u in (-.018, 0, .018) for v in (-.018, 0, .018)]
        paint(p, CRUST, [(BROWN, d) for d in dots], view=UP, where=over(.0595))
    return p


@piece("CoconutDrink")
def coconut_drink():
    """A drink in half a coconut with a paper umbrella, a straw and a slice of orange."""
    p = Prop("FD_CoconutDrink_01")
    lathe(p, TAN, [(0, .030), (.004, .034), (.012, .034), (.016, .030)], n=12)
    lathe(p, "bark", [(.010, .026), (.020, .044), (.046, .060), (.078, .063), (.100, .0555), (.0985, .0500), (.086, .0450)], n=14)
    lathe(p, WHITE, [(.094, .0560), (.1005, .0555), (.103, .0530), (.103, .0470), (.094, .0465)], n=14, wrap=True)
    lathe(p, PINK, [(.090, .040), (.0975, .0478)], n=14)
    sweep(p, YELLOW, [(-.018, .008, .090), (-.030, .012, .148), (-.050, .016, .170)], .0042, n=7)
    sweep(p, OAK, [(.014, .006, .090), (.040, .012, .178)], .0015, n=5)
    tip, way = Vector((.0405, .012, .180)), Vector((.28, .065, 1)).normalized()
    u = way.cross(Vector((0, 1, 0))).normalized()
    v = way.cross(u)
    rim = [tip - way * .021 + (u * cos(2 * pi * k / 10) + v * sin(2 * pi * k / 10)) * .040 for k in range(10)]
    for k in range(10):
        a, b = rim[k], rim[(k + 1) % 10]
        for turn, peak in ((False, tip), (True, tip - way * .0015)):
            face = (a, b, peak)
            outwards = (b - a).cross(peak - a).dot(way) > 0
            hol.facet(p, RED if k % 2 else YELLOW, face if outwards != turn else face[::-1])
    hol.ball(p, RED, tip, .0036, n=6)
    lathe(p, ORANGE, [(-.0030, .024), (.0030, .024)], centre=(.006, .106), axis="y", n=14)
    for side in (1, -1):
        lathe(p, WHITE, [(side * .0028, .0215), (side * .0034, .0213)][::side], centre=(.006, .106), axis="y", n=14)
        lathe(p, ORANGE, [(side * .0032, .0195), (side * .0040, .0192)][::side], centre=(.006, .106), axis="y", n=14)
    return p


# ===== On the wall ================================================================================================================
@piece("Barometer")
def barometer():
    """A round brass barometer on a wooden board, with a colored scale and two hands."""
    p = Prop("GD_Barometer_01")
    lathe(p, WALNUT, [(0, .120), (-.010, .124), (-.020, .120), (-.024, .106)], axis="y", n=20)
    lathe(p, GOLD, [(-.022, .098), (-.034, .100), (-.042, .094), (-.042, .086), (-.034, .084)], axis="y", n=20)
    lathe(p, CREAM, [(-.022, .086), (-.0345, .0855)], axis="y", n=20)
    face = front_of(-.0340)
    marks = []
    for k in range(24):
        a = radians(-130 + 260 * k / 23)
        long = .010 if k % 4 else .016
        marks.append((BROWN, [(r * sin(a + d / r), r * cos(a + d / r)) for r, d in ((.078, -.0012), (.078 - long, -.0012), (.078 - long, .0012), (.078, .0012))]))
    for start, colour in ((-130, NAVY), (-42, SKY), (46, YELLOW)):
        for k in range(5):
            a, b = radians(start + 84 * k / 5), radians(start + 84 * (k + 1) / 5)
            marks.append((colour, [(.056 * sin(a), .056 * cos(a)), (.046 * sin(a), .046 * cos(a)), (.046 * sin(b), .046 * cos(b)), (.056 * sin(b), .056 * cos(b))]))
    paint(p, CREAM, marks, where=face)
    for turn, long, colour, depth in ((58, .066, BROWN, -.0375), (18, .058, GOLD, -.0400)):
        a = radians(turn)
        way, side = Vector((sin(a), cos(a))), Vector((cos(a), -sin(a)))
        outline = [tuple(q) for q in (way * long, way * -.018 - side * .0045, way * -.018 + side * .0045)]
        prism(p, colour, outline if lib.area(outline) > 0 else outline[::-1], depth - .0015, depth + .0012, plane="y")
    lathe(p, GOLD, [(-.034, .0060), (-.0440, .0055), (-.046, .003)], axis="y", n=8)
    sweep(p, GOLD, round_path(.014, 10, (0, -.012, .134), "y"), .0030, n=5, closed=True)
    return p


@piece("ShipWheel")
def ship_wheel():
    """A ship's wheel: eight turned handles through a ring, a brass hub and brass bands."""
    p = Prop("GD_ShipWheel_01")
    lathe(p, WALNUT, [(0, .046), (-.010, .050), (-.030, .050), (-.036, .044)], axis="y", n=16)
    lathe(p, GOLD, [(-.035, .030), (-.042, .028), (-.046, .016), (-.050, .008)], axis="y", n=12)
    n = 20
    for colour, outer, inner, y0, y1 in ((WALNUT, .190, .150, -.032, -.008), (GOLD, .176, .164, -.0345, -.030)):
        lib.frame(p, colour, lib.circle(n, outer), lib.circle(n, inner), y0, y1, bevel=.003 if colour == WALNUT else 0, plane="y")
    for k in range(8):
        a = pi / 4 * k
        way = Vector((sin(a), 0, cos(a)))
        at = Vector((0, -.020, 0))
        sweep(p, WALNUT, [at + way * r for r in (.044, .074, .092, .110, .152)], [.0090, .0080, .0120, .0080, .0095], n=6)
        sweep(p, WALNUT, [at + way * r for r in (.188, .206, .236, .262, .272)], [.0085, .0072, .0125, .0110, .0060], n=6)
    return p


@piece("LifeRing")
def life_ring():
    """A life ring in white and red with a rope held along its edge."""
    p = Prop("GD_LifeRing_01")
    n, r, size = 32, .150, .046
    path = [Vector((r * sin(2 * pi * k / n), -.04637, r * cos(2 * pi * k / n))) for k in range(n)]
    for quarter in range(4):
        mid = 8 * quarter + 4
        red, white = [path[(mid + j) % n] for j in range(-2, 3)], [path[(mid + 2 + j) % n] for j in range(5)]
        sweep(p, RED, red, size, n=10)
        sweep(p, WHITE, white, size * .985, n=10)
        for j in (-2, 2):
            q = path[(mid + j) % n]
            out = Vector((q.x, 0, q.z)).normalized()
            along = Vector((out.z, 0, -out.x))
            sweep(p, WHITE, [q + Vector((0, 0, 0)) - along * .008, q + along * .008], size * 1.06, n=10)
    rope = []
    for quarter in range(4):
        for j, lift in enumerate((.000, .014, .024, .028, .024, .014)):
            a = 2 * pi * (8 * quarter + 6 + 8 * (j + .0) / 6) / n
            rope.append(((r + size + .002 + lift) * sin(a), -.04637, (r + size + .002 + lift) * cos(a)))
    sweep(p, TAN, rope, .0052, n=5, closed=True)
    return p


@piece("WallSnowshoes")
def wall_snowshoes():
    """An old pair of snowshoes crossed on the wall."""
    p = Prop("GD_Snowshoes_01")
    for side, y in ((1, -.010), (-1, -.046)):
        turn = side * .46

        def spot(a, b, out, y=y, turn=turn):
            return Vector((a * cos(turn) + b * sin(turn), y - out, -a * sin(turn) + b * cos(turn)))
        shapes.snowshoe(p, OAK, CREAM, LEATHER, spot, .68)
    rod(p, GOLD, (0, 0, .010), (0, -.058, .010), .0050, n=6)
    lathe(p, GOLD, [(-.056, .011), (-.060, .009)], centre=(0, .010), axis="y", n=8)
    return p


@piece("ButterflyCase")
def butterfly_case():
    """Six butterflies in a framed box, each with a small label."""
    p = Prop("GD_ButterflyCase_01")
    block(p, CREAM, (-.190, -.012, -.140), (.190, -.003, .140))
    for lo, hi in (((-.205, -.155), (.205, -.137)), ((-.205, .137), (.205, .155)), ((-.205, -.139), (-.187, .139)), ((.187, -.139), (.205, .139))):
        block(p, WALNUT, (lo[0], -.034, lo[1]), (hi[0], 0, hi[1]), cut=.002)
    kinds = ((ORANGE, BLACK, 1.0), (SKY, NAVY, .92), (YELLOW, BROWN, .84), ("grape_purple", PINK, .88), (GREEN, PINE, .90), (WHITE, GREY, .80))
    for k, (wing, mark, scale) in enumerate(kinds):
        cx, cz = (-.120, 0, .120)[k % 3], .066 if k < 3 else -.062
        fore = [(0, .004), (.014, .030), (.040, .043), (.050, .036), (.045, .014), (.026, -.002), (0, -.002)]
        hind = [(0, -.003), (.024, -.003), (.039, -.014), (.036, -.031), (.022, -.038), (.010, -.026)]
        for side in (1, -1):
            for shape, spot, r in ((fore, (.036, .030), .0052), (hind, (.026, -.023), .0045)):
                lifted = [[(cx + side * scale * x, y - .30 * scale * x, cz + scale * z) for x, z in shape][::side] for y in (-.0135, -.0150)]
                skin(p, wing, lifted)
                near = lib.circle(7, r * scale, cx + side * scale * spot[0], cz + scale * spot[1])
                paint(p, wing, [(mark, near)], where=lambda c, side=side, cx=cx, cz=cz: (c.x - cx) * side > 0 and abs(c.z - cz) < .06 and abs(c.x - cx) < .06)
        sweep(p, BROWN, [(cx, -.0165, cz - .024 * scale), (cx, -.0180, cz), (cx, -.0170, cz + .016 * scale)], [.0018, .0038, .0026], n=5)
        rod(p, STEEL, (cx, -.011, cz), (cx, -.0225, cz), .0012, n=5)
        for side in (1, -1):
            sweep(p, BROWN, [(cx, -.0170, cz + .014 * scale), (cx + side * .012 * scale, -.0170, cz + .034 * scale)], .0008, n=3)
        block(p, WHITE, (cx - .020, -.0128, cz - .062), (cx + .020, -.0110, cz - .050))
        paint(p, WHITE, [(DARK, box(cx - .014, cz - .0575, cx + .012, cz - .0545))], where=lambda c, cz=cz: c.y < -.0125 and abs(c.z - cz + .056) < .01)
    return p


# ===== On the floor ===============================================================================================================
def hollow(p, half, outside, floor, rim):
    """An open box with a lining: its flat side from `outside` to `floor`, its walls on to `rim` (which may lie below: a lid)."""
    w, d = half
    wall, lining, edge = .014, .003, .002 if rim > floor else -.002

    def ring(a, b):
        return box(-a, -b, a, b)
    block(p, NAVY, (-w, -d, min(outside, floor)), (w, d, max(outside, floor)))
    lib.frame(p, NAVY, ring(w, d), ring(w - wall, d - wall), min(floor, rim), max(floor, rim))
    a, b = w - wall, d - wall
    lib.frame(p, TAN, ring(a + .001, b + .001), ring(a - lining, b - lining), min(floor, rim - edge), max(floor, rim - edge))
    block(p, TAN, (-a, -b, min(floor, floor + edge)), (a, b, max(floor, floor + edge)))


RIBS = (-.170, .170)


def trunk_ribs(p, half, z0, z1):
    """The upright stretch of each rib, before and behind."""
    d = half[1]
    for x in RIBS:
        block(p, OAK, (x - .018, -d - .008, z0), (x + .018, -d + .002, z1))
        block(p, OAK, (x - .018, d - .002, z0), (x + .018, d + .008, z1))


def corners(p, half, z):
    """Four brass corners, each an angle that goes round the edge and stays within the wall."""
    w, d = half
    outline = [(w - .030, d + .004), (w - .030, d - .010), (w - .010, d - .010), (w - .010, d - .030), (w + .004, d - .030), (w + .004, d + .004)]
    for sx in (1, -1):
        for sy in (1, -1):
            prism(p, GOLD, [(sx * x, sy * y) for x, y in outline][::-sx * sy], z, z + .035)


@piece("TravelTrunk")
def travel_trunk():
    """A steamer trunk with wooden ribs, brass corners, a lock, leather handles and stickers from far away."""
    p = Prop("GD_TravelTrunk_01")
    w, d, low, high = .300, .190, .255, .375
    hollow(p, (w, d), .012, .026, low)
    trunk_ribs(p, (w, d), .013, low)
    corners(p, (w, d), .012)
    for sx in (1, -1):
        for sy in (1, -1):
            lathe(p, BLACK, [(0, .018), (.016, .018)], centre=(sx * (w - .040), sy * (d - .040)), n=8)
        sweep(p, LEATHER, [(sx * (w - .002), -.062, .170), (sx * (w + .018), -.050, .160), (sx * (w + .022), 0, .154), (sx * (w + .018), .050, .160), (sx * (w - .002), .062, .170)], [.008, .010, .012, .010, .008], n=6)
        for y in (-.062, .062):
            block(p, GOLD, (sx * w - .006, y - .014, .158), (sx * w + .006, y + .014, .186))
    block(p, GOLD, (-.028, -d - .008, low - .060), (.028, -d + .002, low - .002), cut=.002)
    paint(p, GOLD, [(BROWN, lib.circle(8, .0060, 0, low - .030)), (BROWN, box(-.0025, low - .044, .0025, low - .030))], where=lambda c: c.y < -d - .007 and abs(c.x) < .03)
    return trunk_top(p, (w, d, low, high))


def trunk_top(p, sizes):
    """The trunk's stickers and its lid."""
    w, d, low, high = sizes
    front = front_of(-d + .001)
    paint(p, NAVY, [(RED, lib.circle(14, .042, -.085, .150)), (YELLOW, lib.chamfered(.092, .100, .046, .030, .006))], where=front)
    paint(p, RED, [(WHITE, [(-.113, .136), (-.057, .136), (-.085, .176)])], where=front)
    paint(p, YELLOW, [(BLUE, [(.056, .080), (.128, .080), (.128, .096), (.110, .088), (.092, .096), (.074, .088), (.056, .096)]), (RED, lib.circle(8, .0095, .092, .112))], where=front)
    with p.part("Lid", pivot=(0, d + .008, low), kind="hinge", axis="x", limit=-95):
        hollow(p, (w, d), high, high - .014, low + .001)
        trunk_ribs(p, (w, d), low + .002, high)
        for x in RIBS:
            block(p, OAK, (x - .018, -d - .008, high - .002), (x + .018, d + .008, high + .008))
        for z in (low + .001, high - .032):
            corners(p, (w, d), z)
        block(p, GOLD, (-.016, -d - .011, low - .022), (.016, -d + .002, low + .034), cut=.002)
        paint(p, NAVY, [(GREEN, lib.chamfered(-.060, .318, .050, .024, .006))], where=front)
        paint(p, GREEN, [(WHITE, [(-.098, .304), (-.022, .304), (-.046, .330), (-.060, .316), (-.078, .334)])], where=front)
        paint(p, NAVY, [(ORANGE, lib.circle(14, .048, .070, -.030))], view=UP, where=over(high - .001))
        paint(p, ORANGE, [(CREAM, [(.040, -.040), (.100, -.040), (.082, -.016), (.058, -.016)]), (CREAM, box(.067, -.014, .073, .006))], view=UP, where=over(high - .001))
    return p


@piece("Sled")
def sled():
    """A wooden sled with curled runners, slats and a pulling rope: drawn short, then stretched to its real length and height."""
    p = Prop("GD_Sled_01")
    for side in (1, -1):
        x = side * .150
        sweep(p, STEEL, [(x, .300, .0045), (x, -.190, .0045), (x, -.262, .020), (x, -.300, .064)], .0045, n=5)
        prism(p, OAK, [(.300, .008), (.300, .034), (-.180, .034), (-.238, .046), (-.268, .080), (-.262, .118), (-.240, .132), (-.222, .124), (-.222, .138), (-.246, .152), (-.284, .134), (-.302, .086), (-.262, .022), (-.190, .008)], x - .010, x + .010, plane="x")
        for y in (-.150, .060, .240):
            block(p, OAK, (x - .010, y - .014, .030), (x + .010, y + .014, .112))
    for y in (-.150, .060, .240):
        block(p, OAK, (-.160, y - .014, .108), (.160, y + .014, .126))
    for k in range(5):
        x = -.140 + .070 * k
        block(p, RED if k % 2 == 0 else CREAM, (x - .030, -.215, .125), (x + .030, .300, .138), cut=.002)
    rod(p, OAK, (-.164, -.252, .140), (.164, -.252, .140), .0085, n=7)
    sweep(p, TAN, [(-.120, -.252, .140), (-.116, -.290, .090), (-.080, -.305, .010), (0, -.308, .0055), (.080, -.305, .010), (.116, -.290, .090), (.120, -.252, .140)], .0050, n=5)
    for colour in (STEEL, OAK, RED, CREAM, TAN):
        for v in p._bm(colour).verts:
            v.co.y, v.co.z = v.co.y * 1.5, v.co.z * 1.45
    return p


# ===== To carry ===================================================================================================================
@piece("ButterflyNet")
def butterfly_net():
    """A butterfly net on a wooden handle, standing on the handle's end."""
    p = Prop("GD_ButterflyNet_01")
    lathe(p, RED, [(0, .012), (.004, .015), (.150, .015), (.154, .012)], n=8)
    lathe(p, OAK, [(.150, .0110), (.560, .0100)], n=8)
    lathe(p, STEEL, [(.552, .0125), (.590, .0115)], n=8)
    r, z = .110, .700
    hoop = [(r * cos(a), 0, z + r * sin(a)) for a in (2 * pi * k / 16 - pi / 2 for k in range(16))]
    sweep(p, STEEL, hoop, .0042, n=5, closed=True)

    def ring(share, back, drop, n=12):
        return [Vector((r * share * cos(2 * pi * k / n), back, z - drop + r * share * sin(2 * pi * k / n))) for k in range(n)]
    bag = [ring(.985, 0, 0), ring(.95, .070, .016), ring(.80, .140, .050), ring(.52, .190, .100), ring(.20, .212, .140)]
    for a, b in zip(bag, bag[1:]):
        for k in range(12):
            hol.facet(p, FROST, (a[k], b[k], b[(k + 1) % 12], a[(k + 1) % 12])[::-1])
    hol.fan(p, FROST, bag[-1], Vector((0, .216, z - .144)))
    for k in range(0, 12, 2):
        sweep(p, WHITE, [row[k] for row in bag], .0012, n=3)
    for row in bag[1:4]:
        sweep(p, WHITE, row, .0012, n=3, closed=True)
    return p


@piece("HikingStaff")
def hiking_staff():
    """A walking stick from a straight branch with a leather grip, a loop, a few badges and an iron tip."""
    p = Prop("GD_HikingStaff_01")
    sweep(p, DARK, [(0, 0, 0), (0, 0, .020), (0, 0, .050)], [.0040, .0110, .0125], n=8)
    sweep(p, "log", [(0, 0, .046), (.004, .002, .300), (-.003, 0, .460), (.003, -.002, .720), (0, 0, .920), (.004, 0, 1.040), (.018, 0, 1.095)], [.0125, .0140, .0145, .0150, .0165, .0200, .0140], n=8)
    sweep(p, "log", [(.002, 0, .560), (.020, -.004, .584)], [.0090, .0060], n=6)
    sweep(p, LEATHER, [(.0024, -.0018, .740), (.0012, -.0010, .830), (0, 0, .920)], [.0185, .0190, .0190], n=8)
    for z in (.740, .912):
        lathe(p, BROWN, [(z - .004, .0195), (z + .004, .0205), (z + .012, .0195)], centre=(.001, 0), n=8)
    sweep(p, LEATHER, [(.014, 0, .960), (.034, .004, .920), (.044, .006, .850), (.040, .004, .790), (.028, 0, .770), (.020, 0, .810), (.016, -.002, .956)], .0028, n=4)
    for z, colour, mark in ((.660, RED, WHITE), (.605, BLUE, YELLOW), (.550, YELLOW, PINE)):
        prism(p, colour, lib.chamfered(.001, z, .0080, .0170, .004), -.0168, -.0110, plane="y")
        paint(p, colour, [(mark, [(-.0045, z - .008), (.0065, z - .008), (.001, z + .008)])], where=lambda c, z=z: c.y < -.0165 and abs(c.z - z) < .02)
    return p


if __name__ == "__main__":
    import common
    common.palette_image()
    lib.run(PIECES, "Decor")
