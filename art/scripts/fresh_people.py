"""A fresh take on the people and aliens, drawn as whittled figurines: a face made of planes (a brow shelf over set-back eyes, a wedge nose, a cut
jaw), clothes as their own layers with hems, cuffs and collars, mitten hands with a thumb and shoes with a sole. Same shared skeleton, clips, ids,
heights and paint colours as the committed people.

Design directions weighed: (A) toy peg figures (big head, stubby round limbs): reads small but every role looks alike; (B) whittled figurines (chosen):
planes that follow a face and layered clothes read through flat shading alone, with no textures, and give each role its own outline; (C) flat
fashion-illustration wedges: striking from the front, thin from the side.

Run headless:  python art/scripts/fresh_people.py [farmer,grey]      (writes out/fresh/<id>.glb; site/models is not touched)

PARTS (rig space, T-pose, metres; z is up). Each row: part, where it is, what it joins.
  torso      loft of 12-sided rings z 0.86-1.50; arms, legs and neck start inside it
  head       rings of hand-placed points, chin z 1.555 to crown 1.845; sits on the neck
  face       brow shelf in the head itself; eyes, brows, nose, mouth, ears are small solids sunk into it
  arms       loft along x from 0.14 (in the torso) to the wrist 0.739; a round shoulder ring on the shoulder pivot
  hands      mitten loft from the wrist, thumb solid from the palm side
  legs       loft from z 1.00 (in the torso) to the ankle; round at the hip pivot
  shoes      sole plate z 0-0.032, upper loft over the ankle end of the leg
  skirt      closed double wall from the waist to the hem
  hair/hat   layers over the head's own faces, or lofts round it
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
from fresh_mesh import Skin, blend, ellipse, mirrored

ROOT = Path(__file__).resolve().parents[2]
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
SIDES = (("l", 1), ("r", -1))
TORSO_STOPS = [(1.02, "pelvis"), (1.10, "spine_01"), (1.22, "spine_02"), (1.37, "spine_03")]
HEAD = "Head"

# ---------------------------------------------------------------- heads: (z above the chin, [seven (x, y, dz)] from the front centre to the back centre)
HUMAN_HEAD = [
    (0.000, [(0, -.092, 0), (.032, -.088, 0), (.058, -.052, .018), (.080, -.006, .045), (.068, .036, .060), (.038, .058, .062), (0, .064, .062)]),
    (0.060, [(0, -.102, 0), (.034, -.098, 0), (.070, -.066, 0), (.096, -.012, 0), (.090, .046, 0), (.052, .084, 0), (0, .092, 0)]),
    (0.108, [(0, -.106, 0), (.036, -.098, 0), (.084, -.070, 0), (.102, -.012, 0), (.100, .052, 0), (.060, .100, 0), (0, .110, 0)]),
    (0.152, [(0, -.100, 0), (.036, -.084, 0), (.078, -.074, 0), (.100, -.014, 0), (.104, .056, 0), (.064, .106, 0), (0, .118, 0)]),
    (0.186, [(0, -.122, 0), (.042, -.122, 0), (.086, -.096, 0), (.104, -.022, 0), (.106, .056, 0), (.064, .108, 0), (0, .120, 0)]),
    (0.240, [(0, -.102, 0), (.040, -.100, 0), (.076, -.080, 0), (.096, -.018, 0), (.098, .052, 0), (.060, .098, 0), (0, .110, 0)]),
    (0.278, [(0, -.062, 0), (.030, -.060, 0), (.052, -.048, 0), (.068, -.008, 0), (.068, .040, 0), (.040, .068, 0), (0, .076, 0)]),
]
GREY_HEAD = [
    (0.000, [(0, -.078, 0), (.020, -.074, 0), (.034, -.050, .012), (.044, -.012, .034), (.036, .022, .046), (.020, .040, .050), (0, .044, .050)]),
    (0.055, [(0, -.102, 0), (.032, -.096, 0), (.064, -.068, 0), (.078, -.012, 0), (.070, .044, 0), (.042, .072, 0), (0, .078, 0)]),
    (0.125, [(0, -.122, 0), (.052, -.112, 0), (.112, -.082, 0), (.138, -.008, 0), (.128, .072, 0), (.076, .128, 0), (0, .140, 0)]),
    (0.215, [(0, -.132, 0), (.066, -.122, 0), (.138, -.088, 0), (.180, -.006, 0), (.170, .100, 0), (.100, .176, 0), (0, .192, 0)]),
    (0.300, [(0, -.138, 0), (.064, -.128, 0), (.134, -.094, 0), (.182, -.004, 0), (.176, .108, 0), (.104, .188, 0), (0, .206, 0)]),
    (0.368, [(0, -.110, 0), (.052, -.102, 0), (.102, -.074, 0), (.138, .000, 0), (.134, .092, 0), (.080, .148, 0), (0, .162, 0)]),
    (0.408, [(0, -.050, 0), (.028, -.046, 0), (.052, -.030, 0), (.070, .014, 0), (.068, .060, 0), (.040, .090, 0), (0, .098, 0)]),
]
REPTILE_HEAD = [
    (0.000, [(0, -.210, .016), (.028, -.202, .016), (.050, -.120, .010), (.084, -.010, .020), (.074, .040, .030), (.042, .064, .030), (0, .070, .030)]),
    (0.052, [(0, -.238, 0), (.034, -.228, 0), (.056, -.130, 0), (.104, -.028, 0), (.096, .046, 0), (.056, .086, 0), (0, .094, 0)]),
    (0.078, [(0, -.244, 0), (.036, -.232, 0), (.060, -.132, 0), (.106, -.030, 0), (.098, .048, 0), (.058, .090, 0), (0, .098, 0)]),
    (0.118, [(0, -.232, 0), (.026, -.222, 0), (.042, -.112, 0), (.094, -.040, 0), (.100, .052, 0), (.062, .098, 0), (0, .108, 0)]),
    (0.168, [(0, -.116, 0), (.042, -.116, 0), (.110, -.086, .012), (.112, -.018, .008), (.100, .054, 0), (.062, .100, 0), (0, .110, 0)]),
    (0.205, [(0, -.078, 0), (.040, -.074, 0), (.072, -.056, 0), (.088, -.010, 0), (.086, .048, 0), (.052, .088, 0), (0, .096, 0)]),
    (0.232, [(0, -.040, 0), (.024, -.038, 0), (.042, -.028, 0), (.056, .000, 0), (.054, .040, 0), (.032, .064, 0), (0, .070, 0)]),
]


class Body:
    """One person being built: the skin and the parts that go on it."""

    def __init__(self):
        self.s = Skin()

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
        self.s.loft(rings, lambda band, _s: colours[band], lambda p, _i: blend(p.z, TORSO_STOPS))
        return first

    def head_ring_points(self, row, h):
        z, half = row
        w, d, tall = h["size"]
        return mirrored([(x * w, y * d + h["y"], h["chin"] + (z + dz) * tall) for x, y, dz in half])

    def head(self, table, h, colour):
        """The head from its table, closed with a crown point; returns the number of its first face."""
        first = len(self.s.faces)
        rings = [self.head_ring_points(r, h) for r in table]
        rows = self.s.loft(rings, colour, HEAD, caps=(True, False))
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
        self.s.loft(rings, lambda band, _s: colours[band], lambda p, _i: blend(abs(p.x), stops))

    def cuff(self, side, sgn, x, r, colour):
        """A rolled sleeve or a cuff: a band that stands proud of the arm."""
        rings = [ellipse((sgn * (x + dx), .067, 1.441), r * k, r * k, 8, Y, Z) for dx, k in ((-.028, .86), (-.022, 1.0), (.022, 1.0), (.028, .86))]
        stops = [(.425, f"upperarm_{side}"), (.51, f"lowerarm_{side}")]
        self.s.loft(rings, colour, lambda p, _i: blend(abs(p.x), stops))

    def mitten(self, side, sgn, colour, k=1.0):
        """A mitten hand: the four fingers as one curled block, the thumb apart from it."""
        bone = f"hand_{side}"
        # (x, y centre, z centre, half width y, half thickness z)
        prof = [(.722, .065, 1.441, .028, .024), (.775, .064, 1.441, .050, .029), (.825, .064, 1.438, .053, .025),
                (.872, .066, 1.428, .047, .019), (.908, .068, 1.412, .032, .012)]
        rings = [ellipse((sgn * (.739 + (x - .739) * k), y, z), ry * k, rz * k, 8, Y, Z, power=.7) for x, y, z, ry, rz in prof]
        self.s.loft(rings, colour, bone)
        thumb = [(.755, .040, 1.434, .022), (.800, .004, 1.420, .018), (.838, -.008, 1.408, .010)]
        rings = [ellipse((sgn * (.739 + (x - .739) * k), .065 + (y - .065) * k, z), r * k, r * k, 5, Y, Z) for x, y, z, r in thumb]
        self.s.loft(rings, colour, bone)

    def leg(self, side, sgn, profile, colours):
        """profile: (z, centre y, radius x, radius y) from the hip down."""
        stops = [(.14, f"foot_{side}"), (.20, f"calf_{side}"), (.485, f"calf_{side}"), (.580, f"thigh_{side}"), (.90, f"thigh_{side}"), (1.02, "pelvis")]
        rings = [ellipse((sgn * .092, y, z), rx, ry, 8, X, Y) for z, y, rx, ry in profile]
        self.s.loft(rings, lambda band, _s: colours[band], lambda p, _i: blend(p.z, stops))

    def shoe(self, side, sgn, upper, sole, k=1.0, high=False):
        """A sole plate and a rounded upper with its own toe cap; `high` is a boot."""
        cx = sgn * .096

        def bones(p, _i=0):
            return blend(-p.y, [(.085, f"foot_{side}"), (.135, f"ball_{side}")])

        outline = [(-.050, .095), (-.062, .030), (-.066, -.080), (-.076, -.140), (-.056, -.196), (-.012, -.214), (.040, -.206), (.068, -.165),
                   (.066, -.085), (.052, .030), (.042, .095), (0, .110)]
        base = [Vector((cx + sgn * x * k, y * k + .01, 0)) for x, y in outline]
        self.s.loft([base, [p + Vector((0, 0, .034)) for p in base]], sole, bones)
        # cross-sections from heel to toe: (y, half width, height)
        sections = [(.092, .042, .110), (.050, .056, .135), (-.030, .060, .128), (-.095, .060, .092), (-.150, .068, .082), (-.196, .046, .058)]
        rings = []
        for y, w, h in sections:
            half = [(-w, .028), (-w * .92, h * .72), (-w * .45, h), (w * .45, h), (w * .92, h * .72), (w, .028)]
            rings.append([Vector((cx + x * k, y * k + .01, z * k)) for x, z in half])
        self.s.loft(rings, upper, bones)
        if high:
            shaft = [ellipse((sgn * .092, .040, z), r * k, r * 1.08 * k, 8, X, Y) for z, r in ((.075, .064), (.215, .068), (.235, .072))]
            stops = [(.14, f"foot_{side}"), (.20, f"calf_{side}")]
            self.s.loft(shaft, upper, lambda p, _i: blend(p.z, stops))

    def skirt(self, rows, colours, thick=.012):
        """A closed double-walled skirt. rows: (z, half width, front y, back y) from the waist down. Below the waist it follows the thighs."""
        def bones(p, _i=0):
            drop = max(0.0, min(1.0, (1.02 - p.z) / .20))
            left = max(0.0, min(1.0, .5 + p.x / .11))
            shin = max(0.0, min(.6, (.60 - p.z) / .20))          # below the knee the hem goes part of the way with the shin
            return {"pelvis": 1.0 - drop, "thigh_l": drop * (1 - shin) * left, "thigh_r": drop * (1 - shin) * (1 - left),
                    "calf_l": drop * shin * left, "calf_r": drop * shin * (1 - left)}

        outer = [self.torso_ring(*r) for r in rows]
        inner = [self.torso_ring(z, w - thick, f + thick, b - thick) for z, w, f, b in rows]
        out_ids = [[self.s.vert(p, bones(p)) for p in ring] for ring in outer]
        # an inner vertex moves exactly as the outer one beside it, and both walls are cut along the same diagonals, so they never cross
        in_ids = [[self.s.vert(p, bones(q)) for p, q in zip(ring, twin)] for ring, twin in zip(inner, outer)]
        n = len(out_ids[0])
        for walls, paint in ((out_ids, colours), (in_ids, [colours[0]] * len(colours))):
            for i, (top, low) in enumerate(zip(walls, walls[1:])):
                for k in range(n):
                    t = (k + 1) % n
                    self.s.face((top[k], top[t], low[t]), paint[i])
                    self.s.face((top[k], low[t], low[k]), paint[i])
        for end, paint in ((0, colours[0]), (-1, colours[-1])):
            for k in range(n):
                t = (k + 1) % n
                self.s.face((out_ids[end][k], out_ids[end][t], in_ids[end][t], in_ids[end][k]), paint)

    # ---------------------------------------------------------------- the face
    def eye(self, hit, x, z, w, h, colour="black", tilt=0.0, lift=.004):
        """A six-sided eye laid on the face; tilt raises the outer end (degrees)."""
        sgn = 1 if x > 0 else -1
        ca, sa = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
        pts = []
        for u, v in ((-1, 0), (-.5, -1), (.5, -1), (1, 0), (.5, 1), (-.5, 1)):
            du, dv = u * w, v * h
            px, pz = x + sgn * (du * ca - dv * sa), z + du * sa + dv * ca
            pts.append(Vector((px, hit(px, pz, hit(x, z)) - lift, pz)))
        self.s.plate(pts, (0, lift + .012, 0), colour, HEAD)

    def bar(self, hit, x0, z0, x1, z1, thick, colour, proud=.006):
        """A brow or a mouth: a bar on the face from (x0, z0) to (x1, z1)."""
        pts = [Vector((x, hit(x, z) - proud, z)) for x, z in ((x0, z0 - thick), (x1, z1 - thick), (x1, z1 + thick), (x0, z0 + thick))]
        self.s.plate(pts, (0, proud + .012, 0), colour, HEAD)

    def nose(self, hit, h, colour, width=.024, out=.034):
        chin, tall = h["chin"], h["size"][2]
        z_top, z_low = chin + .175 * tall, chin + .100 * tall
        top = (0, hit(0, z_top) - .004, z_top)
        base = hit(0, z_low)
        tip = (0, base - out, z_low + .006)
        left, right = (width, hit(width, z_low) + .004, z_low), (-width, hit(-width, z_low) + .004, z_low)
        under = (0, base + .006, z_low - .016)
        self.s.solid([top, tip, left, right, under], [(0, 1, 2), (0, 3, 1), (1, 4, 2), (1, 3, 4), (0, 2, 4, 3)], colour, HEAD)

    def ears(self, h, colour):
        chin, tall, w = h["chin"], h["size"][2], h["size"][0]
        for sgn in (1, -1):
            x = sgn * .100 * w
            pts = [Vector((x, y, chin + z * tall)) for y, z in ((.000, .110), (.030, .120), (.050, .175), (.028, .196), (.002, .180))]
            self.s.plate(pts, (sgn * .022, .006, 0), colour, HEAD)


# ==================================================================================================== the people
def human_body(body, c):
    """Head, neck and face shared by the humans. c: chin z, size (w, d, h), skin, hair, brow, mouth."""
    h = {"chin": c.get("chin", 1.560), "size": c.get("size", (1.0, 1.0, 1.0)), "y": -.004}
    body.neck(c["skin"], c.get("neck", .050), h["chin"] + .07)
    first = body.head(HUMAN_HEAD, h, c["skin"])
    hit = body.s.surface(first)
    chin, (w, _, tall) = h["chin"], h["size"]
    for sgn in (1, -1):
        body.eye(hit, sgn * .047 * w, chin + .152 * tall, .017 * w, .0155 * tall)
        body.bar(hit, sgn * .016 * w, chin + .180 * tall, sgn * .082 * w, chin + c.get("brow_end", .186) * tall, .0070, c["brow"])
    body.nose(hit, h, c["skin"], out=c.get("nose", .032))
    body.bar(hit, -.030 * w, chin + .058 * tall, .030 * w, chin + .058 * tall, .0055, c.get("mouth", "rust"), proud=.004)
    body.ears(h, c["skin"])
    return h, first, hit


def farmer(body):
    skin = "skin_tan"
    h, _, _ = human_body(body, {"skin": skin, "brow": "hair_grey", "size": (1.05, 1.03, 1.0), "neck": .064, "nose": .040, "mouth": "hair_grey"})
    body.torso([(0.86, .110, -.070, .085, "denim"), (0.93, .172, -.130, .128, "denim"), (1.00, .160, -.135, .112, "denim"),
                (1.12, .158, -.140, .105, "denim")])
    # a heavy work shirt worn outside the jeans: a hem that flares over the hips, a belly, a yoke wide at the shoulders
    body.torso([(0.925, .192, -.158, .148, "flannel"), (0.965, .190, -.162, .146, "flannel"), (1.06, .182, -.172, .128, "flannel"),
                (1.16, .182, -.170, .122, "flannel"), (1.26, .198, -.148, .134, "flannel"), (1.36, .224, -.142, .144, "flannel"),
                (1.45, .216, -.106, .142, "flannel"), (1.51, .122, -.064, .100, "flannel"), (1.53, .066, -.048, .070, "flannel")])
    s = body.s
    hit = s.surface()
    # the button placket, the buttons, two chest pockets with flaps and the open collar
    front = [(z, hit(0.0, z)) for z in (0.935, 1.06, 1.16, 1.26, 1.36, 1.45)]
    for (z0, y0), (z1, y1) in zip(front, front[1:]):
        s.plate([(-.016, y0 - .006, z0), (.016, y0 - .006, z0), (.016, y1 - .006, z1), (-.016, y1 - .006, z1)], (0, .020, 0), "barn_red",
                blend((z0 + z1) / 2, TORSO_STOPS))
    for z in (1.00, 1.11, 1.21, 1.31):
        s.plate([(x, hit(0.0, z) - .012, zz) for x, zz in ((-.008, z - .008), (.008, z - .008), (.008, z + .008), (-.008, z + .008))], (0, .012, 0),
                "straw", blend(z, TORSO_STOPS))
    for sgn in (1, -1):
        for x0, x1, z0, z1, colour, proud in ((.050, .148, 1.230, 1.320, "flannel", .010), (.044, .154, 1.318, 1.348, "barn_red", .018)):
            s.plate([(sgn * x, hit(sgn * x, z) - proud, z) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))], (0, proud + .02, 0), colour, "spine_03")
        s.plate([(sgn * .006, -.066, 1.535), (sgn * .082, -.052, 1.548), (sgn * .104, -.126, 1.470), (sgn * .032, -.124, 1.458)],
                (0, .024, .006), "barn_red", "spine_03")
    s.plate([(-.030, hit(0, 1.45) - .004, 1.45), (.030, hit(0, 1.45) - .004, 1.45), (.0, hit(0, 1.38) - .006, 1.38)], (0, .016, 0), "skin_tan", "spine_03")
    for side, sgn in SIDES:
        body.arm(side, sgn, [(.14, .070, .070), (.195, .088, .088), (.30, .072, .074), (.445, .064, .064), (.49, .064, .064), (.62, .056, .054),
                             (.74, .034, .030)], ["flannel"] * 6)
        body.cuff(side, sgn, .712, .048, "flannel")
        body.mitten(side, sgn, skin, 1.12)
        body.leg(side, sgn, [(1.00, .006, .094, .108), (.86, .004, .110, .114), (.60, .004, .086, .088), (.53, .002, .082, .084),
                             (.46, .010, .082, .086), (.19, .032, .076, .080), (.15, .034, .086, .090)], ["denim"] * 6)
        body.shoe(side, sgn, "wood_dark", "rubber", 1.10, high=True)
    # a full beard: a layer of planes round the jaw, and the moustache under the nose
    chin, y = h["chin"], h["y"]
    rows = [(-.050, .030, -.096, -.070), (-.006, .070, -.122, -.060), (.052, .102, -.114, -.014), (.100, .110, -.068, -.012)]
    rings = []
    for dz, w, front, side_y in rows:
        outer = [(-w, side_y + .03, chin + dz), (-w * .86, side_y - .016, chin + dz), (-w * .45, front + .004, chin + dz),
                 (0, front - .004, chin + dz), (w * .45, front + .004, chin + dz), (w * .86, side_y - .016, chin + dz), (w, side_y + .03, chin + dz)]
        rings.append([Vector((x, yy + y, z)) for x, yy, z in outer] + [Vector((x * .7, side_y + .05 + y, z)) for x, _, z in outer[::-1][1:-1]])
    s.loft(rings[:3], "hair_grey", HEAD)
    for sgn in (1, -1):
        s.plate([(sgn * .060, -.092 + y, chin + .040), (sgn * .100, -.040 + y, chin + .052), (sgn * .108, -.018 + y, chin + .150),
                 (sgn * .092, -.050 + y, chin + .150)], (-sgn * .022, .012, 0), "hair_grey", HEAD)
        s.plate([(0, -.126 + y, chin + .098), (sgn * .050, -.110 + y, chin + .066), (sgn * .038, -.116 + y, chin + .052),
                 (0, -.128 + y, chin + .072)], (0, .030, 0), "hair_grey", HEAD)
    s.plate([(-.026, -.126 + y, chin + .052), (.026, -.126 + y, chin + .052), (.020, -.122 + y, chin + .066), (-.020, -.122 + y, chin + .066)],
            (0, .02, 0), "rust", HEAD)
    cap(body, h, "wood_dark", "straw")
    hair_back(body, h, "hair_grey")


def hair_back(body, h, colour):
    """Short hair below a hat: a band round the back of the head."""
    chin, y = h["chin"], h["y"]
    rings = []
    for z, w, back in ((.070, .086, .095), (.150, .112, .128), (.215, .112, .126)):
        pts = [(w, .000, z), (w * .96, back * .62, z), (w * .55, back, z), (0, back + .008, z), (-w * .55, back, z), (-w * .96, back * .62, z), (-w, 0, z)]
        rings.append([Vector((x, yy + y, chin + zz)) for x, yy, zz in pts + [(x * .7, max(yy - .05, .01), zz) for x, yy, zz in pts[::-1]]])
    body.s.loft(rings, colour, HEAD)


def cap(body, h, colour, badge):
    """A feed cap: a tall front panel over a band, and a bent peak."""
    chin, y = h["chin"], h["y"]
    rings = [[Vector((x * k, yy * k + y + dy, chin + z + (.010 if yy > 0 else 0) + (yy < -.05) * lift))
              for x, yy in ((0, -.124), (.070, -.108), (.112, -.040), (.114, .050), (.072, .116), (0, .132), (-.072, .116), (-.114, .050),
                            (-.112, -.040), (-.070, -.108))]
             for z, k, dy, lift in ((.205, 1.0, 0, 0), (.258, 1.01, 0, .010), (.310, .76, .010, .020), (.330, .34, .012, .010))]
    body.s.loft(rings, colour, HEAD)
    peak = [(-.088, -.104, .222), (-.076, -.196, .208), (-.032, -.226, .206), (.032, -.226, .206), (.076, -.196, .208), (.088, -.104, .222),
            (0, -.118, .230)]
    body.s.plate([(x, yy + y, chin + z) for x, yy, z in peak], (0, 0, -.016), colour, HEAD)
    body.s.plate([(x, -.1275 + y, chin + z) for x, z in ((-.034, .230), (.034, .230), (.026, .282), (-.026, .282))], (0, .02, 0), badge, HEAD)


def farmer_spouse(body):
    skin, hair = "skin_pale", "hair_blond"
    h, first, _ = human_body(body, {"skin": skin, "brow": hair, "size": (.99, .99, 1.0), "neck": .042, "nose": .024, "mouth": "cloth_red",
                                    "brow_end": .192})
    body.torso([(0.90, .100, -.066, .080, "cream"), (0.98, .140, -.098, .112, "cream"), (1.08, .124, -.088, .090, "wood_dark"),
                (1.14, .124, -.090, .090, "wood_dark"), (1.24, .134, -.116, .088, "wood_dark"), (1.34, .160, -.148, .100, "cream"),
                (1.43, .178, -.098, .114, "cream"), (1.49, .112, -.052, .088, skin), (1.515, .052, -.038, .060, skin)])
    for sgn in (1, -1):        # the pinafore's straps
        path = [(.066, -.128, 1.245), (.092, -.140, 1.345), (.104, -.092, 1.440), (.100, .020, 1.500), (.090, .104, 1.440), (.068, .100, 1.240)]
        body.s.loft([ellipse((sgn * x, y, z), .016, .010, 4, X, (0, .5, .5)) for x, y, z in path], "wood_dark",
                    lambda p, _i: blend(p.z, TORSO_STOPS))
    body.skirt([(1.11, .128, -.094, .094), (0.99, .180, -.150, .152), (0.76, .232, -.200, .202), (0.52, .276, -.232, .232), (0.45, .290, -.242, .244)],
               ["cream", "cream", "cream", "wood_dark"])
    for side, sgn in SIDES:
        body.arm(side, sgn, [(.14, .052, .052), (.195, .058, .058), (.245, .078, .080), (.310, .046, .046), (.452, .032, .032), (.50, .034, .034),
                             (.62, .030, .030), (.74, .023, .020)], ["cream", "cream", "cream", skin, skin, skin, skin])
        body.cuff(side, sgn, .318, .050, "wood_dark")
        body.mitten(side, sgn, skin, .94)
        body.leg(side, sgn, [(0.98, .006, .062, .070), (.86, .004, .072, .078), (.60, .004, .050, .052), (.53, .000, .046, .048),
                             (.43, .016, .054, .060), (.20, .036, .032, .034), (.12, .036, .034, .038)], [skin] * 6)
        body.shoe(side, sgn, "wood_dark", "wood_dark", .86, high=True)
    long_hair(body, h, first, hair)


def long_hair(body, h, first, colour):
    """A cap of hair over the head's own planes, a swept fringe, and a heavy fall down the back with locks in front of the shoulders."""
    chin, y = h["chin"], h["y"]
    body.s.shell(first, lambda c: c.z - chin > .220 or (c.y > y - .030 and c.z - chin > .090), colour, .018, HEAD)
    stops = [(1.47, "spine_03"), (1.62, HEAD)]
    rows = [(-.150, .070, .085, .135), (-.060, .150, .100, .185), (.030, .146, .092, .168), (.110, .128, .030, .146), (.205, .122, .010, .134)]
    rings = []
    for z, w, inner, back in rows:
        pts = [(w, inner - .045), (w * .97, inner + .010), (w * .60, back), (.0, back - .012), (-w * .60, back), (-w * .97, inner + .010), (-w, inner - .045),
               (-w * .72, inner - .012), (-w * .30, inner), (w * .30, inner), (w * .72, inner - .012)]
        rings.append([Vector((x, yy + y, chin + z)) for x, yy in pts])
    body.s.loft(rings, colour, lambda p, _i: blend(p.z, stops))
    for sgn in (1, -1):
        lock = [(.112, -.010, .210, .028), (.130, -.010, .110, .026), (.134, -.022, .010, .030), (.138, -.058, -.070, .026), (.112, -.098, -.150, .006)]
        body.s.loft([ellipse((sgn * x, yy + y, chin + z), r, r * .8, 5, X, Y) for x, yy, z, r in lock], colour,
                    lambda p, _i: blend(p.z, stops))
    # the fringe: swept from a parting on the left
    for pts in ([(.040, -.132, .268), (-.096, -.112, .232), (-.110, -.070, .190), (-.040, -.135, .226)],
                [(.040, -.132, .268), (.100, -.104, .238), (.114, -.064, .196), (.070, -.128, .238)]):
        body.s.plate([(x, yy + y, chin + z) for x, yy, z in pts], (0, .030, .006), colour, HEAD)


