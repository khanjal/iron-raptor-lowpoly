"""What the Greys wear, each piece a mesh of its own on the same skeleton, so that a race's clothes can be exchanged: a tool harness, a seamless suit, a
mantle with a high collar, an elder's robe, a scout's hood and a medic's coat. Each is a function of a form (grey_cast.FORMS) and its colors and follows
the body's own tables, so a piece fits any of the forms. It says which parts of the body it covers; those faces are left out."""

import math

from mathutils import Vector
from mathutils.bvhtree import BVHTree

import fresh_people
import grey_forms
import kit_wardrobe_bottoms as cloth
from fresh_mesh import Skin, blend, ellipse
from fresh_people import HEAD, SIDES, TORSO_STOPS, X, Y, Z

EASE = .007
GLOVE_EASE = .0015                          # how much larger than the skin's hand a glove is drawn


class Piece:
    """A garment: its mesh, what it covers, and whether it stands above the head (so that it counts in the height)."""

    def __init__(self, name, covers=(), tall=False):
        self.name, self.covers, self.tall, self.skin, self.skirted = name, covers, tall, Skin(), False


def clamp(v, low=0.0, high=1.0):
    return max(low, min(high, v))


def shoulder_weights(follow=1.0):
    """A cape over the shoulders: with the chest near the neck and where it hangs before and behind, with the upper arm out over it."""
    def weigh(p):
        t = clamp((abs(p.x) - .10) / .135) * follow * clamp((p.z - 1.36) / .12)              # out over the arm, as the arm is (grey_forms.arm_weights)
        less = .35 - (.15 if follow >= 1 else 0.0) * clamp((abs(p.x) - .19) / .04)           # less in front and behind, most near the neck: an arm that swings
        t *= 1.0 - less * clamp((abs(p.y - .066) - .03) / .07)                               # must not draw it off the chest
        if t <= 0:
            return {"spine_03": 1.0}
        return {"spine_03": 1.0 - t, "upperarm_l" if p.x > 0 else "upperarm_r": t}
    return weigh


def pleated(z, w, front, back, folds=0.0, n=16):
    """A ring of cloth, every other point drawn in by `folds` of its size."""
    out = []
    for k in range(n):
        a = 2 * math.pi * k / n
        x, y = w * grey_forms.power(math.sin(a), .85), -grey_forms.power(math.cos(a), .85)
        mid, half = (front + back) / 2, (back - front) / 2
        f = 1.0 - (folds if k % 2 else 0.0)
        out.append(Vector((x * f, mid + y * half * f, z)))
    return out


FRONT_STRIP, BACK_STRIP = 13, 6                            # a skirt's narrow columns between the legs (kit_wardrobe_bottoms.parted)


def tucked(tree, ring, off=.003):
    """A ring drawn in or out until it lies just inside the surface round it."""
    middle = sum(ring, Vector()) / len(ring)
    return [tree.ray_cast(middle, p - middle)[0] - (p - middle).normalized() * off for p in ring]


def hung(piece, rows, paints, behind=cloth.BEHIND, columns=None, mark=None, under=None):
    """A skirt of cloth in two walls, closed at the waist and hem, that goes with the leg on each side as the wardrobe's skirts do. rows: (z, half width, front
    y, back y) from the waist down, one at each height where a leg bends; paints: one for each band. columns: {column: color}, over all bands but the hem's; mark(first face of
    the outer wall): cuts patches into it; under: the surface its top is tucked into, and moves with."""
    s, ring = piece.skin, fresh_people.Body().torso_ring
    first = len(s.faces)
    s.part()
    walls = [.022] + [.012] * (len(rows) - 1)
    outer = [cloth.parted(ring(*row)) for row in rows]
    inner = [cloth.parted(ring(z, w - d, front + d, back - d)) for (z, w, front, back), d in zip(rows, walls)]
    if under:
        outer[0] = tucked(under, outer[0])
    outside = [[s.vert(p, blend(p.z, TORSO_STOPS) if under and not n else cloth.skirt_weights(p, behind=behind)) for p in one] for n, one in enumerate(outer)]
    inside = [[s.vert(p, s.weights[i]) for p, i in zip(one, ids)] for one, ids in zip(inner, outside)]          # it moves as the outer wall, so they never cross
    for wall in (outside, inside):                         # both alike: over a bent knee the walls do pass through each other
        start = len(s.faces)
        cloth.skirt_wall(s, wall, paints)
        for column, colour in (columns or {}).items():
            for band in range(len(paints) - 1):
                at = start + 2 * (band * len(outer[0]) + column)
                s.colours[at:at + 2] = [colour] * 2
        if mark and wall is outside:
            mark(first)
    cloth.skirt_rim(s, outside[0], inside[0], paints[0])
    cloth.skirt_rim(s, outside[-1], inside[-1], paints[-1])
    piece.skirted = True


