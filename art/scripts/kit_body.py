"""The base bodies of the people kit: smooth shop-mannequin forms on the one human skeleton, without anatomical detail. Every base and build is the same
topology with other numbers, so a piece written against these measurements fits all of them.

A body is made after its pieces are known: each piece says which stretch of which part it covers, and the body leaves those bands out (keeping a short
overlap under each open edge), so no skin can show through cloth and no hidden skin is exported."""

from mathutils import Vector

import builds
from fresh_mesh import blend, ellipse
from fresh_people import Body, HEAD, TORSO_STOPS, X, Y, Z

TORSO, ARM, LEG, NECK, FOOT = "torso", "arm", "leg", "neck", "foot"
OVERLAP = .015                 # how far the skin goes on under the open edge of a piece
PELVIS, SPINE_TOP = "pelvis", "spine_03"

# head rings: (z above the chin, [seven (x, y, dz)] from the front centre to the back centre). The brow stands out only a little, so no shadow hides the eyes.
FACE_HEAD = [
    (0.000, [(0, -.092, 0), (.032, -.088, 0), (.058, -.052, .018), (.080, -.006, .045), (.068, .036, .060), (.038, .058, .062), (0, .064, .062)]),
    (0.060, [(0, -.103, 0), (.036, -.099, 0), (.072, -.068, 0), (.096, -.012, 0), (.090, .046, 0), (.052, .084, 0), (0, .092, 0)]),
    (0.108, [(0, -.106, 0), (.038, -.101, 0), (.084, -.074, 0), (.102, -.012, 0), (.100, .052, 0), (.060, .100, 0), (0, .110, 0)]),
    (0.152, [(0, -.104, 0), (.040, -.100, 0), (.080, -.082, 0), (.100, -.014, 0), (.104, .056, 0), (.064, .106, 0), (0, .118, 0)]),
    (0.190, [(0, -.110, 0), (.042, -.108, 0), (.086, -.088, 0), (.103, -.022, 0), (.106, .056, 0), (.064, .108, 0), (0, .120, 0)]),
    (0.240, [(0, -.102, 0), (.040, -.100, 0), (.076, -.080, 0), (.096, -.018, 0), (.098, .052, 0), (.060, .098, 0), (0, .110, 0)]),
    (0.278, [(0, -.062, 0), (.030, -.060, 0), (.052, -.048, 0), (.068, -.008, 0), (.068, .040, 0), (.040, .068, 0), (0, .076, 0)]),
]

# torso: z, half width, front y, back y. Rows: crotch, hips, waist, ribs, chest, shoulders, neck base, neck root
TORSOS = {
    "man": [(.86, .105, -.062, .082), (.94, .160, -.102, .122), (1.07, .134, -.092, .092), (1.20, .166, -.122, .106), (1.33, .204, -.136, .130),
            (1.43, .212, -.100, .136), (1.505, .100, -.058, .088), (1.53, .060, -.046, .066)],
    "woman": [(.86, .100, -.058, .080), (.94, .166, -.096, .122), (1.07, .108, -.078, .078), (1.20, .126, -.102, .086), (1.33, .158, -.144, .100),
              (1.43, .172, -.092, .110), (1.505, .078, -.046, .074), (1.53, .048, -.036, .056)],
    "kid": [(.86, .096, -.064, .080), (.94, .134, -.098, .106), (1.07, .124, -.096, .092), (1.20, .130, -.098, .092), (1.33, .146, -.100, .100),
            (1.43, .162, -.084, .104), (1.505, .080, -.050, .074), (1.53, .048, -.038, .056)],
}
TORSOS["elder"] = [(z, w * .95, f, b + .006) for z, w, f, b in TORSOS["man"]]
FACTOR_Z = (.94, 1.07, 1.20, 1.33, 1.43, 1.505)      # where the six build factors of builds.json apply
# arm: |x|, radius. leg: z, centre y, radius x, radius y
ARMS = {"man": [(.13, .058), (.195, .072), (.29, .056), (.42, .042), (.47, .042), (.54, .050), (.64, .038), (.74, .026)],
        "woman": [(.13, .046), (.195, .054), (.29, .040), (.42, .030), (.47, .031), (.54, .036), (.64, .028), (.74, .021)],
        "kid": [(.13, .046), (.195, .056), (.29, .044), (.42, .035), (.47, .036), (.54, .040), (.64, .033), (.74, .025)]}
