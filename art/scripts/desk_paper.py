"""Cups and stationery (desk_gear.py builds them). Cup handles are on the right (+X); faces and name plates look at the front (-Y)."""


from decor_shapes import paint
from desk_kit import UP, Prop, cup, disc, handle, move, piece, placed, turn
from fresh_lib import block, chamfered, frame, lathe, prism, sweep

BLACK, DARK, RUBBER, STEEL, WHITE, PAPER = "black", "metal_dark", "rubber", "metal_galv", "paint_white", "paper"
COFFEE, BRASS, RED, WOOD = "dark_brown", "gold", "cloth_red", "wood_dark"
BLUE, PINK, PALE_BLUE = "truck_blue", "fabric_pink", "tile_blue"


@piece("TravelMug")
def travel_mug():
    """A steel travel mug: a tapered body with a rubber grip, a dark lid with a slider and a drinking hole."""
    p = Prop("GO_TravelMug_01")
    lathe(p, RUBBER, [(0.0, 0.0300), (0.002, 0.0320), (0.006, 0.0320)], n=18)
    lathe(p, BLUE, [(0.005, 0.0315), (0.008, 0.0330), (0.060, 0.0360)], n=18)
    lathe(p, RUBBER, [(0.058, 0.0352), (0.060, 0.0378), (0.104, 0.0402), (0.106, 0.0380)], n=18)
    lathe(p, BLUE, [(0.104, 0.0384), (0.164, 0.0418)], n=18)
    lathe(p, STEEL, [(0.1635, 0.0424), (0.170, 0.0424)], n=18)
    lathe(p, DARK, [(0.1695, 0.0432), (0.176, 0.0440), (0.187, 0.0430), (0.190, 0.0400)], n=18)
    paint(p, DARK, [(BLACK, chamfered(0, 0.004, 0.011, 0.020, 0.004))], view=UP, where=lambda c: c.z > 0.1895)
    block(p, RED, (-0.0075, 0.004, 0.1890), (0.0075, 0.018, 0.1945), cut=0.002)
    paint(p, DARK, [(BLACK, disc(0.0036, 8, 0.0, -0.028))], view=UP, where=lambda c: c.z > 0.1895)
    return p


def _ears(p, colour, inner, radius, z):
    for s in (-1, 1):
        with placed(p, turn(s * 34, "Z"), move(0, -radius + 0.0022, z)):
            p.loft_rings(colour, [[(u, v, h) for u, v in ((-0.0125 * k + s * 0.002 * (1 - k), -0.0026), (0.0125 * k + s * 0.002 * (1 - k), -0.0026),
                                                          (0.0125 * k + s * 0.002 * (1 - k), 0.0022), (-0.0125 * k + s * 0.002 * (1 - k), 0.0022))]
                                  for k, h in ((1.0, -0.004), (0.12, 0.022))])
            paint(p, colour, [(inner, [(-0.0065, 0.001), (0.0065, 0.001), (s * 0.0014, 0.0155)])], where=lambda c: c.y < -0.0025)


