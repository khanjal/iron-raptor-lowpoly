"""Wall pieces for a workspace: two neon shapes, hexagon light panels, a dartboard, a planter, a woven hanging, a line of photos, a letter board
and a rainbow flag.

Run:  python art/scripts/cube_wall.py
Front is -Y; the origin is the middle of the back, on the wall (the photos': the middle of the line between their hooks). Lit parts are parts of
their own (kind "lamp") with a light marker in them. Parts tables: docs/assets/briefs/workspace-decor.md.
"""

from math import cos, pi, radians, sin, sqrt
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import cube_lib as cube
from cube_lib import Prop
import fresh_lib as lib
import holiday_lib as hol
from decor_shapes import oval, prism, rrect, turned
from mathutils import Vector

PIECES, piece = lib.registry()

BLACK, STEEL, IRON, OAK, WALNUT, PAPER, CREAM = "black", "metal_galv", "metal_dark", "wood_light", "wood_dark", "paper", "cream"
DARK = "black_b"                # black as well, so that the dark beds can be painted apart from the surround


def _glow(p, part, at, colour, reach):
    p.emit("light", part, pos=at, colour=colour, range=reach, intensity=0.05, flicker=False, when="on", shape="point", part=part, shine=hol.SHINE)
    p.trait("power", "blackout")


def _plug(p, colour, x, top):
    """A plug hanging at the end of a lead, its two pins down."""
    p.box(colour, (x, -0.010, top - 0.014), (0.024, 0.018, 0.032))
    for s in (-1, 1):
        p.box(STEEL, (x + s * 0.006, -0.010, top - 0.037), (0.003, 0.003, 0.016))


# ---- neon ---------------------------------------------------------------------------------------------------------------------------

def _neon(aid, tubes, board, light, reach):
    """Bent tubes on a clear board that stands off the wall on four pins, a lead coming out at the foot.
    tubes: (colour, closed path of (x, z))."""
    p = Prop(aid)
    face = -0.030
    lib.prism(p, "clear_glass", board, face, face + 0.005, bevel=0.001, plane="y")
    xs, zs = [x for x, _ in board], [z for _, z in board]
    left, right, low, high = min(xs), max(xs), min(zs), max(zs)
    for x in (left + 0.022, right - 0.022):
        for z in (low + 0.022, high - 0.022):
            lib.lathe(p, STEEL, [(face - 0.004, 0.006), (face - 0.001, 0.0085), (0.0, 0.0085)], centre=(x, z), axis="y", n=8)
    tube = face - 0.016
    with p.part("Tubes", pivot=(0, 0, 0), kind="lamp", limit=0):
        for colour, path in tubes:
            lib.sweep(p, colour, [(x, tube, z) for x, z in path], 0.0075, n=5, closed=True)
    for _, path in tubes:                                                                    # clips that hold the tube to the board
        for x, z in path[1::3]:
            lib.lathe(p, BLACK, [(tube + 0.002, 0.005), (face + 0.002, 0.005)], centre=(x, z), axis="y", n=5)
    lib.block(p, BLACK, (-0.035, face - 0.010, low + 0.006), (0.035, face + 0.002, low + 0.026), cut=0.003)
    lib.sweep(p, BLACK, [(0.03, face - 0.004, low + 0.012), (0.04, -0.012, low - 0.01), (0.036, -0.005, low - 0.09), (0.042, -0.006, low - 0.125)], 0.003, n=4)
    _plug(p, BLACK, 0.042, low - 0.125)
    _glow(p, "Tubes", (0, tube, 0), light, reach)
    return p


@piece("NeonBolt")
def neon_bolt():
    bolt = [(0.045, 0.195), (-0.085, 0.0), (-0.012, 0.0), (-0.05, -0.185), (0.095, 0.045), (0.018, 0.045), (0.085, 0.195)]
    dense = [tuple(Vector(a).lerp(Vector(b), t)) for a, b in zip(bolt, bolt[1:] + bolt[:1]) for t in (0.04, 0.5, 0.96)]
    return _neon("GD_NeonSign_02", (("glow_amber", dense),), rrect(0, 0, 0.27, 0.47, 0.03, 2), "amber", 1.6)