def grey(body):
    skin = "alien_grey"
    h = {"chin": 1.545, "size": (1.0, 1.0, 1.0), "y": -.010}
    body.neck(skin, .030, 1.61)
    first = body.head(GREY_HEAD, h, skin)
    hit = body.s.surface(first)
    for sgn in (1, -1):
        body.eye(hit, sgn * .074, 1.545 + .158, .066, .038, tilt=34, lift=.007)
        body.eye(hit, sgn * .092, 1.545 + .182, .012, .009, "paint_white", tilt=34, lift=.011)
        body.eye(hit, sgn * .012, 1.545 + .078, .004, .007, lift=.003)
    body.bar(hit, -.020, 1.545 + .040, .020, 1.545 + .040, .0030, "black", proud=.003)
    body.torso([(0.88, .050, -.030, .050, skin), (0.95, .098, -.052, .076, skin), (1.07, .064, -.038, .052, skin), (1.19, .086, -.074, .056, skin),
                (1.33, .122, -.092, .086, skin), (1.43, .156, -.052, .098, skin), (1.49, .070, -.028, .066, skin), (1.51, .032, -.024, .040, skin)])
    for side, sgn in SIDES:
        body.arm(side, sgn, [(.10, .024, .024), (.195, .031, .031), (.27, .022, .022), (.44, .018, .018), (.468, .030, .030), (.50, .020, .020),
                             (.62, .024, .022), (.74, .016, .014)], [skin] * 7)
        long_fingers(body, side, sgn, skin, ((.028, .150, .016), (.064, .175, .016), (.100, .140, .015)))
        body.leg(side, sgn, [(0.97, .006, .040, .046), (.88, .004, .050, .052), (.57, .000, .027, .028), (.53, -.010, .036, .038),
                             (.49, .004, .028, .030), (.30, .030, .030, .034), (.10, .038, .018, .020)], [skin] * 6)
        flat_foot(body, side, sgn, skin)