@piece("MugCat")
def mug_cat():
    """A cat mug: ears on the rim, a sleepy face on the front, a handle on the right, coffee inside."""
    p = Prop("GO_Mug_Cat_01")
    colour, r = "orange_cat", 0.043
    cup(p, colour, [(0.0, 0.034), (0.003, 0.038), (0.014, 0.0425), (0.050, r), (0.088, r)], n=20)
    lathe(p, COFFEE, [(0.066, r - 0.0038), (0.074, r - 0.0038)], n=20)
    marks = [(WHITE, [(-0.014, 0.022), (0.014, 0.022), (0.018, 0.031), (0.010, 0.041), (-0.010, 0.041), (-0.018, 0.031)])]
    for s in (-1, 1):
        for a, b in (((0.010, 0.049), (0.015, 0.0455)), ((0.015, 0.0455), (0.020, 0.0455)), ((0.020, 0.0455), (0.025, 0.049))):
            marks.append((BLACK, [(s * a[0], a[1]), (s * b[0], b[1]), (s * b[0], b[1] + 0.0028), (s * a[0], a[1] + 0.0028)]))
        for dz in (0.0, -0.006):
            marks.append((BLACK, [(s * 0.020, 0.035 + dz), (s * 0.033, 0.037 + dz * 1.5), (s * 0.033, 0.0384 + dz * 1.5), (s * 0.020, 0.0364 + dz)]))
        marks.append((BLACK, [(0.0, 0.0315), (s * 0.006, 0.0275), (s * 0.006, 0.0293), (0.0, 0.0335)]))
        marks.append(("rust", [(s * 0.008, 0.086), (s * 0.004, 0.086), (s * 0.005, 0.070), (s * 0.006, 0.070)]))
    marks += [("pink", [(-0.0045, 0.039), (0.0045, 0.039), (0.0, 0.0335)]), ("rust", [(-0.002, 0.086), (0.002, 0.086), (0.0005, 0.066), (-0.0005, 0.066)])]
    paint(p, colour, [(c, outline) for c, outline in marks if c == WHITE], where=lambda c: c.y < -0.02)
    paint(p, None, [(c, outline) for c, outline in marks if c != WHITE], where=lambda c: c.y < -0.02, level=2)
    _ears(p, colour, "pink", r, 0.088)
    path = [(r - 0.002, 0, 0.018), (r + 0.018, 0, 0.016), (r + 0.030, 0, 0.030), (r + 0.030, 0, 0.050), (r + 0.018, 0, 0.066), (r - 0.002, 0, 0.068)]
    sweep(p, colour, path, [0.0062] * 6, n=8)
    return p


@piece("MugTall")
def mug_tall():
    """A tall flared latte mug in two glazes with foam on the coffee."""
    p = Prop("GO_Mug_Tall_01")
    low, high = "tile_green", "cream"
    lathe(p, low, [(0.0, 0.0270), (0.003, 0.0300), (0.060, 0.0350)], n=18)
    profile = [(0.0590, 0.0350), (0.120, 0.0440), (0.120, 0.0400), (0.0640, 0.0320)]
    lathe(p, high, profile, n=18)
    lathe(p, COFFEE, [(0.098, 0.0374), (0.106, 0.0382)], n=18)
    heart = [(0.0, -0.022), (0.0, 0.008), (0.009, 0.016), (0.018, 0.008), (0.017, -0.002)]
    paint(p, COFFEE, [("linen", [(s * x, y) for x, y in heart]) for s in (-1, 1)], view=UP)
    handle(p, low, 0.0372, 0.030, 0.092, 0.030, 0.0052, low=0.0324)
    return p


@piece("Tumbler")
def tumbler():
    """A big insulated cup: a wide body on a narrow foot, a looped handle, a lid and a straw."""
    p = Prop("GO_Tumbler_01")
    colour = PINK
    lathe(p, colour, [(0.0, 0.0350), (0.003, 0.0375), (0.098, 0.0395), (0.116, 0.0490), (0.232, 0.0500)], n=18)
    lathe(p, STEEL, [(0.2315, 0.0506), (0.240, 0.0506)], n=18)
    lathe(p, WHITE, [(0.2395, 0.0500), (0.248, 0.0500), (0.252, 0.0460)], n=18)
    path = [(0.046, 0, 0.212), (0.076, 0, 0.214), (0.090, 0, 0.202), (0.092, 0, 0.150), (0.082, 0, 0.128), (0.046, 0, 0.124)]
    sweep(p, colour, path, 0.0075, n=8)
    lathe(p, WHITE, [(0.2515, 0.0105), (0.256, 0.0105)], centre=(0.012, -0.012), n=10)
    sweep(p, "clear_glass", [(0.012, -0.012, 0.250), (0.020, -0.016, 0.330)], 0.0042, n=8)
    return p


