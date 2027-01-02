"""What people do for fun at a desk (docs/assets/briefs/desk-hobbies.md, with each one's parts and sizes): a sewing machine, a sewing box, embroidery, a record
player, a model railway, stamps, a synthesizer, a half-built model plane, a slide projector, watercolors, a soldering bench; and to carry a kite, a fishing rod, a
bodyboard and an accordion.

Run through tools/build_site_assets.py, group "desk_hobbies". The user sits at -Y and the front of each faces -Y.
"""

from math import cos, pi, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import holiday_lib as hol
from decor_shapes import blob, paint
from desk_kit import disc, move, placed, turn
from fresh_lib import Prop, block, chamfered, frame, lathe, prism, rod, skin, sweep
from mathutils import Vector

BLACK, DARK, STEEL, BRASS, WHITE, CREAM, PAPER = "black", "metal_dark", "metal_galv", "gold", "paint_white", "cream", "paper"
WALNUT, OAK, LINEN, TEAL, NAVY, GREY, SLATE = "wood_dark", "wood_light", "linen", "trailer_teal", "navy", "grey_suit", "alien_dark"
RED, ORANGE, YELLOW, GREEN, APPLE, BLUE, SKY, PINK, GRAPE = "berry_red", "food_orange", "paint_yellow", "pine", "apple_green", "label_blue", "tile_blue", "pink", "grape_purple"
PLASTIC, CLEAR, BOARD_GREEN = "siding_grey", "clear_tint", "plant_green"
UP, FRONT = (0, 0, 1), (0, -1, 0)

PIECES, piece = lib.registry()


def box(u0, v0, u1, v1):
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def above(z):
    """Paint seen from above, on what lies higher than z."""
    return {"view": UP, "where": lambda c: c.z > z}


def spool(p, colour, at, tall=.030, radius=.011):
    """A wooden reel with thread on it, standing."""
    x, y, z = at
    for foot in (z, z + tall - .004):
        lathe(p, OAK, [(foot, radius), (foot + .004, radius)], centre=(x, y), n=10)
    lathe(p, colour, [(z + .0035, radius * .84), (z + tall - .0035, radius * .84)], centre=(x, y), n=10)


# ===== Needle and thread ===========================================================================================================
@piece("SewingMachine")
def sewing_machine():
    """An old black sewing machine with gold lines: a wooden foot, a post with a hand wheel, an arm, a head with its needle on a piece of cloth."""
    p = Prop("GD_SewingMachine_01")
    block(p, WALNUT, (-.200, -.090, 0), (.200, .090, .034), cut=.010)
    block(p, BLACK, (-.188, -.078, .032), (.188, .078, .046), cut=.006)
    block(p, STEEL, (-.168, -.030, .0455), (-.092, .030, .0480), cut=.002)                                     # the needle plate
    skin(p, BLACK, [[Vector((cx + x * k, y * d, z)) for x, y in chamfered(0, 0, 1, 1, .35)] for z, cx, k, d in ((.044, .120, .052, .046), (.062, .118, .040, .036), (.130, .114, .030, .028), (.190, .112, .034, .030), (.262, .112, .034, .030), (.272, .112, .026, .022))])
    skin(p, BLACK, [[Vector((x, y * d, cz + z * h)) for y, z in chamfered(0, 0, 1, 1, .35)] for x, cz, h, d in ((.130, .230, .030, .026), (.060, .236, .025, .023), (-.060, .240, .023, .022), (-.108, .238, .027, .024))])
    block(p, BLACK, (-.152, -.026, .150), (-.104, .026, .270), cut=.008)
    block(p, STEEL, (-.156, -.020, .158), (-.150, .020, .262), cut=.003)
    gold = [(BRASS, box(x0, .222, x1, .225)) for x0, x1 in ((-.090, .060),)] + [(BRASS, box(-.090, .250, .060, .253))]
    gold += [(BRASS, [(x, .229), (x + .008, .2375), (x, .246), (x - .008, .2375)]) for x in (-.070, -.045, -.020, .005, .030)]
    low = [(BRASS, box(-.060, z, .070, z + .003)) for z in (.0365, .0415)]
    for way in (-1, 1):                                  # both sides alike
        paint(p, BLACK, gold, view=(0, way, 0), where=lambda c, way=way: c.y * way > .01 and c.z > .20 and -.10 < c.x < .08)
        paint(p, BLACK, low, view=(0, way, 0), where=lambda c, way=way: c.y * way > .07 and c.z < .05)
    lathe(p, STEEL, [(.150, .0050), (.100, .0050)], centre=(-.130, 0), n=8)                                       # presser bar, foot, needle
    block(p, STEEL, (-.138, -.016, .0510), (-.122, .010, .0550))
    sweep(p, STEEL, [(-.130, 0, .102), (-.130, .002, .055)], [.0050, .0035], n=6)
    sweep(p, STEEL, [(-.130, -.010, .160), (-.130, -.010, .050)], [.0026, .0010], n=5)
    lathe(p, BLACK, [(.142, .012), (.160, .012)], centre=(0, .232), axis="x", n=10)                                 # the hand wheel
    lathe(p, STEEL, [(.156, .046), (.168, .046), (.168, .034), (.156, .034)], centre=(0, .232), axis="x", n=18, wrap=True)
    for k in range(3):
        a = 2 * pi * k / 3 + .5
        rod(p, STEEL, (.161, .008 * cos(a), .232 + .008 * sin(a)), (.161, .038 * cos(a), .232 + .038 * sin(a)), .0042, n=4)
    lathe(p, STEEL, [(.158, .010), (.172, .010)], centre=(0, .232), axis="x", n=10)
    spool(p, RED, (.050, .004, .259), tall=.034, radius=.0125)
    sweep(p, RED, [(.041, -.004, .284), (-.030, -.012, .270), (-.112, -.022, .2715), (-.1300, -.0280, .262), (-.1305, -.0275, .165), (-.130, -.0108, .120)], .0009, n=3)
    lathe(p, STEEL, [(-.0330, .0070), (-.0255, .0070)], centre=(-.128, .205), axis="y", n=8)
    block(p, SKY, (-.172, -.046, .0478), (-.060, .070, .0505))
    paint(p, SKY, [(WHITE, box(-.1315, y, -.1285, y + .006)) for y in (.004, .014, .024, .034, .044, .054)], **above(.0485))
    return p


