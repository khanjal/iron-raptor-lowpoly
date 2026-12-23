"""The Reptilian (GP_Reptilian_01), drawn from a real reptile's head: a muzzle with depth, a jaw line, a brow ridge over eyes set in the sides of the
head, backswept horns, a thick neck and a countershaded skin. Sizes and parts: docs/assets/briefs/reptilian.md.

Run headless:  python art/scripts/reptilian_body.py      (writes out/reptilian/GP_Reptilian_01.glb; site/models is not touched)
"""

import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import gp_clips
import kit_hands
import fresh_people as fp
from fresh_mesh import blend, ellipse, mirrored

ROOT = Path(__file__).resolve().parents[2]
PID, HEIGHT, HEAD_SIZE = "GP_Reptilian_01", 2.012, 1.08
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
BACK, FLANK, BELLY, SEAM, BAND = "roof_green", "mould", "wallpaper", "tan_uniform", "dark_brown"
HORN, TIP, CLAW, IRIS, LINER, DARK = "dead_wood", "horn_cream", "horn_cream", "paint_yellow", "shadow", "black"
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
    (.098, [(0, 1.822), (.062, 1.816), (.090, 1.786), (.100, 1.744), (.090, 1.708), (.086, 1.696), (.064, 1.680), (0, 1.676)]),
    (.130, [(0, 1.792), (.030, 1.788), (.048, 1.768), (.052, 1.742), (.046, 1.720), (.044, 1.710), (.030, 1.690), (0, 1.684)]),
]
EYE_AT = 4                                      # the eye's flat facet lies between rings EYE_AT and EYE_AT + 1


def low(x, y, z):
    """A point of the head as drawn, where it sits."""
    return Vector((x, y, z + DROP))


def spike(body, base, tip, r, bone):
    """A backswept horn: a four-sided cone from base (sunk in the skull) to tip, its last third pale."""
    s = body.s
    base, tip = low(*base), low(*tip)
    along = (tip - base).normalized()
    a = along.cross(Vector(Z)).normalized()
    b = a.cross(along).normalized()
    mid = base.lerp(tip, .64) + Vector((0, 0, .008))
    pts = [*ellipse(base, r, r, 4, a, b), *ellipse(mid, r * .50, r * .50, 4, a, b), tip]
    faces = [(k, (k + 1) % 4, 4 + (k + 1) % 4, 4 + k) for k in range(4)] + [(3, 2, 1, 0)]
    faces += [(4 + k, 4 + (k + 1) % 4, 8) for k in range(4)]
    first = len(s.faces)
    s.solid(pts, faces, HORN, bone)
    s.colours[first + 5:] = [TIP] * 4


def skull(body):
    s = body.s
    rings = [mirrored([(x, y, z + DROP) for x, z in half]) for y, half in SKULL]

    def colour(band, side):
        h = side if side < 7 else 13 - side
        if h == 4:
            return DARK if band <= EYE_AT else FLANK          # the mouth, its corner under the back of the eye
        if h >= 5:
            return BELLY
        if h == 3:
            return FLANK
        if h == 2:
            return BAND if band >= EYE_AT + 1 else FLANK      # the dark stripe running back from the eye
        if h == 1:
            return BAND if band in (EYE_AT - 1, EYE_AT) else BACK          # the shaded underside of the brow
        return BACK

    first = len(s.faces)
    s.loft(rings, colour, fp.HEAD)
    end_of_snout(s, first)
    s.split_mirrored(first)
    return first


def end_of_snout(s, first):
    """The loft's flat front cap, cut in three so that the mouth line runs round the end of the snout: nose, lip, chin."""
    at = next(i for i in range(first, len(s.faces)) if len(s.faces[i]) == 14 and s.verts[s.faces[i][0]].y < 0)
    ring, group = s.faces[at], s.groups[at]                  # 0..7 from the crown to the chin, then back up the other side: 14 - k mirrors k
    s.faces[at], s.colours[at] = [ring[k] for k in (10, 11, 12, 13, 0, 1, 2, 3, 4)], FLANK
    for corners, colour in (((4, 5, 9, 10), DARK), ((5, 6, 7, 8, 9), BELLY)):
        s.group = group
        s.face([ring[k] for k in corners], colour)


