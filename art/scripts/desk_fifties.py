"""What stood on an office desk, hung on its wall or was carried to it in the 1950s (docs/assets/briefs/fifties-things.md, with each one's parts and sizes): a
typewriter, a rotary card file, an adding machine, a pen and ink set, a blotter, an alarm clock, a tape recorder, a stovetop coffee pot, a press camera, a
handbag, a hatbox, a record in its sleeve, a milkshake and a sunburst wall clock.

Run through tools/build_site_assets.py, group "desk_fifties". The user sits at -Y and the front of each faces -Y.
"""

from math import cos, pi, radians, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import holiday_lib as hol
from decor_shapes import paint
from fresh_lib import Prop, block, chamfered, lathe, prism, rod, skin, sweep
from mathutils import Vector

GREEN, TEAL, RED, CREAM, WHITE, BLACK, RUBBER = "fabric_green", "trailer_teal", "cloth_red", "enamel_cream", "enamel_white", "black", "rubber"
STEEL, DARK, BRASS, PAPER, WALNUT, LEATHER, PINK = "metal_galv", "metal_dark", "gold", "paper", "wood_dark", "leather_brown", "fabric_pink"
NAVY, SILVER = "navy", "office_grey"
UP = (0, 0, 1)

PIECES, piece = lib.registry()


def side_profile(p, colour, outline, half):
    """A body whose side view is `outline` in (y, z), `half` wide each way."""
    prism(p, colour, outline, -half, half, bevel=.003, plane="x")


def ribbon(p, colour, path, half, thick):
    """A strip of paper `half` wide each way along a path of (y, z), `thick` through."""
    rings = []
    for k, (y, z) in enumerate(path):
        (y0, z0), (y1, z1) = path[max(k - 1, 0)], path[min(k + 1, len(path) - 1)]
        out = Vector((0, -(z1 - z0), y1 - y0)).normalized() * thick
        here = Vector((0, y, z))
        rings.append([here + Vector((-half, 0, 0)), here + Vector((half, 0, 0)), here + Vector((half, 0, 0)) + out, here + Vector((-half, 0, 0)) + out])
    skin(p, colour, rings)


def feet(p, half_x, half_y, height=.006):
    for x in (-half_x, half_x):
        for y in (-half_y, half_y):
            lathe(p, RUBBER, [(0, .008), (height + .001, .009)], centre=(x, y), n=6)


# ===== Machines ===================================================================================================================
@piece("Typewriter")
def typewriter():
    """A portable typewriter: three rows of round keys and a bar, the type basket, and a carriage that slides with its roller, knobs, lever and page."""
    p = Prop("GO_Typewriter_01")
    feet(p, .120, .115)
    side_profile(p, TEAL, [(-.150, .006), (.145, .006), (.145, .112), (.030, .116), (-.010, .080), (-.150, .040)], .145)
    slope = .040 / .140
    for row in range(3):
        y = -.040 - .027 * row
        for k in range(10 - (row == 2)):
            x = (k - 4.5) * .0255 + .006 * row
            base = .080 + slope * (y + .010)
            lathe(p, DARK, [(base - .003, .003), (base + .006, .003)], centre=(x, y), n=4)
            lathe(p, CREAM, [(base + .005, .0095), (base + .010, .0085)], centre=(x, y), n=6)
    bar = .080 + slope * (-.124 + .010)
    block(p, CREAM, (-.062, -.132, bar - .003), (.062, -.116, bar + .009))
    paint(p, TEAL, [(BLACK, [(-.058, .084), (.058, .084), (.046, .108), (.020, .114), (-.020, .114), (-.046, .108)])], view=(0, -.66, .75), where=lambda c: -.012 < c.y < .031 and c.z > .078)
    block(p, STEEL, (-.140, .046, .110), (.140, .098, .120))
    with p.part("Carriage", pivot=(0, .072, .120), kind="slide", axis="x", limit=.09):
        carriage(p)
    return p


