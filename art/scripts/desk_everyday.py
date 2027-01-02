"""Everyday things for a desk or a hand (docs/assets/briefs/everyday-things.md, with each one's parts and sizes): a tablet and a laptop on their stands, a VR headset, an e-reader,
a drawing screen, a camera, a 3D printer, a stovetop espresso pot, pour-over coffee, a tea set, a carafe, a tissue box, a small desk shelf, books between two book
ends, a humidifier, a plant mister, knitting, a jigsaw, lunch and fruit; and to carry a yoga mat, folders, four coffees, a guitar case, groceries and a cat.

Run through tools/build_site_assets.py, group "desk_everyday". The user sits at -Y and the front of each faces -Y.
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
STEEL, DARK, GOLD, WALNUT, OAK, CREAM, TAN, TEAL, SKY = "metal_galv", "metal_dark", "gold", "wood_dark", "wood_light", "cream", "tan", "trailer_teal", "tile_blue"
GLASS, WATER, MIST, COFFEE, LIT, LEAF, NAVY, GREY = "clear_glass", "clear_water", "clear_white", "dark_brown", "glow_white", "pine", "navy", "grey_suit"

SLIDE, UP = "slide", (0, 0, 1)

PIECES, piece = lib.registry()


def leaning(foot, tilt, thick, long):
    """The side view (y, z) of a slab that stands on `foot` and leans back by `tilt` degrees: its front, its top, its back."""
    up, back = Vector((sin(radians(tilt)), cos(radians(tilt)))), Vector((cos(radians(tilt)), -sin(radians(tilt))))
    a = Vector(foot)
    return [tuple(q) for q in (a, a + up * long, a + up * long + back * thick, a + back * thick)]


def box(u0, v0, u1, v1):
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def seen(view, where):
    """Which faces a picture is painted on: those that look along `view` and whose middle passes `where`."""
    return {"view": view, "where": where}


def screen(p, base, panel, marks, **how):
    """A lit panel painted into `base`, with a picture painted into the panel. panel: (colour, outline)."""
    paint(p, base, [panel], **how)
    paint(p, panel[0], marks, **how)


def cup(p, colour, at, radius, tall, drink=None, wall=.003):
    """An open cup or bowl, a little narrower at the foot, with what is in it."""
    x, y, z = at
    lathe(p, colour, [(z, radius * .70), (z + tall * .25, radius * .88), (z + tall, radius), (z + tall, radius - wall), (z + tall * .3, radius * .84 - wall), (z + wall, radius * .5)], centre=(x, y), n=12)
    if drink:
        lathe(p, drink, [(z + tall * .5, radius * .80), (z + tall * .84, radius - wall * .9)], centre=(x, y), n=12)


# ===== Screens ====================================================================================================================
@piece("TabletStand")
def tablet_stand():
    """A tablet on an aluminium stand, a recipe on its screen."""
    p = Prop("GO_TabletStand_01")
    block(p, STEEL, (-.065, -.055, 0), (.065, .075, .006), cut=.003)
    prism(p, STEEL, [(.040, .004), (.054, .004), (.024, .100), (.005, .100)], -.022, .022, plane="x")
    prism(p, STEEL, leaning((-.022, .030), 20, .005, .105), -.048, .048, plane="x")
    prism(p, STEEL, [(-.041, .026), (-.010, .018), (-.008, .034), (-.034, .036), (-.036, .040), (-.041, .040)], -.048, .048, plane="x")
    prism(p, DARK, leaning((-.030, .033), 20, .0082, .180), -.124, .124, plane="x")
    low, high = .046, .190
    marks = [(ORANGE, box(-.105, .092, -.010, .180))]
    marks += [(GREY, box(.006, z, .006 + w, z + .005)) for z, w in ((.166, .090), (.152, .075), (.138, .094), (.124, .060), (.110, .084))]
    paint(p, DARK, [(TEAL, box(-.115, low, .115, .076))])
    screen(p, DARK, (WHITE, box(-.115, .082, .115, high)), marks)
    paint(p, ORANGE, [(RED, [(-.085, .120), (-.058, .104), (-.030, .120), (-.036, .146), (-.058, .156), (-.080, .146)]), (LEAF, box(-.066, .158, -.050, .170))])
    return p


@piece("LaptopStand")
def laptop_stand():
    """An open laptop raised to eye height on a bent stand, with room for papers below."""
    p = Prop("GO_LaptopStand_01")
    for side in (1, -1):
        prism(p, STEEL, [(-.090, 0), (.100, 0), (.100, .006), (.066, .006), (.090, .128), (.083, .130), (-.088, .100), (-.088, .094), (.078, .121), (.056, .006), (-.090, .006)],
              side * .085 - .017, side * .085 + .017, plane="x")
    block(p, STEEL, (-.070, .070, 0), (.070, .098, .006))
    body = [(-.118, .0945), (.112, .1355), (.1098, .1485), (-.1202, .1075)]
    prism(p, GREY, body, -.160, .160, plane="x")
    prism(p, STEEL, [(-.103, .090), (-.090, .094), (-.0915, .100), (-.121, .0955), (-.126, .111), (-.131, .109), (-.125, .089)], -.090, -.060, plane="x")
    prism(p, STEEL, [(-.103, .090), (-.090, .094), (-.0915, .100), (-.121, .0955), (-.126, .111), (-.131, .109), (-.125, .089)], .060, .090, plane="x")
    deck = seen(UP, lambda c: c.z > .1)
    paint(p, GREY, [(DARK, box(-.045, -.100, .045, -.026))], **deck)
    screen(p, GREY, (BLACK, box(-.140, -.012, .140, .088)), [(DARK, box(-.134 + .0335 * k, v, -.1035 + .0335 * k, v + .0155)) for v in (-.008, .0115, .031, .0505, .070) for k in range(8)], **deck)
    prism(p, GREY, leaning((.100, .1455), 12, .007, .212), -.160, .160, plane="x")
    rod(p, DARK, (-.130, .108, .146), (.130, .108, .146), .0055)
    low = .162
    marks = [(WHITE, box(-.140, .176, .040, .334)), (SKY, box(.052, .262, .140, .334)), (ORANGE, box(.052, .176, .140, .250))]

    def lid(c):
        """A face on the lid's inside."""
        return c.z > .17 and c.y < .147
    screen(p, GREY, (NAVY, box(-.152, low, .152, .346)), marks, where=lid)
    paint(p, WHITE, [(DARK, box(-.128, z, -.128 + w, z + .005)) for z, w in ((.316, .110), (.300, .150), (.284, .140), (.268, .152), (.244, .120), (.228, .148), (.212, .090))], where=lid)
    return p


