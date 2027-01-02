"""Toys and jokes for a desk or a hand (docs/assets/briefs/playful-things.md, with each one's parts and sizes): a rubber chicken, a foam finger, a boombox, a
megaphone, bubble tea, a ukulele, a giant pencil, a star wand, a magician's hat, a feather duster, a disco ball, a chess set, a crystal ball, an answer ball,
a desk basketball hoop, a music box, a line of dominoes, a fidget spinner, an ant farm, a marble run and a desk catapult.

Run through tools/build_site_assets.py, group "desk_playful". The user sits at -Y and the front of each faces -Y.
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

YELLOW, ORANGE, RED, BLUE, WHITE, BLACK, PINK, GREEN = "paint_yellow", "food_orange", "berry_red", "label_blue", "paint_white", "black", "pink", "apple_green"
STEEL, DARK, GOLD, WALNUT, OAK, CREAM, TAN = "metal_galv", "metal_dark", "gold", "wood_dark", "wood_light", "cream", "tan"
GLASS, HAZE, LIT, VIOLET, CYAN, PURPLE = "clear_glass", "clear_violet", "glow_white", "glow_violet", "glow_cyan", "alien_violet"
SPIN = "spin"

PIECES, piece = lib.registry()


def around(turn, radius, z):
    return Vector((radius * cos(turn), radius * sin(turn), z))


# ===== To carry ===================================================================================================================
def chicken(key, place):
    """A rubber chicken. place(along, side, front) puts a point of it: along runs from its feet (0) to its comb (.46)."""
    p = Prop(key)
    trunk = ((.155, .010), (.170, .032), (.205, .047), (.245, .046), (.285, .030), (.315, .0185), (.390, .0165), (.405, .0225), (.425, .0235), (.440, .0140))
    sweep(p, YELLOW, [place(t, 0, 0) for t, _r in trunk], [r for _t, r in trunk], n=8)
    sweep(p, ORANGE, [place(.414, 0, .016), place(.410, 0, .036), place(.404, 0, .054)], [.0110, .0080, .0012], n=6)
    sweep(p, RED, [place(.402, 0, .018), place(.386, 0, .027), place(.374, 0, .026)], [.0050, .0075, .0020], n=5)
    for t, front, size in ((.436, .012, .0085), (.445, 0, .0100), (.440, -.013, .0085)):
        hol.ball(p, RED, place(t, 0, front), size, n=6)
    for side in (1, -1):
        hol.ball(p, WHITE, place(.423, side * .0185, .011), .0070, n=6)
        hol.ball(p, BLACK, place(.423, side * .0240, .0125), .0034, n=5)
        sweep(p, YELLOW, [place(.268, side * .030, 0), place(.240, side * .056, .004), place(.196, side * .060, .008)], [.0140, .0130, .0030], n=6)
        foot = place(.030, side * .030, .004)
        sweep(p, ORANGE, [place(.180, side * .020, 0), place(.100, side * .026, .006), foot], [.0120, .0070, .0055], n=6)
        for toe in (-.016, 0, .016):
            sweep(p, ORANGE, [foot, place(.004, side * .030 + toe, .012)], [.0055, .0030], n=5)
    return p


@piece("RubberChicken")
def rubber_chicken():
    """A rubber chicken, flat on its back."""
    return chicken("GD_RubberChicken_01", lambda t, side, front: (t - .22, side, .0434 + front))


@piece("RubberChickenHung")
def rubber_chicken_hung():
    """The same one upright, to be held by the neck."""
    return chicken("GD_RubberChicken_02", lambda t, side, front: (side, -front, t - .0024))


@piece("FoamFinger")
def foam_finger():
    """A big foam hand with one finger up and a 1 on it. It stands on its wrist."""
    p = Prop("GD_FoamFinger_01")
    hand = [(-.062, 0), (.062, 0), (.068, .080), (.118, .122), (.122, .146), (.102, .156), (.076, .142), (.076, .222), (.074, .402), (.060, .424), (.032, .424), (.018, .402), (.016, .226),
            (-.076, .218), (-.090, .200), (-.090, .100), (-.068, .070)]
    prism(p, BLUE, hand, -.030, .030, bevel=.008, plane="y")
    one = [[(-.022, .046), (.022, .046), (.022, .062), (-.022, .062)], [(-.008, .0615), (.009, .0615), (.009, .158), (-.008, .158)], [(-.0078, .158), (-.0078, .136), (-.026, .124), (-.026, .142)]]
    fingers = [[(x, .174), (x + .003, .174), (x + .003, .206), (x, .206)] for x in (-.052, -.020, .012)]
    paint(p, BLUE, [*[(WHITE, part) for part in one], *[(WHITE, line) for line in fingers]], where=lambda c: c.y < -.028)
    return p


@piece("Boombox")
def boombox():
    """A portable stereo: two big speakers, a cassette door, a tuning scale, buttons on top, a handle and an aerial."""
    p = Prop("GO_Boombox_01")
    block(p, DARK, (-.210, -.055, .006), (.210, .055, .210), cut=.010)
    for x in (-.150, .150):
        block(p, BLACK, (x - .030, -.040, 0), (x + .030, .040, .008))
    for side in (1, -1):
        x = side * .132
        lathe(p, STEEL, [(-.050, .068), (-.062, .068), (-.064, .060)], centre=(x, .086), axis="y", n=18)
        lathe(p, BLACK, [(-.060, .058), (-.0655, .056), (-.0655, .020)], centre=(x, .086), axis="y", n=18)
        lathe(p, RED, [(-.060, .018), (-.0700, .012)], centre=(x, .086), axis="y", n=10)
        block(p, STEEL, (side * .176 - .006, -.006, .205), (side * .176 + .006, .006, .262))
    block(p, STEEL, (-.182, -.007, .258), (.182, .007, .272), cut=.003)
    block(p, STEEL, (-.052, -.060, .034), (.052, -.050, .112))
    block(p, BLACK, (-.044, -.0625, .042), (.044, -.055, .104))
    for side in (1, -1):
        lathe(p, WHITE, [(-.060, .0100), (-.0650, .0090)], centre=(side * .019, .074), axis="y", n=8)
    block(p, CREAM, (-.190, -.0570, .170), (.100, -.050, .196))
    ticks = [(BLACK, [(x, .178), (x + .003, .178), (x + .003, .189), (x, .189)]) for x in (-.170, -.135, -.100, -.030, .005, .040, .075)]
    paint(p, CREAM, [(RED, [(-.063, .172), (-.057, .172), (-.057, .194), (-.063, .194)]), *ticks], where=lambda c: c.y < -.056)
    for x in (.126, .168):
        lathe(p, STEEL, [(-.050, .0155), (-.066, .0135)], centre=(x, .183), axis="y", n=10)
    for k in range(5):
        block(p, RED if k == 4 else STEEL, (-.050 + .0205 * k, -.046, .205), (-.033 + .0205 * k, -.026, .2155))
    sweep(p, STEEL, [(.192, .034, .205), (.192, .034, .214), (.060, .034, .330)], [.0045, .0036, .0020], n=5)
    hol.ball(p, STEEL, (.060, .034, .331), .0045, n=6)
    return p


@piece("Megaphone")
def megaphone():
    """A hand megaphone standing on its bell, with a pistol grip on one side and a carrying loop on the other."""
    p = Prop("GO_Megaphone_01")
    lathe(p, WHITE, [(.006, .108), (.060, .076), (.130, .052), (.200, .042), (.200, .036), (.130, .046), (.060, .070), (.006, .102)], n=18)
    lathe(p, RED, [(0, .104), (0, .114), (.012, .114), (.016, .102), (.010, .098)], n=18, wrap=True)
    lathe(p, RED, [(.196, .045), (.204, .049), (.262, .049), (.272, .040)], n=16)
    lathe(p, BLACK, [(.268, .030), (.284, .034), (.292, .028)], n=14)
    lathe(p, DARK, [(.100, .010), (.204, .034)], n=10)
    block(p, BLACK, (.044, -.014, .222), (.140, .014, .250), cut=.006)
    block(p, RED, (.066, -.007, .214), (.084, .007, .224))
    sweep(p, BLACK, [(-.046, 0, .212), (-.072, 0, .204), (-.082, 0, .232), (-.072, 0, .260), (-.046, 0, .254)], .0040, n=5)
    return p


@piece("BubbleTea")
def bubble_tea():
    """Milk tea with black pearls in a clear cup, a domed lid and a wide straw."""
    p = Prop("FD_BubbleTea_01")
    lathe(p, GLASS, [(0, .0300), (.004, .0320), (.130, .0440), (.134, .0460), (.140, .0460)], n=14)
    lathe(p, TAN, [(.005, .0250), (.110, .0375)], n=14)
    for ring, (z, count, r) in enumerate(((.012, 8, .0238), (.025, 7, .0252), (.038, 5, .0266))):
        for k in range(count):
            turn = 2 * pi * (k + .35 * ring) / count
            hol.ball(p, BLACK, around(turn, r, z), .0066, n=5)
    lathe(p, GLASS, [(.139, .0450), (.152, .0420), (.166, .0300), (.172, .0100)], n=14)
    lathe(p, PINK, [(.060, .0378), (.060, .0384), (.088, .0410), (.088, .0404)], n=14, wrap=True)
    rod(p, PINK, (-.007, 0, .012), (.003, 0, .232), .0066, n=8)
    return p


def ukulele(p, low):
    """A ukulele upright, its back at y = .0 and its foot at `low`."""
    half = [(.030, 0), (.072, .020), (.086, .054), (.076, .092), (.056, .118), (.056, .140), (.066, .166), (.060, .196), (.036, .216)]
    outline = [(x, low + z) for x, z in half] + [(-x, low + z) for x, z in half[::-1]]
    prism(p, "teddy", outline, -.050, 0, plane="y")
    prism(p, OAK, outline, -.056, -.050, plane="y")
    for base, colour, radius in ((OAK, "linen", .0320), ("linen", BLACK, .0270)):
        paint(p, base, [(colour, lib.circle(14, radius, 0, low + .140))], where=lambda c: c.y < -.055)
    block(p, WALNUT, (-.034, -.064, low + .060), (.034, -.055, low + .070))
    block(p, WALNUT, (-.017, -.064, low + .172), (.017, -.040, low + .420))
    prism(p, WALNUT, [(-.018, low + .418), (.018, low + .418), (.030, low + .450), (.024, low + .506), (-.024, low + .506), (-.030, low + .450)], -.058, -.044, plane="y")
    for k in range(6):
        block(p, STEEL, (-.0172, -.0655, low + .205 + .035 * k), (.0172, -.060, low + .2075 + .035 * k))
    for k in range(4):
        x = -.0105 + .0070 * k
        rod(p, WHITE, (x * 1.6, -.0655, low + .066), (x, -.0670, low + .420), .0010, n=3)
    for side in (1, -1):
        for z in (.458, .486):
            lathe(p, CREAM, [(side * .022, .0040), (side * .034, .0040), (side * .036, .0075), (side * .044, .0060)], centre=(-.051, low + z), axis="x", n=6)


@piece("Ukulele")
def ukulele_stand():
    """A ukulele on a small folding stand."""
    p = Prop("GD_Ukulele_01")
    ukulele(p, .040)
    for side in (1, -1):
        sweep(p, BLACK, [(side * .026, -.082, .060), (side * .026, -.080, .036), (side * .026, .0052, .036), (side * .030, .0052, .190)], .0055, n=6)
        sweep(p, BLACK, [(side * .026, -.066, .036), (side * .078, -.100, .0055)], .0055, n=6)
        sweep(p, BLACK, [(side * .026, .006, .036), (side * .078, .090, .0055)], .0055, n=6)
    rod(p, BLACK, (-.036, .0052, .186), (.036, .0052, .186), .0055, n=6)
    return p


@piece("UkuleleBare")
def ukulele_bare():
    """The same ukulele without the stand, to carry by the neck."""
    p = Prop("GD_Ukulele_02")
    ukulele(p, 0)
    return p


@piece("GiantPencil")
def giant_pencil():
    """A pencil nearly a metre long, standing on its eraser."""
    p = Prop("GD_GiantPencil_01")
    lathe(p, PINK, [(0, .030), (.006, .034), (.060, .034)], n=12)
    lathe(p, STEEL, [(.056, .0365), (.070, .0365), (.073, .0345), (.080, .0345), (.083, .0365), (.097, .0365), (.100, .0345), (.107, .0345), (.110, .0365), (.126, .0365)], n=12)
    lathe(p, YELLOW, [(.120, .0360), (.800, .0360)], n=6)
    lathe(p, OAK, [(.800, .0350), (.884, .0110)], n=6)
    lathe(p, DARK, [(.882, .0112), (.918, .0010)], n=6)
    return p


@piece("StarWand")
def star_wand():
    """A wand with a gold star and ribbons."""
    p = Prop("GD_StarWand_01")
    rod(p, WHITE, (0, 0, 0), (0, 0, .362), .0065, n=8)
    for k in range(6):
        lathe(p, "fabric_pink", [(.030 + .050 * k, .0074), (.050 + .050 * k, .0074)], n=8)
    star = [Vector((x, 0, .378 + z)) for x, z in worn.star(5, .070, .031)]
    for k, a in enumerate(star):
        b = star[(k + 1) % 10]
        for side, corners in ((-1, (b, a)), (1, (a, b))):
            hol.facet(p, "golden" if k % 2 else GOLD, (*corners, Vector((0, side * .017, .378))))
    for side, colour in ((1, PINK), (-1, PURPLE)):
        sweep(p, colour, [(side * .006, 0, .322), (side * .034, -.006, .300), (side * .030, .004, .262), (side * .052, 0, .228)], [.0050, .0060, .0050, .0015], n=4)
    return p


@piece("FeatherDuster")
def feather_duster():
    """A feather duster held feathers up: a turned handle and a bush of bright feathers."""
    p = Prop("GD_FeatherDuster_01")
    lathe(p, WALNUT, [(0, .010), (.006, .0135), (.020, .0100), (.090, .0125), (.160, .0085), (.190, .0085)], n=8)
    lathe(p, BLACK, [(.184, .0120), (.214, .0150)], n=8)
    for ring, (count, low, reach, high, colour) in enumerate(((7, .206, .078, .290, PINK), (7, .212, .070, .350, PURPLE), (6, .214, .038, .400, PINK))):
        for k in range(count):
            turn = 2 * pi * (k + .5 * ring) / count
            sweep(p, colour, [around(turn, .006, low), around(turn, reach * .62, low + (high - low) * .48), around(turn, reach, high - .012), around(turn, reach * 1.12, high - .034)],
                  [.0060, .0240, .0190, .0020], n=5)
    return p


# ===== Show and magic =============================================================================================================
@piece("MagicHat")
def magic_hat():
    """A magician's top hat upside down with a rabbit looking out, and a wand leaning on it."""
    p = Prop("GD_MagicHat_01")
    lathe(p, BLACK, [(0, .088), (.004, .092), (.130, .100), (.134, .150), (.140, .152), (.142, .146), (.140, .096), (.060, .090)], n=18)
    lathe(p, RED, [(.108, .0990), (.108, .1015), (.130, .1030), (.130, .0995)], n=18, wrap=True)
    lathe(p, RED, [(.110, .0935), (.112, .004)], n=18)
    blob(p, WHITE, (0, .010, .158), (.044, .040, .046), n=10, rings=4)
    blob(p, WHITE, (0, -.026, .148), (.022, .016, .016), n=8, rings=3)
    hol.ball(p, PINK, (0, -.043, .153), .0055, n=6)
    for side in (1, -1):
        sweep(p, WHITE, [(side * .016, .016, .192), (side * .026, .020, .236), (side * .028, .022, .286), (side * .024, .022, .306)], [.0110, .0165, .0120, .0020], n=6)
        sweep(p, PINK, [(side * .018, .0055, .206), (side * .0265, .0065, .240), (side * .0275, .0125, .284)], [.0035, .0070, .0025], n=5)
        hol.ball(p, "dark_brown", (side * .021, -.022, .170), .0060, n=6)
        blob(p, WHITE, (side * .050, -.068, .140), (.016, .020, .012), n=8, rings=2)
    low, high = Vector((.226, -.050, .0070)), Vector((.139, -.036, .170))
    sweep(p, DARK, [low, high], .0062, n=8)
    for share in (0, .91):
        sweep(p, CREAM, [low.lerp(high, share - .012), low.lerp(high, share + .10)], .0070, n=8)
    return p


