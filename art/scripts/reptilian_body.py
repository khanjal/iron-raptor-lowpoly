"""The Reptilian (GP_Reptilian_01), drawn from a real reptile's head: a muzzle with depth, a jaw line, a brow ridge over eyes set in the sides of the
head, backswept horns, a thick neck and a countershaded skin. Sizes and parts: docs/assets/briefs/reptilian.md.

Everything that makes one Reptilian another shape is in a Look (skull, horns, build, tail, hide); the defaults are GP_Reptilian_01. What a Look
adds on top (a frill, armor, later clothes) goes in its `extras`, drawn after the body.

fresh_people.py casts it, so it is built as the other aliens are:  python art/scripts/fresh_people.py reptilian
"""

import math
import sys
from dataclasses import dataclass
from pathlib import Path

from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit_hands
import fresh_people as fp
from fresh_mesh import blend, ellipse, mirrored

X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
DROP = -.045                                    # the head is drawn this much higher than it sits, to keep its numbers round

# rings along the muzzle: y, then (x, z) of: crown, brow, eye top, eye bottom, upper lip, lower lip, jaw edge, chin
SKULL = [
    (-.272, [(0, 1.746), (.015, 1.744), (.025, 1.734), (.028, 1.723), (.030, 1.710), (.029, 1.699), (.019, 1.688), (0, 1.686)]),
    (-.248, [(0, 1.776), (.034, 1.774), (.045, 1.758), (.048, 1.736), (.050, 1.712), (.047, 1.698), (.035, 1.671), (0, 1.665)]),
    (-.175, [(0, 1.774), (.036, 1.774), (.048, 1.762), (.055, 1.740), (.063, 1.710), (.060, 1.695), (.047, 1.652), (0, 1.644)]),
    (-.114, [(0, 1.794), (.048, 1.804), (.049, 1.794), (.058, 1.752), (.076, 1.708), (.073, 1.693), (.059, 1.644), (0, 1.636)]),
    (-.094, [(0, 1.804), (.078, 1.838), (.050, 1.808), (.055, 1.756), (.082, 1.708), (.079, 1.693), (.064, 1.641), (0, 1.633)]),
    (-.022, [(0, 1.818), (.134, 1.850), (.104, 1.808), (.109, 1.756), (.114, 1.702), (.111, 1.687), (.096, 1.640), (0, 1.634)]),
    (.040, [(0, 1.838), (.092, 1.840), (.118, 1.802), (.138, 1.744), (.132, 1.700), (.128, 1.687), (.104, 1.662), (0, 1.656)]),
    (.098, [(0, 1.822), (.062, 1.816), (.090, 1.786), (.100, 1.744), (.090, 1.708), (.086, 1.696), (.064, 1.689), (0, 1.687)]),
    (.130, [(0, 1.792), (.030, 1.788), (.048, 1.768), (.052, 1.742), (.046, 1.720), (.044, 1.710), (.030, 1.698), (0, 1.694)]),
]
EYE_AT = 4                                      # the eye's flat facet lies between rings EYE_AT and EYE_AT + 1


def low(x, y, z):
    """A point of the head as drawn, where it sits."""
    return Vector((x, y, z + DROP))


def straight(base, tip, r):
    """A horn's line from its base (sunk in the skull) to its tip, a little bowed: (points, radii)."""
    base, tip = Vector(base), Vector(tip)
    return (base, base.lerp(tip, .64) + Vector((0, 0, .008)), tip), (r, r * .50)


def horn_rings(points, radii):
    """The rings round a horn's points. A radius may be a pair (across, deep) for a flat plate. A horn of more than six points is a curl: it has six
    sides and keeps them turned by the X axis, which it never runs along."""
    sides = 6 if len(points) > 6 else 4
    rings = []
    for k, (point, r) in enumerate(zip(points, radii)):
        span = (points[max(k - 1, 0)], points[min(k + 1, len(points) - 1)]) if len(points) > 3 else (points[0], points[-1])
        along = (span[1] - span[0]).normalized()
        a = (Vector(X) - along * along.x).normalized() if sides > 4 else along.cross(Vector(Z)).normalized()
        across, deep = r if isinstance(r, tuple) else (r, r)
        rings.append(ellipse(point, across, deep, sides, a, a.cross(along).normalized()))
    return rings


