"""The Nordic alien with a body of its own (docs/assets/briefs/nordic.md): small long head, long neck, broad shoulders over a narrow waist, very long
pale hair and a close seamless suit that is the body's own surface, so nothing can clip through it. Same skeleton, eye bones, hand slots and clips as
the people.

tools/build_site_assets.py and gp_people.py build it through assemble(). Run headless on its own with `python art/scripts/nordic_body.py`, which writes
GP_Nordic_01.glb to out/fresh.
"""

import math
import sys
from dataclasses import dataclass
from pathlib import Path

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import closest_point_on_tri
from mathutils.interpolate import poly_3d_calc

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import fresh_people
import gp_clips
import humanoid_rig
import kit_people
import lie_body
import quadruped_rig
from fresh_mesh import blend, ellipse
from fresh_people import HEAD, TORSO_STOPS, X, Y
from kit_body import HIP_GIRTH, HIP_TOP, Figure, interpolate
from kit_hands import hand
from kit_wardrobe_footwear import low_boot
import people_lids

PID, HEIGHT = "GP_Nordic_01", 2.108
CLIPS = ("Idle", "Walk", "WalkFast", "Jog", "PlayerWalk", "Run", "Sprint", "Sit", "Look", "Crouch", "CrouchWalk", "CrouchCarry", "Carry", "CarryWalk",
         "CarryOne", "SitDown", "StandUp")
CHIN = 1.578                     # a long neck: the chin stands higher than a human's
SKIN, HAIR, LIPS = "skin_pale", "lamp_shade", "skin_tan"

# torso: z, half width, front y, back y. Broad at the shoulders, narrow at the waist
TORSO_ROWS = [(.86, .100, -.060, .080), (.94, .136, -.090, .110), (1.07, .108, -.078, .076), (1.20, .136, -.108, .086), (1.33, .180, -.134, .118),
              (1.43, .198, -.096, .124), (1.505, .092, -.052, .078), (1.53, .056, -.042, .060)]
# leg: z, centre y, radius x, radius y. Long in the line: no heavy knee, the calf high
LEG_ROWS = [(.98, .006, .066, .082), (.88, .004, .080, .090), (.74, .004, .066, .072), (.57, .002, .046, .050), (.53, .000, .045, .051),
            (.49, .006, .044, .048), (.39, .020, .055, .061), (.27, .030, .040, .045), (.16, .034, .032, .036), (.10, .036, .034, .038)]
ARM_ROWS = [(.13, .050), (.195, .062), (.29, .047), (.42, .036), (.47, .037), (.54, .043), (.64, .031), (.74, .025)]

# the head: (z above the chin, [seven (x, y, dz)] from the front centre to the back centre). A narrow pointed chin under high wide cheekbones, a
# smooth high forehead; 0.25 m from chin to crown, so the figure stands some seven and a half heads tall
SKULL = [
    (0.000, [(0, -.078, 0), (.013, -.075, .001), (.025, -.060, .010), (.042, -.022, .022), (.044, .016, .036), (.028, .040, .044), (0, .048, .044)]),
    (0.030, [(0, -.084, 0), (.021, -.080, 0), (.039, -.061, 0), (.052, -.018, 0), (.055, .030, 0), (.036, .054, 0), (0, .062, 0)]),
    (0.064, [(0, -.088, 0), (.028, -.083, 0), (.053, -.063, 0), (.065, -.016, 0), (.066, .040, 0), (.043, .072, 0), (0, .082, 0)]),
    (0.100, [(0, -.087, 0), (.034, -.085, 0), (.074, -.068, 0), (.084, -.012, 0), (.078, .050, 0), (.049, .088, 0), (0, .098, 0)]),
    (0.130, [(0, -.086, 0), (.036, -.083, 0), (.069, -.068, 0), (.080, -.014, 0), (.081, .054, 0), (.051, .093, 0), (0, .103, 0)]),
    (0.156, [(0, -.092, 0), (.038, -.090, 0), (.070, -.071, 0), (.080, -.016, 0), (.082, .054, 0), (.052, .095, 0), (0, .105, 0)]),
    (0.200, [(0, -.084, 0), (.037, -.082, 0), (.065, -.066, 0), (.077, -.016, 0), (.079, .052, 0), (.050, .090, 0), (0, .100, 0)]),
    (0.234, [(0, -.056, 0), (.026, -.054, 0), (.047, -.042, 0), (.058, -.008, 0), (.058, .036, 0), (.036, .062, 0), (0, .070, 0)]),
]
EYE_Z, EYE_X, EYE_W, EYE_H = .122, .035, .0180, .0112
TOP, CROWN = .232, .262

# the suit: a white one-piece with deep blue sides
SUIT, PANEL, TRIM, SOLE = "porcelain", "truck_blue", "siding_blue", "metal_dark"


@dataclass(frozen=True)
class Look:
    """What makes one Nordic's face another's: swatches, then factors of the head table, or metres where said. The defaults are GP_Nordic_01's."""
    skin: str = SKIN
    lips: str = LIPS
    brow: str = "hair_blond"
    iris: str = "wing_blue"
    iris_light: str = "water_blue"
    width: float = 1.0                  # the whole head
    jaw: float = 1.0                    # the jaw and chin
    chin_drop: float = 0.0              # m the chin reaches lower
    cheek: float = 0.0                  # m the cheekbones stand out
    nose: float = 0.0                   # m the nose's tip stands further out
    tilt: float = .15                   # rise of the eye's outer corner per metre outwards
    lid: float = 0.0                    # m the upper lid hangs lower
    eye: float = 1.0                    # the eye's width
    brow_thick: float = 1.0
    brow_arch: float = 1.0
    brow_low: float = 0.0               # m the brows sit lower
    lip: float = 1.0                    # fullness
    ears: bool = False                  # for hair that leaves them bare