def eyes(body):
    """On the flat facet under each brow: a dark rim, a gold iris and a slit pupil on the eye bone."""
    s = body.s
    (y0, a), (y1, b) = SKULL[EYE_AT], SKULL[EYE_AT + 1]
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
            outline = [centre + u * du + v * dv + n * lift for du, dv in points]
            if (outline[1] - outline[0]).cross(outline[2] - outline[0]).dot(n) < 0:
                outline = outline[::-1]
            s.plate(outline, -n * (lift + .010), colour, bone)

        # u points back: the rim is drawn out to a point behind and dips to the front, a hooded, level stare
        lay([(-.039, -.008), (-.018, .022), (.018, .024), (.046, .010), (.016, -.022), (-.018, -.022)], .0015, LINER, fp.HEAD)
        lay([(-.028, -.004), (-.012, .017), (.015, .018), (.029, .006), (.012, -.016), (-.014, -.016)], .0032, IRIS, fp.HEAD)
        side = "L" if sgn > 0 else "R"
        body.eyes[side] = (centre.copy(), n * .7)
        lay([(-.0060, 0), (0, .0170), (.0060, 0), (0, -.0158)], .0052, DARK, f"Eye_{side}")


def teeth(body):
    """Small sharp teeth of both jaws along the lip line, none a tusk."""
    lip = [(y, half[4], half[5]) for y, half in SKULL[:EYE_AT + 1]]

    def at(y):
        for (y0, a0, b0), (y1, a1, b1) in zip(lip, lip[1:]):
            if y <= y1:
                t = max(0.0, (y - y0) / (y1 - y0))
                return (a0[0] + (a1[0] - a0[0]) * t, a0[1] + (a1[1] - a0[1]) * t), (b0[0] + (b1[0] - b0[0]) * t, b0[1] + (b1[1] - b0[1]) * t)
        return lip[-1][1], lip[-1][2]

    front, span = lip[0][0], lip[-1][0] - lip[0][0]
    for f, long, up in ((.10, .022, False), (.23, .013, True), (.37, .027, False), (.52, .014, True), (.66, .019, False)):
        y = front + span * f
        (ux, uz), (lx, lz) = at(y)
        x, z, way = (lx, lz, 1) if up else (ux, uz, -1)
        for sgn in (1, -1):
            pts = [low(sgn * (x + .0005), y - .010, z), low(sgn * (x + .0005), y + .010, z), low(sgn * (x - .012), y, z - way * .002),
                   low(sgn * (x + .004), y + .003, z + way * long)]
            body.s.solid(pts, [(0, 1, 2), (1, 3, 2), (3, 0, 2), (0, 3, 1)], TIP, fp.HEAD)


def face_marks(body, first):
    """Nostrils at the snout's end and the round ear drum behind the jaw: colour cut into the skin."""
    s = body.s
    for sgn in (1, -1):
        s.inlay(first, [(sgn * x, z + DROP) for x, z in ((.012, 1.744), (.026, 1.756), (.036, 1.750), (.022, 1.740))], DARK,
                where=lambda c, sgn=sgn: c.y < -.235 and c.x * sgn > 0)
    r, yc, zc = .018, .058, 1.734 + DROP
    s.inlay(first, [(yc + r * math.cos(k * math.pi / 3), zc + r * math.sin(k * math.pi / 3)) for k in range(6)], "dark_brown", axes=(1, 2),
            where=lambda c: abs(c.x) > .07)


def horns(body):
    for sgn in (1, -1):
        spike(body, (sgn * .100, -.012, 1.828), (sgn * .158, .122, 1.884), .024, fp.HEAD)         # over the eye
        spike(body, (sgn * .060, .060, 1.816), (sgn * .096, .250, 1.922), .033, fp.HEAD)          # the long pair
        spike(body, (sgn * .108, .052, 1.704), (sgn * .172, .140, 1.688), .021, fp.HEAD)          # at the jaw's angle


