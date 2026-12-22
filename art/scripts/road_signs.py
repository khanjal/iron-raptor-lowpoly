"""Billboards, price signs, neon signs and big roadside signs of the roadside theme. Faces look along -Y, origin mid-base (neon signs:
the mount's middle, back at y = 0). Brief: docs/assets/briefs/roadside.md (H).

Parts (each builder's docstring names its swatches)
  RS_Billboard_01  footing, column, torque beam; two faces in a V (15 degrees) joined at five stations by struts and diagonals;
                   uprights and rails behind each face; catwalk, rail and lamps per face; ladder to a landing, second ladder to the walk
  RS_Billboard_02  three timber posts, poster board in a frame, back braces to foot blocks, plank walk on arms, lattice skirt, ladder
  RS_Billboard_03  the same skeleton, bare planks with torn paper, curled strips, one board broken off, one brace broken
  RS_Billboard_04  two steel posts on footings, small picture board, back struts, two gooseneck lamps
  RS_PriceSign_01..03  posts or brick base, cabinets with painted faces on both sides
  RS_NeonSign_01..06   wall spacers, cut backing plate, bent glass tubes on stand-offs, electrode boots, transformer box and cable
  RS_RoadsideSign_01..02  two masts through blank panels, star burst, arrow with bulbs / lit bar
"""
from math import cos, pi, radians, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector

import appliance_kit as kit
import fresh_inlay as inlay
import fresh_lib as lib
import road_lib as road

STEEL, DARK, DECK = "metal_dark", "office_dark", "metal_galv"
LAMP = "black_b"
WIDTH, FOOT, TOP = 14.6, 7.6, 11.87
NEAR, FAR = 0.14, 2.05                                # how far each face stands from the middle at its two ends (15 degrees apart)
STATIONS = (1.2, 4.25, 7.3, 10.35, 13.4)              # symmetric, so that both faces have an upright at the same x


class Face:
    """One side of the V: u runs along the face as its viewer sees it, `out` is how far in front of the back of the panel."""

    def __init__(self, side):
        ends = [Vector((-WIDTH / 2, side * NEAR, 0)), Vector((WIDTH / 2, side * FAR, 0))]
        start, end = ends if side < 0 else ends[::-1]
        self.start, self.along = start, (end - start).normalized()
        self.out = self.along.cross(Vector((0, 0, 1)))

    def at(self, u, z, out=0.0):
        return self.start + self.along * u + self.out * out + Vector((0, 0, z))


def _bar(p, colour, a, b, radius, n=6):
    lib.sweep(p, colour, [a, b], radius, n=n)


def _picture(p, face):
    """A sunset over hills and a road running into them, in flat shapes."""
    rise = FOOT + 0.22

    def poly(*points):
        return [(u, rise + v) for u, v in points]

    sun = [(9.4 + 1.05 * cos(pi * k / 10), 1.75 + 1.05 * sin(pi * k / 10)) for k in range(11)]
    marks = [("food_orange", poly((0, 1.4), (14.16, 1.4), (14.16, 2.75), (0, 2.75))),
             ("paint_yellow", poly((0, 1.4), (14.16, 1.4), (14.16, 2.0), (0, 2.0))),
             ("lamp_shade", poly(*sun)),
             ("grape_purple", poly((0, 0.8), (0, 2.15), (2.1, 2.75), (3.9, 1.85), (5.6, 2.45), (7.6, 1.55), (10.9, 1.6),
                                   (12.4, 2.3), (14.16, 1.9), (14.16, 0.8))),
             ("rust_dark", poly((0, 0), (14.16, 0), (14.16, 1.45), (11.2, 1.2), (8.6, 1.62), (5.4, 1.05), (2.6, 1.5), (0, 1.1))),
             ("shingle", poly((2.2, 0), (7.4, 0), (8.85, 1.55), (8.45, 1.55))),
             ("golden", poly((4.72, 0.06), (5.02, 0.06), (5.9, 0.5), (5.72, 0.5))),
             ("golden", poly((6.35, 0.7), (6.53, 0.7), (7.12, 1.0), (7.0, 1.0))),
             ("golden", poly((7.45, 1.14), (7.57, 1.14), (8.0, 1.36), (7.92, 1.36)))]
    # trunk and arms of a cactus in the foreground
    cactus = [(11.9, 0.15), (12.3, 0.15), (12.3, 1.05), (12.75, 1.05), (12.75, 1.85), (12.5, 1.85), (12.5, 1.35), (12.3, 1.35),
              (12.3, 2.3), (11.9, 2.3), (11.9, 1.6), (11.65, 1.6), (11.65, 2.05), (11.4, 2.05), (11.4, 1.3), (11.9, 1.3)]
    marks.append(("pine", poly(*cactus)))
    picture = [(u + 0.22, rise + v) for u, v in ((-0.03, -0.03), (14.19, -0.03), (14.19, 3.83), (-0.03, 3.83))]
    marks = [(colour, [(u + 0.22, v) for u, v in outline]) for colour, outline in marks]
    road.card(p, "tile_blue", picture, marks, lambda u, v: face.at(u, v, 0.1), face.out, tuple(face.out * -0.05))
    border = kit.rrect(0.0, WIDTH, FOOT, TOP, 0.03, seg=1)
    hole = kit.rrect(0.24, WIDTH - 0.24, FOOT + 0.24, TOP - 0.24, 0.001, seg=1)
    rings = [[face.at(u, z, out) for u, z in outline] for outline, out in ((border, 0.0), (border, 0.13), (hole, 0.13), (hole, 0.0))]
    kit.skin(p, rings, "label_white", loop=True)
    road.card(p, "alien_dark", road.rect(0.05, FOOT + 0.05, WIDTH - 0.05, TOP - 0.05), [], lambda u, v: face.at(u, v, 0.055), face.out,
              tuple(face.out * -0.05))


def _catwalk(p, face, gate=False):
    """The maintenance walk under one face, with its railing and the lamps; `gate` leaves the rail open where the ladder arrives."""
    deck = FOOT - 0.14
    outline = [(face.at(u, 0, out)) for u, out in ((0.1, -0.02), (WIDTH - 0.1, -0.02), (WIDTH - 0.1, 0.45), (0.1, 0.45))]
    kit.skin(p, [[Vector((c.x, c.y, z)) for c in outline] for z in (deck - 0.05, deck)], DECK)
    posts = [0.15 + i * (WIDTH - 0.3) / 6 for i in range(7)]
    runs = [(0.13, WIDTH - 0.13)]
    if gate:
        posts = posts[:3] + [WIDTH / 2 - 0.4, WIDTH / 2 + 0.4] + posts[4:]
        runs = [(0.13, WIDTH / 2 - 0.4), (WIDTH / 2 + 0.4, WIDTH - 0.13)]
    for u in posts:
        _bar(p, "grey_suit", face.at(u, deck - 0.02, 0.42), face.at(u, deck + 0.95, 0.42), 0.025, n=4)
    for z in (deck + 0.5, deck + 0.95):
        for u0, u1 in runs:
            _bar(p, "grey_suit", face.at(u0, z, 0.42), face.at(u1, z, 0.42), 0.025, n=4)
    for u in ((3.6, WIDTH - 3.6) if gate else (2.4, WIDTH / 2, WIDTH - 2.4)):     # none where the ladder comes up
        neck = face.at(u, deck - 0.12, 0.7)
        lib.sweep(p, LAMP, [face.at(u, deck - 0.04, 0.34), face.at(u, deck - 0.16, 0.5), neck], 0.035, n=4)
        head = face.at(u, deck - 0.05, 0.76)
        _bar(p, LAMP, neck, head, 0.05, n=4)
        look = (face.at(u, FOOT + 1.2, 0.12) - head).normalized()
        lib.sweep(p, LAMP, [head - look * 0.1, head + look * 0.14], [0.09, 0.17], n=6)
        lib.sweep(p, "glow_amber", [head + look * 0.12, head + look * 0.165], 0.135, n=6)