@piece("MugWarmer")
def mug_warmer():
    """A mug standing on a cup warmer: a round hot plate with a glowing edge, a switch tab in front."""
    p = Prop("GO_MugWarmer_01")
    lathe(p, RUBBER, [(0.0, 0.052), (0.004, 0.056), (0.011, 0.056)], n=20)
    lathe(p, "glow_amber", [(0.0108, 0.0545), (0.0140, 0.0545)], n=20)
    lathe(p, RUBBER, [(0.0138, 0.056), (0.0180, 0.056), (0.0205, 0.052)], n=20)
    prism(p, RUBBER, [(-0.018, -0.050), (0.018, -0.050), (0.018, -0.072), (0.012, -0.079), (-0.012, -0.079), (-0.018, -0.072)], 0.0, 0.0165, bevel=0.002)
    paint(p, RUBBER, [(WHITE, disc(0.0062, 10, 0.0, -0.066)), ("glow_green", disc(0.0036, 10, 0.0, -0.066))], view=UP, where=lambda c: c.y < -0.057 and c.z > 0.016)
    with placed(p, move(0, 0, 0.0200)):
        cup(p, "book_green", [(0.0, 0.033), (0.003, 0.037), (0.012, 0.0395), (0.090, 0.0405)], n=18)
        lathe(p, COFFEE, [(0.066, 0.0360), (0.076, 0.0360)], n=18)
        handle(p, "book_green", 0.0400, 0.020, 0.072, 0.028)
    return p


# ===== Stationery ===================================================================================================
@piece("Nameplate")
def nameplate():
    """A desk name plate: a wooden wedge with a blank brass plate for a name."""
    p = Prop("GO_Nameplate_01")
    prism(p, WOOD, [(-0.030, 0.0), (0.030, 0.0), (0.014, 0.058), (0.004, 0.058)], -0.128, 0.128, bevel=0.003, plane="x")
    tilt = 30.37                                                     # degrees from upright: the slope of the front, 34 mm back over 58 mm
    with placed(p, move(0, -0.013, 0.029), turn(-tilt, "X")):
        prism(p, BRASS, chamfered(0, 0, 0.114, 0.0225, 0.004), -0.0022, 0.0015, bevel=0.0006, plane="y")
        for x in (-0.106, 0.106):
            lathe(p, STEEL, [(-0.0018, 0.0026), (-0.0034, 0.0018)], centre=(x, 0), axis="y", n=6)
    return p


@piece("StickyNotes")
def sticky_notes():
    """Three pads of sticky notes, one on another, the top sheet curling and a few lines written on it."""
    p = Prop("GO_StickyNotes_01")
    for k, (colour, angle, x, tall) in enumerate(((PALE_BLUE, 4, 0.0, 0.012), (PINK, -9, 0.003, 0.010), ("lemon", 7, -0.002, 0.009))):
        z = (0.0, 0.0118, 0.0216)[k]
        with placed(p, move(x, 0.002 * k, z), turn(angle, "Z")):
            p.box(colour, (0, 0, tall / 2), (0.076, 0.076, tall))
            if k == 2:
                rows = [[(u, v, tall + h) for u in (-0.0375, 0.0375)] for v, h in ((0.0375, 0.0006), (0.0, 0.0012), (-0.022, 0.0042), (-0.0370, 0.0120))]
                p.quads(colour, rows, thick=0.0004, facing=UP)
                lines = [(BLACK, [(-0.026, v), (-0.026 + w, v), (-0.026 + w, v + 0.0026), (-0.026, v + 0.0026)]) for v, w in ((0.018, 0.050), (0.007, 0.042), (-0.004, 0.047))]
                paint(p, colour, lines, view=UP, where=lambda c, top=tall: c.z > top + 0.0003)
    return p


def _pen(p, colour, foot, lean, tall, tip=BLACK):
    x, y, z = foot
    with placed(p, move(x, y, z), turn(lean[0], "X"), turn(lean[1], "Y")):
        lathe(p, colour, [(0.0, 0.0038), (tall - 0.012, 0.0042)], n=7)
        lathe(p, tip, [(tall - 0.0125, 0.0036), (tall, 0.0030)], n=7)


