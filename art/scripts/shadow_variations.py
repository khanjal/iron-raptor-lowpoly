"""Five more Shadows beside GP_Shadow_01 (docs/assets/briefs/shadow.md): Brim, Cowl, Wick, Creep and Plume, GP_Shadow_02 to _06.

Each is one skin on the shared person skeleton, body and cloth together, with the eye bones and hand slots of every person; gp_clips.py moves it.
The colors are roles (shadow_shapes.Dark) that LOOKS turns into swatches, so that body, cloth, torn edges and tips can be painted apart.

Run headless:  python art/scripts/shadow_variations.py [brim,cowl]      (writes out/fresh/<id>.glb; site/models is not touched)
"""

import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import gp_clips
import humanoid_rig
import quadruped_rig
from fresh_mesh import blend, ellipse, mirrored
from fresh_people import HEAD, SIDES, TORSO_STOPS, Body, alien_seat, flat_foot, grown_eyes, key_clip, long_fingers, plain_foot, seat_marks
from shadow_shapes import Cloth, Dark, around, skirt_weights, strand, torn

ROOT = Path(__file__).resolve().parents[2]
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)

# two sets of near blacks, each (sides and undersides, fronts and backs, tops): the one an onlooker sees most of is the first
DEEP, SECOND = ("shadow", "black", "screen"), ("black_b", "black_c", "rubber_b")
ALWAYS = {"void": "shoe_black", "rim": "navy", "tip": "curtain_dark", "light": "glow_cyan"}
CLOTHED = {"cloth": DEEP, "body": SECOND, **ALWAYS}
BARE = {"body": DEEP, "cloth": SECOND, **ALWAYS}


class Shadow(Body):
    """A body with its cloth, painted by role."""

    def __init__(self):
        super().__init__()
        self.s = Dark()
        self.unseen = set()                                                # faces that lie under the cloth in every pose: left out
        self.folded = None                                                 # (first face, bands, sides) of a loft that twists: Dark.fold_alike
        self.skirted = False                                               # long cloth: gp_clips then crouches and strides less deeply
        self.marks = {}                                                    # loose cloth sitting has to know of (gp_seat.py)

    def blind_eyes(self, first, x, z):
        """Eye bones for a face without eyes, where they would be: the shared clips and a headset find them on every person."""
        hit = self.s.surface(first)
        for sgn in (1, -1):
            self.turns(hit, sgn * x, z)

    def cover(self, first, low, high):
        """Leave out the faces made since `first` that lie wholly between two heights: a closed garment hides them, and they could only come through it."""
        for i in range(first, len(self.s.faces)):
            if all(low <= self.s.verts[v][2] <= high for v in self.s.faces[i]):
                self.unseen.add(i)

    def loose(self, name, start):
        """What was made since vertex `start` is loose: "seat_trails" hang behind, "seat_hems" hang from the legs."""
        self.marks.setdefault(name, set()).update(range(start, len(self.s.verts)))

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


def slash(skin, first, line, width, colour="light"):
    """A thin crack of light cut into the front of the head made since `first`: a broken line of (x, z), widest in its middle. (A body bends, and a cut there
    would open: Dark.tear.)"""
    count = len(line) - 1
    sizes = [width * (.10 + .90 * (1 - abs(2 * k / count - 1))) for k in range(count + 1)]
    for (x0, z0), (x1, z1), a, b in zip(line, line[1:], sizes, sizes[1:]):          # level ends, so that one piece runs on into the next
        skin.inlay(first, [(x0 - a, z0), (x0 + a, z0), (x1 + b, z1), (x1 - b, z1)], colour, where=lambda c: c.y < 0)


def sleeve(skin, side, sgn, rings, tears=()):
    """A sleeve over the arm: (x, centre y, centre z, radius y, radius z) from the shoulder to the cuff, turned in at its end; tears: torn licks at the cuff,
    (how far round in y and z, length). Returns the licks' vertex numbers."""
    stops = [(.15, "spine_03"), (.20, f"upperarm_{side}"), (.425, f"upperarm_{side}"), (.51, f"lowerarm_{side}")]

    def weights(p, _i=0):
        return blend(abs(p.x), stops)

    x, cy, cz, ry, rz = rings[-1]
    shape = [*rings, (x + .004, cy, cz, ry * .86, rz * .86), (x - .10, .067, 1.441, .034, .034)]
    points = [ellipse((sgn * a, b, c), d, e, 8, Y, Z) for a, b, c, d, e in shape]
    bands = ["cloth"] * (len(rings) - 1) + ["rim", "void"]
    skin.loft(points, lambda band, _s: bands[band], weights)
    start = len(skin.verts)
    for v, w, length in tears:
        at = Vector((sgn * (x - .02), cy + ry * .90 * v, cz + rz * .90 * w))
        strand(skin, [at, at + Vector((sgn * length * .45, .020 * v, .012 * w)), at + Vector((sgn * length, .055 * v + .02, -.01))],
               [.034, .028, .012], f"lowerarm_{side}", count=5, face=(0, v, w), thick=.22)
    return range(start, len(skin.verts))


