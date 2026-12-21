"""Wall pieces and paper (decor.py builds them). Recognisable at 256 px:
  landscape      a moulded wooden frame round two hills and a sun
  book stack     four books askew, pages showing
  open book      two curved pages with a picture, a ribbon
  newspaper      a heavy masthead and one big photo
  mail pile      fanned envelopes with flaps and red stamps
"""

from math import cos, pi, radians, sin

from mathutils import Vector

import common
from props_lib import Prop, lathe
from decor_shapes import *  # noqa: F403  NOSONAR: the shared shapes and colour names


@piece("walldecor", "Frame_Landscape")
def frame_landscape():
    p = Prop("GD_Frame_Landscape_01")
    w, h = 0.60, 0.45

    def loop(inset, y):
        x, z = w / 2 - inset, h / 2 - inset
        return [Vector((-x, y, -z)), Vector((x, y, -z)), Vector((x, y, z)), Vector((-x, y, z))]

    moulding = [(0.0, 0.015), (0.0, -0.012), (0.014, -0.021), (0.030, -0.018), (0.046, -0.008), (0.046, 0.015), (0.0, 0.015)]
    p.loft_rings(WOOD_DARK, [loop(i, y) for i, y in moulding], cap=False)
    p.poly("tile_blue", loop(0.040, 0.0), facing=(0, -1, 0))                      # the sky: one face, in the moulding
    far = [(-0.259, -0.184), (0.259, -0.184), (0.259, 0.006), (0.150, 0.066), (0.020, -0.016), (-0.120, -0.052), (-0.259, -0.030)]
    near = [(-0.257, -0.182), (0.257, -0.182), (0.257, -0.096), (0.060, -0.062), (-0.110, 0.022), (-0.257, -0.058)]
    prism(p, "grass", far, -0.0022, 0.002)
    prism(p, "pine", near, -0.0042, 0.003)
    prism(p, YELLOW, star(-0.100, 0.100, 0.040, 0.0394, 6), -0.0030, 0.0025)
    return p