def trunk(piece, form, colour, ease=EASE, low=0.0, high=1.5):
    """A body's trunk and legs again, a little larger: a seamless suit from the height `low` to `high`. Returns its first face."""
    body = fresh_people.Body()
    body.s = piece.skin
    first = len(piece.skin.faces)
    rows = [(z, w + ease, front - ease, back + ease, colour) for z, w, front, back in form["torso"] if z < high]
    body.bare_body(rows, [(z, y, rx + ease, ry + ease) for z, y, rx, ry in form["leg"] if z > low], colour)
    return first


def boots(piece, form, colour, sole, top=.385):
    """Soft boots: a shaft with a turned rim, a heel and a round toe, on a dark sole."""
    s = piece.skin
    for side, sgn in SIDES:
        cx = sgn * .092
        y, rx, ry = grey_forms.table_at([(z, *rest) for z, *rest in form["leg"]], top)
        yl, rl, _ = grey_forms.table_at([(z, *rest) for z, *rest in form["leg"]], .13)
        stops = [(.10, f"foot_{side}"), (.17, f"calf_{side}")]
        s.loft([ellipse((cx, .030, .070), .044, .056, 8, X, Y, turn=0), ellipse((cx, yl, .150), rl + .014, rl + .018, 8, X, Y, turn=0), ellipse((cx, y, top - .02), rx + .014, ry + .015, 8, X, Y, turn=0),
                ellipse((cx, y, top + .012), rx + .024, ry + .025, 8, X, Y, turn=0)],
               colour, lambda p, _i, held=stops: blend(p.z, held))
        rows = [(.092, .036, .074), (.040, .047, .112), (-.100, .057, .070), (-.178, .047, .050), (-.205, .026, .034)]
        rings = [[Vector((cx + x, yy, z)) for x, z in ((-w, 0), (-w * 1.04, .016), (-w * .92, h * .62), (-w * .45, h), (w * .45, h), (w * .92, h * .62), (w * 1.04, .016), (w, 0))]
                 for yy, w, h in rows]
        s.loft(rings, lambda _b, k: sole if k in (0, 6, 7) else colour, grey_forms.foot_bones(side))


LAID = {0: 0.0, 1: .277, 2: .555, 6: .555, 7: .277, 8: 0.0}      # the columns of a cape that lie on the chest and back, and how far out: on the corners of a torso ring
LIE = .008                                                 # how far off the cloth under it a hem lies


def laid(tree, rows, k, z, off):
    """The place of a cape's column k at height z: on the garment under it (tree; its torso rows) and `off` out of it."""
    z = min(z, max(row[0] for row in rows) - .006)
    x = LAID[k] * grey_forms.table_at(rows, z)[0]
    way = Vector((0, 1 if k < 4 else -1, 0))
    at, normal, _i, _d = tree.ray_cast(Vector((x + .0005, 0, z + .0003)) - way, way)      # (beside the seam: a ray along an edge can slip through)
    out = normal if normal.dot(way) < 0 else -normal
    return Vector((x + out.x * off if k % 8 else 0.0, at.y + out.y * off, z + out.z * off))


