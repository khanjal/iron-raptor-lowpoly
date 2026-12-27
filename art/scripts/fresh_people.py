"""The aliens that keep bodies of their own (the Grey and the Reptilian), and the parts of a body the people kit (kit_body.py) also draws with: the
shared-skeleton mesh, the torso ring, a head from a table of rings, eyes and bars laid on a face, and the clip and export steps.

Run headless:  python art/scripts/fresh_people.py [grey,reptilian]      (writes out/fresh/<id>.glb; site/models is not touched)
"""

import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import gp_clips
import gp_lie
import cage_hands
import fp_hands_looks
import gp_seat
import gp_transitions
import grey_moves
import kit_hands
import humanoid_rig
import quadruped_rig
import seat_tail
from fresh_mesh import Skin, blend, ellipse, mirrored, leg_round

ROOT = Path(__file__).resolve().parents[2]
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
SIDES = (("l", 1), ("r", -1))
TORSO_STOPS = [(1.02, "pelvis"), (1.10, "spine_01"), (1.22, "spine_02"), (1.37, "spine_03")]
HEAD = "Head"
EYE_REACH = .025                 # the length of an eye bone: looking a degrees to one side slides the eye by this times sin a
FRONT_SIDES = (0, 1, 10, 11)                 # the four faces across the front of a torso ring

# ---------------------------------------------------------------- heads: (z above the chin, [seven (x, y, dz)] from the front centre to the back centre)
GREY_HEAD = [
    (0.000, [(0, -.078, 0), (.020, -.074, 0), (.034, -.050, .012), (.044, -.012, .034), (.036, .022, .046), (.020, .040, .050), (0, .044, .050)]),
    (0.055, [(0, -.102, 0), (.032, -.096, 0), (.064, -.068, 0), (.078, -.012, 0), (.070, .044, 0), (.042, .072, 0), (0, .078, 0)]),
    (0.125, [(0, -.122, 0), (.052, -.112, 0), (.112, -.082, 0), (.138, -.008, 0), (.128, .072, 0), (.076, .128, 0), (0, .140, 0)]),
    (0.215, [(0, -.132, 0), (.066, -.122, 0), (.138, -.088, 0), (.180, -.006, 0), (.170, .100, 0), (.100, .176, 0), (0, .192, 0)]),
    (0.300, [(0, -.138, 0), (.064, -.128, 0), (.134, -.094, 0), (.182, -.004, 0), (.176, .108, 0), (.104, .188, 0), (0, .206, 0)]),
    (0.368, [(0, -.110, 0), (.052, -.102, 0), (.102, -.074, 0), (.138, .000, 0), (.134, .092, 0), (.080, .148, 0), (0, .162, 0)]),
    (0.408, [(0, -.050, 0), (.028, -.046, 0), (.052, -.030, 0), (.070, .014, 0), (.068, .060, 0), (.040, .090, 0), (0, .098, 0)]),
]


def grown_eyes(eyes, grow):
    """Where the eye bones of a head grown about (0, 0, 1.56) stand: side -> (head, tail)."""
    pivot = Vector((0.0, 0.0, 1.56))
    return {side: (pivot + (at - pivot) * grow, pivot + (at - pivot) * grow + normal * (EYE_REACH * grow)) for side, (at, normal) in eyes.items()}