def horn(body, look, points, radii):
    """A horn along its points, its end pale: one radius a point but the last, which is the tip; with a radius for every point it ends blunt.
    A horn of more than three points may curve, and is ringed in two shades."""
    s, coat = body.s, look.coat
    points = [low(*p) for p in points]
    bent = len(points) > 3
    rings = horn_rings(points, radii)
    sides = len(rings[0])
    pts = [p for ring in rings for p in ring]
    faces, colours = [], []
    for n in range(len(rings) - 1):
        faces += [(sides * n + k, sides * n + (k + 1) % sides, sides * (n + 1) + (k + 1) % sides, sides * (n + 1) + k) for k in range(sides)]
        colours += [coat.ring if bent and n % 2 else coat.horn] * sides
    faces.append(tuple(reversed(range(sides))))
    colours.append(coat.horn)
    last = sides * (len(rings) - 1)
    if len(radii) == len(points):
        faces.append(tuple(range(last, last + sides)))
        colours.append(coat.tip)
    else:
        faces += [(last + k, last + (k + 1) % sides, len(pts)) for k in range(sides)]
        colours += [coat.tip] * sides
        pts.append(points[-1])
    first = len(s.faces)
    s.solid(pts, faces, coat.horn, fp.HEAD)
    s.colours[first:] = colours


def skull_colour(coat, band, side):
    """The planes of the head by the line they start at, from the crown (0) to the chin (6) on either side."""
    h = min(side, 13 - side)
    behind = band > EYE_AT
    if h >= 5:
        return coat.belly
    if h == 4:
        return coat.flank if behind else coat.dark            # the mouth, its corner under the back of the eye
    if h == 3:
        return coat.flank
    if h == 2:
        return coat.band if behind else coat.flank            # the dark stripe running back from the eye
    if h == 1 and band in (EYE_AT - 1, EYE_AT):
        return coat.band                                      # the shaded underside of the brow
    return coat.back


def shade(coat, height, above, below):
    """Countershading: the back's colour above, the belly's below, the flank's between (height: -1 under a part, 1 on top of it)."""
    if height > above:
        return coat.back
    return coat.belly if height < below else coat.flank


def shaped(length=1.0, width=1.0, muzzle=1.0, depth=1.0, crown=0.0, jaw=0.0):
    """The skull's rings pulled into another shape. length: of the muzzle ahead of the eyes; width: of the whole head, muzzle: of the snout alone;
    depth: about the mouth line; crown: how much higher the back of the head stands; jaw: how much deeper the jaw hangs behind the mouth."""
    eye_y, mouth = SKULL[EYE_AT][0], 1.70
    out = []
    for k, (y, half) in enumerate(SKULL):
        wide = width * (muzzle if k < EYE_AT - 1 else 1.0)
        ring = []
        for i, (x, z) in enumerate(half):
            z = mouth + (z - mouth) * depth
            if i < 2 and k > EYE_AT:
                z += crown
            if i > 4 and k >= EYE_AT:
                z -= jaw
            ring.append((x * wide, z))
        out.append((eye_y + (y - eye_y) * length if y < eye_y else y, ring))
    return tuple(out)


def skull(body, look):
    s = body.s
    rings = [mirrored([(x, y, z + DROP) for x, z in half]) for y, half in look.skull]
    first = len(s.faces)
    s.loft(rings, lambda band, side: skull_colour(look.coat, band, side), fp.HEAD)
    end_of_snout(s, look.coat, first)
    s.split_mirrored(first)
    return first


