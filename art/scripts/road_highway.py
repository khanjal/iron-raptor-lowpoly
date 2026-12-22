"""Highway furniture of the roadside theme: route markers, exit, gantry, guide and service signs, mile markers, guard rail ends,
cable rail, history plaque, call box, animal signs and the arrow board trailer. Faces look along -Y, origin mid-base.
Brief: docs/assets/briefs/roadside.md (H).

Parts (each builder's docstring names its swatches)
  post signs      U-channel post from the floor, sheet in front of it held by two bolts, markings cut into the face (fresh_signs.py)
  big signs       two posts, sheet in front with a bolt per post and height
  RS_OverheadSign_01  two round columns on bolted base plates, box truss, two panels hung in front of it, walk, rail, lamps
  guard rail ends     the W beam and posts of GR_GuardRail_01 (fresh_barriers.py), joining on their +X end
  RS_CallBox_01   post, hollow box with a hinged Door, handset and keys inside, solar panel on the post's head
  RS_ArrowBoard_01    trailer on two wheels with tongue and four jacks, battery box with solar panel, mast, folding Board with lamps
"""

from math import cos, radians, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

import appliance_kit as kit
import fresh_barriers as barriers
import fresh_inlay as inlay
import fresh_lib as lib
import fresh_signs as signs
import road_lib as road
from road_signs import face_plate, star

POST, SHEET, BOLT = "office_grey", "metal_galv", "metal_dark"
WHITE, BLACK, RED, BLUE, GREEN, YELLOW = "label_white", "black", "label_red", "label_blue", "tractor_green", "paint_yellow"
FOOT = 2.1                                    # the lower edge of a post sign


def _post(p, x, top, scale=1.0):
    """A U-channel post behind a sheet at x (scale widens it for a big sign)."""
    lib.prism(p, POST, [(x + u * scale, v * scale) for u, v in signs._CHANNEL], 0.0, top)


def _bolts(p, x, heights):
    for z in heights:
        lib.lathe(p, BOLT, [(-0.014, 0.014), (-0.003, 0.014)], centre=(x, z), axis="y", n=6)


def _sheet(p, outline, base, marks):
    inlay.slab(p, base, outline, inlay.plane((0, -signs.THICK, 0), (1, 0, 0), (0, 0, 1)), signs.THICK, marks, back_colour=SHEET)


def _wide_sign(name, outline, base, marks, posts, heights, top):
    """A broad sheet on two posts."""
    p = kit.prop(name)
    for x in posts:
        _post(p, x, top, 1.5)
        _bolts(p, x, heights)
    _sheet(p, outline, base, marks)
    return p


def _rounded(x0, x1, z0, z1, r=0.04):
    return kit.rrect(x0, x1, z0, z1, r, seg=1)


def _bordered(x0, x1, z0, z1, color, under, edge=0.03, width=0.025):
    """A border line just inside a sheet, as two marks."""
    return [(color, _rounded(x0 + edge, x1 - edge, z0 + edge, z1 - edge)),
            (under, _rounded(x0 + edge + width, x1 - edge - width, z0 + edge + width, z1 - edge - width, 0.025))]


def _arrow(cx, cz, length, shaft, head, heading):
    """A straight arrow about (cx, cz) pointing at `heading` degrees from +x."""
    half, neck = length / 2, length / 2 - head * 0.75
    pts = [(-half, -shaft / 2), (neck, -shaft / 2), (neck, -head / 2), (half, 0), (neck, head / 2), (neck, shaft / 2), (-half, shaft / 2)]
    c, s = cos(radians(heading)), sin(radians(heading))
    return [(cx + u * c - v * s, cz + u * s + v * c) for u, v in pts]


# ===== route markers ============================================================================================
def _national_outline(cu, cv, s):
    """The national route shield, 1 unit wide: scalloped head, sides that curve down to a point."""
    half = [(0.0, -0.5), (0.17, -0.43), (0.33, -0.33), (0.45, -0.17), (0.49, 0.02), (0.45, 0.17), (0.43, 0.27), (0.5, 0.37),
            (0.4, 0.46), (0.26, 0.43), (0.13, 0.48)]
    pts = half + [(0.0, 0.46)] + [(-u, v) for u, v in half[:0:-1]]
    return [(cu + u * s, cv + v * s) for u, v in pts]


def _national_marks(cu, cv, s, number):
    """White edge, red head with a white line under it, blue field and a white number."""
    inner = lib.inset(_national_outline(cu, cv, s), 0.045 * s)
    head = inlay.clip(inner, (cu - s, cv + 0.19 * s), (cu + s, cv + s))
    field = inlay.clip(inner, (cu - s, cv - s), (cu + s, cv + 0.155 * s))
    return [(RED, head), (BLUE, field)] + road.block_marks(WHITE, BLUE, number, cu, cv - 0.24 * s, 0.34 * s)


def _us_outline(cu, cv, s):
    """The white shield of the older numbered highways, about 1 unit wide."""
    half = [(0.0, -0.45), (0.2, -0.41), (0.34, -0.3), (0.39, -0.15), (0.35, 0.02), (0.32, 0.16), (0.36, 0.27), (0.43, 0.34),
            (0.3, 0.44), (0.16, 0.39)]
    pts = half + [(0.0, 0.45)] + [(-u, v) for u, v in half[:0:-1]]
    return [(cu + u * s, cv + v * s) for u, v in pts]


def _us_marks(cu, cv, s, number):
    return [(WHITE, _us_outline(cu, cv, s))] + road.block_marks(BLACK, WHITE, number, cu, cv - 0.21 * s, 0.42 * s)