class Body:
    """One person being built: the skin and the parts that go on it."""

    def __init__(self):
        self.s = Skin()
        self.eyes = {}                      # side -> the point an eye turns about (before the head is grown)
        self.lids = {}                      # bone -> (hinge, way, across) of an eyelid (people_lids), likewise

    # ---------------------------------------------------------------- torso: (z, half width, front y, back y, colour)
    def torso_ring(self, z, w, front, back):
        mid = (front + back) / 2
        half = [(0, front, z), (w * .55, front + .004, z), (w * .90, front + (mid - front) * .45, z), (w, mid, z),
                (w * .90, back - (back - mid) * .40, z), (w * .52, back - .004, z), (0, back, z)]
        return mirrored(half)

    def torso(self, rows):
        rings = [self.torso_ring(*r[:4]) for r in rows]
        colours = [r[4] for r in rows]
        first = len(self.s.faces)
        def colour(band, side):
            row = colours[band]
            if isinstance(row, str):
                return row
            return row[0] if side in FRONT_SIDES else row[1]                # (the front's colour, the rest's)

        self.s.loft(rings, colour, lambda p, _i: blend(p.z, TORSO_STOPS))
        return first

    def hip_weights(self, p):
        """The hips stay mostly with the pelvis, their sides going a little way with their thigh."""
        side = max(0.0, min(1.0, .5 + p.x / .12))
        return {"pelvis": .65, "thigh_l": .35 * side, "thigh_r": .35 * (1.0 - side)}

    def bare_body(self, rows, profile, colour):
        """Torso, hips and both legs of a bare body as one skin. rows: the torso from the hips up, (z, half width, front y, back y, colour of the
        band above); profile: a leg from the thigh down, (z, centre y, radius x, radius y)."""
        def torso_weights(p):
            return blend(p.z, TORSO_STOPS)

        rows = rows[::-1]                                                     # from the neck down
        fronts = [row[4][0] if isinstance(row[4], tuple) else row[4] for row in rows]
        top = [(self.torso_ring(*row[:4]), torso_weights if row is not rows[-1] else self.hip_weights,
                row[4][1] if isinstance(row[4], tuple) else row[4]) for row in rows]
        z, _w, front, back = rows[-1][:4]
        crotch = (Vector((0.0, (front + back) / 2, z - .065)), {"pelvis": .6, "thigh_l": .2, "thigh_r": .2})
        legs = []
        for side, sgn in SIDES:
            stops = [(.14, f"foot_{side}"), (.20, f"calf_{side}"), (.485, f"calf_{side}"), (.580, f"thigh_{side}"), (.90, f"thigh_{side}"),
                     (1.02, "pelvis")]
            weights = (lambda held: lambda p: blend(p.z, held))(stops)
            legs.append([(leg_round(sgn, .092, y, rx, ry, level), weights, colour) for level, y, rx, ry in profile])
        first = len(self.s.verts)
        made = len(self.s.faces)
        self.s.fork(top, crotch, legs)
        for band, front in enumerate(fronts[1:]):                             # a belly of its own colour
            for k in FRONT_SIDES:
                self.s.colours[made + band * 12 + k] = front
        self.s.face(list(range(first, first + 12)), top[0][2])
        for _side, ring in zip(SIDES, (len(self.s.verts) - 8, len(self.s.verts) - 8 - 8 * len(profile))):
            self.s.face(list(range(ring, ring + 8)), colour)

    def head_ring_points(self, row, h):
        z, half = row
        w, d, tall = h["size"]
        return mirrored([(x * w, y * d + h["y"], h["chin"] + (z + dz) * tall) for x, y, dz in half])

    def head(self, table, h, colour):
        """The head from its table, closed with a crown point; returns the number of its first face."""
        first = len(self.s.faces)
        rings = [self.head_ring_points(r, h) for r in table]
        rows = self.s.loft(rings, colour, HEAD, caps=(True, False))
        self.s.faces[-1].reverse()                 # the jaw's cap wound as the sides are, so that hair grown from it closes (Skin.shell)
        top = sum(rings[-1], Vector()) / len(rings[-1])
        apex = self.s.vert((0, top.y, top.z + .016 * h["size"][2]), HEAD)
        n = len(rows[-1])
        for k in range(n):
            self.s.face((rows[-1][k], rows[-1][(k + 1) % n], apex), colour)
        return first

    def neck(self, colour, radius, top, y=.0):
        rings = [ellipse((0, .012 + y, 1.44), radius * 1.15, radius * 1.1, 8, X, Y), ellipse((0, .000 + y, 1.55), radius, radius, 8, X, Y),
                 ellipse((0, -.004 + y, top), radius * 1.02, radius, 8, X, Y)]
        stops = [(1.46, "spine_03"), (1.53, "neck_01"), (1.60, HEAD)]
        self.s.loft(rings, colour, lambda p, _i: blend(p.z, stops))

    # ---------------------------------------------------------------- arms and legs
    def arm(self, side, sgn, profile, colours):
        """profile: (x, radius y, radius z) from inside the torso to the wrist; colours: one per band."""
        stops = [(.15, "spine_03"), (.19, f"upperarm_{side}"), (.425, f"upperarm_{side}"), (.51, f"lowerarm_{side}")]
        rings = [ellipse((sgn * x, .067, 1.441), ry, rz, 8, Y, Z) for x, ry, rz in profile]
        rows = self.s.loft(rings, lambda band, _s: colours[band], lambda p, _i: blend(abs(p.x), stops))
        return [self.s.verts[i] for i in rows[-1]]              # the last ring, for a hand that comes out of it

    def leg(self, side, sgn, profile, colours):
        """profile: (z, centre y, radius x, radius y) from the hip down."""
        stops = [(.14, f"foot_{side}"), (.20, f"calf_{side}"), (.485, f"calf_{side}"), (.580, f"thigh_{side}"), (.90, f"thigh_{side}"), (1.02, "pelvis")]
        rings = [ellipse((sgn * .092, y, z), rx, ry, 8, X, Y) for z, y, rx, ry in profile]
        self.s.loft(rings, lambda band, _s: colours[band], lambda p, _i: blend(p.z, stops))

    # ---------------------------------------------------------------- the face
    def eye(self, hit, x, z, w, h, colour="black", tilt=0.0, lift=.004, bone=HEAD):
        """A six-sided eye laid on the face; tilt raises the outer end (degrees)."""
        sgn = 1 if x > 0 else -1
        ca, sa = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
        pts = []
        for u, v in ((-1, 0), (-.5, -1), (.5, -1), (1, 0), (.5, 1), (-.5, 1)):
            du, dv = u * w, v * h
            px, pz = x + sgn * (du * ca - dv * sa), z + du * sa + dv * ca
            pts.append(Vector((px, hit(px, pz, hit(x, z)) - lift, pz)))
        # a low dome: a ring halfway in and the middle follow the head, so no skin shows through the eye
        y = hit(x, z) - lift
        inner = [Vector((x + (p.x - x) * .5, hit(x + (p.x - x) * .5, z + (p.z - z) * .5, y + lift) - lift - .0015, z + (p.z - z) * .5)) for p in pts]
        points = [*pts, *inner, Vector((x, y - .002, z)), *(p + Vector((0, lift + .012, 0)) for p in pts)]
        n = len(pts)
        faces = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)] + [(n + k, n + (k + 1) % n, 2 * n) for k in range(n)]
        faces += [(k, 2 * n + 1 + k, 2 * n + 1 + (k + 1) % n, (k + 1) % n) for k in range(n)]
        faces.append([2 * n + 1 + k for k in reversed(range(n))])
        self.s.solid(points, faces, colour, bone)

    def turns(self, hit, x, z, reach=.012, travel=1.0, lean_back=False):
        """The bone of the eye at (x, z) of the face; +x is the left. It stands square to the surface there, so that sliding it keeps what it carries
        flush on the face. travel: how far this eye slides, as a part of an ordinary one (its bone's length). lean_back: the face also slopes up and down there."""
        side = "L" if x > 0 else "R"
        y = hit(x, z)
        lean = [(hit(at + reach, z, y) - hit(at - reach, z, y)) / (2 * reach) for at in (x, -x)]
        slope = (lean[0] - lean[1]) / 2                  # the same on both sides, however the facets under the two eyes happen to be cut
        self.eyes[side] = (Vector((x, y, z)), Vector((slope, -1.0, (hit(x, z + reach, y) - hit(x, z - reach, y)) / (2 * reach) if lean_back else 0.0)).normalized() * travel)
        return f"Eye_{side}"

    def bar(self, hit, x0, z0, x1, z1, thick, colour, proud=.006):
        """A brow or a mouth: a bar on the face from (x0, z0) to (x1, z1)."""
        pts = [Vector((x, hit(x, z) - proud, z)) for x, z in ((x0, z0 - thick), (x1, z1 - thick), (x1, z1 + thick), (x0, z0 + thick))]
        self.s.plate(pts, (0, proud + .012, 0), colour, HEAD)