def end_of_snout(s, coat, first):
    """The loft's flat front cap, cut in three so that the mouth line runs round the end of the snout: nose, lip, chin."""
    at = next(i for i in range(first, len(s.faces)) if len(s.faces[i]) == 14 and s.verts[s.faces[i][0]].y < 0)
    ring, group = s.faces[at], s.groups[at]                  # 0..7 from the crown to the chin, then back up the other side: 14 - k mirrors k
    s.faces[at], s.colours[at] = [ring[k] for k in (10, 11, 12, 13, 0, 1, 2, 3, 4)], coat.flank
    for corners, colour in (((4, 5, 9, 10), coat.dark), ((5, 6, 7, 8, 9), coat.belly)):
        s.group = group
        s.face([ring[k] for k in corners], colour)


def eyes(body, look):
    """On the flat facet under each brow: a dark rim, a gold iris and a slit pupil on the eye bone."""
    s = body.s
    (y0, a), (y1, b) = look.skull[EYE_AT], look.skull[EYE_AT + 1]
    for sgn in (1, -1):
        c = [low(sgn * x, y, z) for (x, z), y in ((a[2], y0), (b[2], y1), (b[3], y1), (a[3], y0))]
        centre = sum(c, Vector()) / 4
        u = ((c[1] + c[2]) - (c[0] + c[3])).normalized()             # back along the facet
        v = ((c[0] + c[1]) - (c[2] + c[3])).normalized()             # up it
        n = u.cross(v).normalized()
        if n.x * sgn < 0:
            n = -n
        v = n.cross(u).normalized()
        if v.z < 0:
            v = -v

        def lay(points, lift, colour, bone):
            outline = [centre + (u * du + v * dv) * look.eye + n * lift for du, dv in points]
            if (outline[1] - outline[0]).cross(outline[2] - outline[0]).dot(n) < 0:
                outline = outline[::-1]
            s.plate(outline, -n * (lift + .010), colour, bone)

        # u points back: the rim is drawn out to a point behind and dips to the front, a hooded, level stare
        lay([(-.039, -.008), (-.018, .022), (.018, .024), (.046, .010), (.016, -.022), (-.018, -.022)], .0015, look.coat.liner, fp.HEAD)
        lay([(-.028, -.004), (-.012, .017), (.015, .018), (.029, .006), (.012, -.016), (-.014, -.016)], .0032, look.coat.iris, fp.HEAD)
        side = "L" if sgn > 0 else "R"
        body.eyes[side] = (centre.copy(), n * .7)
        # short of the iris at both ends, so that it does not run onto the rim as the eye slides up or down
        lay([(-.0060, 0), (0, .0108), (.0060, 0), (0, -.0096)], .0052, look.coat.dark, f"Eye_{side}")


def teeth(body, look):
    """Small sharp teeth of both jaws along the lip line, none a tusk."""
    lip = [(y, half[4], half[5]) for y, half in look.skull[:EYE_AT + 1]]

    def at(y):
        for (y0, a0, b0), (y1, a1, b1) in zip(lip, lip[1:]):
            if y <= y1:
                t = max(0.0, (y - y0) / (y1 - y0))
                return (a0[0] + (a1[0] - a0[0]) * t, a0[1] + (a1[1] - a0[1]) * t), (b0[0] + (b1[0] - b0[0]) * t, b0[1] + (b1[1] - b0[1]) * t)
        return lip[-1][1], lip[-1][2]

    front, span = lip[0][0], lip[-1][0] - lip[0][0]
    for f, long, up in look.teeth:
        y = front + span * f
        (ux, uz), (lx, lz) = at(y)
        x, z, way = (lx, lz, 1) if up else (ux, uz, -1)
        for sgn in (1, -1):
            pts = [low(sgn * (x + .0005), y - .010, z), low(sgn * (x + .0005), y + .010, z), low(sgn * (x - .012), y, z - way * .002),
                   low(sgn * (x + .004), y + .003, z + way * long)]
            body.s.solid(pts, [(0, 1, 2), (1, 3, 2), (3, 0, 2), (0, 3, 1)], look.coat.tooth, fp.HEAD)