def carriage(p):
    """The typewriter's moving top: a rail, the roller between two ends, the return lever on the typist's left and a page."""
    block(p, DARK, (-.150, .050, .119), (.150, .094, .131))
    lathe(p, RUBBER, [(-.142, .017), (.142, .017)], centre=(.072, .149), axis="x", n=12)
    for side in (1, -1):
        block(p, TEAL, (min(side * .140, side * .154), .046, .126), (max(side * .140, side * .154), .098, .164), cut=.004)
        lathe(p, BLACK, [(side * .153, .013), (side * .168, .014), (side * .172, .011)], centre=(.072, .149), axis="x", n=8)
    sweep(p, STEEL, [(-.147, .060, .160), (-.150, .030, .168), (-.168, -.006, .170), (-.180, -.020, .170)], [.004, .004, .005, .006], n=5)
    ribbon(p, PAPER, [(.055, .150), (.060, .166), (.075, .176), (.090, .205), (.104, .250), (.112, .300)][::-1], .088, .0012)
    lines = [(DARK, [(-.070, z), (.070 - short, z), (.070 - short, z + .004), (-.070, z + .004)]) for z, short in ((.270, 0), (.256, .020), (.242, .006), (.228, .060))]
    paint(p, PAPER, lines)
    rod(p, STEEL, (-.120, .052, .168), (.120, .052, .168), .0022, n=4)
    for x in (-.120, .120):
        rod(p, STEEL, (x, .052, .168), (x, .062, .130), .0022, n=4)


@piece("CardWheel")
def card_wheel():
    """A rotary file: cards standing out from a turning axle between two bent legs, a knob at each end."""
    p = Prop("GO_CardWheel_01")
    axle = .072
    for side in (1, -1):
        x = side * .062
        sweep(p, STEEL, [(x, -.055, .004), (x, -.030, .004), (x, 0, axle), (x, .030, .004), (x, .055, .004)], .0042, n=6)
    for y in (-.045, .045):
        rod(p, STEEL, (-.062, y, .0042), (.062, y, .0042), .0040, n=6)
    with p.part("Cards", pivot=(0, 0, axle), kind="spin", axis="x", limit=360):
        rod(p, STEEL, (-.068, 0, axle), (.068, 0, axle), .006, n=8)
        for side in (1, -1):
            lathe(p, BLACK, [(side * .0665, .015), (side * .086, .017), (side * .090, .014)], centre=(0, axle), axis="x", n=10)
        count = 26
        for k in range(count):
            turn = radians(90 + 13 + (360 - 26) * k / (count - 1))
            out, flat = Vector((0, cos(turn), sin(turn))), Vector((0, -sin(turn), cos(turn))) * .0006
            colour = {0: "food_orange", 6: "label_blue", 13: RED, 19: "tractor_green"}.get(k, "horn_cream" if k % 2 else PAPER)
            ends = ((.0045, .046), (.063, .050))
            skin(p, colour, [[Vector((-w, 0, axle)) + out * r + flat * s for w, s in ((half, -1), (-half, -1), (-half, 1), (half, 1))] for r, half in ends])
    return p


@piece("AddingMachine")
def adding_machine():
    """A hand-cranked adding machine: a sloped bed of keys, a strip of paper out of the back, a crank on the right."""
    p = Prop("GO_AddingMachine_01")
    feet(p, .075, .105)
    side_profile(p, GREEN, [(-.135, .006), (.135, .006), (.135, .112), (.100, .142), (.040, .142), (-.126, .052), (-.135, .040)], .095)
    slope, colours = .090 / .166, (CREAM, CREAM, "fabric_mustard", CREAM, CREAM)
    for row in range(5):
        y = .010 - .026 * row
        z = .142 + slope * (y - .040)
        for k in range(5):
            x = (k - 2) * .026 - .010
            lathe(p, RED if k == 4 and row in (0, 4) else colours[k], [(z - .006, .0085), (z + .009, .0078)], centre=(x, y), n=6)
    paint(p, GREEN, [(BLACK, chamfered(-.010, .0765, .060, .009, .003))], view=UP, where=lambda c: c.z > .135)
    paint(p, BLACK, [(WHITE, [(x - .0035, .0705), (x + .0035, .0705), (x + .0035, .0825), (x - .0035, .0825)]) for x in (-.050, -.034, -.018, -.002, .014, .030)], view=UP,
          where=lambda c: c.z > .135)
    lathe(p, PAPER, [(-.030, .020), (.030, .020)], centre=(.128, .150), axis="x", n=12)
    for side in (1, -1):
        skin(p, DARK, [[(side * x, y, z) for y, z in ((.108, .125), (.136, .108), (.136, .158), (.120, .158))] for x in (.030, .034)])
    ribbon(p, PAPER, [(.112, .160), (.106, .176), (.104, .205), (.112, .232)][::-1], .028, .0010)
    with p.part("Crank", pivot=(.095, .040, .085), kind="hinge", axis="x", limit=70):
        lathe(p, STEEL, [(.093, .013), (.104, .011)], centre=(.040, .085), axis="x", n=8)
        sweep(p, STEEL, [(.100, .040, .085), (.106, .026, .125), (.106, .008, .165)], .0048, n=6)
        lathe(p, BLACK, [(.100, .008), (.116, .0105), (.140, .0105), (.146, .007)], centre=(.008, .165), axis="x", n=8)
    return p


