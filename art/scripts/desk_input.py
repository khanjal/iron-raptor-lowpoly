"""Keyboards, mice and mats (desk_gear.py builds them). The space bar and a mouse's tail are towards the user (-Y), a mouse's buttons away."""

import fresh_lib as lib
from decor_shapes import paint, rrect
from desk_kit import DOME, UP, Prop, deck, disc, hull, key, key_rows, move, piece, placed, round_key, turn
from fresh_lib import block, chamfered, lathe, prism, skin, sweep

PITCH = 0.0190                                                  # m from key to key, the same on every full-size keyboard (3/4 inch)
CAP = 0.0172
CASE, KEYS, ACCENT, GLOW = "metal_dark", "rubber", "cloth_red", "glow_cyan"
BLACK, GREY, WHITE, STEEL = "black", "office_grey", "paint_white", "metal_galv"


def _keys(p, rows, left, back, top, colour_of, **shape):
    for r, k, centre, units in key_rows(rows, left, back, PITCH):
        key(p, colour_of(r, k, units), centre, (units * PITCH - (PITCH - CAP), CAP), top, **shape)


@piece("KeyboardMechanical")
def keyboard_mechanical():
    """A compact mechanical board: six full rows, light showing between tall keys, a knob at the back right."""
    p = Prop("GO_Keyboard_Mechanical_01")
    half, y0, y1 = 0.158, -0.064, 0.064
    top = deck(p, CASE, half, y0, y1, (0.016, 0.026))
    # the lit plate lies in the case's own top face
    paint(p, CASE, [(GLOW, [(-0.1535, -0.0585), (0.1535, -0.0585), (0.1535, 0.0585), (-0.1535, 0.0585)])], view=UP, where=lambda c: c.z > 0.010)
    rows = [[1] * 14, [1] * 13 + [2, 1], [1.5] + [1] * 12 + [1.5, 1], [1.75] + [1] * 11 + [2.25, 1], [2.25] + [1] * 10 + [1.75, 1, 1],
            [1.25, 1.25, 1.25, 6.25, 1, 1, 1, 1, 1, 1]]
    accents = {(0, 0), (3, 12)}
    _keys(p, rows, -0.152, 0.057, top, lambda r, k, u: ACCENT if (r, k) in accents else KEYS, height=0.008)
    x, y = -0.152 + 15.0 * PITCH, 0.057 - 0.5 * PITCH
    lathe(p, STEEL, [(top(y) - 0.002, 0.0082), (top(y) + 0.011, 0.0082), (top(y) + 0.0125, 0.0068)], centre=(x, y), n=10)
    return p


@piece("KeyboardCompact")
def keyboard_compact():
    """A small two-tone board without function keys or arrows: pale letters, darker keys round them."""
    p = Prop("GO_Keyboard_Compact_01")
    top = deck(p, WHITE, 0.148, -0.053, 0.053, (0.016, 0.024))
    rows = [[1] * 13 + [2], [1.5] + [1] * 12 + [1.5], [1.75] + [1] * 11 + [2.25], [2.25] + [1] * 10 + [2.75], [1.25] * 3 + [6.25] + [1.25] * 4]
    last = [len(r) - 1 for r in rows]

    def colour(r, k, units):
        if (r, k) in ((0, 0), (2, last[2])):
            return "fabric_mustard"
        return "fabric_blue" if r and (k in (0, last[r]) or (r == 4 and units < 6)) else "horn_cream"

    _keys(p, rows, -7.5 * PITCH, 2.5 * PITCH, top, colour, height=0.008)
    return p


def _half_board(p, side):
    """One half of a split board about its own middle; side -1 is the left half, its thumb keys at its inner front corner."""
    outline = [(-0.062, -0.030), (0.020, -0.030), (0.030, -0.058), (0.066, -0.046), (0.062, 0.044), (0.020, 0.052), (-0.022, 0.050), (-0.062, 0.040)]
    outline = [(-side * x, y) for x, y in outline]
    prism(p, CASE, outline, 0.0, 0.014, bevel=0.002)
    lifts = (0.0, 0.0, 0.004, 0.009, 0.006, 0.002)
    for c, lift in enumerate(lifts):
        for r in range(4):
            colour = ACCENT if (c, r) == (0, 0) else KEYS
            key(p, colour, (-side * (-0.050 + 0.0185 * c), 0.0275 - 0.0185 * r + lift), (0.0165, 0.0165), lambda _y: 0.014, height=0.006)
    for c in range(2):
        key(p, ACCENT, (-side * (0.0375 + 0.0185 * c), -0.0445 + 0.005 * c), (0.0165, 0.0155), lambda _y: 0.014, height=0.006)