def _frame_behind(p, face):
    """Uprights and two rails up the back of a face."""
    deck = FOOT - 0.14
    for u in STATIONS:
        _bar(p, DARK, face.at(u, deck - 0.35, -0.04), face.at(u, TOP - 0.25, -0.04), 0.075, n=4)
        _bar(p, DARK, face.at(u, deck - 0.32, 0.3), face.at(u, deck - 0.03, 0.3), 0.05, n=4)
    for z in (FOOT + 0.9, TOP - 0.9):
        _bar(p, DARK, face.at(0.5, z, -0.06), face.at(WIDTH - 0.5, z, -0.06), 0.06, n=4)


def _cross_frames(p, near, far):
    """At each station: a strut on the beam and one higher up from face to face, a post on the beam and two diagonals."""
    deck = FOOT - 0.14
    for u in STATIONS:
        a, b = near.at(u, 0, -0.04), far.at(WIDTH - u, 0, -0.04)
        low, high = deck - 0.3, TOP - 0.9
        _bar(p, DARK, near.at(u, low, 0.31), far.at(WIDTH - u, low, 0.31), 0.06, n=4)
        _bar(p, DARK, Vector((a.x, a.y, high)), Vector((b.x, b.y, high)), 0.06, n=4)
        _bar(p, DARK, Vector((a.x, 0.0, low)), Vector((a.x, 0.0, high)), 0.05, n=4)
        _bar(p, DARK, Vector((a.x, a.y, FOOT + 1.9)), Vector((b.x, b.y, high)), 0.04, n=4)


def _ladder(p, y, z0, z1):
    """Two stiles and their rungs in the plane at y."""
    for x in (-0.24, 0.24):
        _bar(p, "office_grey", (x, y, z0), (x, y, z1), 0.03, n=4)
    rungs = int((z1 - z0 - 0.2) / 0.42) + 1
    for i in range(rungs):
        z = z0 + 0.2 + i * 0.42
        _bar(p, "office_grey", (-0.25, y, z), (0.25, y, z), 0.018, n=4)


def _column(p):
    """Footing, column, bolts, beam, the ladder to a landing and the short ladder up to the front walk."""
    road.rounded_slab(p, "concrete", kit.rrect(-0.85, 0.85, -0.85, 0.85, 0.15, seg=1), "z", 0.0, 0.3, 0.06)
    lib.lathe(p, STEEL, [(0.28, 0.68), (0.36, 0.68)], n=12)
    for k in range(8):
        a = tau * k / 8
        lib.lathe(p, "hair_grey", [(0.35, 0.055), (0.44, 0.055)], centre=(0.56 * cos(a), 0.56 * sin(a)), n=4)
    lib.lathe(p, STEEL, [(0.34, 0.42), (0.7, 0.4), (7.1, 0.34)], n=12)
    kit.block(p, STEEL, (-6.3, -0.25, 6.85), (6.3, 0.25, 7.25), r=0.05, bev=0.02, axis="x")
    lib.lathe(p, STEEL, [(6.8, 0.45), (6.9, 0.45)], n=12)
    _ladder(p, -0.55, 0.35, 6.7)
    for x in (-0.24, 0.24):
        for z in (1.6, 4.0, 6.4):
            _bar(p, "office_grey", (x, -0.56, z), (x, -0.3, z), 0.025, n=4)
    kit.block(p, DECK, (-0.45, -1.62, 6.55), (0.45, -0.3, 6.62), r=0.02, bev=0.01, axis="z")
    _bar(p, DARK, (0.0, -0.3, 6.2), (0.0, -1.3, 6.57), 0.05, n=4)
    _ladder(p, -1.59, 6.55, 8.45)


def billboard():
    """A bulletin on one steel column: two faces in a V, a catwalk and lamps.

    Paint sections (swatch -> name):
    concrete -> Footing
    metal_dark -> Column and beam
    hair_grey -> Anchor bolts
    office_grey -> Ladder
    office_dark -> Face braces
    metal_galv -> Catwalk deck
    grey_suit -> Railing
    black_b -> Lamps
    glow_amber -> Lamp lenses
    label_white -> Face border
    alien_dark -> Face backing
    tile_blue -> Sky
    food_orange -> Sunset band
    paint_yellow -> Horizon band
    lamp_shade -> Sun
    grape_purple -> Mountains
    rust_dark -> Ground
    shingle -> Road
    golden -> Road markings
    pine -> Cactus
    """
    p = kit.prop("RS_Billboard_01")
    _column(p)
    near, far = Face(-1), Face(1)
    for face in (near, far):
        _picture(p, face)
        _frame_behind(p, face)
        _catwalk(p, face, gate=face is near)
    _cross_frames(p, near, far)
    p.emit("light", "Face", (0, -1.4, 7.5), color="#ffe6b0", energy=20)
    return p


# ===== shared by the signs ======================================================================================
def face_plate(p, base, outline, marks, y, side=-1, thick=0.02):
    """A painted plate whose face is at y looking to -Y (side -1) or +Y (side 1).

    u runs to the right of whoever looks at that face, so writing given once reads from either side: never mirror it. On the back an
    outline or a picture that must lie where the front's does (a lopsided panel, an arrow) needs its u negated by the caller."""
    road.card(p, base, outline, marks, lambda u, v: (-side * u, y, v), (0, side, 0), (0, -side * thick, 0))


def star(cu, cv, outer, inner, points=5):
    step = pi / points
    return [(cu + (inner if k % 2 else outer) * sin(k * step), cv + (inner if k % 2 else outer) * cos(k * step))
            for k in range(2 * points)]


def drop(cu, cv, r):
    """A drop: a round belly under a point."""
    belly = [(cu + r * cos(radians(a)), cv + r * sin(radians(a))) for a in range(150, 391, 30)]
    return belly + [(cu, cv + 2.1 * r)]


def cabinet(p, base, lo, hi, marks, depth):
    """A sign case between (x0, z0) and (x1, z1), `depth` thick about y = 0, with the same painted face on both sides."""
    (x0, z0), (x1, z1) = lo, hi
    kit.block(p, "metal_galv", (x0, -depth / 2, z0), (x1, depth / 2, z1), r=0.05, bev=0.02)
    outline = kit.rrect(x0 + 0.06, x1 - 0.06, z0 + 0.06, z1 - 0.06, 0.03, seg=1)
    for side in (-1, 1):
        face_plate(p, base, outline, marks, side * (depth / 2 + 0.012), side, 0.016)