def national_marker():
    """The national route shield on a post, cut to its outline.

    Paint sections (swatch -> name):
    office_grey -> Post
    metal_dark -> Bolts
    metal_galv -> Sheet back
    label_white -> Edge and number
    label_red -> Shield head
    label_blue -> Shield field
    """
    cz = FOOT + 0.34
    return signs.sheet_on_post("RS_RouteMarker_01", _national_outline(0, cz, 0.68), WHITE, _national_marks(0, cz, 0.68, "40"),
                               cz + 0.22, (cz - 0.19, cz + 0.17))


def white_marker():
    """A white shield with a number on a black square.

    Paint sections (swatch -> name):
    office_grey -> Post
    metal_dark -> Bolts
    metal_galv -> Sheet back
    black -> Square and number
    label_white -> Shield
    """
    cz = FOOT + 0.33
    return signs.sheet_on_post("RS_RouteMarker_02", _rounded(-0.33, 0.33, FOOT, FOOT + 0.66), BLACK,
                               _us_marks(0, cz, 0.7, "66"), FOOT + 0.61, (FOOT + 0.07, FOOT + 0.57))


def square_marker():
    """A plain square route marker with a border line and a number.

    Paint sections (swatch -> name):
    office_grey -> Post
    metal_dark -> Bolts
    metal_galv -> Sheet back
    label_white -> Face
    black -> Border and number
    """
    cz = FOOT + 0.31
    marks = _bordered(-0.31, 0.31, FOOT, FOOT + 0.62, BLACK, WHITE) + road.block_marks(BLACK, WHITE, "17", 0.0, cz - 0.14, 0.3)
    return signs.sheet_on_post("RS_RouteMarker_03", _rounded(-0.31, 0.31, FOOT, FOOT + 0.62), WHITE, marks, FOOT + 0.57,
                               (FOOT + 0.085, FOOT + 0.54))


def junction_marker():
    """Two shields side by side on one post, an arrow plate under each.

    Paint sections (swatch -> name):
    office_grey -> Post
    metal_dark -> Bolts and rails
    metal_galv -> Sheet backs
    label_white -> Edges and arrow plates
    label_red -> Shield head
    label_blue -> Shield field
    black -> Square and arrows
    """
    p = kit.prop("RS_RouteMarker_04")
    top = FOOT + 0.72
    _post(p, 0.0, top + 0.27)
    for z in (FOOT + 0.29, top + 0.23):
        kit.block(p, BOLT, (-0.52, -0.002, z - 0.025), (0.52, 0.02, z + 0.025), r=0.006, bev=0.004, axis="x")
    _sheet(p, _national_outline(-0.33, top, 0.6), WHITE, _national_marks(-0.33, top, 0.6, "40"))
    _sheet(p, _rounded(0.03, 0.63, top - 0.3, top + 0.3), BLACK, _us_marks(0.33, top, 0.62, "66"))
    for x, heading in ((-0.33, 180), (0.33, 0)):
        _sheet(p, _rounded(x - 0.23, x + 0.23, FOOT, FOOT + 0.32), WHITE, [(BLACK, _arrow(x, FOOT + 0.16, 0.34, 0.07, 0.19, heading))])
        _bolts(p, x, (FOOT + 0.29, top + 0.23))
    return p


# ===== big green and blue signs =================================================================================
def exit_sign():
    """An exit sign on two posts: EXIT, its number and an arrow up to the right.

    Paint sections (swatch -> name):
    office_grey -> Posts
    metal_dark -> Bolts
    metal_galv -> Sheet back
    tractor_green -> Sign face
    label_white -> Border and lettering
    """
    z0, z1 = FOOT, FOOT + 0.95
    marks = _bordered(-0.9, 0.9, z0, z1, WHITE, GREEN) + road.block_marks(WHITE, GREEN, "EXIT", -0.14, z0 + 0.51, 0.3)
    marks += road.block_marks(WHITE, GREEN, "42", -0.14, z0 + 0.12, 0.3)
    marks.append((WHITE, _arrow(0.6, z0 + 0.45, 0.42, 0.09, 0.24, 55)))
    return _wide_sign("RS_ExitSign_01", _rounded(-0.9, 0.9, z0, z1, 0.06), GREEN, marks, (-0.65, 0.65), (z0 + 0.09, z1 - 0.09), z1 - 0.04)


def guide_sign():
    """A green guide sign: three places as gray lines with their distances.

    Paint sections (swatch -> name):
    office_grey -> Posts
    metal_dark -> Bolts
    metal_galv -> Sheet back
    tractor_green -> Sign face
    label_white -> Border and distances
    paper -> Place lines
    """
    z0, z1 = FOOT, FOOT + 1.4
    marks = _bordered(-1.6, 1.6, z0, z1, WHITE, GREEN, 0.04, 0.035)
    for z, words, miles in ((z0 + 0.98, (0.85, 0.4), "12"), (z0 + 0.58, (1.35,), "37"), (z0 + 0.18, (0.55, 0.75), "105")):
        x = -1.38
        for length in words:
            marks.append(("paper", _rounded(x, x + length, z + 0.04, z + 0.21, 0.03)))
            x += length + 0.13
        marks += road.block_marks(WHITE, GREEN, miles, 1.38 - road.block_width(miles, 0.25) / 2, z, 0.25)
    return _wide_sign("RS_GuideSign_01", _rounded(-1.6, 1.6, z0, z1, 0.08), GREEN, marks, (-1.1, 1.1), (z0 + 0.12, z1 - 0.12), z1 - 0.05)