@dataclass(frozen=True)
class Build:
    """A body's measurements on the skeleton, before it is scaled to its height; rows as TORSO_ROWS, ARM_ROWS and LEG_ROWS."""
    torso: tuple = tuple(TORSO_ROWS)
    arm: tuple = tuple(ARM_ROWS)
    leg: tuple = tuple(LEG_ROWS)
    neck: float = .043
    leg_x: float = .090
    hand: float = .88                   # the hands' thickness against a person's
    foot: float = 1.0


class Nordic(Figure):
    """The kit's figure with measurements of its own and no pieces."""

    def __init__(self, build=Build()):
        super().__init__("man", 1.0, [])
        self.build = build
        self.skirted, self.foot, self.out = False, build.foot, .006          # out: how far what is worn stands off the back, for long hair
        self.factor = {**self.factor, "forearm": build.hand, "foot": 1.0}    # slim hands
        self.trails, self.hems = set(), set()                                  # vertices of cloth that trails behind, and of long skirts

    def chin(self):
        return CHIN

    def torso_skin(self, z, ease=0.0):
        """ease: metres off the skin, or fn(z) of them: a shell of armour is the surface itself standing further out."""
        return super().torso_skin(z, ease(z) if callable(ease) else ease)

    def torso_at(self, z):
        w, front, back = interpolate(z, self.build.torso)
        if z < HIP_TOP:
            hips = self.leg_x() + self.leg_at(HIP_GIRTH)[1]
            w = max(w, interpolate(z, [(.86, hips * .96), (.92, hips), (HIP_TOP, 0.0)])[0])
        return w, front, back

    def neck_radius(self):
        return self.build.neck

    def arm_radius(self, x):
        return interpolate(x, self.build.arm)[0]

    def leg_at(self, z):
        return interpolate(z, [(row[0], *row[1:]) for row in reversed(self.build.leg)])

    def leg_x(self):
        return self.build.leg_x


# ------------------------------------------------------------------------------------------------ the suit
def paint(f, first, chosen, colour):
    """Recolour the faces made since `first` whose middle `chosen` accepts: colour blocks in the surface itself."""
    for i in range(first, len(f.s.faces)):
        middle = sum((f.s.verts[v] for v in f.s.faces[i]), Vector()) / len(f.s.faces[i])
        if chosen(middle):
            f.s.colours[i] = colour


def suit(f, colours=(SUIT, PANEL, TRIM, SOLE), skin=SKIN):
    """Neck to ankle as one skin: the torso and arms, the waist forking into both legs, a stand collar, and soft boots flush over the ankles.
    colours: the cloth, the side panels, the trim and the soles."""
    cloth, panel, trim, sole = colours
    first = len(f.s.faces)
    body = f.upper([1.07, 1.112, 1.20, 1.33, 1.43, 1.505, 1.53], 0.0, lambda z: trim if z < 1.112 else cloth)
    sleeves(f, body, cloth, panel)
    legs = len(f.s.faces)
    f.breeches([(1.07, 0.0), (.97, 0.0)], [(z, 0.0) for z in (.80, .66, .57, .53, .485, .39, .27, .19)], lambda _z: cloth)
    paint(f, legs, lambda c: c.z < .95 and abs(c.x) > f.leg_x() + f.leg_at(c.z)[1] * .70 and abs(c.y - f.leg_at(c.z)[0]) < .058, panel)
    # the sides, from under the arm in to the waist: the athletic line, seen from the front and behind
    for sgn in (1, -1):
        side = [(sgn * .196, 1.430), (sgn * .150, 1.385), (sgn * .070, 1.085), (sgn * .075, 1.070), (sgn * .230, 1.070), (sgn * .230, 1.400)]
        f.s.inlay(first, side, panel, lambda m: abs(m.x) < .215 and 1.112 < m.z < 1.45)
    # one line down from the throat: the only ornament
    f.s.inlay(first, [(-.050, 1.53), (-.007, 1.27), (.007, 1.27), (.050, 1.53)], trim, lambda m: m.y < 0 and m.z > 1.2 and abs(m.x) < .12)
    collar = [f.torso_skin(1.515, .008), f.torso_skin(1.545, .002), f.torso_skin(1.560, .002)]
    for ring, k in zip(collar[1:], (1.0, .98)):
        for p in ring:
            p.x, p.y = p.x * .96 * k, p.y * .96 * k + .002
    f.s.loft(collar, trim, "spine_03", caps=(False, False))
    for side, sgn in (("l", 1), ("r", -1)):
        boot(f, side, sgn, cloth, sole)
        hand(f, side, sgn, skin)


def sleeves(f, body, cloth, cuff):
    """Both arms out of the armholes, to a cuff at the wrist whose edge turns in."""
    for side, sgn in (("l", 1), ("r", -1)):
        last = f.armhole(body, sgn)
        f.s.part()
        for x, ease, colour in ((.215, 0, cloth), (.255, 0, cloth), (.29, 0, cloth), (.42, 0, cloth), (.47, 0, cloth), (.54, 0, cloth),
                                (.69, 0, cloth), (.728, .006, cuff), (.708, -.005, cuff)):
            ids = f._arm_verts(body, side, sgn, x, ease)
            f.band(last, ids, sgn, colour)
            last = ids