@piece("TapeRecorder")
def tape_recorder():
    """A portable tape recorder lying on its back: two reels that turn, the tape past the heads, five keys, a speaker, a handle and a lead."""
    p = Prop("GD_TapeRecorder_01")
    feet(p, .130, .105)
    block(p, TEAL, (-.155, -.130, .006), (.155, .130, .085), cut=.008)
    block(p, CREAM, (-.146, -.121, .080), (.146, .121, .094), cut=.006)
    paint(p, TEAL, [(BLACK, chamfered(0, .044, .100, .022, .008))], where=lambda c: c.y < -.12)
    paint(p, BLACK, [(SILVER, [(-.092, z), (.092, z), (.092, z + .004), (-.092, z + .004)]) for z in (.029, .038, .047, .056)], where=lambda c: c.y < -.12)
    for name, x, full in (("Reel_L", -.072, .052), ("Reel_R", .072, .032)):
        with p.part(name, pivot=(x, .036, .094), kind="spin", axis="z", limit=360):
            reel(p, (x, .036), full)
    block(p, DARK, (-.034, -.062, .093), (.034, -.034, .112), cut=.004)
    for side, full in ((-1, .052), (1, .032)):
        sweep(p, LEATHER, [(side * (.072 + full * .72), .036 - full * .69, .102), (side * .074, -.046, .102), (side * .033, -.049, .102)], .0018, n=4)
        lathe(p, STEEL, [(.093, .006), (.108, .006)], centre=(side * .074, -.050), n=8)
    for k in range(5):
        x = (k - 2) * .024
        block(p, RED if k == 4 else WHITE, (x - .010, -.112, .093), (x + .010, -.084, .102))
    sweep(p, LEATHER, [(-.060, -.131, .070), (-.058, -.146, .070), (.058, -.146, .070), (.060, -.131, .070)], .0055, n=6)
    sweep(p, BLACK, [(.110, .128, .020), (.112, .150, .010), (.090, .168, .004), (.050, .168, .004)], .0034, n=5)
    block(p, BLACK, (.020, .160, .000), (.052, .176, .016), cut=.003)
    return p


def reel(p, centre, full, flange=.060):
    """A reel of tape: the wound tape between two plates, three windows painted in the upper one."""
    x, y = centre
    lathe(p, STEEL, [(.0935, flange), (.0960, flange)], centre=centre, n=18)
    lathe(p, LEATHER, [(.0955, full), (.1075, full)], centre=centre, n=14)
    lathe(p, STEEL, [(.1070, flange), (.1095, flange)], centre=centre, n=18)
    lathe(p, CREAM, [(.1090, .013), (.1150, .011)], centre=centre, n=6)
    for k in range(3):
        spread = [(radians(120 * k + a), r) for a, r in ((-38, .020), (-44, .046), (-15, .052), (15, .052), (44, .046), (38, .020))]
        paint(p, STEEL, [(LEATHER, [(x + r * cos(a), y + r * sin(a)) for a, r in spread])], view=UP, where=lambda c: c.z > .1090)