# ==================================================================================================== Brim: the man in the hat
def brim(body):
    """Very tall and straight: a wide flat hat, no face at all, a high collar and a long coat split into two tails. The band of the hat is lit; two faint
    slits lie under the brim, where only someone small or close by sees them."""
    c = body.s
    body.neck("body", .042, 1.60)
    body.skirted = True
    # a skull clear of the collar: a narrow chin well forward, the corners of the jaw, the nape drawn in under a round back
    first = body.head(oval([(0, .030, -.104, -.030), (.024, .046, -.116, .012), (.058, .067, -.112, .056), (.100, .074, -.106, .092), (.150, .077, -.107, .104),
                            (.195, .073, -.094, .100), (.235, .054, -.066, .076)]), {"chin": 1.575, "size": (1, 1, 1), "y": -.004}, "body")
    hit = c.surface(first)
    for sgn in (1, -1):
        at = (sgn * .031, 1.712)
        body.eye(hit, *at, .017, .0032, "light", tilt=8, lift=.003, bone=body.turns(hit, *at, travel=.6))       # a short slide: the face turns away soon
    first = len(c.faces)
    body.bare_body([(.93, .125, -.066, .080, "body"), (1.09, .105, -.066, .076, "body"), (1.47, .200, -.060, .100, "body"), (1.52, .070, -.040, .060, "body")],
                   [(.82, .000, .066, .072), (.62, -.002, .052, .056), (.50, -.002, .042, .044), (.36, .018, .040, .042), (.14, .034, .032, .036), (.07, .036, .030, .034)], "body")
    body.cover(first, .61, 1.48)
    body.arms([(.56, .034, .034), (.74, .020, .018)])
    body.hands(((.030, .215, .0125), (.064, .235, .0125), (.098, .200, .0115)))
    for side, sgn in SIDES:
        plain_foot(body, side, sgn, "body")
    hat(c)
    coat(c)


def hat(c):
    """A wide brim, lower in front, and a tall crown pinched in front, with a thin lit band."""
    def brim_ring(rx, ry, z, lift):
        # it dips in front and behind and lifts a little at the sides
        return [Vector((p.x, p.y, z + .13 * p.y - .10 * max(0.0, abs(p.y) / ry - .55) ** 2 + lift * (p.x / rx) ** 2)) for p in ellipse((0, -.010, 0), rx, ry, 16, X, Y, turn=0)]

    rings = [brim_ring(.085, .100, 1.764, 0), brim_ring(.215, .215, 1.760, .008), brim_ring(.345, .322, 1.752, .046), brim_ring(.350, .327, 1.762, .046),
             brim_ring(.318, .296, 1.767, .040), brim_ring(.104, .122, 1.784, 0)]
    c.loft(rings, lambda band, _s: ("void", "void", "tip", "tip", "cloth")[band], HEAD)

    def crown_ring(rx, ry, z, pinch):
        out = []
        for p in ellipse((0, -.004, 0), rx, ry, 12, X, Y, turn=0):
            front = max(0.0, -p.y / ry)
            out.append(Vector((p.x * (1 - pinch * front), p.y, z + .13 * p.y)))
        return out

    rings = [crown_ring(.104, .121, 1.770, 0), crown_ring(.103, .120, 1.816, 0), crown_ring(.1025, .1195, 1.824, 0), crown_ring(.098, .116, 1.898, .16),
             crown_ring(.086, .108, 1.963, .36), crown_ring(.060, .084, 1.982, .34), crown_ring(.024, .060, 1.948, .2)]
    c.loft(rings, lambda band, _s: "light" if band == 1 else "cloth", HEAD)


def lapels(ring, inner, outer):
    """A ring of the coat with two more points on either side of its front middle, the edges of a lapel, as parts of the way to the next point."""
    middle = ring[0]
    near, far = [[middle.lerp(ring[k], part) for part in (inner, outer)] for k in (1, -1)]
    return [middle, *near, *ring[1:], *far[::-1]]