def _pump_marks(cx, cz):
    def at(*points):
        return [(cx + u, cz + v) for u, v in points]

    return [(BLACK, at((-0.15, -0.18), (0.06, -0.18), (0.06, 0.18), (-0.15, 0.18))),
            (WHITE, at((-0.11, 0.03), (0.02, 0.03), (0.02, 0.14), (-0.11, 0.14))),
            (BLACK, at((-0.18, -0.21), (0.09, -0.21), (0.09, -0.181), (-0.18, -0.181))),
            (BLACK, at((0.061, -0.02), (0.11, -0.02), (0.11, -0.13), (0.18, -0.13), (0.18, 0.11), (0.1, 0.19), (0.08, 0.16),
                       (0.14, 0.09), (0.14, -0.09), (0.11, -0.09), (0.11, 0.02), (0.061, 0.02)))]


def _meal_marks(cx, cz):
    def at(*points):
        return [(cx + u, cz + v) for u, v in points]

    fork = at((-0.12, -0.19), (-0.07, -0.19), (-0.07, -0.01), (-0.03, 0.03), (-0.03, 0.19), (-0.055, 0.19), (-0.055, 0.06),
              (-0.082, 0.06), (-0.082, 0.19), (-0.108, 0.19), (-0.108, 0.06), (-0.135, 0.06), (-0.135, 0.19), (-0.16, 0.19),
              (-0.16, 0.03), (-0.12, -0.01))
    knife = at((0.06, -0.19), (0.11, -0.19), (0.11, -0.02), (0.14, -0.02), (0.14, 0.1), (0.11, 0.17), (0.06, 0.19))
    return [(BLACK, fork), (BLACK, knife)]


def _bed_marks(cx, cz):
    def at(*points):
        return [(cx + u, cz + v) for u, v in points]

    frame = at((-0.19, -0.15), (-0.15, -0.15), (-0.15, -0.08), (0.15, -0.08), (0.15, -0.15), (0.19, -0.15), (0.19, 0.02),
               (-0.15, 0.02), (-0.15, 0.15), (-0.19, 0.15))
    sleeper = at((-0.02, 0.035), (0.19, 0.035), (0.19, 0.07), (0.14, 0.11), (-0.02, 0.11))
    return [(BLACK, frame), (BLACK, sleeper), (BLACK, inlay.regular(10, 0.045, cx - 0.085, cz + 0.075))]


def service_sign():
    """A blue services sign: fuel, food and lodging pictograms on white squares.

    Paint sections (swatch -> name):
    office_grey -> Posts
    metal_dark -> Bolts
    metal_galv -> Sheet back
    label_blue -> Sign face
    label_white -> Picture squares
    black -> Pictograms
    """
    z0, z1 = FOOT, FOOT + 0.68
    marks = []
    for x, pictogram in ((-0.6, _pump_marks), (0.0, _meal_marks), (0.6, _bed_marks)):
        marks.append((WHITE, _rounded(x - 0.26, x + 0.26, z0 + 0.08, z1 - 0.08, 0.05)))
        marks += pictogram(x, z0 + 0.34)
    return _wide_sign("RS_ServiceSign_01", _rounded(-0.95, 0.95, z0, z1, 0.06), BLUE, marks, (-0.62, 0.62), (z0 + 0.042, z1 - 0.042),
                      z1 - 0.02)


# ===== overhead gantry ==========================================================================================
def _rod(p, color, a, b, radius, n=6):
    lib.sweep(p, color, [a, b], radius, n=n)


def _gantry_column(p, x):
    kit.block(p, "concrete", (x - 0.45, -0.45, 0.0), (x + 0.45, 0.45, 0.22), r=0.08, bev=0.04, axis="z")
    kit.block(p, BOLT, (x - 0.33, -0.33, 0.2), (x + 0.33, 0.33, 0.27), r=0.05, bev=0.015, axis="z")
    for dx in (-0.24, 0.24):
        for dy in (-0.24, 0.24):
            lib.lathe(p, "hair_grey", [(0.26, 0.04), (0.33, 0.04)], centre=(x + dx, dy), n=6)
    lib.lathe(p, POST, [(0.25, 0.2), (7.35, 0.16)], centre=(x, 0.0), n=10)
    lib.lathe(p, POST, [(7.33, 0.19), (7.4, 0.15)], centre=(x, 0.0), n=10)


def _truss(p):
    """Four chords between the columns, with posts and zigzags on the front, back, top and foot."""
    xs = [-5.3 + 10.6 * i / 8 for i in range(9)]
    ys, zs = (-0.15, 0.15), (6.0, 7.05)
    for y in ys:
        for z in zs:
            _rod(p, POST, (-5.3, y, z), (5.3, y, z), 0.07)
    for i, x in enumerate(xs[1:-1], 1):
        for y in ys:
            _rod(p, POST, (x, y, zs[0]), (x, y, zs[1]), 0.035, 4)
        for z in zs:
            _rod(p, POST, (x, ys[0], z), (x, ys[1], z), 0.035, 4)
    for i, (a, b) in enumerate(zip(xs, xs[1:])):
        low, high = (zs[0], zs[1]) if i % 2 == 0 else (zs[1], zs[0])
        _rod(p, POST, (a, ys[1], low), (b, ys[1], high), 0.03, 4)
        _rod(p, POST, (a, ys[0 if i % 2 == 0 else 1], zs[1]), (b, ys[1 if i % 2 == 0 else 0], zs[1]), 0.03, 4)


