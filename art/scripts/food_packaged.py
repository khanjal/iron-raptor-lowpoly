"""Packaging, bottles, cans and pet food: none of it goes off. Each function's docstring says what makes it read at 256 px."""
import math
from random import Random

from food_kit import (BARK, BLACK, BROWN, CRUST, DARK, DOUGH, GOLD, GREEN, LABEL_BLUE, LABEL_RED, LABEL_WHITE, METAL, ORANGE, PAPER, PINK, RED,
                      STEEL, TAN, TAU, V, WHITE, YELLOW)

CARTON = "stucco"
BOTTLE = "clear_green"
CLEAR = "clear_glass"
BROWN_GLASS = "clear_brown"
JAM = "roof_red"
PICKLE = "corn_green"
BEER = "golden"
WINE = "roof_red"
WATER = "water_blue"
EGG = "egg_white"
EGG_DARK = "egg_brown"
WINDOW = "glass"
STRAW = "hay"
BAND = "wood_dark"


def _rect(hx, hy, z, chamfer=0.0, cy=0.0):
    """A rounded-off rectangle at height z."""
    c = chamfer
    pts = [(-hx + c, -hy), (hx - c, -hy), (hx, -hy + c), (hx, hy - c), (hx - c, hy), (-hx + c, hy), (-hx, hy - c), (-hx, -hy + c)]
    return [V((x, y + cy, z)) for x, y in pts]


def _carton(f, colour, hx, hy, z0, z1):
    f.loft(colour, [_rect(hx, hy, z0, 0.003), _rect(hx, hy, z1, 0.003)])


def _front(f, colour, x, z, w, h, y, out=0.0012):
    """A printed panel standing just proud of the front face at y."""
    f.box(colour, (x, y - out / 2, z), (w, out, h))


def _round_front(f, colour, x, z, r, y, out=0.0016, n=10, squash=1.0):
    pts = [(x + r * math.cos(TAU * k / n), z + r * squash * math.sin(TAU * k / n)) for k in range(n)]
    near = [V((px, y - out, pz)) for px, pz in pts]
    far = [V((px, y, pz)) for px, pz in pts]
    f.face(colour, near)
    for k in range(n):
        j = (k + 1) % n
        f.face(colour, [near[j], near[k], far[k], far[j]])


# ===== Cans and tins ===========================================================================================
def _can(f, label, r, h, lid=STEEL, band=None, seal=None, n=14):
    """A rimmed tin with a paper label, a sunk lid and a ring pull."""
    f.lathe(METAL, [(0, r * 0.92), (0.006, r), (0.009, r * 0.96), (h - 0.009, r * 0.96), (h - 0.006, r), (h, r * 0.96), (h, r * 0.86),
                    (h - 0.005, r * 0.84)], n=n, top=False)
    f.lathe(lid, [(h - 0.006, r * 0.85), (h - 0.005, r * 0.84)], n=n, bottom=False)
    f.lathe(label, [(h * 0.11, r * 0.985), (h * 0.89, r * 0.985)], n=n, bottom=False, top=False)
    if band:
        f.lathe(band, [(h * 0.36, r * 1.0), (h * 0.62, r * 1.0)], n=n, bottom=False, top=False)
    if seal:
        _round_front(f, seal, 0, h * 0.49, r * 0.34, -r * 0.975, out=0.003)
    with f.moved(at=(0, -r * 0.18, h - 0.0038)):
        f.lathe(METAL, [(0, r * 0.30), (0.0022, r * 0.30)], n=8)
        f.box(METAL, (0, r * 0.42, 0.0012), (r * 0.18, r * 0.36, 0.0016))


def can_soup(f):
    """Reads by: a squat can with a two-colour label and a gold seal."""
    _can(f, LABEL_RED, 0.041, 0.104, band=LABEL_WHITE, seal=GOLD)


def can_beans(f):
    """Reads by: a can with a pile of beans pictured on the label."""
    _can(f, TAN, 0.041, 0.114)
    f.lathe(LABEL_WHITE, [(0.030, 0.0408), (0.082, 0.0408)], n=14, bottom=False, top=False)
    for x, z in ((-0.014, 0.047), (0.004, 0.044), (0.019, 0.051), (-0.004, 0.058), (0.012, 0.064), (-0.017, 0.064), (0.000, 0.074)):
        _round_front(f, BROWN, x, z, 0.0085, -0.0395 - 0.0002 * (z > 0.06), out=0.0025, n=8, squash=0.7)