def collar_weights(p):
    """The collar's three rows: the lowest on the chest, the upper ones leaning with the head by a part, or a head bent back would come through them."""
    if p.z < 1.53:
        return "spine_03"
    return {"spine_03": .45, "neck_01": .35, HEAD: .20} if p.z < 1.59 else {"neck_01": .40, HEAD: .60}


def coat(c):
    """A long coat: square shoulders, a collar that stands up round the jaw, and sleeves."""
    trunk = [(1.545, .080, -.056, .084), (1.512, .178, -.074, .118), (1.455, .226, -.094, .134), (1.37, .208, -.128, .140), (1.24, .160, -.116, .118), (1.09, .134, -.092, .104)]
    c.loft([lapels(around(*row, 12), *edges) for row, edges in zip(trunk, ((.40, .80), (.32, .60), (.36, .74), (.34, .70), (.20, .46), (.02, .08)))],
           lambda band, side: "rim" if side in (1, 14) and 0 < band else "cloth", skirt_weights)
    collar = [[Vector((p.x, p.y, p.z)) for p in around(z, w, front, back, 9, start=48, end=312)] for z, w, front, back in
              ((1.628, .146, -.128, .146), (1.566, .118, -.108, .116), (1.500, .108, -.090, .105))]
    for k, p in enumerate(collar[0]):                                       # its corners stand higher in front, and it is lower behind
        p.z += {0: .022, 8: .022, 4: -.012}.get(k, 0)
    Cloth(c, collar, collar_weights, closed=False, thick=.010, edge="rim").sheet()
    for side, sgn in SIDES:
        sleeve(c, side, sgn, [(.14, .040, 1.430, .072, .072), (.215, .060, 1.438, .086, .088), (.45, .067, 1.441, .058, .056), (.60, .069, 1.441, .054, .050),
                              (.705, .072, 1.441, .062, .056)])
    tails(c)


def tails(c):
    """The coat below the waist: closed over the hips like a skirt, so that the legs stay inside it, then two broad tails with a notch before and behind."""
    rows = [around(z, w, front, back, 12) for z, w, front, back in ((1.09, .134, -.092, .104), (.95, .166, -.108, .124), (.90, .176, -.120, .134),
            (.76, .200, -.144, .162), (.66, .216, -.154, .180), (.58, .230, -.170, .194), (.53, .238, -.182, .202), (.485, .245, -.190, .208))]
    for k, p in enumerate(rows[-1]):
        p.z += (.045, .010, -.010, -.020, -.010, .010, .060, .010, -.010, -.020, -.010, .010)[k]
    tongues = [(1, 3, (.05, -.01, -.27), (.01, 0, 0)), (3, 5, (.04, .02, -.33), (.01, 0, 0)), (5, 7, (.05, .05, -.29), (.01, .01, 0)),
               (7, 9, (-.05, .05, -.29), (-.01, .01, 0)), (9, 11, (-.04, .02, -.33), (-.01, 0, 0)), (11, 13, (-.05, -.01, -.27), (-.01, 0, 0))]
    # the front edge that lies over the other half: a thin line from the button to the notch
    rows = torn(rows, 0, ((0, -.002), *((0, -.006),) * 7))
    Cloth(c, rows, skirt_weights, closed=True, lit=(0, 0, 7, "rim")).sheet(tongues)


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
    c = body.s
    body.skirted = True
    body.neck("body", .042, 1.60)
    first = body.head(oval([(0, .034, -.070, .040), (.050, .060, -.092, .066), (.110, .072, -.094, .086), (.170, .068, -.084, .084), (.215, .050, -.056, .064)]),
                      {"chin": 1.548, "size": (1, 1, 1), "y": -.036}, "void")
    hit = body.s.surface(first)
    for sgn in (1, -1):
        at = (sgn * .029, 1.548 + .118)
        body.eye(hit, *at, .015, .0085, "light", tilt=-14, lift=.005, bone=body.turns(hit, *at))
    first = len(c.faces)
    body.bare_body([(.93, .140, -.075, .092, "body"), (1.46, .200, -.060, .100, "body"), (1.52, .070, -.040, .060, "body")],
                   [(.82, .000, .064, .070), (.62, .002, .050, .056), (.50, .002, .042, .046), (.30, .024, .040, .046), (.07, .036, .026, .030)], "body")
    body.cover(first, .61, 1.47)
    body.arms([(.575, .030, .030), (.74, .019, .017)])
    body.hands(((.030, .225, .0125), (.064, .250, .0125), (.098, .205, .0115)))
    for side, sgn in SIDES:
        plain_foot(body, side, sgn, "body")
    body.folded = (len(c.faces), len(HOOD) - 1, 2 * len(HOOD[0]) - 2)
    c.loft([mirrored(row) for row in HOOD], lambda band, _s: ("void", "tip", "cloth", "cloth", "cloth", "cloth")[band], hood_weights)
    throat(c)
    start = len(c.verts)
    mantle(c)
    body.marks.setdefault("seat_trails", set()).update(i for i in range(start, len(c.verts)) if c.verts[i].y > .15)     # its flap down the back
    start = len(c.verts)
    robe(c)
    # the back of the robe over the hips goes in front of a backrest
    body.marks.setdefault("seat_trails", set()).update(i for i in range(start, len(c.verts)) if c.verts[i].z > 1.0 and c.verts[i].y > 0)
    for side, sgn in SIDES:
        licks = sleeve(c, side, sgn, [(.17, .064, 1.436, .074, .070), (.23, .067, 1.441, .074, .072), (.42, .072, 1.441, .066, .064), (.56, .086, 1.439, .090, .080),
                              (.680, .118, 1.436, .118, .100)], tears=((1, .1, .15), (.5, -.8, .10), (.5, .85, .11)))
        body.marks.setdefault("seat_hang", set()).update(licks)


