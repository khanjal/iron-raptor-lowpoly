"""What people wore to an office in the 1950s: hats, a hair scarf, two pairs of glasses, a silk scarf, a bolo tie, a buttonhole flower, pens in a pocket and
a charm bracelet (docs/assets/briefs/worn.md, "The 1950s").

Run:  python art/scripts/worn_fifties.py
Each item's origin is its wear point, as in worn_hats.py, worn_head.py and worn_body.py.
"""

import sys
from math import cos, pi, radians, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import fresh_lib as lib
import holiday_lib as hol
import worn_forms as forms
import worn_head as head
import worn_lib as worn
from fresh_lib import Prop
from mathutils import Vector

PIECES, piece = lib.registry()
TEAL, WHITE, STRAW, RED, GOLD, BLACK = "trailer_teal", "paint_white", "straw", "cloth_red", "gold", "black"


# ---- hats ----------------------------------------------------------------------------------------------------------------------------

@piece("PillboxHat")
def pillbox_hat():
    """A stiff round hat without a brim: straight sides, a flat top and a flat bow in front."""
    p = Prop("GW_PillboxHat_01")
    rows = [worn.ring(s, z) for s, z in ((1.05, -.006), (1.07, .004), (1.08, .066), (1.09, .128), (1.05, .138))]
    worn.shell(p, rows, TEAL, "siding_green", top=(0, 0, .140))
    y = -forms.HEAD_Y * 1.085
    for side in (1, -1):
        wing = [(side * x, y - d, .064 + z) for x, d, z in ((.006, .004, .010), (.052, -.004, .030), (.060, -.006, .000), (.052, -.004, -.030), (.006, .004, -.010))]
        back = [(x, q + .012, z) for x, q, z in wing]
        lib.skin(p, WHITE, [back, wing])
    lib.block(p, WHITE, (-.012, y - .012, .050), (.012, y + .010, .078), cut=.004)
    return p


@piece("Boater")
def boater():
    """A stiff straw hat: a flat brim, a flat crown, and a striped ribbon round it."""
    p = Prop("GW_Boater_01")
    rim = worn.ring(1.05, .004)
    edge = [Vector((q.x * 1.46, q.y * 1.42, .004)) for q in rim]
    worn.brim(p, rim, edge, STRAW, "hay", thick=.007)
    rows = [worn.ring(s, z) for s, z in ((1.05, -.003), (1.05, .008), (1.05, .024), (1.05, .038), (1.05, .054), (1.05, .134), (1.02, .140))]
    ribbon = ("navy", RED, "navy")
    worn.shell(p, rows, lambda i, _j: ribbon[i - 1] if 1 <= i <= 3 else STRAW, "hay", top=(0, 0, .140), lined=6)
    return p


@piece("BowlerHat")
def bowler_hat():
    """A hard felt hat: a round crown, and a narrow brim rolled up at the sides."""
    p = Prop("GW_BowlerHat_01")
    rim = worn.ring(1.05, .002)
    middle = [Vector((q.x * 1.20, q.y * 1.20, .002)) for q in rim]
    edge = [Vector((q.x * 1.36, q.y * 1.33, .006 + .20 * max(0.0, abs(q.x) - .07))) for q in rim]
    worn.brim(p, rim, [middle, edge], BLACK, "rubber")
    rows = [worn.ring(s, z) for s, z in ((1.05, -.004), (1.05, .028), (1.05, .070), (1.00, .110), (.84, .144), (.52, .168))]
    worn.shell(p, rows, lambda i, _j: "grey_suit" if i == 0 else BLACK, "rubber", top=(0, 0, .176))
    return p


def dot(p, corners, across, size=.0072):
    """A round spot painted in the middle of a face, `across` of the way over it."""
    a, b, c, d = corners
    spot = a.lerp(b, across).lerp(d.lerp(c, across), .5)
    side, along = (b - a).normalized(), (d - a).normalized()
    out = side.cross(along)
    if out.dot(spot) < 0:
        side, out = -side, -out
    hol.facet(p, WHITE, [spot + (side * cos(pi * n / 3) + along * sin(pi * n / 3)) * size + out * worn.LIFT for n in range(6)])