@piece("DiscoBall")
def disco_ball():
    """A mirror ball hanging in a small steel bow; it turns."""
    p = Prop("GD_DiscoBall_01")
    lathe(p, BLACK, [(0, .078), (.006, .082), (.014, .078), (.020, .060)], n=18)
    sweep(p, STEEL, [(.062, 0, .014), (.098, 0, .060), (.112, 0, .126), (.098, 0, .192), (.056, 0, .238), (0, 0, .252)], .0045, n=6)
    mid, r = .132, .082
    with p.part("Ball", pivot=(0, 0, mid), kind=SPIN, axis="z", limit=360):
        tones = (STEEL, WHITE, CYAN, STEEL, WHITE, STEEL, VIOLET, WHITE, STEEL, LIT, STEEL)
        n, rows = 16, [(radians(a), r) for a in range(-80, 81, 16)]
        rings = [[around(2 * pi * k / n, rad * cos(a), mid + rad * sin(a)) for k in range(n)] for a, rad in rows]
        hol.surface(p, rings, lambda i, j: tones[(i * 4 + j * 3 + i * j % 3) % len(tones)])
        hol.fan(p, STEEL, rings[-1], Vector((0, 0, mid + r)))
        hol.fan(p, STEEL, rings[0], Vector((0, 0, mid - r)), flip=True)
        lathe(p, STEEL, [(mid + r - .004, .013), (mid + r + .006, .010)], n=8)
        rod(p, STEEL, (0, 0, mid + r), (0, 0, .252), .0015, n=5)
    return p


