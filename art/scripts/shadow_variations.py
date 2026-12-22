"""Concepts for five more Shadows beside GP_Shadow_01 (docs/assets/briefs/shadow.md): Brim, Cowl, Wick, Creep and Plume. Nothing is exported.

Each is a body on the shared person skeleton and a cloth of its own (a second mesh on the same rig), so that the cloth can later be exchanged. Colors are roles
(shadow_shapes.Dark) that a scheme turns into swatches. shadow_sheets.py draws the sheets.

    make("cowl", coll, scheme="midnight")  ->  (rig, [body mesh, cloth mesh], scale)
"""

import math
import sys
from pathlib import Path

from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import humanoid_rig
import quadruped_rig
from fresh_mesh import blend, ellipse, mirrored
from fresh_people import HEAD, SIDES, Body, flat_foot, grown_eyes, long_fingers, plain_foot
from shadow_shapes import Cloth, Dark, around, outer, skirt_weights, strand

X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
COLLAR = [(1.46, "spine_03"), (1.54, "neck_01"), (1.62, HEAD)]

SOOT = ("shadow", "black", "rubber")
SCHEMES = {
    # role: swatch; body and cloth: (sides and undersides, fronts and backs, tops)
    "midnight": {"body": ("shadow", "black", "screen"), "cloth": ("shadow", "black", "screen"), "void": "shadow", "rim": "navy", "tip": "curtain_dark", "light": "glow_cyan"},
    "ash": {"body": SOOT, "cloth": ("shadow", "rubber", "metal_dark"), "void": "shadow", "rim": "metal_dark", "tip": "fur_grey", "light": "glow_white"},
    "ember": {"body": SOOT, "cloth": ("shadow", "hair_black", "rubber"), "void": "shadow", "rim": "rust_dark", "tip": "book_red", "light": "glow_red"},
    "dusk": {"body": SOOT, "cloth": ("shadow", "black", "rubber"), "void": "shadow", "rim": "grape_purple", "tip": "alien_violet", "light": "glow_violet"},
}


class Shadow(Body):
    """A body and its cloth, both painted by role."""

    def __init__(self):
        super().__init__()
        self.s = Dark()
        self.cloth = Dark()

    def hands(self, fingers):
        for side, sgn in SIDES:
            long_fingers(self, side, sgn, "body", fingers)

    def arms(self, profile):
        for side, sgn in SIDES:
            self.arm(side, sgn, profile, ["body"] * (len(profile) - 1))


def oval(rows):
    """A head table (Body.head) of plain ovals with no features: (z, half width, front y, back y)."""
    out = []
    for z, w, front, back in rows:
        mid = front * .35 + back * .65
        out.append((z, [(0, front, 0), (w * .52, front * .95 + mid * .05, 0), (w * .90, front * .62 + mid * .38, 0), (w, mid, 0),
                        (w * .88, back * .72 + mid * .28, 0), (w * .50, back * .96, 0), (0, back, 0)]))
    return out


def slash(skin, first, line, width, *, back=False, colour="light"):
    """A thin crack of light cut into the faces made since `first`: a broken line of (x, z), widest in its middle. back: on the back and not the front."""
    count = len(line) - 1
    sizes = [width * (.10 + .90 * (1 - abs(2 * k / count - 1))) for k in range(count + 1)]
    for (x0, z0), (x1, z1), a, b in zip(line, line[1:], sizes, sizes[1:]):          # level ends, so that one piece runs on into the next
        made = len(skin.inlays)
        skin.inlay(first, [(x0 - a, z0), (x0 + a, z0), (x1 + b, z1), (x1 - b, z1)], colour, where=(lambda c: c.y > .03) if back else (lambda c: c.y < 0))
        skin.inlays[made] = (outer(skin, first), *skin.inlays[made][1:])