@piece("HairScarf")
def hair_scarf():
    """A dotted scarf folded to a band over the hair and tied on top, its two ends standing up."""
    p = Prop("GW_HairScarf_01")
    path = [Vector((x, 0, z * .99)) for x, _y, z in forms.arch(low=.10)]
    half, thick = .030, .007
    rows = []
    for k, here in enumerate(path):
        run = (path[min(k + 1, len(path) - 1)] - path[max(k - 1, 0)]).normalized()
        out = Vector((-run.z, 0, run.x))
        if out.dot(here) < 0:
            out = -out
        rows.append([here + Vector((0, y, 0)) + out * o for y, o in ((-half, 0), (-half * .8, thick), (half * .8, thick), (half, 0))])
    lib.skin(p, RED, rows)
    for k in range(1, len(rows) - 2):
        dot(p, rows[k][1:3] + rows[k + 1][2:0:-1], .28 if k % 2 else .74)
    top = path[len(path) // 2].z + .004
    hol.ball(p, RED, (0, 0, top + .012), .020, n=7)
    for side in (1, -1):
        ears = [[(side * x, y - w, z), (side * x, y, z + t), (side * x, y + w, z), (side * x, y, z - t)]
                for x, y, z, w, t in ((.006, 0, top + .012, .008, .006), (.034, -.004, top + .034, .024, .006), (.060, -.006, top + .052, .020, .005), (.084, -.006, top + .060, .002, .002))]
        lib.skin(p, RED, ears)
    return p


# ---- glasses -------------------------------------------------------------------------------------------------------------------------

@piece("GlassesBrowline")
def glasses_browline():
    """A heavy bar along the brow, and thin wire round the rest of each lens."""
    p = head.eyeglasses("GW_GlassesBrowline_01", "metal_galv", "clear_glass", [(-.033, .016), (-.034, -.006), (-.022, -.024), (.016, -.026), (.034, -.010), (.038, .018)],
                        thick=.0026, bridge=.012)
    y = head.LENS_Y
    for side in (1, -1):
        bar = [(side * (head.EYE_X + x), y - .005, z) for x, z in ((-.036, .013), (-.018, .0215), (.014, .0235), (.046, .020))]
        lib.sweep(p, BLACK, bar, [.0052, .0066, .0070, .0062], n=6)
        lib.sweep(p, BLACK, [(side * (head.HINGE_X - .004), y, .014), (side * (head.HINGE_X + .012), y + .010, .010), (side * .126, .058, .0065), (side * .132, .140, .003)], .0046, n=4)
    return p


@piece("GlassesReading")
def glasses_reading():
    """Half-moon reading glasses: flat on top, low on the nose, to look over."""
    p = Prop("GW_GlassesReading_01")
    low = .012
    outline = [(.034, -.006), *[(.034 * cos(t), -.006 - low - .016 * sin(t)) for t in (radians(a) for a in (18, 54, 90, 126, 162))], (-.034, -.006)]
    head.rims(p, GOLD, "clear_glass", outline, thick=.0030, bridge=-.004)
    for side in (1, -1):
        y = head.LENS_Y
        lib.sweep(p, GOLD, [(side * (head.EYE_X + .033), y, -.007), (side * (head.HINGE_X + .008), y + .008, -.004), (side * .125, .055, .002), (side * .131, .140, .000),
                            (side * .129, .168, -.026)], .0026, n=4)
    return p


# ---- neck and chest ------------------------------------------------------------------------------------------------------------------

@piece("SilkScarf")
def silk_scarf():
    """A small silk scarf round the neck, knotted at the side with two pointed ends."""
    p = Prop("GW_SilkScarf_01")
    roll = [(.084 * sin(2 * pi * k / 14), .006 - .084 * cos(2 * pi * k / 14), .004 - .012 * cos(2 * pi * k / 14)) for k in range(14)]
    lib.sweep(p, "label_blue", roll, .017, n=6, closed=True)
    knot = Vector((.050, -.066, -.010))
    hol.ball(p, "label_blue", knot, .021, n=7)
    for (dx, dz), length, y in (((.55, -.55), .100, -.004), ((-.10, -.80), .110, -.010)):
        way = Vector((dx, 0, dz)).normalized()
        side = Vector((-way.z, 0, way.x))
        spread = [(.10, .010), (.45, .030), (.80, .030), (1.0, .003)]
        rings = []
        for share, half in spread:
            here = knot + way * length * share + Vector((0, y - .36 * length * share, 0))
            rings.append([here - side * half, here + Vector((0, -.004, 0)), here + side * half, here + Vector((0, .002, 0))])
        for k, colour in enumerate(("label_blue", "label_blue", WHITE)):
            lib.skin(p, colour, rings[k:k + 2])
    return p


@piece("BoloTie")
def bolo_tie():
    """A braided cord with a silver clasp and two tipped ends."""
    p = Prop("GW_BoloTie_01")
    cord = [Vector(q) + Vector((0, -.003, 0)) for q in forms.STRAND[:7]]
    for side in (1, -1):
        upper = [Vector((side * q.x, q.y, q.z)) for q in cord]
        down = [(side * .030, -.158, -.128), (side * .0085, -.170, -.160), (side * .0085, -.186, -.200), (side * .011, -.190, -.262), (side * .012, -.190, -.318)]
        lib.sweep(p, BLACK, [*upper, *[Vector(q) for q in down]], .0036, n=5)
        x, y, z = down[-1]
        lib.lathe(p, "metal_galv", [(z - .030, .0018), (z - .026, .0050), (z + .004, .0054)], centre=(x, y), n=6)
    worn.disc(p, "metal_galv", (0, -.170, -.166), .021, .012, n=12, squash=1.3)
    worn.disc(p, "trailer_teal", (0, -.180, -.166), .013, .006, n=8, squash=1.35)
    return p


@piece("Carnation")
def carnation():
    """A carnation in a buttonhole: a ruffled head, its green cup, a stem and a leaf."""
    p = Prop("GW_Carnation_01")
    for count, radius, y, lean in ((9, .0300, -.006, .30), (7, .0215, -.011, .55), (5, .0125, -.015, .9)):
        for k in range(count):
            turn = 2 * pi * k / count + lean
            way, across = Vector((cos(turn), 0, sin(turn))), Vector((-sin(turn), 0, cos(turn)))
            foot = Vector((0, y + .004, .012))
            rim = [foot + way * .003, foot + way * radius * .9 + across * radius * .46 + Vector((0, -.006, 0)), foot + way * radius * .84 + Vector((0, -.010, 0)),
                   foot + way * radius * .9 - across * radius * .46 + Vector((0, -.006, 0))]
            worn.two_sided(p, RED if count != 7 else "berry_red", rim, apart=.0014)
    hol.ball(p, "berry_red", (0, -.017, .012), .0065, n=6)
    lib.lathe(p, "leaf_dark", [(-.034, .0026), (-.014, .0038), (-.004, .0085)], centre=(0, -.005), n=6)
    lib.lathe(p, "leaf_dark", [(.004, .012), (-.004, .010)], centre=(0, .012), axis="y", n=8)
    worn.flat(p, "plant_green", [(.001, -.022), (.018, -.010), (.030, -.014), (.018, -.024)], -.002, .003)
    return p


@piece("PocketPens")
def pocket_pens():
    """A clerk's pocket guard with a flap, two pens and a pencil in it."""
    p = Prop("GW_PocketPens_01")
    worn.flat(p, "enamel_white", lib.chamfered(0, -.020, .030, .032, .004), .002, .008, bevel=.001)
    worn.flat(p, "enamel_white", lib.chamfered(0, -.026, .0285, .025, .004), -.005, .0125, bevel=.001)         # the pocket, its mouth under the flap
    for x, tall, colour, tip in ((-.016, .040, RED, GOLD), (.000, .046, "navy", "metal_galv"), (.016, .050, "paint_yellow", "pink")):
        lib.lathe(p, colour, [(-.008, .0042), (tall - .008, .0042)], centre=(x, -.010), n=6)
        lib.lathe(p, tip, [(tall - .009, .0044), (tall, .0034)], centre=(x, -.010), n=6)
    for x in (-.016, .000):
        lib.block(p, GOLD if x < 0 else "metal_galv", (x - .0014, -.0175, .004), (x + .0014, -.0135, .034))
    lib.skin(p, "enamel_white", [[(-.030, y - d, z), (.030, y - d, z), (.030, y + d, z), (-.030, y + d, z)] for y, z, d in ((-.002, .012, .002), (-.0175, .012, .002))]
             + [[(-.029, y - .002, z), (.029, y - .002, z), (.029, y + .002, z), (-.029, y + .002, z)] for y, z in ((-.0185, .004), (-.0185, -.014))])
    return p


# ---- wrist ---------------------------------------------------------------------------------------------------------------------------

@piece("CharmBracelet")
def charm_bracelet():
    """A chain with a heart, a star, a bell and a coin hanging from it."""
    p = Prop("GW_CharmBracelet_01")
    r = forms.WRIST + .004
    count = 20
    for k in range(count):
        a, b = (Vector((0, r * cos(t), r * sin(t))) for t in (2 * pi * (k - .12) / count, 2 * pi * (k + 1.12) / count))
        out = (a + b).normalized()
        across = Vector((1, 0, 0)) * (.0044 if k % 2 else .0020)
        up = out * (.0018 if k % 2 else .0040)
        waist = [(a + b) / 2 + q for q in (across, up, -across, -up)]
        for here, after in zip(waist, waist[1:] + waist[:1]):
            hol.facet(p, GOLD, (here, after, b))
            hol.facet(p, GOLD, (after, here, a))
    shapes = (worn.heart(.017, steps=5), worn.star(5, .0095, .0042), lib.oval(10, .0080, .0080), [(-.0075, -.008), (.0075, -.008), (.0052, .005), (0, .009), (-.0052, .005)])
    for k, outline in enumerate(shapes):
        turn = radians(215 + 37 * k)
        out, along = Vector((0, cos(turn), sin(turn))), Vector((0, -sin(turn), cos(turn)))
        middle = out * (r + .0135)
        sides = [[middle + Vector((1, 0, 0)) * u - out * v + along * d for u, v in outline] for d in (-.0013, .0013)]
        lib.skin(p, ("berry_red", "golden", "metal_galv", "golden")[k], sides)
        lib.sweep(p, GOLD, [out * (r - .001), out * (r + .0075)], .0014, n=4)
    return p


if __name__ == "__main__":
    common.palette_image()
    lib.run(PIECES, worn.FOLDER)