# ===== On the desk ================================================================================================================
@piece("InkSet")
def ink_set():
    """A wooden tray with a bottle of ink, a fountain pen lying in its groove and the pen's cap beside it."""
    p = Prop("GO_InkSet_01")
    block(p, WALNUT, (-.110, -.050, 0), (.110, .050, .016), cut=.006)
    paint(p, WALNUT, [("dark_brown", chamfered(0, -.026, .094, .010, .008))], view=UP)
    lathe(p, "clear_glass", [(.033, .0268), (.040, .0268), (.050, .016), (.054, .016)], centre=(-.066, .018), n=8, phase=pi / 8)
    lathe(p, NAVY, [(.015, .024), (.017, .027), (.034, .027)], centre=(-.066, .018), n=8, phase=pi / 8)
    lathe(p, BLACK, [(.052, .018), (.066, .018), (.069, .015)], centre=(-.066, .018), n=10)
    lathe(p, BRASS, [(.060, .0184), (.063, .0184)], centre=(-.066, .018), n=10)
    z = .0235
    lathe(p, NAVY, [(-.058, .0066), (-.020, .0078), (.050, .0078), (.066, .0050)], centre=(-.026, z), axis="x", n=8)
    lathe(p, BRASS, [(-.020, .0082), (-.015, .0082)], centre=(-.026, z), axis="x", n=8)
    skin(p, BRASS, [[(x, -.026 - w, z), (x, -.026, z + h), (x, -.026 + w, z), (x, -.026, z - h)] for x, w, h in ((-.056, .0052, .0046), (-.070, .0048, .0030), (-.084, .0006, .0008))])
    lathe(p, NAVY, [(.010, .0095), (.055, .0095), (.064, .0060)], centre=(.016, .0250), axis="x", n=8)
    lathe(p, BRASS, [(.011, .0100), (.018, .0100)], centre=(.016, .0250), axis="x", n=8)
    block(p, BRASS, (.016, .0145, .0335), (.052, .0175, .0365))
    return p


@piece("Blotter")
def blotter():
    """A desk pad: green paper held by a leather strip down each side, and a letter on it."""
    p = Prop("GO_Blotter_01")
    block(p, LEATHER, (-.300, -.205, 0), (.300, .205, .005))
    block(p, GREEN, (-.292, -.197, .004), (.292, .197, .0066))
    for side in (1, -1):
        block(p, LEATHER, (min(side * .228, side * .303), -.208, .001), (max(side * .228, side * .303), .208, .0096), cut=.003)
        paint(p, LEATHER, [(BRASS, [(side * .234, -.196), (side * .2365, -.196), (side * .2365, .196), (side * .234, .196)])], view=UP, where=lambda c: c.z > .009)
    turned = radians(8)
    page = [(-.030 + u * cos(turned) - v * sin(turned), .012 + u * sin(turned) + v * cos(turned)) for u, v in ((-.095, -.130), (.095, -.130), (.095, .130), (-.095, .130))]
    prism(p, PAPER, page, .0060, .0076)
    lines = []
    for k in range(7):
        v, long = .070 - .022 * k, (.060, .072, .066, .074, .070, .030, .0)[k] or .020
        line = ((-.074, v), (long, v), (long, v + .0045), (-.074, v + .0045))
        lines.append((NAVY, [(-.030 + a * cos(turned) - b * sin(turned), .012 + a * sin(turned) + b * cos(turned)) for a, b in line]))
    paint(p, PAPER, lines, view=UP)
    return p