# ==================================================================================================== the aliens with bodies of their own
GREY_HAND_SIZE = 1.45           # the builder's skeleton is this much larger than GP_Grey_01: the cage hand's millimetres with it
GREY_DOME, GREY_DOME_WIDTH = .6, .45   # the hand's end inside the arm: how far back and how wide, as shares of the arm end's half thickness


def grey(body):
    skin = "alien_grey"
    h = {"chin": 1.545, "size": (1.0, 1.0, 1.0), "y": -.010}
    body.neck(skin, .030, 1.61)
    first = body.head(GREY_HEAD, h, skin)
    body.s.split_mirrored(first)             # the same facets under both eyes, so that neither corner is cut off by one
    hit = body.s.surface(first)
    for sgn in (1, -1):
        body.eye(hit, sgn * .074, 1.545 + .158, .066, .038, tilt=34, lift=.007)
        body.eye(hit, sgn * .090, 1.545 + .180, .010, .008, "paint_white", tilt=34, lift=.012, bone=body.turns(hit, sgn * .090, 1.545 + .180))
        body.eye(hit, sgn * .012, 1.545 + .078, .004, .007, lift=.003)
    body.bar(hit, -.020, 1.545 + .040, .020, 1.545 + .040, .0030, "black", proud=.003)
    body.bare_body([(0.93, .126, -.052, .074, skin), (1.07, .066, -.038, .052, skin), (1.19, .086, -.074, .056, skin), (1.33, .122, -.092, .086, skin),
                    (1.43, .156, -.052, .098, skin), (1.49, .070, -.028, .066, skin), (1.51, .032, -.024, .040, skin)],
                   [(.82, .004, .040, .046), (.57, .000, .027, .028), (.53, -.010, .036, .038), (.49, .004, .028, .030), (.30, .030, .030, .034),
                    (.10, .038, .018, .020)], skin)
    for side, sgn in SIDES:
        end = body.arm(side, sgn, [(.10, .024, .024), (.195, .031, .031), (.27, .022, .022), (.44, .018, .018), (.468, .030, .030), (.50, .020, .020),
                             (.62, .024, .022), (.74, .016, .014)], [skin] * 7)
        grey_hand(body, sgn, skin, end)
        flat_foot(body, side, sgn, skin)