def man(p, colour, x, y, kind):
    """A chess piece on the square at column x, row y (0 to 7)."""
    at, low = (-.1295 + .037 * x, -.1295 + .037 * y), .0215
    shapes = {"pawn": (.034, .0105, .0065), "rook": (.042, .0120, .0100), "bishop": (.054, .0120, .0070), "queen": (.066, .0130, .0095), "king": (.074, .0130, .0095), "knight": (.030, .0120, .0080)}
    tall, foot, top = shapes[kind]
    lathe(p, colour, [(low, foot), (low + .007, foot * .92), (low + tall * .62, foot * .42), (low + tall * .78, top), (low + tall, top * (.95 if kind == "rook" else .45))], centre=at, n=6)
    if kind == "king":
        block(p, colour, (at[0] - .0018, at[1] - .0018, low + tall - .002), (at[0] + .0018, at[1] + .0018, low + tall + .012))
        block(p, colour, (at[0] - .0055, at[1] - .0018, low + tall + .004), (at[0] + .0055, at[1] + .0018, low + tall + .008))
    if kind == "knight":
        way = -1 if y > 3 else 1
        prism(p, colour, [(at[1] - way * .009, low + .020), (at[1] + way * .009, low + .020), (at[1] + way * .004, low + .034), (at[1] + way * .015, low + .036), (at[1] + way * .012, low + .046),
                          (at[1] - way * .002, low + .056), (at[1] - way * .010, low + .044)], at[0] - .0050, at[0] + .0050, plane="x")