def sleeve(skin, side, sgn, rings, tears=()):
    """A sleeve over the arm: (x, centre y, centre z, radius y, radius z) from the shoulder to the cuff, turned in at its end; tears: torn licks at the cuff,
    (how far round in y and z, length)."""
    stops = [(.15, "spine_03"), (.20, f"upperarm_{side}"), (.425, f"upperarm_{side}"), (.51, f"lowerarm_{side}")]

    def weights(p, _i=0):
        return blend(abs(p.x), stops)

    x, cy, cz, ry, rz = rings[-1]
    shape = [*rings, (x + .004, cy, cz, ry * .86, rz * .86), (x - .10, .067, 1.441, .034, .034)]
    points = [ellipse((sgn * a, b, c), d, e, 8, Y, Z) for a, b, c, d, e in shape]
    count = len(rings)
    skin.loft(points, lambda band, _s: "cloth" if band < count - 1 else ("rim" if band == count - 1 else "void"), weights)
    for v, w, length in tears:
        at = Vector((sgn * (x - .02), cy + ry * .90 * v, cz + rz * .90 * w))
        strand(skin, [at, at + Vector((sgn * length * .45, .020 * v, .012 * w)), at + Vector((sgn * length, .055 * v + .02, -.01))],
               [.034, .028, .012], f"lowerarm_{side}", count=5, face=(0, v, w), thick=.22)


# ==================================================================================================== Brim: the man in the hat
def brim(body):
    """Very tall and straight: a wide flat hat, no face at all, a high collar and a long coat split into two tails. The lit band of the hat is his only light."""
    s, c = body.s, body.cloth
    body.neck("body", .042, 1.60)
    body.head(oval([(0, .034, -.070, .036), (.040, .058, -.090, .062), (.100, .070, -.094, .084), (.160, .070, -.088, .086), (.205, .056, -.066, .070)]),
              {"chin": 1.560, "size": (1, 1, 1), "y": -.004}, "void")
    body.bare_body([(.93, .140, -.075, .092, "body"), (1.09, .105, -.066, .076, "body"), (1.24, .130, -.090, .092, "body"), (1.37, .180, -.104, .112, "body"),
                    (1.47, .200, -.060, .100, "body"), (1.52, .070, -.040, .060, "body")],
                   [(.82, .000, .066, .072), (.54, -.002, .046, .050), (.36, .018, .046, .054), (.14, .034, .034, .040), (.07, .036, .030, .034)], "body")
    body.arms([(.13, .050, .050), (.30, .040, .040), (.50, .034, .034), (.74, .020, .018)])
    body.hands(((.030, .225, .0125), (.064, .245, .0125), (.098, .210, .0115)))
    for side, sgn in SIDES:
        plain_foot(body, side, sgn, "body")
    hat(c)
    coat(c)


def hat(c):
    """A wide brim, lower in front, and a tall crown pinched in front, with a thin lit band."""
    def brim_ring(rx, ry, z, lift):
        # it dips in front and behind and lifts a little at the sides
        return [Vector((p.x, p.y, z + .13 * p.y - .10 * max(0.0, abs(p.y) / ry - .55) ** 2 + lift * (p.x / rx) ** 2)) for p in ellipse((0, -.010, 0), rx, ry, 16, X, Y, turn=0)]

    rings = [brim_ring(.085, .100, 1.716, 0), brim_ring(.215, .215, 1.712, .008), brim_ring(.345, .322, 1.704, .046), brim_ring(.350, .327, 1.714, .046),
             brim_ring(.318, .296, 1.719, .040), brim_ring(.104, .122, 1.736, 0)]
    c.loft(rings, lambda band, _s: ("void", "void", "tip", "tip", "cloth")[band], HEAD)

    def crown_ring(rx, ry, z, pinch):
        out = []
        for p in ellipse((0, -.004, 0), rx, ry, 12, X, Y, turn=0):
            front = max(0.0, -p.y / ry)
            out.append(Vector((p.x * (1 - pinch * front), p.y, z + .13 * p.y)))
        return out

    rings = [crown_ring(.104, .121, 1.722, 0), crown_ring(.103, .120, 1.768, 0), crown_ring(.1025, .1195, 1.776, 0), crown_ring(.098, .116, 1.850, .16),
             crown_ring(.086, .108, 1.915, .36), crown_ring(.060, .084, 1.934, .34), crown_ring(.024, .060, 1.900, .2)]
    c.loft(rings, lambda band, _s: "light" if band == 1 else "cloth", HEAD)