def _exit_panel(p, cx, number, arrows):
    """A green panel with a white border, gray-white bars standing for the places, a number and down arrows."""
    x0, x1, z0, z1 = cx - 2.25, cx + 2.25, 5.75, 7.35
    marks = _bordered(x0, x1, z0, z1, WHITE, GREEN, 0.06, 0.05)
    marks += [("paper", _rounded(cx - 1.95, cx + 0.45, 6.95, 7.17, 0.05)), ("paper", _rounded(cx - 1.95, cx - 0.35, 6.58, 6.78, 0.05))]
    marks += road.block_marks(WHITE, GREEN, number, cx + 1.3, 6.68, 0.45)
    marks += [(WHITE, _arrow(cx + dx, 6.2, 0.46, 0.14, 0.34, -90)) for dx in arrows]
    face_plate(p, GREEN, _rounded(x0, x1, z0, z1, 0.1), marks, -0.43, thick=0.06)


def overhead_sign():
    """A gantry over two lanes: two green panels hung on a tube truss with a walk, rail and lamps under them; 5.3 m clear.

    Paint sections (swatch -> name):
    concrete -> Footings
    metal_dark -> Base plates
    hair_grey -> Anchor bolts
    office_grey -> Columns and truss
    tractor_green -> Sign faces
    label_white -> Borders and arrows
    paper -> Place lines
    grey_suit -> Walk and rail
    black_b -> Lamps
    glow_amber -> Lamp lenses
    """
    p = kit.prop("RS_OverheadSign_01")
    for x in (-5.3, 5.3):
        _gantry_column(p, x)
    _truss(p)
    _exit_panel(p, -2.55, "14", (-0.9, 0.9))
    _exit_panel(p, 2.55, "15", (0.0,))
    for x in (-4.5, -2.9, -1.0, 1.0, 2.9, 4.5):
        for z in (6.0, 7.05):
            _rod(p, POST, (x, -0.15, z), (x, -0.4, z), 0.04, 4)
    kit.block(p, "grey_suit", (-5.2, -0.95, 5.6), (5.2, -0.37, 5.66), r=0.012, bev=0.008, axis="x")
    for x in (-5.1, -3.4, -1.7, 0.0, 1.7, 3.4, 5.1):
        _rod(p, POST, (x, -0.15, 6.0), (x, -0.42, 5.63), 0.035, 4)
        _rod(p, "grey_suit", (x, -0.91, 5.62), (x, -0.91, 5.9), 0.025, 4)
    _rod(p, "grey_suit", (-5.12, -0.91, 5.88), (5.12, -0.91, 5.88), 0.025, 4)
    for x in (-3.9, -1.3, 1.3, 3.9):
        lib.sweep(p, "black_b", [(x, -0.9, 5.62), (x, -1.07, 5.53), (x, -1.14, 5.56)], 0.025, n=4)
        lib.sweep(p, "black_b", [(x, -1.18, 5.46), (x, -1.07, 5.65)], [0.07, 0.12], n=6)
        lib.sweep(p, "glow_amber", [(x, -1.074, 5.643), (x, -1.06, 5.667)], 0.095, n=6)
    return p


# ===== mile markers =============================================================================================
def steel_mile_marker():
    """A green steel mile marker with its figures one over another.

    Paint sections (swatch -> name):
    office_grey -> Post
    metal_dark -> Bolts
    metal_galv -> Sheet back
    tractor_green -> Sign face
    label_white -> Border and figures
    """
    z0, z1 = 0.65, 1.4
    marks = _bordered(-0.125, 0.125, z0, z1, WHITE, GREEN, 0.012, 0.012)
    for i, ch in enumerate("147"):
        marks += road.block_marks(WHITE, GREEN, ch, 0.0, z1 - 0.23 - i * 0.215, 0.17)
    return signs.sheet_on_post("RS_MileMarker_01", _rounded(-0.125, 0.125, z0, z1, 0.02), GREEN, marks, z1 - 0.03,
                               (z0 + 0.04, z1 - 0.04))


def stone_mile_marker():
    """An old milestone with a round head and figures cut into its face.

    Paint sections (swatch -> name):
    rock -> Stone
    shadow -> Cut figures
    concrete -> Base stone
    """
    p = kit.prop("RS_MileMarker_02")
    kit.block(p, "concrete", (-0.19, -0.14, 0.0), (0.19, 0.14, 0.09), r=0.04, bev=0.025, axis="z")
    head = [(0.165 * cos(radians(a)), 0.62 + 0.175 * sin(radians(a))) for a in range(0, 181, 20)]
    outline = [(-0.165, 0.07), (0.165, 0.07)] + head
    marks = road.block_marks("shadow", "rock", "12", 0.0, 0.42, 0.18) + [("shadow", road.rect(-0.1, 0.33, 0.1, 0.355))]
    face_plate(p, "rock", outline, marks, -0.105, thick=0.21)
    return p


# ===== guard rail ends and cable rail ===========================================================================
_HALF = 0.95                   # half an end piece; the rail's own posts stand this far from a joint, so ours stands at x = 0


def _w_ring(x, back, down=0.0):
    """The rail's W section at x, moved `back` in y and lowered by `down`."""
    outer = [(barriers._VALLEY - d + back, 0.44 + h - down) for d, h in barriers._WAVE]
    ring = outer + [(y + 0.006, z) for y, z in outer[::-1]]
    return [(x, y, z) for y, z in ring]