@piece("ChessSet")
def chess_set():
    """A game of chess half played: a wooden board and the men that are left."""
    p = Prop("GD_ChessSet_01")
    block(p, WALNUT, (-.170, -.170, 0), (.170, .170, .020), cut=.006)
    edge, step = -.148, .037
    for i in range(8):
        for j in range(8):
            x, y = edge + step * i, edge + step * j
            hol.facet(p, CREAM if (i + j) % 2 else "leather_brown", [(x, y, .0208), (x + step, y, .0208), (x + step, y + step, .0208), (x, y + step, .0208)])
    pale = (("king", 6, 0), ("rook", 5, 0), ("queen", 3, 2), ("knight", 2, 2), ("bishop", 4, 3), ("pawn", 5, 1), ("pawn", 6, 1), ("pawn", 7, 2), ("pawn", 3, 3), ("pawn", 0, 1))
    dark = (("king", 6, 7), ("rook", 0, 7), ("queen", 3, 6), ("knight", 5, 5), ("bishop", 1, 5), ("pawn", 5, 6), ("pawn", 6, 5), ("pawn", 7, 6), ("pawn", 3, 4), ("pawn", 0, 6))
    for colour, men in ((CREAM, pale), (BLACK, dark)):
        for kind, x, y in men:
            man(p, colour, x, y, kind)
    return p


