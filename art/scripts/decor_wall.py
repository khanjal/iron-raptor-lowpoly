"""Wall pieces and paper (decor.py builds them). Recognisable at 256 px:
  landscape      a moulded wooden frame round two hills and a sun
  book stack     four books askew, pages showing
  open book      two curved pages with a picture, a ribbon
  newspaper      a heavy masthead and one big photo
  mail pile      fanned envelopes with flaps and red stamps
  pictures       snow peaks and pines; a sunset with a sail; two busts with hair, eyes and collar; a saucer and a farm in crayon
  photo, calendar, boards  a propped snapshot; a picture leaf over big day squares; pinned notes and cuttings with red string
  poster, trophy, mirror   a saucer and its beam over a headline; a stag with branched antlers; a broad frame with glints
  sign, foil pane          KEEP OUT on planks; faceted crumpled foil with tape strips
"""

from math import cos, pi, radians, sin

from mathutils import Vector
from mathutils.geometry import tessellate_polygon

import common
from props_lib import Prop, lathe
from decor_shapes import (BLACK, COPPER, CREAM, GALV, GRASS, GREY, METAL, PAPER, PAPERWORK, RED, TEDDY, TILE, TRIM, WALL, WALLPAPER, WHITE,
                          WOOD_DARK, WOOD_GREY, WOOD_LIGHT, YELLOW, blob, block, flat, hoop, oval, piece, prism, side_prism, star, tube, turned,
                          paint)


def _framed(p, w, h, background, frame=WOOD_DARK, border=0.046):
    """A moulded frame and the picture's background as one face at y = 0. Draw on it with _paint."""
    def loop(inset, y):
        x, z = w / 2 - inset, h / 2 - inset
        return [Vector((-x, y, -z)), Vector((x, y, -z)), Vector((x, y, z)), Vector((-x, y, z))]

    steps = [(0.0, 0.015), (0.0, -0.012), (border * 0.30, -0.021), (border * 0.65, -0.018), (border, -0.008), (border, 0.015), (0.0, 0.015)]
    p.loft_rings(frame, [loop(i, y) for i, y in steps], cap=False)
    p.poly(background, loop(border - 0.006, 0.0), facing=(0, -1, 0))


def _paint(p, colour, xz, layer=1, base=0.0):
    """Paint on the surface at y = base: the shape is cut into it, at zero height; a higher `layer` lies over a lower one."""
    tris = tessellate_polygon([[Vector((x, z, 0)) for x, z in xz]])
    paint(p, None, [(colour, [xz[i] for i in tri]) for tri in tris], where=lambda c: abs(c.y - base) < 0.0002, level=layer)


def _bar(a, b, wide):
    """The corners of a straight stroke from a to b."""
    d = Vector((b[0] - a[0], b[1] - a[1])).normalized() * (wide / 2)
    side = Vector((-d.y, d.x))
    pts = [Vector(a) - d + side, Vector(a) - d - side, Vector(b) + d - side, Vector(b) + d + side]
    return [(v.x, v.y) for v in pts]


def _stroke(p, colour, a, b, wide, layer, base=0.0):
    _paint(p, colour, _bar(a, b, wide), layer, base)


# each letter as strokes on a 2 x 4 grid: x 0..2 across, z 0..4 up
_FONT = {
    "K": ((0, 0, 0, 4), (0, 2, 2, 4), (0.6, 2.4, 2, 0)), "E": ((0, 0, 0, 4), (0, 4, 2, 4), (0, 2, 1.5, 2), (0, 0, 2, 0)),
    "P": ((0, 0, 0, 4), (0, 4, 2, 4), (2, 4, 2, 2), (2, 2, 0, 2)), "O": ((0, 0, 0, 4), (0, 4, 2, 4), (2, 4, 2, 0), (2, 0, 0, 0)),
    "U": ((0, 4, 0, 0), (0, 0, 2, 0), (2, 0, 2, 4)), "T": ((1, 0, 1, 4), (0, 4, 2, 4)),
}


def _word(text, z, height):
    """The strokes of a word centred across the sign, each a four-cornered outline."""
    unit = height / 4
    pitch = unit * 3.6
    strokes = []
    x0 = -(pitch * len(text) - unit * 1.6) / 2
    for i, char in enumerate(text):
        for ax, az, bx, bz in _FONT[char]:
            x = x0 + i * pitch
            strokes.append(_bar((x + ax * unit, z + az * unit), (x + bx * unit, z + bz * unit), unit * 0.62))
    return strokes