@piece("VRHeadset")
def vr_headset():
    """A VR headset put down on the desk with its two controllers."""
    p = Prop("GO_VRHeadset_01")
    skin(p, WHITE, [[(x, y, z) for x, z in lib.chamfered(0, .050, hx, hz, .020)] for y, hx, hz in ((-.060, .074, .034), (-.050, .088, .046), (.000, .092, .050), (.020, .088, .048))])
    screen(p, WHITE, (BLACK, lib.chamfered(0, .050, .066, .026, .012)), [(SKY, lib.circle(8, .0085, x, .050)) for x in (-.046, .046)], where=lambda c: c.y < -.058)
    skin(p, GREY, [[(x, y, z) for x, z in lib.chamfered(0, .050, hx, hz, .018)] for y, hx, hz in ((.018, .080, .042), (.046, .076, .038))])
    eyes = seen((0, 1, 0), lambda c: c.y > .045)
    paint(p, GREY, [(BLACK, lib.chamfered(0, .050, .062, .026, .016))], **eyes)
    for side in (1, -1):
        lathe(p, DARK, [(.045, .0215), (.050, .0215), (.050, .0175), (.047, .0165)], centre=(side * .032, .050), axis="y", n=12)
        lathe(p, SKY, [(.0455, .0170), (.0480, .0165), (.0490, .0090)], centre=(side * .032, .050), axis="y", n=12)
        worn.ribbon(p, GREY, [(side * .086, .004, .052), (side * .098, .060, .054), (side * .088, .130, .056), (side * .050, .172, .058), (0, .182, .058)],
                    [(side, 0, 0), (side, 0, 0), (side, .35, 0), (side * .6, 1, 0), (0, 1, 0)], .026, .005)
        block(p, WHITE, (min(side * .084, side * .100), -.014, .036), (max(side * .084, side * .100), .030, .066), cut=.004)
    worn.ribbon(p, GREY, [(0, .006, .098), (0, .060, .118), (0, .120, .110), (0, .170, .082), (0, .182, .062)], [(0, -.3, 1), (0, 0, 1), (0, .4, 1), (0, 1, .6), (0, 1, 0)], .024, .004)
    lathe(p, WHITE, [(.176, .020), (.192, .018)], centre=(0, .060), axis="y", n=10)
    for side in (1, -1):
        x = side * .150
        sweep(p, WHITE, [(x, -.030, .0140), (x, -.072, .0155), (x + side * .003, -.108, .024)], [.014, .0155, .019], n=8)
        sweep(p, GREY, [(x + side * .003, -.104, .024), (x + side * .003, -.116, .027)], [.0192, .0170], n=8)
        sweep(p, WHITE, [(x + side * .003 + .038 * cos(t), -.128 + .030 * sin(t), .032 + .008 * sin(t)) for t in (2 * pi * k / 12 for k in range(12))], .0055, n=5, closed=True)
        lathe(p, BLACK, [(.038, .0055), (.050, .0050), (.052, .0075), (.055, .0060)], centre=(x, -.100), n=8)
        hol.ball(p, RED if side > 0 else BLUE, (x + side * .010, -.088, .036), .0045, n=6)
    return p


@piece("EReader")
def e_reader():
    """An e-reader standing in its folded cover, a page of a novel on it."""
    p = Prop("GO_EReader_01")
    prism(p, BLACK, leaning((-.030, .005), 24, .008, .168), -.060, .060, plane="x")
    low = .020
    marks = [(DARK, box(-.022, .134, .022, .140))]
    marks += [(DARK, box(-.042, .124 - .010 * k, -.042 + w, .1275 - .010 * k)) for k, w in enumerate((.084, .080, .084, .050, .082, .084, .078, .084, .036))]
    screen(p, BLACK, (CREAM, box(-.051, low, .051, .150)), marks)
    prism(p, TEAL, leaning((-.0222, .0015), 24, .004, .176), -.064, .064, plane="x")
    prism(p, TEAL, [(-.042, 0), (.082, 0), (.082, .004), (-.042, .004)], -.064, .064, plane="x")
    prism(p, TEAL, [(.082, .0005), (.078, .0005), (.030, .100), (.034, .1015)], -.064, .064, plane="x")
    prism(p, TEAL, [(-.042, .001), (-.030, .001), (-.030, .009), (-.042, .009)], -.064, .064, plane="x")
    return p


@piece("SketchTablet")
def sketch_tablet():
    """A drawing screen on its fold-out foot with a half-finished picture, and the pen in its stand."""
    p = Prop("GO_SketchTablet_01")
    slab = [(-.130, .012), (.126, .098), (.1225, .109), (-.1335, .023)]
    prism(p, DARK, slab, -.190, .190, plane="x")
    for side in (1, -1):
        prism(p, GREY, [(.040, .060), (.052, .064), (.100, 0), (.088, 0)], side * .130 - .012, side * .130 + .012, plane="x")
    block(p, DARK, (-.190, -.136, 0), (.190, -.116, .0135))
    marks = [(SKY, box(-.140, -.010, .168, .098)), (ORANGE, box(-.140, -.060, .020, -.010))]
    marks += [(GREY, [(.050, -.096), (.140, -.050), (.142, -.053), (.053, -.099)]), (GREY, [(.080, -.100), (.160, -.062), (.162, -.065), (.083, -.103)])]
    top = seen(UP, lambda c: c.z > .018 and c.x < .2)
    paint(p, DARK, [(c, lib.circle(8, .0085, -.169, .084 - .034 * k)) for k, c in enumerate((RED, ORANGE, YELLOW, GREEN, BLUE, PINK))], **top)
    screen(p, DARK, (WHITE, box(-.150, -.118, .178, .108)), marks, **top)
    paint(p, SKY, [(YELLOW, lib.circle(10, .020, .110, .066)), (LEAF, [(-.140, -.010), (-.140, .020), (-.090, .062), (-.034, -.010)]), (TEAL, [(-.030, -.010), (.030, .040), (.084, -.010)])], **top)
    lathe(p, GREY, [(0, .024), (.012, .024), (.024, .012), (.028, .012)], centre=(.235, .020), n=12)
    sweep(p, BLACK, [(.235, .020, .022), (.235, .024, .040), (.235, .046, .140), (.235, .050, .158)], [.0015, .0050, .0055, .0040], n=8)
    return p