@piece("NeonHeart")
def neon_heart():
    def heart(k, n=18):
        out = []
        for i in range(n):
            a = 2 * pi * i / n + pi / n
            out.append((k * 0.0112 * 16 * sin(a) ** 3, k * 0.0112 * (13 * cos(a) - 5 * cos(2 * a) - 2 * cos(3 * a) - cos(4 * a)) + 0.02 * k))
        return out
    return _neon("GD_NeonSign_03", (("glow_red", heart(1.0)), ("glow_violet", heart(0.66))), rrect(0, 0, 0.45, 0.42, 0.03, 2), "pink", 1.6)


@piece("HexLights")
def hex_lights():
    """Seven six-sided light panels linked edge to edge in a loose cluster, a lead from the lowest."""
    p = Prop("GD_HexLights_01")
    side, deep, gap = 0.1, 0.022, 0.004
    step = side * sqrt(3) + gap
    lit = ("glow_cyan", "glow_violet", "glow_cyan", "glow_white", "glow_violet", "glow_cyan", "glow_violet")
    spots = ((-1.5, -0.5), (-0.5, -0.5), (0.0, 0.5), (0.5, -0.5), (1.0, 0.5), (-1.0, 0.5), (1.5, -0.5))

    def outline(x, z, r):
        return [(x + r * cos(pi / 6 + pi * k / 3), z + r * sin(pi / 6 + pi * k / 3)) for k in range(6)]

    centres = [(u * step, v * step * sqrt(3) / 2) for u, v in spots]
    for (x, z), colour in zip(centres, lit):
        lib.prism(p, "paint_white", outline(x, z, side), -deep, 0.0, bevel=0.003, plane="y")
        with p.part("Panels", pivot=(0, 0, 0), kind="lamp", limit=0):
            lib.prism(p, colour, outline(x, z, side - 0.009), -deep - 0.003, -deep + 0.004, bevel=0.0015, plane="y")
    for i, a in enumerate(centres):                                                            # the links between neighbours
        for b in centres[i + 1:]:
            if (Vector(a) - Vector(b)).length < step * 1.05:
                lib.prism(p, IRON, cube.bar(tuple(Vector(a).lerp(Vector(b), 0.47)), tuple(Vector(a).lerp(Vector(b), 0.53)), 0.03, 0.1), -0.014, -0.004, plane="y")
    x, z = centres[3]
    lib.sweep(p, "paint_white", [(x, -0.008, z - side * 0.8), (x + 0.004, -0.005, z - side - 0.08), (x - 0.004, -0.006, z - side - 0.13)], 0.0035, n=4)
    _plug(p, "paint_white", x - 0.004, z - side - 0.13)
    _glow(p, "Panels", (0, -0.024, 0), "cool", 2.0)
    return p


# ---- dartboard ----------------------------------------------------------------------------------------------------------------------