def on_skull(look, ring, x, z):
    """A point of a mark drawn on the usual skull, at its place on the look's skull, by one of the rings."""
    usual, shape = SKULL[ring][1], look.skull[ring][1]
    crown, chin, low_z, high_z = usual[0][1], usual[7][1], shape[7][1], shape[0][1]
    return x * shape[3][0] / usual[3][0], low_z + (z - chin) * (high_z - low_z) / (crown - chin)


def face_marks(body, look, first):
    """Nostrils at the snout's end and the round ear drum behind the jaw: colour cut into the skin."""
    s = body.s
    end = look.skull[0][0] + .037
    for sgn in (1, -1):
        marks = [on_skull(look, 0, x, z) for x, z in ((.012, 1.744), (.026, 1.756), (.036, 1.750), (.022, 1.740))]
        s.inlay(first, [(sgn * x, z + DROP) for x, z in marks], look.coat.dark, where=lambda c, sgn=sgn: c.y < end and c.x * sgn > 0)
    if look.ears:
        r, yc = .018, .058
        x_out, zc = on_skull(look, 6, .07, 1.734)
        s.inlay(first, [(yc + r * math.cos(k * math.pi / 3), zc + DROP + r * math.sin(k * math.pi / 3)) for k in range(6)], look.coat.band,
                axes=(1, 2), where=lambda c: abs(c.x) > x_out)


def horns(body, look):
    for sgn in (1, -1):
        for points, radii in look.horns:
            horn(body, look, [(sgn * p[0], p[1], p[2]) for p in points], radii)


NECK_WEIGHTS = [(1.45, "spine_03"), (1.52, "neck_01"), (1.60, fp.HEAD)]
# y, z, radius across, radius deep
NECK = [(.052, 1.400, .182, .134), (.052, 1.475, .146, .136), (.044, 1.540, .116, .128), (.034, 1.605, .102, .114), (.032, 1.665, .092, .094),
        (.042, 1.725, .062, .058)]


def behind(torso, z):
    """How far back the torso's skin is at height z."""
    under, over = next((a, b) for a, b in zip(torso, torso[1:]) if z <= b[0])
    return under[3] + (over[3] - under[3]) * (z - under[0]) / (over[0] - under[0])


def neck(body, look):
    """A thick neck that swells into the shoulders, its throat pale. Its end is well inside the back: the rings under the shoulders are drawn in
    from behind, or the end comes through the upper back of a shallow one, at once or when the head turns."""
    wide, deep = look.neck
    rings = []
    for y, z, rx, ry in NECK:
        front, back = y - ry * deep, y + ry * deep
        if z < 1.50:
            back = min(back, behind(look.torso, z) - .035)
        rings.append(ellipse((0, (front + back) / 2, z), rx * wide, (back - front) / 2, 10, X, Y))

    def colour(_band, side):
        return shade(look.coat, math.sin(2 * math.pi * (side + 1) / 10), .5, -.5)

    body.s.loft(rings, colour, lambda p, _i: blend(p.z, NECK_WEIGHTS))


# torso: z, half width, front y, back y
TORSO = [(0.93, .166, -.104, .132), (1.05, .132, -.102, .108), (1.17, .160, -.136, .122), (1.30, .222, -.166, .166),
         (1.42, .244, -.146, .190), (1.51, .192, -.100, .172), (1.56, .080, -.042, .104)]
LEGS = [(.82, -.012, .098, .122), (.64, -.034, .064, .076), (.52, -.026, .050, .058), (.38, .046, .058, .074), (.22, .092, .040, .046),
        (.07, .030, .040, .044)]