def boot(f, side, sgn, colour, sole):
    """The suit carried on over the foot: a shaft 4 mm over the shin, so that no rim shows, and a slim sole."""
    low_boot(f, side, sgn, (sgn * (f.leg_x() + .004), .80), (colour, sole))
    ankle = ellipse((sgn * f.leg_x(), .040, .072), .043, .050, 8, X, Y)
    shin = [ankle, f.leg_skin(sgn, .135, .007), f.leg_skin(sgn, .215, .0035)]
    f.s.loft(shin, colour, f.leg_weights(side), caps=(False, False))


def neck(f, skin=SKIN):
    """A long smooth neck from inside the collar up into the skull."""
    stops = [(1.49, "spine_03"), (1.54, "neck_01"), (1.63, HEAD)]
    k = f.neck_radius() / .043
    rows = [(1.47, .006, .052 * k), (1.53, .006, .044 * k), (1.575, .006, .040 * k), (1.615, .012, .042 * k), (1.66, .014, .040 * k)]
    rings = [ellipse((0, y, z), r, r * 1.04, 8, X, Y) for z, y, r in rows]
    f.s.loft(rings, skin, lambda p, _i: blend(p.z, stops), caps=(False, False))


# ------------------------------------------------------------------------------------------------ the face
LINE_END, LID_WIDE, LID_HIGH = .96, .99, 1.12       # the upper line's outer end; the half width and half height of the lid that shuts over the eye
def eye(f, hit, sgn, chin, look):
    """A large clear eye, its outer corner a little raised: white, a wide blue iris with a bright centre, a small pupil and a glint, under lids."""
    x, z, w, h = sgn * EYE_X, chin + EYE_Z, EYE_W * look.eye, EYE_H
    turns = f.turns(hit, x, z, w, travel=.72)
    slope = (hit(x + w, z, hit(x, z)) - hit(x - w, z, hit(x, z))) / (2 * w)
    front = min(hit(x + u, z + v, hit(x, z)) - slope * u for u in (-w, -w * .5, 0.0, w * .5, w) for v in (-h, 0.0, h))
    tilt = look.tilt

    def points(outline, lift):
        return [Vector((x + u, front + slope * u - lift, z + v + tilt * sgn * u)) for u, v in outline]

    def lay(outline, lift, colour):
        f.s.plate(points(outline, lift), (0, lift + .010, 0), colour, HEAD)

    def disc(r, lift, colour, at=(0.0, 0.0), step=45):
        """A flat face on the white, seen only from the front."""
        ring = [(at[0] + r * math.cos(math.radians(a)), at[1] + r * math.sin(math.radians(a))) for a in range(22, 360, step)]
        start = len(f.s.faces)
        f.s.face([f.s.vert(p, turns) for p in points(ring, lift)], colour)
        f.s.aim(start, (0, -1, 0))

    def mirrored_u(outline):
        return [(sgn * u, v) for u, v in outline]

    lay(mirrored_u(((-w, 0), (-w * .62, h), (w * .55, h * 1.02), (w, .001), (w * .55, -h * .86), (-w * .62, -h * .86))), .0003, "label_white")
    # a dark rim round a bright blue, so that the eye's colour carries across a room; none of these is a swatch a paint changes
    disc(.0103, .0005, "navy")
    disc(.0087, .0007, look.iris, (0.0, -.0004))
    disc(.0050, .0009, look.iris_light, (0.0, -.0018))
    disc(.0030, .0011, "navy")
    disc(.0021, .0013, "paint_white", (.0036, .0030), step=90)
    lid = mirrored_u(((-w * 1.12, .0004), (-w * .62, h - .0022 - look.lid), (w * .55, h - .0020 - look.lid), (w * 1.16, .0014), (w * .60, h + .0058),
                      (-w * .66, h + .0054)))
    low = mirrored_u(((-w * 1.12, -.0004), (-w * .62, .0016 - h * .86), (w * .55, .0016 - h * .86), (w * 1.14, .0006), (w * .60, -h * .86 - .0054),
                      (-w * .66, -h * .86 - .0054)))
    for outline, lift in ((lid, .0015), (low, .0013)):
        people_lids.rim(f, [(x + u, z + v + tilt * sgn * u) for u, v in outline], lambda at: front + slope * (at - x), lift, hit, look.skin, HEAD)
    line = [*lid[:3], (lid[3][0] * LINE_END, lid[3][1])]          # its outer end short of where the face turns away: seen under a shut lid else
    lay([(u, v - .0015) for u, v in line] + [(u, v + .0016) for u, v in line[::-1]], .0018, "dark_brown")
    return Vector((x, front, z)), Vector((slope, -1.0, 0.0)), Vector((1.0, slope, tilt * sgn)), w * LID_WIDE, h * LID_HIGH, hit


def shaped(look):
    """The head table as this Nordic's: wider or narrower, its jaw, chin and cheekbones its own."""
    out = []
    for z, half in SKULL:
        low = max(0.0, min(1.0, (.10 - z) / .07))
        high = max(0.0, 1.0 - abs(z - .10) / .05)
        row = []
        for k, (x, y, dz) in enumerate(half):
            cheek = look.cheek * high if k in (2, 3) else 0.0
            drop = look.chin_drop * max(0.0, 1.0 - (z + dz) / .05) if k < 3 else 0.0
            row.append((x * look.width * (1 + (look.jaw - 1) * low) + cheek, y - cheek * .5, dz - drop))
        out.append((z, row))
    return out