def grey_hand(body, sgn, colour, end, ease=0.0):
    """The light cage hand (cage_hands.py) of every Grey, GP_Grey_01 and grey_cast.py's: changed here, it changes on all of them. It is a closed shell
    of its own, all of its wrist on the hand joint: its first ring lies on `end`, the last ring of the arm or cuff it comes out of, and behind that it
    ends in a dome no farther from the wrist joint than the arm is thick, so that it turns in the arm like a ball joint (the carry clips bend the wrist
    by a right angle). ease: how much larger than the skin's hand it is drawn (a glove), in metres."""
    half = [(max(p[k] for p in end) - min(p[k] for p in end)) / 2 * 1000 / GREY_HAND_SIZE for k in (1, 2)]
    shape = dict(fp_hands_looks.LOOKS["grey"]["shape"], lead=(-GREY_DOME * min(half), GREY_DOME_WIDTH))
    look = dict(fp_hands_looks.LOOKS["grey"], shape=shape, arm=False, size=GREY_HAND_SIZE, wrist=half)
    joints = {name: tuple(bone["head"]) for name, bone in kit_hands.BONES.items() if name.endswith("_l")}
    hand = cage_hands.hand(joints, look, "light")
    if ease:
        swell(hand, ease)
    if sgn < 0:
        hand = cage_hands.mirrored(hand)
    onto_ring(hand, end)
    body.s.part()
    ids = [body.s.vert(p, weight) for p, weight in zip(hand.verts, hand.weights)]
    for corners, _part, _role in hand.faces:
        body.s.face([ids[i] for i in corners], colour)
    body.s.face([ids[i] for i in hand.wrist], colour)                      # the dome's end


def swell(hand, ease):
    """Every point but those of the two rings at the wrist, moved out along its normal. Each face counts by its angle at the point, so that where a
    quad's diagonal runs does not matter and flat quads stay flat."""
    normals = [Vector() for _ in hand.verts]
    for corners, _part, _role in hand.faces:
        points = [Vector(hand.verts[i]) for i in corners]
        face = (points[1] - points[0]).cross(points[2] - points[0]).normalized()
        for n, i in enumerate(corners):
            normals[i] += face * (points[n - 1] - points[n]).angle(points[(n + 1) % 3] - points[n], 0.0)
    kept = {*hand.rings[0], *hand.wrist}
    hand.verts = [p if i in kept else tuple(Vector(p) + normals[i].normalized() * ease) for i, p in enumerate(hand.verts)]


def onto_ring(hand, ring):
    """The hand's first ring laid on the outline of `ring` (in y and z, at its x): each point at the angle it has about the ring's middle."""
    middle = sum(ring, Vector()) / len(ring)
    sides = [(Vector((a.y - middle.y, a.z - middle.z)), Vector((b.y - a.y, b.z - a.z))) for a, b in zip(ring, ring[1:] + ring[:1])]
    for i in hand.rings[0]:
        way = Vector((hand.verts[i][1] - middle.y, hand.verts[i][2] - middle.z))
        reach = next(a.cross(edge) / way.cross(edge) for a, edge in sides
                     if way.cross(edge) and -1e-4 <= a.cross(way) / way.cross(edge) <= 1.0001 and a.cross(edge) / way.cross(edge) > 0)
        hand.verts[i] = (middle.x, middle.y + way.x * reach, middle.z + way.y * reach)


def chain_weights(digit, side, sgn):
    """The weights of the rings of a finger at the skeleton's joints, knuckle to last joint: the hand, then each pair of neighbouring joints."""
    _points, bones = kit_hands.joints(digit, sgn)
    return [{f"hand_{side}": .5, bones[0]: .5}, {bones[0]: .5, bones[1]: .5}, {bones[1]: .5, bones[2]: .5}]


def sleeve_of_rings(body, ids, colour, claw, tipped=False):
    """The faces along rings of five and over both ends; claw colours the last end and, with tipped, the last stretch."""
    for number, (low, high) in enumerate(zip(ids, ids[1:])):
        for k in range(5):
            body.s.face((low[k], low[(k + 1) % 5], high[(k + 1) % 5], high[k]), claw if claw and tipped and number == len(ids) - 2 else colour)
    body.s.face(ids[-1][::-1], claw or colour)
    body.s.face(ids[0], colour)