# ===== timber poster boards =====================================================================================
TIMBER, TRIM, PLANK = "wood_dark", "wood_grey", "dead_wood"
POSTS = (-2.6, 0.0, 2.6)
SPAN, BOTTOM, CEIL = 3.45, 2.7, 6.0            # half width of the board, its foot and head


def _cup_art():
    """A cup of coffee on a sunburst with two lines of text, as (color, outline) in (x, z)."""
    rays = [("enamel_cream", [(-1.45, 3.9), (-1.45 + 1.7 * cos(radians(a)), 3.9 + 1.7 * sin(radians(a))),
                              (-1.45 + 1.7 * cos(radians(a + 14)), 3.9 + 1.7 * sin(radians(a + 14)))]) for a in (25, 62, 99, 136)]
    cup = [(-2.45, 4.55), (-0.45, 4.55), (-0.62, 3.6), (-0.95, 3.3), (-1.95, 3.3), (-2.28, 3.6)]
    handle = [(-0.55, 4.35), (-0.1, 4.3), (-0.02, 3.95), (-0.2, 3.65), (-0.62, 3.6), (-0.6, 3.82), (-0.33, 3.86), (-0.28, 4.08),
              (-0.55, 4.14)]
    steam = [[(x, 4.75), (x + 0.16, 5.05), (x, 5.35), (x + 0.16, 5.65), (x + 0.32, 5.65), (x + 0.16, 5.35), (x + 0.32, 5.05),
              (x + 0.16, 4.75)] for x in (-1.95, -1.2)]
    return (rays + [("label_red", cup), ("label_red", handle), ("brown_coat", [(-2.33, 4.4), (-0.57, 4.4), (-0.57, 4.55), (-2.33, 4.55)]),
                    ("label_white", [(-2.8, 3.02), (-0.1, 3.02), (-0.45, 3.24), (-2.45, 3.24)])]
            + [("label_white", s) for s in steam]
            + [("paint_yellow", road.rect(0.55, 4.75, 3.0, 5.35)), ("label_white", road.rect(0.55, 4.1, 2.6, 4.45)),
               ("label_white", road.rect(0.55, 3.45, 2.9, 3.8)), ("label_red", star(3.08, 3.08, 0.22, 0.09))])


def _post_frame(p, broken=False):
    """Three posts with caps, a brace behind each to a foot block, the walk on arms, the lattice skirt and a ladder."""
    for n, x in enumerate(POSTS):
        kit.block(p, TIMBER, (x - 0.11, 0.04, 0.0), (x + 0.11, 0.26, 6.15), r=0.03, bev=0.02, axis="z")
        kit.block(p, TRIM, (x - 0.13, 0.02, 6.14), (x + 0.13, 0.28, 6.22), r=0.03, bev=0.02, axis="z")
        foot = Vector((x, 1.65, 0.1))
        kit.block(p, "concrete", (x - 0.16, 1.5, 0.0), (x + 0.16, 1.82, 0.14), r=0.03, bev=0.02, axis="z")
        head = Vector((x, 0.22, 4.2))
        if broken and n == 2:
            _bar(p, TIMBER, head, head.lerp(foot, 0.42), 0.09, n=4)
            _bar(p, TIMBER, foot, head.lerp(foot, 0.66), 0.09, n=4)
        else:
            _bar(p, TIMBER, head, foot, 0.09, n=4)
        _bar(p, TIMBER, (x, 0.1, 2.32), (x, -0.55, 2.32), 0.07, n=4)
        _bar(p, TIMBER, (x, 0.08, 1.75), (x, -0.45, 2.3), 0.05, n=4)
    for i in range(3):
        y = -0.62 + i * 0.2
        kit.block(p, TRIM, (-3.3, y, 2.36), (3.3, y + 0.18, 2.42), r=0.008, bev=0.004, axis="x")
    for x in (-0.55 - 2.6, -0.1 - 2.6):
        kit.block(p, "concrete", (x + 5.85, -1.0, 0.0), (x + 5.95, -0.9, 0.06), r=0.01, bev=0.008, axis="z")
        _bar(p, TIMBER, (x + 5.9, -0.95, 0.04), (x + 5.9, -0.62, 2.75), 0.04, n=4)
    for i in range(7):
        z = 0.3 + i * 0.33
        y = -0.95 + 0.33 * z / 2.75
        _bar(p, TRIM, (2.75, y, z), (3.2, y, z), 0.025, n=4)


def _slat_end(a, lean, low, high):
    """Where the slat rising from a ends, (x, z): at the top rail, or short of it at the skirt's end."""
    b = a + lean * (high - low) * 0.8
    if -2.6 <= b <= 2.6:
        return b, high
    limit = 2.6 if b > 0 else -2.6
    return limit, low + (high - low) * (limit - a) / (b - a)


def _lattice_skirt(p, gone=()):
    """Crossed slats between two rails under the walk; `gone` lists slats that have dropped out."""
    low, high = 0.25, 1.75
    for z in (low, high):
        kit.block(p, TRIM, (-2.7, -0.03, z - 0.05), (2.7, 0.06, z + 0.05), r=0.01, bev=0.008, axis="x")
    count = 0
    for lean, y in ((1, 0.0), (-1, 0.035)):
        for i in range(10):
            a = -2.7 + i * 0.6
            b, top = _slat_end(a, lean, low, high)
            count += 1
            if count not in gone and top - low > 0.2 and abs(a) <= 2.7:
                _bar(p, TRIM, (a, y, low), (b, y, top), 0.025, n=4)


def poster_board():
    """An old poster board on timber posts.

    Paint sections (swatch -> name):
    wood_dark -> Posts and braces
    wood_grey -> Walk and lattice
    concrete -> Foot blocks
    trailer_teal -> Poster background
    enamel_cream -> Sun rays
    label_red -> Cup and star
    brown_coat -> Coffee
    label_white -> Steam and lines
    paint_yellow -> Top line
    metal_dark -> Frame trim
    dead_wood -> Back boards
    """
    p = kit.prop("RS_Billboard_02")
    _post_frame(p)
    _lattice_skirt(p)
    face_plate(p, "trailer_teal", road.rect(-SPAN, BOTTOM, SPAN, CEIL), _cup_art(), -0.02, thick=0.02)
    kit.block(p, PLANK, (-SPAN, -0.0, BOTTOM), (SPAN, 0.05, CEIL), r=0.01, bev=0.006)
    for z0, z1 in ((BOTTOM - 0.1, BOTTOM + 0.04), (CEIL - 0.04, CEIL + 0.1)):
        kit.block(p, "metal_dark", (-SPAN - 0.08, -0.07, z0), (SPAN + 0.08, 0.065, z1), r=0.015, bev=0.01, axis="x")
    for x in (-SPAN - 0.08, SPAN - 0.04):
        kit.block(p, "metal_dark", (x, -0.06, BOTTOM), (x + 0.12, 0.045, CEIL), r=0.015, bev=0.01, axis="z")
    return p