@piece(WALL, "Frame_Landscape")
def frame_landscape():
    """A framed view of green hills, dark pines and a yellow sun."""
    p = Prop("GD_Frame_Landscape_01")
    _framed(p, 0.60, 0.45, TILE)
    _paint(p, GRASS, [(-0.259, -0.184), (0.259, -0.184), (0.259, 0.006), (0.150, 0.066), (0.020, -0.016), (-0.120, -0.052), (-0.259, -0.030)], 1)
    _paint(p, "pine", [(-0.257, -0.182), (0.257, -0.182), (0.257, -0.096), (0.060, -0.062), (-0.110, 0.022), (-0.257, -0.058)], 3)
    _paint(p, YELLOW, oval(-0.100, 0.100, 0.040, 0.040, 12), 2)
    return p


@piece(WALL, "Frame_Landscape_02")
def frame_landscape_02():
    p = Prop("GD_Frame_Landscape_02")
    _framed(p, 0.60, 0.45, PAPER)
    _paint(p, TILE, turned(0, 0.0, 0.460, 0.310), 1)
    for peak, high, half in ((-0.085, 0.100, 0.135), (0.080, 0.062, 0.145)):
        layer = 2 if peak < 0 else 4
        _paint(p, "rock", [(peak - half, -0.100), (peak + half, -0.100), (peak, high)], layer)
        cap = half * 0.30
        _paint(p, WHITE, [(peak - cap, high - 0.060), (peak - cap * 0.3, high - 0.045), (peak + cap * 0.2, high - 0.065), (peak + cap, high - 0.060), (peak, high)], layer + 1)
    _paint(p, "pine", turned(0, -0.122, 0.458, 0.062), 6)
    for k, x in enumerate((-0.195, -0.140, 0.085, 0.140, 0.195)):
        tall = 0.085 if k % 2 else 0.110
        _paint(p, "pine", [(x - 0.026, -0.100), (x + 0.026, -0.100), (x, -0.100 + tall)], 7)
    return p


@piece(WALL, "Frame_Landscape_03")
def frame_landscape_03():
    p = Prop("GD_Frame_Landscape_03")
    _framed(p, 0.50, 0.40, "pink")
    _paint(p, YELLOW, [(0.090 + 0.055 * cos(radians(a)), -0.040 + 0.055 * sin(radians(a))) for a in range(0, 181, 30)], 1)
    _paint(p, TILE, turned(0, -0.098, 0.416, 0.118), 2)
    for k, (x, z) in enumerate(((0.090, -0.068), (0.080, -0.100), (-0.070, -0.130))):
        _paint(p, PAPER, turned(x, z, 0.100 - 0.020 * k, 0.010), 3)
    _paint(p, TRIM, [(-0.135, -0.040), (-0.005, -0.040), (-0.030, -0.070), (-0.110, -0.070)], 4)
    _paint(p, PAPER, [(-0.072, -0.032), (-0.072, 0.105), (0.000, -0.032)], 3)
    _paint(p, PAPER, [(-0.082, -0.032), (-0.140, -0.032), (-0.082, 0.070)], 3)
    return p


@piece(WALL, "Frame_Portrait")
def frame_portrait():
    p = Prop("GD_Frame_Portrait_01")
    _framed(p, 0.36, 0.50, WALLPAPER)
    brown, hair, skin = "fabric_brown", "dark_brown", "skin"
    _paint(p, brown, [(-0.125, -0.208), (0.125, -0.208), (0.105, -0.105), (0.040, -0.070), (-0.040, -0.070), (-0.105, -0.105)], 1)
    _paint(p, WHITE, [(-0.030, -0.071), (0.030, -0.071), (0.0, -0.140)], 2)
    _paint(p, skin, turned(0, -0.050, 0.044, 0.062), 3)
    _paint(p, hair, oval(0, 0.052, 0.082, 0.098, 10), 4)
    _paint(p, skin, oval(0, 0.028, 0.060, 0.078, 10), 5)
    for x in (-0.023, 0.023):
        _paint(p, BLACK, turned(x, 0.038, 0.014, 0.012), 6)
    _paint(p, RED, turned(0, -0.012, 0.028, 0.008), 6)
    return p