def soda_can(label):
    def draw(f):
        """Reads by: a slim can with a domed shoulder, a bright label and a swoosh."""
        r, h = 0.034, 0.122
        f.lathe(METAL, [(0, 0.024), (0.008, r), (0.012, r), (h - 0.018, r), (h - 0.004, 0.028), (h, 0.029), (h - 0.003, 0.025)], n=14, top=False)
        f.lathe(STEEL, [(h - 0.004, 0.0255), (h - 0.003, 0.025)], n=14, bottom=False)
        f.lathe(label, [(0.012, r + 0.0004), (h - 0.018, r + 0.0004)], n=14, bottom=False, top=False)
        _swoosh(f, r + 0.001, 0.040, 0.030)
        f.box(METAL, (0, 0.002, h - 0.0018), (0.008, 0.018, 0.0022))
    return draw


def _swoosh(f, r, z, rise):
    for k in range(10):
        a0, a1 = TAU * (k + 7) / 14, TAU * (k + 8) / 14
        z0, z1 = z + rise * (k / 10) ** 2, z + rise * ((k + 1) / 10) ** 2
        f.face(LABEL_WHITE, [(r * math.cos(a0), r * math.sin(a0), z0), (r * math.cos(a1), r * math.sin(a1), z1),
                             (r * math.cos(a1), r * math.sin(a1), z1 + 0.010), (r * math.cos(a0), r * math.sin(a0), z0 + 0.010)])


def beer_can(f):
    """Reads by: a tall can with a yellow label, a white medallion and an ear of barley."""
    soda_can(YELLOW)(f)
    _round_front(f, LABEL_WHITE, 0, 0.078, 0.016, -0.0335, out=0.003)
    for i in range(4):
        for side in (-1, 1):
            _round_front(f, GOLD, side * 0.005, 0.068 + 0.0065 * i, 0.0042, -0.0362, out=0.001, n=6, squash=1.5)


def coffee_can(f):
    """Reads by: a fat red tin with a black plastic lid and a steaming cup on the label."""
    f.lathe(RED, [(0, 0.070), (0.008, 0.074), (0.188, 0.074), (0.196, 0.070)], n=18)
    f.lathe(BLACK, [(0.194, 0.0755), (0.211, 0.0765)], n=18)
    f.lathe(LABEL_WHITE, [(0.040, 0.0748), (0.150, 0.0748)], n=18, bottom=False, top=False)
    _front(f, DARK, 0, 0.082, 0.050, 0.036, -0.0742, out=0.003)
    _round_front(f, DARK, 0, 0.066, 0.025, -0.0742, out=0.003, squash=0.45)
    _front(f, DARK, 0.032, 0.085, 0.016, 0.022, -0.0715, out=0.003)
    for x, z in ((-0.012, 0.118), (0.008, 0.126), (-0.004, 0.134)):
        _round_front(f, BROWN, x, z, 0.006, -0.0743, out=0.002, n=6, squash=1.3)


def cat_food_tin(f):
    """Reads by: a low wide tin with a pink label showing a fish, and a ring pull."""
    _can(f, PINK, 0.041, 0.039, n=14)
    _round_front(f, LABEL_WHITE, -0.004, 0.0195, 0.015, -0.0402, out=0.003, squash=0.55)
    f.face(LABEL_WHITE, [(0.009, -0.0432, 0.0195), (0.020, -0.0405, 0.011), (0.020, -0.0405, 0.028)])
    _round_front(f, BLACK, -0.012, 0.022, 0.0019, -0.043, out=0.001, n=6)


# ===== Bottles and jars ========================================================================================
def _label(f, colour, z0, z1, r, n=12):
    f.lathe(colour, [(z0, r), (z1, r)], n=n, bottom=False, top=False)