def _torn():
    """Where the paper has gone, painted as the bare wood under it: big ragged areas from the edges."""
    return [[(-3.44, 6.0), (-1.2, 6.0), (-1.75, 5.5), (-1.3, 5.25), (-2.2, 4.9), (-1.9, 4.4), (-2.6, 3.9), (-2.4, 3.3), (-3.44, 3.0)],
            [(-1.6, 2.72), (2.3, 2.72), (1.7, 3.15), (2.05, 3.55), (0.9, 4.05), (0.85, 3.4), (0.1, 3.55), (-0.6, 3.05)],
            [(0.7, 6.0), (3.44, 6.0), (3.44, 3.1), (2.5, 3.6), (2.75, 4.4), (1.8, 4.75), (2.1, 5.3), (1.0, 5.5)],
            [(-1.0, 4.1), (-0.3, 4.75), (0.25, 4.5), (0.65, 5.15), (0.2, 5.6), (-0.5, 5.15), (-0.75, 4.75)]]


def _plank_row(p, x0, x1, z0, z1):
    """One horizontal board with what is left of the poster on its face; its edges are bare wood."""
    lo, hi = (x0 + 0.008, z0 + 0.004), (x1 - 0.008, z1 - 0.004)
    marks = [("trailer_teal", road.rect(*lo, *hi))]
    for color, poly in _cup_art() + [(PLANK, loop) for loop in _torn()]:
        cut = inlay.clip(poly, lo, hi)
        if len(cut) > 2 and abs(lib.area(cut)) > 0.004:
            marks.append((color, cut))
    face_plate(p, PLANK, road.rect(x0, z0, x1, z1), marks, -0.02, thick=0.06)


def _strip(p, color, x0, x1, top, drop_by=0.9):
    """A strip of paper peeling off the board at height `top`: it narrows to a ragged tip, twists and curls up."""
    path = ((-0.019, 0.0, 0.0), (-0.06, 0.45, 0.08), (-0.15, 0.8, 0.22), (-0.29, 1.0, 0.42), (-0.37, 0.9, 0.6),
            (-0.32, 0.77, 0.76))
    wide, mid = x1 - x0, (x0 + x1) / 2
    rings = []
    for y, fall, narrow in path:
        half = wide / 2 * (1 - narrow)
        x, z = mid + wide * 0.35 * narrow, top - fall * drop_by
        tilt = half * narrow * 0.9
        rings.append([(x - half, y, z + tilt), (x + half, y, z - tilt), (x + half, y + 0.012, z - tilt), (x - half, y + 0.012, z + tilt)])
    lib.skin(p, color, rings)


def ruined_board():
    """The poster board gone to ruin: bare wood, hanging strips, a broken board and a broken brace.

    Paint sections (swatch -> name):
    wood_dark -> Posts and braces
    wood_grey -> Walk and lattice
    concrete -> Foot blocks
    dead_wood -> Bare boards
    trailer_teal -> Poster background
    enamel_cream -> Sun rays
    label_red -> Cup and star
    brown_coat -> Coffee
    label_white -> Steam and lines
    paint_yellow -> Top line
    metal_dark -> Frame trim
    """
    p = kit.prop("RS_Billboard_03")
    _post_frame(p, broken=True)
    _lattice_skirt(p, gone=(3, 4, 14, 17))
    step = (CEIL - BOTTOM) / 8
    for i in range(8):
        z0, z1 = BOTTOM + i * step + 0.008, BOTTOM + (i + 1) * step - 0.008
        if i == 5:
            _plank_row(p, -SPAN, -1.4, z0, z1)
            _plank_row(p, 1.9, SPAN, z0, z1)
        else:
            _plank_row(p, -SPAN, SPAN, z0, z1)
    for x in POSTS + (-SPAN + 0.05, SPAN - 0.05):
        _bar(p, TIMBER, (x, 0.07, BOTTOM - 0.05), (x, 0.07, CEIL), 0.05, n=4)
    _strip(p, "trailer_teal", -2.3, -1.85, 4.88, 1.3)
    _strip(p, "enamel_cream", -0.75, -0.45, 4.73)
    _strip(p, "label_white", 2.2, 2.75, 4.75, 1.1)
    kit.block(p, "metal_dark", (-SPAN - 0.08, -0.07, BOTTOM - 0.1), (SPAN + 0.08, 0.05, BOTTOM + 0.04), r=0.015, bev=0.01, axis="x")
    kit.block(p, "metal_dark", (-SPAN - 0.08, -0.07, CEIL - 0.04), (-0.9, 0.05, CEIL + 0.1), r=0.015, bev=0.01, axis="x")
    _bar(p, "metal_dark", (-0.95, -0.01, CEIL + 0.02), (0.35, -0.06, CEIL - 0.65), 0.055, n=4)
    for x in (-SPAN - 0.02, SPAN + 0.02):
        _bar(p, "metal_dark", (x, -0.01, BOTTOM), (x, -0.01, CEIL), 0.06, n=4)
    # the board that came off, leaning on the skirt
    _bar(p, PLANK, (1.0, -0.9, 0.07), (0.1, -0.04, 1.74), 0.07, n=4)
    return p


def small_board():
    """A small roadside board on two posts, lit from above: a tent among pines under a moon.

    Paint sections (swatch -> name):
    concrete -> Footings
    metal_dark -> Posts and struts
    office_grey -> Ladder
    label_white -> Board border
    navy -> Night sky
    leaf_dark -> Ground
    pine -> Pine trees
    food_orange -> Tent
    lamp_shade -> Moon and text
    black_b -> Lamps
    glow_amber -> Lamp lenses
    """
    p = kit.prop("RS_Billboard_04")
    for x in (-1.3, 1.3):
        kit.block(p, "concrete", (x - 0.2, -0.18, 0.0), (x + 0.2, 0.22, 0.14), r=0.04, bev=0.02, axis="z")
        lib.lathe(p, STEEL, [(0.12, 0.08), (3.0, 0.08)], centre=(x, 0.05), n=8)
        _bar(p, STEEL, (x, 0.05, 1.7), (x, 0.45, 0.04), 0.04, n=6)
        kit.block(p, "concrete", (x - 0.1, 0.34, 0.0), (x + 0.1, 0.56, 0.08), r=0.02, bev=0.01, axis="z")
    sky = road.rect(-1.73, 1.47, 1.73, 2.93)
    marks = [("navy", sky), ("leaf_dark", [(-1.72, 1.48), (1.72, 1.48), (1.72, 1.85), (0.6, 1.95), (-0.4, 1.8), (-1.72, 1.98)])]
    for x, h in ((-1.45, 1.0), (-1.1, 0.75), (-0.75, 0.9)):
        marks.append(("pine", [(x - 0.2, 1.7), (x + 0.2, 1.7), (x + 0.06, 1.7 + h * 0.5), (x + 0.14, 1.7 + h * 0.5), (x, 1.7 + h),
                               (x - 0.14, 1.7 + h * 0.5), (x - 0.06, 1.7 + h * 0.5)]))
    marks += [("food_orange", [(-0.5, 1.6), (0.5, 1.6), (0.0, 2.35)]), ("navy", [(-0.13, 1.6), (0.13, 1.6), (0.0, 2.0)]),
              ("lamp_shade", road.circle(0.2, 2.6, 0.2, 14)), ("lamp_shade", road.rect(0.65, 2.3, 1.55, 2.55)),
              ("lamp_shade", road.rect(0.65, 1.98, 1.35, 2.15))]
    face_plate(p, "label_white", road.rect(-1.85, 1.35, 1.85, 3.05), marks, -0.06, thick=0.06)
    for y in (-0.05, 0.25):
        _bar(p, "office_grey", (1.5, y, 0.03), (1.5, y, 3.2), 0.025, n=4)
        kit.block(p, "concrete", (1.45, y - 0.05, 0.0), (1.55, y + 0.05, 0.05), r=0.01, bev=0.008, axis="z")
    for i in range(9):
        _bar(p, "office_grey", (1.5, -0.06, 0.3 + i * 0.32), (1.5, 0.26, 0.3 + i * 0.32), 0.015, n=4)
    for z in (0.9, 2.5):
        _bar(p, STEEL, (1.3, 0.05, z), (1.5, 0.05, z), 0.025, n=4)
        _bar(p, STEEL, (1.5, -0.05, z), (1.5, 0.25, z), 0.02, n=4)
    for x in (-0.9, 0.9):
        lib.sweep(p, LAMP, [(x, -0.03, 2.9), (x, -0.03, 3.12), (x, -0.15, 3.17), (x, -0.28, 3.13)], 0.022, n=6)
        lib.sweep(p, LAMP, [(x, -0.27, 3.15), (x, -0.31, 3.03)], [0.06, 0.11], n=8)
        lib.sweep(p, "glow_amber", [(x, -0.309, 3.035), (x, -0.315, 3.015)], 0.085, n=8)
    return p