def _back(path, x):
    """How far the beam along `path` (x, offset) has moved back at x."""
    for (x0, b0), (x1, b1) in zip(path, path[1:]):
        if x1 <= x <= x0:
            return b0 + (b1 - b0) * (x0 - x) / (x0 - x1)
    return path[-1][1] if x < path[-1][0] else path[0][1]


def _rail_post(p, x, path):
    """One of the rail's I posts, its spacer block shaped to the back of the beam, and the bolt through the beam."""
    valley = barriers._VALLEY
    move = _back(path, x)
    front, rear, web, half = valley + 0.16 + move, valley + 0.26 + move, 0.008, 0.05
    outline = [(x - half, front), (x + half, front), (x + half, front + 0.012), (x + web, front + 0.012), (x + web, rear - 0.012),
               (x + half, rear - 0.012), (x + half, rear), (x - half, rear), (x - half, rear - 0.012), (x - web, rear - 0.012),
               (x - web, front + 0.012), (x - half, front + 0.012)]
    lib.prism(p, SHEET, outline, 0.0, 0.738)
    lo, hi = x - 0.07, x + 0.07
    along = [lo] + sorted(node for node, _ in path if lo < node < hi) + [hi]
    face = [(u, valley + 0.0055 + _back(path, u)) for u in along]
    lib.prism(p, "wood_dark", face + [(hi, front + 0.002), (lo, front + 0.002)], 0.452, 0.728)
    lib.lathe(p, BOLT, [(valley - 0.016 + move, 0.022), (valley + 0.006 + move, 0.022)], centre=(x, 0.595), axis="y", n=8)


def flared_end():
    """A flared terminal: the beam curls away from the road into a round nose; joins GR_GuardRail_01 on its +X end.

    Paint sections (swatch -> name):
    metal_galv -> Beam and posts
    wood_dark -> Spacer blocks
    metal_dark -> Bolts
    paint_yellow -> Nose
    black -> Nose stripes
    """
    p = kit.prop("RS_GuardRailEnd_01")
    path = ((_HALF, 0.0), (0.0, 0.0), (-0.25, 0.02), (-0.48, 0.07), (-0.68, 0.16), (-0.84, 0.27))
    lib.skin(p, SHEET, [_w_ring(x, back) for x, back in path])
    _rail_post(p, 0.0, path)
    _rail_post(p, -0.55, path)
    cx, cy = -0.87, barriers._VALLEY + 0.27 - 0.035
    lib.lathe(p, YELLOW, [(0.415, 0.06), (0.44, 0.085), (0.75, 0.085), (0.775, 0.06)], centre=(cx, cy), n=12)
    for z in (0.5, 0.63):
        lib.lathe(p, BLACK, [(z, 0.089), (z + 0.06, 0.089)], centre=(cx, cy), n=12)
    return p


def impact_end():
    """An impact head: a striped steel box on the beam's end; joins GR_GuardRail_01 on its +X end.

    Paint sections (swatch -> name):
    metal_galv -> Beam and posts
    wood_dark -> Spacer blocks
    metal_dark -> Bolts and collar
    paint_yellow -> Impact head
    black -> Head stripes
    """
    p = kit.prop("RS_GuardRailEnd_02")
    path = ((_HALF, 0.0), (-0.7, 0.0))
    lib.skin(p, SHEET, [_w_ring(x, back) for x, back in path])
    _rail_post(p, 0.0, path)
    _rail_post(p, -0.55, path)
    y = barriers._VALLEY - 0.035
    kit.block(p, BOLT, (-0.74, y - 0.07, 0.43), (-0.66, y + 0.07, 0.752), r=0.01, bev=0.006, axis="x")
    kit.block(p, YELLOW, (-0.95, y - 0.17, 0.35), (-0.72, y + 0.17, 0.75), r=0.04, bev=0.02, axis="x")
    lo, hi = (y - 0.145, 0.375), (y + 0.145, 0.725)
    stripes = [(BLACK, poly) for poly in inlay.stripes(lo, hi, 0.075)]
    road.card(p, YELLOW, road.rect(lo[0] - 0.006, lo[1] - 0.006, hi[0] + 0.006, hi[1] + 0.006), stripes,
              lambda u, v: (-0.956, u, v), (-1, 0, 0), (0.012, 0, 0))
    return p


def cable_rail():
    """A wire-rope guard rail: three cables stapled to timber posts.

    Paint sections (swatch -> name):
    wood_dark -> Posts
    wood_light -> Post tops
    metal_galv -> Cables
    metal_dark -> Cable clips
    """
    p = kit.prop("RS_CableRail_01")
    for x in (-barriers._PITCH / 4, barriers._PITCH / 4):
        kit.block(p, "wood_dark", (x - 0.075, -0.07, 0.0), (x + 0.075, 0.08, 0.82), r=0.02, bev=0.01, axis="z")
        kit.block(p, "wood_light", (x - 0.065, -0.06, 0.81), (x + 0.065, 0.07, 0.85), r=0.02, bev=0.015, axis="z")
        for z in (0.44, 0.59, 0.74):
            kit.block(p, BOLT, (x - 0.022, -0.1, z - 0.022), (x + 0.022, -0.065, z + 0.022), r=0.006, bev=0.004)
    half = barriers._PITCH / 2
    for z in (0.44, 0.59, 0.74):
        lib.sweep(p, SHEET, [(-half, -0.083, z), (half, -0.083, z)], 0.014, n=6)
    return p