def girth(hips=1.0, waist=1.0, chest=1.0, depth=1.0, hump=0.0):
    """The torso's rings in another build: widths at the hips, waist and chest, depth front to back, hump: how much further the upper back stands out."""
    wide = (hips, waist, (waist + chest) / 2, chest, chest, chest, chest)
    rows = []
    for (z, w, front, back), f in zip(TORSO, wide):
        mid = (front + back) / 2
        rows.append((z, w * f, mid + (front - mid) * depth, mid + (back - mid) * depth + (hump if z in (1.30, 1.42, 1.51) else 0.0)))
    return tuple(rows)


def trunk(body, look):
    coat, torso = look.coat, look.torso
    rows = []
    for under, over in zip(torso[:-1], torso[1:]):
        split = over[0] <= 1.43                                  # up to the chest a broad belly plate and the narrow seam over it
        for number, f in enumerate((0.0, .80) if split else (0.0,)):
            rows.append((*(a + (b - a) * f for a, b in zip(under, over)), coat.seam if number else coat.belly))
    rows.append((*torso[-1], coat.flank))
    first = len(body.s.faces)
    body.bare_body(rows, [(z, y, rx * look.legs, ry * look.legs) for z, y, rx, ry in LEGS], coat.flank)
    body.trunk_span = (first, len(body.s.faces))
    trunk_colours(body.s, coat, first, rows)
    saddles(body.s, look, first)
    return first


def trunk_colours(s, coat, first, rows):
    """The torso's twelve faces a band, from the neck down: the belly plates and seams in front, the dark back behind."""
    for band, row in enumerate(rows[::-1][1:]):
        for k in range(12):
            if k in fp.FRONT_SIDES:
                colour = row[4]
            else:
                colour = coat.back if k in (4, 5, 6, 7) else coat.flank
            s.colours[first + band * 12 + k] = colour


def saddles(s, look, first):
    """Dark saddles down the back, chevrons that point to the tail."""
    for z, w in look.saddles:
        for sgn in (1, -1):
            s.inlay(first, [(0, z - .028), (sgn * w, z + .034), (sgn * w, z + .076), (0, z + .036)], look.coat.band, where=lambda c: c.y > .060)


def scale_blade(body, y, z, size, weights, colour):
    """A backswept scale of the spine, its root sunk in the skin."""
    pts = [(.008, y - .032, z + size * .60), (.008, y - .032, z - size * .60), (.008, y + size * .80, z - size * .40)]
    body.s.plate(pts, (-.016, 0, 0), colour, weights)


def spine_weights(z):
    """The bones something standing on the back at height z goes with."""
    return blend(z, NECK_WEIGHTS) if z > 1.45 else blend(z, fp.TORSO_STOPS)


def ridge(body, look):
    for y, z, size in look.ridge:
        scale_blade(body, y, z, size, spine_weights(z), look.coat.horn)


# y, z, radius across, radius up
TAIL = [(.040, 1.010, .100, .095), (.170, .915, .100, .096), (.295, .800, .084, .084), (.420, .675, .068, .068), (.545, .562, .052, .052),
        (.670, .480, .039, .038), (.795, .440, .027, .026), (.905, .448, .017, .016), (1.000, .500, .006, .006)]


def tail_shape(length=1.0, thick=1.0, curl=0.0, lift=0.0):
    """The tail's rings longer or shorter and thicker or thinner; curl lifts its end, lift carries all of it higher from close behind the root
    (clear of the heels in a run)."""
    root, count = TAIL[0], len(TAIL) - 1
    rows = []
    for k, (y, z, rx, rz) in enumerate(TAIL):
        up = min(1.0, k / count / .45)
        rows.append((root[0] + (y - root[0]) * length, z + curl * (k / count) ** 3 + lift * up * up * (3 - 2 * up), rx * thick, rz * thick))
    return tuple(rows)