def coat(c):
    """A long coat: square shoulders, a collar that stands up round the jaw, sleeves, and a skirt in two halves, each going with its own leg."""
    trunk = [(1.545, .080, -.056, .084), (1.512, .178, -.074, .118), (1.455, .226, -.094, .134), (1.37, .208, -.128, .140), (1.24, .160, -.116, .118), (1.09, .134, -.092, .104),
             (.985, .160, -.098, .118)]
    first = len(c.faces)
    c.loft([around(z, w, front, back, 12) for z, w, front, back in trunk], "cloth", skirt_weights)
    for sgn in (1, -1):                                                     # lapels, down to one button
        c.inlay(first, [(sgn * .003, 1.14), (sgn * .010, 1.14), (sgn * .094, 1.42), (sgn * .078, 1.50), (sgn * .050, 1.50)], "rim", where=lambda p: p.y < 0)
    collar = [[Vector((p.x, p.y, p.z)) for p in around(z, w, front, back, 9, start=48, end=312)] for z, w, front, back in
              ((1.665, .140, -.128, .135), (1.590, .112, -.112, .112), (1.500, .108, -.090, .105))]
    for k, p in enumerate(collar[0]):                                       # its corners stand higher in front, and it is lower behind
        p.z += .022 if k in (0, 8) else (-.012 if k == 4 else 0)
    Cloth(c, collar, lambda _p: "spine_03", closed=False, thick=.010, edge="rim").sheet()
    for side, sgn in SIDES:
        sleeve(c, side, sgn, [(.14, .040, 1.430, .072, .072), (.215, .060, 1.438, .086, .088), (.45, .067, 1.441, .058, .056), (.60, .069, 1.441, .054, .050),
                              (.705, .072, 1.441, .062, .056)])
        rows = []
        for z, w, front, back, start, end in ((1.000, .150, -.094, .112, 8, 178), (.80, .205, -.125, .165, 20, 177), (.58, .250, -.140, .215, 30, 174),
                                              (.36, .290, -.150, .265, 38, 170)):
            rows.append([Vector((sgn * p.x, p.y, p.z)) for p in around(z, w, front, back, 8, start=start, end=end)])
        for k, drop in enumerate((.02, -.05, .03, -.03, .04, -.02, .02, -.04)):
            rows[-1][k].z += drop
        if sgn < 0:
            rows = [row[::-1] for row in rows]
        tongues = [(0, 1, (.01, -.01, -.11), (0, 0, 0)), (1, 3, (.02, .01, -.20), (.01, 0, 0)), (3, 4, (.02, .03, -.12), (0, 0, 0)),
                   (4, 6, (.02, .07, -.21), (0, .01, 0)), (6, 7, (-.01, .08, -.14), (0, 0, 0))]
        if sgn < 0:
            tongues = [(7 - b, 7 - a, (-r[0], r[1], r[2]), (-bend[0], bend[1], bend[2])) for a, b, r, bend in tongues]
        Cloth(c, rows, skirt_weights, closed=False, thick=.010, edge="rim").sheet(tongues)


# ==================================================================================================== Cowl: the hooded one
HOOD = [   # (x, y, z) from the top round one side to the bottom, from deep inside, round the rim and back to the nape, where it falls to a soft point
    [(0, -.080, 1.800), (.042, -.080, 1.788), (.070, -.070, 1.735), (.072, -.062, 1.665), (.058, -.060, 1.605), (.036, -.060, 1.565), (0, -.060, 1.555)],
    [(0, -.232, 1.788), (.040, -.226, 1.770), (.076, -.206, 1.715), (.086, -.184, 1.645), (.074, -.168, 1.570), (.042, -.158, 1.515), (0, -.156, 1.498)],
    [(0, -.250, 1.816), (.052, -.240, 1.792), (.096, -.212, 1.724), (.108, -.186, 1.642), (.094, -.168, 1.556), (.052, -.156, 1.492), (0, -.154, 1.470)],
    [(0, -.160, 1.896), (.070, -.148, 1.862), (.126, -.115, 1.775), (.148, -.090, 1.665), (.154, -.085, 1.530), (.096, -.110, 1.475), (0, -.125, 1.455)],
    [(0, -.040, 1.926), (.076, -.030, 1.886), (.134, .000, 1.790), (.160, .022, 1.668), (.182, .030, 1.522), (.120, .020, 1.470), (0, -.020, 1.450)],
    [(0, .085, 1.872), (.060, .090, 1.838), (.108, .110, 1.750), (.140, .135, 1.645), (.172, .152, 1.514), (.120, .150, 1.470), (0, .120, 1.450)],
    [(0, .158, 1.768), (.028, .162, 1.750), (.058, .182, 1.690), (.088, .208, 1.612), (.120, .230, 1.514), (.082, .230, 1.480), (0, .222, 1.462)],
]