@piece("AlarmClock")
def alarm_clock():
    """A wind-up alarm clock: a round face at ten past ten, two bells with a hammer between them, four short legs, and keys at the back."""
    p = Prop("GD_AlarmClock_01")
    mid = .062
    lathe(p, RED, [(-.026, .046), (-.029, .049), (-.022, .050), (.022, .050), (.028, .044)], centre=(0, mid), axis="y", n=20)
    lathe(p, PAPER, [(-.020, .0445), (-.0268, .0445)], centre=(0, mid), axis="y", n=20)
    marks = []
    for k in range(12):
        a, half = pi * k / 6, .0020 if k % 3 else .0034
        way, side = (sin(a), cos(a)), (cos(a), -sin(a))
        marks.append((BLACK, [(way[0] * r + side[0] * w, mid + way[1] * r + side[1] * w) for r, w in ((.0330, -half), (.0410, -half), (.0410, half), (.0330, half))]))
    for hour, long, half in ((305, .021, .0026), (60, .031, .0019)):
        a = radians(hour)
        way, side = (sin(a), cos(a)), (cos(a), -sin(a))
        marks.append((BLACK, [(way[0] * r + side[0] * w, mid + way[1] * r + side[1] * w) for r, w in ((-.006, -half), (long, -half * .5), (long, half * .5), (-.006, half))]))
    paint(p, PAPER, marks, where=lambda c: c.y < -.026)
    lathe(p, BRASS, [(-.0262, .0040), (-.0295, .0030)], centre=(0, mid), axis="y", n=8)
    for side in (1, -1):
        lean = Vector((side * .42, 0, 1)).normalized()
        foot = Vector((side * .0200, 0, mid + .0440))
        cross = Vector((lean.z, 0, -lean.x))
        rings = [[foot + lean * h + (cross * cos(2 * pi * k / 10) + Vector((0, 1, 0)) * sin(2 * pi * k / 10)) * r for k in range(10)]
                 for h, r in ((.010, .0200), (.014, .0205), (.022, .0160), (.027, .0060))]
        rod(p, STEEL, foot, foot + lean * .013, .0030)
        skin(p, BRASS, rings)
        for y in (-.018, .018):
            rod(p, STEEL, (side * .025, y, mid - .039), (side * .034, y * 1.3, .0035), .0034, n=6)
            hol.ball(p, STEEL, (side * .034, y * 1.3, .0045), .0050)
    rod(p, STEEL, (0, 0, mid + .049), (0, 0, mid + .070), .0018, n=5)
    lathe(p, STEEL, [(-.006, .0045), (.006, .0045)], centre=(0, mid + .070), axis="x", n=7)
    sweep(p, STEEL, [(-.0330, 0, mid + .068), (-.027, 0, mid + .086), (0, 0, mid + .094), (.027, 0, mid + .086), (.0330, 0, mid + .068)], .0026, n=6)
    for x in (-.016, .016):
        rod(p, STEEL, (x, .026, mid), (x, .037, mid), .0024)
        block(p, BRASS, (x - .008, .036, mid - .0035), (x + .008, .0385, mid + .0035))
    return p


@piece("CoffeePot")
def coffee_pot():
    """A stovetop percolator: a polished pot with a spout, a glass knob on the lid and a black handle."""
    p = Prop("GH_CoffeePot_01")
    wall = ((0, .060), (.004, .063), (.020, .0621), (.031, .0615), (.060, .060), (.130, .050), (.150, .049), (.152, .052), (.158, .052))
    rings = [[Vector((r * cos(2 * pi * k / 14), r * sin(2 * pi * k / 14), z)) for k in range(14)] for z, r in wall]
    hol.surface(p, rings, lambda i, _j: RED if i == 2 else STEEL)                                         # the stripe is enamel in the wall
    hol.fan(p, STEEL, rings[0], Vector((0, 0, 0)), flip=True)
    hol.fan(p, STEEL, rings[-1], Vector((0, 0, .158)))
    lathe(p, STEEL, [(.157, .050), (.168, .040), (.174, .018), (.178, .014)], n=14)
    lathe(p, "clear_glass", [(.176, .012), (.182, .016), (.194, .015), (.200, .008)], n=8)
    lathe(p, LEATHER, [(.177, .008), (.190, .008)], n=6)
    spout = [((-.050, .078), .016), ((-.074, .100), .013), ((-.088, .132), .010), ((-.100, .146), .008)]
    skin(p, STEEL, [[(x + r * cos(2 * pi * k / 8) * .75, r * sin(2 * pi * k / 8), z + r * cos(2 * pi * k / 8) * .65) for k in range(8)] for (x, z), r in spout])
    sweep(p, BLACK, [(.046, 0, .138), (.078, 0, .144), (.098, 0, .128), (.100, 0, .090), (.090, 0, .058), (.056, 0, .046)], [.007, .009, .010, .010, .009, .007], n=6)
    return p