def hood_weights(p, _i=0):
    """The rim and the hood round the face go wholly with the head, so that both eyes stay free; what lies low and further back takes the twist."""
    head = max(0.0, min(1.0, max((p.z - 1.54) / .18, (.07 - p.y) / .13)))
    out = {bone: part * (1.0 - head) for bone, part in blend(p.z, [(1.47, "spine_03"), (1.56, "neck_01")]).items()}
    return {bone: part for bone, part in (*out.items(), (HEAD, head)) if part > 1e-4}


def throat(c):
    """Cloth from inside the mantle up into the hood: a head bent back in a crouch lifts the hood off the chest, and one would look in under it."""
    rows = [around(z, w, front, back, 8) for z, w, front, back in ((1.440, .128, -.092, .150), (1.480, .112, -.104, .130), (1.515, .084, -.112, .110))]
    held = ({"spine_03": 1.0}, {"spine_03": .3, "neck_01": .3, HEAD: .4})                # the end in the mantle stays there, the one in the hood goes with it
    c.loft(rows, "void", lambda p, ring: held[ring] if ring < 2 else hood_weights(p), caps=(False, False))


def mantle(c):
    """The shoulder cape: in the rest pose its sides lie along the raised arms, and they come down with them. Its flap behind lies along the bent back."""
    def weights(p):
        share = max(0.0, min(1.0, (abs(p.x) - .14) / .13))
        behind = max(0.0, min(1.0, p.y / .12))
        out = {bone: part * behind * (1.0 - share) for bone, part in blend(p.z - .08, TORSO_STOPS).items()}
        out["spine_03"] = out.get("spine_03", 0.0) + (1.0 - behind) * (1.0 - share)
        out["upperarm_l" if p.x > 0 else "upperarm_r"] = share
        return {bone: part for bone, part in out.items() if part > 1e-4}

    rows = []
    for w, front, back, hang, along in ((.140, -.100, .170, 1.475, 1.556), (.210, -.150, .236, 1.462, 1.548), (.285, -.160, .262, 1.400, 1.534),
                                        (.325, -.168, .272, 1.285, 1.526)):
        row = around(0, w, front, back, 16)
        for p in row:
            side = min(1.0, abs(p.x) / w) ** 3
            p.z = hang + (along - hang) * side
        rows.append(row)
    tongues = [(15, 17, (0, -.02, -.10), (0, 0, 0)), (1, 2, (.01, 0, -.07), (0, 0, 0)), (14, 15, (-.01, 0, -.07), (0, 0, 0)), (3, 5, (.050, .01, -.03), (0, 0, 0)),
               (11, 13, (-.050, .01, -.03), (0, 0, 0)), (6, 7, (.02, .02, -.09), (0, 0, 0)), (9, 10, (-.02, .02, -.09), (0, 0, 0)), (7, 9, (0, .04, -.17), (0, .01, 0))]
    Cloth(c, rows, weights, closed=True).sheet(tongues)