# ===== plaque, call box, animal signs ===========================================================================
def history_marker():
    """A cast bronze plaque on a post: a crest over a title and lines of text.

    Paint sections (swatch -> name):
    concrete -> Footing
    metal_dark -> Post
    gold -> Rim and lettering
    rust_dark -> Plaque
    """
    p = kit.prop("RS_HistoryMarker_01")
    road.rounded_slab(p, "concrete", road.circle(0, 0, 0.17, 10), "z", 0.0, 0.08, 0.025)
    lib.lathe(p, BOLT, [(0.06, 0.055), (1.265, 0.047)], n=10)
    kit.block(p, BOLT, (-0.06, -0.026, 1.25), (0.06, 0.036, 1.32), r=0.012, bev=0.008)
    crest = [(-0.52, 1.28), (0.52, 1.28), (0.52, 1.92), (0.2, 1.93), (0.13, 2.05), (0.0, 2.1), (-0.13, 2.05), (-0.2, 1.93),
             (-0.52, 1.92)]
    marks = [("gold", star(0.0, 1.96, 0.085, 0.037)), ("gold", road.rect(-0.38, 1.76, 0.38, 1.85))]
    marks += [("gold", road.rect(-0.43, z, x1, z + 0.035)) for z, x1 in ((1.66, 0.43), (1.58, 0.36), (1.5, 0.43), (1.42, 0.12))]
    kit.skin(p, [kit.ring("y", y, crest) for y in (-0.03, 0.04)], "gold")
    face_plate(p, "rust_dark", lib.inset(crest, 0.035), marks, -0.042, thick=0.02)
    return p


def _curly_cord(p, controls, turns=9, per_turn=6):
    """A coiled handset cord sagging along the curve through four control points."""
    count = turns * per_turn
    line = road.bezier(*controls, n=count)
    points = [line[0]]
    for i in range(1, count):
        way = (line[i + 1] - line[i - 1]).normalized()
        side = way.orthogonal().normalized()
        angle = tau * i / per_turn
        points.append(line[i] + (side * cos(angle) + way.cross(side) * sin(angle)) * 0.011)
    lib.sweep(p, BLACK, points + [line[-1]], 0.005, n=4)


def call_box():
    """A highway call box: a handset on its hook and a call button behind a hinged door, a phone sign and a solar panel above.

    Paint sections (swatch -> name):
    concrete -> Footing
    office_grey -> Post
    paint_yellow -> Box and door
    paint_white -> Box inside
    black -> Handset and cord
    label_red -> Call button
    label_blue -> Phone sign
    label_white -> Phone picture
    navy -> Solar panel
    metal_galv -> Panel frame and plate
    metal_dark -> Latch and hook
    """
    p = kit.prop("RS_CallBox_01")
    road.rounded_slab(p, "concrete", road.circle(0, 0, 0.2, 10), "z", 0.0, 0.1, 0.03)
    lib.lathe(p, POST, [(0.08, 0.06), (1.12, 0.055)], n=10)
    lib.lathe(p, POST, [(1.66, 0.045), (2.45, 0.038)], n=10)
    outline = _rounded(-0.19, 0.19, 1.1, 1.68, 0.05)
    hole = _rounded(-0.15, 0.15, 1.15, 1.63, 0.03)
    kit.shell(p, YELLOW, "paint_white", outline, hole, -0.14, 0.12, 0.06)
    road.pill(p, BLACK, (0.065, 0.0, 1.335), (0.065, 0.0, 1.565), 0.022)
    for z in (1.345, 1.555):
        kit.block(p, BLACK, (0.028, -0.035, z - 0.032), (0.102, 0.012, z + 0.032), r=0.012, bev=0.008)
    kit.block(p, BOLT, (0.035, 0.012, 1.44), (0.095, 0.062, 1.475), r=0.006, bev=0.004)
    _curly_cord(p, ((0.065, -0.012, 1.315), (0.07, -0.05, 1.13), (-0.02, -0.02, 1.14), (-0.045, 0.062, 1.24)))
    kit.block(p, BOLT, (-0.065, 0.048, 1.22), (-0.025, 0.062, 1.26), r=0.006, bev=0.003)
    kit.block(p, SHEET, (-0.125, 0.046, 1.39), (-0.035, 0.062, 1.52), r=0.01, bev=0.005)
    lib.lathe(p, RED, [(0.02, 0.022), (0.03, 0.029), (0.048, 0.029)], centre=(-0.08, 1.455), axis="y", n=10)
    pivot = (-0.17, -0.155, 1.39)
    with p.part("Door", pivot=pivot, axis="z", limit=-105):
        kit.block(p, YELLOW, (-0.17, -0.17, 1.13), (0.17, -0.141, 1.65), r=0.03, bev=0.008)
        kit.barrel(p, YELLOW, "z", pivot, 1.19, 1.59, 0.015)
        kit.block(p, BOLT, (0.1, -0.19, 1.36), (0.135, -0.168, 1.44), r=0.008, bev=0.004)
    kit.knuckles(p, BOLT, "z", pivot, (1.19, 1.59), 0.015, (0, 1, 0), 0.02)
    marks = [(WHITE, _rounded(-0.15, 0.15, 1.84, 2.14, 0.03)),
             (BLUE, [(-0.11, 1.96), (-0.04, 1.89), (0.02, 1.9), (0.11, 1.99), (0.12, 2.06), (0.06, 2.11), (0.02, 2.06),
                     (0.05, 2.03), (-0.01, 1.96), (-0.05, 1.99), (-0.09, 1.95)])]
    face_plate(p, BLUE, _rounded(-0.18, 0.18, 1.81, 2.17, 0.04), marks, -0.06, thick=0.025)
    tilt = [(-0.17, 2.41), (0.13, 2.56), (0.15, 2.53), (-0.15, 2.38)]
    for color, x0, x1, grow in (("navy", -0.17, 0.17, 0.0), (SHEET, -0.2, -0.165, 0.008), (SHEET, 0.165, 0.2, 0.008)):
        ring = [(y, z + grow * (1 if i < 2 else -1)) for i, (y, z) in enumerate(tilt)]
        lib.prism(p, color, ring, x0, x1, plane="x")
    return p