def long_finger(body, digit, side, sgn, colours, finger, mid):
    """One long finger: (y, length, half thickness), splayed from the palm's middle mid."""
    colour, claw = colours
    y, length, r = finger
    points, bones = kit_hands.joints(digit, sgn)
    splay, tip = (y - mid) * .55, .790 + length
    knuckle, second, third = (abs(p.x) for p in points[:3])
    swollen = max(third + .012, tip - length * .16)
    stations = [(.790, r, f"hand_{side}"), *zip((knuckle, second, third), (r * .84, r * .70, r * .66), chain_weights(digit, side, sgn)),
                (swollen, r * 1.05 if claw is None else r * .8, {bones[2]: 1.0}), (max(tip, swollen + .014), r * .35, {bones[2]: 1.0})]
    body.s.part()
    ids = []
    for x, radius, weight in stations:
        f = (x - .790) / (tip - .790)
        centre = (sgn * x, y + splay * min(1.0, f), 1.441 - .034 * max(0.0, f - .5) ** 2 * 4)
        ids.append([body.s.vert(q, weight) for q in ellipse(centre, radius, radius, 5, Y, Z)])
    sleeve_of_rings(body, ids, colour, claw, tipped=True)


def long_thumb(body, sgn, colours, thick):
    colour, claw = colours
    points, bones = kit_hands.joints("thumb", sgn)
    path = [Vector((sgn * .750, .050, 1.436)), *points[1:]]
    weights = [{bones[0]: 1.0}, {bones[0]: .5, bones[1]: .5}, {bones[1]: .5, bones[2]: .5}, {bones[2]: 1.0}]
    body.s.part()
    ids = []
    for point, weight, size in zip(path, weights, (1.1, .85, .75, .3)):
        ids.append([body.s.vert(q, weight) for q in ellipse(point, thick * size, thick * size, 5, Y, Z)])
    sleeve_of_rings(body, ids, colour, claw)


def long_fingers(body, side, sgn, colour, fingers, claw=None):
    """A narrow palm, three long separate fingers with swollen tips (or claws) and a thumb, each with a ring at the skeleton's own finger joints so that
    kit_hands.POSES (point, open, fist...) move them; index, middle and ring carry the three. fingers: (y, length, half thickness)."""
    bone = f"hand_{side}"
    mid = sum(f[0] for f in fingers) / len(fingers)
    thick = fingers[0][2]
    rings = [ellipse((sgn * x, y, 1.441), ry, rz, 6, Y, Z, turn=0) for x, y, ry, rz in ((.728, .065, thick * 1.8, thick * 1.6), (.800, mid, .052, thick * 1.15))]
    body.s.loft(rings, colour, bone)
    for digit, finger in zip(kit_hands.FINGERS, fingers):
        long_finger(body, digit, side, sgn, (colour, claw), finger, mid)
    long_thumb(body, sgn, (colour, claw), thick)
    kit_hands.web(body.s, side, sgn, colour, (.750, .055, 1.441), (thick * 1.3, thick * .9))


def flat_foot(body, side, sgn, colour):
    """A small bare foot with two long toes."""
    def bones(p, _i=0):
        return blend(-p.y, [(.085, f"foot_{side}"), (.135, f"ball_{side}")])

    sections = [(.075, .024, .060), (.020, .034, .112), (-.070, .044, .052), (-.110, .050, .034)]
    rings = [[Vector((sgn * .092 + x, y, z)) for x, z in ((-w, 0), (-w * .8, h * .7), (0, h), (w * .8, h * .7), (w, 0))] for y, w, h in sections]
    body.s.loft(rings, colour, bones)
    for off in (-.026, .026):
        toe = [ellipse((sgn * .092 + off * k, y, z), r, r * .8, 5, X, Z) for y, z, r, k in ((-.085, .024, .022, 1.0), (-.155, .016, .014, 1.5), (-.195, .018, .019, 1.8))]
        body.s.loft(toe, colour, bones)


def reptilian(body):
    """The Reptilian, drawn in reptilian_body.py with this module's Body (imported here: that module imports this one)."""
    import reptilian_body
    reptilian_body.reptilian(body)


def reptilian_shape(name):
    """One of the other shapes of the Reptilian (reptilian_shapes.py), imported as the Reptilian is."""
    def draw(body):
        import reptilian_body
        import reptilian_shapes
        reptilian_body.reptilian(body, reptilian_shapes.LOOKS[name])
        body.grown_marks = True                        # nostrils, ear drums and scars grow with the head
    return draw


def claw_foot(body, side, sgn, colour, claw):
    """Three spread toes with claws, on a short thick foot."""
    def bones(p, _i=0):
        return blend(-p.y, [(.085, f"foot_{side}"), (.135, f"ball_{side}")])

    cx = sgn * .098
    heel = [[Vector((cx + x, y, z)) for x, z in ((-w, 0), (-w * .8, h * .75), (0, h), (w * .8, h * .75), (w, 0))]
            for y, w, h in ((.070, .030, .075), (.010, .060, .115), (-.070, .078, .068))]
    body.s.loft(heel, colour, bones)
    for off, reach in ((-.050, -.165), (0.0, -.200), (.050, -.165)):
        toe = [ellipse((cx + off * k, y, z), r, r, 5, X, Z) for y, z, r, k in ((-.050, .038, .034, .9), (reach + .030, .028, .024, 1.5))]
        body.s.loft(toe, colour, bones)
        tip = [ellipse((cx + off * k, y, z), r, r, 5, X, Z) for y, z, r, k in ((reach + .032, .028, .019, 1.5), (reach - .008, .026, .012, 1.65), (reach - .040, .004, .002, 1.7))]
        body.s.loft(tip, claw, bones)