def robe(c):
    """From the chest to the knees in one closed skirt, a row at each height where a leg bends, then torn strips to the ankles with the legs between them."""
    rows = [around(z, w, front, back, 12) for z, w, front, back in ((1.40, .200, -.122, .140), (1.07, .160, -.110, .120), (.95, .170, -.114, .126),
            (.90, .178, -.124, .134), (.76, .198, -.146, .160), (.66, .212, -.154, .174), (.58, .224, -.170, .186), (.53, .232, -.182, .192),
            (.485, .238, -.190, .196))]
    for k, p in enumerate(rows[-1]):
        p.z -= (0, .010, .030, .005, .035, .010, .030, .010, .035, .005, .030, .010)[k]
    tongues = [(1, 2, (.02, -.01, -.33), (.01, 0, 0)), (2, 3, (.04, .00, -.27), (.01, 0, 0)), (3, 5, (.04, .03, -.34), (.01, 0, 0)), (5, 8, (0, .06, -.30), (0, .02, 0)),
               (8, 10, (-.04, .03, -.34), (-.01, 0, 0)), (10, 11, (-.04, .00, -.27), (-.01, 0, 0)), (11, 12, (-.02, -.01, -.33), (-.01, 0, 0))]
    rows = torn(rows, 6, ((0, .001), (-.004, .001), (.014, .011), (.002, .013), (-.014, .015), (.010, .010), (0, .004), (0, .001), (0, .001)))
    Cloth(c, rows, skirt_weights, closed=True, lit=(6, 1, 7, "light")).sheet(tongues, edged=False)               # a tear up the back


# ==================================================================================================== Wick: the small one
def wick(body):
    """Child sized: a head that burns away upwards like a candle in a draft, two upright eyes set low, a cape too long for it and a scarf that never
    hangs still. The cape makes a bell of it, so that from the front it is a candle and not a small Grey."""
    s = c = body.s
    body.skirted = True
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
    first = len(s.faces)
    body.bare_body([(.93, .112, -.066, .080, "body"), (1.09, .092, -.066, .070, "body"), (1.24, .106, -.080, .080, "body"), (1.37, .124, -.078, .088, "body"),
                    (1.46, .130, -.050, .082, "body"), (1.51, .056, -.036, .050, "body")],
                   [(.82, .000, .050, .056), (.62, -.002, .040, .044), (.50, -.002, .035, .039), (.36, .014, .038, .044), (.14, .034, .032, .036), (.07, .036, .030, .034)], "body")
    body.cover(first, .61, 1.47)
    body.arms([(.09, .038, .038), (.20, .042, .042), (.45, .030, .030), (.62, .032, .030), (.74, .023, .021)])
    body.hands(((.030, .160, .0165), (.066, .175, .0165), (.102, .145, .0155)))
    for side, sgn in SIDES:
        plain_foot(body, side, sgn, "body")
    cape(c)
    start = len(c.verts)
    scarf(c)
    body.loose("seat_trails", start)