def ring_cape(piece, tables, colour, lining, under):
    """A cape over the shoulders from three half rings, each nine points from the front middle to the back middle: neck, slope and hem. Over the arms it
    hangs free; before and behind it lies on the garment under it (under: its surface, its torso rows, how much the cape follows the arms) and bends with
    it, and its hem is turned in to that garment, which shows the lining as a narrow edge."""
    s = piece.skin
    tree, rows, follow = under
    free = shoulder_weights(follow)
    neck, slope, hem = ([Vector(p) for p in half] for half in tables)
    middle = [a.lerp(b, .46) for a, b in zip(slope, hem)]
    tuck = [p - Vector((p.x * .07, grey_forms.zone(p.y - hem[4].y, (.03, .022), (-.03, 0.0), -.014), .040)) for p in slope]
    for k in LAID:
        slope[k], middle[k], hem[k], tuck[k] = (laid(tree, rows, k, ring[k].z - down, off) for ring, down, off in ((slope, 0, .013), (middle, 0, .012), (hem, 0, LIE), (hem, .012, -.003)))
    rings = [grey_forms.both(half) for half in (neck, slope, middle, hem, tuck)]

    def weigh(ring, k):
        if ring and min(k, 16 - k) in LAID:
            return blend(rings[ring][k].z, TORSO_STOPS)
        return free(rings[1 if ring == 4 else ring][k])                                 # (the lining over the arm moves as the cloth over it)
    first = len(s.faces)
    s.part()
    ids = [[s.vert(p, weigh(n, k)) for k, p in enumerate(ring)] for n, ring in enumerate(rings)]
    for band, (a, b) in enumerate(zip(ids, ids[1:])):
        for k in range(16):
            t = (k + 1) % 16
            s.face((a[k], a[t], b[t], b[k]), lining if band == 3 else colour)
    s.face(ids[0], colour)
    s.split_mirrored(first)


def suited(form):
    """What a cape over a suit lies on: the suit's trunk, up to the neck, and its rows."""
    shape = Piece("Trunk")
    trunk(shape, form, "black", high=1.52)
    return BVHTree.FromPolygons(shape.skin.verts, shape.skin.faces), [(z, w + EASE, front, back) for z, w, front, back in form["torso"]]


# ------------------------------------------------------------------------------------------------ the worker
def snapped(tree, point, off):
    """The nearest place of a surface to `point`, `off` out of it, and the way it faces there."""
    at, normal, _i, _d = tree.find_nearest(Vector(point))
    if normal.dot(Vector((at.x, at.y - .02, 0))) < 0 and abs(normal.z) < .8:
        normal = -normal
    if abs(normal.z) >= .8 and normal.z < 0:
        normal = -normal
    return at + normal * off, normal


def webbing(s, tree, path, half, colour, weights, closed=False):
    """A strap laid on a surface: its two edges sunk into it, its face just clear of it."""
    path = [Vector(p) for p in path]
    points = [snapped(tree, p, 0.0) for p in path]
    rows = []
    n = len(points)
    for k, (p, normal) in enumerate(points):
        before = points[(k - 1) % n if closed else max(k - 1, 0)][0]
        after = points[(k + 1) % n if closed else min(k + 1, n - 1)][0]
        across = (after - before).normalized().cross(normal).normalized()
        row = []
        for u, off in ((-1.0, -.006), (-.9, .008), (.9, .008), (1.0, -.006)):
            at, _n = snapped(tree, p + across * half * u, 0.0)
            row.append(at + normal * off)
        rows.append(row)
    s.part()
    ids = [[s.vert(p, weights(p)) for p in row] for row in rows]
    pairs = list(zip(ids, ids[1:])) + ([(ids[-1], ids[0])] if closed else [])
    for (a, b), normal in zip(pairs, [q[1] for q in points]):
        for k in range(3):
            start = len(s.faces)
            s.face((a[k], a[k + 1], b[k + 1], b[k]), colour)
            s.aim(start, normal)


def pouch(s, centre, size, out, colour, flap, bone="pelvis"):
    """A soft pouch on the belt: its body swells below, a flap folds over its top. out: the way it faces, in the plane."""
    out = Vector(out).normalized()
    along = Vector((-out.y, out.x, 0))
    w, d, h = size
    c = Vector(centre)

    def ring(z, half, near, far):
        return [c + Vector((0, 0, z)) + along * a + out * b for a, b in ((-half, near), (-half, far * .7), (-half * .7, far), (half * .7, far), (half, far * .7), (half, near))]
    s.loft([ring(-h / 2, w * .40, 0, d * .60), ring(-h * .34, w * .50, 0, d), ring(h * .08, w * .48, 0, d * .90), ring(h * .09, w * .54, -d * .1, d * 1.08), ring(h * .50, w * .42, -d * .1, d * .62)],
           lambda band, _k: flap if band > 1 else colour, bone)