# ===== To carry ===================================================================================================================
@piece("PressCamera")
def press_camera():
    """A news photographer's camera: a leather box, its front let down with bellows and lens, a wire sight, and a flash in a round dish on its left."""
    p = Prop("GD_PressCamera_01")
    block(p, BLACK, (-.066, -.010, 0), (.066, .046, .136), cut=.004)
    block(p, STEEL, (-.068, .018, .004), (.068, .026, .138))
    block(p, BLACK, (-.050, -.086, .004), (.050, -.008, .012))
    block(p, STEEL, (-.040, -.084, .0115), (.040, -.010, .0140))
    rings = []
    for k in range(9):
        share = k / 8
        half = (.050 - .018 * share) * (1 if k % 2 == 0 else .88)
        rings.append([(x, -.008 - .052 * share, .070 + z) for x, z in chamfered(0, 0, half, half, .008)])
    skin(p, "fabric_red", rings)
    block(p, STEEL, (-.036, -.068, .013), (.036, -.059, .106))
    lathe(p, BLACK, [(-.066, .024), (-.078, .024), (-.080, .019), (-.076, .016)], centre=(0, .070), axis="y", n=12)
    lathe(p, "glass", [(-.070, .0175), (-.0765, .0175)], centre=(0, .070), axis="y", n=12)
    sweep(p, STEEL, [(-.034, -.012, .134), (-.034, -.012, .172), (.034, -.012, .172), (.034, -.012, .134)], .0016, n=4)
    sweep(p, LEATHER, [(-.030, .018, .136), (-.026, .018, .150), (.026, .018, .150), (.030, .018, .136)], .0042, n=5)
    lathe(p, STEEL, [(.006, .0135), (.008, .0150), (.150, .0150), (.154, .0120)], centre=(-.085, .016), n=10)
    for z in (.036, .104):
        block(p, STEEL, (-.086, .008, z), (-.062, .024, z + .010))
    z = .216                                              # the dish clears the box and the wire sight
    rod(p, STEEL, (-.085, .016, .150), (-.085, .010, z), .008, n=6)
    lathe(p, STEEL, [(.012, .012), (.006, .034), (-.010, .060), (-.020, .068), (-.020, .064), (-.008, .054), (.004, .018)], centre=(-.085, z), axis="y", n=16)
    lathe(p, "glow_white", [(.006, .007), (-.006, .015), (-.018, .014), (-.026, .006)], centre=(-.085, z), axis="y", n=8)
    return p


@piece("Handbag")
def handbag():
    """A stiff lady's handbag: a brass frame that snaps shut with two balls, and one short handle."""
    p = Prop("GD_Handbag_01")
    levels = ((0, .118, .048), (.006, .126, .056), (.070, .124, .052), (.140, .104, .030), (.160, .096, .018))
    skin(p, RED, [[(x, y, z) for x, y in chamfered(0, 0, w, d, d * .5)] for z, w, d in levels])
    for y in (-.008, .008):
        sweep(p, BRASS, [(-.100, y, .140), (-.097, y, .166), (.097, y, .166), (.100, y, .140)], .0068, n=6)
    for side in (1, -1):
        hol.ball(p, BRASS, (side * .0065, side * .004, .180), .0095, n=7)
        rod(p, BRASS, (side * .0065, side * .004, .166), (side * .0065, side * .004, .176), .0034)
        lathe(p, BRASS, [(-.006, .009), (.006, .009)], centre=(side * .070, .170), axis="y", n=8)
    sweep(p, RED, [(-.070, 0, .172), (-.068, 0, .220), (-.048, 0, .256), (0, 0, .268), (.048, 0, .256), (.068, 0, .220), (.070, 0, .172)], [.005, .006, .007, .007, .007, .006, .005], n=6)
    return p