def ears(f, head, skin):
    """A small neat ear each side, close to the head."""
    chin, y0 = head["chin"], head["y"]
    for sgn in (1, -1):
        rim = [(.008, .076), (-.009, .072), (-.026, .096), (-.031, .120), (-.016, .133), (.006, .123)]
        root = [Vector((sgn * .068, y0 - f_, chin + z)) for f_, z in rim]
        out = [Vector((sgn * (.080 + (.008 if k in (2, 3, 4) else 0)), y0 - f_, chin + z)) for k, (f_, z) in enumerate(rim)]
        points = [*root, *out, Vector((sgn * .076, y0 + .009, chin + .103))]
        n = len(rim)
        faces = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)] + [(n + k, n + (k + 1) % n, 2 * n) for k in range(n)]
        if sgn < 0:
            faces = [face_[::-1] for face_ in faces]
        f.s.solid(points, faces, skin, HEAD)


def face(f, look=Look()):
    """The head and its face; returns the head's dict (chin, size, y) for the hair."""
    chin = f.chin()
    head = {"chin": chin, "size": (1.0, 1.0, 1.0), "y": -.004}
    first = f.head(shaped(look), head, look.skin)
    f.s.split_mirrored(first, keep_look=True)         # the same facets under both eyes, so that the skin round them lies on the face on both sides
    head["first"], head["skull"] = first, len(f.s.faces)
    hit = f.s.surface(first)
    eyes = []
    for sgn in (1, -1):
        eyes.append(eye(f, hit, sgn, chin, look))
        brow = chin + EYE_Z - look.brow_low
        t, arch = look.brow_thick, look.brow_arch
        f.bar(hit, sgn * .014, brow + .0200, sgn * .038, brow + .0200 + .0050 * arch, .0022 * t, look.brow, proud=.003)
        f.bar(hit, sgn * .038, brow + .0200 + .0050 * arch, sgn * .060, brow + .0200 + .0032 * arch, .0017 * t, look.brow, proud=.003)
    # a straight fine nose from between the brows
    top, tip, under = chin + .128, chin + .074, chin + .064
    base = hit(0, tip)
    points = [(0, hit(0, top) - .001, top), (.0055, base - .015 - look.nose, tip), (.0125, hit(.0125, under) + .002, under + .003),
              (-.0055, base - .015 - look.nose, tip), (-.0125, hit(-.0125, under) + .002, under + .003), (0, base - .006, under - .002)]
    f.s.solid(points, [(0, 3, 1), (0, 1, 2), (0, 4, 3), (1, 3, 5), (1, 5, 2), (3, 4, 5), (0, 2, 5), (0, 5, 4)], look.skin, HEAD)
    people_lids.add(f, *eyes, (look.skin, "shadow"))       # the lash line dark enough for the deepest skin
    # calm full lips, the corners very slightly up
    for sgn in (1, -1):
        f.bar(hit, 0, chin + .0435, sgn * .011, chin + .0456, .0028 * look.lip, look.lips, proud=.0030)
        f.bar(hit, sgn * .011, chin + .0456, sgn * .025, chin + .0446, .0018 * look.lip, look.lips, proud=.0028)
        f.bar(hit, 0, chin + .0368, sgn * .014, chin + .0392, .0032 * look.lip, look.lips, proud=.0026)
    if look.ears:
        ears(f, head, look.skin)
    return head


# ------------------------------------------------------------------------------------------------ the hair
def skull_finder(f, head):
    """fn(degrees round from the forehead, height above the chin) -> (the skull's point there, the way out from it)."""
    chin, axis = head["chin"], head["y"] + .006
    tree = BVHTree.FromPolygons(f.s.verts, f.s.faces[head["first"]:head["skull"]])

    def at(degrees, z):
        way = Vector((math.sin(math.radians(degrees)), -math.cos(math.radians(degrees)), 0.0))
        middle = Vector((0.0, axis, chin + min(z, .233)))
        point = tree.ray_cast(middle + way, -way)[0]
        point = point if point is not None else middle + way * .03
        return Vector((point.x, point.y, chin + z)), way

    return at


ROUND = (-160, -120, -96, -74, -52, -30, -10, 0, 10, 30, 52, 74, 96, 120, 160, 180)
# the hairline: (degrees round from the middle of the forehead, height above the chin): a high forehead under a centre parting
HAIRLINE = [(0, .214), (10, .207), (30, .190), (52, .172), (74, .148), (96, .078), (120, .040), (180, .034)]