def ketchup(f):
    """Reads by: a waisted red squeeze bottle with a white cap and a tomato on the label."""
    f.lathe(RED, [(0, 0.030), (0.012, 0.035), (0.070, 0.031), (0.130, 0.035), (0.165, 0.024), (0.178, 0.017)], n=12, sy=0.8)
    f.lathe(LABEL_WHITE, [(0.176, 0.019), (0.196, 0.019), (0.198, 0.012), (0.205, 0.006)], n=10)
    _round_front(f, LABEL_WHITE, 0, 0.105, 0.022, -0.026, out=0.004, squash=1.25)
    _round_front(f, BARK, 0, 0.105, 0.012, -0.0302, out=0.002, n=8)
    _round_front(f, GREEN, 0, 0.118, 0.0055, -0.0322, out=0.001, n=5)


def mustard(f):
    """Reads by: a yellow squeeze bottle with a pointed red nozzle."""
    f.lathe(YELLOW, [(0, 0.026), (0.010, 0.030), (0.095, 0.028), (0.122, 0.030), (0.138, 0.018)], n=12)
    f.lathe(RED, [(0.136, 0.020), (0.148, 0.019), (0.150, 0.010), (0.175, 0.0022)], n=10)
    _round_front(f, RED, 0, 0.068, 0.017, -0.0275, out=0.003, squash=1.3)
    _round_front(f, LABEL_WHITE, 0, 0.068, 0.0085, -0.0305, out=0.001, squash=1.3)


def peanut_butter(f):
    """Reads by: a wide jar of tan spread with a red screw lid and a peanut on the label."""
    f.lathe(CLEAR, [(0, 0.040), (0.008, 0.046), (0.112, 0.046), (0.126, 0.040), (0.132, 0.040)], n=14, top=False)
    f.lathe(TAN, [(0.0015, 0.038), (0.009, 0.0435), (0.111, 0.0435), (0.120, 0.039)], n=14)
    f.lathe(RED, [(0.130, 0.047), (0.152, 0.047), (0.155, 0.042)], n=18, wave=lambda _i, k: 1.0 - 0.03 * (k % 2))
    _label(f, LABEL_WHITE, 0.028, 0.098, 0.0466, n=14)
    for x, z in ((-0.009, 0.056), (0.008, 0.069)):
        _round_front(f, BROWN, x, z, 0.012, -0.046, out=0.003 + x * 0.05, n=8, squash=0.85)


def jar_jam(f):
    """Reads by: a jar of dark jam with a gingham cloth over the lid, tied with string."""
    f.lathe(CLEAR, [(0, 0.034), (0.008, 0.040), (0.078, 0.040), (0.090, 0.032), (0.100, 0.032)], n=14, top=False)
    f.lathe(JAM, [(0.0015, 0.032), (0.009, 0.0375), (0.076, 0.0375), (0.083, 0.033)], n=14)
    f.lathe(RED, [(0.092, 0.044), (0.104, 0.038), (0.120, 0.035), (0.125, 0.018)], n=16, wave=lambda i, k: 1.0 + (0.07 if i == 0 and k % 2 else 0))
    f.lathe(TAN, [(0.101, 0.0392), (0.106, 0.0392)], n=16, bottom=False, top=False)
    _front(f, PAPER, 0, 0.046, 0.040, 0.034, -0.0392, out=0.003)
    _round_front(f, JAM, 0, 0.043, 0.010, -0.0422, out=0.001, n=8)
    f.leaf(GREEN, (0, -0.0445, 0.052), (0.013, -0.0445, 0.060), 0.008)


def jar_pickles(f):
    """Reads by: green bumpy pickles standing in a glass jar under a metal lid."""
    f.lathe(CLEAR, [(0, 0.044), (0.010, 0.051), (0.145, 0.051), (0.162, 0.040), (0.172, 0.040)], n=14, top=False)
    for k in range(7):
        a = TAU * k / 6
        r = 0.028 if k < 6 else 0.0
        x, y = r * math.cos(a), r * math.sin(a)
        h = 0.118 + 0.022 * (k % 3)
        f.tube(PICKLE, [(x, y, 0.001), (x * 1.08, y * 1.08, 0.030), (x * 1.05, y * 1.05, h - 0.016), (x * 0.9, y * 0.9, h)],
               [0.006, 0.0125, 0.012, 0.005], n=6)
    f.lathe(METAL, [(0.170, 0.043), (0.188, 0.043), (0.191, 0.038)], n=14)
    _front(f, LABEL_WHITE, 0, 0.070, 0.040, 0.044, -0.0505, out=0.002)
    f.leaf(GREEN, (-0.012, -0.054, 0.062), (0.012, -0.054, 0.080), 0.012)


