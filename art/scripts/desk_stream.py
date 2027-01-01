"""Gaming and streaming gear (desk_gear.py builds it): a webcam, a macro pad, a controller, a phone on its charger."""

from math import cos, pi, sin

from decor_shapes import paint, rrect
from desk_kit import UP, Prop, disc, key, move, piece, placed, turn
from fresh_lib import block, chamfered, counter_clockwise, inset, lathe, prism, skin, sweep
from desk_light import lit

BLACK, DARK, RUBBER, STEEL, GREY, WHITE = "black", "metal_dark", "rubber", "metal_galv", "office_grey", "paint_white"
CYAN, RED, AMBER, GREEN, VIOLET, COLD = "glow_cyan", "glow_red", "glow_amber", "glow_green", "glow_violet", "glow_white"


@piece("Webcam")
def webcam():
    """A webcam on a small tripod: a rounded bar with one big lens, a light beside it."""
    p = Prop("GO_Webcam_01")
    for k in range(3):
        a = pi / 2 + 2 * pi * k / 3
        c, s = cos(a), sin(a)
        sweep(p, DARK, [(0.005 * c, 0.005 * s, 0.062), (0.030 * c, 0.030 * s, 0.032), (0.050 * c, 0.050 * s, 0.0045)], [0.0055, 0.0050, 0.0040], n=6)
        lathe(p, RUBBER, [(0.0, 0.0058), (0.008, 0.0052)], centre=(0.050 * c, 0.050 * s), n=8)
    lathe(p, DARK, [(0.052, 0.009), (0.058, 0.0125), (0.068, 0.0125), (0.074, 0.008)], n=10)
    lathe(p, STEEL, [(0.073, 0.0045), (0.092, 0.0045)], n=8)
    zc = 0.109
    prism(p, BLACK, rrect(0, zc, 0.094, 0.038, 0.017, 3), -0.020, 0.018, bevel=0.005, plane="y")
    lathe(p, STEEL, [(-0.018, 0.0165), (-0.0245, 0.0165), (-0.0255, 0.0145)], centre=(0, zc), axis="y", n=14)
    lathe(p, "screen", [(-0.0250, 0.0125), (-0.0275, 0.0105), (-0.0285, 0.005)], centre=(0, zc), axis="y", n=12)
    paint(p, BLACK, [(GREEN, disc(0.0024, 8, 0.023, zc))], where=lambda c: c.y < -0.0195)
    slits = [side * (0.034 + 0.003 * k) for side in (-1, 1) for k in (-1, 0, 1)]
    paint(p, BLACK, [(GREY, [(x - 0.0005, zc - 0.004), (x + 0.0005, zc - 0.004), (x + 0.0005, zc + 0.004), (x - 0.0005, zc + 0.004)]) for x in slits],
          where=lambda c: c.y < -0.0195)
    return p


@piece("MacroPad")
def macro_pad():
    """A stream control pad: fifteen square keys with lit pictures on a slanted stand."""
    p = Prop("GO_MacroPad_01")
    lights = (CYAN, RED, AMBER, GREEN, VIOLET)
    prism(p, DARK, [(-0.0415, 0.0), (0.046, 0.0), (0.022, 0.058), (0.016, 0.0571), (-0.036, 0.0103)], -0.048, 0.048, bevel=0.002, plane="x")
    with placed(p, move(0, -0.040, 0.006), turn(42, "X")):
        prism(p, BLACK, chamfered(0, 0.043, 0.060, 0.043, 0.007), 0.0, 0.016, bevel=0.003)
        for r in range(3):
            for c in range(5):
                x, y = -0.0440 + 0.0220 * c, 0.0690 - 0.0240 * r
                key(p, RUBBER, (x, y), (0.0185, 0.0185), lambda _y: 0.016, height=0.004, pinch=0.0015)
                pick = lights[(c + 2 * r) % 5]
                shape = (disc(0.0048, 8, x, y), chamfered(x, y, 0.0048, 0.0048, 0.001), [(x - 0.0042, y - 0.005), (x + 0.0052, y), (x - 0.0042, y + 0.005)])[(c + r) % 3]
                paint(p, RUBBER, [(pick, shape)], view=UP, where=lambda c, u=x, v=y: abs(c.x - u) < 0.008 and abs(c.y - v) < 0.008 and c.z > 0.0195)
    return p


# the right half of a controller seen from above, from the middle of its far edge round to the middle of its near edge
PAD = [(0.000, 0.046), (0.030, 0.046), (0.056, 0.050), (0.070, 0.038), (0.078, 0.008), (0.083, -0.030), (0.078, -0.050), (0.064, -0.053), (0.052, -0.038),
       (0.040, -0.020), (0.000, -0.018)]