def worker_harness(form, body, c):
    """A belt with pouches, two shoulder straps and a sample tank across the back."""
    piece = Piece("Harness")
    s = piece.skin
    faces = [f for f, colour in zip(body.s.faces, body.s.colours)]
    keep = [f for f in faces if all(.90 < body.s.verts[i].z < 1.52 and abs(body.s.verts[i].x) < .24 and len(body.s.weights[i]) and HEAD not in body.s.weights[i] for i in f)]
    tree = BVHTree.FromPolygons(body.s.verts, keep)
    spine = lambda p: blend(p.z, TORSO_STOPS)
    belt = []
    w, front, back = grey_forms.table_at(form["torso"], .985)
    for k in range(16):
        a = 2 * math.pi * (k + .5) / 16
        belt.append(((w * 1.05) * math.sin(a), (front + back) / 2 - (back - front) / 2 * 1.05 * math.cos(a), .985))
    webbing(s, tree, belt, .022, c["strap"], lambda _p: "pelvis", closed=True)
    # over the belly, the shoulder and down the back, with a point at each row of the torso, where the body bends
    over = [(.060, -.120, 1.000), (.060, -.126, 1.030), (.062, -.150, 1.100), (.066, -.126, 1.190), (.074, -.090, 1.300), (.082, -.066, 1.412), (.086, -.044, 1.466), (.088, -.010, 1.490), (.088, .050, 1.490),
            (.084, .084, 1.466), (.080, .098, 1.412), (.072, .090, 1.300), (.062, .070, 1.190), (.056, .070, 1.100), (.050, .082, 1.000)]
    for sgn in (1, -1):
        webbing(s, tree, [(sgn * x, y, z) for x, y, z in over], .015, c["strap"], spine)
        pouch(s, (sgn * w * .97, .036, .974), (.108, .066, .096), (sgn, .30, 0), c["pouch"], c["strap"])
    # the sample tank: a drum lying across the small of the back, short enough for the arms to swing past, with a lit window near each end
    centre = Vector((0, .125, 1.190))
    rows = [(-.158, .030, "metal"), (-.142, .062, "metal"), (-.112, .062, "lit"), (-.052, .062, "metal"), (.052, .062, "lit"), (.112, .062, "metal"), (.142, .062, "metal"), (.158, .030, "metal")]
    s.loft([ellipse(centre + Vector((x, 0, 0)), r, r, 8, Y, Z) for x, r, _k in rows], lambda band, _k: c[rows[band][2]], "spine_01")
    return piece


# ------------------------------------------------------------------------------------------------ the suit
def suit(form, c, boot=True, glove=None, panel=None, back=None, high=1.5):
    piece = Piece("Suit", ("trunk", "thighs", "shins", "arms", "elbows", "forearms", *(("feet",) if boot else ()), *(("hands",) if glove else ())))
    s = piece.skin
    first = trunk(piece, form, c["suit"], low=.28 if boot else 0.0, high=high)
    for band in range(sum(row[0] < high for row in form["torso"]) - 1 if back else 0):                  # the two middle columns of the back
        s.colours[first + band * 12 + 5] = s.colours[first + band * 12 + 6] = c[back]
    for outline, colour, behind in panel or ():
        s.inlay(first, outline, c[colour], (lambda b: lambda p: (p.y > .01) == b)(behind))
    table = grey_forms.arm_table(form, EASE)
    grey_forms.arms(s, table, c["suit"])
    cuffs = {}
    for side, sgn in SIDES:                                # a turned cuff
        ry, rz = table[-1][3:]
        rows = s.loft([ellipse((sgn * x, .066, 1.441), ry + e, rz + e, 6, Y, Z) for x, e in ((.690, .010), (.740, .008))], c["trim"] if not glove else c["boot"], f"lowerarm_{side}")
        cuffs[side] = [s.verts[i] for i in rows[-1]]
    if boot:
        boots(piece, form, c.get("boot", c["suit"]), "rubber")
    if glove:
        wearer = fresh_people.Body()
        wearer.s = s
        for side, sgn in SIDES:
            fresh_people.grey_hand(wearer, sgn, c[glove], cuffs[side], GLOVE_EASE)
    return piece