def cowl(body):
    """Broad and stooped like a monk: a deep pointed hood with two small eyes far inside it, a mantle, wide sleeves, a robe that ends in torn wisps."""
    c = body.cloth
    body.neck("body", .042, 1.60)
    first = body.head(oval([(0, .034, -.070, .040), (.050, .060, -.092, .066), (.110, .072, -.094, .086), (.170, .068, -.084, .084), (.215, .050, -.056, .064)]),
                      {"chin": 1.548, "size": (1, 1, 1), "y": -.036}, "void")
    hit = body.s.surface(first)
    for sgn in (1, -1):
        at = (sgn * .029, 1.548 + .118)
        body.eye(hit, *at, .015, .0085, "light", tilt=-14, lift=.005, bone=body.turns(hit, *at))
    body.bare_body([(.93, .140, -.075, .092, "body"), (1.46, .200, -.060, .100, "body"), (1.52, .070, -.040, .060, "body")],
                   [(.82, .000, .064, .070), (.50, .002, .042, .046), (.30, .024, .040, .046), (.07, .036, .026, .030)], "body")
    body.arms([(.13, .050, .050), (.30, .040, .040), (.50, .032, .032), (.74, .019, .017)])
    body.hands(((.030, .260, .0125), (.064, .285, .0125), (.098, .240, .0115)))
    for side, sgn in SIDES:
        plain_foot(body, side, sgn, "body")
    c.loft([mirrored(row) for row in HOOD], lambda band, _s: ("void", "tip", "cloth", "cloth", "cloth", "cloth")[band],
           lambda p, _i: blend(p.z, [(1.50, "spine_03"), (1.56, "neck_01"), (1.64, HEAD)]))
    mantle(c)
    robe(c)
    for side, sgn in SIDES:
        sleeve(c, side, sgn, [(.17, .064, 1.436, .074, .070), (.23, .067, 1.441, .074, .072), (.42, .072, 1.441, .066, .064), (.56, .086, 1.439, .090, .080),
                              (.680, .110, 1.436, .128, .102)], tears=((1, .1, .15), (.5, -.8, .10), (.5, .85, .11)))


def mantle(c):
    """The shoulder cape: in the rest pose its sides lie along the raised arms, and they come down with them."""
    def weights(p):
        share = max(0.0, min(1.0, (abs(p.x) - .14) / .13))
        return {"spine_03": 1.0 - share, "upperarm_l" if p.x > 0 else "upperarm_r": share} if share else "spine_03"

    rows = []
    for w, front, back, hang, along in ((.140, -.100, .170, 1.475, 1.556), (.210, -.150, .236, 1.462, 1.548), (.300, -.170, .262, 1.400, 1.534),
                                        (.385, -.180, .272, 1.285, 1.526)):
        row = around(0, w, front, back, 16)
        for p in row:
            side = min(1.0, abs(p.x) / w) ** 3
            p.z = hang + (along - hang) * side
        rows.append(row)
    tongues = [(15, 17, (0, -.02, -.10), (0, 0, 0)), (1, 2, (.01, 0, -.07), (0, 0, 0)), (14, 15, (-.01, 0, -.07), (0, 0, 0)), (3, 5, (.075, .01, -.02), (0, 0, 0)),
               (11, 13, (-.075, .01, -.02), (0, 0, 0)), (6, 7, (.02, .02, -.09), (0, 0, 0)), (9, 10, (-.02, .02, -.09), (0, 0, 0)), (7, 9, (0, .04, -.17), (0, .01, 0))]
    Cloth(c, rows, weights, closed=True).sheet(tongues)


def robe(c):
    """From the chest to the knees in one closed skirt, then long torn strips to the ankles: the legs show between them and the run has room."""
    rows = [around(z, w, front, back, 16) for z, w, front, back in ((1.40, .200, -.122, .140), (1.06, .166, -.112, .124),
            (.88, .206, -.132, .158), (.70, .238, -.152, .192), (.52, .262, -.166, .222))]
    for k, p in enumerate(rows[-1]):
        p.z += (.10, .06, -.02, .02, -.04, .01, -.02, .02, -.03, .02, -.02, .01, -.04, .02, -.02, .06)[k]
    tongues = [(1, 2, (.02, -.01, -.24), (.01, 0, 0)), (14, 15, (-.02, -.01, -.24), (-.01, 0, 0)), (2, 4, (.05, -.01, -.40), (.02, 0, 0)),
               (12, 14, (-.05, -.01, -.40), (-.02, 0, 0)), (4, 5, (.04, .02, -.25), (0, 0, 0)), (11, 12, (-.04, .02, -.25), (0, 0, 0)),
               (5, 7, (.04, .07, -.40), (.02, .01, 0)), (9, 11, (-.04, .07, -.40), (-.02, .01, 0)), (7, 9, (0, .12, -.40), (0, .02, 0))]
    first = len(c.faces)
    Cloth(c, rows, skirt_weights, closed=True).sheet(tongues)
    slash(c, first, [(.002, 1.10), (-.014, 1.00), (.014, .90), (-.012, .79), (.004, .68)], .013, back=True)     # a tear up the back