# ===== Machines ===================================================================================================================
@piece("Camera")
def camera():
    """A camera on a small tripod, ready for a video call."""
    p = Prop("GD_Camera_01")
    hub = Vector((0, 0, .084))
    for turn in (90, 210, 330):
        sweep(p, BLACK, [hub, (.046 * cos(radians(turn)), .046 * sin(radians(turn)), .040), (.074 * cos(radians(turn)), .074 * sin(radians(turn)), .0040)], [.0085, .0080, .0060], n=6)
    lathe(p, BLACK, [(.074, .012), (.094, .012), (.096, .007), (.104, .007)], n=8)
    hol.ball(p, STEEL, (0, 0, .106), .011, n=8)
    block(p, BLACK, (-.022, -.020, .114), (.022, .020, .121), cut=.003)
    block(p, GREY, (-.060, -.018, .120), (.060, .018, .182), cut=.005)
    block(p, STEEL, (-.058, -.0165, .180), (.058, .0165, .190), cut=.004)
    block(p, STEEL, (-.016, -.017, .186), (.016, .015, .203), cut=.005)
    prism(p, GREY, lib.chamfered(.048, .151, .013, .029, .005), -.030, -.016, bevel=.003, plane="y")
    lathe(p, BLACK, [(-.016, .030), (-.034, .030), (-.036, .0275), (-.060, .0275), (-.064, .0255), (-.060, .0215), (-.046, .0190)], centre=(-.010, .151), axis="y", n=16)
    lathe(p, STEEL, [(-.0335, .0306), (-.0375, .0306)], centre=(-.010, .151), axis="y", n=16)
    lathe(p, SKY, [(-.045, .0200), (-.052, .0160), (-.055, .0080)], centre=(-.010, .151), axis="y", n=12)
    lathe(p, RED, [(.188, .0060), (.1945, .0055)], centre=(.044, -.004), n=8)
    lathe(p, BLACK, [(.188, .0090), (.1965, .0085)], centre=(-.040, .002), n=10)
    prism(p, BLACK, lib.chamfered(0, .152, .036, .022, .003), .016, .0205, plane="y")
    paint(p, BLACK, [(SKY, box(-.032, .134, .032, .170))], view=(0, 1, 0), where=lambda c: c.y > .020)
    return p


@piece("Printer3D")
def printer_3d():
    """A 3D printer half way through a little boat, a spool of plastic on top."""
    p = Prop("GO_Printer3D_01")
    block(p, DARK, (-.170, -.150, 0), (.170, .150, .050), cut=.006)
    paint(p, DARK, [(SKY, box(-.150, .014, -.080, .040))], where=lambda c: c.y < -.14)
    lathe(p, STEEL, [(-.148, .013), (-.164, .012)], centre=(-.050, .027), axis="y", n=12)
    with p.part("Bed", pivot=(0, 0, .050), kind=SLIDE, axis="y", limit=.04):
        block(p, STEEL, (-.030, -.090, .048), (.030, .090, .062))
        block(p, BLACK, (-.110, -.110, .061), (.110, .110, .068), cut=.004)
        hull = [(-.045, .034), (.020, .034), (.052, .008), (.030, .0005), (-.038, .0005)]
        prism(p, ORANGE, [(x, .0675 + z) for x, z in hull], -.022, .022, bevel=.005, plane="y")
        block(p, ORANGE, (-.028, -.016, .100), (.006, .016, .116))
    for side in (1, -1):
        block(p, DARK, (side * .155 - .013, .030, .046), (side * .155 + .013, .058, .395))
        rod(p, STEEL, (side * .130, .040, .050), (side * .130, .040, .376), .004)
    block(p, DARK, (-.168, .030, .372), (.168, .058, .398))
    block(p, DARK, (-.140, .030, .168), (.140, .054, .190))
    with p.part("Print head", pivot=(-.010, 0, .180), kind=SLIDE, axis="x", limit=.03):
        block(p, RED, (-.036, -.022, .152), (.016, .032, .206), cut=.005)
        lathe(p, BLACK, [(-.020, .017), (-.026, .016)], centre=(-.010, .182), axis="y", n=10)
        sweep(p, ORANGE, [(0, -.004, .459), (-.004, -.052, .410), (-.010, -.030, .270), (-.010, .004, .204)], .0022, n=4)
        lathe(p, GOLD, [(.116, .0025), (.128, .0080), (.153, .0080)], centre=(-.010, 0), n=8)
    rod(p, STEEL, (-.045, .044, .463), (.045, .044, .463), .007, n=8)
    for side in (1, -1):
        prism(p, DARK, [(.030, .394), (.058, .394), (.052, .473), (.036, .473)], side * .045 - .004, side * .045 + .004, plane="x")
        lathe(p, GREY, [(side * .032, .062), (side * .036, .062)], centre=(.044, .463), axis="x", n=16)
    lathe(p, ORANGE, [(-.033, .050), (.033, .050)], centre=(.044, .463), axis="x", n=16)
    sweep(p, BLACK, [(-.120, .146, .020), (-.120, .170, .006), (-.118, .215, .0035), (-.090, .240, .0035)], .0035, n=5)
    return p


@piece("Humidifier")
def humidifier():
    """A rounded humidifier with a cloud of mist over its nozzle."""
    p = Prop("GO_Humidifier_01")
    lathe(p, OAK, [(0, .060), (.014, .066), (.030, .068)], n=16)
    lathe(p, WHITE, [(.029, .069), (.060, .074), (.105, .070), (.150, .052), (.180, .030), (.190, .018), (.190, .011), (.180, .009)], n=16)
    lathe(p, LIT, [(.0270, .0690), (.0330, .0705)], n=16)
    lathe(p, GREY, [(-.066, .0075), (-.0735, .0070)], centre=(0, .052), axis="y", n=10)
    sweep(p, GREY, [(0, .062, .012), (0, .082, .0035), (.010, .120, .0030), (.040, .140, .0030)], .0030, n=5)
    for at, r in (((0, 0, .196), .011), ((.004, .001, .214), .016), ((-.003, -.002, .236), .020), ((.011, .002, .258), .022), ((.020, 0, .282), .016)):
        blob(p, MIST, at, (r, r, r * .9), n=8, rings=3)
    return p