ARMS["elder"] = ARMS["man"]
LEGS = {"man": [(.98, .006, .072, .086), (.88, .004, .088, .096), (.74, .004, .072, .078), (.57, .002, .052, .056), (.53, .000, .050, .056),
                (.49, .006, .050, .054), (.39, .020, .062, .068), (.27, .030, .046, .050), (.16, .034, .036, .040), (.10, .036, .038, .042)],
        "woman": [(.98, .006, .064, .076), (.88, .004, .084, .092), (.74, .004, .064, .070), (.57, .002, .044, .048), (.53, .000, .042, .046),
                  (.49, .008, .042, .046), (.39, .022, .052, .058), (.27, .032, .036, .040), (.16, .034, .029, .032), (.10, .036, .031, .035)]}
LEGS["elder"] = LEGS["kid"] = LEGS["man"]
HEAD_SIZE = {"man": 1.17, "woman": 1.16, "elder": 1.16, "kid": 1.40}
STOOP = {"elder": .035}
ARM_STOPS = ((.15, SPINE_TOP), (.19, "upperarm_{}"), (.425, "upperarm_{}"), (.51, "lowerarm_{}"))
LEG_STOPS = ((.14, "foot_{}"), (.20, "calf_{}"), (.485, "calf_{}"), (.580, "thigh_{}"), (.90, "thigh_{}"), (1.02, PELVIS))


def interpolate(value, rows):
    """The columns of rows [(key, a, b, ...)] (rising keys) at value; held at the ends."""
    if value <= rows[0][0]:
        return rows[0][1:]
    for low, high in zip(rows, rows[1:]):
        if value <= high[0]:
            t = (value - low[0]) / (high[0] - low[0])
            return tuple(a + (b - a) * t for a, b in zip(low[1:], high[1:]))
    return rows[-1][1:]