# ==================================================================================================== Wick: the small one
def wick(body):
    """Child sized: a head that burns away upwards like a candle in a draft, two upright eyes set low, a cape too long for it and a scarf that never
    hangs still. The cape makes a bell of it, so that from the front it is a candle and not a small Grey."""
    s, c = body.s, body.cloth
    body.neck("body", .034, 1.56)
    rows = [(0, .080, -.110, .070), (.050, .136, -.150, .116), (.120, .172, -.170, .156), (.205, .178, -.168, .186), (.285, .156, -.136, .206),
            (.355, .122, -.080, .214), (.430, .088, -.010, .206), (.510, .058, .056, .204), (.590, .032, .112, .200)]
    first = body.head(oval(rows), {"chin": 1.455, "size": (1, 1, 1), "y": -.004}, "body")
    strand(s, [(0, .128, 1.950), (-.010, .160, 2.080), (.022, .205, 2.170), (.004, .280, 2.230), (.034, .365, 2.235)], [.058, .048, .038, .028, .013], HEAD, count=8,
           face=(1, .4, 0), thick=.8, colours=("body", "rim", "light"))
    for sgn in (1, -1):                                                    # licks that rise off both sides of the head, so that it is a flame from the front too
        for x, y, z, out, rise, width in ((.110, .040, 1.660, .105, .30, .092), (.085, .110, 1.770, .070, .30, .080)):
            strand(s, [(sgn * (x - .02), y, z), (sgn * (x + out * .70), y + .035, z + rise * .34), (sgn * (x + out * .80), y + .075, z + rise * .70),
                       (sgn * (x + out * 1.25), y + .135, z + rise)], [width, width * .82, width * .48, width * .17], HEAD, count=7, face=(0, 1, 0), thick=.6,
                   colours=("body", "rim", "tip"))
    hit = s.surface(first)
    for sgn in (1, -1):
        at = (sgn * .064, 1.455 + .140)
        body.eye(hit, *at, .013, .034, "light", tilt=0, lift=.006, bone=body.turns(hit, *at))
    body.bare_body([(.93, .112, -.066, .080, "body"), (1.09, .092, -.066, .070, "body"), (1.24, .106, -.080, .080, "body"), (1.37, .124, -.078, .088, "body"),
                    (1.46, .130, -.050, .082, "body"), (1.51, .056, -.036, .050, "body")],
                   [(.82, .000, .050, .056), (.54, -.002, .036, .040), (.36, .014, .038, .044), (.14, .034, .032, .036), (.07, .036, .030, .034)], "body")
    body.arms([(.09, .038, .038), (.20, .042, .042), (.45, .030, .030), (.62, .032, .030), (.74, .023, .021)])
    body.hands(((.030, .225, .0165), (.066, .240, .0165), (.102, .210, .0155)))
    for side, sgn in SIDES:
        plain_foot(body, side, sgn, "body")
    cape(c)
    scarf(c)


def cape(c):
    """A cape too long for it, closed in front: a bell that hides all but the feet, torn along its hem and longest behind."""
    rows = [around(z, w, front, back, 14) for z, w, front, back in ((1.490, .112, -.090, .104), (1.410, .168, -.130, .146), (1.240, .190, -.156, .182),
            (1.000, .232, -.186, .234), (.740, .284, -.214, .296), (.460, .330, -.236, .362))]
    for k, p in enumerate(rows[-1]):
        p.z += (.09, .03, -.02, .02, -.03, .02, -.02, .01, -.03, .02, -.02, .03, -.02, .05)[k]
    tongues = [(1, 2, (.02, -.01, -.18), (0, 0, 0)), (2, 4, (.05, .0, -.33), (.01, 0, 0)), (4, 5, (.03, .02, -.18), (0, 0, 0)), (5, 7, (.03, .10, -.35), (0, .01, 0)),
               (7, 9, (-.02, .20, -.40), (0, .02, 0)), (9, 10, (-.03, .05, -.20), (0, 0, 0)), (10, 12, (-.05, .01, -.31), (-.01, 0, 0)),
               (12, 13, (-.03, -.01, -.18), (0, 0, 0))]
    first = len(c.faces)
    Cloth(c, rows, skirt_weights, closed=True).sheet(tongues)
    slash(c, first, [(.002, 1.18), (.016, 1.09), (-.014, .99), (.012, .89), (-.004, .78)], .017, back=True)