@piece(WALL, "Frame_Portrait_02")
def frame_portrait_02():
    p = Prop("GD_Frame_Portrait_02")
    _framed(p, 0.36, 0.50, PAPER)
    hair, skin = "hair_black", "skin"
    _paint(p, hair, [(-0.095, -0.075), (0.095, -0.075), (0.092, 0.075), (0.050, 0.135), (-0.050, 0.135), (-0.092, 0.075)], 1)
    _paint(p, RED, [(-0.130, -0.208), (0.130, -0.208), (0.100, -0.110), (0.035, -0.080), (-0.035, -0.080), (-0.100, -0.110)], 2)
    _paint(p, skin, turned(0, -0.062, 0.042, 0.062), 3)
    _paint(p, skin, oval(0, 0.020, 0.058, 0.078, 10), 4)
    _paint(p, hair, [(-0.062, 0.050), (-0.058, 0.085), (-0.020, 0.108), (0.040, 0.100), (0.062, 0.050), (0.010, 0.075)], 5)
    for x in (-0.022, 0.022):
        _paint(p, BLACK, turned(x, 0.028, 0.014, 0.012), 6)
    _paint(p, RED, turned(0, -0.022, 0.030, 0.011), 6)
    for k in range(7):
        a = radians(215 + 18 * k)
        _paint(p, WHITE, oval(0.050 * cos(a), -0.075 + 0.045 * sin(a), 0.008, 0.008, 6), 4)
    return p


@piece(WALL, "Clock_Wall")
def clock_wall():
    """A round wall clock: a deep wooden rim, a white face with twelve marks, black hands at ten past ten, a glass front."""
    p = Prop("GD_Clock_Wall_01")

    def ring(radius, y):
        return [Vector((radius * cos(radians(30 * k + 15)), y, radius * sin(radians(30 * k + 15)))) for k in range(12)]

    steps = [(0.158, 0.020), (0.170, 0.008), (0.170, -0.018), (0.160, -0.030), (0.142, -0.030), (0.138, -0.008)]
    p.loft_rings(WOOD_DARK, [ring(r, y) for r, y in steps], cap=False)
    p.poly(WOOD_DARK, ring(0.158, 0.020), facing=(0, 1, 0))
    p.poly(WHITE, ring(0.138, -0.008), facing=(0, -1, 0))
    for k in range(12):
        a = radians(30 * k)
        big = k % 3 == 0
        long = 0.032 if big else 0.018
        r = 0.122 - long / 2
        _paint(p, BLACK, turned(r * sin(a), r * cos(a), 0.014 if big else 0.008, long, -30 * k), 1, -0.008)
    for angle, long, wide, layer in ((-55.0, 0.078, 0.018, 3), (60.0, 0.108, 0.011, 4)):
        a = radians(angle)
        _stroke(p, BLACK, (-0.012 * sin(a), -0.012 * cos(a)), (long * sin(a), long * cos(a)), wide, layer, -0.008)
    p.cyl(RED, (0, -0.016, 0), 0.012, 0.008, n=8, axis="y")
    p.poly("clear_glass", ring(0.142, -0.026), facing=(0, -1, 0))
    return p


def _sheet(p, colour, centre, size, turn=0.0, depth=0.0, thick=0.004):
    """A sheet of paper or card with real thickness, its face at y = depth - thick."""
    prism(p, colour, turned(centre[0], centre[1], size[0], size[1], turn), depth - thick, depth)


def _tape(p, x, z, turn, base):
    _paint(p, WALLPAPER, turned(x, z, 0.060, 0.024, turn), 2, base)


@piece(WALL, "KidDrawing")
def kid_drawing():
    """A child's crayon drawing of a saucer and its big-eyed pilot, taped up at two corners."""
    p = Prop("GD_KidDrawing_01")
    _sheet(p, PAPER, (0, 0), (0.310, 0.400), 1.5, 0.002)
    base, grey = -0.002, "alien_grey"
    _paint(p, grey, oval(0, 0.075, 0.115, 0.034, 12), 1, base)
    _paint(p, TILE, [(0.052 * cos(radians(a)), 0.100 + 0.050 * sin(radians(a))) for a in range(0, 181, 30)], 2, base)
    for k, x in enumerate((-0.060, 0.0, 0.060)):
        _paint(p, YELLOW, oval(x, 0.073, 0.013, 0.013, 8), 3, base)
        _stroke(p, YELLOW, (x * 0.8, 0.036), (x * 1.6, -0.030), 0.010, 1, base)
    _paint(p, grey, oval(-0.030, -0.080, 0.050, 0.044, 10), 2, base)
    for x in (-0.050, -0.012):
        _paint(p, BLACK, oval(x, -0.074, 0.013, 0.019, 8), 4, base)
    for a, b in (((-0.030, -0.122), (-0.030, -0.165)), ((-0.070, -0.135), (0.012, -0.135))):
        _stroke(p, grey, a, b, 0.010, 1 if a[0] == b[0] else 2, base)
    _paint(p, RED, star(0.085, -0.100, 0.035, 0.015, 5, pi / 2), 2, base)
    for x, turn in ((-0.130, 40), (0.130, -40)):
        _tape(p, x, 0.188, turn, base)
    return p