@piece("KeyboardSplit")
def keyboard_split():
    """A split board: two halves turned out and raised towards the middle, a lead between them."""
    p = Prop("GO_Keyboard_Split_01")
    for side in (-1, 1):
        with placed(p, move(side * 0.088, 0.0, 0.0), turn(-side * 9, "Z"), move(0, 0, 0.0085), turn(side * 7, "Y")):
            _half_board(p, side)
        with placed(p, move(side * 0.088, 0.0, 0.0), turn(-side * 9, "Z")):
            block(p, CASE, (-side * 0.050 - 0.006, -0.022, 0.0), (-side * 0.050 + 0.006, 0.026, 0.017))               # the foot under the raised side
    path = [(-0.036, 0.040, 0.020), (-0.022, 0.056, 0.008), (0.0, 0.062, 0.0032), (0.022, 0.056, 0.008), (0.036, 0.040, 0.020)]
    sweep(p, BLACK, path, 0.0032, n=6)
    return p


@piece("KeyboardTypewriter")
def keyboard_typewriter():
    """A retro board: round keys with pale rims on stepped rows, a wooden case and a bar across the back."""
    p = Prop("GO_Keyboard_Typewriter_01")
    wood = "wood_dark"
    block(p, wood, (-0.150, -0.072, 0.0), (0.150, 0.066, 0.016), cut=0.008)
    for r in range(4):
        z = 0.0175 + 0.006 * (3 - r)
        y = 0.032 - 0.0245 * r
        prism(p, CASE, chamfered(0, y + 0.006, 0.143, 0.0185, 0.003), 0.015, z + 0.0003 * r)
        for c in range(10 if r % 2 else 11):
            x = (c - (4.5 if r % 2 else 5)) * 0.0255
            round_key(p, "horn_cream", (x, y + 0.004), 0.0100, z - 0.001, z + 0.0075)
    lathe(p, "horn_cream", [(-0.062, 0.006), (0.062, 0.006)], centre=(-0.063, 0.0165), axis="x", n=6)
    lathe(p, STEEL, [(-0.140, 0.006), (0.140, 0.006)], centre=(0.060, 0.041), axis="x", n=8)
    for x in (-0.143, 0.143):
        lathe(p, BLACK, [(x - 0.007, 0.0095), (x + 0.007, 0.0095)], centre=(0.060, 0.041), axis="x", n=8)
        block(p, wood, (x - 0.004, 0.053, 0.014), (x + 0.004, 0.0655, 0.036))
    return p


# ===== Mice =========================================================================================================
OFFICE_MOUSE = [(-0.052, 0.018, 0.012), (-0.049, 0.025, 0.022), (-0.036, 0.030, 0.033), (-0.012, 0.031, 0.037), (0.018, 0.029, 0.032),
                (0.042, 0.027, 0.022), (0.050, 0.023, 0.014)]


def _seams(p, colour, y_back, y_front, half, seam=BLACK):
    """The split between two mouse buttons and the line behind them, as colour in the back of the body."""
    marks = [(seam, [(-0.0007, y_back), (0.0007, y_back), (0.0007, y_front), (-0.0007, y_front)]),
             (seam, [(-half, y_back - 0.0007), (half, y_back - 0.0007), (half, y_back + 0.0007), (-half, y_back + 0.0007)])]
    paint(p, colour, marks, view=UP)


def _wheel(p, y, z, radius=0.0105, tyre=BLACK, hub=None):
    lathe(p, tyre, [(-0.0034, radius * 0.9), (-0.002, radius), (0.002, radius), (0.0034, radius * 0.9)], centre=(y, z), axis="x", n=12)
    if hub:
        lathe(p, hub, [(-0.0012, radius + 0.0006), (0.0012, radius + 0.0006)], centre=(y, z), axis="x", n=12)