NECK_WEIGHTS = [(1.45, "spine_03"), (1.52, "neck_01"), (1.60, fp.HEAD)]


def neck(body):
    """A thick neck that swells into the shoulders, its throat pale."""
    rows = [(.052, 1.400, .182, .134), (.052, 1.475, .146, .136), (.044, 1.540, .116, .128), (.034, 1.605, .102, .114),
            (.032, 1.665, .092, .094), (.042, 1.725, .062, .058)]
    rings = [ellipse((0, y, z), rx, ry, 10, X, Y) for y, z, rx, ry in rows]

    def colour(_band, side):
        a = 2 * math.pi * (side + 1) / 10
        return BELLY if math.sin(a) < -.5 else BACK if math.sin(a) > .5 else FLANK

    body.s.loft(rings, colour, lambda p, _i: blend(p.z, NECK_WEIGHTS))


# torso: z, half width, front y, back y
TORSO = [(0.93, .166, -.104, .132), (1.05, .132, -.102, .108), (1.17, .160, -.136, .122), (1.30, .230, -.166, .166),
         (1.42, .264, -.150, .190), (1.51, .192, -.100, .172), (1.56, .080, -.042, .104)]
LEGS = [(.82, -.012, .098, .122), (.64, -.034, .067, .080), (.52, -.034, .055, .064), (.38, .046, .058, .074), (.22, .092, .040, .046),
        (.07, .030, .040, .044)]


def trunk(body):
    s = body.s
    rows = []
    for under, over in zip(TORSO[:-1], TORSO[1:]):
        split = over[0] <= 1.43                                  # up to the chest a broad belly plate and the narrow seam over it
        for number, f in enumerate((0.0, .80) if split else (0.0,)):
            rows.append((*(a + (b - a) * f for a, b in zip(under, over)), SEAM if number else BELLY))
    rows.append((*TORSO[-1], FLANK))
    first = len(s.faces)
    body.bare_body(rows, LEGS, FLANK)
    down = rows[::-1]
    for band in range(len(rows) - 1):                            # from the neck down, twelve faces a band
        for k in range(12):
            s.colours[first + band * 12 + k] = down[band + 1][4] if k in fp.FRONT_SIDES else BACK if k in (4, 5, 6, 7) else FLANK
    # dark saddles down the back, chevrons that point to the tail
    for z, w in ((1.06, .085), (1.22, .125), (1.38, .160)):
        for sgn in (1, -1):
            s.inlay(first, [(0, z - .028), (sgn * w, z + .034), (sgn * w, z + .076), (0, z + .036)], BAND, where=lambda c: c.y > .060)


def scale_blade(body, y, z, size, weights):
    """A backswept scale of the spine, its root sunk in the skin."""
    pts = [(.008, y - .032, z + size * .60), (.008, y - .032, z - size * .60), (.008, y + size * .80, z - size * .40)]
    body.s.plate(pts, (-.016, 0, 0), HORN, weights)


def ridge(body):
    for y, z, size in ((.158, 1.585, .048), (.182, 1.450, .064), (.172, 1.300, .054), (.128, 1.160, .040)):
        weights = blend(z, NECK_WEIGHTS) if z > 1.45 else blend(z, fp.TORSO_STOPS)
        scale_blade(body, y, z, size, weights)


# y, z, radius across, radius up
TAIL = [(.040, 1.010, .100, .095), (.170, .915, .100, .096), (.295, .800, .084, .084), (.420, .675, .068, .068), (.545, .562, .052, .052),
        (.670, .480, .039, .038), (.795, .440, .027, .026), (.905, .448, .017, .016), (1.000, .500, .006, .006)]