@piece("CrystalBall")
def crystal_ball():
    """A fortune teller's ball: glass with a violet mist and a star inside, on a gold foot with three claws."""
    p = Prop("GD_CrystalBall_01")
    lathe(p, GOLD, [(0, .060), (.008, .064), (.016, .052), (.028, .030), (.036, .034)], n=14)
    mid, r = .112, .078
    lathe(p, HAZE, [(mid + r * sin(radians(a)), max(.002, r * cos(radians(a)))) for a in range(-90, 91, 20)], n=16)
    for k in range(3):
        turn = 2 * pi * k / 3 - pi / 2
        sweep(p, GOLD, [around(turn, .028, .028), around(turn, .064, .046), around(turn, .0795, .086), around(turn, .0770, .104)], [.0080, .0070, .0055, .0030], n=6)
    for k in range(3):
        turn = 2 * pi * k / 3
        sweep(p, VIOLET, [around(turn + .42 * s, .050 - .005 * s, mid - .044 + .009 * s) for s in range(7)], [.0010, .0050, .0075, .0080, .0070, .0045, .0010], n=6)
    star = [Vector((x, 0, mid + .010 + z)) for x, z in worn.star(4, .030, .009)]
    for k, a in enumerate(star):
        b = star[(k + 1) % 8]
        for side, corners in ((-1, (b, a)), (1, (a, b))):
            hol.facet(p, LIT, (*corners, Vector((0, side * .008, mid + .010))))
    return p