@piece(WALL, "KidDrawing_02")
def kid_drawing_02():
    """A child's drawing of the farm: a red house, a tree, a stick person on green grass."""
    p = Prop("GD_KidDrawing_02")
    _sheet(p, PAPER, (0, 0), (0.310, 0.400), -1.5, 0.002)
    base = -0.002
    _paint(p, GRASS, [(-0.140, -0.180), (0.140, -0.180), (0.140, -0.110), (0.080, -0.095), (0.0, -0.115), (-0.070, -0.095), (-0.140, -0.112)], 1, base)
    _paint(p, "barn_red", turned(-0.050, -0.055, 0.130, 0.105), 2, base)
    _paint(p, WOOD_DARK, [(-0.128, -0.004), (0.028, -0.004), (-0.050, 0.070)], 3, base)
    _paint(p, WOOD_DARK, turned(-0.050, -0.080, 0.032, 0.052), 4, base)
    _paint(p, YELLOW, turned(-0.085, -0.035, 0.028, 0.028), 5, base)
    _paint(p, WOOD_DARK, turned(0.080, -0.050, 0.022, 0.100), 2, base)
    _paint(p, GRASS, oval(0.080, 0.030, 0.050, 0.055, 9), 3, base)
    _paint(p, YELLOW, star(0.085, 0.135, 0.042, 0.024, 9), 1, base)
    for x, turn in ((-0.130, 40), (0.130, -40)):
        _tape(p, x, 0.188, turn, base)
    return p


@piece(WALL, "PhotoFrame")
def photo_frame():
    """A standing photo frame with a snapshot of two people, propped on a back strut."""
    p = Prop("GD_PhotoFrame_01")
    w, h, lean = 0.200, 0.172, radians(10)

    def at(x, up, out):
        return Vector((x, -0.018 + up * sin(lean) + out * cos(lean), 0.004 + up * cos(lean) - out * sin(lean)))

    def plate(colour, xz, front, back):
        p.loft_rings(colour, [[at(x, z, y) for x, z in xz] for y in (front, back)])

    steps = [(0.0, 0.008), (0.0, -0.012), (0.014, -0.014), (0.019, -0.012), (0.019, 0.008)]           # the moulding: (inset, depth)
    p.loft_rings(WOOD_DARK, [[at(x, z, y) for x, z in turned(0, h / 2, w - 2 * inset, h - 2 * inset)] for inset, y in steps + steps[:1]], cap=False)
    plate(PAPER, turned(0, h / 2, w - 0.034, h - 0.034), -0.004, 0.004)          # the mount and picture, held behind the lip
    plate(WOOD_DARK, turned(0, h / 2, w - 0.012, h - 0.012), 0.003, 0.009)       # the back board
    leg = [at(0, 0.108, 0.008), at(0, 0.098, 0.016), Vector((0, 0.064, 0.0)), Vector((0, 0.050, 0.0))]
    p.loft_rings(WOOD_DARK, [[v + Vector((s * 0.018, 0, 0)) for v in leg] for s in (-1, 1)])     # the easel leg, down to the table
    marks = [(TILE, turned(0, h / 2, w - 0.060, h - 0.060)), (GRASS, turned(0, 0.047, w - 0.062, 0.032))]
    for x, tall, coat in ((-0.028, 0.074, RED), (0.026, 0.084, "navy")):
        marks += [(coat, [(x - 0.028, 0.032), (x + 0.028, 0.032), (x + 0.018, tall), (x - 0.018, tall)]), ("skin", oval(x, tall + 0.015, 0.016, 0.018, 8))]
    face, out = at(0, 0, -0.004), Vector((0, cos(lean), -sin(lean)))             # the picture is colour in the mount's leaning front
    for level, (colour, xz) in enumerate(marks, 1):
        shape = [(v.x, v.z) for v in (at(x, up, -0.004) for x, up in xz)]
        paint(p, None, [(colour, shape)], where=lambda c: abs((c - face).dot(out)) < 0.0003, level=level)
    side_prism(p, WOOD_DARK, [(0.004, 0.110), (0.015, 0.108), (0.081, 0.0), (0.067, 0.0)], 0.022, 0.002)
    return p