# ===== Coffee, tea and water ======================================================================================================
@piece("EspressoMaker")
def espresso_maker():
    """An eight-sided stovetop espresso pot."""
    p = Prop("GH_EspressoMaker_01")
    turn = pi / 8
    lathe(p, STEEL, [(0, .046), (.004, .049), (.062, .040), (.070, .042)], n=8, phase=turn)
    lathe(p, DARK, [(.069, .0385), (.076, .0385)], n=8, phase=turn)
    lathe(p, STEEL, [(.075, .042), (.083, .037), (.150, .050), (.153, .050), (.153, .046), (.092, .034), (.088, .020)], n=8, phase=turn)
    lathe(p, STEEL, [(.086, .0080), (.138, .0060)], n=8)
    lathe(p, COFFEE, [(.088, .0325), (.104, .0355)], n=8, phase=turn)
    with p.part("Lid", pivot=(.048, 0, .153), kind="hinge", axis="y", limit=100):
        lathe(p, STEEL, [(.1525, .051), (.157, .050), (.170, .016), (.172, .008)], n=8, phase=turn)
        lathe(p, BLACK, [(.170, .006), (.176, .0075), (.190, .0105), (.194, .0070)], n=8)
    skin(p, STEEL, [[(-.040, -.014, .118), (-.040, .014, .118), (-.044, .014, .1525), (-.044, -.014, .1525)], [(-.064, -.004, .144), (-.064, .004, .144), (-.066, .004, .1525), (-.066, -.004, .1525)]])
    sweep(p, BLACK, [(.044, 0, .142), (.074, 0, .146), (.088, 0, .136), (.085, 0, .100), (.080, 0, .074)], [.0080, .0085, .0090, .0085, .0070], n=6)
    hol.ball(p, GOLD, (.020, -.0385, .046), .0055, n=6)
    return p


@piece("PourOver")
def pour_over():
    """Coffee dripping through a paper filter into a glass jug."""
    p = Prop("GH_PourOver_01")
    lathe(p, "clear_tint", [(0, .050), (.006, .058), (.050, .060), (.090, .040), (.106, .036), (.118, .042)], n=14)
    lathe(p, DARK, [(.097, .0395), (.099, .0415), (.110, .0415), (.112, .0395)], n=14)
    # a hair wider than the jug: coffee seen through the glass turns gray
    lathe(p, COFFEE, [(.0015, .0520), (.0065, .0590), (.0480, .0608), (.0495, .0595)], n=14)
    sweep(p, DARK, [(.038, 0, .104), (.072, 0, .106), (.090, 0, .084), (.084, 0, .044), (.057, 0, .034)], .0062, n=6)
    lathe(p, WHITE, [(.117, .060), (.122, .062), (.126, .060), (.129, .024), (.150, .034), (.196, .062), (.196, .058), (.150, .029), (.124, .012)], n=14)
    lathe(p, CREAM, [(.150, .028), (.206, .0610), (.206, .0590), (.176, .0420)], n=14)
    lathe(p, COFFEE, [(.166, .0355), (.184, .0465)], n=14)
    sweep(p, WHITE, [(.056, 0, .184), (.082, 0, .182), (.084, 0, .156), (.054, 0, .136), (.038, 0, .140)], .0055, n=6)
    sweep(p, COFFEE, [(0, 0, .124), (0, 0, .049)], .0018, n=5)
    return p


@piece("TeaSet")
def tea_set():
    """A teapot and two small cups on a wooden tray."""
    p = Prop("GH_TeaSet_01")
    block(p, OAK, (-.170, -.100, 0), (.170, .100, .008), cut=.004)
    for a, b in (((-.170, -.100), (.170, -.092)), ((-.170, .092), (.170, .100)), ((-.170, -.100), (-.162, .100)), ((.162, -.100), (.170, .100))):
        block(p, OAK, (*a, .004), (*b, .020))
    x = -.060
    lathe(p, TEAL, [(.0075, .034), (.012, .038), (.030, .056), (.056, .062), (.080, .052), (.092, .034), (.092, .031), (.078, .046), (.060, .050), (.058, .030)], centre=(x, .020), n=14)
    lathe(p, GREEN, [(.060, .0480), (.072, .0480)], centre=(x, .020), n=14)
    with p.part("Lid", pivot=(x, .020, .092), kind=SLIDE, axis="z", limit=.04):
        lathe(p, TEAL, [(.0905, .036), (.096, .034), (.104, .014), (.106, .006)], centre=(x, .020), n=14)
        hol.ball(p, GOLD, (x, .020, .111), .0085, n=8)
    sweep(p, TEAL, [(x - .052, .020, .046), (x - .078, .020, .060), (x - .090, .020, .086), (x - .100, .020, .094)], [.0150, .0100, .0070, .0055], n=8)
    sweep(p, OAK, [(x - .045, .020, .078), (x - .048, .020, .136), (x, .020, .174), (x + .048, .020, .136), (x + .045, .020, .078)], .0050, n=6)
    for cx, cy in ((.064, -.040), (.110, .038)):
        cup(p, TEAL, (cx, cy, .0078), .032, .044, drink=GREEN)
    return p


@piece("Carafe")
def carafe():
    """A carafe of water with slices of lemon, and a full glass."""
    p = Prop("GH_Carafe_01")
    lathe(p, GLASS, [(0, .046), (.005, .051), (.090, .050), (.140, .030), (.190, .022), (.216, .030)], n=14)
    lathe(p, WATER, [(.003, .044), (.008, .0485), (.089, .0475), (.120, .0360)], n=14)
    lathe(p, OAK, [(.200, .0225), (.214, .0285), (.226, .0290), (.230, .0260)], n=12)
    for z, turn, way in ((.050, 20, 1), (.090, 80, -1), (.024, 140, 1)):
        centre = Vector((way * .014, -.018, z))
        axis = Vector((cos(radians(turn)) * .5, -1, .3)).normalized()
        sweep(p, YELLOW, [centre - axis * .002, centre + axis * .002], .0190, n=10)
    lathe(p, GLASS, [(0, .028), (.004, .030), (.092, .035)], centre=(.100, -.020), n=12)
    lathe(p, WATER, [(.003, .027), (.064, .0315)], centre=(.100, -.020), n=12)
    return p


# ===== On the desk ================================================================================================================
@piece("TissueBox")
def tissue_box():
    """A box of tissues with a pattern of diamonds, one tissue pulled up."""
    p = Prop("GO_TissueBox_01")
    block(p, SKY, (-.060, -.060, 0), (.060, .060, .125), cut=.003)
    diamonds = [(c, [(x, z - .016), (x + .009, z), (x, z + .016), (x - .009, z)]) for x, z, c in (((-.036, .030, WHITE), (0, .030, NAVY), (.036, .030, WHITE), (-.018, .062, NAVY), (.018, .062, WHITE),
                                                                                                         (-.036, .094, WHITE), (0, .094, NAVY), (.036, .094, WHITE)))]
    for view in ((0, -1, 0), (1, 0, 0), (-1, 0, 0), (0, 1, 0)):
        paint(p, SKY, diamonds, view=view, where=lambda c, v=view: c.x * v[0] + c.y * v[1] > .0595)
    paint(p, SKY, [(NAVY, lib.oval(12, .040, .018))], view=UP, where=lambda c: c.z > .1245)
    rows = [[(-.030, -.006, .1245), (-.010, .004, .1245), (.012, -.006, .1245), (.030, .004, .1245)], [(-.032, .006, .150), (-.012, -.010, .152), (.012, .010, .156), (.034, -.006, .150)],
            [(-.044, .002, .172), (-.014, -.012, .190), (.010, .008, .182), (.046, -.004, .170)], [(-.030, .004, .192), (-.008, -.004, .214), (.014, .004, .200), (.030, 0, .186)]]
    hol.surface(p, [[Vector(q) for q in row] for row in rows], lambda _i, _j: WHITE)
    hol.surface(p, [[Vector(q) + Vector((0, .0012, 0)) for q in row] for row in rows], lambda _i, _j: WHITE, flip=True)
    return p