def _animal_sign(name, figure):
    """A yellow warning diamond with a black edge line and an animal."""
    half = 0.76 / 2 ** 0.5
    cz = FOOT + half

    def diamond(size):
        return [(0.0, cz - size), (size, cz), (0.0, cz + size), (-size, cz)]

    marks = [(BLACK, diamond(half - 0.022)), (YELLOW, diamond(half - 0.048))]
    marks += [(color, [(u, cz + v) for u, v in poly]) for color, poly in figure]
    return signs.sheet_on_post(name, diamond(half), YELLOW, marks, cz + half - 0.07, (cz - 0.4, cz + 0.37))


def deer_sign():
    """A warning diamond with a leaping deer.

    Paint sections (swatch -> name):
    office_grey -> Post
    metal_dark -> Bolts
    metal_galv -> Sheet back
    paint_yellow -> Sign face
    black -> Border and deer
    """
    deer = [(-0.25, -0.02), (-0.27, 0.05), (-0.21, 0.02), (-0.06, 0.02), (0.04, 0.07), (0.08, 0.15), (0.065, 0.22), (0.02, 0.27),
            (0.035, 0.29), (0.08, 0.25), (0.065, 0.32), (0.095, 0.32), (0.11, 0.24), (0.14, 0.29), (0.165, 0.28), (0.135, 0.21),
            (0.17, 0.2), (0.25, 0.15), (0.235, 0.12), (0.17, 0.12), (0.15, 0.07), (0.14, 0.0), (0.22, -0.02), (0.25, -0.12),
            (0.215, -0.13), (0.19, -0.055), (0.09, -0.06), (0.02, -0.08), (-0.1, -0.09), (-0.13, -0.16), (-0.24, -0.23),
            (-0.265, -0.2), (-0.18, -0.13), (-0.19, -0.06)]
    return _animal_sign("RS_AnimalSign_01", [(BLACK, deer)])


def cow_sign():
    """A warning diamond with a cow seen from the side.

    Paint sections (swatch -> name):
    office_grey -> Post
    metal_dark -> Bolts
    metal_galv -> Sheet back
    paint_yellow -> Sign face
    black -> Border and cow
    """
    cow = [(-0.23, 0.1), (-0.19, 0.12), (0.07, 0.11), (0.12, 0.15), (0.13, 0.2), (0.155, 0.16), (0.19, 0.16), (0.215, 0.2),
           (0.22, 0.14), (0.27, 0.05), (0.25, 0.02), (0.18, 0.04), (0.14, -0.04), (0.11, -0.07), (0.115, -0.21), (0.07, -0.21),
           (0.06, -0.09), (0.035, -0.09), (0.025, -0.21), (-0.015, -0.21), (-0.01, -0.08), (-0.07, -0.085), (-0.085, -0.12),
           (-0.11, -0.09), (-0.13, -0.085), (-0.135, -0.21), (-0.18, -0.21), (-0.18, -0.07), (-0.2, -0.05), (-0.215, -0.21),
           (-0.255, -0.21), (-0.235, 0.0), (-0.255, -0.1), (-0.275, -0.09), (-0.255, 0.07)]
    return _animal_sign("RS_AnimalSign_02", [(BLACK, cow)])


# ===== arrow board trailer ======================================================================================
def _wheel(p, x):
    lib.lathe(p, "rubber", [(x - 0.11, 0.25), (x - 0.09, 0.31), (x + 0.09, 0.31), (x + 0.11, 0.25)], centre=(0.1, 0.31), axis="x", n=14)
    lib.lathe(p, SHEET, [(x - 0.125, 0.1), (x - 0.1, 0.17), (x + 0.1, 0.17), (x + 0.125, 0.1)], centre=(0.1, 0.31), axis="x", n=10)