def cape(c):
    """A cape too long for it, closed in front: a bell that hides all but the feet, torn along its hem."""
    rows = [around(z, w, front, back, 12) for z, w, front, back in ((1.490, .112, -.090, .104), (1.410, .168, -.130, .146), (1.20, .186, -.146, .164),
            (1.04, .200, -.156, .176), (.90, .222, -.166, .190), (.76, .245, -.176, .204), (.66, .260, -.184, .212), (.58, .272, -.196, .220),
            (.53, .280, -.208, .226), (.485, .288, -.216, .230), (.42, .300, -.220, .238))]
    for k, p in enumerate(rows[-1]):
        p.z -= (0, .020, .040, .010, .045, .015, .040, .015, .045, .010, .040, .020)[k]
    tongues = [(1, 2, (.02, -.01, -.16), (0, 0, 0)), (2, 4, (.04, .01, -.27), (.01, 0, 0)), (4, 5, (.02, .03, -.17), (0, 0, 0)), (5, 8, (0, .07, -.26), (0, .02, 0)),
               (8, 9, (-.02, .03, -.17), (0, 0, 0)), (9, 11, (-.04, .01, -.27), (-.01, 0, 0)), (11, 12, (-.02, -.01, -.16), (0, 0, 0))]
    rows = torn(rows, 6, ((0, .001), (0, .001), (.004, .001), (-.014, .012), (.016, .017), (-.012, .015), (.008, .008), (0, .001), (0, .001), (0, .001), (0, .001)))
    Cloth(c, rows, skirt_weights, closed=True, lit=(6, 2, 7, "light")).sheet(tongues)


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
    s = c = body.s
    first = len(s.faces)
    body.bare_body([(.93, .128, -.062, .104, "body"), (1.06, .090, -.050, .100, "body"), (1.12, .104, -.070, .124, "body"),
                    (1.18, .124, -.090, .150, "body"), (1.24, .156, -.112, .188, "body"), (1.30, .190, -.130, .226, "body"),
                    (1.42, .246, -.138, .290, "body"), (1.525, .212, -.118, .296, "body"), (1.605, .120, -.060, .236, "body")],
                   [(.84, -.030, .074, .092), (.64, -.066, .050, .060), (.55, -.066, .046, .050), (.45, -.022, .038, .046), (.28, .060, .024, .032),
                    (.14, .058, .020, .026), (.07, .036, .024, .028)], "body")
    for i in range(first, len(s.faces)):                                                                             # no light patch on top of the thighs
        if .74 < sum(s.verts[v][2] for v in s.faces[i]) / len(s.faces[i]) < .94:
            s.colours[i] = "plain"
    s.tear(first, [(1.42, 0, 0), (1.30, -.018, .015), (1.24, .016, .016), (1.18, -.014, .015), (1.12, .012, .012), (1.06, 0, 0)])
    s.tear(first, [(1.30, 0, 0), (1.24, .014, .012), (1.18, -.014, .015), (1.12, .012, .014), (1.06, -.008, .010), (.93, 0, 0)], back=True)
    rings = [ellipse((0, y, z), rx, rz, 8, X, (0, a, b)) for y, z, rx, rz, a, b in ((.060, 1.490, .124, .100, .5, .86), (-.090, 1.505, .084, .080, .35, .94),
             (-.165, 1.500, .066, .066, .2, .98))]
    s.loft(rings, "body", lambda p, _i: blend(-p.y, [(-.02, "spine_03"), (.08, "neck_01"), (.14, HEAD)]))
    skull = [(-.090, 1.550, .046, .046), (-.135, 1.552, .092, .080), (-.205, 1.532, .112, .092), (-.275, 1.494, .104, .086), (-.330, 1.442, .082, .070),
             (-.360, 1.396, .052, .046)]
    s.loft([ellipse((0, y, z), rx, rz, 8, X, (0, -.62, .78)) for y, z, rx, rz in skull], lambda band, side: "rim" if side == 1 and band else "body", HEAD)
    body.blind_eyes(len(s.faces) - 42, .060, 1.470)
    body.arms([(.12, .072, .072), (.21, .086, .082), (.34, .050, .048), (.452, .036, .036), (.50, .046, .044), (.61, .050, .046), (.74, .026, .022)])
    body.hands(((.026, .315, .0104), (.066, .340, .0130), (.106, .285, .0125)))
    for side, sgn in SIDES:
        flat_foot(body, side, sgn, "body")
        strand(s, [(sgn * .50, .095, 1.441), (sgn * .44, .160, 1.446), (sgn * .39, .215, 1.436), (sgn * .33, .250, 1.440)], [.040, .040, .026, .010], f"lowerarm_{side}",
               count=6, face=(0, 0, 1), thick=.4, colours=("body", "rim", "tip"))
    start = len(c.verts)
    mane(c)
    body.loose("seat_trails", start)


def mane(c):
    """A mane of smoke: broad licks along the ridge of the back that lie one over the next and stream backwards, and shorter ones over each shoulder blade."""
    ridge = ((.070, 1.560, .27, .34, .085), (.170, 1.560, .32, .24, .095), (.250, 1.500, .33, .08, .090), (.280, 1.395, .28, -.10, .075), (.225, 1.285, .20, -.24, .055))
    for number, (y, z, length, rise, width) in enumerate(ridge):
        off = .030 * (-1) ** number
        path = [(0, y - .05, z - .03), (off, y + length * .38, z + length * .45 * rise), (off * 1.6, y + length * .80, z + length * .75 * rise),
                (off * .6, y + length * 1.12, z + length * (rise + .20))]                                              # smoke: the ends turn upwards
        strand(c, path, [width * .9, width, width * .66, width * .26], "spine_03", count=7, face=(1, 0, 0), thick=.42)
    for x, y, z, length, rise, out in ((.120, .090, 1.555, .26, .46, .120), (.175, .090, 1.500, .26, .30, .130), (.110, .230, 1.420, .24, .05, .070)):
        for sgn in (1, -1):
            strand(c, [(sgn * x, y - .03, z - .02), (sgn * (x + out * .45), y + length * .40, z + length * .4 * rise),
                       (sgn * (x + out * .75), y + length * .78, z + length * .75 * rise), (sgn * (x + out * 1.15), y + length, z + length * (rise + .25))],
                   [.066, .066, .044, .018], "spine_03", count=6, face=(sgn, 0, .8), thick=.40)