@piece("SewingBox")
def sewing_box():
    """An open wooden box of thread: six reels, a tomato for a pincushion, a rolled tape measure, and buttons in the front tray."""
    p = Prop("GD_SewingBox_01")
    wide, deep = .125, .085
    block(p, OAK, (-wide, -deep, 0), (wide, deep, .006))
    frame(p, OAK, box(-wide, -deep, wide, deep), box(-wide + .006, -deep + .006, wide - .006, deep - .006), .005, .060)
    block(p, OAK, (-wide + .004, -.032, .005), (wide - .004, -.027, .050))
    block(p, OAK, (.030, -.029, .005), (.035, deep - .004, .050))
    block(p, LINEN, (-wide + .005, -deep + .005, .0055), (wide - .005, deep - .005, .0080))
    for k, colour in enumerate((RED, YELLOW, TEAL, GRAPE, APPLE, NAVY)):
        spool(p, colour, (-.100 + .052 * (k % 3), -.002 + .052 * (k // 3), .0075), tall=.052, radius=.0200)
    lathe(p, RED, [(.0075, .016), (.014, .030), (.030, .037), (.048, .034), (.060, .020), (.057, .006)], centre=(.077, .028), n=12)
    for k in range(5):
        a = 2 * pi * k / 5
        hol.facet(p, GREEN, [(.077 + .003 * cos(a - 1.2), .028 + .003 * sin(a - 1.2), .0602), (.077 + .010 * cos(a - .35), .028 + .010 * sin(a - .35), .0618), (.077 + .024 * cos(a), .028 + .024 * sin(a), .0592), (.077 + .010 * cos(a + .35), .028 + .010 * sin(a + .35), .0618)])
    lathe(p, GREEN, [(.056, .005), (.066, .003)], centre=(.077, .028), n=6)
    for x, y, lean, colour in ((.062, .012, -.006, YELLOW), (.092, .018, .007, WHITE), (.080, .004, .002, SKY), (.096, .040, .008, PINK)):
        rod(p, STEEL, (x, y, .046), (x + lean, y - .006, .077), .0007, n=3)
        hol.ball(p, colour, (x + lean, y - .006, .0780), .0030, n=5)
    block(p, OAK, (-wide + .005, -deep + .005, .030), (wide - .005, -.031, .034))                               # the floor of the front tray
    lathe(p, YELLOW, [(.0335, .0200), (.0500, .0200)], centre=(-.088, -.0555), n=14)                                # tape measure
    paint(p, YELLOW, [(BLACK, disc(.0165, 12, -.088, -.0555))], **above(.0495))
    paint(p, BLACK, [(YELLOW, disc(.0150, 12, -.088, -.0555))], **above(.0495))
    buttons = ((-.046, -.052, RED, .0078), (-.028, -.064, WHITE, .0066), (-.010, -.050, BLUE, .0080), (.012, -.062, APPLE, .0070), (.030, -.049, YELLOW, .0074), (.050, -.061, GRAPE, .0080), (.072, -.050, WHITE, .0072), (.092, -.062, ORANGE, .0078))
    for x, y, colour, r in buttons:
        lathe(p, colour, [(.0335, r), (.0365, r * .9)], centre=(x, y), n=9)
        paint(p, colour, [(BLACK, box(x - .0026, y - .0009, x + .0026, y + .0009))], view=UP, where=lambda c, x=x, y=y: (c.x - x) ** 2 + (c.y - y) ** 2 < 1e-4)
    return p


@piece("Embroidery")
def embroidery():
    """Embroidery on a stand: a wooden hoop that leans back, cloth with a flower half sewn, a needle on its thread."""
    p = Prop("GD_Embroidery_01")
    block(p, OAK, (-.075, -.022, 0), (.075, .060, .014), cut=.005)
    lathe(p, OAK, [(.012, .012), (.020, .008), (.060, .0075), (.070, .011), (.080, .009)], centre=(0, .030), n=8)
    with placed(p, move(0, .024, .078), turn(-14, "X")):
        zc, r = .100, .100
        outer, inner = [(u, zc + v) for u, v in disc(r, 22)], [(u, zc + v) for u, v in disc(r - .008, 22)]
        frame(p, OAK, outer, inner, -.006, .006, plane="y")
        prism(p, LINEN, [(u, zc + v) for u, v in disc(r - .0070, 22)], -.0035, -.0005, plane="y")
        block(p, BRASS, (-.005, -.005, zc + r - .002), (.005, .005, zc + r + .010))
        lathe(p, BRASS, [(-.014, .0024), (.014, .0024)], centre=(0, zc + r + .005), axis="x", n=6)
        petals = [(PINK if k % 2 else RED, [(.006 * cos(a) + u * cos(a) - v * sin(a), zc + .018 + .006 * sin(a) + u * sin(a) + v * cos(a)) for u, v in ((0, -.004), (.016, -.012), (.031, -.008), (.036, 0), (.031, .008), (.016, .012), (0, .004))]) for k, a in enumerate(2 * pi * j / 6 + .3 for j in range(6))]
        stem = [(GREEN, [(-.003, zc - .078), (.001, zc - .078), (.003, zc - .010), (-.001, zc - .010)])]
        leaves = [(APPLE, [(0, zc - .050), (.014, zc - .046), (.034, zc - .028), (.020, zc - .030)]), (APPLE, [(0, zc - .062), (-.020, zc - .050), (-.036, zc - .036), (-.014, zc - .046)])]
        paint(p, LINEN, stem + leaves + petals + [(YELLOW, disc(.0105, 10, 0, zc + .018))], view=FRONT, level=1)
    tail = Vector((.030, .0385, .140))
    sweep(p, RED, [tail, (.034, .016, .126), (.044, -.014, .070), (.048, -.020, .024), (.052, -.016, .0150)], .0009, n=3)
    rod(p, STEEL, (.052, -.018, .0146), (.030, -.006, .0146), .0011, n=4)
    return p


# ===== Sound and pictures ==========================================================================================================
@piece("RecordPlayer")
def record_player():
    """A record player: a walnut box with a spinning plate, a record, a tonearm on its rest, two knobs, and a clear lid standing open behind."""
    p = Prop("GD_RecordPlayer_01")
    for x in (-.170, .170):
        for y in (-.130, .130):
            lathe(p, BLACK, [(0, .018), (.014, .020)], centre=(x, y), n=10)
    block(p, WALNUT, (-.215, -.170, .012), (.215, .170, .070), cut=.008)
    block(p, GREY, (-.205, -.160, .0690), (.205, .160, .0740), cut=.004)
    hub = (-.045, .005)
    lathe(p, STEEL, [(.073, .140), (.076, .147), (.084, .147), (.086, .143)], centre=hub, n=28)
    lathe(p, BLACK, [(.0855, .1430), (.0885, .1420), (.0890, .050)], centre=hub, n=28)
    lathe(p, RED, [(.0885, .0460), (.0896, .0455)], centre=hub, n=16)
    lathe(p, STEEL, [(.089, .0036), (.098, .0026)], centre=hub, n=8)
    pivot = (.158, .095)
    lathe(p, STEEL, [(.073, .030), (.080, .030), (.082, .016), (.102, .014), (.106, .010)], centre=pivot, n=14)
    sweep(p, STEEL, [(pivot[0] + .006, pivot[1] + .040, .104), (*pivot, .104), (.160, .000, .1040), (.150, -.068, .1040), (.136, -.092, .100)], [.0042, .0042, .0036, .0034, .0030], n=6)
    lathe(p, DARK, [(pivot[1] + .030, .013), (pivot[1] + .056, .013)], centre=(pivot[0] + .007, .104), axis="y", n=10)
    block(p, BLACK, (.122, -.116, .0950), (.140, -.086, .1040), cut=.003)
    lathe(p, DARK, [(.073, .006), (.101, .005)], centre=(.1535, -.050), n=8)                                    # the rest of the arm
    for x in (.110, .165):
        lathe(p, BRASS, [(.073, .013), (.086, .012), (.088, .010)], centre=(x, -.138), n=12)
    for x in (-.130, .130):
        block(p, DARK, (x - .016, .150, .070), (x + .016, .172, .084), cut=.003)
    with placed(p, move(0, .164, .083), turn(-12, "X")):
        block(p, CLEAR, (-.205, .042, 0), (.205, .046, .310))
        frame(p, CLEAR, box(-.205, 0, .205, .310), box(-.202, .003, .202, .307), 0, .0425, plane="y")
    return p


@piece("Synthesizer")
def synthesizer():
    """A small synthesizer: wooden cheeks, two octaves of keys, rows of knobs, sliders, a lit display and a cable."""
    p = Prop("GD_Synthesizer_01")
    half = .208
    side = [(-.108, .004), (.108, .004), (.108, .078), (.098, .084), (-.004, .050), (-.108, .046)]
    for s in (-1, 1):
        prism(p, WALNUT, side, *sorted((s * half, s * (half + .012))), plane="x")
    prism(p, SLATE, [(-.100, .008), (.104, .008), (.104, .072), (.094, .078), (-.002, .044), (-.002, .020), (-.100, .020)], -half - .002, half + .002, plane="x")
    for x in (-.170, .170):
        for y in (-.085, .085):
            lathe(p, BLACK, [(0, .010), (.0085, .011)], centre=(x, y), n=8)
    keys, wide = 15, (2 * half - .012) / 15
    block(p, WHITE, (-half + .006, -.104, .019), (half - .006, .000, .036))
    paint(p, WHITE, [(DARK, box(-half + .006 + wide * k - .0009, -.110, -half + .006 + wide * k + .0009, .002)) for k in range(1, keys)], **above(.0355))
    for k in range(keys - 1):
        if k % 7 not in (2, 6):
            x = -half + .006 + wide * (k + 1)
            block(p, BLACK, (x - .0075, -.064, .034), (x + .0075, -.001, .0455))
    with placed(p, move(0, -.002, .044), turn(19.4, "X")):
        paint_on = above(-.02)
        block(p, BLACK, (-.072, .030, -.004), (.004, .080, .0022), cut=.002)
        paint(p, BLACK, [("glow_cyan", box(-.066, .036, -.002, .074))], **paint_on)
        paint(p, "glow_cyan", [(SLATE, box(-.061 + .009 * k, .041, -.056 + .009 * k, .047 + h)) for k, h in enumerate((.006, .014, .020, .012, .018, .008))], **paint_on)
        for k in range(8):
            x, y = .030 + .044 * (k % 4), .030 + .044 * (k // 4)
            lathe(p, (RED, YELLOW)[k // 4], [(-.003, .0110), (.010, .0095), (.012, .0075)], centre=(x, y), n=8)
        for k in range(4):
            x = -.186 + .028 * k
            block(p, BLACK, (x - .002, .018, -.004), (x + .002, .086, .0012))
            y = .032 + .012 * ((k * 2) % 5)
            block(p, WHITE, (x - .008, y - .005, 0), (x + .008, y + .005, .010))
    sweep(p, BLACK, [(.150, .100, .040), (.152, .124, .036), (.160, .140, .012), (.182, .150, .0036), (.215, .146, .0036)], .0034, n=5)
    lathe(p, STEEL, [(.102, .0060), (.116, .0055)], centre=(.150, .040), axis="y", n=8)
    return p


@piece("SlideProjector")
def slide_projector():
    """A fifties slide projector: a rounded two-tone body, its lens in front, a straight tray of slides along the side, and a handle."""
    p = Prop("GD_SlideProjector_01")
    for x in (-.080, .080):
        for y in (-.095, .095):
            lathe(p, BLACK, [(0, .011), (.012, .013)], centre=(x, y), n=8)
    block(p, TEAL, (-.100, -.125, .010), (.100, .125, .070), cut=.014)
    block(p, CREAM, (-.092, -.117, .066), (.092, .117, .150), cut=.020)
    for k in range(5):                                   # slots that let the heat out
        paint(p, CREAM, [(DARK, box(.020, .010 + .018 * k, .074, .018 + .018 * k))], **above(.149))
    lathe(p, STEEL, [(-.112, .034), (-.124, .034), (-.126, .030)], centre=(-.020, .108), axis="y", n=14)
    lathe(p, BLACK, [(-.118, .028), (-.172, .028), (-.176, .025), (-.176, .021), (-.160, .019)], centre=(-.020, .108), axis="y", n=14)
    lathe(p, "glow_warm", [(-.150, .020), (-.166, .0195)], centre=(-.020, .108), axis="y", n=12)
    lathe(p, STEEL, [(-.112, .012), (-.130, .011)], centre=(.056, .100), axis="y", n=10)
    lathe(p, RED, [(-.120, .006), (-.1285, .006)], centre=(-.064, .038), axis="y", n=8)
    block(p, DARK, (.098, -.110, .022), (.142, .130, .034), cut=.003)                                            # the tray of slides
    for k in range(13):
        y = -.100 + .0172 * k
        block(p, WHITE, (.103, y, .032), (.137, y + .0035, .078))
    sweep(p, BRASS, [(-.060, -.050, .146), (-.060, -.044, .176), (-.060, .044, .176), (-.060, .050, .146)], [.0050, .0055, .0055, .0050], n=6)
    sweep(p, BLACK, [(-.060, .116, .040), (-.062, .140, .030), (-.072, .158, .0035), (-.110, .168, .0035)], .0035, n=5)
    return p


# ===== Small worlds ================================================================================================================
def oval_path(half_x, half_y, n=16, grow=0.0):
    """A racetrack seen from above: two straights and two half circles."""
    out = []
    for k in range(n):
        a = 2 * pi * (k + .5) / n
        out.append(((half_x - half_y if cos(a) > 0 else half_y - half_x) + (half_y + grow) * cos(a), (half_y + grow) * sin(a)))
    return out


def wheels(p, xs, y, z, radius):
    """An axle for each of `xs`, as one dark roller with a waist."""
    for x in xs:
        lathe(p, BLACK, [(y - .0135, radius), (y - .0080, radius * .55), (y + .0080, radius * .55), (y + .0135, radius)], centre=(x, z), axis="y", n=7)


def ties(half_x, half_y, along=6, round_=6):
    """Where the sleepers lie: (x, y, half of the sleeper as a vector), `along` on each straight and `round_` in each bend."""
    straight = half_x - half_y
    for s in (-1, 1):
        for k in range(along):
            yield straight * (2 * (k + .5) / along - 1), s * half_y, (0, .0150)
        for k in range(round_):
            a = pi * ((k + .5) / round_ - .5)
            yield s * (straight + half_y * cos(a)), half_y * sin(a), (s * cos(a) * .0150, sin(a) * .0150)


def train(p, y, top):
    """A steam engine with two cars along X, heading left; `top` is where the rails are."""
    wheels(p, (-.048, -.026, -.004), y, top + .0090, .0090)                                                # the engine, heading left
    block(p, DARK, (-.060, y - .0085, top + .008), (.022, y + .0085, top + .016))
    lathe(p, RED, [(-.064, .0100), (-.062, .0120), (-.006, .0120)], centre=(y, top + .0260), axis="x", n=8)
    lathe(p, DARK, [(-.0665, .0070), (-.0635, .0090)], centre=(y, top + .0260), axis="x", n=8)
    block(p, RED, (-.008, y - .0130, top + .0145), (.020, y + .0130, top + .0460))
    block(p, DARK, (-.012, y - .0155, top + .0450), (.024, y + .0155, top + .0490))
    for view, side in ((FRONT, lambda c: c.y < y - .012), ((0, 1, 0), lambda c: c.y > y + .012)):
        paint(p, RED, [(SKY, box(-.002, top + .032, .014, top + .042))], view=view, where=side)
    lathe(p, DARK, [(top + .034, .0045), (top + .050, .0050), (top + .054, .0070), (top + .057, .0060)], centre=(-.050, y), n=8)
    lathe(p, BRASS, [(top + .035, .0050), (top + .043, .0044), (top + .046, .0020)], centre=(-.028, y), n=8)
    for x0, colour in ((.030, YELLOW), (.092, TEAL)):
        wheels(p, (x0 + .010, x0 + .042), y, top + .0070, .0070)
        block(p, DARK, (x0 - .009, y - .004, top + .0070), (x0 + .060, y + .004, top + .0120))
        block(p, colour, (x0, y - .0130, top + .0105), (x0 + .052, y + .0130, top + .0380))
        block(p, CREAM, (x0 - .002, y - .0145, top + .0370), (x0 + .054, y + .0145, top + .0410))
        panes = [(SKY, box(x0 + .005 + .0155 * k, top + .022, x0 + .0155 + .0155 * k, top + .032)) for k in range(3)]
        for view, side in ((FRONT, lambda c: c.y < y - .012), ((0, 1, 0), lambda c: c.y > y + .012)):
            paint(p, colour, panes, view=view, where=side)


@piece("ModelTrain")
def model_train():
    """A model railway on a board: a loop of track, a steam engine with two cars, a tunnel through a hill, a tiny station and trees."""
    p = Prop("GD_ModelTrain_01")
    block(p, WALNUT, (-.290, -.185, 0), (.290, .185, .016), cut=.004)
    block(p, "grass", (-.282, -.177, .0150), (.282, .177, .0200))
    ride, wide = (.225, .125), .0095
    frame(p, "rock", oval_path(*ride, grow=.019), oval_path(*ride, grow=-.019), .019, .0235)
    for g in (-wide, wide):
        sweep(p, STEEL, [(*q, .0240) for q in oval_path(*ride, grow=g)], .0020, n=3, closed=True)
    for x, y, across in ties(*ride):                     # the sleepers under the rails
        rod(p, WALNUT, (x - across[0], y - across[1], .0236), (x + across[0], y + across[1], .0236), .0026, n=3)
    with placed(p, move(-.044, 0, 0)):
        train(p, -ride[1], .0258)
    bore = [(ride[1] + u, v) for u, v in ((-.025, .0200), (-.025, .072), (-.016, .090), (.016, .090), (.025, .072), (.025, .0200))]
    shell = [(ride[1] + u, v) for u, v in ((-.060, .0195), (-.053, .080), (-.024, .119), (.020, .119), (.046, .084), (.052, .0195))]
    rows = []
    for x, k in ((-.085, .84), (-.040, 1.0), (.035, 1.04), (.085, .80)):
        arch = [(ride[1] + (u - ride[1]) * k, .0195 + (v - .0195) * k) for u, v in shell]
        rows.append([Vector((x, *q)) for q in [*arch, *bore[::-1]]])
    skin(p, BOARD_GREEN, rows)
    block(p, CREAM, (-.090, -.060, .0190), (-.010, -.020, .056))                                                  # the station
    prism(p, RED, [(-.068, .055), (-.012, .055), (-.040, .080)], -.098, -.002, plane="x")
    paint(p, CREAM, [(WALNUT, box(-.056, .0195, -.044, .044)), (SKY, box(-.082, .030, -.066, .044)), (SKY, box(-.034, .030, -.018, .044))], view=FRONT, where=lambda c: c.y < -.05 and c.z < .06)
    block(p, GREY, (-.110, -.084, .0190), (.030, -.060, .0230))
    for x, y, h in ((.075, .010, .060), (.140, .030, .068), (.040, .045, .046), (-.150, .030, .058), (-.180, -.020, .048)):
        lathe(p, WALNUT, [(.0190, .0030), (.0190 + h * .30, .0026)], centre=(x, y), n=4)
        lathe(p, GREEN, [(.0190 + h * .22, h * .24), (.0190 + h, .0010)], centre=(x, y), n=6)
    return p


@piece("ModelPlane")
def model_plane():
    """A model plane half built on a cutting mat: the body with one wing on, the other wing beside it, parts on their frame, glue, paint and a brush."""
    p = Prop("GD_ModelPlane_01")
    block(p, GREEN, (-.200, -.140, 0), (.200, .140, .0030), cut=.002)
    lines = [(APPLE, box(-.190, -.1305 + .0325 * k, .190, -.1297 + .0325 * k)) for k in range(9)] + [(APPLE, box(-.1904 + .038 * k, -.130, -.1896 + .038 * k, .130)) for k in range(11)]
    paint(p, GREEN, lines, **above(.0025))
    with placed(p, move(-.030, .040, .0260), turn(24, "Z")):
        skin(p, PLASTIC, [[Vector((w * cos(a), y, c + h * sin(a))) for a in [2 * pi * k / 8 + pi / 8 for k in range(8)]] for y, w, h, c in ((-.098, .012, .013, 0), (-.090, .017, .019, 0), (-.030, .019, .022, .001), (.030, .015, .019, .002), (.088, .005, .009, .006))])
        prism(p, PLASTIC, [(.006, -.056), (.120, -.040), (.126, -.030), (.120, -.014), (.006, -.004)], -.008, -.0025, bevel=.001)                   # the wing that is on
        prism(p, PLASTIC, [(-.046, .066), (.046, .066), (.040, .088), (-.040, .088)], .006, .009)
        prism(p, PLASTIC, [(.058, .010), (.090, .010), (.094, .044), (.080, .044)], -.0016, .0016, plane="x")
        blob(p, CLEAR, (0, -.022, .022), (.011, .026, .013), n=8, rings=3)
        lathe(p, RED, [(-.122, .0030), (-.108, .0100), (-.096, .0120)], centre=(0, 0), axis="y", n=8)
        for s in (-1, 1):
            skin(p, DARK, [[Vector((s * r, y, w * t)) for y, t in ((-.110, -1), (-.107, 1), (-.105, 1), (-.108, -1))] for r, w in ((.006, .004), (.024, .0055), (.046, .0030))])
        paint(p, PLASTIC, [(WHITE, disc(.0120, 10, .086, -.028))], view=UP, where=lambda c: c.x > .03 and c.y < 0)
        paint(p, WHITE, [(BLUE, disc(.0080, 10, .086, -.028))], view=UP, where=lambda c: c.x > .03)
        for s in (-1, 1):
            sweep(p, DARK, [(s * .011, -.040, -.012), (s * .016, -.044, -.0210)], .0020, n=4)
            lathe(p, BLACK, [(s * .016 - .0025, .0055), (s * .016 + .0025, .0055)], centre=(-.044, -.0175), axis="x", n=8)
        sweep(p, DARK, [(0, .078, 0), (0, .086, -.0225)], .0016, n=4)
    with placed(p, move(.060, -.060, .0026), turn(-12, "Z")):
        prism(p, PLASTIC, [(-.060, -.026), (.056, -.014), (.062, -.004), (.056, .010), (-.060, .024)], 0, .0055, bevel=.001)
    with placed(p, move(-.120, -.072, .0028)):           # the frame with parts still on it
        frame(p, GREY, box(-.056, -.044, .056, .044), box(-.053, -.041, .053, .041), 0, .0030)
        for x in (-.018, .018):
            block(p, GREY, (x - .0012, -.042, .0002), (x + .0012, .042, .0026))
        for x, y, r in ((-.036, .022, .011), (-.036, -.016, .011), (.036, .020, .009)):
            lathe(p, GREY, [(.0001, r), (.0036, r)], centre=(x, y), n=9)
            block(p, GREY, (min(x, x + (.018 if x < 0 else -.018)), y - .001, .0004), (max(x, x + (.018 if x < 0 else -.018)), y + .001, .0024))
        block(p, GREY, (-.006, -.030, .0001), (.006, .030, .0034), cut=.001)
        block(p, GREY, (-.019, -.001, .0005), (.019, .001, .0023))
        block(p, GREY, (.026, -.034, .0001), (.046, -.008, .0034), cut=.001)
        block(p, GREY, (.0165, -.022, .0005), (.030, -.020, .0023))
    for (x, y), colour in (((.150, .100), RED), ((.178, .066), BLUE)):
        lathe(p, WHITE, [(.0026, .0130), (.0180, .0130), (.0180, .0112), (.0140, .0108)], centre=(x, y), n=12)
        lathe(p, colour, [(.0060, .0112), (.0155, .0110)], centre=(x, y), n=12)
    rod(p, OAK, (.060, .118, .0062), (.152, .094, .0202), .0026, n=5)
    lathe(p, YELLOW, [(.108, .0095), (.150, .0095), (.158, .0040)], centre=(-.110, .0118), axis="y", n=8)
    lathe(p, RED, [(.156, .0042), (.172, .0016)], centre=(-.110, .0118), axis="y", n=6)
    return p


# ===== Paper, paint and wire =======================================================================================================
@piece("StampAlbum")
def stamp_album():
    """An open album of stamps, a magnifier and a pair of tweezers on it, three loose stamps in front."""
    p = Prop("GD_StampAlbum_01")
    block(p, "book_red", (-.210, -.120, 0), (.210, .150, .004), cut=.003)
    marks, colours, views = [], (RED, TEAL, YELLOW, BLUE, APPLE, ORANGE, GRAPE, PINK), []
    for s in (-1, 1):
        rings = []
        for x, z in ((.0, .010), (.020, .017), (.080, .019), (.160, .016), (.202, .0120)):
            rings.append([Vector((s * x, y, h)) for y, h in ((-.112, .0036), (.142, .0036), (.142, z), (-.112, z))])
        skin(p, PAPER, rings)
        for row in range(3):
            for k in range(4):
                if (row, k, s) in ((2, 3, 1), (1, 0, -1)):
                    continue
                u, v = s * (.036 + .044 * k), .100 - .080 * row
                w, h = ((.015, .020), (.018, .014))[(row + k) % 2]
                marks.append((WHITE, box(u - w, v - h, u + w, v + h)))
                views.append((colours[(3 * row + k + (s > 0)) % 8], box(u - w + .003, v - h + .003, u + w - .003, v + h - .003)))
    paint(p, PAPER, marks, **above(.009))
    paint(p, WHITE, views, **above(.009))
    with placed(p, move(.112, -.030, .0195), turn(-38, "Z")):
        lib.frame(p, BRASS, disc(.036, 18), disc(.032, 18), 0, .007, bevel=.0012)
        lathe(p, "clear_glass", [(.002, .0325), (.005, .0325)], n=18)
        lathe(p, WALNUT, [(-.034, .0035), (-.046, .0060), (-.100, .0070), (-.108, .0045)], centre=(0, .0048), axis="y", n=8)
    with placed(p, move(-.090, -.050, .0200), turn(30, "Z")):
        for s in (-1, 1):
            sweep(p, STEEL, [(s * .0012, .050, .0022), (s * .0060, .010, .0022), (s * .0022, -.050, .0022)], [.0020, .0022, .0012], n=4)
        block(p, STEEL, (-.003, .044, .0004), (.003, .054, .0040))
    for x, y, a, colour in ((-.060, -.148, 14, TEAL), (-.018, -.152, -9, ORANGE), (.038, -.147, 20, GRAPE)):
        with placed(p, move(x, y, 0), turn(a, "Z")):
            block(p, WHITE, (-.014, -.018, 0), (.014, .018, .0010))
            paint(p, WHITE, [(colour, box(-.011, -.015, .011, .015))], **above(.0005))
    return p


@piece("Watercolors")
def watercolors():
    """A tin of watercolors with its lid open, a sheet with a painted lake, a brush across it and a glass of water."""
    p = Prop("GD_Watercolors_01")
    block(p, PAPER, (-.170, -.110, 0), (.090, .090, .0016))
    sky = [(SKY, box(-.155, .010, .075, .078))]
    hills = [(GRAPE, [(-.155, .010), (-.100, .046), (-.060, .026), (-.020, .010)]), (GREEN, [(-.060, .010), (.000, .050), (.040, .030), (.075, .040), (.075, .010)])]
    lake = [(TEAL, box(-.155, -.050, .075, .010)), (YELLOW, disc(.0110, 10, .046, .062))]
    shore = [(APPLE, [(-.155, -.096), (.075, -.096), (.075, -.062), (.010, -.044), (-.070, -.058), (-.155, -.040)])]
    paint(p, PAPER, sky + lake, **above(.001))
    paint(p, SKY, hills, **above(.001))
    paint(p, TEAL, shore, **above(.001))
    paint(p, PAPER, [(APPLE, box(-.155, -.096, .075, -.050))], **above(.001))
    block(p, BLACK, (.108, -.100, 0), (.190, .090, .004), cut=.002)
    frame(p, BLACK, box(.108, -.100, .190, .090), box(.110, -.098, .188, .088), .003, .014)
    block(p, WHITE, (.1095, -.0985, .0035), (.1885, .0885, .0060))
    for k, colour in enumerate((YELLOW, ORANGE, RED, PINK, GRAPE, NAVY, SKY, TEAL, GREEN, APPLE, "rust", BLACK)):
        x, y = .130 + .038 * (k % 2), .070 - .030 * (k // 2)
        block(p, colour, (x - .0155, y - .0115, .0055), (x + .0155, y + .0115, .0105), cut=.0025)
    with placed(p, move(.190, 0, .013), turn(8.5, "Y")):                                                          # the lid, folded back to mix in
        block(p, WHITE, (.001, -.099, -.0016), (.078, .089, .0010), cut=.001)
        paint(p, WHITE, [(SKY, disc(.0140, 9, .026, .045)), (APPLE, disc(.0120, 9, .050, .010)), (ORANGE, disc(.0130, 9, .030, -.050))], **above(-.02))
    lathe(p, CLEAR, [(0, .030), (.004, .032), (.092, .036), (.092, .0335), (.008, .0295)], centre=(-.120, .142), n=14)
    lathe(p, "clear_water", [(.0085, .0292), (.062, .0318)], centre=(-.120, .142), n=14)
    rod(p, WALNUT, (-.137, .125, .010), (-.070, .192, .150), .0030, n=6)                                       # one brush stands in the glass
    lathe(p, OAK, [(-.060, .0022), (.020, .0036), (.088, .0030)], centre=(-.040, .0052), axis="x", n=6)          # and one lies on the sheet
    lathe(p, STEEL, [(-.078, .0036), (-.058, .0030)], centre=(-.040, .0052), axis="x", n=6)
    lathe(p, NAVY, [(-.100, .0008), (-.088, .0034), (-.077, .0034)], centre=(-.040, .0052), axis="x", n=6)
    return p


@piece("SolderingBench")
def soldering_bench():
    """A soldering station with a lit number, the iron in its coiled holder, a green circuit board held up by two clips, and a reel of solder."""
    p = Prop("GO_SolderingBench_01")
    block(p, NAVY, (-.190, .000, .004), (-.080, .120, .090), cut=.008)
    for x in (-.172, -.098):
        for y in (.018, .102):
            lathe(p, BLACK, [(0, .008), (.006, .009)], centre=(x, y), n=8)
    paint(p, NAVY, [(BLACK, box(-.176, .050, -.112, .080))], view=FRONT, where=lambda c: c.y < .006)
    digits = [box(-.170 + .019 * k, z, -.158 + .019 * k, z + .003) for k in range(3) for z in (.054, .0635, .073)] + [box(-.161 + .019 * k, .054, -.158 + .019 * k, .076) for k in range(3)]
    paint(p, BLACK, [("glow_red", d) for d in digits], view=FRONT, where=lambda c: c.y < .006)
    lathe(p, STEEL, [(.004, .014), (-.012, .013), (-.014, .010)], centre=(-.110, .028), axis="y", n=12)
    lathe(p, BLACK, [(.004, .0070), (-.006, .0060)], centre=(-.136, .024), axis="y", n=8)                          # where the cable goes in
    lathe(p, "glow_green", [(.004, .0040), (-.002, .0040)], centre=(-.160, .028), axis="y", n=8)
    block(p, DARK, (-.060, .010, 0), (.000, .110, .012), cut=.006)                                               # the holder
    lathe(p, YELLOW, [(.010, .017), (.018, .018)], centre=(-.030, .034), n=10)
    low, high = Vector((-.030, .096, .040)), Vector((-.030, .020, .118))
    way = (high - low).normalized()
    side, lift = Vector((1, 0, 0)), way.cross(Vector((1, 0, 0)))
    coil = [low + way * (.088 * k / 40) + (side * cos(2 * pi * k / 8) + lift * sin(2 * pi * k / 8)) * (.0110 + .0045 * k / 40) for k in range(37)]
    sweep(p, STEEL, coil, .0014, n=3)
    sweep(p, STEEL, [(-.030, .100, .010), (-.030, .106, .030), coil[6]], .0030, n=5)
    sweep(p, STEEL, [low + way * .004, low + way * .050], [.0012, .0040], n=6)
    sweep(p, NAVY, [low + way * .046, low + way * .085, low + way * .096, low + way * .168, low + way * .176], [.0060, .0105, .0078, .0088, .0050], n=8)
    sweep(p, STEEL, [low + way * .050 + lift * .0040, low + way * .070 + lift * .0140], .0016, n=4)
    tail = low + way * .174
    sweep(p, BLACK, [tail, tail + Vector((.004, -.014, .002)), (-.052, -.030, .060), (-.076, -.030, .016), (-.112, -.022, .010), (-.136, -.016, .022), (-.136, .002, .0240)], .0030, n=5)
    block(p, DARK, (.050, .014, 0), (.170, .066, .010), cut=.006)                                                # the clips and the board
    lathe(p, STEEL, [(.008, .0050), (.070, .0050)], centre=(.110, .040), n=8)
    lathe(p, STEEL, [(.042, .0030), (.178, .0030)], centre=(.040, .066), axis="x", n=6)
    for s in (-1, 1):
        x = .110 + s * .064
        hol.ball(p, STEEL, (x, .040, .066), .0068, n=7)
        sweep(p, RED, [(x, .040, .066), (x - s * .004, .024, .078), (x - s * .011, .004, .0950)], [.0040, .0052, .0036], n=5)
    with placed(p, move(.110, .000, .092), turn(38, "X")):
        block(p, BOARD_GREEN, (-.056, -.040, -.0012), (.056, .034, .0012))
        block(p, BLACK, (-.020, -.014, .0008), (.012, .010, .0050))
        for x, y, colour in ((-.040, .018, ORANGE), (-.040, .000, SKY), (.034, .016, ORANGE), (.034, -.006, RED), (-.036, -.024, YELLOW)):
            block(p, colour, (x - .006, y - .004, .0008), (x + .006, y + .004, .0062))
        lathe(p, STEEL, [(.0008, .0060), (.0120, .0060)], centre=(.032, -.026), n=8)
        gold = [(BRASS, box(-.050 + .008 * k, -.040, -.045 + .008 * k, -.034)) for k in range(9)] + [(BRASS, box(-.020 + .006 * k, .012, -.018 + .006 * k, .026)) for k in range(5)]
        paint(p, BOARD_GREEN, gold, **above(-.2))
    lathe(p, BLACK, [(0, .024), (.003, .024), (.005, .010), (.029, .010), (.031, .024), (.034, .024)], centre=(.070, -.056), n=10)
    lathe(p, STEEL, [(.0045, .011), (.0060, .0195), (.0280, .0195), (.0295, .011)], centre=(.070, -.056), n=12)
    sweep(p, STEEL, [(.070, -.0745, .014), (.040, -.082, .010), (.010, -.084, .0014), (-.016, -.074, .0014)], .0012, n=4)
    return p


# ===== To carry ====================================================================================================================
@piece("Kite")
def kite():
    """A diamond kite with four colors, its two sticks behind, and a tail with bows."""
    p = Prop("GD_Kite_01")
    low, high, half, mid = .012, .700, .255, .470
    top, left, bottom, right = (0, high), (-half, mid), (0, low), (half, mid)
    for colour, a, b in ((RED, top, left), (YELLOW, right, top), (TEAL, bottom, right), (BLUE, left, bottom)):
        prism(p, colour, [(0, mid), a, b], -.0014, .0014, plane="y")
    sweep(p, OAK, [(0, .0036, 0), (0, .0036, high + .006)], .0036, n=5)
    sweep(p, OAK, [(-half - .004, .0050, mid - .004), (0, .0095, mid), (half + .004, .0050, mid - .004)], .0034, n=5)
    tail = [(0, .002, low + .008), (.050, .006, .0060), (.110, .012, .0040), (.170, .004, .0040), (.240, .012, .0040), (.300, .006, .0040)]
    sweep(p, WHITE, tail, .0016, n=4)
    for (x, y, _z), colour in zip(tail[2:], (RED, YELLOW, TEAL, BLUE)):
        for s in (-1, 1):
            prism(p, colour, [(x, y - .002), (x + s * .020, y - .012), (x + s * .020, y + .012), (x, y + .002)], 0, .0060)
    return p


@piece("FishingRod")
def fishing_rod():
    """A fishing rod standing on its butt: a cork grip, a spinning reel, rings along the rod, the line and a red and white float."""
    p = Prop("GD_FishingRod_01")
    lathe(p, BLACK, [(0, .0120), (.004, .0135), (.022, .0130), (.030, .0105)], n=10)
    lathe(p, "tan", [(.028, .0110), (.050, .0125), (.160, .0115), (.240, .0125), (.262, .0095)], n=8)
    lathe(p, DARK, [(.260, .0100), (.262, .0108), (.340, .0100), (.342, .0070)], n=8)
    lathe(p, "tan", [(.340, .0090), (.344, .0120), (.400, .0100), (.406, .0060)], n=8)
    lathe(p, NAVY, [(.404, .0062), (1.000, .0034), (1.480, .0014)], n=7)
    for z, r, out in ((.560, .0100, .016), (.800, .0076, .0125), (1.010, .0058, .0098), (1.200, .0044, .0078), (1.350, .0034, .0062)):
        y = -out - .002
        lathe(p, STEEL, [(z - .001, r), (z + .001, r), (z + .001, r - .0016), (z - .001, r - .0016)], centre=(0, y), n=8, wrap=True)
        sweep(p, STEEL, [(0, 0, z - .014), (0, y + r - .0008, z), (0, 0, z + .014)], .0010, n=3)
        lathe(p, RED, [(z - .020, .0052 - .0024 * z), (z - .020, .0074 - .0028 * z), (z + .018, .0072 - .0028 * z), (z + .018, .0050 - .0024 * z)], n=7)
    lathe(p, STEEL, [(1.478, .0036), (1.484, .0036)], centre=(0, -.0026), n=7)
    sweep(p, DARK, [(0, -.006, .322), (0, -.030, .316), (0, -.052, .306)], [.0052, .0050, .0060], n=6)               # the reel
    blob(p, DARK, (0, -.064, .292), (.018, .018, .024), n=8, rings=3)
    lathe(p, BRASS, [(.308, .0190), (.313, .0210), (.318, .0150), (.338, .0150), (.343, .0190), (.347, .0170)], centre=(0, -.064), n=10)
    lathe(p, WHITE, [(.3175, .0155), (.3200, .0168), (.3360, .0168), (.3385, .0155)], centre=(0, -.064), n=10)
    sweep(p, STEEL, [(.0200, -.064, .312), (.030, -.070, .332), (.0, -.094, .338), (-.030, -.070, .332), (-.0200, -.064, .312)], .0016, n=4)
    sweep(p, STEEL, [(.012, -.064, .292), (.044, -.064, .292), (.052, -.064, .268)], .0026, n=5)
    lathe(p, BLACK, [(.048, .0060), (.074, .0070)], centre=(-.064, .266), axis="x", n=8)
    line = [(0, -.0800, .330), (0, -.0160, .560), (0, -.0125, .800), (0, -.0100, 1.010), (0, -.0080, 1.200), (0, -.0062, 1.350), (0, -.0045, 1.480), (.004, -.014, 1.476), (.010, -.022, 1.330)]
    sweep(p, WHITE, line, .0006, n=3)
    lathe(p, WHITE, [(1.290, .0040), (1.300, .0130), (1.3110, .0150)], centre=(.010, -.022), n=9)
    lathe(p, RED, [(1.3110, .0150), (1.322, .0130), (1.332, .0040)], centre=(.010, -.022), n=9)
    sweep(p, STEEL, [(.010, -.022, 1.292), (.010, -.022, 1.262), (.010, -.029, 1.252), (.010, -.036, 1.260)], .0009, n=3)
    return p


@piece("Bodyboard")
def bodyboard():
    """A bodyboard standing on its tail: a round nose, slanted stripes and a sun on its deck, a pale bottom, and a leash coiled at its plug."""
    p = Prop("GD_Bodyboard_01")
    outline = [(-.205, .012), (-.150, .0), (-.060, .020), (.060, .020), (.150, .0), (.205, .012), (.255, .300), (.270, .560), (.255, .800), (.200, .960), (.120, 1.015), (-.120, 1.015), (-.200, .960), (-.255, .800), (-.270, .560), (-.255, .300)]
    prism(p, TEAL, outline, -.024, .006, bevel=.007, plane="y")
    prism(p, WHITE, outline, .0055, .0240, bevel=.005, plane="y")
    wave = [(NAVY, [(-.300, .100), (.300, .250), (.300, .440), (-.300, .290)]), (YELLOW, [(-.300, .320), (.300, .470), (.300, .530), (-.300, .380)]), (ORANGE, [(-.300, .410), (.300, .560), (.300, .590), (-.300, .440)]), (WHITE, disc(.070, 12, .060, .770))]
    paint(p, TEAL, wave, view=FRONT, where=lambda c: c.y < -.022)
    paint(p, WHITE, [(YELLOW, disc(.046, 12, .060, .770))], view=FRONT, where=lambda c: c.y < -.022)
    lathe(p, BLACK, [(-.030, .017), (-.022, .019)], centre=(0, .905), axis="y", n=10)
    leash = [(0, -.029, .905)]
    for k in range(25):
        a = 2 * pi * k / 8
        leash.append((.012 + .013 * cos(a), -.036 - .010 * (sin(a) > 0), .890 - .0062 * k + .004 * sin(a)))
    leash += [(.010, -.0300, .728)]
    sweep(p, BLACK, leash, .0032, n=4)
    frame(p, BLACK, [(.012 + .030 * cos(2 * pi * k / 10), .700 + .030 * sin(2 * pi * k / 10)) for k in range(10)], [(.012 + .024 * cos(2 * pi * k / 10), .700 + .024 * sin(2 * pi * k / 10)) for k in range(10)], -.046, -.023, plane="y")
    return p


@piece("Accordion")
def accordion():
    """An accordion, half open: a keyboard side and a button side in red, pleated bellows between them, two straps behind."""
    p = Prop("GD_Accordion_01")
    low, high = .0, .330
    block(p, RED, (-.190, -.085, low), (-.092, .085, high), cut=.014)
    block(p, RED, (.090, -.085, low + .006), (.170, .085, high - .006), cut=.014)
    folds = 14
    rings = [[Vector((x, y * (.078 if k % 2 else .066), .165 + z * (.150 if k % 2 else .138))) for y, z in chamfered(0, 0, 1, 1, .16)] for k, x in ((k, -.096 + .190 * k / folds) for k in range(folds + 1))]
    skin(p, BLACK, rings)
    for k in range(2, folds - 1, 4):                     # the bright edges of the folds
        x = -.096 + .190 * (k + 1) / folds
        edge = [(x, y * .0785, .165 + z * .1505) for y, z in chamfered(0, 0, 1, 1, .16)]
        sweep(p, BRASS, edge, .0020, n=3, closed=True)
    keys, tall = 12, .300 / 12
    block(p, BLACK, (-.256, -.082, .010), (-.186, -.030, high - .010))
    block(p, WHITE, (-.262, -.104, .014), (-.188, -.0800, high - .016))
    paint(p, WHITE, [(DARK, box(-.275, .014 + tall * k - .0011, -.180, .014 + tall * k + .0011)) for k in range(1, keys)], view=FRONT, where=lambda c: c.y < -.1)
    for k in range(keys - 1):
        if k % 7 not in (2, 6):
            z = .014 + tall * (k + 1)
            block(p, BLACK, (-.2350, -.1100, z - .0065), (-.187, -.0810, z + .0065))
    grille = [(BRASS, box(-.170, .050 + .046 * k, -.110, .066 + .046 * k)) for k in range(5)]
    paint(p, RED, grille, view=FRONT, where=lambda c: c.y < -.08)
    for k in range(24):
        x, z = .106 + .016 * (k % 4), .070 + .036 * (k // 4)
        lathe(p, WHITE, [(-.084, .0052), (-.0905, .0048)], centre=(x, z), axis="y", n=6)
    for x0 in (-.160, -.120):                            # shoulder straps
        sweep(p, WALNUT, [(x0, .078, .300), (x0, .112, .270), (x0 + .006, .126, .170), (x0, .112, .070), (x0, .078, .036)], [.0070, .0075, .0080, .0075, .0070], n=4)
    sweep(p, WALNUT, [(.166, .030, .300), (.196, .030, .260), (.196, .030, .080), (.166, .030, .040)], .0070, n=4)                          # the left hand goes under this one
    for z in (.060, .270):
        block(p, BRASS, (-.096, -.0900, z - .008), (-.060, -.0780, z + .008), cut=.002)
    return p


if __name__ == "__main__":
    import common
    common.palette_image()
    lib.run(PIECES, "Decor")