def mark_tail(body, start):
    """The vertices made since number `start` are the tail's (seat_tail.py swings them aside, sitting)."""
    body.marks = getattr(body, "marks", {})
    body.marks.setdefault("seat_tail", set()).update(range(start, len(body.s.verts)))


def tail(body, look):
    coat, rows = look.coat, look.tail
    if not rows:
        return
    rings, ups = [], []
    for k, (y, z, rx, rz) in enumerate(rows):
        a, b = rows[max(k - 1, 0)], rows[min(k + 1, len(rows) - 1)]
        along = Vector((0, b[0] - a[0], b[1] - a[1])).normalized()
        up = along.cross(Vector((-1, 0, 0))).normalized()
        ups.append(up if up.z > 0 else -up)
        rings.append(ellipse((0, y, z), rx, rz, 8, X, ups[-1]))

    def colour(band, side):
        height = math.sin(2 * math.pi * (side + 1) / 8)
        if height < -.6:
            return coat.belly
        if band % 2:
            return coat.band                                     # rings of the tail
        return coat.back if height > .6 else coat.flank

    first, start = len(body.s.faces), len(body.s.verts)
    body.s.loft(rings, colour, "pelvis")
    body.tail_line = [list(row) for row in rows]
    body.tail_span = (first, len(body.s.faces))
    for k in range(look.tail_from, look.tail_from + look.tail_blades):
        y, z, _rx, rz = rows[k]
        top = Vector((0, y, z)) + ups[k] * rz * .80
        scale_blade(body, top.y, top.z + .006, rz * look.tail_blade, "pelvis", coat.horn)
    mark_tail(body, start)


ARM = [(.15, .104, .104), (.215, .124, .120), (.31, .088, .092), (.452, .058, .058), (.51, .070, .072), (.60, .063, .062), (.69, .046, .040),
       (.745, .040, .032)]


def arm(body, look, side, sgn):
    s, coat = body.s, look.coat
    first = len(s.faces)
    body.arm(side, sgn, [(x, ry * look.arms, rz * look.arms) for x, ry, rz in ARM], [coat.flank] * (len(ARM) - 1))
    for band in range(len(ARM) - 1):
        for k in range(8):
            height = math.sin(2 * math.pi * (k + 1) / 8)
            colour = shade(coat, height, .5, -.8)
            if band in (3, 5) and height > -.1:
                colour = coat.band                                # two bars over the forearm
            s.colours[first + band * 8 + k] = colour


def hand(body, look, side, sgn):
    """A broad palm and the skeleton's four fingers and thumb, each ending in a hooked claw."""
    s, coat = body.s, look.coat
    rows = [(.722, .065, .034, .029), (.778, .064, .048, .025), (.832, .068, .056, .019), (.868, .071, .055, .012)]
    rings = [ellipse((sgn * x, y, 1.440), w, t, 6, Y, Z, power=.7, turn=0) for x, y, w, t in rows]
    s.loft(rings, coat.flank, f"hand_{side}")
    for digit in kit_hands.DIGITS:
        kit_hands.digit_mesh(body, digit, sgn, coat.flank, (1.14, .0005))
        points, bones = kit_hands.joints(digit, sgn)
        if digit == "thumb":
            end = points[2].lerp(points[3], kit_hands.THUMB_SHORT) + Vector((0, kit_hands.TUCK[3], 0))
            before = points[2] + Vector((0, kit_hands.TUCK[2], 0))
        else:
            spread = Vector((0, kit_hands.SPREAD[digit], 0))
            end = points[2].lerp(points[3], kit_hands.FINGER_SHORT) + spread + Vector((0, 0, kit_hands.CURL[3]))
            before = points[2] + spread + Vector((0, 0, kit_hands.CURL[2]))
        along = (end - before).normalized()
        across = along.cross(Vector(Z)).normalized()
        up = across.cross(along).normalized()
        root = end - along * .007
        base = [root + across * .012, root + up * .012, root - across * .012, root - up * .012]
        # the index claw is shorter and less hooked: the longer one went into the thumb as a running hand closes
        long, hook = (.022, .009) if digit == "index" else (.028, .014)
        s.solid([*base, end + along * long - up * hook], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)], coat.claw, bones[2])
    kit_hands.web(s, side, sgn, coat.flank, (.752, .055, 1.438), (.032, .025))