@piece("DeskShelf")
def desk_shelf():
    """A small two-storey shelf for a desk with books, a plant and a cup of pens."""
    p = Prop("GO_DeskShelf_01")
    for side in (1, -1):
        block(p, OAK, (side * .205 - .008, -.085, 0), (side * .205 + .008, .085, .300), cut=.002)
    for z in (.012, .150):
        block(p, OAK, (-.199, -.082, z), (.199, .082, z + .014))
    block(p, CREAM, (-.198, .076, .018), (.198, .083, .290))
    x = -.192
    for colour, wide, tall in ((RED, .026, .112), (NAVY, .034, .104), (PINK, .020, .116), (TEAL, .030, .098)):
        block(p, colour, (x, -.050, .0255), (x + wide, .060, .0255 + tall), cut=.002)
        paint(p, colour, [(GOLD, box(x + .005, .0255 + tall * f, x + wide - .005, .0285 + tall * f)) for f in (.70, .80)], where=lambda c: c.y < -.049)
        x += wide + .0005
    block(p, GREY, (.010, -.060, .0255), (.180, .060, .034))
    block(p, WHITE, (.016, -.056, .0335), (.174, .060, .050))
    block(p, YELLOW, (.022, -.050, .0495), (.160, .050, .064), cut=.002)
    lathe(p, WHITE, [(.1635, .028), (.215, .038), (.215, .034), (.206, .033)], centre=(-.120, 0), n=12)
    lathe(p, COFFEE, [(.196, .0300), (.208, .0335)], centre=(-.120, 0), n=12)
    for k in range(9):
        turn, rise = 2.4 * k, .050 + .012 * (k % 3)
        out = .020 + .0052 * k
        a = Vector((-.120 + .008 * cos(turn), .008 * sin(turn), .205))
        tip = a + Vector((out * cos(turn) * 1.1, out * sin(turn) * .9, rise))
        sweep(p, LEAF, [a, a.lerp(tip, .55) + Vector((0, 0, .016)), tip], [.0030, .0105, .0015], n=4)
    lathe(p, NAVY, [(.1635, .030), (.245, .032), (.245, .0285), (.172, .0270)], centre=(.120, 0), n=12)
    for k, c in enumerate((YELLOW, RED, BLACK, GREEN)):
        turn = 1.2 + 1.6 * k
        foot, top = Vector((.120 - .012 * cos(turn), -.012 * sin(turn), .172)), Vector((.120 + .022 * cos(turn), .022 * sin(turn), .300 + .008 * k))
        sweep(p, c, [foot, top], .0042, n=6)
        sweep(p, WHITE, [top - (top - foot).normalized() * .002, top + (top - foot).normalized() * .008], [.0044, .0030], n=6)
    return p


@piece("BookEnds")
def book_ends():
    """A row of books held by two arched book ends."""
    p = Prop("GO_BookEnds_01")
    books = ((BLUE, .030, .190, .130), (CREAM, .022, .205, .140), (RED, .038, .182, .128), (GREEN, .018, .172, .120), (YELLOW, .026, .200, .138), (NAVY, .034, .188, .130), (ORANGE, .020, .176, .122))
    x = -sum(b[1] + .001 for b in books) / 2
    left = x
    for colour, wide, tall, deep in books:
        block(p, WHITE, (x + .003, -.062, .004), (x + wide - .003, .062 - (.140 - deep), tall - .004))
        for a, b in ((0, .003), (wide - .003, wide)):
            block(p, colour, (x + a, -.066, 0), (x + b, deep - .070, tall))
        block(p, colour, (x, -.070, 0), (x + wide, -.0655, tall))
        label = GOLD if colour not in (YELLOW, CREAM) else COFFEE
        paint(p, colour, [(label, box(x + .005, tall * f, x + wide - .005, tall * f + h)) for f, h in ((.84, .004), (.52, .034), (.14, .004))], where=lambda c: c.y < -.0695)
        x += wide + .001
    for side, at in ((-1, left), (1, x - .001)):
        for colour, outer, inner in ((TEAL, .098, .076), (PINK, .0755, .054), (TEAL, .0535, .032)):
            turns = [pi / 2 * k / 7 for k in range(8)]
            ring = [(at + side * r * cos(t), r * sin(t) * 1.35) for r, ts in ((outer, turns), (inner, turns[::-1])) for t in ts]
            prism(p, colour, ring, -.050, .050, plane="y")
    return p


@piece("PlantMister")
def plant_mister():
    """A brass plant mister with a long spout and a plunger."""
    p = Prop("GH_PlantMister_01")
    lathe(p, GOLD, [(0, .042), (.006, .046), (.070, .046), (.100, .032), (.112, .017), (.126, .017)], n=14)
    lathe(p, DARK, [(.125, .019), (.138, .019), (.142, .013), (.150, .011)], n=10)
    rod(p, GOLD, (0, 0, .148), (0, 0, .182), .0042, n=6)
    lathe(p, DARK, [(.180, .008), (.186, .014), (.196, .015), (.200, .010)], n=10)
    sweep(p, GOLD, [(0, -.010, .144), (0, -.040, .152), (0, -.060, .154)], [.0070, .0055, .0055], n=6)
    sweep(p, DARK, [(0, -.058, .154), (0, -.068, .154)], [.0080, .0065], n=8)
    sweep(p, GOLD, [(0, .014, .118), (0, .050, .122), (0, .070, .100), (0, .068, .056), (0, .042, .040)], .0045, n=6)
    return p