def cap(f, head, colour=HAIR):
    """The hair on the skull, from the hairline up over a round crown; the skin under it is dropped."""
    surface, chin = skull_finder(f, head), head["chin"]
    columns, edges = [], []
    f.s.part()
    for a in ROUND:
        low = interpolate(abs(a), HAIRLINE)[0]
        ids = []
        for share in (0.0, .5, 1.0):
            z = low + (TOP - low) * share
            point, way = surface(a, z)
            t = (.015 if z > .2 else .018) * (.45 if a == 0 else 1.0)
            ids.append(f.s.vert(point + way * t + Vector((0, 0, max(0.0, (z - .17) / .07) * t * .7)), HEAD))
        point, way = surface(a, TOP)
        middle = Vector((0.0, head["y"] + .012, point.z))
        ids.append(f.s.vert(middle + (point - middle) * .62 + Vector((0, 0, .025 if a else .019)), HEAD))        # rounding over to the crown
        columns.append(ids)
        point, way = surface(a, low)
        edges.append(f.s.vert(point - way * .003, HEAD))
    apex = f.s.vert((0.0, head["y"] + .012, chin + CROWN + .004), HEAD)
    n = len(columns)
    for k in range(n):
        j = (k + 1) % n
        for i in range(3):
            f.s.face((columns[k][i], columns[j][i], columns[j][i + 1], columns[k][i + 1]), colour)
        f.s.face((edges[k], edges[j], columns[j][0], columns[k][0]), colour)
        f.s.face((columns[k][-1], columns[j][-1], apex), colour)

    def covered(v):
        angle = math.degrees(math.atan2(v.x, head["y"] + .006 - v.y))
        return v.z - chin > interpolate(abs(angle), HAIRLINE)[0] + .004

    f.hidden.update(i for i in range(head["first"], head["skull"]) if all(covered(f.s.verts[v]) for v in f.s.faces[i]))


# Hair that hangs past the head passes from it to the chest over a hand and a half of its length, through the neck, so that it bends and never tears.
# The head is up to 51 degrees back from the chest in a crouch: the sheet down the back takes that over several rings, and the locks, which lie on the
# collar bones, take the chest's side of it higher up, so that a head turned and nodded does not carry them into the shoulders
MANE_STOPS = [(1.46, "spine_03"), (1.565, "neck_01"), (1.73, HEAD)]
LOCK_STOPS = [(1.46, "spine_03"), (1.56, "neck_01"), (1.70, HEAD)]
RING_GAP = .058                  # the furthest apart two rings of the sheet may be where it bends
LIE, LIE_EDGE, EDGE = .0055, .003, .007          # m as built: how far off the back the sheet lies, its rolled edge does, and how thick that edge is


def hanging(stops):
    """Gradually from the head, above, to the chest; below the collar bones it moves as what is under it does, so it neither sweeps through nor stands off."""
    return lambda p, _i=0: blend(p.z, stops if p.z > stops[0][0] else TORSO_STOPS)


hair_weights, lock_weights = hanging(MANE_STOPS), hanging(LOCK_STOPS)


class Back:
    """The back of the suit, for hair that lies on it: where its surface is behind a place, and how that place of it moves."""
    def __init__(self, f, first):
        self.s = f.s
        self.tris = [(face[0], face[k], face[k + 1]) for face in f.s.faces[first:] for k in range(1, len(face) - 1)]
        self.tree = BVHTree.FromPolygons(f.s.verts, self.tris)

    def hit(self, x, z):
        """(y, the triangle) where a ray from behind first meets the clothes; beside them, as far out as they go."""
        found = None
        while found is None:
            found, _normal, number, _far = self.tree.ray_cast(Vector((x, .6, z)), Vector((0, -1, 0)))
            x *= .9
        return found.y, self.tris[number]

    def y(self, x, z):
        return self.hit(x, z)[0]

    def under(self, p):
        """(the point of the clothes under the place, the triangle it is on)."""
        y, tri = self.hit(p.x, p.z)
        return Vector((p.x, y, p.z)), tri

    def weights(self, p, _i=0):
        """Those of the suit under the place, mixed from its corners: hair weighted so keeps its distance from it however the body bends."""
        point, tri = self.under(p)
        corners = [self.s.verts[i] for i in tri]
        shares = poly_3d_calc(corners, closest_point_on_tri(point, *corners))
        out = {}
        for i, share in zip(tri, shares):
            for bone, part in self.s.weights[i].items():
                out[bone] = out.get(bone, 0.0) + share * part
        return {bone: part for bone, part in out.items() if part > 1e-4}


class Front(Back):
    """The clothes about the shoulders and the chest, for the strands that come down on them: what is under a place is what is nearest to it."""

    def weights(self, p, _i=0):
        """Those of the clothes under the place, the arm's share given to the chest: a strand on the shoulder does not swing with the arm."""
        out = super().weights(p)
        arm = sum(out.pop(bone) for bone in [b for b in out if b.startswith("upperarm")])
        if arm:
            out["spine_03"] = out.get("spine_03", 0.0) + arm
        return out

    def nearest(self, p):
        """(the nearest point of the clothes, which way is out of them there, the triangle)."""
        point, normal, number, _far = self.tree.find_nearest(p)
        away = p - point
        out = away.normalized() if away.length > 1e-6 and away.dot(normal) > 0 else normal
        return point, out, self.tris[number]

    def bed(self, p, along, half):
        """(where a flat strip 2 * half wide lies, going along at the place nearest to p; the direction from it into the body): it touches the clothes
        with both edges, and over them where they bulge between."""
        on, out, _tri = self.nearest(p)
        across = along.cross(out).normalized()
        left, right = (self.nearest(on + out * .03 + across * side)[0] for side in (half, -half))
        flat_out = (right - left).cross(along).normalized() if (right - left).length > 1e-6 else out
        flat_out = flat_out if flat_out.dot(out) > 0 else -flat_out
        middle = (left + right) / 2
        return middle + flat_out * max(0.0, (on - middle).dot(flat_out)), -flat_out

    def facing(self, x, z):
        """How far forward (y) the clothes reach there, seen from the front, or None where nothing is."""
        found = self.tree.ray_cast(Vector((x, -.6, z)), Vector((0, 1, 0)))[0]
        return None if found is None else found.y

    def under(self, p):
        point, _out, tri = self.nearest(p)
        return point, tri