@piece("Dartboard")
def dartboard():
    """A bristle board: 20 beds in black and cream, double and treble rings in red and green, a bull, a wire
    round the black surround, and three darts in it. No numbers: they would be too small to read."""
    p = Prop("GD_Dartboard_01")
    n = 20
    radius, deep = 0.2255, 0.038
    shift = pi / 2 + pi / n                                                                    # the 20 bed is straight up
    lib.lathe(p, BLACK, [(-deep, radius), (-0.004, radius), (0.0, radius - 0.004)], axis="y", n=n, phase=shift)
    lib.lathe(p, STEEL, [(-deep - 0.001, radius - 0.001), (-deep - 0.001, radius + 0.004), (-deep + 0.01, radius + 0.004), (-deep + 0.01, radius - 0.001)],
              axis="y", n=n, phase=shift, wrap=True)
    art = cube.Picture(p, 1, 1, -deep)

    def bed(k, near, far):
        a, b = shift + 2 * pi * k / n, shift + 2 * pi * (k + 1) / n
        return [(near * cos(a), near * sin(a)), (far * cos(a), far * sin(a)), (far * cos(b), far * sin(b)), (near * cos(b), near * sin(b))]

    for near, far, tones in ((0.016, 0.099, (CREAM, DARK)), (0.099, 0.110, ("book_green", "cloth_red")), (0.110, 0.159, (CREAM, DARK)),
                             (0.159, 0.170, ("book_green", "cloth_red"))):
        for which, tone in enumerate(tones):
            art.draw(tone, *(bed(k, near, far) for k in range(n) if k % 2 == which))
    art.disc("book_green", 0, 0, 0.018, 10)
    art.disc("cloth_red", 0, 0, 0.008, 8)
    for x, z, tilt in ((0.028, 0.104, 0.10), (-0.06, 0.03, -0.05), (0.008, -0.006, 0.16)):
        tip = Vector((x, -deep + 0.006, z))
        way = Vector((tilt * 0.5, -1.0, -0.12 - abs(tilt) * 0.3)).normalized() * -1
        back = -way
        lib.sweep(p, STEEL, [tip, tip + back * 0.034], 0.0016, n=4)
        lib.sweep(p, IRON, [tip + back * 0.032, tip + back * 0.045, tip + back * 0.078], [0.002, 0.0045, 0.004], n=6)
        lib.sweep(p, IRON, [tip + back * 0.076, tip + back * 0.125], 0.0024, n=4)
        across = back.cross(Vector((0, 0, 1))).normalized()
        upward = across.cross(back)
        for fin in (across, upward):
            thin = back.cross(fin) * 0.0007
            plan = [(0.092, 0.0), (0.104, 0.017), (0.128, 0.017), (0.133, 0.0), (0.128, -0.017), (0.104, -0.017)]
            lib.skin(p, "cloth_red", [[tip + back * t + fin * r + thin * s for t, r in plan] for s in (-1, 1)])
    return p


# ---- planter ------------------------------------------------------------------------------------------------------------------------

def _leaf(p, colour, root, way, long, wide, droop=0.3):
    """One thick leaf: a keeled blade from `root` along `way`, bending down towards its tip."""
    way = Vector(way).normalized()
    side = way.cross(Vector((0, 0, 1)))
    side = side.normalized() if side.length > 0.05 else Vector((1, 0, 0))
    up = side.cross(way).normalized()
    rows = []
    for t, k in ((0.0, 0.25), (0.4, 1.0), (0.75, 0.72)):
        middle = Vector(root) + way * (long * t) - Vector((0, 0, droop * long * t * t))
        rows.append([middle - side * (wide * k / 2) + up * 0.004, middle - up * 0.003, middle + side * (wide * k / 2) + up * 0.004, middle + up * 0.0015])
    tip = Vector(root) + way * long - Vector((0, 0, droop * long))
    rows.append([tip + d for d in (-side * 0.0015, -up * 0.0015, side * 0.0015, up * 0.0015)])
    lib.skin(p, colour, rows)


@piece("WallPlanter")
def wall_planter():
    """A half-round pot hung flat on the wall on a wooden back board, a leafy plant trailing over its rim."""
    p = Prop("GD_WallPlanter_01")
    pot, soil = "paint_white", "dirt"
    lib.prism(p, OAK, rrect(0, 0.02, 0.24, 0.40, 0.03, 2), -0.016, 0.0, bevel=0.002, plane="y")
    n = 9

    def half(r, z, back=-0.0155):
        return [Vector((r * cos(pi * k / n), back - r * 0.95 * sin(pi * k / n), z)) for k in range(n + 1)]
    lib.skin(p, pot, [half(0.055, -0.155), half(0.085, -0.06), half(0.1, 0.03), half(0.1, 0.045), half(0.088, 0.045, -0.021), half(0.084, 0.02, -0.021)])
    lib.skin(p, soil, [half(0.082, 0.016, -0.02), half(0.0865, 0.026, -0.02)])
    # the screw it hangs from
    lib.lathe(p, STEEL, [(-0.0195, 0.006), (-0.015, 0.008)], centre=(0, 0.17), axis="y", n=8)
    greens = ("plant_green", "leaf_dark", "plant_green", "corn_leaf")
    crown = Vector((0, -0.046, 0.022))
    for k in range(10):                                                                          # the crown: leaves up and out
        a = radians(195 + 150 * (k + 0.5) / 10 + (7 if k % 2 else -7))
        rise = (0.85, 1.3, 2.4)[k % 3]
        root = crown + Vector((0.035 * cos(a), 0.022 * sin(a), 0))
        _leaf(p, greens[k % 4], root, (cos(a) * 1.1, sin(a) * (0.75, 0.55, 0.1)[k % 3], rise), (0.115, 0.14, 0.155)[k % 3], 0.042, 0.35)
    for x, y, low in ((-0.07, -0.088, -0.20), (0.0, -0.117, -0.13), (0.072, -0.088, -0.245)):       # trailing stems over the rim
        stem = [(x * 0.5, y * 0.75, 0.022), (x * 0.92, y * 1.04, 0.058), (x * 1.06, y * 1.16, 0.02), (x * 1.1, y * 1.1, low * 0.5), (x * 1.04, y * 0.98, low)]
        lib.sweep(p, "leaf_dark", stem, 0.0025, n=4)
        steps = 4
        for k in range(steps):
            t = (k + 0.6) / steps
            here = Vector(stem[2]).lerp(Vector(stem[3]), min(1, t * 2)) if t < 0.5 else Vector(stem[3]).lerp(Vector(stem[4]), t * 2 - 1)
            side = 1 if k % 2 else -1
            _leaf(p, greens[(k + 1) % 4], here, (side, -0.45, -0.35), 0.05, 0.034, 0.3)
    return p