@piece(WALL, "Calendar")
def calendar():
    """A wall calendar: a picture leaf above, a red month bar, big day squares with one ringed, hung by two loops."""
    p = Prop("GD_Calendar_01")
    _sheet(p, PAPER, (0, -0.006), (0.300, 0.408), 0.0, 0.004, 0.008)
    base = -0.004
    _paint(p, TILE, turned(0, 0.100, 0.264, 0.150), 1, base)
    _paint(p, GREY, [(-0.130, 0.027), (0.130, 0.027), (0.040, 0.130), (-0.005, 0.080), (-0.050, 0.115)], 2, base)
    _paint(p, RED, turned(0, -0.004, 0.264, 0.038), 1, base)
    for r in range(4):
        for c in range(7):
            colour = RED if (r, c) == (1, 3) else GREY
            _paint(p, colour, turned(-0.1140 + 0.038 * c, -0.052 - 0.042 * r, 0.027, 0.028), 1, base)
    for x in (-0.070, 0.070):
        hoop(p, GREY, (x, -0.004, 0.198), 0.010, 0.012, 0.003)
        p.cyl(METAL, (x, -0.004, 0.207), 0.0035, 0.018, n=6, axis="y")          # the nail in the wall it hangs from
    return p


def _pin(p, x, z, colour, base):
    p.cyl(colour, (x, base - 0.006, z), 0.012, 0.012, n=8, axis="y")


@piece(WALL, "BulletinBoard")
def bulletin_board():
    """A cork board in a wooden frame, crowded with pinned notes, a photo and a red string."""
    p = Prop("GD_BulletinBoard_01")
    _framed(p, 0.90, 0.60, COPPER, border=0.050)
    notes = ((PAPER, -0.270, 0.090, 0.200, 0.250, 5), ("paint_yellow", -0.040, 0.120, 0.150, 0.140, -8), ("fabric_pink", 0.160, 0.100, 0.150, 0.150, 10),
             (PAPER, 0.300, -0.080, 0.130, 0.220, -6), ("paint_yellow", -0.230, -0.140, 0.160, 0.130, -4), (PAPER, 0.050, -0.100, 0.230, 0.170, 3))
    for k, (colour, x, z, w, h, turn) in enumerate(notes):
        paint(p, COPPER, [(colour, turned(x, z, w, h, turn))])
        for line in range(3):
            paint(p, colour, [(WOOD_DARK, turned(x, z + h * 0.18 - line * h * 0.18, w * (0.70 - 0.12 * line), 0.012, turn))])
        _pin(p, x, z + h * 0.38, RED if k % 2 else "truck_blue", 0.0)
    tube(p, RED, [(-0.270, -0.013, 0.185), (0.160, -0.015, 0.157)], 0.003, n=4)
    return p


@piece(WALL, "NewspaperClippings")
def clippings():
    """A cluster of cuttings pinned up crooked, headlines and photos, joined by red string."""
    p = Prop("GD_NewspaperClippings_01")
    rows = ((-0.250, 0.060, 0.280, 0.240, 7), (0.110, 0.090, 0.260, 0.200, -9), (-0.130, -0.222, 0.240, 0.260, -5), (0.200, -0.140, 0.270, 0.230, 8))
    pins = []
    for k, (x, z, w, h, turn) in enumerate(rows):
        depth = 0.0015 - 0.0001 * k                        # the cutting itself, under 1 mm of paper against the wall
        back = 0.002 - 0.00005 * k
        _sheet(p, PAPER, (x, z), (w, h), turn, back, back - depth)
        a = radians(turn)

        def spot(u, v, x=x, z=z, a=a):
            return (x + u * cos(a) - v * sin(a), z + u * sin(a) + v * cos(a))

        ink = [(BLACK, turned(*spot(0, h * 0.31), w * 0.82, h * 0.13, turn)), (GREY, turned(*spot(-w * 0.18, -h * 0.10), w * 0.46, h * 0.52, turn))]
        ink += [(GREY, turned(*spot(w * 0.26, h * 0.10 - line * h * 0.14), w * 0.32, h * 0.06, turn)) for line in range(4)]
        paint(p, PAPER, ink, where=lambda c, y=depth: abs(c.y - y) < 0.00004)
        px, pz = spot(0, h * 0.44)
        pins.append((px, depth - 0.010, pz))
        _pin(p, px, pz, RED, depth)
    for k in (0, 2):
        tube(p, RED, pins[k:k + 2], 0.003, n=4)
    return p