REST_TOP, REST_ALL = 1.540, 1.505      # m as built: from here down a strand comes onto the clothes, and from here down it lies on them
REST_TURN = .08                        # ... it starts turning flat this far over REST_TOP, so that no ring turns much against the next
REST_BEND = .07                        # ... and starts bending forward over the collar this far over it
REST_GAP = .0030                       # ... this far off them
REST_SLACK = .003                     # ... and as much more where one smooth bend needs it
REST_REACH = .020                      # ... a corner of its underside let back onto them from no further than this
HANDOVER = .035                        # m under REST_TOP over which a lying strand passes from the head to the clothes
REST_STEP = .022                       # ... in stretches no longer than this, so that it follows the shoulder and the chest
# the section of a strand lying on the clothes, point for point as round it is beside the face: (towards the body, across), of its half thickness and
# half width. Flat against the clothes, its sides close over them, so that no edge of it stands off.
LYING = ((1.0, .6), (.6, 1.0), (-1.0, 0.0), (.6, -1.0), (1.0, -.6))
UNDER = (0, 1, 3, 4)                   # ... of which these are towards the body


def eased(share):
    """0 to 1, gently at both ends."""
    share = min(1.0, max(0.0, share))
    return share * share * (3.0 - 2.0 * share)


def finer(path):
    """The path with no stretch near the clothes longer than REST_STEP."""
    fine = [path[0]]
    for above, below in zip(path, path[1:]):
        near = below[2] < REST_TOP + REST_TURN
        parts = max(1, math.ceil(math.dist(above[:3], below[:3]) / REST_STEP - 1e-6)) if near else 1
        fine += [tuple(a + (b - a) * k / parts for a, b in zip(above, below)) for k in range(1, parts + 1)]
    return fine


def _evened(room):
    """The room of each ring's corners, evened out along the strand and never past what there is room for."""
    drops = room
    for _ in range(2):
        drops = [[min(own, sum(values) / len(values)) for own, values in zip(room[i], zip(*drops[max(i - 1, 0):i + 2]))] for i in range(len(room))]
    return drops


class Strand:
    """A strand on its way from beside the face over the collar onto the chest: one ring at each place of its path, moved only to the front or the
    back until it passes the collar in one bend and lies on what is under it."""
    def __init__(self, f, sgn, path):
        self.front = f.front
        fine = finer(path)
        self.at = [Vector((sgn * x, y, z)) for x, y, z, _w, _t in fine]
        self.wide = [w for _x, _y, _z, w, _t in fine]
        self.turn = [eased((REST_TOP + REST_TURN - z) / (REST_TOP + REST_TURN - REST_ALL)) for _x, _y, z, _w, _t in fine]
        self.lying = [eased((REST_TOP - z) / (REST_TOP - REST_ALL)) for _x, _y, z, _w, _t in fine]
        # a thick braid is pressed flatter than it hangs
        self.thick = [t + (min(t, w * .5) * .7 - t) * turn for (_x, _y, _z, w, t), turn in zip(fine, self.turn)]
        self.thick[-1] *= .45                                       # the tip is thin, so that it rests as well
        self.slope = [self.cross_slope(i) for i in range(len(fine))]
        for _ in range(3):
            self.slope[1:-1] = [(a + 2 * b + c) / 4 for a, b, c in zip(self.slope, self.slope[1:], self.slope[2:])]

    def cross_slope(self, i):
        """How much further back the clothes are a step to the side there."""
        at, reach = self.at[i], self.wide[i] * .7
        left, right = self.front.facing(at.x - reach, at.z), self.front.facing(at.x + reach, at.z)
        if left is None or right is None:
            return 0.0
        return max(-1.2, min(1.2, (right - left) / (2 * reach)))

    def frame(self, i):
        """(towards the body, across) of ring i."""
        along = (self.at[min(i + 1, len(self.at) - 1)] - self.at[max(i - 1, 0)]).normalized()
        beside = along.cross(Vector(X)).normalized()
        turn = Matrix.Rotation(math.pi / 2 * self.turn[i], 3, "Z")  # a quarter turn about the upright, from beside the face to flat
        deep, across = turn @ (along.cross(beside).normalized() * -1), turn @ beside
        flat = Vector((1.0, self.slope[i], 0.0))
        flat = (flat - along * flat.dot(along)).normalized()
        lying = self.lying[i]
        return deep.lerp(flat.cross(along).normalized(), lying).normalized(), across.lerp(flat, lying).normalized()

    def ring(self, i):
        return section(self.at[i], self.thick[i], self.wide[i], *self.frame(i), self.lying[i])

    def bound(self, i):
        """The furthest back the middle of ring i may be with its underside clear of the clothes; None: nothing is under it."""
        ring = self.ring(i)
        under = [ring[k] - self.at[i] for k in UNDER] + [(ring[0] + ring[4]) / 2 - self.at[i]]
        found = []
        for offset in under:
            y = self.front.facing(self.at[i].x + offset.x, self.at[i].z + offset.z)
            if y is not None:
                found.append(y - REST_GAP - offset.y)
        return min(found, default=None)

    def settle(self, rounds=40):
        """Draw the strand taut: each ring towards the line between its neighbours, but never into the clothes nor, once it lies, off them."""
        for _ in range(rounds):
            for i in range(1, len(self.at)):
                if self.at[i].z < REST_TOP + REST_BEND:
                    self.at[i].y = self.drawn(i)
        return self.bedded([self.ring(i) for i in range(len(self.at))])

    def drawn(self, i):
        """The y that one ring is drawn to."""
        bound, y = self.bound(i), self.at[i].y
        if i < len(self.at) - 1:
            above, below = self.at[i - 1], self.at[i + 1]
            share = (above.z - self.at[i].z) / max(above.z - below.z, 1e-6)
            y = above.y + (below.y - above.y) * min(1.0, max(0.0, share))
        elif bound is not None:
            y = bound                                               # the tip rests
        if bound is None:
            return y
        y = min(y, bound)
        return max(y, bound - REST_SLACK) if self.lying[i] >= 1.0 else y

    def bedded(self, rings):
        """The underside of the lying rings let back onto the clothes, so that it follows their curve edge to edge: each corner by no more than the
        same corner of the rings above and below it, so that no ring is pulled out of line with the next."""
        room = [[self.room(ring[k]) * lying for k in UNDER] for ring, lying in zip(rings, self.lying)]
        for ring, back in zip(rings, _evened(room)):
            for k, drop in zip(UNDER, back):
                ring[k].y += drop
            ring[2].y += (back[0] + back[-1]) / 2                  # the outer side with it, as thick as before
        return rings

    def room(self, p):
        """How far back a corner of the underside can go before it meets the clothes."""
        y = self.front.facing(p.x, p.z)
        return 0.0 if y is None else max(0.0, min(REST_REACH, y - REST_GAP - p.y))