# ==================================================================================================== Plume: the one with horns of smoke
def plume(body):
    """A wide wedge on a wasp waist: a blank oval split by one upright line of light, two horns of smoke, tatters along the arms, and legs that burn like two
    flames upside down, each down to a point. Every lick is held by one bone, so that none can wind round a leg when it crouches."""
    s = body.s
    body.skirted = True                                                    # the licks hang from its legs: it crouches less deeply, as in a long skirt
    body.neck("body", .036, 1.61)
    first = body.head(oval([(0, .022, -.074, .010), (.045, .050, -.094, .050), (.105, .070, -.100, .078), (.170, .076, -.096, .092), (.225, .062, -.074, .082),
                            (.255, .036, -.040, .056)]), {"chin": 1.560, "size": (1, 1, 1), "y": -.004}, "body")
    body.blind_eyes(first, .030, 1.680)
    slash(s, first, [(0, 1.785), (0, 1.735), (0, 1.690), (0, 1.605)], .010)
    horns(s)
    first = len(s.faces)
    body.bare_body([(.93, .118, -.064, .080, "body"), (1.08, .064, -.048, .058, "body"), (1.20, .092, -.082, .078, "body"), (1.33, .164, -.112, .112, "body"),
                    (1.45, .222, -.070, .118, "body"), (1.51, .130, -.038, .092, "body"), (1.55, .044, -.028, .048, "body")],
                   [(.82, .000, .066, .074), (.60, -.004, .050, .056), (.50, -.004, .044, .048), (.38, .018, .040, .046), (.20, .034, .022, .026), (.07, .038, .015, .018)],
                   "body")
    s.tear(first, [(1.51, 0, 0), (1.45, .002, .009), (1.33, -.004, .014), (1.20, .004, .010), (1.08, 0, 0)], back=True)
    body.arms([(.13, .054, .054), (.21, .062, .060), (.34, .034, .032), (.452, .025, .025), (.50, .033, .031), (.62, .025, .022), (.74, .017, .015)])
    body.hands(((.030, .270, .0120), (.064, .298, .0120), (.098, .245, .0110)))
    for side, sgn in SIDES:
        wisp_foot(s, side, sgn)
        start = len(s.verts)
        leg_flames(s, side, sgn)
        body.loose("seat_hems", start)
        strand(s, [(sgn * .150, .060, 1.460), (sgn * .240, .105, 1.545), (sgn * .262, .180, 1.650), (sgn * .325, .250, 1.700)], [.070, .066, .044, .016], "spine_03",
               count=7, face=(0, 1, 0), thick=.5)
        start = len(s.verts)
        for at, length, width in ((.30, .34, .060), (.47, .42, .066), (.62, .23, .052)):      # tatters along the arms, trailing back once these hang
            bone = f"upperarm_{side}" if at < .45 else f"lowerarm_{side}"
            strand(s, [(sgn * at, .070, 1.441), (sgn * (at + length * .22), .170, 1.438), (sgn * (at + length * .60), .215, 1.444), (sgn * (at + length), .290, 1.436)],
                   [width, width, width * .7, width * .28], bone, count=5, face=(0, .2, 1), thick=.22)
        body.loose("seat_hang", start)
    start = len(s.verts)
    for z, size, width in ((1.03, 1.0, .068), (1.13, .70, .052)):                            # two trails that flow down from the small of the back, one over the other
        strand(s, [(0, .040, z), (0, .125, z - .040), (0, .125 + size * .080, z - .040 - size * .150), (0, .125 + size * .170, z - .040 - size * .330),
                   (0, .125 + size * .285, z - .040 - size * .420)], [width, width, width * .85, width * .55, width * .22], "pelvis", count=7, face=(1, 0, 0), thick=.36)
    body.loose("seat_trails", start)


def horns(s):
    """Each horn grows out of the whole side of the skull and splits in two like a flame."""
    for sgn in (1, -1):
        strand(s, [(sgn * .022, .020, 1.700), (sgn * .078, .040, 1.800), (sgn * .138, .085, 1.905), (sgn * .128, .150, 2.025), (sgn * .165, .200, 2.150)],
               [.060, .066, .056, .040, .018], HEAD, count=9, face=(0, 1, -.3), thick=.62, colours=("body", "rim", "tip"))
        strand(s, [(sgn * .110, .080, 1.850), (sgn * .180, .125, 1.925), (sgn * .205, .180, 2.010), (sgn * .250, .225, 2.060)], [.044, .042, .028, .010], HEAD,
               count=6, face=(0, 1, -.3), thick=.55, colours=("body", "rim", "tip"))


CALF_TRAIL = .35          # where the trail of a calf leaves it: higher up, a crouching thigh comes down on it