@piece("KnittingBasket")
def knitting_basket():
    """A basket with balls of yarn and a scarf on the needles."""
    p = Prop("GD_KnittingBasket_01")
    lathe(p, TAN, [(0, .085), (.006, .092), (.090, .112), (.090, .104), (.014, .084)], n=16)
    for z, r in ((.022, .0955), (.048, .1015), (.074, .1075)):
        sweep(p, WALNUT, [(r * cos(2 * pi * k / 16), r * sin(2 * pi * k / 16), z) for k in range(16)], .0046, n=3, closed=True)
    sweep(p, TAN, [(.108 * cos(2 * pi * k / 16), .108 * sin(2 * pi * k / 16), .091) for k in range(16)], .0072, n=5, closed=True)
    for colour, mark, at, r in ((RED, PINK, (-.044, .034, .082), .046), (TEAL, SKY, (.046, .040, .078), .044), (YELLOW, ORANGE, (.038, -.046, .074), .042), (PINK, RED, (-.040, -.048, .070), .038)):
        blob(p, colour, at, (r, r, r * .94), n=8, rings=3)
        for tilt in (30, 110):
            a, b = Vector((cos(radians(tilt)), sin(radians(tilt)), .5)).normalized(), Vector((-sin(radians(tilt)), cos(radians(tilt)), .35))
            b = (b - a * b.dot(a)).normalized()
            sweep(p, mark, [Vector(at) + (a * cos(2 * pi * k / 10) + b * sin(2 * pi * k / 10)) * r * .93 for k in range(10)], .0042, n=3, closed=True)
    for a, b in (((-.100, -.010, .118), (.100, .030, .150)), ((.104, -.020, .120), (-.098, .026, .148))):
        sweep(p, OAK, [a, b], [.0036, .0036], n=6)
        hol.ball(p, WALNUT, b, .0075, n=6)
    rows = [(-.008, .142), (-.050, .146), (-.096, .120), (-.122, .094), (-.131, .060), (-.134, .024)]
    tones = (GREEN, WHITE, GREEN, WHITE, GREEN)
    for k, tone in enumerate(tones):
        (y0, z0), (y1, z1) = rows[k], rows[k + 1]
        skin(p, tone, [[(x, y, z) for x, y, z in ((-.046, y0, z0), (.046, y0, z0), (.046, y0 + .006, z0 - .006), (-.046, y0 + .006, z0 - .006))],
                       [(x, y, z) for x, y, z in ((-.046, y1, z1), (.046, y1, z1), (.046, y1 + .006, z1 - .006), (-.046, y1 + .006, z1 - .006))]])
    return p


@piece("Jigsaw")
def jigsaw():
    """A jigsaw of a mountain lake, half done, with the loose pieces beside it."""
    p = Prop("GD_Jigsaw_01")
    block(p, CREAM, (-.240, -.160, 0), (.240, .160, .005), cut=.002)
    size, left, low = .040, -.220, -.140
    gaps = {(5, 1), (5, 2), (5, 3), (6, 1), (6, 2), (6, 3), (6, 4), (7, 3), (4, 1), (4, 2), (3, 1), (5, 4)}
    joined = [(i, j) for i in range(8) for j in range(7) if (i, j) not in gaps]
    for i, j in joined:
        x, y = left + size * (i + .5), low + size * (j + .5)
        tone = (LEAF, LEAF, BLUE)[j] if j < 3 else SKY
        prism(p, tone, box(x - size / 2 + .0006, y - size / 2 + .0006, x + size / 2 - .0006, y + size / 2 - .0006), .0045, .0072)
        if (i + j) % 2 and (i + 1, j) in joined:
            prism(p, tone, lib.circle(6, .0068, x + size / 2 + .0035, y), .0046, .0076)
    peaks = [[(-.212, -.0195), (-.122, .096), (-.032, -.0195)], [(-.031, -.0195), (-.064, .022), (-.020, .066), (.066, -.0195)]]
    flat = seen(UP, lambda c: c.z > .007 and c.x < .11)
    paint(p, SKY, [*((GREY, peak) for peak in peaks), (YELLOW, lib.circle(10, .019, .056, .104))], **flat)
    paint(p, GREY, [(WHITE, [(-.1485, .062), (-.122, .096), (-.0955, .062), (-.108, .070), (-.120, .056), (-.134, .070)]), (WHITE, [(-.042, .044), (-.020, .066), (.002, .044), (-.020, .052)])], **flat)
    for k, (x, y, turn, tone) in enumerate(((.140, -.110, 20, SKY), (.196, -.080, 65, BLUE), (.150, -.046, 40, LEAF), (.204, -.014, 10, WHITE), (.146, .022, 75, SKY), (.196, .056, 30, GREY), (.150, .096, 50, BLUE),
                                            (.206, .126, 15, LEAF))):
        u, v = Vector((cos(radians(turn)), sin(radians(turn)))), Vector((-sin(radians(turn)), cos(radians(turn))))
        at = Vector((x, y))
        half = .0185
        corner = [(-half, -half), (half, -half), (half, -.006), (half + .010, -.006), (half + .010, .006), (half, .006), (half, half), (.006, half), (.006, half - .010), (-.006, half - .010), (-.006, half), (-half, half)]
        prism(p, tone, [tuple(at + u * a + v * b) for a, b in corner], .0045, .0072 + .0002 * (k % 2))
    return p


@piece("BentoBox")
def bento_box():
    """Lunch in a box with compartments: rice, salmon, egg, broccoli and tomatoes, chopsticks beside it."""
    p = Prop("FD_BentoBox_01")
    outer, inner = lib.chamfered(0, 0, .110, .075, .012), lib.chamfered(0, 0, .104, .069, .010)
    prism(p, "book_red", outer, 0, .006)
    lib.frame(p, "book_red", outer, inner, .004, .052)
    block(p, BLACK, (-.103, -.068, .005), (.103, .068, .014))
    block(p, BLACK, (-.004, -.068, .012), (.000, .068, .046))
    block(p, BLACK, (-.001, -.002, .012), (.103, .002, .046))
    block(p, WHITE, (-.101, -.066, .013), (-.005, .066, .036), cut=.008)
    for x, y in ((-.072, -.040), (-.034, -.036), (-.076, .000), (-.036, .006), (-.070, .042), (-.030, .044)):
        blob(p, WHITE, (x, y, .035), (.021, .021, .008), n=7, rings=2)
    hol.ball(p, RED, (-.053, .004, .044), .0095, n=8)
    for k in range(3):
        prism(p, ORANGE, [(-.060 + .017 * k, .014), (-.044 + .017 * k, .014), (-.036 + .017 * k, .046), (-.050 + .017 * k, .046)], .010, .060, bevel=.003, plane="x")
    for k in range(2):
        x = .073 + .020 * k
        lathe(p, WHITE, [(.013, .012), (.040, .012)], centre=(x - .002, -.030), n=10)
        lathe(p, YELLOW, [(.039, .0070), (.0425, .0060)], centre=(x - .002, -.030), n=8)
    for x, y in ((.022, .024), (.048, .030), (.028, .052), (.054, .054)):
        rod(p, GREEN, (x, y, .014), (x, y, .034), .005)
        blob(p, LEAF, (x, y, .040), (.014, .014, .010), n=7, rings=3)
    for x, y in ((.082, .020), (.090, .042), (.076, .056)):
        hol.ball(p, RED, (x, y, .026), .0125, n=8)
        hol.ball(p, GREEN, (x, y, .0375), .0040, n=5)
    for off in (0, .011):
        sweep(p, WALNUT, [(-.118, -.098 - off, .0045), (.110, -.094 - off, .0035)], [.0042, .0026], n=6)
    return p