@piece("HatBox")
def hat_box():
    """A round striped hatbox with a lid and a cord to carry it by."""
    p = Prop("GD_HatBox_01")
    n, r, tall = 24, .150, .165
    rings = [[(r * cos(2 * pi * k / n), r * sin(2 * pi * k / n), z) for k in range(n)] for z in (0, tall)]
    hol.surface(p, [[Vector(q) for q in ring] for ring in rings], lambda _i, j: PINK if (j + 1) // 2 % 2 else WHITE)
    hol.fan(p, WHITE, [Vector(q) for q in rings[0]], Vector((0, 0, 0)), flip=True)
    lathe(p, BLACK, [(tall - .022, r - .002), (tall - .021, r + .005), (tall + .012, r + .005), (tall + .014, r + .002)], n=n)
    lathe(p, PINK, [(tall + .0135, r - .006), (tall + .0150, r - .008)], n=n)
    for side in (1, -1):
        lathe(p, BRASS, [(side * (r - .002), .008), (side * (r + .008), .007)], centre=(0, tall - .034), axis="x", n=8)
    cord = [(side * x, 0, z) for side, x, z in ((-1, r + .007, tall - .034), (-1, r + .012, tall + .030), (-1, .090, tall + .115), (-1, .040, tall + .150),
                                                (1, .040, tall + .150), (1, .090, tall + .115), (1, r + .012, tall + .030), (1, r + .007, tall - .034))]
    sweep(p, BLACK, cord, .0042, n=6)
    return p


@piece("Record")
def record():
    """A long-playing record half out of its printed sleeve, lying flat."""
    p = Prop("GD_Record_01")
    half = .157
    block(p, TEAL, (-half, -half, 0), (half, half, .0050))
    lathe(p, BLACK, [(.0014, .1500), (.0036, .1500)], centre=(.075, 0), n=32)
    under = TEAL
    for colour, size, n in (("fabric_mustard", .070, 20), (RED, .046, 16), (CREAM, .020, 12)):
        paint(p, under, [(colour, lib.circle(n, size, -.030, .020))], view=UP)
        under = colour
    paint(p, TEAL, [(CREAM, [(-.130, y), (-.130 + long, y), (-.130 + long, y + .012), (-.130, y + .012)]) for y, long in ((-.100, .190), (-.122, .120))], view=UP)
    paint(p, TEAL, [(NAVY, [(x, -.070), (x + .010, -.070), (x + .010, top), (x, top)]) for x, top in ((.066, .060), (.084, .110), (.102, .030), (.120, .080))], view=UP)
    return p


@piece("Milkshake")
def milkshake():
    """A tall soda-fountain glass of strawberry milkshake with cream, a cherry and a striped straw."""
    p = Prop("FD_Milkshake_01")
    lathe(p, "clear_glass", [(0, .034), (.006, .034), (.014, .012), (.024, .014), (.040, .026), (.160, .041), (.162, .038), (.042, .0235), (.030, .004)], n=12)
    lathe(p, PINK, [(.032, .008), (.042, .0228), (.148, .0360), (.150, .0340)], n=12)
    lathe(p, WHITE, [(.148, .0345), (.158, .0370), (.166, .0300), (.172, .0315), (.180, .0210), (.185, .0220), (.195, .0060)], n=10)
    hol.ball(p, "berry_red", (0, 0, .201), .0105, n=7)
    sweep(p, "tractor_green", [(0, 0, .209), (.004, 0, .222), (.012, 0, .231)], .0012, n=4)
    low, high = Vector((.010, .006, .150)), Vector((.034, .020, .252))
    for k in range(8):
        sweep(p, RED if k % 2 else WHITE, [low.lerp(high, k / 8), low.lerp(high, (k + 1) / 8)], .0042, n=6)
    return p


# ===== On the wall ================================================================================================================
@piece("SunburstClock")
def sunburst_clock():
    """A wall clock with a round face in the middle of long wooden rays and brass balls. Its origin is the middle of its back."""
    p = Prop("GD_SunburstClock_01")
    for k in range(24):
        a = 2 * pi * k / 24
        way, side = Vector((sin(a), 0, cos(a))), Vector((cos(a), 0, -sin(a)))
        y = Vector((0, -.012, 0))
        if k % 2 == 0:
            rings = [[y + way * r - side * w, y + way * r + Vector((0, -t, 0)), y + way * r + side * w, y + way * r + Vector((0, t, 0))]
                     for r, w, t in ((.070, .004, .0035), (.200, .013, .0040), (.265, .001, .0010))]
            skin(p, WALNUT, rings)
        else:
            rod(p, BRASS, y + way * .070, y + way * .196, .0022, n=5)
            hol.ball(p, BRASS, y + way * .202, .0110, n=7)
    lathe(p, BRASS, [(0, .078), (-.018, .086), (-.026, .086), (-.028, .080)], axis="y", n=24)
    lathe(p, CREAM, [(-.022, .0785), (-.0290, .0785)], axis="y", n=24)
    marks = []
    for k in range(12):
        a = pi * k / 6
        half = .0042 if k % 3 == 0 else .0022
        marks.append((WALNUT, [(sin(a) * r + cos(a) * w, cos(a) * r - sin(a) * w) for r, w in ((.056, -half), (.070, -half), (.070, half), (.056, half))]))
    for turn, long, half in ((305, .036, .0040), (60, .056, .0030)):
        a = radians(turn)
        marks.append((BLACK, [(sin(a) * r + cos(a) * w, cos(a) * r - sin(a) * w) for r, w in ((-.012, -half), (long, -half * .3), (long, half * .3), (-.012, half))]))
    paint(p, CREAM, marks)
    lathe(p, BRASS, [(-.0285, .006), (-.0330, .005)], axis="y", n=8)
    return p


if __name__ == "__main__":
    import common
    common.palette_image()
    lib.run(PIECES, "Decor")