# a plain oval: narrow at both ends, no jaw and no pointed chin
SHADOW_HEAD = [
    (z, [(0, -d, 0), (w * .55, -d * .93, 0), (w * .90, -d * .60, 0), (w, .004, 0), (w * .90, d * .66, 0), (w * .55, d * .95, 0), (0, d, 0)])
    for z, w, d in ((0.000, .040, .046), (0.040, .064, .074), (0.095, .076, .090), (0.150, .074, .090), (0.200, .056, .070))
]
# torn strips as (bone, width, path): the first point is inside the body, the rest trail free. Arm strips trail toward the hand and back, which is down
# and back once the arm hangs.
SHADOW_BACK = [("spine_03", .065, [(.075, .100, 1.400), (.096, .200, 1.300), (.078, .235, 1.160), (.110, .300, .990)]),
               ("spine_03", .052, [(-.030, .100, 1.380), (-.042, .195, 1.250), (-.020, .230, 1.090), (-.050, .272, .900)]),
               ("spine_03", .042, [(-.130, .100, 1.420), (-.156, .192, 1.350), (-.144, .232, 1.230), (-.182, .296, 1.120)])]


def strip(body, bone, width, path):
    """A ragged ribbon of the Shadow: thin, fixed at its first point, its edges torn (wide, pinched, wide again) down to a point."""
    points = [Vector(p) for p in path]
    rings = []
    for k, (point, f) in enumerate(zip(points, (.9, .55, 1.0, .06))):
        along = (points[min(k + 1, 3)] - points[max(k - 1, 0)]).normalized()
        across = along.cross(Vector((.55, 1, 0))).normalized()         # turned a little, so it shows from the side too
        flat = along.cross(across).normalized()
        jag = across * width * (.25 if k == 2 else 0.0)
        rings.append(ellipse(point + jag, width * f * .8, .006 * f + .001, 4, across, flat))
    body.s.loft(rings, "shadow", bone)


def shadow(body):
    """The shadow entity: a tall, broad-shouldered figure of a man with a small oval head, two glowing eyes, arms and fingers that reach to its knees, and
    torn strips trailing from its forearms, back and shins."""
    skin = "shadow"
    body.neck(skin, .040, 1.60)
    first = body.head(SHADOW_HEAD, {"chin": 1.560, "size": (1.0, 1.0, 1.0), "y": -.004}, skin)
    hit = body.s.surface(first)
    for sgn in (1, -1):
        body.eye(hit, sgn * .033, 1.560 + .122, .019, .009, "glow_cyan", tilt=12, lift=.006, bone=body.turns(hit, sgn * .033, 1.560 + .122))
    body.bare_body([(0.93, .146, -.076, .096, skin), (1.09, .086, -.062, .070, skin), (1.22, .120, -.090, .090, skin), (1.34, .186, -.114, .116, skin),
                    (1.45, .232, -.070, .122, skin), (1.51, .140, -.040, .100, skin), (1.55, .046, -.030, .054, skin)],
                   [(.82, .000, .056, .064), (.57, .000, .034, .036), (.52, -.008, .040, .044), (.38, .018, .042, .050), (.22, .028, .024, .028),
                    (.07, .036, .022, .026)], skin)
    start = len(body.s.verts)
    for bone, width, path in SHADOW_BACK:
        strip(body, bone, width, path)
    body.marks = {"seat_trails": set(range(start, len(body.s.verts))), "seat_hems": set()}
    body.marks["seat_hang"] = set()
    for side, sgn in SIDES:
        body.arm(side, sgn, [(.13, .060, .060), (.21, .068, .066), (.34, .038, .036), (.452, .028, .028), (.50, .038, .036), (.62, .028, .024),
                             (.74, .018, .015)], [skin] * 6)
        long_fingers(body, side, sgn, skin, ((.030, .295, .012), (.064, .330, .012), (.098, .270, .011)))
        start = len(body.s.verts)
        for x, length, width in ((.52, .22, .052), (.62, .17, .040)):
            strip(body, f"lowerarm_{side}", width, [(sgn * x, .072, 1.441), (sgn * (x + length * .35), .150, 1.437),
                                                    (sgn * (x + length * .70), .186, 1.444), (sgn * (x + length), .250, 1.438)])
        body.marks["seat_hang"].update(range(start, len(body.s.verts)))
        start = len(body.s.verts)
        strip(body, f"calf_{side}", .058, [(sgn * .092, .040, .430), (sgn * .102, .136, .350), (sgn * .088, .160, .265), (sgn * .106, .215, .175)])
        body.marks["seat_hems"].update(range(start, len(body.s.verts)))
        plain_foot(body, side, sgn, skin)