def beer_bottle(f):
    """Reads by: a brown long-necked bottle with a crimped cap and a white label."""
    f.lathe(BROWN_GLASS, [(0, 0.028), (0.008, 0.0325), (0.140, 0.0325), (0.170, 0.019), (0.195, 0.013), (0.240, 0.012), (0.244, 0.0145)], n=12, top=False)
    f.lathe(BEER, [(0.0015, 0.026), (0.009, 0.0300), (0.139, 0.0300), (0.168, 0.0170), (0.195, 0.0105), (0.222, 0.0095)], n=12)
    _label(f, LABEL_WHITE, 0.040, 0.112, 0.0330)
    _label(f, LABEL_WHITE, 0.196, 0.214, 0.0133)
    f.lathe(METAL, [(0.242, 0.0175), (0.249, 0.0165), (0.257, 0.013)], n=16, wave=lambda i, k: 1.0 - (0.12 if i == 0 and k % 2 else 0))
    _round_front(f, GOLD, 0, 0.077, 0.015, -0.0322, out=0.003)


def water_bottle(f):
    """Reads by: a ribbed clear bottle of water with a blue label and cap."""
    profile = [(0, 0.028), (0.008, 0.0355), (0.028, 0.0325), (0.040, 0.0355), (0.140, 0.0355), (0.152, 0.0325), (0.165, 0.0355), (0.190, 0.026),
               (0.208, 0.013), (0.218, 0.013)]
    f.lathe(CLEAR, profile, n=12, top=False)
    f.lathe(WATER, [(0.0015, 0.026), (0.009, 0.032), (0.028, 0.030), (0.040, 0.032), (0.140, 0.032), (0.165, 0.031), (0.184, 0.024)], n=12)
    _label(f, LABEL_BLUE, 0.070, 0.128, 0.0360)
    f.lathe(LABEL_BLUE, [(0.214, 0.017), (0.232, 0.017)], n=16, wave=lambda _i, k: 1.0 - 0.07 * (k % 2))


def wine_bottle(f):
    """Reads by: a tall dark bottle with sloped shoulders, a red capsule and a cream label."""
    f.lathe(BOTTLE, [(0.004, 0.030), (0.000, 0.0415), (0.195, 0.0415), (0.230, 0.030), (0.258, 0.016), (0.330, 0.0142)], n=14, top=False)
    f.lathe(WINE, [(0.006, 0.027), (0.009, 0.0390), (0.194, 0.0390), (0.228, 0.0275), (0.256, 0.0135), (0.285, 0.0120)], n=14)
    f.lathe(RED, [(0.288, 0.0155), (0.338, 0.0150), (0.340, 0.0175), (0.347, 0.0170)], n=10)
    _label(f, PAPER, 0.055, 0.155, 0.0421, n=14)
    _round_front(f, RED, 0, 0.122, 0.011, -0.0412, out=0.002)
    _front(f, DARK, 0, 0.092, 0.038, 0.005, -0.0414, out=0.0015)
    _front(f, DARK, 0, 0.078, 0.028, 0.004, -0.0416, out=0.0012)


def whiskey_bottle(f):
    """Reads by: a square-shouldered flask of amber with a black stopper and a big label."""
    f.loft(CLEAR, [_rect(0.040, 0.026, 0, 0.008), _rect(0.0465, 0.031, 0.012, 0.010), _rect(0.0465, 0.031, 0.170, 0.010),
                   _rect(0.022, 0.018, 0.200, 0.006), _rect(0.015, 0.015, 0.212, 0.004), _rect(0.015, 0.015, 0.240, 0.004)], top=False)
    f.loft(GOLD, [_rect(0.037, 0.023, 0.0015, 0.008), _rect(0.0435, 0.028, 0.013, 0.010), _rect(0.0435, 0.028, 0.168, 0.010),
                  _rect(0.019, 0.015, 0.196, 0.006)])
    f.lathe(BLACK, [(0.238, 0.018), (0.246, 0.020), (0.270, 0.019)], n=10)
    _front(f, LABEL_WHITE, 0, 0.092, 0.066, 0.094, -0.031, out=0.002)
    _front(f, BLACK, 0, 0.112, 0.052, 0.014, -0.033, out=0.001)
    _front(f, BROWN, 0, 0.082, 0.040, 0.005, -0.033, out=0.001)
    _round_front(f, GOLD, 0, 0.062, 0.009, -0.033, out=0.001, n=8)