@piece(WALL, "Poster")
def poster():
    """A flying-saucer poster: a blue night sky, the saucer and its beam, stars and a heavy headline."""
    p = Prop("GD_Poster_01")
    _sheet(p, PAPER, (0, 0), (0.500, 0.700), 0.0, 0.002, 0.008)
    base, grey = -0.006, "alien_grey"
    _paint(p, "truck_blue", turned(0, 0.035, 0.450, 0.580), 1, base)
    _paint(p, "lamp_shade", [(-0.055, 0.080), (0.055, 0.080), (0.150, -0.200), (-0.150, -0.200)], 2, base)
    _paint(p, grey, [(-0.175, 0.100), (-0.075, 0.140), (0.075, 0.140), (0.175, 0.100), (0.070, 0.070), (-0.070, 0.070)], 4, base)
    _paint(p, TILE, [(0.070 * cos(radians(a)), 0.138 + 0.065 * sin(radians(a))) for a in range(0, 181, 30)], 3, base)
    for x in (-0.085, 0.0, 0.085):
        _paint(p, YELLOW, oval(x, 0.102, 0.016, 0.016, 8), 5, base)
    _paint(p, BLACK, oval(0, -0.130, 0.020, 0.024, 8), 3, base)
    _paint(p, BLACK, [(-0.024, -0.200), (0.024, -0.200), (0.008, -0.150), (-0.008, -0.150)], 4, base)
    for x, z, r in ((-0.165, 0.250, 0.020), (0.130, 0.270, 0.028), (0.170, 0.180, 0.014), (-0.110, 0.200, 0.012)):
        _paint(p, PAPER, star(x, z, r, r * 0.4, 4), 2, base)
    for k, x in enumerate((-0.165, -0.099, -0.033, 0.033, 0.099, 0.165)):
        _paint(p, BLACK, turned(x, -0.303, 0.044 if k % 3 else 0.052, 0.062), 1, base)
    for x in (-0.232, 0.232):                                  # a drawing pin in each corner
        for z in (-0.332, 0.332):
            p.cyl(GALV, (x, -0.0085, z), 0.009, 0.005, n=8, axis="y")
    return p


@piece(WALL, "DeerTrophy")
def deer_trophy():
    """A stag's head on a shield-shaped plaque: a long muzzle, wide ears and branching antlers."""
    p = Prop("GD_DeerTrophy_01")
    shield = [(-0.140, 0.085), (-0.060, 0.115), (0.060, 0.115), (0.140, 0.085), (0.120, -0.085), (0.0, -0.175), (-0.120, -0.085)]
    prism(p, WOOD_DARK, shield, 0.008, 0.035)
    tube(p, TEDDY, [(0, -0.012, -0.050), (0, -0.045, -0.005), (0, -0.072, 0.065)], [0.062, 0.049, 0.042], n=7)
    blob(p, TEDDY, (0, -0.082, 0.088), (0.055, 0.052, 0.056), n=8, rings=3)
    tube(p, TEDDY, [(0, -0.090, 0.078), (0, -0.168, 0.028)], [0.038, 0.022], n=7)
    blob(p, BLACK, (0, -0.168, 0.032), (0.022, 0.012, 0.016), n=8, rings=2)
    for s in (-1, 1):
        blob(p, BLACK, (s * 0.044, -0.112, 0.102), (0.010, 0.009, 0.010), n=6, rings=1)
        tube(p, TEDDY, [(s * 0.040, -0.070, 0.112), (s * 0.084, -0.068, 0.134), (s * 0.122, -0.070, 0.136)], [0.014, 0.026, 0.004], n=5)
        beam = [(s * 0.024, -0.072, 0.128), (s * 0.060, -0.060, 0.190), (s * 0.130, -0.065, 0.225), (s * 0.170, -0.080, 0.275), (s * 0.160, -0.092, 0.318)]
        tube(p, CREAM, beam, [0.014, 0.013, 0.011, 0.008, 0.003], n=6)
        tube(p, CREAM, [beam[1], (s * 0.040, -0.095, 0.245)], [0.009, 0.002], n=5)
        tube(p, CREAM, [beam[2], (s * 0.112, -0.090, 0.292)], [0.008, 0.002], n=5)
        tube(p, CREAM, [beam[3], (s * 0.189, -0.082, 0.286)], [0.006, 0.002], n=5)
    return p