def scarf(c):
    """A thick ring round the neck and one long end that streams behind."""
    c.part()
    rows = []
    for k in range(12):
        t = 2 * math.pi * k / 12
        way = Vector((math.sin(t), -math.cos(t), 0))
        ring = ellipse(Vector((way.x * .098, .006 + way.y * .096, 1.488 + .014 * way.y)), .040, .036, 5, way, Z)
        rows.append([c.vert(p, "spine_03") for p in ring])
    for low, high in zip(rows, rows[1:] + rows[:1]):
        for j in range(5):
            c.face((low[j], low[(j + 1) % 5], high[(j + 1) % 5], high[j]), "rim")
    strand(c, [(.050, .090, 1.490), (.100, .190, 1.480), (.090, .300, 1.430), (.135, .400, 1.440), (.115, .520, 1.370)], [.048, .056, .052, .046, .028], "spine_03",
           count=8, face=(.6, 0, 1), thick=.16, colours=("rim", "rim", "tip"))


# ==================================================================================================== Creep: the one that crouches
def creep(body):
    """Bent double even when it stands: a hump with a mane of smoke, a long blind head hung low in front, arms to the shins, and a crack of light down its chest
    and the small of its back."""
    s, c = body.s, body.cloth
    first = len(s.faces)
    body.bare_body([(.93, .128, -.062, .104, "body"), (1.06, .090, -.050, .100, "body"), (1.18, .124, -.090, .150, "body"), (1.30, .190, -.130, .226, "body"),
                    (1.42, .246, -.138, .290, "body"), (1.525, .212, -.118, .296, "body"), (1.605, .120, -.060, .236, "body")],
                   [(.84, -.030, .074, .092), (.64, -.066, .050, .060), (.55, -.066, .046, .050), (.45, -.022, .038, .046), (.28, .060, .024, .032),
                    (.14, .058, .020, .026), (.07, .036, .024, .028)], "body")
    for i in range(first, len(s.faces)):                                                                             # no light patch on top of the thighs
        if .74 < sum(s.verts[v][2] for v in s.faces[i]) / len(s.faces[i]) < .94:
            s.colours[i] = "plain"
    slash(s, first, [(.004, 1.400), (-.020, 1.345), (.016, 1.290), (-.014, 1.215), (.010, 1.140), (-.002, 1.050)], .015)
    slash(s, first, [(0, 1.300), (.014, 1.240), (-.012, 1.170), (.010, 1.090), (-.004, .985)], .013, back=True)
    rings = [ellipse((0, y, z), rx, rz, 8, X, (0, a, b)) for y, z, rx, rz, a, b in ((.060, 1.490, .124, .100, .5, .86), (-.090, 1.505, .084, .080, .35, .94),
             (-.165, 1.500, .066, .066, .2, .98))]
    s.loft(rings, "body", lambda p, _i: blend(-p.y, [(-.02, "spine_03"), (.08, "neck_01"), (.14, HEAD)]))
    skull = [(-.090, 1.550, .046, .046), (-.135, 1.552, .092, .080), (-.205, 1.532, .112, .092), (-.285, 1.486, .106, .088), (-.350, 1.424, .084, .072),
             (-.390, 1.366, .054, .048)]
    s.loft([ellipse((0, y, z), rx, rz, 8, X, (0, -.62, .78)) for y, z, rx, rz in skull], lambda band, side: "rim" if side == 1 and band else "body", HEAD)
    body.arms([(.12, .072, .072), (.21, .086, .082), (.34, .050, .048), (.452, .036, .036), (.50, .046, .044), (.61, .050, .046), (.74, .026, .022)])
    body.hands(((.026, .365, .0170), (.066, .405, .0170), (.106, .340, .0160)))
    for side, sgn in SIDES:
        flat_foot(body, side, sgn, "body")
        strand(s, [(sgn * .50, .095, 1.441), (sgn * .44, .160, 1.446), (sgn * .39, .215, 1.436), (sgn * .33, .250, 1.440)], [.040, .040, .026, .010], f"lowerarm_{side}",
               count=6, face=(0, 0, 1), thick=.4, colours=("body", "rim", "tip"))
    mane(c)