HORNS = (straight((.100, -.012, 1.828), (.158, .122, 1.884), .024),          # over the eye
         straight((.060, .060, 1.816), (.096, .250, 1.922), .033),           # the long pair
         straight((.108, .052, 1.704), (.172, .140, 1.688), .021))           # at the jaw's angle
# along the lip from the snout's end to the eye: how far along, how long, whether it stands up from the lower jaw
TEETH = ((.10, .022, False), (.23, .013, True), (.37, .027, False), (.52, .014, True), (.66, .019, False))


@dataclass(frozen=True)
class Coat:
    """The swatch of each area of the hide."""
    back: str = "roof_green"
    flank: str = "mould"
    belly: str = "wallpaper"
    seam: str = "tan_uniform"
    band: str = "dark_brown"
    horn: str = "dead_wood"
    ring: str = "wood_grey"                      # every other band of a curved horn
    tip: str = "horn_cream"
    claw: str = "horn_cream"
    tooth: str = "cream"                         # apart from the claws, so that repainting those leaves the teeth
    iris: str = "paint_yellow"
    liner: str = "shadow"
    dark: str = "black"
    extra: str = "food_orange"                   # what only one shape has: a frill's skin and its second shade, its ribs and its back; a crest; scars
    extra2: str = "barn_red"
    rib: str = "wood_dark"
    under: str = "fabric_mustard"


@dataclass(frozen=True)
class Look:
    """One Reptilian's shape and hide; the defaults are GP_Reptilian_01."""
    coat: Coat = Coat()
    skull: tuple = tuple(SKULL)
    horns: tuple = HORNS
    teeth: tuple = TEETH
    eye: float = 1.0                             # size of the eyes
    ears: bool = True
    neck: tuple = (1.0, 1.0)                     # width and depth of the neck
    torso: tuple = tuple(TORSO)
    arms: float = 1.0                            # thickness
    legs: float = 1.0
    saddles: tuple = ((1.06, .085), (1.22, .125), (1.38, .160))
    # the first stands on the neck below the fold the skin makes as the head tips back in a crouch
    ridge: tuple = ((.165, 1.540, .052), (.182, 1.450, .064), (.172, 1.300, .054), (.128, 1.160, .040))
    tail: tuple = tuple(TAIL)                    # () for none
    tail_blades: int = 4
    tail_from: int = 1                           # the ring the first of them stands on
    tail_blade: float = .50                      # a tail scale's size as a share of the ring's thickness
    foot: object = None                          # fn(body, side, sgn, coat) for another foot than the clawed one
    head_marks: tuple = ()                       # fn(body, look, first face of the skull): colour cut into the head
    extras: tuple = ()                           # fn(body, look): parts over the body


def reptilian(body, look=Look()):
    """The whole figure, in the humanoid rig's units (fresh_people.assemble scales it to its height)."""
    neck(body, look)
    first = skull(body, look)
    for mark in look.head_marks:                  # before the teeth and eyes, so that a mark cuts only the skull
        mark(body, look, first)
    teeth(body, look)
    eyes(body, look)
    face_marks(body, look, first)
    horns(body, look)
    trunk(body, look)
    ridge(body, look)
    tail(body, look)
    for side, sgn in fp.SIDES:
        arm(body, look, side, sgn)
        hand(body, look, side, sgn)
        if look.foot:
            look.foot(body, side, sgn, look.coat)
        else:
            fp.claw_foot(body, side, sgn, look.coat.flank, look.coat.claw)
    for extra in look.extras:
        extra(body, look)