def leg_flames(s, side, sgn):
    """One broad trail down the outside of each thigh and each calf, swept back like the rest; its root is sunk into the leg."""
    for bone, x, y, z, out, back, drop, width in ((f"thigh_{side}", .118, .056, .750, .034, .105, .27, .056),
                                                  (f"calf_{side}", .106, .046, CALF_TRAIL, .040, .120, .27, .056)):
        strand(s, [(sgn * (x - .018), y - .032, z + .02), (sgn * (x + out * .55), y + back * .4, z - drop * .28), (sgn * (x + out * .85), y + back * .8, z - drop * .65),
                   (sgn * (x + out * 1.25), y + back * 1.3, z - drop)], [width * .55, width, width * .66, width * .25], bone, count=6, face=(sgn, 0, .2), thick=.38)


def wisp_foot(s, side, sgn):
    """What is left of a foot: a narrow point of smoke that still treads on the ground, its end curling up."""
    def bones(p, _i=0):
        return blend(-p.y, [(.085, f"foot_{side}"), (.135, f"ball_{side}")])

    sections = [(.068, .014, .070, .006), (.030, .020, .104, 0), (-.050, .025, .058, 0), (-.115, .020, .034, .003), (-.175, .009, .040, .022), (-.205, .002, .062, .054)]
    rings = [[Vector((sgn * .092 + x, y, z)) for x, z in ((-w, low), (-w * .8, low + (h - low) * .7), (0, h), (w * .8, low + (h - low) * .7), (w, low))]
             for y, w, h, low in sections]
    s.loft(rings, lambda band, _s: ("body", "body", "rim", "rim", "tip")[band], bones)


# key: (id, height in meters, builder, looks)
CAST = {
    "brim": ("GP_Shadow_02", 2.20, brim, CLOTHED),
    "cowl": ("GP_Shadow_03", 1.90, cowl, CLOTHED),
    "wick": ("GP_Shadow_04", 1.32, wick, CLOTHED),
    "creep": ("GP_Shadow_05", 1.60, creep, BARE),
    "plume": ("GP_Shadow_06", 2.12, plume, BARE),
}


def draw(key):
    """The skin of one Shadow, painted, before it becomes a mesh; returns the Shadow."""
    _pid, _height, make, looks = CAST[key]
    body = Shadow()
    make(body)
    body.s.paint(looks)
    if body.folded:
        body.s.fold_alike(*body.folded)
    return body


GLANCE = 0.3              # of the look back over the shoulder that one sitting down takes


def assemble(key, coll):
    """One Shadow in the given collection, without clips; returns (mesh, rig, scale), as fresh_people.assemble does."""
    pid, height = CAST[key][:2]
    rig = humanoid_rig.build(f"{pid}_Rig", coll)
    body = draw(key)
    humanoid_rig.add_eyes(rig, grown_eyes(body.eyes, 1.0))
    humanoid_rig.add_hand_slots(rig)
    if body.skirted:
        rig["skirted"] = True
    alien_seat(rig)
    if key == "cowl":
        rig["palms_apart"] = 0.07      # the robe is wide: nearer in, the forearms pass through it on the way down and up
    rig["stiff_strips"] = True
    if key != "wick":
        rig["glance"] = GLANCE             # what they wear on their heads meets their shoulders in a full look back at the chair
    if key == "plume":
        rig["early_hands"] = True          # getting up late off the lap, their fingers pass through the tatters of their forearms
    if key == "wick":
        rig["back_up"] = True                  # its hips stand hardly higher than they sit: rising has nowhere to go, so it gets off as it got on
    mesh = body.s.make(pid, coll, body.unseen)
    seat_marks(rig, mesh, body)
    quadruped_rig.bind(mesh, rig)
    levels = [v.co.z for v in mesh.data.vertices]
    scale = height / (max(levels) - min(levels))
    rig.scale = (scale, scale, scale)
    return mesh, rig, scale


def build(key):
    """Build, rig, animate and export one Shadow to out/fresh; returns the triangle count."""
    pid = CAST[key][0]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    common.configure(reset=True, out=str(ROOT / "out"), glb=str(ROOT / "out" / "fresh"), formats="glb", only={pid})
    coll = common.fresh_collection(pid)
    mesh, rig, scale = assemble(key, coll)
    for name, clip in gp_clips.CLIPS.items():
        key_clip(rig, name, *clip)
    common.export_glb(coll, pid)
    mesh.data.calc_loop_triangles()
    print(f"BUILT {pid} tris={len(mesh.data.loop_triangles)} scale={scale:.3f}")
    return len(mesh.data.loop_triangles)


if __name__ == "__main__":
    for who in (sys.argv[1].split(",") if len(sys.argv) > 1 else CAST):
        build(who)