def mane(c):
    """A mane of smoke: broad licks along the ridge of the back that lie one over the next and stream backwards, and shorter ones over each shoulder blade."""
    ridge = ((.070, 1.560, .27, .34, .085), (.170, 1.560, .32, .24, .095), (.250, 1.500, .33, .08, .090), (.280, 1.395, .28, -.10, .075), (.225, 1.285, .20, -.24, .055))
    for number, (y, z, length, rise, width) in enumerate(ridge):
        off = .030 * (-1) ** number
        path = [(0, y - .05, z - .03), (off, y + length * .38, z + length * .45 * rise), (off * 1.6, y + length * .80, z + length * .75 * rise),
                (off * .6, y + length * 1.12, z + length * (rise + .20))]                                              # smoke: the ends turn upwards
        strand(c, path, [width * .9, width, width * .66, width * .26], "spine_03", count=7, face=(1, 0, 0), thick=.42)
    for x, y, z, length, rise, out in ((.120, .090, 1.555, .26, .46, .120), (.175, .090, 1.500, .26, .30, .130), (.160, .190, 1.420, .24, .05, .120)):
        for sgn in (1, -1):
            strand(c, [(sgn * x, y - .03, z - .02), (sgn * (x + out * .45), y + length * .40, z + length * .4 * rise),
                       (sgn * (x + out * .75), y + length * .78, z + length * .75 * rise), (sgn * (x + out * 1.15), y + length, z + length * (rise + .25))],
                   [.066, .066, .044, .018], "spine_03", count=6, face=(sgn, 0, .8), thick=.40)


# ==================================================================================================== Plume: the one with horns of smoke
def plume(body):
    """A wide wedge on a wasp waist: a blank oval split by one upright line of light, two horns of smoke, tatters along the arms, and below the waist only a
    train of smoke."""
    s, c = body.s, body.cloth
    body.neck("body", .036, 1.61)
    first = body.head(oval([(0, .022, -.074, .010), (.045, .050, -.094, .050), (.105, .070, -.100, .078), (.170, .076, -.096, .092), (.225, .062, -.074, .082),
                            (.255, .036, -.040, .056)]), {"chin": 1.560, "size": (1, 1, 1), "y": -.004}, "body")
    slash(s, first, [(0, 1.785), (0, 1.735), (0, 1.690), (0, 1.605)], .0075)
    for sgn in (1, -1):                                                    # each horn grows out of the whole side of the skull and splits in two like a flame
        strand(s, [(sgn * .022, .020, 1.700), (sgn * .078, .040, 1.800), (sgn * .138, .085, 1.905), (sgn * .128, .150, 2.025), (sgn * .165, .200, 2.150)],
               [.060, .066, .056, .040, .018], HEAD, count=9, face=(0, 1, -.3), thick=.62, colours=("body", "rim", "tip"))
        strand(s, [(sgn * .110, .080, 1.850), (sgn * .180, .125, 1.925), (sgn * .205, .180, 2.010), (sgn * .250, .225, 2.060)], [.044, .042, .028, .010], HEAD,
               count=6, face=(0, 1, -.3), thick=.55, colours=("body", "rim", "tip"))
    first = len(s.faces)
    body.bare_body([(.93, .118, -.064, .080, "body"), (1.08, .064, -.048, .058, "body"), (1.20, .092, -.082, .078, "body"), (1.33, .164, -.112, .112, "body"),
                    (1.45, .222, -.070, .118, "body"), (1.51, .130, -.038, .092, "body"), (1.55, .044, -.028, .048, "body")],
                   [(.82, .000, .054, .060), (.60, -.004, .038, .042), (.50, -.004, .035, .038), (.38, .018, .034, .040), (.24, .034, .018, .022), (.13, .036, .006, .008)],
                   "body")
    slash(s, first, [(0, 1.46), (0, 1.36), (0, 1.25), (0, 1.10)], .010, back=True)
    body.arms([(.13, .054, .054), (.21, .062, .060), (.34, .034, .032), (.452, .025, .025), (.50, .033, .031), (.62, .025, .022), (.74, .017, .015)])
    body.hands(((.030, .290, .0120), (.064, .325, .0120), (.098, .265, .0110)))
    for side, sgn in SIDES:
        x = sgn * .092                                                      # a wisp where each foot would be, so that its steps still show
        strand(s, [(x, .020, .420), (x + sgn * .02, .000, .270), (x - sgn * .005, -.030, .130), (x + sgn * .015, -.110, .008)], [.034, .036, .026, .010],
               f"calf_{side}", count=7, face=(sgn, .3, 0), thick=.5, colours=("body", "rim", "tip"))
        strand(c, [(sgn * .150, .060, 1.460), (sgn * .240, .105, 1.545), (sgn * .262, .180, 1.650), (sgn * .325, .250, 1.700)], [.070, .066, .044, .016], "spine_03",
               count=7, face=(0, 1, 0), thick=.5)
        for at, length, width in ((.30, .34, .060), (.47, .42, .066), (.62, .34, .052)):      # tatters along the arms, trailing back once these hang
            bone = f"upperarm_{side}" if at < .45 else f"lowerarm_{side}"
            strand(c, [(sgn * at, .070, 1.441), (sgn * (at + length * .22), .170, 1.438), (sgn * (at + length * .60), .215, 1.444), (sgn * (at + length), .290, 1.436)],
                   [width, width, width * .7, width * .28], bone, count=6, face=(0, .2, 1), thick=.22)
    train(c)