def office_mouse(p, body=GREY):
    hull(p, body, OFFICE_MOUSE, DOME)
    _seams(p, body, 0.006, 0.051, 0.031)
    _wheel(p, 0.026, 0.0215)


@piece("MouseOffice")
def mouse_office():
    """A plain wireless mouse: a low pebble, two buttons and a wheel."""
    p = Prop("GO_Mouse_Office_01")
    office_mouse(p)
    return p


@piece("MouseGaming")
def mouse_gaming():
    """A gaming mouse: a faceted back with side wings, a lit wheel and tail, two thumb buttons on the left."""
    p = Prop("GO_Mouse_Gaming_01")
    wedge = [(-0.94, 0.0), (-1.0, 0.24), (-0.74, 0.78), (-0.40, 1.0), (0.40, 1.0), (0.74, 0.78), (1.0, 0.24), (0.94, 0.0)]
    hull(p, CASE, [(-0.058, 0.019, 0.016), (-0.050, 0.030, 0.029), (-0.030, 0.034, 0.040), (-0.004, 0.030, 0.040), (0.022, 0.030, 0.032),
                   (0.050, 0.031, 0.022), (0.062, 0.024, 0.014)], wedge)
    tail = [(-0.011, -0.046), (0.0, -0.056), (0.011, -0.046), (0.006, -0.026), (-0.006, -0.026)]
    paint(p, CASE, [(GLOW, tail)], view=UP, where=lambda c: c.z > 0.014)
    _seams(p, CASE, 0.010, 0.063, 0.034)
    _wheel(p, 0.034, 0.0235, hub=GLOW)
    for x, y in ((-0.0290, -0.029), (-0.0282, -0.009)):
        with placed(p, move(x, y, 0.0215), turn(-24, "Y")):
            prism(p, ACCENT, chamfered(0, 0, 0.003, 0.0085, 0.001), -0.0035, 0.0035)
    for s in (-1, 1):
        prism(p, BLACK, [(s * 0.024, -0.044), (s * 0.039, -0.026), (s * 0.039, 0.006), (s * 0.029, 0.034), (s * 0.024, 0.034)], 0.0, 0.006, bevel=0.0015)
    return p


@piece("MouseVertical")
def mouse_vertical():
    """A vertical mouse for the right hand: it leans like a handshake, the thumb rest on the left, the buttons on the right face."""
    p = Prop("GO_Mouse_Vertical_01")
    lean = [(-0.95, 0.0), (-1.0, 0.10), (-0.58, 0.30), (-0.52, 0.72), (-0.38, 0.97), (-0.10, 1.0), (0.42, 0.62), (0.92, 0.20), (0.90, 0.0)]
    hull(p, GREY, [(-0.060, 0.026, 0.024), (-0.050, 0.034, 0.050), (-0.022, 0.0395, 0.075), (0.008, 0.0395, 0.0785), (0.036, 0.036, 0.064),
                   (0.054, 0.031, 0.042), (0.060, 0.026, 0.032)], lean)
    right = (0.72, 0.0, 0.69)
    marks = [(BLACK, [(0.004, 0.012), (0.0054, 0.012), (0.0054, 0.070), (0.004, 0.070)]),
             (BLACK, [(0.004, 0.0385), (0.062, 0.0305), (0.062, 0.0319), (0.004, 0.0399)])]
    paint(p, GREY, marks, view=right, where=lambda c: c.x > -0.002)
    with placed(p, move(0.0125, 0.033, 0.0355), turn(40, "Y")):
        lathe(p, GLOW, [(-0.003, 0.008), (0.003, 0.008)], axis="x", n=10)
    for y in (-0.008, 0.014):
        with placed(p, move(-0.0205, y, 0.041), turn(8, "Y")):
            prism(p, CASE, chamfered(0, 0, 0.0028, 0.009, 0.001), -0.0035, 0.0035)
    return p