class Figure(Body):
    """A base body being dressed: its measurements (base and build), the ring functions pieces are cut from, and the face."""

    def __init__(self, base, mf, pieces):
        super().__init__()
        self.base = base
        self.factor = builds.region(mf)
        self.pieces = pieces
        self.stoop = STOOP.get(base, 0.0)

    # ------------------------------------------------------------ measurements
    def lean(self, z):
        """How far forward (-y) an older back has come at height z."""
        return -self.stoop * max(0.0, min(1.0, (z - 1.05) / .45))

    def torso_at(self, z):
        """(half width, front y, back y) of the skin at height z."""
        w, front, back = interpolate(z, TORSOS[self.base])
        wide = interpolate(z, list(zip(FACTOR_Z, self.factor["torsoWidth"])))[0]
        deep = interpolate(z, list(zip(FACTOR_Z, self.factor["torsoDepth"])))[0]
        belly = interpolate(z, list(zip(FACTOR_Z, self.factor["belly"])))[0]
        mid = (front + back) / 2
        lean = self.lean(z)
        return w * wide, mid + (front - mid) * deep + belly + lean, mid + (back - mid) * deep + lean

    def torso_skin(self, z, ease=0.0):
        w, front, back = self.torso_at(z)
        return self.torso_ring(z, w + ease, front - ease, back + ease)

    def arm_radius(self, x):
        key = "upperArm" if x < .47 else "forearm"
        grow = self.factor[key] if x > .2 else 1.0
        return interpolate(x, ARMS[self.base])[0] * grow

    def arm_skin(self, sgn, x, ease=0.0):
        r = self.arm_radius(x) + ease
        return ellipse((sgn * x, .067, 1.441), r, r, 8, Y, Z)

    def leg_at(self, z):
        """(centre y, radius x, radius y) of the leg at height z."""
        cy, rx, ry = interpolate(z, [(row[0], *row[1:]) for row in reversed(LEGS[self.base])])
        grow = self.factor["thigh" if z > .55 else "calf"]
        return cy, rx * grow, ry * grow

    def leg_x(self):
        return .092 * self.factor["hipSpread"]

    def leg_skin(self, sgn, z, ease=0.0):
        cy, rx, ry = self.leg_at(z)
        return ellipse((sgn * self.leg_x(), cy, z), rx + ease, ry + ease, 8, X, Y)

    # ------------------------------------------------------------ weights: a piece vertex moves as the skin under it
    def torso_weights(self, p, _i=0):
        return blend(p.z, TORSO_STOPS)

    def arm_weights(self, side):
        stops = [(x, bone.format(side)) for x, bone in ARM_STOPS]
        return lambda p, _i=0: blend(abs(p.x), stops)

    def leg_weights(self, side):
        stops = [(z, bone.format(side)) for z, bone in LEG_STOPS]
        return lambda p, _i=0: blend(p.z, stops)

    # ------------------------------------------------------------ the skin itself
    def covered(self, part):
        """The stretches of a part that pieces cover, overlapping ones joined."""
        spans = sorted((lo, hi) for piece in self.pieces for name, lo, hi in piece.covers if name == part)
        joined = []
        for lo, hi in spans:
            if joined and lo <= joined[-1][1]:
                joined[-1][1] = max(joined[-1][1], hi)
            else:
                joined.append([lo, hi])
        return joined

    def bare(self, part, samples):
        """The runs of ring positions of a part whose skin is exported."""
        spans = [(lo + OVERLAP, hi - OVERLAP) for lo, hi in self.covered(part)]
        low, high = min(samples), max(samples)
        cuts = sorted(set(samples) | {v for span in spans for v in span if low < v < high})
        runs, run = [], []
        for a, b in zip(cuts, cuts[1:]):
            if any(lo - 1e-6 <= a and b <= hi + 1e-6 for lo, hi in spans):
                if run:
                    runs.append(run)
                run = []
            else:
                run = [*run, b] if run else [a, b]
        return runs + [run] if run else runs

    def skin_body(self, skin, chin):
        """Torso, neck, arms, hands, legs and feet, less what the pieces cover."""
        for run in self.bare(TORSO, [row[0] for row in TORSOS[self.base]]):
            self.s.loft([self.torso_skin(z) for z in run], skin, self.torso_weights)
        r = .050 * self.factor["neck"] * (.86 if self.base == "woman" else 1.0)
        neck_stops = [(1.46, SPINE_TOP), (1.53, "neck_01"), (1.60, HEAD)]
        for run in self.bare(NECK, [1.44, 1.52, chin + .05]):
            rings = [ellipse((0, self.lean(z) + .002, z), r, r, 8, X, Y) for z in run]
            self.s.loft(rings, skin, lambda p, _i: blend(p.z, neck_stops))
        for side, sgn in (("l", 1), ("r", -1)):
            for run in self.bare(ARM, [row[0] for row in ARMS[self.base]]):
                self.s.loft([self.arm_skin(sgn, x) for x in run], skin, self.arm_weights(side))
            for run in self.bare(LEG, [row[0] for row in LEGS[self.base]]):
                self.s.loft([self.leg_skin(sgn, z) for z in run], skin, self.leg_weights(side))
            self.mitten(side, sgn, skin)
            if not self.covered(FOOT):
                self.bare_foot(side, sgn, skin)

    def mitten(self, side, sgn, colour):
        """A mitten hand: the four fingers as one curled block, the thumb apart from it."""
        bone = f"hand_{side}"
        k = self.factor["forearm"] * (.92 if self.base == "woman" else 1.08)
        prof = [(.722, .065, 1.441, .026, .022), (.775, .064, 1.441, .049, .029), (.825, .064, 1.438, .052, .025),
                (.872, .066, 1.428, .046, .019), (.908, .068, 1.412, .032, .012)]
        rings = [ellipse((sgn * (.739 + (x - .739) * k), y, z), ry * k, rz * k, 6, Y, Z, power=.7, turn=0) for x, y, z, ry, rz in prof]
        self.s.loft(rings, colour, bone)
        thumb = [(.755, .040, 1.434, .021), (.800, .004, 1.420, .017), (.838, -.008, 1.408, .010)]
        rings = [ellipse((sgn * (.739 + (x - .739) * k), .065 + (y - .065) * k, z), r * k, r * k, 4, Y, Z) for x, y, z, r in thumb]
        self.s.loft(rings, colour, bone)

    def bare_foot(self, side, sgn, colour):
        cx = sgn * self.leg_x()
        sections = [(.080, .030, .070), (.020, .042, .120), (-.070, .050, .066), (-.140, .040, .034)]
        rings = [[Vector((cx + x, y, z)) for x, z in ((-w, 0), (-w * .8, h * .7), (0, h), (w * .8, h * .7), (w, 0))] for y, w, h in sections]
        self.s.loft(rings, colour, lambda p, _i: blend(-p.y, [(.085, f"foot_{side}"), (.135, f"ball_{side}")]))

    # ------------------------------------------------------------ head and face
    def face(self, look):
        """The head with its face. look: skin, brow, mouth (swatch names). Returns what head pieces need."""
        chin = 1.560
        head = {"chin": chin, "size": (self.factor["face"] * (.98 if self.base == "woman" else 1.02), 1.0, 1.0), "y": -.004 + self.lean(1.6)}
        first = self.head(FACE_HEAD, head, look["skin"])
        hit = self.s.surface(first)
        w = head["size"][0]
        big = 1.08 if self.base in ("woman", "kid") else 1.0
        for sgn in (1, -1):
            x, z = sgn * .046 * w, chin + .150
            self.eye(hit, x, z, .024 * big, .020 * big, "paint_white", lift=.005)
            self.eye(hit, x - sgn * .002, z - .002, .012 * big, .015 * big, lift=.009)
            self.eye(hit, x + .003, z + .005, .0045, .0045, "paint_white", lift=.012)
            self.bar(hit, sgn * .022 * w, chin + .192, sgn * .050 * w, chin + .202, .0045, look["brow"])
            self.bar(hit, sgn * .050 * w, chin + .202, sgn * .076 * w, chin + .194, .0040, look["brow"])
        self.nose(hit, head, look["skin"])
        smile = [(-.032, .066), (-.014, .055), (.014, .055), (.032, .066)]
        for (x0, z0), (x1, z1) in zip(smile, smile[1:]):
            self.bar(hit, x0 * w, chin + z0, x1 * w, chin + z1, .0042, look["mouth"], proud=.004)
        self.ears(head, look["skin"])
        head["first"], head["hit"] = first, hit
        return head

    def nose(self, hit, head, colour):
        chin = head["chin"]
        out, width = (.026, .019) if self.base in ("woman", "kid") else (.034, .024)
        z_top, z_low = chin + .165, chin + .098
        top = (0, hit(0, z_top) - .002, z_top)
        base = hit(0, z_low)
        tip = (0, base - out, z_low + .006)
        left, right = (width, hit(width, z_low) + .004, z_low), (-width, hit(-width, z_low) + .004, z_low)
        under = (0, base + .006, z_low - .014)
        self.s.solid([top, tip, left, right, under], [(0, 1, 2), (0, 3, 1), (1, 4, 2), (1, 3, 4), (0, 2, 4, 3)], colour, HEAD)

    def ears(self, head, colour):
        chin, w, y0 = head["chin"], head["size"][0], head["y"]
        for sgn in (1, -1):
            pts = [Vector((sgn * .100 * w, y + y0, chin + z)) for y, z in ((.000, .105), (.030, .115), (.050, .170), (.028, .192), (.002, .176))]
            self.s.plate(pts, (sgn * .022, .006, 0), colour, HEAD)