# ===== price signs ==============================================================================================
def _price_row(x0, x1, z, h, text, chip):
    """Marks of one price: a grade chip at the left, a dark window with the figures."""
    return ([(chip, road.rect(x0, z, x0 + 0.34, z + h + 0.14)), ("black", road.rect(x0 + 0.45, z, x1, z + h + 0.14))]
            + road.block_marks("label_white", "black", text, (x0 + 0.45 + x1) / 2, z + 0.07, h))


def _sunrise(cu, cv):
    """A half sun with five rays over a plain horizon line, as outlines."""
    def at(radius, angle):
        return (cu + radius * cos(radians(angle)), cv + radius * sin(radians(angle)))

    sun = [at(0.4, a) for a in range(0, 181, 18)]
    rays = [[at(0.5, a - 6), at(0.86, a - 3.5), at(0.86, a + 3.5), at(0.5, a + 6)] for a in (22, 56, 90, 124, 158)]
    return [sun, road.rect(cu - 0.9, cv - 0.16, cu + 0.9, cv - 0.07), road.rect(cu - 0.55, cv - 0.36, cu + 0.55, cv - 0.27)] + rays


def tall_price_sign():
    """A tall price sign on two posts: a color panel with a half sun over the horizon and three rows of figures.

    Paint sections (swatch -> name):
    concrete -> Footings
    office_grey -> Posts
    metal_galv -> Sign case
    label_red -> Brand panel
    label_white -> Emblem and figures
    enamel_white -> Price panel
    black -> Figure windows
    tractor_green -> Top grade chip
    paint_yellow -> Middle grade chip
    label_blue -> Bottom grade chip
    """
    p = kit.prop("RS_PriceSign_01")
    for x in (-0.75, 0.75):
        kit.block(p, "concrete", (x - 0.25, -0.25, 0.0), (x + 0.25, 0.25, 0.2), r=0.05, bev=0.03, axis="z")
        kit.block(p, "office_grey", (x - 0.11, -0.11, 0.18), (x + 0.11, 0.11, 6.0), r=0.04, bev=0.02, axis="z")
    cabinet(p, "label_red", (-1.2, 5.7), (1.2, 7.5), [("label_white", poly) for poly in _sunrise(0.0, 6.27)], 0.4)
    rows = []
    for z, text, chip in ((4.73, "3.45", "tractor_green"), (3.98, "3.79", "paint_yellow"), (3.23, "4.09", "label_blue")):
        rows += _price_row(-1.02, 1.02, z, 0.48, text, chip)
    cabinet(p, "enamel_white", (-1.15, 3.05), (1.15, 5.55), rows, 0.34)
    return p


def monument_sign():
    """A low price sign on a brick base with a cap, a drop on its color band and two prices.

    Paint sections (swatch -> name):
    brick -> Brick base
    stucco -> Mortar lines
    concrete -> Cap stones
    metal_galv -> Sign case
    enamel_white -> Price panel
    label_blue -> Brand band
    label_white -> Emblem and figures
    black -> Figure windows
    tractor_green -> Top grade chip
    paint_yellow -> Bottom grade chip
    """
    p = kit.prop("RS_PriceSign_02")
    kit.block(p, "brick", (-1.17, -0.27, 0.0), (1.17, 0.27, 0.56), r=0.015, bev=0.012)
    joints = [("stucco", road.rect(-1.14, z, 1.14, z + 0.018)) for z in (0.18, 0.37)]
    for row, z in enumerate((0.03, 0.198, 0.388)):
        joints += [("stucco", road.rect(x, z, x + 0.018, z + 0.14)) for x in
                   [-0.9 + 0.38 * i + 0.19 * (row % 2) for i in range(5 + (row + 1) % 2)]]
    for side in (-1, 1):
        face_plate(p, "brick", road.rect(-1.15, 0.015, 1.15, 0.545), joints, side * 0.282, side, 0.014)
    kit.block(p, "concrete", (-1.2, -0.3, 0.55), (1.2, 0.3, 0.64), r=0.02, bev=0.015)
    marks = [("label_blue", road.rect(-1.0, 1.55, 1.0, 1.86)), ("label_white", drop(0.0, 1.66, 0.08))]
    marks += _price_row(-0.95, 0.95, 1.1, 0.26, "3.45", "tractor_green")
    marks += _price_row(-0.95, 0.95, 0.72, 0.24, "3.79", "paint_yellow")
    cabinet(p, "enamel_white", (-1.08, 0.63), (1.08, 1.94), marks, 0.36)
    kit.block(p, "concrete", (-1.15, -0.23, 1.93), (1.15, 0.23, 2.02), r=0.02, bev=0.015)
    return p