def milk_bottle(f):
    """Reads by: an old glass bottle full of white milk with a wide neck and a foil cap."""
    f.lathe(CLEAR, [(0, 0.032), (0.010, 0.040), (0.140, 0.040), (0.172, 0.027), (0.222, 0.0255)], n=14, top=False)
    f.lathe(LABEL_WHITE, [(0.0012, 0.0312), (0.0108, 0.0392), (0.1398, 0.0392), (0.1715, 0.0262), (0.208, 0.0248)], n=14)
    f.lathe(METAL, [(0.215, 0.028), (0.230, 0.027)], n=14)
    for k in range(3):
        _round_front(f, LABEL_BLUE, -0.010 + 0.010 * k, 0.085 + 0.006 * (k % 2), 0.010, -0.0397 + 0.0006 * (k != 1), out=0.0022 + 0.0004 * k, n=8)


# ===== Cartons and boxes =======================================================================================
def _gable(f, colour, hx, hy, z0, ridge, fin):
    low, mid = _rect(hx, hy, z0, 0.001), _rect(hx, 0.0035, ridge, 0.001)
    f.loft(colour, [low, mid, [p + V((0, 0, fin)) for p in mid]])


def milk_carton(f):
    """Reads by: the gable top, a blue band and a drop."""
    _carton(f, LABEL_WHITE, 0.035, 0.035, 0, 0.190)
    _gable(f, LABEL_WHITE, 0.035, 0.035, 0.190, 0.232, 0.018)
    f.box(LABEL_BLUE, (0, 0, 0.050), (0.0712, 0.0712, 0.064))
    _round_front(f, LABEL_BLUE, 0, 0.128, 0.015, -0.035, out=0.002)
    f.face(LABEL_BLUE, [(-0.0135, -0.0372, 0.135), (0.0135, -0.0372, 0.135), (0, -0.0372, 0.165)])
    f.lathe(LABEL_BLUE, [(0, 0.009), (0.008, 0.009)], n=8, at=(0, -0.022, 0.214))


def juice_box(f):
    """Reads by: a small carton with a bent straw and an orange slice."""
    _carton(f, ORANGE, 0.030, 0.021, 0, 0.102)
    f.box(LABEL_WHITE, (0, 0, 0.1035), (0.058, 0.040, 0.003))
    _round_front(f, LABEL_WHITE, 0, 0.052, 0.022, -0.021, out=0.0015, n=12)
    _round_front(f, YELLOW, 0, 0.052, 0.018, -0.0225, out=0.001, n=12)
    for k in range(6):
        a = TAU * k / 6
        f.face(ORANGE, [(0, -0.0242, 0.052), (0.015 * math.cos(a), -0.0242, 0.052 + 0.015 * math.sin(a)),
                        (0.015 * math.cos(a + 0.7), -0.0242, 0.052 + 0.015 * math.sin(a + 0.7))])
    f.tube(PAPER, [(0.012, 0, 0.102), (0.012, 0, 0.122), (0.024, -0.006, 0.130)], [0.003, 0.003, 0.003], n=6)


def _cereal_bits(f, spots, y):
    for x, z in spots:
        _round_front(f, CRUST, x, z, 0.0085, y - 0.0005 * (x > 0), out=0.0035, n=7)
        _round_front(f, DOUGH, x, z, 0.0030, y - 0.004 - 0.0005 * (x > 0), out=0.0005, n=5)


def _box_top_open(f):
    for s in (-1, 1):
        with f.moved(at=(s * 0.100, 0, 0.262), tilt=s * 35):
            f.box(ORANGE, (-s * 0.001, 0, 0.019), (0.002, 0.072, 0.038))
    f.box(PAPER, (0, 0, 0.268), (0.176, 0.060, 0.012), taper=0.94)
    rng = Random(3)
    for i in range(14):
        f.ico(CRUST, (-0.072 + 0.011 * i, rng.uniform(-0.018, 0.018), 0.276), 0.0095, scale=(1, 1, 0.6), turn=i)