# ---- woven hanging ------------------------------------------------------------------------------------------------------------------

@piece("WallHanging")
def wall_hanging():
    """A weaving on a dowel: bands and lozenges in wool colours, a pointed foot, a deep fringe, hung by a cord."""
    p = Prop("GD_WallHanging_01")
    w, top, low = 0.40, 0.215, -0.07
    thick, back = 0.008, -0.006
    lib.sweep(p, WALNUT, [(-w / 2 - 0.045, -0.0135, top), (w / 2 + 0.045, -0.0135, top)], 0.011, n=8)
    nail = (0, -0.007, top + 0.105)
    lib.lathe(p, STEEL, [(-0.014, 0.005), (0.0, 0.003)], centre=(0, nail[2]), axis="y", n=6)
    for s in (-1, 1):
        lib.sweep(p, CREAM, [(s * (w / 2 + 0.03), -0.0135, top + 0.008), (0, nail[1], nail[2] + 0.004)], 0.003, n=4)
        lib.sweep(p, CREAM, [(s * (w / 2 + 0.023), -0.0135, top), (s * (w / 2 + 0.037), -0.0135, top)], 0.0135, n=8)
    point = 0.075
    shape = [(-w / 2, top), (-w / 2, low), (0, low - point), (w / 2, low), (w / 2, top)]
    prism(p, CREAM, shape, back - thick, back)
    lib.sweep(p, CREAM, [(-w / 2, -0.0135, top), (w / 2, -0.0135, top)], 0.0135, n=8)                     # the cloth goes round the dowel
    art = cube.Picture(p, 1, 1, back - thick)

    def chevron(colour, z, tall):
        for s in (-1, 1):
            art.draw(colour, [(0, z - point), (s * w / 2, z), (s * w / 2, z + tall), (0, z - point + tall)])

    art.draw("terracotta", turned(0, 0.172, w, 0.030))
    art.draw("fabric_mustard", turned(0, 0.145, w, 0.010))
    art.draw("fabric_blue", *([(x - 0.05, 0.085), (x, 0.05), (x + 0.05, 0.085), (x, 0.12)] for x in (-0.15, -0.05, 0.05, 0.15)))
    art.draw("fabric_mustard", *([(x - 0.024, 0.085), (x, 0.068), (x + 0.024, 0.085), (x, 0.102)] for x in (-0.15, -0.05, 0.05, 0.15)))
    chevron("terracotta", 0.0, 0.026)
    chevron("fabric_pink", -0.032, 0.016)
    chevron("fabric_blue", -0.07, 0.018)
    strands = 17
    for k in range(strands):                                                                          # the fringe, each tuft knotted to the edge
        x = -w / 2 + w * (k + 0.5) / strands
        edge = low - point * (1 - abs(x) / (w / 2))
        foot = edge - 0.15 + 0.008 * (k % 2)
        half = w / strands / 2 * 0.86
        tone = CREAM if k % 4 else "terracotta"
        lib.skin(p, tone, [[Vector((x + sx * u, -0.0095 + sy * v, z)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                           for z, u, v in ((edge + 0.012, half * 0.7, 0.0062), (edge - 0.018, half * 0.75, 0.0066), (foot + 0.02, half, 0.0055), (foot, half * 0.7, 0.003))])
    return p


# ---- photos on a line ---------------------------------------------------------------------------------------------------------------

@piece("PhotoString")
def photo_string():
    """Six instant photos pegged to a cord between two hooks."""
    p = Prop("GD_PhotoString_01")
    half = cube.SPAN / 2 - 0.012
    line = cube.hung((-half, -0.02, 0), (half, -0.02, 0), 0.07, 10)
    for s in (-1, 1):
        cube.hook(p, "gold", s * half)
        lib.sweep(p, CREAM, [(s * half - 0.006, -0.02, 0), (s * half + 0.006, -0.02, 0)], 0.006, n=6)
    lib.sweep(p, CREAM, line, 0.0022, n=4)
    w, h, face = 0.108, 0.132, -0.0195
    for k in range(6):
        at = cube.along(line, (k + 0.5) / 6)
        mid = (at.x, at.z - h / 2 + 0.012)
        prism(p, "label_white", turned(*mid, w, h), face, face + 0.0015)
        art = cube.Picture(p, 0.092, 0.092, face, centre=(mid[0], mid[1] + 0.012))
        _snap(art, k)
        peg = ("wood_light", "cloth_red", "trailer_teal")[k % 3]
        for front, far in ((-0.0305, -0.0215), (-0.0185, -0.0095)):                                     # a peg's two halves, the cord and the photo between
            lib.prism(p, peg, [(at.x - 0.006, at.z - 0.022), (at.x + 0.006, at.z - 0.022), (at.x + 0.005, at.z + 0.022), (at.x - 0.005, at.z + 0.022)], front, far, plane="y")
        lib.prism(p, STEEL, turned(at.x, at.z + 0.006, 0.014, 0.004), -0.0312, -0.0088, plane="y")
    return p


def _snap(art, number):
    """What is in photo `number`: sea, two friends, a dog, a peak, a birthday cake, a tree."""
    sky, low = "tile_blue", -0.05
    if number == 0:
        art.fill(sky)
        art.disc("paint_yellow", 0.02, 0.02, 0.012, 10)
        art.draw("truck_blue", turned(0, -0.018, 0.1, 0.03))
        art.draw("straw", turned(0, -0.042, 0.1, 0.03))
        art.draw("paint_white", [(-0.026, -0.008), (-0.006, -0.008), (-0.018, 0.022)])
    elif number == 1:
        art.fill("fabric_pink")
        for x, skin, hair, coat in ((-0.018, "skin_dark", "hair_black", "fabric_mustard"), (0.018, "skin", "hair_blond", "truck_blue")):
            art.draw(coat, [(x - 0.019, low), (x + 0.019, low), (x + 0.013, -0.018), (x - 0.013, -0.018)])
            art.disc(hair, x, 0.004, 0.0165, 10)
            art.draw(skin, oval(x, -0.001, 0.0115, 0.0135, 9))
    elif number == 2:
        art.fill("grass")
        art.draw("tan", oval(0, -0.005, 0.022, 0.025, 10), [(-0.014, low), (0.014, low), (0.012, -0.02), (-0.012, -0.02)])
        for s in (-1, 1):
            art.draw("dark_brown", [(s * 0.014, 0.018), (s * 0.03, 0.01), (s * 0.026, -0.018), (s * 0.019, -0.008)])
            art.disc("black", s * 0.009, 0.001, 0.0032, 6)
        art.draw("cream", oval(0, -0.015, 0.011, 0.0095, 8))
        art.draw("black", oval(0, -0.011, 0.0045, 0.0032, 6))
    elif number == 3:
        art.fill("siding_yellow")
        art.draw("fabric_blue", [(-0.05, low), (0.05, low), (0.05, -0.015), (0.008, 0.03), (-0.05, -0.02)])
        art.draw("paint_white", [(-0.008, 0.0165), (0.008, 0.03), (0.02, 0.0175), (0.01, 0.012), (0.002, 0.0175)])
        art.draw("pine", [(-0.05, low), (0.05, low), (0.05, -0.036), (0.0, -0.026), (-0.05, -0.034)])
    elif number == 4:
        art.fill("grape_purple")
        art.draw("pink", turned(0, -0.022, 0.056, 0.03))
        art.draw("paint_white", turned(0, -0.008, 0.056, 0.008))
        for x in (-0.016, 0.0, 0.016):
            art.draw("paint_yellow", turned(x, 0.006, 0.0035, 0.02))
            art.draw("food_orange", [(x - 0.0035, 0.018), (x + 0.0035, 0.018), (x, 0.028)])
    else:
        art.fill("siding_blue")
        art.draw("grass", turned(0, -0.038, 0.1, 0.03))
        art.draw("bark", turned(0, -0.016, 0.007, 0.03))
        art.draw("food_orange", oval(0, 0.012, 0.023, 0.021, 10))


# ---- letter board -------------------------------------------------------------------------------------------------------------------

@piece("LetterBoard")
def letter_board():
    """A felt board with level grooves in an oak frame, three rows of white letters."""
    p = Prop("GD_LetterBoard_01")
    w, h = 0.406, 0.305                                                                                # 16 x 12 inches
    face = cube.framed(p, w, h, OAK, BLACK, border=0.016, depth=0.022, sunk=0.008)
    art = cube.Picture(p, w - 0.033, h - 0.033, face)
    rows = 10
    for k in range(1, rows):
        art.draw("rubber", turned(0, (k / rows - 0.5) * (h - 0.033), 0.38, 0.003))
    for text, z in (("BACK", 0.075), ("IN", 0.0), ("5 MIN", -0.075)):
        art.word("paint_white", text, 0, z, 0.052, 0.7)
    return p


# ---- flag ---------------------------------------------------------------------------------------------------------------------------

@piece("RainbowFlag")
def rainbow_flag():
    """A six-striped flag pinned up by its top corners: the cloth sags between them and hangs in shallow folds."""
    p = Prop("GD_WallFlag_01")
    stripes = ("label_red", "food_orange", "banana_yellow", "tractor_green", "truck_blue", "grape_purple")
    w, h, columns = 0.90, 0.54, 12
    thin = 0.002

    def at(i, j, behind):
        t, d = i / columns, j / len(stripes)
        sag = 0.022 * 4 * t * (1 - t) * (1 - 0.35 * d)
        fold = 0.010 * (0.35 + 0.65 * d) * (1 + cos(2 * pi * t * 4 + 0.5 * d))
        pinned = 1 - max(0.0, 1 - min(t, 1 - t) * 9) * (1 - d)
        return Vector(((t - 0.5) * w * (1 - 0.012 * d), -0.0025 - fold * pinned + (thin if behind else 0.0), h / 2 - h * d - sag))

    def faces(colour, corners):
        """A bent four-cornered piece as two triangles."""
        hol.facet(p, colour, corners[:3])
        hol.facet(p, colour, [corners[0], corners[2], corners[3]])

    for j, colour in enumerate(stripes):
        for i in range(columns):
            front = [at(i, j + 1, False), at(i + 1, j + 1, False), at(i + 1, j, False), at(i, j, False)]
            rear = [at(i, j, True), at(i + 1, j, True), at(i + 1, j + 1, True), at(i, j + 1, True)]
            faces(colour, front)
            faces(colour, rear)
        for i, turn in ((0, 1), (columns, -1)):
            side = [at(i, j, False), at(i, j, True), at(i, j + 1, True), at(i, j + 1, False)]
            hol.facet(p, colour, side[::turn])
    last = len(stripes)
    for i in range(columns):                                                                   # the top and bottom edges
        hol.facet(p, stripes[0], [at(i, 0, False), at(i + 1, 0, False), at(i + 1, 0, True), at(i, 0, True)])
        hol.facet(p, stripes[-1], [at(i + 1, last, False), at(i, last, False), at(i, last, True), at(i + 1, last, True)])
    for s in (-1, 1):
        lib.lathe(p, STEEL, [(-0.011, 0.006), (-0.006, 0.008), (0.0, 0.003)], centre=(s * (w / 2 - 0.012), h / 2 - 0.014), axis="y", n=8)
    return p


if __name__ == "__main__":
    common.palette_image()
    lib.run(PIECES, hol.FOLDER)