def lollipop_sign():
    """A 1950s round sign on a pole with a small price board under it.

    Paint sections (swatch -> name):
    concrete -> Footing
    office_grey -> Pole
    metal_galv -> Rim and trim
    trailer_teal -> Outer ring
    cream -> Disc middle
    leaf_dark -> Cactus
    enamel_cream -> Price board
    black -> Price figures
    """
    p = kit.prop("RS_PriceSign_03")
    road.rounded_slab(p, "concrete", road.circle(0, 0, 0.33, 12), "z", 0.0, 0.18, 0.04)
    lib.lathe(p, "office_grey", [(0.16, 0.11), (0.4, 0.075), (4.1, 0.065)], n=12)
    z = 4.75
    lib.lathe(p, "metal_galv", [(-0.17, 0.71), (-0.13, 0.75), (0.13, 0.75), (0.17, 0.71)], centre=(0.0, z), axis="y", n=24)
    cactus = [(-0.08, -0.34), (0.08, -0.34), (0.08, -0.1), (0.27, -0.1), (0.27, 0.2), (0.23, 0.24), (0.18, 0.24), (0.14, 0.2),
              (0.14, 0.02), (0.08, 0.02), (0.08, 0.31), (0.04, 0.36), (-0.04, 0.36), (-0.08, 0.31), (-0.08, 0.1), (-0.14, 0.1),
              (-0.14, 0.24), (-0.18, 0.28), (-0.23, 0.28), (-0.27, 0.24), (-0.27, -0.02), (-0.08, -0.02)]
    marks = [("cream", road.circle(0.0, z, 0.52, 24)), ("leaf_dark", [(u, z + v) for u, v in cactus]),
             ("leaf_dark", road.rect(-0.28, z - 0.4, 0.28, z - 0.345))]
    for side in (-1, 1):
        face_plate(p, "trailer_teal", road.circle(0.0, z, 0.68, 24), marks, side * 0.185, side)
    figures = road.block_marks("black", "enamel_cream", "31.9", 0.0, 3.3, 0.4)
    cabinet(p, "enamel_cream", (-0.62, 3.2), (0.62, 3.8), figures, 0.2)
    return p


# ===== neon signs ===============================================================================================
GLASS_Y, PLATE_Y, TUBE = -0.092, -0.042, 0.014
BACKING = "shadow"