@piece("AnswerBall")
def answer_ball():
    """A black ball that answers questions: a round window with a blue triangle in it, on a ring so that it does not roll off."""
    p = Prop("GD_AnswerBall_01")
    lathe(p, GOLD, [(0, .034), (0, .042), (.014, .040), (.014, .032)], n=16, wrap=True)
    mid, r = .060, .056
    lathe(p, BLACK, [(r * sin(radians(a)), max(.002, r * cos(radians(a)))) for a in (-58, -40, -20, 0, 20, 40, 60, 76, 90)], centre=(0, mid), axis="y", n=16)
    lathe(p, WHITE, [(-.046, .0300), (-.0490, .0285), (-.0495, .0220), (-.0470, .0215)], centre=(0, mid), axis="y", n=14)
    lathe(p, "navy", [(-.046, .0225), (-.0482, .0225)], centre=(0, mid), axis="y", n=14)
    prism(p, CYAN, [(-.0150, mid - .0090), (.0150, mid - .0090), (0, mid + .0165)], -.0488, -.0475, plane="y")
    return p


@piece("MusicBox")
def music_box():
    """A music box with its lid up: a dancer turns on a small stage in front of the mirror; a key at the side winds it."""
    p = Prop("GD_MusicBox_01")
    block(p, "fabric_pink", (-.075, -.055, .006), (.075, .055, .070))
    for x in (-.060, .060):
        for y in (-.042, .042):
            lathe(p, GOLD, [(0, .005), (.007, .009)], centre=(x, y), n=8)
    block(p, GOLD, (-.077, -.057, .062), (.077, .057, .068))
    block(p, CREAM, (-.070, -.050, .0690), (.070, .050, .0715))
    block(p, "fabric_pink", (-.075, .050, .068), (.075, .062, .168))
    block(p, GOLD, (-.066, .0480, .078), (.066, .052, .160))
    block(p, "glass", (-.060, .0465, .084), (.060, .050, .154))
    lathe(p, GOLD, [(.0705, .032), (.0770, .030)], centre=(0, -.006), n=16)
    with p.part("Dancer", pivot=(0, -.006, .077), kind=SPIN, axis="z", limit=360):
        y = -.006
        sweep(p, CREAM, [(0, y, .0765), (0, y, .102)], [.0016, .0032], n=5)
        sweep(p, CREAM, [(0, y, .104), (.012, y, .096), (.001, y, .090)], [.0032, .0030, .0018], n=5)
        lathe(p, PINK, [(.100, .0240), (.1035, .0245), (.109, .0070), (.122, .0062), (.126, .0040)], centre=(0, y), n=12)
        for side in (1, -1):
            sweep(p, CREAM, [(side * .005, y, .124), (side * .0160, y, .134), (side * .0050, y, .149)], .0019, n=4)
        sweep(p, CREAM, [(0, y, .124), (0, y, .131)], .0018, n=5)
        hol.ball(p, CREAM, (0, y, .1345), .0058, n=7)
        hol.ball(p, "dark_brown", (0, y + .0020, .1385), .0050, n=7)
    sweep(p, GOLD, [(.073, 0, .038), (.088, 0, .038)], .0026, n=6)
    prism(p, GOLD, chamfered(.094, .038, .0075, .0120, .003), -.0015, .0015, plane="y")
    return p


# ===== Games ======================================================================================================================
@piece("DeskHoop")
def desk_hoop():
    """A basketball hoop for the desk top: a board on a pole, a ring with its net, and the ball beside it."""
    p = Prop("GD_DeskHoop_01")
    block(p, BLACK, (-.070, -.050, 0), (.070, .060, .014), cut=.005)
    rod(p, STEEL, (0, .046, .010), (0, .046, .230), .0060, n=8)
    block(p, WHITE, (-.090, .032, .200), (.090, .040, .320))
    lines = []
    for z, across, high, wide in ((.260, .090, .060, .007), (.250, .032, .025, .005)):
        for side in (1, -1):
            lines += [chamfered(0, z + side * (high - wide / 2), across, wide / 2, .0002), chamfered(side * (across - wide / 2), z, wide / 2, high - wide, .0002)]
    paint(p, WHITE, [(RED, line) for line in lines], where=lambda c: c.y < .033)
    ring = [(.045 * cos(2 * pi * k / 14), -.020 + .045 * sin(2 * pi * k / 14), .226) for k in range(14)]
    sweep(p, ORANGE, ring, .0030, n=5, closed=True)
    block(p, ORANGE, (-.012, .022, .222), (.012, .034, .230))
    rows = [(.226, .0445), (.204, .0360), (.184, .0300), (.168, .0290)]
    for k in range(8):
        for way in (1, -1):
            sweep(p, CREAM, [Vector((0, -.020, 0)) + around(2 * pi * (k + way * .5 * i) / 8, r, z) for i, (z, r) in enumerate(rows)], .0009, n=3)
    at = Vector((.128, -.040, .0290))
    blob(p, ORANGE, at, (.029, .029, .029), n=12, rings=4)
    for turn in (0, pi / 2):
        sweep(p, DARK, [at + Vector((.0288 * cos(a) * cos(turn), .0288 * cos(a) * sin(turn), .0288 * sin(a))) for a in (2 * pi * k / 16 for k in range(16))], .0009, n=3, closed=True)
    sweep(p, DARK, [at + Vector((.0288 * cos(a), .0288 * sin(a), 0)) for a in (2 * pi * k / 16 for k in range(16))], .0009, n=3, closed=True)
    return p