@piece("MouseTrackball")
def mouse_trackball():
    """A trackball: a wide wedge with a big ball in a ring, a button each side of it and a wrist rest in front."""
    p = Prop("GO_Mouse_Trackball_01")
    outline = [(-0.058, -0.072), (0.058, -0.072), (0.066, -0.060), (0.062, 0.050), (0.050, 0.064), (-0.050, 0.064), (-0.062, 0.050), (-0.066, -0.060)]

    def top(y):
        return 0.016 + (y + 0.072) * 0.19

    small = lib.inset(outline, 0.005)
    skin(p, CASE, [[(x, y, 0.0) for x, y in lib.inset(outline, 0.002)], [(x, y, 0.003) for x, y in outline], [(x, y, top(y) - 0.005) for x, y in outline],
                   [(x, y, top(y)) for x, y in small]])
    flat = [(BLACK, [(-0.057, -0.0287), (0.057, -0.0287), (0.057, -0.0273), (-0.057, -0.0273)])]
    flat += [(BLACK, [(s * 0.0007 - 0.0007, y0), (s * 0.0007 + 0.0007, y0), (s * 0.0007 + 0.0007, y1), (s * 0.0007 - 0.0007, y1)]) for s, y0, y1 in
             ((0, -0.028, 0.0), (0, 0.030, 0.060))]
    paint(p, CASE, flat, view=UP, where=lambda c: c.z > 0.012)
    y = 0.016
    lathe(p, STEEL, [(top(y) - 0.010, 0.0315), (top(y) + 0.0045, 0.0315), (top(y) + 0.0075, 0.0285)], centre=(0, y), n=14)
    lathe(p, ACCENT, [(top(y) - 0.004, 0.0262), (top(y) + 0.008, 0.0264), (top(y) + 0.017, 0.0225), (top(y) + 0.0235, 0.0145), (top(y) + 0.0262, 0.004)],
          centre=(0, y), n=14)
    return p


# ===== Mats =========================================================================================================
def _mat(p, colour, edge, size, corner, thick=0.0035):
    """A soft mat with a stitched edge in another colour, in the surface."""
    w, d = size
    prism(p, edge, rrect(0, 0, w, d, corner), 0.0, thick, bevel=0.0008)
    paint(p, edge, [(colour, rrect(0, 0, w - 0.010, d - 0.010, corner - 0.004))], view=UP, where=lambda c: c.z > thick - 0.0003)


@piece("DeskMat")
def desk_mat():
    """A long desk mat with a mountain view printed across it and a mouse lying on the right."""
    p = Prop("GO_DeskMat_01")
    _mat(p, "navy", BLACK, (0.600, 0.300), 0.014)
    low = -0.145
    hills = [("fabric_blue", [(-0.295, low), (-0.060, low), (-0.175, 0.060)]), ("fabric_blue", [(-0.150, low), (0.190, low), (0.030, 0.095)]),
             ("siding_blue", [(-0.235, low), (0.050, low), (-0.090, -0.010)]), ("siding_blue", [(0.040, low), (0.290, low), (0.180, 0.010)])]
    paint(p, "navy", [("fabric_mustard", disc(0.030, 12, -0.195, 0.085))], view=UP)
    for k, (colour, outline) in enumerate(hills):
        paint(p, None, [(colour, outline)], view=UP, where=lambda c: abs(c.z - 0.0035) < 0.0002 and max(abs(c.x) - 0.293, abs(c.y) - 0.1452) < 0, level=2 + k)
    with placed(p, move(0.215, 0.010, 0.0033)):
        office_mouse(p, WHITE)
    return p


@piece("MousePad")
def mouse_pad():
    """A mouse pad with a soft wrist rest along the front."""
    p = Prop("GO_MousePad_01")
    _mat(p, "fabric_grey", BLACK, (0.220, 0.250), 0.014)
    rest = [(-0.072, 0.016), (-0.060, 0.030), (0.0, 0.026), (0.060, 0.030), (0.072, 0.016)]
    rings = []
    for x, half in rest:
        tall = 0.0185 if abs(x) < 0.07 else 0.009
        rings.append([(x, -0.092 + half * u, 0.003 + tall * v) for u, v in ((-0.85, 0.0), (-1.0, 0.35), (-0.6, 0.85), (0.0, 1.0), (0.6, 0.85), (1.0, 0.35), (0.85, 0.0))])
    skin(p, "fabric_blue", rings)
    return p