@piece("FruitBowl")
def fruit_bowl():
    """A wooden bowl of apples, oranges, bananas and grapes."""
    p = Prop("FD_FruitBowl_01")
    lathe(p, WALNUT, [(0, .060), (.008, .062), (.030, .102), (.066, .132), (.066, .125), (.034, .095), (.014, .050)], n=16)
    for colour, at, r in ((RED, (-.064, -.036, .063), .038), (ORANGE, (.014, -.066, .062), .038), (GREEN, (.076, -.010, .064), .038), (ORANGE, (-.051, .056, .063), .039), (RED, (.034, .066, .062), .039),
                          (ORANGE, (.004, .002, .094), .039)):
        blob(p, colour, at, (r, r, r * .93), n=10, rings=4)
        x, y, z = at
        sweep(p, COFFEE if colour != ORANGE else LEAF, [(x, y, z + r * .55), (x + .003, y, z + r * (1.25 if colour != ORANGE else 1.02))], [.0026, .0022], n=5)
    for k, side in enumerate((-1, 0, 1)):
        path = [Vector((-.092 + .046 * i, .006 + .034 * side * (i / 4) ** .7, .112 + .034 * sin(pi * i / 4) - .003 * k)) for i in range(5)]
        sweep(p, YELLOW, path, [.0060, .0145, .0165, .0145, .0050], n=6)
    hol.ball(p, COFFEE, (-.094, .006, .110), .0095, n=6)
    for k in range(10):
        ring, turn = (k + 2) // 5, 2.4 * k
        hol.ball(p, "grape_purple", (.088 + .017 * ring * .8 * cos(turn), .038 + .017 * ring * .8 * sin(turn) * .9, .112 - .010 * ring), .0135, n=6)
    sweep(p, LEAF, [(.088, .038, .120), (.084, .034, .140)], .0028, n=5)
    return p


# ===== To carry ===================================================================================================================
@piece("YogaMat")
def yoga_mat():
    """A rolled yoga mat with its carrying strap. It stands on end."""
    p = Prop("GD_YogaMat_01")
    lathe(p, TEAL, [(0, .053), (.003, .055), (.607, .055), (.610, .053)], n=16)
    roll = [Vector(((.010 + .0092 * k / 11) * cos(2 * pi * k / 11), (.010 + .0092 * k / 11) * sin(2 * pi * k / 11))) for k in range(50)]
    marks = []
    for a, b in zip(roll, roll[1:]):
        half = Vector((a.y - b.y, b.x - a.x)).normalized() * .0011
        marks.append((NAVY, [tuple(a - half), tuple(b - half), tuple(b + half), tuple(a + half)]))
    paint(p, TEAL, marks, view=UP, where=lambda c: c.z > .6095)
    for z in (.150, .460):
        lathe(p, WALNUT, [(z, .0562), (z + .004, .0585), (z + .024, .0585), (z + .028, .0562)], n=16)
        block(p, GOLD, (-.012, -.0625, z + .003), (.012, -.0560, z + .025))
    hol.band(p, WALNUT, [(.0565, 0, .165), (.080, 0, .195), (.104, 0, .250), (.110, 0, .312), (.104, 0, .375), (.080, 0, .440), (.0565, 0, .472)], .024, .004)
    return p


@piece("FolderStack")
def folder_stack():
    """Folders and papers, held flat against the body."""
    p = Prop("GO_FolderStack_01")
    y = 0.0
    for k, (colour, shift) in enumerate(((TAN, 0), (BLUE, .006), ("linen", -.004), (RED, .003))):
        x = shift
        block(p, colour, (x - .118, y, 0), (x + .118, y + .0022, .300))
        block(p, WHITE, (x - .105, y + .002, .004), (x + .108, y + .0085, .296 + .004 * (k % 2)))
        tab = -.080 + .052 * k
        prism(p, colour, [(x - .118, 0), (x + .118, 0), (x + .118, .300), (tab + .030, .300), (tab + .024, .316), (tab - .024, .316), (tab - .030, .300), (x - .118, .300)], y + .0083, y + .0105, plane="y")
        y += .0104
    screen(p, TAN, (WHITE, box(-.060, .190, .060, .240)), [(GREY, box(-.048, z, w, z + .006)) for z, w in ((.220, .044), (.204, .010))], where=lambda c: c.y < .0002)
    return p


@piece("CoffeeCarrier")
def coffee_carrier():
    """Four paper cups of coffee in a cardboard tray."""
    p = Prop("FD_CoffeeCarrier_01")
    prism(p, TAN, chamfered(0, 0, .100, .100, .014), 0, .006)
    skin(p, TAN, [[(x, y, z) for x, y in lib.chamfered(0, 0, r, r, .022)] for z, r in ((.004, .088), (.050, .104), (.054, .104))])
    block(p, TAN, (-.016, -.016, .050), (.016, .016, .066), cut=.006)
    for k, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        x, y = sx * .053, sy * .053
        lathe(p, WHITE, [(.030, .0305), (.126, .0410)], centre=(x, y), n=12)
        lathe(p, GREEN if k % 2 else RED, [(.064, .0352), (.066, .0362), (.100, .0398), (.102, .0388)], centre=(x, y), n=12)
        lathe(p, BLACK, [(.125, .0425), (.131, .0430), (.134, .0390), (.142, .0365), (.142, .0320), (.139, .0310)], centre=(x, y), n=12)
        block(p, DARK, (x - .006, y - .030, .1385), (x + .006, y - .024, .1400))
    return p