def train(c):
    """From the waist down it is one narrow skirt of smoke that sweeps back over the ground behind it, with no feet under it."""
    rows = [around(z, w, front, back, 14) for z, w, front, back in ((1.085, .078, -.060, .072), (.970, .134, -.092, .116), (.800, .158, -.112, .164),
            (.590, .176, -.124, .244))]
    for k, p in enumerate(rows[-1]):
        p.z += (.16, .02, -.04, .09, -.05, .06, -.02, -.10, .00, .05, -.06, .08, -.03, .03)[k]
    tongues = [(0, 2, (.02, -.05, -.52), (-.015, .01, 0)), (2, 3, (.04, .00, -.33), (.01, 0, 0)), (3, 5, (.05, .07, -.54), (.02, -.01, 0)),
               (5, 6, (.03, .12, -.40), (0, .01, 0)), (6, 8, (0, .46, -.50), (0, -.03, -.05)), (8, 9, (-.03, .14, -.42), (0, .01, 0)),
               (9, 11, (-.05, .07, -.53), (-.02, -.01, 0)), (11, 12, (-.04, .00, -.34), (-.01, 0, 0)), (12, 14, (-.02, -.04, -.55), (.015, .01, 0))]
    Cloth(c, rows, skirt_weights, closed=True).sheet(tongues)


# key: (proposed id, height in meters, builder, the two schemes)
CAST = {
    "brim": ("GP_Shadow_02", 2.20, brim, ("midnight", "ash")),
    "cowl": ("GP_Shadow_03", 1.90, cowl, ("midnight", "ember")),
    "wick": ("GP_Shadow_04", 1.32, wick, ("midnight", "dusk")),
    "creep": ("GP_Shadow_05", 1.60, creep, ("midnight", "ember")),
    "plume": ("GP_Shadow_06", 2.12, plume, ("midnight", "dusk")),
}


def make(key, coll, scheme=None):
    """One Shadow in the given collection, in its rest pose; returns (rig, [body, cloth], scale). scheme: a name or a table of roles."""
    name, height, draw, schemes = CAST[key]
    colours = SCHEMES[scheme or schemes[0]] if not isinstance(scheme, dict) else scheme
    rig = humanoid_rig.build(f"{name}_Rig", coll)
    body = Shadow()
    draw(body)
    if body.eyes:
        humanoid_rig.add_eyes(rig, grown_eyes(body.eyes, 1.0))
    meshes = []
    for skin, label in ((body.s, "Body"), (body.cloth, "Cloth")):
        skin.paint(colours)
        meshes.append(skin.make(f"{name}_{label}", coll))
        quadruped_rig.bind(meshes[-1], rig)
    levels = [v.co.z for mesh in meshes for v in mesh.data.vertices]
    scale = height / (max(levels) - min(levels))
    rig.scale = (scale, scale, scale)
    return rig, meshes, scale


def triangles(meshes):
    total = 0
    for mesh in meshes:
        mesh.data.calc_loop_triangles()
        total += len(mesh.data.loop_triangles)
    return total