def plain_foot(body, side, sgn, colour):
    """A long plain foot with no toes, like a shadow's shoe."""
    def bones(p, _i=0):
        return blend(-p.y, [(.085, f"foot_{side}"), (.135, f"ball_{side}")])

    # y, half width, height, how far the sole is off the floor there: rounded at the heel and the toe, so that rolling over them does not dig in
    sections = [(.078, .030, .058, .007), (.030, .038, .104, 0), (-.070, .050, .062, 0), (-.120, .052, .042, .005), (-.165, .030, .022, .008)]
    rings = [[Vector((sgn * .092 + x, y, z)) for x, z in ((-w, low), (-w * .8, h * .7), (0, h), (w * .8, h * .7), (w, low))] for y, w, h, low in sections]
    body.s.loft(rings, colour, bones)


# key: (id, manifest height in metres, builder, head size)
CAST = {
    "grey": ("GP_Grey_01", 1.402, grey, 1.16),
    "shadow": ("GP_Shadow_01", 2.071, shadow, 1.0),
    "reptilian": ("GP_Reptilian_01", 2.012, reptilian, 1.08),
    "reptilian_heavy": ("GP_Reptilian_02", 2.09, reptilian_shape("heavy"), 1.12),
    "reptilian_slim": ("GP_Reptilian_03", 2.03, reptilian_shape("slim"), 1.06),
    "reptilian_frilled": ("GP_Reptilian_04", 1.96, reptilian_shape("frilled"), 1.08),
    "reptilian_elder": ("GP_Reptilian_05", 1.94, reptilian_shape("elder"), 1.08),
    "reptilian_scout": ("GP_Reptilian_06", 1.42, reptilian_shape("scout"), 1.45),
    "reptilian_smooth": ("GP_Reptilian_07", 1.90, reptilian_shape("smooth"), 1.05),
}


# where each Grey's long hands lie, sitting (grey_seat.lap_hands): the degrees the trunk leans, then left and right as (how far along the thigh the
# wrist is, how far out, which way the elbow turns (+ back), degrees the hand tips; 0: along the thigh, the fingers curled onto it)
LAPS = {
    "grey": (8, ((0.41, 0.035, 0.7, 0), (0.41, 0.035, -0.7, 0))),
    "worker": (8, ((0.41, 0.035, 0.0, 0), (0.41, 0.029, 0.0, 0))),
    "leader": (8, ((0.41, 0.035, 0.0, 0), (0.41, 0.035, -0.7, 0))),
    "elder": (8, ((0.39, 0.031, 0.0, 0), (0.39, 0.029, 0.0, 0))),
    "scout": (0, ((0.412, 0.035, 3.0, 0), (0.409, 0.035, 3.0, 0))),
    "medic": (8, ((0.409, 0.035, 0.0, 0), (0.409, 0.035, 0.0, 0))),
}


def seat_grey(rig, kind="grey"):
    """What the shared clips need to know of a Grey: it sits on the seat as the people do (gp_seat.py), and holds a crate with its own grip."""
    rig["soft_seat"] = True
    rig["grip"] = "grip_grey"
    rig["lap"] = "lie_grey"
    rig["long_hands"] = True
    rig["lap_places"] = json.dumps(LAPS[kind])


def key_clip(rig, name, pose, frames):
    """Key one of the shared clips on this rig."""
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="POSE")
    gp_clips.reset(rig)
    gp_clips.REST_LOW = gp_clips.lowest_foot(rig)
    if rig.get("soft_seat"):                               # measured before the first clip: it adds the seated shape every clip keys
        gp_seat.fit(rig, gp_clips.SEATING)
        gp_clips.reset(rig)
    action = bpy.data.actions.new(f"{rig.name}:{name}")
    rig.animation_data_create()
    rig.animation_data.action = action
    for frame in range(1, frames + 2):
        gp_clips.reset(rig)
        gp_clips.stooped(rig)
        pose(rig, gp_clips.clip_time(name, frame, frames))
        for pb in rig.pose.bones:
            pb.keyframe_insert("rotation_quaternion", frame=frame)
            if pb.name in gp_clips.SLIDES:
                pb.keyframe_insert("location", frame=frame)
    gp_clips.straighten(action)
    gp_clips.reset(rig)
    bpy.ops.object.mode_set(mode="OBJECT")
    common.stash_clip(rig, action, name, fps=gp_clips.FPS)
    key_pressed(rig, name, frames)
    if name == "SitDown":                                  # what a game needs of this person's sitting
        gp_transitions.record(rig, rig.name.split("_Rig")[0], grey_moves.moves(rig) if rig.get("long_hands") else gp_transitions.moves_of(rig))
    if name == "Sleep":                                    # and of their lying
        gp_lie.record(rig, gp_clips.SEATING, rig.name.split("_Rig")[0])