@piece("DeskOrganizer")
def desk_organizer():
    """A desk organizer: a tall pocket of pens, a slot of cards, a tray of note paper and an open bin of clips."""
    p = Prop("GO_DeskOrganizer_01")
    colour, t = "office_dark", 0.003
    w, d = 0.105, 0.055
    block(p, colour, (-w, -d, 0.0), (w, d, t))
    wall = 0.0008
    block(p, colour, (-w, d - t, t - wall), (w, d, 0.096))                                              # back
    for x, high in ((-w, 0.096), (w - t, 0.096)):
        prism(p, colour, [(-d, t - wall), (d - t + wall, t - wall), (d - t + wall, high), (0.004, high), (-d, 0.040)], x, x + t, plane="x")
    block(p, colour, (-w + t - wall, -d, t - wall), (w - t + wall, -d + t, 0.040))                         # front
    block(p, colour, (-w + t - wall, 0.004, t - wall), (w - t + wall, 0.007, 0.078))                       # the wall between front and back
    block(p, colour, (-0.032, 0.007 - wall, t - wall), (-0.029, d - t + wall, 0.078))
    block(p, colour, (0.012, -d + t - wall, t - wall), (0.015, 0.004 + wall, 0.040))
    pens = ((RED, -0.090, 0.020, 5, -4, 0.140), (BLUE, -0.074, 0.036, -6, 3, 0.146), ("fabric_mustard", -0.056, 0.022, 4, 5, 0.136), (BLACK, -0.044, 0.038, -4, -4, 0.143))
    for pen, x, y, lean_x, lean_y, tall in pens:
        _pen(p, pen, (x, y, t - 0.0005), (lean_x, lean_y), tall, STEEL)
    for k, (paper, tall) in enumerate(((PAPER, 0.092), (PALE_BLUE, 0.100), (PINK, 0.088), (PAPER, 0.097))):
        y = 0.014 + 0.0092 * k
        block(p, paper, (-0.022, y, t - 0.0005), (0.094, y + 0.004, tall + 0.014))
    block(p, "lemon", (-0.094, -0.049, t - 0.0005), (0.004, -0.002, 0.034))
    for k in range(9):
        x, y = 0.030 + 0.0155 * (k % 5) + 0.006 * (k // 5), -0.034 + 0.016 * (k // 5) + 0.003 * (k % 2)
        with placed(p, move(x, y, 0.0112 + 0.0006 * (k % 3)), turn(38 * k, "Z"), turn(14, "X")):
            path = [(-0.010, -0.003, 0), (0.009, -0.003, 0), (0.011, 0, 0), (0.009, 0.003, 0), (-0.007, 0.003, 0)]
            sweep(p, STEEL, path, 0.0011, n=3)
    block(p, STEEL, (0.016, -0.0515, t - 0.0005), (0.1015, 0.0035, 0.0105))                               # the clips under those on top
    return p


@piece("CardHolder")
def card_holder():
    """A business card holder: a stack of blank cards leaning in a small metal cradle."""
    p = Prop("GO_CardHolder_01")
    prism(p, STEEL, [(-0.023, 0.0), (0.023, 0.0), (0.023, 0.004), (-0.017, 0.004), (-0.017, 0.016), (-0.023, 0.016)], -0.050, 0.050, bevel=0.001, plane="x")
    with placed(p, move(0, 0.0015, 0.003), turn(-16, "X")):
        prism(p, STEEL, chamfered(0, 0.021, 0.050, 0.022, 0.006), 0.0, 0.003, plane="y")
    front, thick, foot, top = -0.0172, 0.0191, 0.0035, 0.0530                                       # the cards' feet stand behind the lip
    lean = 0.2867 * (top - foot)                                                                     # 16 degrees back, each card upright on its edge
    prism(p, PAPER, [(front, foot), (front + thick, foot), (front + thick + lean, top), (front + lean, top)], -0.0445, 0.0445, plane="x")
    marks = [(BLUE, [(-0.036, 0.008), (-0.022, 0.008), (-0.022, 0.022), (-0.036, 0.022)])]
    marks += [("fur_grey", [(-0.014, z), (-0.014 + wide, z), (-0.014 + wide, z + 0.0028), (-0.014, z + 0.0028)]) for z, wide in ((0.036, 0.046), (0.028, 0.030))]
    paint(p, PAPER, [(c, [(u, v + 0.0095) for u, v in outline]) for c, outline in marks])
    return p


@piece("FileSorter")
def file_sorter():
    """A file sorter: a wire-thin steel rack with four dividers and folders standing in it."""
    p = Prop("GO_FileSorter_01")
    block(p, DARK, (-0.115, -0.085, 0.0), (0.115, 0.085, 0.006), cut=0.002)
    for k in range(5):
        y = -0.078 + 0.039 * k
        high = 0.090 + 0.022 * k
        outer = [(-0.105, 0.005), (0.105, 0.005), (0.105, high - 0.015), (0.090, high), (-0.090, high), (-0.105, high - 0.015)]
        inner = [(-0.098, 0.012), (0.098, 0.012), (0.098, high - 0.018), (0.087, high - 0.007), (-0.087, high - 0.007), (-0.098, high - 0.018)]
        frame(p, DARK, outer, inner, y - 0.002, y + 0.002, plane="y")
    folders = (("fabric_mustard", 0.000, 0.168, -0.070), (PALE_BLUE, 0.012, 0.176, 0.000), ("cloth_red", -0.010, 0.190, 0.060), ("fabric_green", 0.006, 0.206, -0.020))
    for k, (colour, x, high, tab) in enumerate(folders):
        y = -0.0585 + 0.039 * k
        block(p, PAPER, (x - 0.098, y - 0.004, 0.0055), (x + 0.098, y + 0.004, high - 0.006))
        for side, top in ((-1, high - 0.010), (1, high)):
            lo = y + side * 0.0058
            block(p, colour, (x - 0.101, lo - 0.001 - 0.0009, 0.0055), (x + 0.101, lo + 0.001 + 0.0009, top))
        block(p, colour, (x + tab - 0.022, y + 0.0039, high - 0.001), (x + tab + 0.022, y + 0.0077, high + 0.011))
    return p


@piece("PenStand")
def pen_stand():
    """A fountain pen standing in a holder on a dark stone base with a small brass plate."""
    p = Prop("GO_PenStand_01")
    block(p, BLACK, (-0.065, -0.040, 0.0), (0.065, 0.040, 0.018), cut=0.005)
    paint(p, BLACK, [(BRASS, chamfered(0.0, -0.024, 0.030, 0.007, 0.001))], view=UP, where=lambda c: c.z > 0.0175)
    with placed(p, move(0.0, 0.010, 0.016), turn(-22, "X"), turn(16, "Y")):
        lathe(p, BRASS, [(-0.002, 0.0085), (0.010, 0.0065), (0.034, 0.0092), (0.036, 0.0080)], n=12)
        lathe(p, "book_red", [(0.030, 0.0050), (0.050, 0.0062), (0.118, 0.0062)], n=10)
        lathe(p, BRASS, [(0.1175, 0.0066), (0.1215, 0.0066)], n=10)
        lathe(p, "book_red", [(0.1210, 0.0062), (0.158, 0.0050), (0.164, 0.0025)], n=10)
    return p


@piece("HolePunch")
def hole_punch():
    """A two-hole punch. Paper goes in at the back, under the axle; the lever comes forward over the base that catches the dots."""
    p = Prop("GO_HolePunch_01")
    block(p, RUBBER, (-0.060, -0.052, 0.0), (0.060, 0.045, 0.014), cut=0.005)
    block(p, STEEL, (-0.052, -0.046, 0.0135), (0.052, 0.040, 0.0165))
    for s in (-1, 1):
        prism(p, STEEL, [(-0.014, 0.015), (0.010, 0.015), (0.010, 0.0215), (0.038, 0.0215), (0.038, 0.034), (0.030, 0.044), (0.016, 0.044), (-0.014, 0.024)], *sorted((s * 0.0455, s * 0.0485)), plane="x")
        lathe(p, DARK, [(0.0290, 0.0045), (0.040, 0.0045)], centre=(s * 0.0350, 0.022), n=8)
    block(p, DARK, (-0.0460, 0.0140, 0.0220), (0.0460, 0.0300, 0.0300), cut=0.002)                   # the guide the punches slide in; the paper's slot is under it
    lathe(p, DARK, [(-0.051, 0.004), (0.051, 0.004)], centre=(0.029, 0.038), axis="x", n=8)
    lever = [(0.036, 0.034), (0.036, 0.046), (0.006, 0.054), (-0.040, 0.070), (-0.060, 0.072), (-0.064, 0.067), (-0.040, 0.060), (-0.020, 0.038), (0.004, 0.036)]
    prism(p, RED, lever, -0.044, 0.044, bevel=0.002, plane="x")
    return p