def _box_top_closed(f):
    f.box(ORANGE, (0, 0, 0.2665), (0.200, 0.075, 0.009), taper=0.985)
    f.box(LABEL_BLUE, (0, -0.006, 0.2715), (0.080, 0.030, 0.0012))


def cereal_box(f):
    """Reads by: a tall box with a title band and a heaped bowl of rings on the front."""
    f.box(ORANGE, (0, 0, 0.131), (0.200, 0.075, 0.262))
    y = -0.0375
    _front(f, YELLOW, 0, 0.120, 0.180, 0.222, y)
    _front(f, LABEL_BLUE, 0, 0.205, 0.192, 0.040, y - 0.0012)
    for x, w in ((-0.052, 0.030), (-0.012, 0.022), (0.022, 0.022), (0.056, 0.020)):
        _front(f, PAPER, x, 0.205, w, 0.018, y - 0.0024, out=0.0008)
    bowl = [(-0.075, 0.092), (-0.060, 0.058), (-0.034, 0.040), (0.034, 0.040), (0.060, 0.058), (0.075, 0.092)]
    near = [V((x, y - 0.006, z)) for x, z in bowl]
    f.face(RED, near)
    for k in range(len(bowl)):
        j = (k + 1) % len(bowl)
        f.face(RED, [near[j], near[k], near[k] + V((0, 0.006, 0)), near[j] + V((0, 0.006, 0))])
    _cereal_bits(f, ((-0.054, 0.100), (-0.027, 0.107), (0.002, 0.102), (0.030, 0.108), (0.056, 0.099), (-0.012, 0.124), (0.020, 0.126)), y - 0.0012)
    f.option("Top", "Open", _box_top_open, default=True)
    f.option("Top", "Closed", _box_top_closed)