def long_fingers(body, side, sgn, colour, fingers, claw=None):
    """A narrow palm, long separate fingers with swollen tips (or claws) and a thumb. fingers: (y, length, half thickness)."""
    bone = f"hand_{side}"
    mid = sum(f[0] for f in fingers) / len(fingers)
    thick = fingers[0][2]
    rings = [ellipse((sgn * x, y, 1.441), ry, rz, 6, Y, Z, turn=0) for x, y, ry, rz in ((.728, .065, .018, .015), (.800, mid, .052, thick * 1.15))]
    body.s.loft(rings, colour, bone)
    for y, length, r in fingers:
        splay = (y - mid) * .55
        prof = [(0, 0, r, 0), (.55, .5, r * .66, -.004), (.82, .8, r * 1.05 if claw is None else r * .8, -.016), (1.0, 1.0, r * .35, -.034)]
        rings = [ellipse((sgn * (.790 + length * f), y + splay * g, 1.441 + drop), w, w, 5, Y, Z) for f, g, w, drop in prof]
        bands = [colour, colour, claw or colour]
        body.s.loft(rings, lambda band, _s, c=bands: c[band], bone)
    thumb = [(.750, .050, 1.436, thick * 1.1), (.800, .006, 1.420, thick * .8), (.850, -.006, 1.404, thick * .3)]
    body.s.loft([ellipse((sgn * x, y, z), r, r, 5, Y, Z) for x, y, z, r in thumb], colour, bone)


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
    skin, pale = "leaf_dark", "mould"
    h = {"chin": 1.548, "size": (1.04, 1.0, 1.06), "y": -.020}
    body.s.loft([ellipse((0, .030, 1.42), .100, .094, 8, X, Y), ellipse((0, .000, 1.545), .072, .082, 8, X, Y),
                 ellipse((0, -.020, 1.66), .066, .070, 8, X, Y)], skin, lambda p, _i: blend(p.z, [(1.46, "spine_03"), (1.54, "neck_01"), (1.62, HEAD)]))
    first = body.head(REPTILE_HEAD, h, skin)
    hit = body.s.surface(first)
    s, chin, y = body.s, h["chin"], h["y"]
    for sgn in (1, -1):
        body.eye(hit, sgn * .068, chin + .152, .026, .014, "paint_yellow", tilt=18, lift=.006)
        body.eye(hit, sgn * .068, chin + .152, .005, .013, lift=.010)
        body.bar(hit, sgn * .026, chin + .178, sgn * .112, chin + .204, .012, pale, proud=.014)
        s.plate([(sgn * x, yy + y, chin + z) for x, yy, z in ((.022, -.238, .116), (.010, -.232, .116), (.016, -.226, .130))], (0, .012, .002), "black", HEAD)
        # the mouth's dark line down the jaw, and the teeth along it
        line = [(.038, -.236), (.060, -.130), (.108, -.040)]
        for (x0, y0), (x1, y1) in zip(line, line[1:]):
            s.plate([(sgn * x0, y0 + y, chin + .058), (sgn * x1, y1 + y, chin + .058), (sgn * x1, y1 + y, chin + .072), (sgn * x0, y0 + y, chin + .072)],
                    (-sgn * .012, .006, 0), "black", HEAD)
        for f in (.08, .42, .76):
            x, yy = .041 + .018 * f, -.228 + .100 * f
            s.solid([(sgn * x, yy + y - .012, chin + .060), (sgn * x, yy + y + .012, chin + .060), (sgn * (x + .004), yy + y, chin + .034),
                     (sgn * (x - .014), yy + y, chin + .060)], [(0, 1, 2), (1, 3, 2), (3, 0, 2), (0, 3, 1)], "horn_cream", HEAD)
    crest(body, h, pale)
    body.torso([(0.86, .110, -.070, .090, skin), (0.95, .172, -.110, .132, skin), (1.06, .146, -.102, .112, skin), (1.18, .172, -.140, .120, skin),
                (1.30, .235, -.162, .158, skin), (1.42, .268, -.138, .180, skin), (1.51, .170, -.080, .160, skin), (1.55, .070, -.040, .100, skin)])
    belly = [(1.445, .118, -.158), (1.345, .132, -.176), (1.255, .110, -.172), (1.170, .092, -.156), (1.085, .086, -.122), (.995, .088, -.124)]
    for (z0, w0, f0), (z1, w1, f1) in zip(belly, belly[1:]):
        pts = [(-w1, f1 + .022, z1 + .006), (0, f1 - .006, z1 + .006), (w1, f1 + .022, z1 + .006), (w0, f0 + .018, z0 - .006), (0, f0 - .010, z0 - .006),
               (-w0, f0 + .018, z0 - .006)]
        s.plate(pts, (0, .050, 0), pale, blend((z0 + z1) / 2, TORSO_STOPS))
    tail(body, skin, pale)
    for side, sgn in SIDES:
        body.arm(side, sgn, [(.15, .090, .090), (.21, .108, .106), (.34, .072, .074), (.452, .052, .052), (.50, .060, .062), (.60, .066, .064),
                             (.74, .036, .032)], [skin] * 6)
        long_fingers(body, side, sgn, skin, ((.026, .120, .021), (.066, .135, .021), (.106, .110, .020)), claw="horn_cream")
        body.leg(side, sgn, [(1.00, .012, .086, .100), (.84, -.012, .112, .128), (.60, -.040, .066, .072), (.50, -.030, .060, .072),
                             (.36, .050, .052, .064), (.22, .105, .038, .042), (.07, .030, .040, .044)], [skin] * 6)
        claw_foot(body, side, sgn, skin, "horn_cream")