def _arc(cu, cv, ru, rv, a0, a1, n):
    return [(cu + ru * cos(radians(a0 + (a1 - a0) * i / n)), cv + rv * sin(radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def _tube(p, color, pts, closed=False):
    """A bent glass tube along (x, z) points on two or more stand-offs; open ends turn back into black boots on the backing."""
    path = [Vector((x, GLASS_Y, z)) for x, z in pts]
    if closed:
        lib.sweep(p, color, path, TUBE, n=6, closed=True)
    else:
        ends = [Vector((pts[i][0], PLATE_Y - 0.006, pts[i][1])) for i in (0, -1)]
        lib.sweep(p, color, [ends[0], ends[0].lerp(path[0], 0.7)] + path + [ends[1].lerp(path[-1], 0.7), ends[1]], TUBE, n=6)
        for end in ends:
            lib.lathe(p, "black", [(PLATE_Y - 0.028, 0.019), (PLATE_Y + 0.002, 0.022)], centre=(end.x, end.z), axis="y", n=6)
    for x, z in (pts[len(pts) // 4], pts[(3 * len(pts)) // 4]):
        lib.lathe(p, "metal_galv", [(GLASS_Y + 0.008, 0.009), (PLATE_Y + 0.002, 0.012)], centre=(x, z), axis="y", n=5)


def _mount(p, outline, spacers, box, lead):
    """The cut backing plate on wall spacers, the transformer box under it and the cable from the box to a boot at `lead`."""
    road.card(p, BACKING, outline, [], lambda u, v: (u, PLATE_Y, v), (0, -1, 0), (0, 0.022, 0))
    for x, z in spacers:
        lib.lathe(p, "metal_galv", [(PLATE_Y + 0.018, 0.022), (0.0, 0.028)], centre=(x, z), axis="y", n=6)
    x, z = box
    kit.block(p, "metal_dark", (x - 0.12, -0.075, z - 0.11), (x + 0.12, 0.0, z + 0.02), r=0.015, bev=0.008)
    lx, lz = lead
    lib.sweep(p, "rubber", [(x + 0.06, -0.06, z), (x + 0.1, -0.07, z + 0.06), (lx, PLATE_Y - 0.012, lz)], 0.008, n=5)


def neon_arrow():
    """A neon arrow with a row of bulbs along it.

    Paint sections (swatch -> name):
    shadow -> Backing plate
    metal_galv -> Stand-offs
    metal_dark -> Transformer box
    black -> Tube boots
    rubber -> Cable
    glow_red -> Arrow outline
    glow_cyan -> Inner lines
    glow_amber -> Bulbs
    """
    p = kit.prop("RS_NeonSign_01")
    plate = [(-0.6, -0.2), (0.12, -0.2), (0.12, -0.34), (0.62, 0.0), (0.12, 0.34), (0.12, 0.2), (-0.6, 0.2), (-0.46, 0.0)]
    _mount(p, plate, ((-0.4, 0.12), (0.2, 0.15), (0.2, -0.15), (-0.4, -0.12)), (-0.28, -0.22), (-0.44, -0.15))
    _tube(p, "glow_red", [(-0.425, -0.024), (-0.515, -0.15), (0.17, -0.15), (0.17, -0.25), (0.54, 0.0), (0.17, 0.25), (0.17, 0.15),
                          (-0.515, 0.15), (-0.425, 0.024)])
    for z in (-0.085, 0.085):
        _tube(p, "glow_cyan", [(-0.4, z), (-0.2, z), (0.05, z), (0.2, z)])
    for i in range(7):
        x = -0.34 + i * 0.11
        lib.lathe(p, "metal_galv", [(PLATE_Y - 0.02, 0.022), (PLATE_Y + 0.002, 0.028)], centre=(x, 0.0), axis="y", n=6)
        road.ball(p, "glow_amber", (x, PLATE_Y - 0.04, 0.0), 0.03)
    return p


def neon_coffee():
    """A neon cup of coffee on its saucer with steam.

    Paint sections (swatch -> name):
    shadow -> Backing plate
    metal_galv -> Stand-offs
    metal_dark -> Transformer box
    black -> Tube boots
    rubber -> Cable
    glow_white -> Cup and handle
    glow_cyan -> Saucer
    glow_amber -> Steam
    glow_red -> Coffee line
    """
    p = kit.prop("RS_NeonSign_02")
    plate = [(-0.3, -0.46), (0.3, -0.46), (0.5, -0.3), (0.5, 0.12), (0.3, 0.2), (0.25, 0.46), (-0.25, 0.46), (-0.4, 0.14),
             (-0.46, -0.3)]
    _mount(p, plate, ((-0.3, 0.05), (0.3, 0.1), (0.3, -0.38), (-0.3, -0.38)), (0.0, -0.48), (0.1, -0.36))
    _tube(p, "glow_white", [(-0.31, 0.04), (-0.29, -0.13), (-0.2, -0.24), (-0.07, -0.28), (0.07, -0.28), (0.18, -0.23),
                            (0.26, -0.11), (0.27, 0.04)])
    _tube(p, "glow_white", _arc(0.28, -0.07, 0.14, 0.09, 75, -80, 6))
    _tube(p, "glow_red", [(-0.29, 0.05), (-0.1, 0.02), (0.1, 0.07), (0.25, 0.05)])
    _tube(p, "glow_cyan", [(-0.41, -0.3), (-0.26, -0.37), (0.0, -0.39), (0.26, -0.37), (0.41, -0.3)])
    for x, top in ((-0.13, 0.36), (0.09, 0.4)):
        _tube(p, "glow_amber", [(x, 0.11), (x + 0.055, 0.18), (x, 0.26), (x + 0.02, top - 0.04), (x + 0.06, top)])
    return p


def neon_burger():
    """A neon burger: two bun halves, lettuce and the patty.

    Paint sections (swatch -> name):
    shadow -> Backing plate
    metal_galv -> Stand-offs
    metal_dark -> Transformer box
    black -> Tube boots
    rubber -> Cable
    glow_amber -> Buns
    glow_green -> Lettuce
    glow_red -> Patty
    glow_white -> Sesame seeds
    """
    p = kit.prop("RS_NeonSign_03")
    plate = [(-0.45, -0.34), (0.45, -0.34), (0.55, -0.1), (0.52, 0.14), (0.3, 0.38), (0.0, 0.44), (-0.3, 0.38), (-0.52, 0.14),
             (-0.55, -0.1)]
    _mount(p, plate, ((-0.38, 0.14), (0.38, 0.14), (0.4, -0.25), (-0.4, -0.25)), (0.0, -0.36), (0.14, -0.24))
    _tube(p, "glow_amber", _arc(0.0, 0.07, 0.45, 0.3, 0, 180, 10) + [(-0.2, 0.07), (0.2, 0.07), (0.38, 0.07)])
    for x, z in ((-0.2, 0.22), (0.02, 0.28), (0.22, 0.2)):
        _tube(p, "glow_white", [(x - 0.035, z), (x + 0.035, z + 0.02)])
    _tube(p, "glow_green", [(-0.47 + 0.094 * i, -0.012 + (0.03 if i % 2 else -0.02)) for i in range(11)])
    _tube(p, "glow_red", [(-0.4, -0.085), (0.4, -0.085), (0.45, -0.12), (0.4, -0.155), (-0.4, -0.155), (-0.45, -0.12)], closed=True)
    _tube(p, "glow_amber", [(-0.43, -0.21), (0.0, -0.21), (0.43, -0.21), (0.36, -0.29), (0.0, -0.29), (-0.36, -0.29)])
    return p


def neon_milkshake():
    """A neon milkshake: glass, swirl of cream, a cherry and a straw.

    Paint sections (swatch -> name):
    shadow -> Backing plate
    metal_galv -> Stand-offs
    metal_dark -> Transformer box
    black -> Tube boots
    rubber -> Cable
    glow_cyan -> Glass
    glow_white -> Cream
    glow_red -> Cherry
    glow_amber -> Straw
    """
    p = kit.prop("RS_NeonSign_04")
    plate = [(-0.2, -0.55), (0.2, -0.55), (0.25, -0.42), (0.35, 0.12), (0.42, 0.34), (0.41, 0.58), (0.02, 0.58), (-0.22, 0.55),
             (-0.39, 0.22), (-0.35, 0.06), (-0.25, -0.42)]
    _mount(p, plate, ((-0.24, 0.12), (0.26, 0.12), (0.12, -0.42), (-0.12, -0.42)), (0.0, -0.57), (-0.06, -0.45))
    _tube(p, "glow_cyan", [(-0.28, 0.09), (-0.23, -0.14), (-0.16, -0.4), (0.0, -0.41), (0.16, -0.4), (0.23, -0.14), (0.28, 0.09)])
    _tube(p, "glow_cyan", [(-0.13, -0.49), (0.0, -0.47), (0.13, -0.49)])
    _tube(p, "glow_white", [(-0.31, 0.14), (-0.31, 0.22), (-0.2, 0.26), (-0.22, 0.34), (-0.08, 0.38), (0.0, 0.33), (0.08, 0.3),
                            (0.2, 0.26), (0.31, 0.21), (0.31, 0.14), (0.1, 0.13), (-0.1, 0.15)], closed=True)
    _tube(p, "glow_red", _arc(-0.09, 0.44, 0.065, 0.065, -60, 250, 8))
    _tube(p, "glow_amber", [(0.11, 0.33), (0.19, 0.42), (0.27, 0.52), (0.34, 0.52)])
    return p


def neon_star():
    """A neon star in two rings.

    Paint sections (swatch -> name):
    shadow -> Backing plate
    metal_galv -> Stand-offs
    metal_dark -> Transformer box
    black -> Tube boots
    rubber -> Cable
    glow_amber -> Outer star
    glow_white -> Inner star
    glow_violet -> Rays
    """
    p = kit.prop("RS_NeonSign_05")
    _mount(p, star(0.0, 0.0, 0.6, 0.31), ((0.0, 0.4), (0.3, -0.3), (-0.3, -0.3), (0.0, 0.0)), (0.0, -0.33), (0.08, -0.2))
    _tube(p, "glow_amber", star(0.0, 0.0, 0.52, 0.25), closed=True)
    _tube(p, "glow_white", star(0.0, 0.0, 0.3, 0.135), closed=True)
    for k in range(5):
        a = radians(36 + 72 * k)
        _tube(p, "glow_violet", [(r * sin(a), r * cos(a)) for r in (0.155, 0.19, 0.225)])
    return p


def neon_cactus():
    """A neon saguaro with a setting sun and the ground line.

    Paint sections (swatch -> name):
    shadow -> Backing plate
    metal_galv -> Stand-offs
    metal_dark -> Transformer box
    black -> Tube boots
    rubber -> Cable
    glow_green -> Cactus
    glow_amber -> Ground
    glow_red -> Sun
    """
    p = kit.prop("RS_NeonSign_06")
    plate = [(-0.44, -0.52), (0.44, -0.52), (0.48, -0.36), (0.3, -0.3), (0.44, 0.06), (0.48, 0.34), (0.45, 0.51), (0.28, 0.53), (0.0, 0.57),
             (-0.2, 0.46), (-0.42, 0.24), (-0.42, -0.1), (-0.24, -0.32), (-0.48, -0.36)]
    _mount(p, plate, ((-0.3, 0.1), (0.3, 0.3), (0.3, -0.45), (-0.3, -0.45)), (0.0, -0.54), (-0.1, -0.4))
    _tube(p, "glow_green", [(-0.1, -0.38), (-0.1, -0.14), (-0.27, -0.12), (-0.34, -0.03), (-0.34, 0.16), (-0.27, 0.19),
                            (-0.22, 0.15), (-0.22, 0.02), (-0.1, 0.0), (-0.1, 0.42), (-0.05, 0.49), (0.05, 0.49), (0.1, 0.42),
                            (0.1, 0.08), (0.2, 0.1), (0.2, 0.24), (0.26, 0.28), (0.33, 0.24), (0.33, 0.04), (0.25, -0.05),
                            (0.1, -0.07), (0.1, -0.38)])
    _tube(p, "glow_green", [(0.0, -0.3), (0.0, 0.0), (0.0, 0.38)])
    _tube(p, "glow_amber", [(-0.39, -0.45), (-0.18, -0.43), (0.12, -0.46), (0.39, -0.43)])
    _tube(p, "glow_red", _arc(0.31, 0.38, 0.08, 0.08, 0, 324, 9), closed=True)
    return p


# ===== big roadside signs =======================================================================================
def _mast(p, x, y, top, radius):
    kit.block(p, "concrete", (x - 0.25, y - 0.25, 0.0), (x + 0.25, y + 0.25, 0.18), r=0.05, bev=0.03, axis="z")
    lib.lathe(p, "office_grey", [(0.16, radius * 1.5), (0.45, radius), (top, radius * 0.85)], centre=(x, y), n=10)


def _smooth(points, steps=4):
    """A closed smooth outline through the points (Catmull-Rom)."""
    out = []
    n = len(points)
    for i in range(n):
        a, b, c, d = (Vector(points[(i + k - 1) % n]) for k in range(4))
        for s in range(steps):
            t = s / steps
            q = 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
            out.append((q.x, q.y))
    return out


def _panel(p, base, outline, marks, depth):
    """A sign body with a painted face on both sides and a trim colored edge. Both faces carry their shapes at the same places in space,
    so an arrow points the same way from either side; nothing on them may be writing."""
    face_plate(p, base, outline, marks, -depth / 2, -1, depth / 2 + 0.004)
    face_plate(p, base, [(-u, v) for u, v in outline], [(c, [(-u, v) for u, v in poly]) for c, poly in marks], depth / 2, 1,
               depth / 2 + 0.004)


def boomerang_sign():
    """A 1950s space-age sign: a boomerang panel and a blank board on two masts, a star burst and an arrow with bulbs.

    Paint sections (swatch -> name):
    concrete -> Footings
    office_grey -> Masts
    trailer_teal -> Boomerang panel
    enamel_cream -> Panel inset
    label_red -> Arrow
    label_white -> Lower board
    shingle -> Text lines
    paint_yellow -> Star burst
    glow_amber -> Arrow bulbs
    metal_galv -> Burst hub
    """
    p = kit.prop("RS_RoadsideSign_01")
    _mast(p, -0.7, 0.0, 6.35, 0.09)
    _mast(p, 0.45, 0.0, 5.3, 0.08)
    wing = _smooth([(-1.45, 5.25), (-0.6, 5.55), (0.4, 5.3), (1.45, 4.55), (1.2, 4.2), (0.3, 4.55), (-0.45, 4.45), (-1.2, 3.95),
                    (-1.5, 4.35)], 3)
    inner = _smooth([(-1.25, 5.1), (-0.6, 5.33), (0.3, 5.12), (1.15, 4.55), (0.3, 4.78), (-0.5, 4.7), (-1.2, 4.35)], 3)
    _panel(p, "trailer_teal", wing, [("enamel_cream", inner), ("shingle", road.rect(-0.95, 4.86, -0.1, 5.04))], 0.24)
    board = kit.rrect(-1.15, 0.95, 3.05, 3.85, 0.18)
    _panel(p, "label_white", board, [("shingle", road.rect(-0.9, 3.5, 0.7, 3.66)), ("shingle", road.rect(-0.9, 3.22, 0.35, 3.36))], 0.22)
    arrow = [(-1.4, 2.75), (-0.5, 2.72), (0.35, 2.55), (0.85, 2.3), (1.02, 2.55), (1.45, 1.7), (0.5, 1.75), (0.68, 1.98),
             (0.25, 2.15), (-0.55, 2.3), (-1.4, 2.35)]
    _panel(p, "label_red", arrow, [], 0.22)
    for x, z in ((-1.22, 2.55), (-0.82, 2.53), (-0.42, 2.49), (-0.02, 2.42), (0.36, 2.31), (0.72, 2.12), (0.98, 1.95)):
        for y in (-0.13, 0.13):
            road.ball(p, "glow_amber", (x, y, z), 0.065)
    hub = Vector((-0.7, 0.0, 6.45))
    lib.sweep(p, "metal_galv", [hub - Vector((0, 0, 0.19)), hub - Vector((0, 0, 0.1)), hub + Vector((0, 0, 0.1)),
                                hub + Vector((0, 0, 0.19))], [0.09, 0.18, 0.18, 0.09], n=10)
    for k in range(12):
        a = tau * k / 12
        way = Vector((cos(a), 0.0, sin(a)))
        length = 0.55 if k % 2 == 0 else 0.36
        lib.sweep(p, "paint_yellow", [hub + way * 0.13, hub + way * length], [0.05, 0.006], n=5)
    for way in (Vector((0, -1, 0)), Vector((0, 1, 0))):
        lib.sweep(p, "paint_yellow", [hub + way * 0.13, hub + way * 0.3], [0.05, 0.006], n=5)
    return p


def motel_sign():
    """A motel type sign: a crest with a star over stacked blank panels and a lit bar, on two posts.

    Paint sections (swatch -> name):
    concrete -> Footings
    office_grey -> Posts
    label_blue -> Top panel
    label_white -> Top inset
    paint_yellow -> Top star
    cloth_red -> Middle panel
    enamel_cream -> Lower panel
    shingle -> Text lines
    metal_dark -> Bar case
    glow_red -> Lit bar
    """
    p = kit.prop("RS_RoadsideSign_02")
    for x in (-0.55, 0.55):
        _mast(p, x, 0.0, 4.6, 0.075)
    crest = [(-0.9, 4.25), (0.9, 4.25), (0.9, 5.15), (0.5, 5.2), (0.3, 5.45), (0.0, 5.52), (-0.3, 5.45), (-0.5, 5.2), (-0.9, 5.15)]
    _panel(p, "label_blue", crest, [("label_white", kit.rrect(-0.75, 0.75, 4.37, 4.75, 0.08)),
                                    ("shingle", road.rect(-0.55, 4.5, 0.55, 4.62)),
                                    ("paint_yellow", star(0.0, 5.08, 0.28, 0.12))], 0.3)
    _panel(p, "cloth_red", kit.rrect(-0.75, 0.75, 3.45, 4.12, 0.08), [("enamel_cream", road.rect(-0.55, 3.68, 0.55, 3.9))], 0.24)
    _panel(p, "enamel_cream", kit.rrect(-0.75, 0.75, 2.7, 3.33, 0.08), [("shingle", road.rect(-0.55, 3.05, 0.55, 3.17)),
                                                                      ("shingle", road.rect(-0.45, 2.85, 0.45, 2.95))], 0.24)
    kit.block(p, "metal_dark", (-0.7, -0.14, 2.15), (0.7, 0.14, 2.56), r=0.05, bev=0.02)
    for side in (-1, 1):
        face_plate(p, "glow_red", kit.rrect(-0.6, 0.6, 2.23, 2.48, 0.05), [], side * 0.152, side, 0.014)
    return p


MODELS = {"RS_Billboard_01": billboard, "RS_Billboard_02": poster_board, "RS_Billboard_03": ruined_board,
          "RS_Billboard_04": small_board, "RS_PriceSign_01": tall_price_sign, "RS_PriceSign_02": monument_sign,
          "RS_PriceSign_03": lollipop_sign, "RS_NeonSign_01": neon_arrow, "RS_NeonSign_02": neon_coffee,
          "RS_NeonSign_03": neon_burger, "RS_NeonSign_04": neon_milkshake, "RS_NeonSign_05": neon_star,
          "RS_NeonSign_06": neon_cactus, "RS_RoadsideSign_01": boomerang_sign, "RS_RoadsideSign_02": motel_sign}


if __name__ == "__main__":
    lib.run(MODELS, "Roadside")