def _book(p, z, size, high, cover, turn, shift=(0.0, 0.0)):
    """A closed book lying flat, its spine towards the viewer: two covers, a spine and a slightly smaller block of pages."""
    w, d = size
    cx, cy = shift
    a = radians(turn)

    def shape(x0, x1, y0, y1):
        return [(cx + x * cos(a) - y * sin(a), cy + x * sin(a) + y * cos(a)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]

    flat(p, cover, shape(-w / 2, w / 2, -d / 2, d / 2), z, z + 0.006)
    flat(p, cover, shape(-w / 2, w / 2, -d / 2, d / 2), z + high - 0.006, z + high)
    flat(p, cover, shape(-w / 2, w / 2, -d / 2, -d / 2 + 0.012), z + 0.006, z + high - 0.006)
    flat(p, PAPER, shape(-w / 2 + 0.006, w / 2 - 0.006, -d / 2 + 0.010, d / 2 - 0.007), z + 0.005, z + high - 0.005)
    flat(p, YELLOW, shape(-w * 0.22, w * 0.22, -d / 2 - 0.0015, -d / 2 + 0.006), z + high * 0.35, z + high * 0.65)


@piece("paper", "BookStack")
def book_stack():
    """A stack of four books of different sizes and colours, set down askew, pages showing."""
    p = Prop("GD_BookStack_01")
    _book(p, 0.0, (0.262, 0.200), 0.044, "book_blue", 3)
    _book(p, 0.044, (0.232, 0.176), 0.034, "book_red", -7, (0.006, 0.002))
    _book(p, 0.078, (0.220, 0.170), 0.040, "fabric_brown", 4, (-0.008, -0.002))
    _book(p, 0.118, (0.180, 0.132), 0.024, "book_green", -12, (0.002, 0.004))
    return p


@piece("paper", "OpenBook")
def open_book():
    """A book lying open: a red cover, two thick curved pages, a picture and a few bold lines of text, a ribbon."""
    p = Prop("GD_OpenBook_01")
    flat(p, "book_red", turned(0, 0, 0.420, 0.280), 0.0, 0.006)
    for s in (-1, 1):
        profile = [(s * 0.004, 0.004), (s * 0.004, 0.012), (s * 0.040, 0.025), (s * 0.110, 0.022), (s * 0.200, 0.014), (s * 0.200, 0.004)]
        p.loft_rings(PAPER, [[Vector((x, y, z)) for x, z in profile] for y in (-0.130, 0.130)])

    def on_page(colour, x, y, w, d, lift=0.0):
        z = lift + (0.0262 if abs(x) < 0.07 else 0.0232)
        p.box(colour, (x, y, z - 0.0016), (w, d, 0.004))

    for k, wide in enumerate((0.110, 0.100, 0.110, 0.070)):
        on_page(METAL, -0.110, 0.080 - 0.040 * k, wide, 0.012)
    on_page("tile_blue", 0.112, 0.045, 0.110, 0.100)
    on_page("grass", 0.112, 0.008, 0.108, 0.028, lift=0.0008)
    for k, wide in enumerate((0.110, 0.080)):
        on_page(METAL, 0.110, -0.050 - 0.036 * k, wide, 0.012)
    tube(p, "cloth_red", [(0.004, 0.090, 0.015), (0.008, -0.100, 0.019), (0.012, -0.139, 0.007)], 0.0045, n=4)
    return p


@piece("paper", "Newspaper")
def newspaper():
    """A folded newspaper: thick folded sheets, a heavy masthead, one big headline photo and two columns."""
    p = Prop("GD_Newspaper_01")
    for k, (dx, dy) in enumerate(((0.0, 0.0), (0.004, -0.004))):
        block(p, PAPER, (dx * 0.5, dy * 0.5), (0.392, 0.292), 0.006, 0.0095 * k, 0.0095 * k + 0.0105, 0.003, steps=1)

    def ink(colour, x, y, w, d, z=0.0196):
        p.box(colour, (x, y, z + 0.0005), (w, d, 0.003))

    for k, x in enumerate((-0.140, -0.098, -0.056, -0.014, 0.028, 0.070, 0.112)):
        ink(BLACK, x, 0.108, 0.030 if k % 3 else 0.036, 0.040)
    ink(BLACK, 0.0, 0.074, 0.340, 0.008)
    ink(GREY, -0.082, -0.020, 0.176, 0.150)
    flat(p, BLACK, [(-0.160, -0.085), (-0.010, -0.085), (-0.060, -0.010), (-0.095, -0.045), (-0.120, -0.020)], 0.0199, 0.0218)
    for k in range(5):
        ink(GREY, 0.092, 0.045 - 0.034 * k, 0.150, 0.015)
    ink(BLACK, -0.082, -0.118, 0.176, 0.016)
    return p


def _envelope(p, colour, centre, size, turn, z, stamp=True):
    cx, cy = centre
    w, d = size
    a = radians(turn)

    def place(pts):
        return [(cx + x * cos(a) - y * sin(a), cy + x * sin(a) + y * cos(a)) for x, y in pts]

    flat(p, colour, place(((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))), z, z + 0.006)
    top = z + 0.0075
    flat(p, "wallpaper", place(((-w / 2 + 0.004, d / 2 - 0.004), (w / 2 - 0.004, d / 2 - 0.004), (0, 0.004))), z + 0.004, top)
    flat(p, METAL, place(((-w * 0.18, -d * 0.30), (w * 0.22, -d * 0.30), (w * 0.22, -d * 0.22), (-w * 0.18, -d * 0.22))), z + 0.004, top)
    if stamp:
        x, y = w / 2 - 0.030, -d / 2 + 0.030
        flat(p, "cloth_red", place(((x - 0.018, y - 0.020), (x + 0.018, y - 0.020), (x + 0.018, y + 0.020), (x - 0.018, y + 0.020))), z + 0.004, top + 0.0005)


@piece("paper", "MailPile")
def mail_pile():
    """A fan of post: a manila envelope under two white letters, with flaps, addresses and red stamps."""
    p = Prop("GD_MailPile_01")
    _envelope(p, YELLOW, (0.004, 0.006), (0.270, 0.170), -6, 0.0, stamp=False)
    _envelope(p, PAPER, (-0.022, 0.002), (0.230, 0.120), 14, 0.006)
    _envelope(p, WHITE, (0.028, -0.012), (0.200, 0.110), -16, 0.012)
    return p