@piece(WALL, "Mirror_Wall")
def mirror_wall():
    """A tall wall mirror in a broad light-wood frame, two bright glints across the glass."""
    p = Prop("GD_Mirror_Wall_01")
    _framed(p, 0.60, 0.90, "glass", frame=WOOD_LIGHT, border=0.062)
    for layer, (x, z, wide) in enumerate(((-0.070, 0.150, 0.036), (0.012, 0.118, 0.016))):
        _stroke(p, WHITE, (x - 0.110, z - 0.070), (x + 0.070, z + 0.150), wide, 1 + layer)
    return p


@piece("clutter", "HandLetteredSign")
def hand_lettered_sign():
    """Three rough planks on two battens, KEEP painted in black over OUT in red."""
    p = Prop("GD_HandLetteredSign_01")
    for z, shift, turn in ((0.102, 0.008, 0.6), (0.0, -0.010, -0.4), (-0.102, 0.006, 0.5)):
        p.box(WOOD_GREY, (shift, 0, z), (0.580, 0.028, 0.096), rot=(0, turn, 0))
    for x in (-0.230, 0.230):
        p.box(WOOD_DARK, (x, 0.0205, 0), (0.050, 0.017, 0.280))
    for colour, text, z in ((BLACK, "KEEP", 0.022), (RED, "OUT", -0.128)):
        paint(p, WOOD_GREY, [(colour, stroke) for stroke in _word(text, z, 0.105)])
    return p


@piece("clutter", "TinfoilPane")
def tinfoil_pane():
    """A window papered over with crumpled foil, held by strips of grey tape."""
    p = Prop("GD_TinfoilPane_01")
    cols, rows = 6, 7

    def point(i, j):
        x, z = -0.450 + 0.900 * i / cols, -0.550 + 1.100 * j / rows
        inside = 0 < i < cols and 0 < j < rows
        dent = 0.0075 * (((i * 7 + j * 5) % 3) - 1) if inside else 0.0
        wob = 0.030 * (((i * 5 + j * 3) % 3) - 1) if inside else 0.0
        return (x + wob, dent - 0.001, z - wob * 0.8)

    for j in range(rows):
        for i in range(cols):
            a, b, c, d = point(i, j), point(i + 1, j), point(i + 1, j + 1), point(i, j + 1)
            for tri in ((a, b, c), (a, c, d)):
                p.poly(GALV, tri, facing=(0, -1, 0))
    tape = [turned(0, z, 0.892, 0.056) for z in (-0.518, 0.518)] + [turned(x, 0, 0.056, 0.988) for x in (-0.418, 0.418)]
    tape.append(turned(0.040, 0.010, 0.500, 0.050, -34))                       # one more across a tear
    paint(p, GALV, [(GREY, strip) for strip in tape])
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
    front = Vector((sin(a), -cos(a), 0))
    out = front.dot(Vector((cx, cy, 0))) + d / 2
    middle = cx * cos(a) + cy * sin(a)
    label = turned(middle, z + high * 0.5, w * 0.44, high * 0.30)                    # printed on the spine
    paint(p, cover, [(YELLOW, label)], view=front, where=lambda c: abs(c.dot(front) - out) < 0.001)


@piece(PAPERWORK, "BookStack")
def book_stack():
    """A stack of four books of different sizes and colours, set down askew, pages showing."""
    p = Prop("GD_BookStack_01")
    _book(p, 0.0, (0.262, 0.200), 0.044, "book_blue", 3)
    _book(p, 0.044, (0.232, 0.176), 0.034, "book_red", -7, (0.006, 0.002))
    _book(p, 0.078, (0.220, 0.170), 0.040, "fabric_brown", 4, (-0.008, -0.002))
    _book(p, 0.118, (0.180, 0.132), 0.024, "book_green", -12, (0.002, 0.004))
    return p