def key_shape(key, values):
    """One key a frame of a shape key's value."""
    for frame, value in enumerate(values, 1):
        key.value = value
        key.keyframe_insert("value", frame=frame)


def key_pressed(rig, name, frames):
    """Key the shapes of pressed skirts and coats, and of skirts on a sleeper, on a track of each clip's own name (the export puts them together): in every
    clip, 0 where it is not so, so that an engine going from one clip to another cannot leave them on."""
    times = [gp_clips.clip_time(name, frame, frames) for frame in range(1, frames + 2)]
    pressed = [gp_transitions.pressed(name, t, "back_up" in rig) for t in times]
    for obj in rig.children:
        keys = obj.type == "MESH" and obj.data.shape_keys
        if not keys:
            continue
        shapes = {gp_seat.SHAPE: pressed}
        if gp_lie.LYING in keys.key_blocks:                # which takes over from the other
            taken = {shape: [gp_lie.lying(rig, name, t, gp_clips.SEATING, shape) for t in times]
                     for shape in (gp_lie.LYING, gp_lie.DRAWN) if shape in keys.key_blocks}
            shapes = {gp_seat.SHAPE: [a - sum(b) for a, *b in zip(pressed, *taken.values())], **taken}
        keys.animation_data_create()
        action = bpy.data.actions.new(f"{obj.name}:{name}")
        keys.animation_data.action = action
        for shape, values in shapes.items():
            key_shape(keys.key_blocks[shape], values)
        keys.animation_data.action = None
        for shape in shapes:
            keys.key_blocks[shape].value = 0.0
        track = keys.animation_data.nla_tracks.new()
        track.name = name
        track.mute = False                                 # (the exporter samples a muted shape track as one value)
        strip = track.strips.new(name, 1, action)
        strip.scale = common.GLB_FPS / float(gp_clips.FPS)


def alien_seat(rig):
    """A Reptilian or a Shadow sitting: the soft seat of the people, the palms on the thighs and the long fingers laid forward along them."""
    rig["soft_seat"] = True
    rig["flat_hands"] = True
    rig["lap"] = "lie_grey"


def seat_marks(rig, mesh, body):
    """Note on the mesh and rig what sitting has to know of this body: its loose cloth (body.marks: list name -> vertex numbers of the skin) and its
    tail (body.tail_line)."""
    for name, noted in getattr(body, "marks", {}).items():
        places = {tuple(body.s.verts[i]) for i in noted}
        mesh[name] = [v.index for v in mesh.data.vertices if tuple(v.co) in places]
    if getattr(body, "tail_line", None):
        rig["tail_line"] = json.dumps(body.tail_line)


def assemble(key, coll):
    """One alien in the given collection, without clips; returns (mesh, rig, scale)."""
    pid, height, make, head_size = CAST[key]
    rig = humanoid_rig.build(f"{pid}_Rig", coll)
    for trait, value in gp_clips.CARRIAGE.get(pid, {}).items():
        rig[trait] = value
    body = Body()
    make(body)
    body.s.grow_head(head_size, marks=getattr(body, "grown_marks", False))
    humanoid_rig.add_eyes(rig, grown_eyes(body.eyes, head_size))
    humanoid_rig.add_hand_slots(rig)
    if key == "grey":
        seat_grey(rig)
    else:
        alien_seat(rig)
        if getattr(body, "tail_line", None):
            seat_tail.add_bones(rig, body.tail_line)
            seat_tail.weigh(body.s, sorted(body.marks[seat_tail.MARK]), body.tail_line)
        if key == "shadow":
            rig["stiff_strips"] = True
    mesh = body.s.make(pid, coll)
    seat_marks(rig, mesh, body)
    quadruped_rig.bind(mesh, rig)
    top = max(v.co.z for v in mesh.data.vertices)
    low = min(v.co.z for v in mesh.data.vertices)
    scale = height / (top - low)
    rig.scale = (scale, scale, scale)
    return mesh, rig, scale


def build(key):
    """Build, rig, animate and export one alien; returns the triangle count."""
    pid, height = CAST[key][:2]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    common.configure(reset=True, out=str(ROOT / "out"), glb=str(ROOT / "out" / "fresh"), formats="glb", only={pid})
    coll = common.fresh_collection(pid)
    mesh, rig, scale = assemble(key, coll)
    for clip in ("Idle", "Walk", "Run", "Sit"):
        key_clip(rig, clip, *gp_clips.CLIPS[clip])
    common.export_glb(coll, pid)
    mesh.data.calc_loop_triangles()
    tris = len(mesh.data.loop_triangles)
    print(f"BUILT {pid} tris={tris} height={height} scale={scale:.3f}")
    return tris


if __name__ == "__main__":
    for who in (sys.argv[1].split(",") if len(sys.argv) > 1 else CAST):
        build(who)