def leader_suit(form, _body, c):
    """The suit has a long panel in its front, edged, that ends in a point at the hips, and one down its back: part of the surface, so no leg can cut it."""
    def panel(w):
        return [(0, .895 - w * .6), (.040 + w, .960), (.036 + w, 1.12), (.052 + w, 1.30), (.074 + w, 1.475), (-.074 - w, 1.475), (-.052 - w, 1.30), (-.036 - w, 1.12), (-.040 - w, .960)]

    def halves(outline):                                   # (a cut needs a convex outline: the panel is made of three, below, at and above the waist)
        p = outline
        return [p[0], p[1], p[8]], [p[1], p[2], p[7], p[8]], [p[2], p[3], p[6], p[7]], [p[3], p[4], p[5], p[6]]
    return suit(form, c, panel=[(part, colour, False) for colour, w in (("trim", .010), ("panel", 0.0)) for part in halves(panel(w))], back="panel")


def leader_mantle(form, _body, c):
    """Pointed shoulders, and a collar that stands up beside the neck like two raised leaves, low behind so that the long skull can tip back."""
    piece = Piece("Mantle")
    s = piece.skin
    neck_y = .012
    ring_cape(piece, [
        [(0, -.046, 1.492), (.022, -.044, 1.492), (.044, -.030, 1.493), (.058, -.004, 1.495), (.060, .020, 1.496), (.056, .044, 1.495), (.042, .066, 1.493), (.022, .080, 1.492), (0, .082, 1.492)],
        [(0, -.080, 1.455), (.046, -.080, 1.458), (.092, -.064, 1.474), (.135, -.014, 1.500), (.150, .058, 1.512), (.135, .112, 1.500), (.092, .124, 1.474), (.046, .122, 1.458), (0, .120, 1.455)],
        [(0, -.118, 1.350), (.060, -.112, 1.385), (.132, -.098, 1.428), (.222, -.018, 1.492), (.318, .070, 1.560), (.222, .146, 1.492), (.132, .148, 1.428), (.060, .142, 1.385), (0, .140, 1.330)]],
        c["panel"], c["trim"], (*suited(form), .45))
    low = [(.030, -.056, 1.478), (.058, -.034, 1.482), (.076, .006, 1.486), (.074, .050, 1.486), (.044, .088, 1.484), (0, .098, 1.482)]
    top = [(.046, -.074, 1.514), (.100, -.066, 1.580), (.168, .000, 1.690), (.206, .074, 1.835), (.142, .138, 1.690), (0, .170, 1.600)]
    columns = [(Vector(a), Vector(b)) for a, b in zip(low, top)]
    columns = [(Vector((-a.x, a.y, a.z)), Vector((-b.x, b.y, b.z))) for a, b in columns[:-1]] + columns[::-1]
    s.part()
    rows, first = [], len(s.faces)
    for a, b in columns:
        belly = a.lerp(b, .5) + Vector((a.x, a.y - neck_y, 0)) * .10
        inward = Vector((-a.x, neck_y - a.y, 0)).normalized() * .015
        rows.append([s.vert(p, {"spine_03": 1.0 - t, "neck_01": t} if t else "spine_03")            # its upper edge gives a little with the neck
                     for p, t in ((a, 0), (belly, .15), (b, .4), (belly + inward, .15), (a + inward, 0))])
    for a, b in zip(rows, rows[1:]):
        for k in range(5):
            corners = [a[k], a[(k + 1) % 5], b[(k + 1) % 5], b[k]]
            s.face(corners if k < 2 else [*corners[1:], corners[0]], c["panel"] if k < 2 else c["trim"])           # (inside and outside are cut along the same diagonal)
    s.face(rows[0], c["trim"])
    s.face(rows[-1][::-1], c["trim"])
    s.split_mirrored(first)
    return piece