def crest(body, h, colour):
    """A row of backswept blades from the brow to the neck."""
    chin, y = h["chin"], h["y"]
    for yy, z, size in ((-.060, .204, .044), (.000, .228, .076), (.060, .208, .082), (.100, .160, .062), (.104, .092, .044)):
        pts = [(0, yy + y - .030, chin + z), (0, yy + y + .030, chin + z - .004), (0, yy + y + size * 1.1, chin + z + size * .75)]
        body.s.plate([(.010, p[1], p[2]) for p in pts], (-.020, 0, 0), colour, HEAD)


def tail(body, colour, pale):
    """A heavy tail from the back of the hips down to near the floor, its ridge of blades on top."""
    prof = [(.070, 1.000, .095, .085), (.220, .860, .078, .074), (.390, .660, .058, .056), (.560, .515, .040, .040), (.720, .475, .026, .026),
            (.880, .520, .010, .010)]
    body.s.loft([ellipse((0, y, z), rx, rz, 8, X, (0, .5, .85)) for y, z, rx, rz in prof], colour, "pelvis")
    for (y0, z0, _, r0), (y1, z1, _, _) in zip(prof[:4], prof[1:5]):
        ym, zm = (y0 + y1) / 2, (z0 + z1) / 2
        pts = [(.008, ym - .050, zm + r0 * .70), (.008, ym + .050, zm + r0 * .1), (.008, ym + .075, zm + r0 * 1.45)]
        body.s.plate(pts, (-.016, 0, 0), pale, "pelvis")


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