@piece("GameController")
def game_controller():
    """A game controller: two grips, two sticks, a cross pad, four buttons in a diamond, shoulder buttons and a lit middle key."""
    p = Prop("GO_GameController_01")
    body = WHITE
    outline = counter_clockwise(PAD + [(-x, y) for x, y in PAD[-2:0:-1]])

    def ring(d, z):
        return [(x, y, z + (0.006 if z > 0.02 else 0.0) * min(1.0, max(0.0, (y + 0.053) / 0.06)) - 0.006 * (z > 0.02)) for x, y in inset(outline, d)]

    skin(p, body, [ring(0.008, 0.0), ring(0.0015, 0.007), ring(0.0, 0.016), ring(0.0025, 0.028), ring(0.0085, 0.036)])
    top = 0.036

    def stick(x, y):
        lathe(p, BLACK, [(top - 0.005, 0.0135), (top + 0.0012, 0.0135), (top + 0.0020, 0.0120)], centre=(x, y), n=14)
        lathe(p, DARK, [(top, 0.0050), (top + 0.0080, 0.0050), (top + 0.0085, 0.0095), (top + 0.0125, 0.0100), (top + 0.0135, 0.0080)], centre=(x, y), n=12)

    stick(-0.050, 0.022)
    stick(0.026, -0.004)
    x, y = -0.026, -0.004
    for w, d in ((0.0115, 0.0038), (0.0038, 0.0115)):
        block(p, BLACK, (x - w, y - d, top - 0.004), (x + w, y + d, top + (0.0042 if w > d else 0.0036)))
    for dx, dy in ((0.0, -0.0115), (0.0115, 0.0), (-0.0115, 0.0), (0.0, 0.0115)):                     # one color: four would be a maker's own set
        lathe(p, GREY, [(top - 0.004, 0.0052), (top + 0.0032, 0.0052), (top + 0.0042, 0.0038)], centre=(0.050 + dx, 0.022 + dy), n=8)
    lathe(p, COLD, [(top - 0.003, 0.0062), (top + 0.0016, 0.0056)], centre=(0.0, 0.030), n=10)
    for s in (-1, 1):
        lathe(p, BLACK, [(top - 0.003, 0.0028), (top + 0.0014, 0.0028)], centre=(s * 0.014, 0.018), n=6)
        prism(p, BLACK, [(s * 0.028, 0.044), (s * 0.055, 0.047), (s * 0.066, 0.038), (s * 0.064, 0.050), (s * 0.054, 0.0565), (s * 0.028, 0.0525)], 0.012, 0.027, bevel=0.002)
    return p


@piece("PhoneStand")
def phone_stand():
    """A phone leaning on a charging stand, its screen showing a clock and a battery bar."""
    p = Prop("GO_PhoneStand_01")
    lathe(p, GREY, [(0.0, 0.046), (0.003, 0.049), (0.008, 0.049), (0.011, 0.045)], centre=(0, 0.006), n=18)
    with placed(p, move(0, -0.018, 0.010), turn(-18, "X")):
        prism(p, GREY, chamfered(0, 0.046, 0.033, 0.047, 0.010), 0.0045, 0.0125, bevel=0.002, plane="y")
        block(p, GREY, (-0.030, -0.011, -0.001), (0.030, 0.011, 0.007), cut=0.002)
        block(p, GREY, (-0.030, -0.011, 0.005), (0.030, -0.007, 0.012))
        prism(p, BLACK, rrect(0, 0.0795, 0.072, 0.147, 0.010), -0.0045, 0.0045, bevel=0.0012, plane="y")
        paint(p, BLACK, [("navy", rrect(0, 0.0795, 0.065, 0.140, 0.008))], where=lambda c: c.y < -0.004)
        paint(p, "navy", _clock(0.0, 0.118, 0.0092, 0.019, WHITE) + [(GREEN, [(-0.020, 0.058), (0.012, 0.058), (0.012, 0.064), (-0.020, 0.064)]),
                                                                    ("fur_grey", [(0.012, 0.058), (0.020, 0.058), (0.020, 0.064), (0.012, 0.064)])])
    lit(p, "Screen", (0, -0.03, 0.09), colour="cool", reach=0.5, traits=("possess", "jam", "noisy"))
    return p


SEGMENTS = {"9": "abcdfg", "0": "abcdef", "1": "bc", "2": "abged"}


def _clock(cx, cz, w, h, colour, text="9:00"):
    """The time in seven-segment figures centred at (cx, cz), each w wide and h tall: marks for paint()."""
    t, marks = w * 0.24, []
    places = {"a": (0, h / 2, 1), "g": (0, 0, 1), "d": (0, -h / 2, 1), "f": (-w / 2, h / 4, 0), "b": (w / 2, h / 4, 0), "e": (-w / 2, -h / 4, 0), "c": (w / 2, -h / 4, 0)}
    x = cx - (1.55 * (len(text) - 2) + 0.9) * w / 2
    for sign in text:
        if sign == ":":
            x -= w * 0.32
            marks += [(colour, [(x - t / 2, cz + d - t / 2), (x + t / 2, cz + d - t / 2), (x + t / 2, cz + d + t / 2), (x - t / 2, cz + d + t / 2)]) for d in (-h / 4, h / 4)]
            x += w * 1.23
            continue
        for s in SEGMENTS[sign]:
            u, v, level = places[s]
            hw, hh = ((w - t) / 2 - t * 0.1, t / 2) if level else (t / 2, h / 4 - t * 0.6)
            marks.append((colour, [(x + u - hw, cz + v - hh), (x + u + hw, cz + v - hh), (x + u + hw, cz + v + hh), (x + u - hw, cz + v + hh)]))
        x += 1.55 * w
    return marks


@piece("DeskClock")
def desk_clock():
    """A wooden block clock: lit figures in its slanted front, two keys on top."""
    p = Prop("GO_DeskClock_01")
    prism(p, "wood_dark", [(-0.030, 0.0), (0.030, 0.0), (0.030, 0.066), (0.018, 0.070), (-0.018, 0.070)], -0.080, 0.080, bevel=0.0025, plane="x")
    paint(p, "wood_dark", [(BLACK, chamfered(0, 0.035, 0.070, 0.025, 0.003))], where=lambda c: c.y < -0.017)
    paint(p, BLACK, _clock(0.0, 0.0345, 0.018, 0.031, AMBER), where=lambda c: c.y < -0.017)
    for x in (-0.014, 0.014):
        lathe(p, STEEL, [(0.0690, 0.0055), (0.0720, 0.0050)], centre=(x, 0.0), n=8)
    return p