# ------------------------------------------------------------------------------------------------ the elder
def elder_robe(_form, _body, c):
    """A robe to the ankles in panels of two shades, with bell sleeves, a shawl round the bent shoulders, a rolled cowl and a sash."""
    piece = Piece("Robe", ("trunk", "thighs", "arms", "elbows"))
    s = piece.skin
    top = [(1.475, .092, -.066, .148), (1.42, .142, -.078, .176), (1.34, .136, -.100, .172), (1.22, .124, -.106, .126), (1.06, .118, -.094, .090)]
    s.loft([pleated(*r, n=12) for r in top], c["robe"], lambda p, _i: blend(p.z, TORSO_STOPS), caps=(False, False))
    robe = len(s.faces)
    rows = [(1.085, .126, -.104, .098), (.93, .164, -.116, .128), (.76, .205, -.148, .165), (.66, .225, -.156, .178), (.58, .244, -.162, .190), (.53, .254, -.166, .195), (.485, .262, -.170, .199), (.33, .284, -.179, .206),
            (.265, .290, -.182, .207)]
    hung(piece, rows, [c["robe"]] * 7 + [c["trim"]], .15, dict.fromkeys((FRONT_STRIP, BACK_STRIP, 2, 10, 4, 8), c["fold"]))
    s.loft([pleated(z, w, f, b, n=12) for z, w, f, b in ((1.050, .150, -.127, .122), (1.122, .134, -.116, .110), (1.130, .108, -.090, .086))], c["trim"],
           lambda p, _i: blend(p.z, TORSO_STOPS), caps=(False, False))
    for side, sgn in SIDES:                                # bell sleeves, longer behind (which hangs down when the elbow bends)
        table = [(.065, .056, .056, .040), (.225, .052, .054, .044), (.440, .058, .072, .054), (.660, .088, .140, .080),
                 (.680, .088, .140, .080), (.645, .066, .104, .060)]       # (the lining ends in the cuff: nearer the elbow a bend would push it out)
        rings = []
        for x, ahead, behind, tall in table:
            ring = []
            for p in ellipse((sgn * x, .067, 1.441), 1.0, tall, 6, Y, Z):
                dy = p.y - .067
                ring.append(Vector((p.x, .067 + dy * (ahead if dy < 0 else behind), p.z)))
            rings.append(ring)
        s.loft(rings, lambda band, _k: grey_forms.zone(band, (3, "shadow"), (2, c["trim"]), c["robe"]), grey_forms.arm_weights(side))
    ring_cape(piece, [
        [(0, -.070, 1.470), (.030, -.066, 1.474), (.060, -.046, 1.482), (.078, -.010, 1.492), (.082, .034, 1.498), (.076, .076, 1.502), (.056, .114, 1.504), (.030, .136, 1.504), (0, .142, 1.504)],
        [(0, -.104, 1.410), (.058, -.098, 1.420), (.110, -.076, 1.450), (.160, -.042, 1.508), (.184, .064, 1.526), (.162, .148, 1.516), (.112, .182, 1.440), (.058, .196, 1.420), (0, .200, 1.420)],
        [(0, -.138, 1.270), (.070, -.124, 1.320), (.142, -.104, 1.385), (.236, -.034, 1.476), (.290, .066, 1.520), (.236, .160, 1.482), (.144, .206, 1.385), (.072, .208, 1.310), (0, .200, 1.240)]],
        c["shawl"], c["under"], (BVHTree.FromPolygons(s.verts, s.faces[:robe]), top, 1.0))
    # the cowl: a soft roll of cloth round the neck, lower in front
    s.part()
    rows = []
    for k in range(7):
        a = 2 * math.pi * k / 7
        out = Vector((math.sin(a), -math.cos(a), 0))
        centre = Vector((.074 * out.x, .022 + .092 * out.y, 1.490 + .024 * out.y))
        r = .033
        rows.append([s.vert(p, "spine_03") for p in ellipse(centre, r * 1.15, r, 3, out, Z, turn=.25)])
    for k in range(7):
        a, b = rows[k], rows[(k + 1) % 7]
        for q in range(3):
            s.face((a[q], a[(q + 1) % 3], b[(q + 1) % 3], b[q]), c["shawl"])
    return piece


# ------------------------------------------------------------------------------------------------ the scout
def scout_suit(form, _body, c):
    knees = [(.092 + dx * .040, .53 + dz * .052) for dx, dz in ((-.8, -1), (.8, -1), (1, 0), (.7, 1), (-.7, 1), (-1, 0))]
    piece = suit(form, c, glove="boot", high=1.42, panel=((knees, "boot", False), ([(-x, z) for x, z in knees], "boot", False)))
    s = piece.skin
    w, front, back = grey_forms.table_at(form["torso"], 1.03)
    held, ring = (lambda p, _i: blend(p.z, TORSO_STOPS)), fresh_people.Body().torso_ring            # (it bends as the suit under it does)
    s.loft([ring(z, w + e, front - e, back + e) for z, e in ((1.000, .014), (1.008, .024), (1.050, .020), (1.056, .010))], c["boot"], held, caps=(False, False))
    s.plate([(-.026, front - .030, 1.008), (.026, front - .030, 1.008), (.026, front - .030, 1.046), (-.026, front - .030, 1.046)], (0, .012, 0), c["trim"], blend(1.027, TORSO_STOPS))
    return piece