def cracker_box(f):
    """Reads by: a red box with two square crackers pricked with holes."""
    f.box(RED, (0, 0, 0.100), (0.160, 0.053, 0.200))
    y = -0.0265
    _front(f, CRUST, 0, 0.158, 0.130, 0.040, y)
    _front(f, PAPER, 0, 0.158, 0.096, 0.014, y - 0.0012, out=0.0008)
    for k, (x, z) in enumerate(((-0.026, 0.058), (0.022, 0.086))):
        with f.moved(at=(x, y - 0.0016 - 0.0022 * k, z)):
            f.box(DOUGH, (0, 0, 0), (0.062, 0.0032, 0.062))
            for i in range(9):
                _round_front(f, CRUST, -0.017 + 0.017 * (i % 3), -0.017 + 0.017 * (i // 3), 0.0038, -0.0016, out=0.0008, n=6)


def pasta_box(f):
    """Reads by: a slim blue box with a window full of yellow sticks."""
    f.box(LABEL_BLUE, (0, 0, 0.120), (0.100, 0.044, 0.240))
    y = -0.022
    _front(f, WINDOW, 0, 0.092, 0.062, 0.138, y)
    for i in range(7):
        x = -0.024 + 0.008 * i
        _front(f, DOUGH, x, 0.092 + 0.004 * (i % 3 - 1), 0.0045, 0.118, y - 0.0012, out=0.0014)
    _front(f, PAPER, 0, 0.200, 0.076, 0.034, y)
    _front(f, RED, 0, 0.200, 0.050, 0.010, y - 0.0012, out=0.0008)


def _bag(f, colour, stations, n_chamfer=0.35):
    """A soft bag: (height, half width, half depth) stations."""
    f.loft(colour, [_rect(hx, hy, z, min(hx, hy) * n_chamfer) for z, hx, hy in stations])


def flour_sack(f):
    """Reads by: a fat white paper sack sagging at the foot, its top folded over, with a wheat ear label."""
    _bag(f, LABEL_WHITE, [(0, 0.108, 0.050), (0.020, 0.120, 0.060), (0.110, 0.116, 0.058), (0.230, 0.102, 0.044), (0.290, 0.096, 0.020),
                          (0.300, 0.100, 0.010)])
    _bag(f, LABEL_WHITE, [(0.296, 0.100, 0.014), (0.324, 0.094, 0.013)])
    _front(f, LABEL_BLUE, 0, 0.130, 0.130, 0.110, -0.0568, out=0.004)
    f.tube(GOLD, [(0, -0.0625, 0.092), (0, -0.0625, 0.168)], [0.0022, 0.0022], n=4)
    for i in range(4):
        for s in (-1, 1):
            _round_front(f, GOLD, s * 0.009, 0.120 + 0.014 * i, 0.0075, -0.061, out=0.002, n=6, squash=1.4)


def sugar_bag(f):
    """Reads by: a tall square white bag, folded and sealed at the top, with sugar cubes on a blue label."""
    _bag(f, WHITE, [(0, 0.056, 0.027), (0.012, 0.060, 0.0305), (0.200, 0.059, 0.030), (0.235, 0.055, 0.012), (0.250, 0.056, 0.008)], 0.2)
    f.box(WHITE, (0, 0, 0.257), (0.112, 0.022, 0.014))
    f.box(LABEL_BLUE, (0, -0.002, 0.2645), (0.050, 0.028, 0.003))
    y = -0.030
    _front(f, LABEL_BLUE, 0, 0.098, 0.090, 0.110, y, out=0.003)
    for x, z, turn in ((-0.017, 0.080, 0), (0.016, 0.080, 0), (0.000, 0.108, 1)):
        _front(f, PAPER, x, z, 0.026, 0.024, y - 0.003 - 0.001 * turn, out=0.003)


def chips_bag(f):
    """Reads by: a puffed pillow bag with crimped ends and a big chip on a red label."""
    _bag(f, YELLOW, [(0.014, 0.092, 0.006), (0.050, 0.094, 0.030), (0.125, 0.100, 0.037), (0.210, 0.092, 0.026), (0.252, 0.088, 0.005)], 0.5)
    for z0, z1 in ((0, 0.016), (0.250, 0.267)):
        for i in range(9):
            x = -0.0896 + 0.0224 * i
            f.box(YELLOW, (x, 0, (z0 + z1) / 2), (0.0215, 0.006 + 0.003 * (i % 2), z1 - z0))
    _front(f, RED, 0, 0.180, 0.120, 0.044, -0.031, out=0.006)
    _front(f, PAPER, 0, 0.180, 0.082, 0.014, -0.037, out=0.001)
    _round_front(f, GOLD, -0.012, 0.096, 0.036, -0.033, out=0.008, n=11, squash=0.78)
    _round_front(f, DOUGH, 0.024, 0.078, 0.026, -0.038, out=0.006, n=9, squash=0.7)


def candy_bar(f):
    """Reads by: a chocolate bar in squares, half out of a red wrapper with torn foil."""
    f.box(BROWN, (-0.034, 0, 0.008), (0.072, 0.040, 0.016))
    for i in range(3):
        for j in range(2):
            f.box(BROWN, (-0.057 + 0.0225 * i, -0.0095 + 0.019 * j, 0.0182), (0.019, 0.016, 0.0055), taper=0.75)
    f.box(RED, (0.034, 0, 0.012), (0.072, 0.043, 0.024), taper=0.93)
    f.box(YELLOW, (0.040, 0, 0.0245), (0.044, 0.022, 0.0016))
    for i in range(4):
        y = -0.015 + 0.010 * i
        f.two_sided(METAL, [(-0.002, y - 0.005, 0.0228), (-0.013 - 0.004 * (i % 2), y, 0.0262), (-0.002, y + 0.005, 0.0228)])


# ===== Pet food and feed =======================================================================================
def dog_bone(f):
    """Reads by: the classic two-knuckled bone."""
    f.tube(LABEL_WHITE, [(-0.060, 0, 0.016), (-0.030, 0, 0.014), (0.030, 0, 0.014), (0.060, 0, 0.016)], [0.013, 0.0095, 0.0095, 0.013], n=8)
    for x in (-0.066, 0.066):
        for y in (-0.014, 0.014):
            f.ico(LABEL_WHITE, (x, y, 0.016), 0.0175, scale=(1.15, 1, 0.9), turn=x * 20 + y * 50)


def seed_bag(f):
    """Reads by: a brown paper feed bag with a sunflower on a green label and seed at its foot."""
    _bag(f, TAN, [(0, 0.070, 0.028), (0.012, 0.080, 0.036), (0.090, 0.077, 0.034), (0.160, 0.070, 0.024), (0.185, 0.072, 0.008),
                  (0.200, 0.074, 0.008)], 0.3)
    y = -0.035
    _front(f, GREEN, 0, 0.085, 0.104, 0.096, y, out=0.004)
    for k in range(9):
        a = TAU * k / 9
        base = V((0.012 * math.cos(a), y - 0.0055, 0.090 + 0.012 * math.sin(a)))
        side = V((-math.sin(a), 0, math.cos(a))) * 0.007
        tip = V((0.034 * math.cos(a), y - 0.0050, 0.090 + 0.034 * math.sin(a)))
        f.face(YELLOW, [base + side, base - side, tip])
    _round_front(f, DARK, 0, 0.090, 0.014, y - 0.004, out=0.0025, n=9)


def hay_flake(f):
    """Reads by: a square slab pulled off a bale, with loose stalks and two bands of twine."""
    rng = Random(8)
    rings = []
    for x in (-0.190, -0.150, -0.075, 0, 0.075, 0.150, 0.190):
        j = [rng.uniform(-0.008, 0.008) for _ in range(4)]
        rings.append([V((x, -0.095 + j[0], 0)), V((x, 0.095 + j[1], 0)), V((x, 0.100 + j[2], 0.108 + j[3])), V((x, -0.100 - j[2], 0.108 - j[3]))])
    f.loft(STRAW, rings)
    for _ in range(34):
        x, y = rng.uniform(-0.17, 0.17), rng.uniform(-0.085, 0.085)
        a, lift = rng.uniform(-0.6, 0.6), rng.uniform(0.104, 0.116)
        d = V((math.cos(a), math.sin(a), 0)) * 0.035
        f.tube("straw", [V((x, y, lift)) - d, V((x, y, lift + 0.006)) + d], [0.0028, 0.0008], n=3)
    for x in (-0.105, 0.105):
        f.box(BAND, (x, 0, 0.060), (0.012, 0.214, 0.122))


# ===== Eggs ====================================================================================================
HX, HY, TOP = 0.152, 0.0575, 0.034


def _egg(f, colour, x, y):
    f.lathe(colour, [(0.008, 0.010), (0.022, 0.0205), (0.040, 0.019), (0.051, 0.012), (0.056, 0.003)], n=7, at=(x, y, 0))


def _carton_lid(f):
    f.box(CARTON, (0, 0, 0.0715), (2 * HX + 0.009, 2 * HY, 0.003))
    for y in (-HY + 0.0015, HY - 0.0015):
        f.box(CARTON, (0, y, 0.052), (2 * HX + 0.009, 0.003, 0.036))
    for x in (-HX - 0.003, HX + 0.003):
        f.box(CARTON, (x, 0, 0.052), (0.003, 2 * HY - 0.006, 0.036))
    f.box(LABEL_RED, (0, 0, 0.0738), (0.170, 0.060, 0.0016))
    for x in (-0.045, -0.015, 0.015, 0.045):
        f.lathe(EGG, [(0.0744, 0.011), (0.0750, 0.010)], n=8, at=(x, 0, 0), sx=0.8, sy=1.2, bottom=False)


def egg_carton(f):
    """Reads by: two rows of six white and brown eggs in a pulp tray, lid thrown back."""
    f.box(CARTON, (0, 0, 0.004), (2 * HX, 2 * HY, 0.008))
    for y in (-HY + 0.003, HY - 0.003):
        f.box(CARTON, (0, y, 0.021), (2 * HX, 0.006, 0.026))
    for x in (-HX + 0.003, HX - 0.003):
        f.box(CARTON, (x, 0, 0.021), (0.006, 2 * HY - 0.012, 0.026))
    for i in range(12):
        col, row = i % 6, i // 6
        x, y = (col - 2.5) * 0.0487, (row - 0.5) * 0.050
        _egg(f, EGG_DARK if (col * 3 + row) % 4 < 2 else EGG, x, y)
    for k in range(5):
        x = (k - 2) * 0.0487
        f.lathe(CARTON, [(0.008, 0.011), (0.040, 0.004)], n=6, at=(x, 0, 0), bottom=False)
    f.box(LABEL_RED, (0, -HY - 0.0008, 0.019), (0.200, 0.0016, 0.016))
    f.part("Lid", (0, HY, TOP), "x", -105.0, -105.0, _carton_lid)