@piece("GuitarCase")
def guitar_case():
    """A guitar case with clasps on the side of its handle and hinges on the other, standing on its wide end."""
    p = Prop("GD_GuitarCase_01")
    side = [(.110, 0), (.170, .030), (.200, .100), (.198, .180), (.160, .250), (.140, .300), (.150, .360), (.152, .410), (.130, .460), (.080, .500), (.056, .540), (.052, .800), (.070, .830), (.072, .960), (.050, .990)]
    outline = side + [(-x, z) for x, z in side[::-1]]
    prism(p, BLACK, outline, -.062, .060, bevel=.016, plane="y")
    for s in (1, -1):
        sweep(p, STEEL, [(s * x, -.006, max(z, .0045)) for x, z in side], .0042, n=5)
        for x, z in ((.197, .150), (.149, .385), (.053, .690)):
            block(p, GOLD if s > 0 else DARK, (s * x - .007, -.018, z - .014), (s * x + .007, .006, z + .014), cut=.002)
    sweep(p, WALNUT, [(.144, -.002, .262), (.184, -.002, .272), (.194, -.002, .310), (.186, -.002, .352), (.146, -.002, .360)], [.0070, .0085, .0100, .0085, .0070], n=6)
    for a, colour, size in (((-.060, .110), RED, .034), ((.064, .190), YELLOW, .030), ((.000, .360), SKY, .032)):
        prism(p, colour, lib.circle(12, size, *a), -.0640, -.0610, plane="y")
    paint(p, YELLOW, [(COFFEE, lib.circle(5, .012, .064, .190))], where=lambda c: c.y < -.0638)
    paint(p, RED, [(WHITE, box(-.082, .104, -.038, .116))], where=lambda c: c.y < -.0638)
    paint(p, SKY, [(WHITE, [(-.018, .346), (.018, .346), (0, .380)])], where=lambda c: c.y < -.0638)
    return p


@piece("GroceryBag")
def grocery_bag():
    """A paper bag of groceries: bread, greens, a carton and oranges."""
    p = Prop("GD_GroceryBag_01")

    def ring(w, d, z):
        return [(-w, -d, z), (w, -d, z), (w + .004, 0, z), (w, d, z), (-w, d, z), (-w - .004, 0, z)]
    skin(p, TAN, [ring(.140, .085, 0), ring(.144, .088, .280), ring(.140, .084, .280), ring(.136, .081, .230)])
    screen(p, TAN, (GREEN, lib.circle(12, .046, 0, .140)), [(WHITE, [(-.024, .116), (.008, .120), (.026, .166), (-.014, .150)])], where=lambda c: c.y < -.084)
    for x, y, lean, tall in ((-.086, .030, -.05, .440), (-.044, .044, -.02, .410)):
        sweep(p, "golden", [(x, y, .200), (x + lean * .4, y, .300), (x + lean, y, tall - .02), (x + lean * 1.1, y, tall)], [.026, .027, .025, .012], n=8)
        for k in range(3):
            z = .310 + .034 * k
            at = Vector((x + lean * (.4 + (z - .3) / .16 * .6), y - .0245, z))
            sweep(p, CREAM, [at + Vector((-.012, 0, -.007)), at + Vector((.012, 0, .007))], .0036, n=4)
    block(p, WHITE, (.060, -.010, .200), (.126, .056, .330), cut=.003)
    prism(p, WHITE, [(-.010, .329), (.056, .329), (.028, .362), (.018, .362)], .061, .125, plane="x")
    block(p, WHITE, (.061, .018, .360), (.125, .028, .378))
    paint(p, WHITE, [(BLUE, box(.060, .290, .126, .318))], where=lambda c: c.y < -.0095)
    for k in range(7):
        x = -.020 + .011 * k
        sweep(p, LEAF, [(x * .6, -.030, .220), (x * .9, -.034, .300), (x * 1.7 - .016, -.044 - .004 * (k % 2), .352 + .014 * (k % 3))], [.006, .016, .003], n=5)
    for x, y in ((.050, -.050), (.100, -.046)):
        blob(p, ORANGE, (x, y, .276), (.033, .033, .032), n=10, rings=4)
    return p


@piece("CatCarrier")
def cat_carrier():
    """A cat carrier with a grille door and a cat looking out."""
    p = Prop("GD_CatCarrier_01")
    rows = [(0, .125, .195), (.012, .135, .205), (.150, .145, .215)]
    skin(p, CREAM, [[(x, y, z) for x, y in lib.chamfered(0, 0, w, d, .030)] for z, w, d in rows])
    skin(p, TEAL, [[(x, y, z) for x, y in lib.chamfered(0, 0, w, d, .030)] for z, w, d in ((.150, .150, .220), (.166, .150, .220), (.255, .128, .196), (.276, .100, .168))])
    sweep(p, CREAM, [(0, -.090, .268), (0, -.082, .306), (0, -.050, .318), (0, .050, .318), (0, .082, .306), (0, .090, .268)], [.011, .011, .012, .012, .011, .011], n=6)
    for side in (1, -1):
        for y in (-.090, -.045, 0, .045, .090):
            out = .1445
            block(p, BLACK, (min(side * (out - .010), side * (out + .0004)), y - .013, .104), (max(side * (out - .010), side * (out + .0004)), y + .013, .128))
        block(p, GREY, (side * .150 - .006, -.030, .140), (side * .150 + .006, .030, .172), cut=.002)
    prism(p, BLACK, lib.chamfered(0, .134, .094, .098, .024), -.2235, -.190, plane="y")
    blob(p, ORANGE, (0, -.2230, .112), (.056, .012, .046), n=12, rings=3)
    for side in (1, -1):
        prism(p, ORANGE, [(side * .050, .132), (side * .014, .152), (side * .044, .186)], -.2320, -.2205, plane="y")
        prism(p, PINK, [(side * .044, .142), (side * .026, .152), (side * .041, .173)], -.2326, -.2318, plane="y")
        blob(p, GREEN, (side * .022, -.2335, .122), (.0095, .0025, .0095), n=8, rings=2)
        blob(p, BLACK, (side * .022, -.2355, .122), (.0032, .0016, .0080), n=6, rings=2)
        blob(p, WHITE, (side * .009, -.2340, .095), (.0125, .0035, .0095), n=8, rings=2)
    blob(p, PINK, (0, -.2375, .104), (.0055, .0020, .0040), n=6, rings=2)
    lib.frame(p, CREAM, chamfered(0, .134, .106, .110, .028), chamfered(0, .134, .094, .098, .024), -.240, -.200, plane="y")
    with p.part("Door", pivot=(-.098, -.243, .134), kind="hinge", axis="z", limit=-110):
        lib.frame(p, STEEL, lib.chamfered(0, .134, .100, .104, .026), lib.chamfered(0, .134, .092, .096, .024), -.246, -.240, plane="y")
        for k in range(-3, 4):
            x = .026 * k
            rod(p, STEEL, (x, -.243, .134 - (.098 if abs(k) < 3 else .084)), (x, -.243, .134 + (.098 if abs(k) < 3 else .084)), .0021, n=5)
        for z in (.072, .196):
            rod(p, STEEL, (-.095, -.2445, z), (.095, -.2445, z), .0021, n=5)
    for x in (-.098, .098):
        block(p, GREY, (x - .010, -.2445, .120), (x + .010, -.205, .150))
    return p


if __name__ == "__main__":
    import common
    common.palette_image()
    lib.run(PIECES, "Decor")