def tail(body):
    rings, ups = [], []
    for k, (y, z, rx, rz) in enumerate(TAIL):
        a, b = TAIL[max(k - 1, 0)], TAIL[min(k + 1, len(TAIL) - 1)]
        along = Vector((0, b[0] - a[0], b[1] - a[1])).normalized()
        up = along.cross(Vector((-1, 0, 0))).normalized()
        ups.append(up if up.z > 0 else -up)
        rings.append(ellipse((0, y, z), rx, rz, 8, X, ups[-1]))

    def colour(band, side):
        height = math.sin(2 * math.pi * (side + 1) / 8)
        if height < -.6:
            return BELLY
        if band % 2:
            return BAND                                          # rings of the tail
        return BACK if height > .6 else FLANK

    body.s.loft(rings, colour, "pelvis")
    for k in range(1, 5):
        y, z, _rx, rz = TAIL[k]
        top = Vector((0, y, z)) + ups[k] * rz * .80
        scale_blade(body, top.y, top.z + .006, rz * .50, "pelvis")


ARM = [(.15, .104, .104), (.215, .124, .120), (.31, .088, .092), (.452, .058, .058), (.51, .076, .078), (.60, .069, .067), (.69, .048, .042),
       (.745, .040, .032)]


def arm(body, side, sgn):
    s = body.s
    first = len(s.faces)
    body.arm(side, sgn, ARM, [FLANK] * (len(ARM) - 1))
    for band in range(len(ARM) - 1):
        for k in range(8):
            height = math.sin(2 * math.pi * (k + 1) / 8)
            colour = BACK if height > .5 else BELLY if height < -.8 else FLANK
            if band in (3, 5) and height > -.1:
                colour = BAND                                     # two bars over the forearm
            s.colours[first + band * 8 + k] = colour


def hand(body, side, sgn):
    """A broad palm and the skeleton's four fingers and thumb, each ending in a hooked claw."""
    s = body.s
    rows = [(.722, .065, .034, .029), (.778, .064, .048, .025), (.832, .068, .056, .019), (.868, .071, .055, .012)]
    rings = [ellipse((sgn * x, y, 1.440), w, t, 6, Y, Z, power=.7, turn=0) for x, y, w, t in rows]
    s.loft(rings, FLANK, f"hand_{side}")
    for digit in kit_hands.DIGITS:
        kit_hands.digit_mesh(body, digit, sgn, FLANK, (1.14, .0005))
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
        s.solid([*base, end + along * .028 - up * .014], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)], CLAW, bones[2])
    kit_hands.web(s, side, sgn, FLANK, (.752, .055, 1.438), (.032, .025))


def reptilian(body):
    """The whole figure, in the humanoid rig's units (fresh_people.assemble scales it to its height)."""
    neck(body)
    first = skull(body)
    teeth(body)
    eyes(body)
    face_marks(body, first)
    horns(body)
    trunk(body)
    ridge(body)
    tail(body)
    for side, sgn in fp.SIDES:
        arm(body, side, sgn)
        hand(body, side, sgn)
        fp.claw_foot(body, side, sgn, FLANK, CLAW)


CLIPS = ("Idle", "Walk", "WalkFast", "Jog", "PlayerWalk", "Run", "Sprint", "Sit", "Look", "Crouch", "CrouchWalk", "CrouchCarry", "Carry", "CarryWalk",
         "CarryOne")


def build(out):
    """Build, rig, animate and export to the folder out; returns the triangle count."""
    fp.CAST["reptilian"] = (PID, HEIGHT, reptilian, HEAD_SIZE)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    common.configure(reset=True, out=str(ROOT / "out"), glb=str(out), formats="glb", only={PID})
    coll = common.fresh_collection(PID)
    mesh, rig, scale = fp.assemble("reptilian", coll)
    for clip in CLIPS:
        fp.key_clip(rig, clip, *gp_clips.CLIPS[clip])
    common.export_glb(coll, PID, meta=False)
    mesh.data.calc_loop_triangles()
    tris = len(mesh.data.loop_triangles)
    print(f"BUILT {PID} tris={tris} scale={scale:.3f}")
    return tris


if __name__ == "__main__":
    build(ROOT / "out" / "reptilian")