@piece("DominoLine")
def domino_line():
    """Fourteen dominoes set up in a bend, waiting for a finger."""
    p = Prop("GD_DominoLine_01")
    tones = (RED, WHITE, BLUE, YELLOW, GREEN)
    for k in range(14):
        s = k / 13
        x, y = -.190 + .380 * s, .055 * sin(2 * pi * s)
        way = Vector((.380, .055 * 2 * pi * cos(2 * pi * s), 0)).normalized()
        side = Vector((-way.y, way.x, 0))
        skin(p, tones[k % 5], [[Vector((x, y, z)) + way * u + side * v for u, v in ((.004, -.012), (-.004, -.012), (-.004, .012), (.004, .012))] for z in (0, .048)])
        dot = BLACK if tones[k % 5] in (WHITE, YELLOW) else CREAM
        for turn in (1, -1):
            def face(u, z, at=Vector((x, y, 0)) - way * .0040 * turn, side=side * -turn):
                return at + side * u + Vector((0, 0, z))
            for outline in (chamfered(0, .0240, .0100, .0008, .0002), lib.circle(6, .0024, 0, .012), lib.circle(6, .0024, 0, .036)):
                worn.mark(p, dot, outline, face)
    return p


@piece("FidgetSpinner")
def fidget_spinner():
    """A three-armed spinner that turns on its middle."""
    p = Prop("GD_FidgetSpinner_01")
    lathe(p, STEEL, [(0, .0100), (.002, .0115), (.0130, .0115), (.0150, .0100)], n=14)
    with p.part("Arms", pivot=(0, 0, .0075), kind=SPIN, axis="z", limit=360):
        lathe(p, BLUE, [(.003, .0112), (.003, .0170), (.012, .0170), (.012, .0112)], n=14, wrap=True)
        for k in range(3):
            turn = 2 * pi * k / 3 + pi / 2
            at = around(turn, .0270, 0)
            lathe(p, BLUE, [(.003, .0080), (.003, .0145), (.012, .0145), (.012, .0080)], centre=(at.x, at.y), n=12, wrap=True)
            lathe(p, STEEL, [(.0026, .0082), (.0124, .0082)], centre=(at.x, at.y), n=12)
            lathe(p, BLACK, [(.0020, .0035), (.0128, .0035)], centre=(at.x, at.y), n=8)
    return p


@piece("AntFarm")
def ant_farm():
    """Ants between two panes: sand with tunnels and rooms in it, a green hill on top and a few ants on the way."""
    p = Prop("GD_AntFarm_01")
    for x in (-.090, .090):
        block(p, GREEN, (x - .022, -.045, 0), (x + .022, .045, .012), cut=.004)
    outer, inner = chamfered(0, .116, .140, .106, .006), chamfered(0, .116, .128, .094, .004)
    lib.frame(p, GREEN, outer, inner, -.014, .014, plane="y")
    sand = [(-.129, .0215), (.129, .0215), (.129, .158), (.080, .164), (.030, .176), (-.030, .168), (-.080, .160), (-.129, .162)]
    prism(p, "straw", sand, -.0070, .0070, plane="y")
    tunnels = []
    for path in ([(-.060, .160), (-.066, .130), (-.040, .100), (-.060, .066)], [(-.066, .130), (-.096, .110)], [(-.040, .100), (.020, .092), (.060, .112)], [(.020, .092), (.030, .056), (.076, .046)]):
        tunnels += worn.stroke(path, .0100)
    tunnels += [[(x + u, z + v) for u, v in lib.oval(10, w, h)] for x, z, w, h in ((-.062, .056, .026, .013), (.080, .116, .026, .014), (.086, .044, .024, .012), (-.096, .110, .018, .010))]
    for view in ((0, -1, 0), (0, 1, 0)):
        paint(p, "straw", [("teddy", [(x * -view[1], z) for x, z in outline]) for outline in tunnels], view=view)
    for x, z, turn in ((-.050, .112, 2.2), (.000, .0945, .1), (.026, .070, 1.3), (.084, .114, .3), (-.066, .056, 3.0), (.020, .1785, .1), (.094, .042, 2.9)):
        way = Vector((cos(turn), 0, sin(turn)))
        for off, size in ((-.0078, .0050), (0, .0036), (.0068, .0042)):
            hol.ball(p, BLACK, Vector((x, -.0062, z)) + way * off, size, n=5)
    blob(p, "plant_green", (.096, 0, .164), (.026, .0068, .012), n=8, rings=2)
    sweep(p, "plant_green", [(-.100, 0, .158), (-.098, 0, .180), (-.106, 0, .196)], [.0025, .0020, .0008], n=4)
    block(p, GLASS, (-.129, -.0125, .021), (.129, -.0110, .211))
    block(p, GLASS, (-.129, .0110, .021), (.129, .0125, .211))
    return p