def _chassis(p):
    """Frame, axle, wheels with fenders, tongue with a coupler, four jacks, battery box and solar panel."""
    for x in (-0.55, 0.55):
        kit.block(p, YELLOW, (x - 0.05, -0.5, 0.44), (x + 0.05, 0.85, 0.54), r=0.012, bev=0.008)
        _rod(p, YELLOW, (x, -0.47, 0.49), (0.0, -1.15, 0.49), 0.055, 4)
    for y in (-0.47, 0.1, 0.82):
        kit.block(p, YELLOW, (-0.55, y - 0.04, 0.45), (0.55, y + 0.04, 0.53), r=0.012, bev=0.008, axis="x")
    _rod(p, BOLT, (-0.82, 0.1, 0.31), (0.82, 0.1, 0.31), 0.035)
    for x in (-0.55, 0.55):
        _rod(p, BOLT, (x, 0.1, 0.31), (x, 0.1, 0.46), 0.04, 4)
    for x in (-0.8, 0.8):
        _wheel(p, x)
        fender = [(0.1 + 0.39 * cos(radians(a)), 0.31 + 0.39 * sin(radians(a))) for a in range(25, 156, 26)]
        lib.sweep(p, YELLOW, [(x, y, z) for y, z in fender], 0.04, n=4)
        for side in (-0.04, 0.04):
            lib.sweep(p, YELLOW, [(x + side, y, z) for y, z in fender], 0.025, n=4)
        _rod(p, YELLOW, (x * 0.68, 0.1, 0.5), (x, 0.1, 0.7), 0.03, 4)
    kit.block(p, BOLT, (-0.07, -1.28, 0.45), (0.07, -1.12, 0.54), r=0.02, bev=0.012)
    lib.lathe(p, BOLT, [(0.53, 0.05), (0.57, 0.035)], centre=(0.0, -1.23), n=8)
    for x, y in ((-0.62, -0.47), (0.62, -0.47), (-0.62, 0.82), (0.62, 0.82)):
        out = 1 if x > 0 else -1
        lo, hi = sorted((x - out * 0.045, x + out * 0.12))
        kit.block(p, BOLT, (lo, y - 0.045, 0.45), (hi, y + 0.045, 0.53), r=0.01, bev=0.006)
        end = x + 0.08 * out
        lib.lathe(p, SHEET, [(0.02, 0.03), (0.6, 0.03)], centre=(end, y), n=6)
        lib.lathe(p, BOLT, [(0.0, 0.11), (0.04, 0.09)], centre=(end, y), n=8)
        _rod(p, BOLT, (end, y, 0.6), (end + 0.09 * out, y, 0.6), 0.012, 4)
    kit.block(p, "office_grey", (-0.48, 0.32, 0.52), (0.48, 0.82, 0.95), r=0.05, bev=0.02)
    face_plate(p, "office_dark", _rounded(-0.38, 0.38, 0.6, 0.86, 0.03), [(BLACK, road.rect(0.2, 0.7, 0.3, 0.76))], 0.308, thick=0.02)
    for x in (-0.3, 0.3):
        _rod(p, POST, (x, 0.57, 0.93), (x, 0.57, 1.1), 0.03, 6)
    tilt = [(0.2, 1.02), (0.98, 1.24), (0.99, 1.2), (0.21, 0.98)]
    lib.prism(p, SHEET, tilt, -0.66, 0.66, plane="x")
    cells = [(0.23, 1.04), (0.94, 1.24), (0.945, 1.225), (0.235, 1.025)]
    for i in range(3):
        lib.prism(p, "navy", cells, -0.62 + i * 0.42, -0.22 + i * 0.42, plane="x")


def arrow_board():
    """A trailer arrow board: amber lamps in an arrow on a black board that folds back on its mast.

    Paint sections (swatch -> name):
    paint_yellow -> Trailer frame
    metal_dark -> Axle and jacks
    rubber -> Tires
    metal_galv -> Hubs and panel frame
    office_grey -> Battery box
    office_dark -> Box door
    black -> Latch
    navy -> Solar cells
    black_b -> Board
    hair_grey -> Lamp hoods
    glow_amber -> Lit lamps
    """
    p = kit.prop("RS_ArrowBoard_01")
    _chassis(p)
    hinge = (0.0, -0.1, 1.76)
    lib.lathe(p, POST, [(0.5, 0.075), (1.7201, 0.065)], centre=(0.0, -0.1), n=8)
    kit.block(p, BOLT, (-0.1, -0.2, 0.44), (0.1, 0.0, 0.52), r=0.02, bev=0.012)
    _rod(p, POST, (0.0, -0.1, 1.25), (0.0, -0.45, 0.5), 0.035)
    kit.knuckles(p, BOLT, "x", hinge, (-0.45, 0.45), 0.04, (0, 0, -1), 0.07, length=0.07)
    _rod(p, POST, (-0.52, -0.1, 1.66), (0.52, -0.1, 1.66), 0.045)
    with p.part("Board", pivot=hinge, axis="x", limit=-90):
        kit.barrel(p, BOLT, "x", hinge, -0.45, 0.45, 0.04)
        for x in (-0.3, 0.3):
            _rod(p, BOLT, (x, -0.1, 1.78), (x, -0.1, 1.9), 0.035, 4)
        kit.block(p, "black_b", (-1.2, -0.16, 1.85), (1.2, -0.07, 3.0), r=0.08, bev=0.02)
        lamps = [(-0.9 + 0.3 * i, 2.425) for i in range(7)] + [(0.6, 2.71), (0.6, 2.14), (0.33, 2.86), (0.33, 1.99)]
        for x, z in lamps:
            lib.lathe(p, "hair_grey", [(-0.19, 0.11), (-0.155, 0.11)], centre=(x, z), axis="y", n=8)
            lib.lathe(p, "glow_amber", [(-0.205, 0.075), (-0.188, 0.085)], centre=(x, z), axis="y", n=8)
    return p


MODELS = {"RS_RouteMarker_01": national_marker, "RS_RouteMarker_02": white_marker, "RS_RouteMarker_03": square_marker,
          "RS_RouteMarker_04": junction_marker, "RS_ExitSign_01": exit_sign, "RS_OverheadSign_01": overhead_sign,
          "RS_GuideSign_01": guide_sign, "RS_ServiceSign_01": service_sign, "RS_MileMarker_01": steel_mile_marker,
          "RS_MileMarker_02": stone_mile_marker, "RS_GuardRailEnd_01": flared_end, "RS_GuardRailEnd_02": impact_end,
          "RS_CableRail_01": cable_rail, "RS_HistoryMarker_01": history_marker, "RS_CallBox_01": call_box,
          "RS_AnimalSign_01": deer_sign, "RS_AnimalSign_02": cow_sign, "RS_ArrowBoard_01": arrow_board}


if __name__ == "__main__":
    lib.run(MODELS, "Roadside")