@piece(PAPERWORK, "OpenBook")
def open_book():
    """A book lying open: a red cover, two thick curved pages, a picture and a few bold lines of text, a ribbon."""
    p = Prop("GD_OpenBook_01")
    flat(p, "book_red", turned(0, 0, 0.420, 0.280), 0.0, 0.006)
    for s in (-1, 1):
        profile = [(s * 0.004, 0.004), (s * 0.004, 0.012), (s * 0.040, 0.025), (s * 0.110, 0.022), (s * 0.200, 0.014), (s * 0.200, 0.004)]
        p.loft_rings(PAPER, [[Vector((x, y, z)) for x, z in profile] for y in (-0.130, 0.130)])

    page = ((0.004, 0.012), (0.040, 0.025), (0.110, 0.022), (0.200, 0.014))          # the top of a page: (distance from the spine, height)

    def height(x):
        for (x0, z0), (x1, z1) in zip(page, page[1:]):
            if abs(x) <= x1:
                return z0 + (z1 - z0) * (abs(x) - x0) / (x1 - x0)
        return page[-1][1]

    def on_page(colour, x, y, w, d, layer=1):
        """Print that follows the curve of the page: a strip of flat faces, each 0.4 mm above the slope it lies on."""
        cuts = [x - w / 2] + sorted(s * c for s in (-1, 1) for c, _ in page if x - w / 2 < s * c < x + w / 2) + [x + w / 2]
        for a, b in zip(cuts, cuts[1:]):
            p.poly(colour, [Vector((px, py, height(px) + 0.0004 * layer)) for px, py in ((a, y - d / 2), (b, y - d / 2), (b, y + d / 2), (a, y + d / 2))],
                   facing=(0, 0, 1))

    for k, wide in enumerate((0.110, 0.100, 0.110, 0.070)):
        on_page(METAL, -0.110, 0.080 - 0.040 * k, wide, 0.012)
    on_page(TILE, 0.112, 0.045, 0.110, 0.100)
    on_page(GRASS, 0.112, 0.008, 0.108, 0.028, layer=2)
    for k, wide in enumerate((0.110, 0.080)):
        on_page(METAL, 0.110, -0.050 - 0.036 * k, wide, 0.012)
    tube(p, RED, [(0.004, 0.090, 0.015), (0.008, -0.100, 0.019), (0.012, -0.139, 0.007)], 0.0045, n=4)
    return p


@piece(PAPERWORK, "Newspaper")
def newspaper():
    """A folded newspaper: thick folded sheets, a heavy masthead, one big headline photo and two columns."""
    p = Prop("GD_Newspaper_01")
    for k, (dx, dy) in enumerate(((0.0, 0.0), (0.004, -0.004))):
        block(p, PAPER, (dx * 0.5, dy * 0.5), (0.392, 0.292), 0.006, 0.0095 * k, 0.0095 * k + 0.0105, 0.003, steps=1)

    def ink(colour, x, y, w, d):
        print_on(colour, turned(x, y, w, d))

    def print_on(colour, outline):
        paint(p, PAPER, [(colour, outline)], view=(0, 0, 1), where=lambda c: c.z > 0.019)

    for k, x in enumerate((-0.140, -0.098, -0.056, -0.014, 0.028, 0.070, 0.112)):
        ink(BLACK, x, 0.108, 0.030 if k % 3 else 0.036, 0.040)
    ink(BLACK, 0.0, 0.074, 0.340, 0.008)
    ink(GREY, -0.082, -0.020, 0.176, 0.150)
    for peak in (((-0.160, -0.085), (-0.060, -0.085), (-0.095, -0.045), (-0.120, -0.020)), ((-0.060, -0.085), (-0.010, -0.085), (-0.060, -0.010), (-0.095, -0.045))):
        paint(p, GREY, [(BLACK, list(peak))], view=(0, 0, 1), where=lambda c: c.z > 0.019)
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
    marks = [(WALLPAPER, place(((-w / 2 + 0.004, d / 2 - 0.004), (w / 2 - 0.004, d / 2 - 0.004), (0, 0.004)))),
             (METAL, place(((-w * 0.18, -d * 0.30), (w * 0.22, -d * 0.30), (w * 0.22, -d * 0.22), (-w * 0.18, -d * 0.22))))]
    if stamp:
        x, y = w / 2 - 0.030, -d / 2 + 0.030
        marks.append((RED, place(((x - 0.018, y - 0.020), (x + 0.018, y - 0.020), (x + 0.018, y + 0.020), (x - 0.018, y + 0.020)))))
    paint(p, colour, marks, view=(0, 0, 1), where=lambda c: abs(c.z - z - 0.006) < 0.0005)


@piece(PAPERWORK, "MailPile")
def mail_pile():
    """A fan of post: a manila envelope under two white letters, with flaps, addresses and red stamps."""
    p = Prop("GD_MailPile_01")
    _envelope(p, YELLOW, (0.004, 0.006), (0.270, 0.170), -6, 0.0, stamp=False)
    _envelope(p, PAPER, (-0.022, 0.002), (0.230, 0.120), 14, 0.006)
    _envelope(p, WHITE, (0.028, -0.012), (0.200, 0.110), -16, 0.012)
    return p