@piece("MarbleRun")
def marble_run():
    """A wooden marble run: three sloping tracks between two posts, a tray below and marbles on their way down."""
    p = Prop("GD_MarbleRun_01")
    block(p, OAK, (-.160, -.050, 0), (.160, .050, .014), cut=.004)
    for lo, hi in (((-.155, -.046, .012), (.155, -.040, .030)), ((-.155, .040, .012), (.155, .046, .030)), ((-.155, -.046, .012), (-.149, .046, .030)), ((.149, -.046, .012), (.155, .046, .030))):
        block(p, WALNUT, lo, hi)
    for x in (-.110, .110):
        block(p, OAK, (x - .009, .016, .012), (x + .009, .034, .300), cut=.003)
    for k, (colour, high) in enumerate(((RED, .262), (YELLOW, .186), (BLUE, .110))):
        side = 1 if k % 2 else -1
        ends = [(side * .140, high), (-side * .122, high - .044)]
        profile = [(-.018, .014), (-.014, .014), (-.011, .004), (.011, .004), (.014, .014), (.018, .014), (.018, -.004), (-.018, -.004)]
        skin(p, colour, [[(x, v, z + w) for v, w in (profile if side < 0 else profile[::-1])] for x, z in ends])
        x, z = ends[0]
        block(p, colour, tuple(min(a, b) for a, b in zip((x, -.018, z - .004), (x + side * .005, .018, z + .020))), tuple(max(a, b) for a, b in zip((x, -.018, z - .004), (x + side * .005, .018, z + .020))))
    for x, high, side, colour in ((-.100, .262, -1, GREEN), (.040, .186, 1, PINK), (-.020, .110, -1, CYAN)):
        fall = .044 / .262
        hol.ball(p, colour, (x, 0, high - fall * (.140 - side * x) + .004 + .0095 * (1 + fall ** 2) ** .5), .0095, n=8)
    for x, y, colour in ((.130, -.014, PINK), (.112, .002, CYAN), (-.060, -.020, GREEN)):
        hol.ball(p, colour, (x, y, .0235), .0095, n=8)
    return p


@piece("DeskCatapult")
def desk_catapult():
    """A little wooden catapult with a ball of paper in its spoon and two more beside it."""
    p = Prop("GD_DeskCatapult_01")
    for side in (1, -1):
        x = side * .040
        block(p, OAK, (x - .006, -.090, .008), (x + .006, .090, .022))
        block(p, OAK, (x - .006, -.018, .020), (x + .006, -.004, .118))
        sweep(p, OAK, [(x, -.074, .020), (x, -.014, .094)], .0055, n=4)
        for y in (-.066, .066):
            lathe(p, WALNUT, [(x + side * .006, .0190), (x + side * .013, .0190)], centre=(y, .0190), axis="x", n=12)
            lathe(p, GOLD, [(x + side * .012, .0050), (x + side * .0155, .0040)], centre=(y, .0190), axis="x", n=6)
    for y, z in ((-.082, .015), (.082, .015), (-.011, .110)):
        rod(p, WALNUT, (-.040, y, z), (.040, y, z), .0050, n=6)
    rod(p, CREAM, (-.036, .010, .020), (.036, .010, .020), .0085, n=8)
    with p.part("Arm", pivot=(0, .010, .020), kind="hinge", axis="x", limit=54):
        sweep(p, WALNUT, [(0, .006, .018), (0, .084, .086)], .0055, n=4)
        lathe(p, WALNUT, [(.082, .0060), (.088, .0190), (.100, .0240), (.100, .0200), (.092, .0160)], centre=(0, .096), n=10)
        blob(p, WHITE, (0, .096, .109), (.0180, .0175, .0170), n=7, rings=2)
    for x, y in ((.092, -.040), (.108, .012)):
        blob(p, WHITE, (x, y, .0160), (.0170, .0180, .0160), n=7, rings=2, rot=(0, 0, 40 * x))
    return p


if __name__ == "__main__":
    import common
    common.palette_image()
    lib.run(PIECES, "Decor")