HOOD = ((0, 0), (.46, .015), (.82, .13), (.99, .36), (.98, .60), (.80, .80), (.46, .94), (0, 1.0))      # half a hood's opening, from under the chin up to its crown


def scout_hood(form, _body, c):
    """A close hood whose crown runs back into a point, on a short cape; the eyes look out of a wide opening."""
    piece = Piece("Hood", tall=True)
    s = piece.skin
    # (y at the bottom, y at the top, z of the bottom, height, half width, how sharp the crown is)
    rows = [(-.040, -.070, 1.520, .380, .166, .0), (-.058, -.122, 1.500, .428, .200, .010), (-.044, -.080, 1.490, .458, .218, .016), (.005, .015, 1.480, .474, .224, .018), (.062, .125, 1.476, .440, .200, .020),
            (.118, .245, 1.492, .330, .120, .022), (.262, .355, 1.560, .110, .022, .006)]
    rings = []
    for low, high, z0, tall, w, sharp in rows:
        half = [Vector((x * w, low + (high - low) * t, z0 + tall * t + (sharp if k == 7 else 0))) for k, (x, t) in enumerate(HOOD)]
        rings.append([*half, *(Vector((-p.x, p.y, p.z)) for p in half[-2:0:-1])])
    s.loft(rings, lambda band, _k: c["hood"] if band else "shadow",
           lambda p, _i: blend(p.z, [(1.49, "spine_03"), (1.55, "neck_01"), (1.63, HEAD)]), caps=(False, True))
    ring_cape(piece, [
        [(0, -.066, 1.490), (.040, -.064, 1.492), (.074, -.046, 1.500), (.092, -.010, 1.522), (.096, .024, 1.538), (.088, .060, 1.538), (.068, .092, 1.528), (.036, .110, 1.518), (0, .114, 1.518)],
        [(0, -.112, 1.440), (.056, -.108, 1.445), (.112, -.088, 1.466), (.166, -.046, 1.522), (.188, .064, 1.538), (.168, .134, 1.528), (.114, .146, 1.466), (.058, .152, 1.445), (0, .152, 1.440)],
        [(0, -.136, 1.255), (.066, -.128, 1.330), (.140, -.114, 1.392), (.240, -.036, 1.470), (.302, .066, 1.514), (.240, .150, 1.474), (.142, .158, 1.392), (.070, .156, 1.330), (0, .150, 1.225)]],
        c["hood"], c["under"], (*suited(form), 1.0))
    return piece


# ------------------------------------------------------------------------------------------------ the medic
MEDIC_LEG = [(.82, .004, .060, .066), (.68, .000, .050, .053), (.56, -.006, .043, .047), (.50, .002, .044, .047), (.36, .024, .043, .049), (.105, .036, .035, .040)]
MEDIC_HEM = (1.004, 1.002, .984, .962, .954, .952, .952)          # the jacket's hem from the middle of the front (over the lap, sitting) round to the back