def mane(f, rows, lie=(), colour=HAIR, curl=.006, off=LIE):
    """A sheet of hair down the back. rows, from the crown to the shoulder blades: (height, half width, middle y, half thickness), its edges wrapping
    forward (hardly at the nape, where they would go into the neck). lie, from there down: (height, half width, thickness), laid on the back LIE off
    it (f.back, the clothes under it), its edges rolled in against it so that no light shows from the side. Without lie the hair ends above; curl: how far
    the edges come forward where it passes the nape; off: how far off the back it lies."""
    def laid(z, w, thick):
        """One ring of what lies on the back: the two edges, and three places against the back with three over them."""
        def put(share, off):
            x = share * w
            return Vector((x, f.back.y(x, z) + off, z))

        edge = min(thick, EDGE)
        return [put(1, LIE_EDGE + edge), put(.66, off + thick), put(0, off + thick), put(-.66, off + thick), put(-1, LIE_EDGE + edge), put(-1, LIE_EDGE),
                put(-.66, off), put(0, off), put(.66, off), put(1, LIE_EDGE)]

    if lie:
        z, w, thick = lie[0]
        rows = [*rows, (z, w, f.back.y(0, z) + off + thick / 2, thick / 2)]
    fine = [rows[0]]
    for above, below in zip(rows, rows[1:]):
        parts = max(1, math.ceil((above[0] - below[0]) / RING_GAP - 1e-6)) if above[0] > MANE_STOPS[0][0] + .02 else 1
        fine += [tuple(a + (b - a) * k / parts for a, b in zip(above, below)) for k in range(1, parts + 1)]
    rings = []
    for z, w, y, t in fine[:-1] if lie else fine:
        outer = .022 if z < 1.72 else .010
        wrap = curl if MANE_STOPS[0][0] < z < 1.60 else outer
        angles = (math.radians(a) for a in (22.5, 67.5, 90, 112.5, 157.5, 202.5, 247.5, 270, 292.5, 337.5))
        rings.append([Vector((w * math.cos(a), y + t * math.sin(a) - wrap * math.cos(a) ** 2, z)) for a in angles])
    rings += [laid(*row) for row in lie]
    f.s.loft(rings, colour, lambda p, i: f.back.weights(p) if lie and p.z < MANE_STOPS[0][0] + .005 else hair_weights(p, i))


def section(point, t, w, deep, across, lying):
    """A ring of five round a strand's path: round beside the face, flat below (lying: how far, 0 to 1) on the side towards deep."""
    out = []
    for k, (a, b) in enumerate(LYING):
        turn = 2 * math.pi * (k + .5) / 5
        a, b = math.cos(turn) + (a - math.cos(turn)) * lying, math.sin(turn) + (b - math.sin(turn)) * lying
        out.append(point + deep * (t * a) + across * (w * b))
    return out


def lock(f, sgn, path, colour=HAIR, rest=False):
    """The curtain beside the face: (x, y, z, half width, half thickness) from the temple down onto the chest, one strip whose rings stand square to it,
    so that no stretch of it is ever seen edge on. The path goes down all the way. rest: what comes down onto the chest lies on the clothes there."""
    if not rest:
        points = [Vector((sgn * x, y, z)) for x, y, z, _w, _t in path]
        rings = []
        for i, (point, (_x, _y, _z, w, t)) in enumerate(zip(points, path)):
            along = (points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]).normalized()
            across = along.cross(Vector(X)).normalized()
            rings.append(ellipse(point, t, w, 5, along.cross(across).normalized() * -1, across))
        f.s.loft(rings, colour, lock_weights)
        return
    rings = Strand(f, sgn, path).settle()

    def weights(p, i=0):
        share = max(0.0, min(1.0, (p.z - REST_TOP) / HANDOVER + 1.0))        # over a stretch, so that a turned head draws no edge out long
        near, far = f.front.weights(p) if share < 1.0 else {}, lock_weights(p, i) if share > 0.0 else {}
        return {bone: near.get(bone, 0.0) * (1.0 - share) + far.get(bone, 0.0) * share for bone in {**near, **far}}

    f.s.loft(rings, colour, weights)