# key: (id, manifest height in metres, builder, head size)
CAST = {
    "farmer": ("GP_Farmer_01", 1.931, farmer, 1.17),
    "farmer_spouse": ("GP_FarmerSpouse_01", 1.690, farmer_spouse, 1.16),
    "grey": ("GP_Grey_01", 1.402, grey, 1.0),
    "reptilian": ("GP_Reptilian_01", 2.012, reptilian, 1.26),
}


def key_clip(rig, name, pose, frames):
    """Key one of the shared clips on this rig (as tools/build_site_assets.py does)."""
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="POSE")
    gp_clips.reset(rig)
    gp_clips.REST_LOW = gp_clips.lowest_foot(rig)
    action = bpy.data.actions.new(f"{rig.name}:{name}")
    rig.animation_data_create()
    rig.animation_data.action = action
    for frame in range(1, frames + 2):
        gp_clips.reset(rig)
        pose(rig, ((frame - 1) % frames) / frames)
        for pb in rig.pose.bones:
            pb.keyframe_insert("rotation_quaternion", frame=frame)
            if pb.name == "pelvis":
                pb.keyframe_insert("location", frame=frame)
    gp_clips.reset(rig)
    bpy.ops.object.mode_set(mode="OBJECT")
    common.stash_clip(rig, action, name, fps=gp_clips.FPS)


def build(key):
    """Build, rig, animate and export one person; returns the triangle count."""
    pid, height, make, head_size = CAST[key]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    common.configure(reset=True, out=str(ROOT / "out"), glb=str(ROOT / "out" / "fresh"), formats="glb", only={pid})
    coll = common.fresh_collection(pid)
    rig = humanoid_rig.build(f"{pid}_Rig", coll)
    body = Body()
    make(body)
    body.s.grow_head(head_size)
    mesh = body.s.make(pid, coll)
    quadruped_rig.bind(mesh, rig)
    top = max(v.co.z for v in mesh.data.vertices)
    low = min(v.co.z for v in mesh.data.vertices)
    scale = height / (top - low)
    rig.scale = (scale, scale, scale)
    for clip in ("Idle", "Walk", "Run", "Sit"):
        key_clip(rig, clip, *gp_clips.CLIPS[clip])
    common.export_glb(coll, pid)
    mesh.data.calc_loop_triangles()
    tris = len(mesh.data.loop_triangles)
    print(f"BUILT {pid} tris={tris} low={low:.4f} height={height} scale={scale:.3f}")
    return tris


if __name__ == "__main__":
    for name in (sys.argv[1].split(",") if len(sys.argv) > 1 else CAST):
        build(name)