def medic_coat(form, body, c):
    """A jacket to the hips that flares from a narrow waist and closes down one side, a standing collar, turned-up cuffs, straight trousers with the same
    cuffs, and a round mirror on a band. The jacket ends over the crease of the hip in front, so that a thigh that comes up never meets it."""
    piece = Piece("Coat", ("trunk", "thighs", "shins", "arms", "elbows"))
    s = piece.skin
    trunk(piece, {**form, "leg": MEDIC_LEG}, c["coat"], high=1.2)
    for side, sgn in SIDES:
        s.loft([ellipse((sgn * .092, y, z), rx, ry, 8, X, Y) for z, y, rx, ry in ((.168, .034, .037, .042), (.160, .034, .044, .049), (.098, .036, .042, .047), (.100, .036, .030, .034))],
               c["panel"], lambda p, _i, held=((.14, f"foot_{side}"), (.20, f"calf_{side}")): blend(p.z, held))
    first = len(s.faces)

    def hem(w, front, back, up):
        return [Vector((p.x, p.y, MEDIC_HEM[min(k, 12 - k)] + up)) for k, p in enumerate(pleated(0, w, front, back, n=12))]
    rings = [pleated(*r, n=12) for r in ((1.507, .058, -.044, .060), (1.475, .108, -.052, .094), (1.412, .144, -.076, .110), (1.33, .124, -.094, .100), (1.20, .106, -.090, .078),
                                         (1.12, .114, -.090, .082), (1.055, .150, -.106, .108))]
    rings += [hem(.176, -.120, .134, .030), hem(.185, -.127, .143, 0.0), hem(.172, -.114, .130, .004), hem(.080, -.045, .055, .040)]          # (its floor lies in the trunk)
    paints = [c["coat"]] * 7 + [c["panel"]] * 3
    s.loft(rings, lambda band, _k: paints[band], lambda p, _i: blend(p.z, TORSO_STOPS))
    left, right = cloth.PART + .002, cloth.PART + .040     # the closing runs down one side
    s.inlay(first, [(left, .94), (right, .94), (right, 1.440), (left, 1.440)], c["panel"], lambda p: p.y < -.05)
    for sgn in (1, -1):                                    # a pocket's edge
        s.inlay(first, [(sgn * .084, 1.046), (sgn * .132, 1.056), (sgn * .132, 1.072), (sgn * .084, 1.062)][::sgn], c["panel"], lambda p: p.y < -.02)
    s.loft([ellipse((0, y, z), rx, ry, 8, X, Y) for z, y, rx, ry in ((1.480, .010, .070, .066), (1.550, -.004, .062, .062), (1.510, .004, .044, .044))],
           lambda band, _k: c["panel"] if band < 1 else c["coat"], lambda p, _i: blend(p.z, [(1.50, "spine_03"), (1.56, "neck_01")]))
    table = grey_forms.arm_table(form, .010, .600)
    grey_forms.arms(s, table, c["coat"])
    for side, sgn in SIDES:
        ry, rz = table[-1][3:]
        s.loft([ellipse((sgn * x, .067, 1.441), ry + e, rz + e, 7, Y, Z) for x, e in ((.548, .012), (.614, .018))], c["panel"], f"lowerarm_{side}")
    mirror(s, body, form, c)
    return piece


def mirror(s, body, form, c):
    """The examiner's head band and the round mirror on it."""
    y0, z0, size = form["head"]["place"]
    tree = BVHTree.FromPolygons(body.s.verts, [f for f in body.s.faces if all(HEAD in body.s.weights[i] for i in f)])
    s.part()
    rings = []
    angles = [q * sgn for sgn in (1, -1) for q in (grey_forms.COLUMNS if sgn > 0 else grey_forms.COLUMNS[-2:0:-1])]
    for angle in angles:
        a = math.radians(angle)
        way = Vector((math.sin(a), -math.cos(a), 0))
        row = []
        for dz, off in ((-.013, -.006), (-.012, .007), (.012, .007), (.013, -.006)):
            z = z0 + (.338 - .010 * math.cos(a) + dz) * size
            at = tree.ray_cast(Vector((0, y0 + .02, z)) + way, -way)[0]
            row.append(s.vert(at + way * off, HEAD))
        rings.append(row)
    for k in range(16):
        for q in range(3):
            s.face((rings[k][q], rings[k][q + 1], rings[(k + 1) % 16][q + 1], rings[(k + 1) % 16][q]), c["panel"])
            a = math.radians(angles[k])
            s.aim(len(s.faces) - 1, (math.sin(a), -math.cos(a), (-.6, 0, .6)[q]))
    front = tree.ray_cast(Vector((0, -1, z0 + .338 * size)), Vector((0, 1, 0)))[0]
    axis = Vector((0, -1, .22)).normalized()
    up = Vector((0, .22, 1)).normalized()
    centre = front + Vector((0, 0, .012))
    rows = [(-.004, .022), (.010, .030), (.024, .052), (.026, .042), (.014, .012)]
    s.loft([ellipse(centre + axis * d, r, r, 8, X, up) for d, r in rows], lambda band, _k: c["lit"] if band > 2 else c["metal"], HEAD)