def long_hair(f, head):
    """Very long and straight from a centre parting, behind the shoulders to the middle of the back."""
    c = head["chin"]
    cap(f, head)
    mane(f, [(c + .170, .072, .056, .044), (c + .100, .090, .068, .052), (c - .030, .100, .102, .034)],
         [(1.46, .122, .030), (1.43, .126, .030), (1.40, .128, .030), (1.34, .134, .028), (1.28, .128, .026), (1.22, .116, .022), (1.15, .074, .006)])
    for sgn in (1, -1):
        lock(f, sgn, [(.078, -.020, c + .180, .020, .009), (.093, .022, c + .110, .026, .013), (.100, .030, c + .050, .030, .014),
                      (.108, .022, c + .010, .030, .015), (.116, .004, c - .025, .028, .015), (.126, -.028, 1.538, .024, .014), (.130, -.064, 1.510, .019, .013),
                      (.122, -.098, 1.470, .015, .012), (.112, -.114, 1.426, .011, .010), (.104, -.126, 1.385, .005, .007)])


# ------------------------------------------------------------------------------------------------ the whole figure
def base_hair(f, head):
    long_hair(f, head)


def base_clothes(f):
    suit(f)


@dataclass(frozen=True)
class Who:
    """One Nordic: a face, a body, and the two pieces that dress the head and the rest."""
    look: Look = Look()
    build: Build = Build()
    hair: object = base_hair            # fn(figure, head)
    wear: object = base_clothes         # fn(figure), from the collar to the soles, with the hands


def draw(who=Who()):
    """The figure, built into its Skin."""
    f = Nordic(who.build)
    f.hidden, f.look = set(), who.look
    head = face(f, who.look)
    first = len(f.s.faces)
    who.wear(f)
    f.back, f.front = Back(f, first), Front(f, first)   # what hair lies on: the clothes, before the neck goes on
    neck(f, who.look.skin)
    worn = len(f.s.verts)
    who.hair(f, head)
    f.locks = range(worn, len(f.s.verts))              # what lies on the pillow and under the back of a sleeper (lie_cloth.py)
    return f


CAST = {"nordic": (PID, HEIGHT, draw)}          # the keys of catalog.BUILD["people"] that this file builds


AWAKE = ("GP_Nordic_05", "GP_Nordic_07")          # do not lie down yet: a long cape with an arm coming out from under it, and a gown, a cape and long hair together (NOTES.md)


def assemble(key, coll, cast=None):
    """One of the cast in the given collection, without clips; returns (mesh, rig, scale), as fresh_people.assemble does."""
    pid, height, make = (cast or CAST)[key]
    rig = humanoid_rig.build(f"{pid}_Rig", coll)
    f = make()
    if f.skirted:
        rig["skirted"] = True                             # the shared moves then step shorter and crouch less deeply
    humanoid_rig.add_eyes(rig, fresh_people.grown_eyes(f.eyes, 1.0))
    people_lids.bones(rig, f.lids, 1.0)
    humanoid_rig.add_hand_slots(rig)
    mesh = f.s.make(pid, coll, f.hidden)
    for name, noted in (("seat_trails", f.trails), ("seat_hems", f.hems)):
        places = {tuple(f.s.verts[i]) for i in noted}
        mesh[name] = [v.index for v in mesh.data.vertices if tuple(v.co) in places]
    places = {tuple(f.s.verts[i]) for i in f.locks}
    mesh["lie_hair"] = [v.index for v in mesh.data.vertices if tuple(v.co) in places]
    if pid not in AWAKE:
        mesh.shape_key_add(name="Basis", from_mix=False)
        mesh.shape_key_add(name=lie_body.LYING, from_mix=False).value = 0.0      # empty until gp_lie.py has the pose asleep
    quadruped_rig.bind(mesh, rig)
    if hasattr(f, "skirt"):
        kit_people.skirt_tags(mesh, f)
    low = min(v.co.z for v in mesh.data.vertices)
    scale = height / (CHIN + CROWN + .004 - low)        # to the crown of the head; what stands on it (a coil of hair) is over that
    rig.scale = (scale, scale, scale)
    rig["soft_seat"] = True
    return mesh, rig, scale


def export(key, out, clips=CLIPS, cast=None):
    """Build it in an empty file and write its GLB into out; returns its triangle count."""
    pid, height = (cast or CAST)[key][:2]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    common.configure(reset=True, out=str(fresh_people.ROOT / "out"), glb=str(out), formats="glb", only={pid})
    coll = common.fresh_collection(pid)
    mesh, rig, scale = assemble(key, coll, cast)
    for clip in clips:
        fresh_people.key_clip(rig, clip, *gp_clips.CLIPS[clip])
    common.export_glb(coll, pid)
    mesh.data.calc_loop_triangles()
    tris = len(mesh.data.loop_triangles)
    print(f"BUILT {pid} tris={tris} height={height} scale={scale:.3f}")
    return tris


if __name__ == "__main__":
    for who in CAST:
        export(who, fresh_people.ROOT / "out" / "fresh")
