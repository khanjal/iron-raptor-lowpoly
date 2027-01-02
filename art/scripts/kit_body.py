"""The base bodies of the people kit: smooth shop-mannequin forms on the one human skeleton, without anatomical detail. Every base and build is the same
topology with other numbers, so a piece written against these measurements fits all of them.

A body is made after its pieces are known: each piece says which stretch of which part it covers, and the body leaves those bands out (keeping a short
overlap under each open edge), so no skin can show through cloth and no hidden skin is exported."""

import math

from mathutils import Vector
from mathutils.bvhtree import BVHTree

import builds
from fresh_mesh import blend, ellipse, leg_round
from fresh_people import Body, HEAD, TORSO_STOPS, X, Y, Z
from kit_hands import hand
import people_lids

TORSO, ARM, LEG, NECK, FOOT, HAND = "torso", "arm", "leg", "neck", "foot", "hand"
OVERLAP = .015                 # how far the skin goes on under the open edge of a piece
PELVIS, SPINE_TOP = "pelvis", "spine_03"
# swatches of the face that no clothes use, so that repainting clothes never repaints an eye
WHITE, PUPIL = "label_white", "shadow"
# what makes one face unlike another, as factors (tilt: metres the outer end of a brow rises)
FACE = {"width": 1.0, "eyes": 1.0, "apart": 1.0, "brow": 1.0, "tilt": 0.0, "nose": 1.0, "mouth": 1.0, "smile": 1.0}

# every person's eyes, as a factor about each eye's own centre: white, iris, catch light and both lids with their line, and how far the eye slides;
# the brows come down with the upper lid, so the skin between them stays the same
EYE_SIZE = 0.8

# head rings: (z above the chin, [seven (x, y, dz)] from the front centre to the back centre). The brow stands out only a little, so no shadow hides the eyes.
FACE_HEAD = [
    (0.000, [(0, -.076, .006), (.030, -.073, .008), (.058, -.048, .024), (.080, -.004, .050), (.068, .034, .060), (.038, .056, .062), (0, .064, .062)]),
    (0.060, [(0, -.103, 0), (.036, -.099, 0), (.072, -.068, 0), (.096, -.012, 0), (.086, .038, 0), (.047, .063, 0), (0, .068, 0)]),
    (0.108, [(0, -.106, 0), (.038, -.101, 0), (.084, -.074, 0), (.102, -.012, 0), (.100, .052, 0), (.058, .092, 0), (0, .100, 0)]),
    (0.152, [(0, -.104, 0), (.040, -.100, 0), (.080, -.082, 0), (.100, -.014, 0), (.104, .056, 0), (.064, .106, 0), (0, .118, 0)]),
    (0.190, [(0, -.110, 0), (.042, -.108, 0), (.086, -.088, 0), (.103, -.022, 0), (.106, .056, 0), (.064, .108, 0), (0, .120, 0)]),
    (0.240, [(0, -.102, 0), (.040, -.100, 0), (.076, -.080, 0), (.096, -.018, 0), (.098, .052, 0), (.060, .098, 0), (0, .110, 0)]),
    (0.278, [(0, -.062, 0), (.030, -.060, 0), (.052, -.048, 0), (.068, -.008, 0), (.068, .040, 0), (.040, .068, 0), (0, .076, 0)]),
]

# torso: z, half width, front y, back y. Rows: crotch, hips, waist, ribs, chest, shoulders, neck base, neck root
TORSOS = {
    "man": [(.86, .105, -.062, .082), (.94, .154, -.100, .120), (1.07, .158, -.096, .096), (1.20, .180, -.124, .110), (1.33, .192, -.138, .132),
            (1.43, .188, -.100, .138), (1.505, .100, -.058, .088), (1.53, .060, -.046, .066)],
    "woman": [(.86, .100, -.058, .080), (.94, .166, -.096, .122), (1.07, .108, -.078, .078), (1.20, .126, -.102, .086), (1.33, .158, -.144, .100),
              (1.43, .172, -.092, .110), (1.505, .078, -.046, .074), (1.53, .048, -.036, .056)],
    "kid": [(.86, .096, -.064, .080), (.94, .134, -.098, .106), (1.07, .124, -.096, .092), (1.20, .130, -.098, .092), (1.33, .146, -.100, .100),
            (1.43, .162, -.084, .104), (1.505, .080, -.050, .074), (1.53, .048, -.038, .056)],
}
# an older body, by shape alone: narrow dropped shoulders, a rounded upper back, a sunken chest and a soft belly
TORSOS["elder"] = [(.86, .105, -.062, .082), (.94, .160, -.108, .122), (1.07, .160, -.136, .096), (1.20, .154, -.120, .140), (1.33, .162, -.096, .196),
                   (1.40, .172, -.070, .200), (1.47, .112, -.052, .150), (1.53, .054, -.044, .074)]
# the shoulder: the torso's side has a hole between these heights, and the arm grows out of its very edge, so the two are one surface
HIP, HIP_TOP, HIP_GIRTH = .91, 1.04, .80        # the hip ring, where its swell ends, and the thigh it must hold
THIGH, CROTCH = .80, .845                       # the first ring of a leg below the hips, and the lowest point between the two
ARMHOLE = (1.33, 1.43, 1.505)
SIDE_COLUMNS = (2, 3, 4, 8, 9, 10)       # of the twelve points of a torso ring
SHOULDER_LIFT = .016                     # how much higher the sides of the top rings stand: the slope from the neck to the arm
# the arm rings from the shoulder out: x, and for the deltoid (radius y, up, down) as factors of the upper arm's radius
DELTOID = {.215: (1.10, .90, 1.08), .255: (1.04, .94, 1.02)}
SOCK = "rubber"                          # the swatch of a sock showing above a low shoe
ARM_STATIONS = (.215, .255, .29, .42, .47, .54, .64, .74)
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
HEAD_PIVOT = Vector((0.0, 0.0, 1.56))      # the head is grown about this point (fresh_mesh.Skin.grow_head)
HEAD_SIZE = {"man": 1.17, "woman": 1.16, "elder": 1.16, "kid": 1.55}
STOOP = {"elder": .075}
SLUMP = {"elder": .032}                 # how far an older head has sunk into its shoulders
ARM_THICK = {"man": 1.10, "woman": 1.14, "elder": .90, "kid": 1.16}     # on the radii of the tables above
LEG_THICK = {"man": 1.08, "woman": 1.08, "elder": .88, "kid": 1.14}
# how much further than builds.json the kit goes from the average build, so the three read apart as black outlines
CONTRAST = {"torsoWidth": 1.7, "torsoDepth": 1.6, "belly": 1.6, "thigh": 1.7, "calf": 1.7, "upperArm": 1.8, "forearm": 1.6, "neck": 1.7, "hipSpread": 1.4}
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


def contrasted(region, straight):
    """builds.json's factors with their distance from 1 (the belly: from 0) stretched by CONTRAST. straight: the waist is never narrower than the
    line from hips to ribs, as a man's is not."""
    out = dict(region)
    for name, k in CONTRAST.items():
        home = 0.0 if name == "belly" else 1.0
        value = region[name]
        out[name] = [home + (v - home) * k for v in value] if isinstance(value, list) else home + (value - home) * k
    if straight:
        width = out["torsoWidth"]
        out["torsoWidth"] = [width[0], max(width[1], (width[0] + width[2]) / 2), *width[2:]]
    return out


def opened(ring, gap, z):
    """A ring of the torso with the two edges of a front that hangs open: places 12 and 13, in front of its middle point."""
    gap = min(gap, ring[1].x * .9)
    y = ring[0].y + (ring[1].y - ring[0].y) * gap / ring[1].x
    return [*ring, Vector((gap, y, z)), Vector((-gap, y, z))]

class Figure(Body):
    """A base body being dressed: its measurements (base and build), the ring functions pieces are cut from, and the face."""

    draws_hand = staticmethod(hand)          # (kit_hands_fine.hand for a body seen close by)

    def __init__(self, base, mf, pieces):
        super().__init__()
        self.base = base
        self.factor = contrasted(builds.region(mf), base != "woman")
        self.pieces = pieces
        self.stoop = STOOP.get(base, 0.0)
        self.arm_ends = {}                   # the last ring of each bare arm, for a hand that grows out of it

    # ------------------------------------------------------------ measurements
    def lean(self, z):
        """How far forward (-y) an older back has come at height z."""
        return -self.stoop * max(0.0, min(1.0, (z - 1.05) / .45))

    def chin(self):
        return 1.560 - SLUMP.get(self.base, 0.0)

    def torso_at(self, z):
        """(half width, front y, back y) of the skin at height z."""
        w, front, back = interpolate(z, TORSOS[self.base])
        wide = interpolate(z, list(zip(FACTOR_Z, self.factor["torsoWidth"])))[0]
        deep = interpolate(z, list(zip(FACTOR_Z, self.factor["torsoDepth"])))[0]
        belly = interpolate(z, list(zip(FACTOR_Z, self.factor["belly"])))[0]
        mid = (front + back) / 2
        lean = self.lean(z)
        if z < HIP_TOP:                             # the hips are the widest of the lower body: the thighs grow out of them without a step
            hips = self.leg_x() + self.leg_at(HIP_GIRTH)[1]
            return max(w * wide, interpolate(z, [(.86, hips * .96), (.92, hips), (HIP_TOP, 0.0)])[0]), \
                mid + (front - mid) * deep + belly + lean, mid + (back - mid) * deep + lean
        return w * wide, mid + (front - mid) * deep + belly + lean, mid + (back - mid) * deep + lean

    def torso_skin(self, z, ease=0.0):
        w, front, back = self.torso_at(z)
        near = max(0.0, min(1.0, (z - 1.505) / .025))             # at the neck root a garment hugs the neck, however loose below
        r, mid = self.neck_radius(), self.lean(z) + .003
        ring = self.torso_ring(z, w + ease + (r * 1.12 - w - ease) * near, front - ease + (mid - r * 1.14 - front + ease) * near,
                               back + ease + (mid + r * 1.16 - back - ease) * near)
        rise = SHOULDER_LIFT * max(0.0, min(1.0, (z - 1.43) / .075))
        for i in SIDE_COLUMNS:
            ring[i].z += rise
        return ring

    def leg_hang(self, side):
        """The weights of a leg ring; below the shin's foot it does not fold with the ankle."""
        bones = self.leg_weights(side)
        return lambda p: bones(Vector((p.x, p.y, max(p.z, .2))))

    def breeches(self, waist, leg_rows, paint):
        """One skin from the waist rows down through the hips into both legs. waist: (z, ease) from the top down, above the hips; leg_rows: (z, ease)
        from the thigh down; paint(z) -> the swatch of the band above that height. The hips take the ease of the lowest waist row. Returns the top ring
        and, for each side, the bottom ring."""
        hips = waist[-1][1]
        top = [(self.torso_skin(z, e), self.torso_weights, paint(z)) for z, e in waist]
        top.append((self.torso_skin(HIP, hips), self.hip_weights, paint(HIP)))
        _w, front, back = self.torso_at(HIP)
        crotch = (Vector((0.0, (front + back) / 2, CROTCH - hips)), {PELVIS: .6, "thigh_l": .2, "thigh_r": .2})
        legs = []
        for side, sgn in (("l", 1), ("r", -1)):
            hang = self.leg_hang(side)
            rings = []
            for z, e in leg_rows:
                cy, rx, ry = self.leg_at(z)
                rings.append((leg_round(sgn, self.leg_x(), cy, rx + e, ry + e, z), hang, paint(z)))
            legs.append(rings)
        self.s.fork(top, crotch, legs)
        return top[0][0], [rings[-1][0] for rings in legs]

    # ------------------------------------------------------------ the one surface of torso and arms: the skin and every top are cut from it
    def upper(self, zs, ease, colour, opening=None, shown=None):
        """The torso between the heights zs, ease off the skin, with the armholes left open; returns (heights, vertex ids per ring).
        colour: a swatch or fn(z of the band's middle). opening: fn(z) -> half the gap of a front that hangs open. shown: fn(lower, upper) -> draw it."""
        if zs[0] < ARMHOLE[0] and zs[-1] > ARMHOLE[-1]:
            zs = sorted(set(zs) | set(ARMHOLE))
        pick = colour if callable(colour) else lambda _z: colour
        group = self.s.part()
        rows = []
        for z in zs:
            ring = self.torso_skin(z, ease)
            if opening:
                ring = opened(ring, opening(z), z)
            rows.append([self.s.vert(p, self.torso_weights(p)) for p in ring])
        around = [(k, (k + 1) % 12) for k in range(12)]
        if opening:
            around = [(12, 1), *around[1:11], (11, 13)]
        for band, (low, high) in enumerate(zip(zs, zs[1:])):
            if not shown or shown(low, high):
                self._torso_band(rows[band:band + 2], (low, high), around, pick((low + high) / 2))
        return zs, rows, group

    def _torso_band(self, rows, heights, around, colour):
        """The faces between two rings of the torso, leaving the armholes open."""
        (a, b), (low, high) = rows, heights
        hole = low >= ARMHOLE[0] - 1e-6 and high <= ARMHOLE[-1] + 1e-6
        for k, t in around:
            if not (hole and k in (2, 3, 8, 9)):
                self.s.face((a[k], a[t], b[t], b[k]), colour)

    @staticmethod
    def armhole(body, sgn):
        """The vertex ids round one armhole of an upper(): up the front, over the top, down the back."""
        zs, rows, _group = body
        inside = [i for i, z in enumerate(zs) if ARMHOLE[0] - 1e-6 <= z <= ARMHOLE[-1] + 1e-6]
        front, side, back = (2, 3, 4) if sgn > 0 else (10, 9, 8)
        low, high = inside[0], inside[-1]
        return [*[rows[i][front] for i in inside], rows[high][side], *[rows[i][back] for i in reversed(inside)], rows[low][side]]

    def arm_section(self, x):
        """(radius y, radius up, radius down) of the arm at x."""
        if x >= .29:
            r = self.arm_radius(x)
            return r, r, r
        r = self.arm_radius(.29)
        near, far = DELTOID[.215], DELTOID[.255]
        t = max(0.0, min(1.0, (x - .215) / .04))
        return tuple(r * (a + (b - a) * t) for a, b in zip(near, far))

    def arm_weight(self, side, x):
        """The shoulder is shared between the chest and the upper arm over two rings."""
        if x < .285:
            share = .5 if x < .235 else .85
            return {SPINE_TOP: 1.0 - share, f"upperarm_{side}": share}
        return blend(x, [(at, bone.format(side)) for at, bone in ARM_STOPS])

    def arm_ring(self, body, sgn, x, ease):
        """The points of the arm's ring at x, one for each point of the armhole, at the same angle round it."""
        hole = [self.s.verts[i] for i in self.armhole(body, sgn)]
        mid = sum(hole, Vector()) / len(hole)
        ry, up, down = self.arm_section(x)
        ring = []
        for p in hole:
            angle = math.atan2(p.z - mid.z, p.y - mid.y)
            c, s = math.cos(angle), math.sin(angle)
            ring.append(Vector((sgn * x, .067 + (ry + ease) * c, 1.441 + ((up if s > 0 else down) + ease) * s)))
        return ring

    def sleeves(self, body, end, ease, colour, puff=0.0, shown=None, edge=True):
        """Both arms out of the armholes of body, as far as end along the arm. colour: a swatch or fn(x of the band's middle)."""
        pick = colour if callable(colour) else lambda _x: colour
        under = self.coat_reach()
        cuts = {x for x in ARM_STATIONS if x < end - .012}
        cuts |= {v for lo, hi in self.covered(ARM) for v in (lo + OVERLAP, hi - OVERLAP) if .22 < v < end - .012}
        ease_at = ease if callable(ease) else lambda _x: ease
        for side, sgn in (("l", 1), ("r", -1)):
            last, was = self.armhole(body, sgn), .15
            self.s.part()
            for x in [*sorted(cuts), end]:
                out = puff if .17 < x < end - .03 else 0.0
                ids = self._arm_verts(body, side, sgn, x, ease_at(x) + out)
                if x > under and (not shown or shown(was, x)):
                    self.band(last, ids, sgn, pick((was + x) / 2))
                last, was = ids, x
            if not edge:
                self.arm_ends[side] = [self.s.verts[i].copy() for i in last]
            if edge:
                ids = self._arm_verts(body, side, sgn, end - .02, -.006)       # right in to the wrist, so there is no looking up the sleeve
                self.band(last, ids, sgn, pick(end - .01))

    def _arm_verts(self, body, side, sgn, x, ease):
        """New vertices for the ring of the arm at x."""
        weights = self.arm_weight(side, x)
        return [self.s.vert(p, weights) for p in self.arm_ring(body, sgn, x, ease)]

    def coat_reach(self):
        """How far along the arm the sleeve being drawn lies inside a coat's sleeve, where it is left out altogether (its facets cannot show)."""
        if not self.s.layer or "outer" in self.pieces[self.s.layer - 1].fills:
            return 0.0
        return max((hi for worn in self.pieces if "outer" in worn.fills for part, _lo, hi in worn.covers if part == ARM), default=0.0)

    def band(self, near, far, sgn, colour):
        """The faces between two rings of an arm, wound to face out on either side."""
        n = len(near)
        for k in range(n):
            face = (near[k], near[(k + 1) % n], far[(k + 1) % n], far[k])
            self.s.face(face[::-1] if sgn > 0 else face, colour)

    def seen(self, part):
        """fn(lower, upper) -> whether that stretch of a part's skin is left uncovered."""
        spans = [(lo + OVERLAP - 1e-6, hi - OVERLAP + 1e-6) for lo, hi in self.covered(part)]
        return lambda a, b: not any(lo <= a and b <= hi for lo, hi in spans)

    def arm_radius(self, x):
        key = "upperArm" if x < .47 else "forearm"
        grow = self.factor[key] if x > .2 else 1.0
        return interpolate(x, ARMS[self.base])[0] * grow * (ARM_THICK[self.base] if x > .2 else 1.0)

    def leg_at(self, z):
        """(centre y, radius x, radius y) of the leg at height z."""
        cy, rx, ry = interpolate(z, [(row[0], *row[1:]) for row in reversed(LEGS[self.base])])
        grow = self.factor["thigh" if z > .55 else "calf"] * LEG_THICK[self.base]
        return cy, rx * grow, ry * grow

    def leg_x(self):
        return .092 * self.factor["hipSpread"]

    def leg_skin(self, sgn, z, ease=0.0):
        cy, rx, ry = self.leg_at(z)
        return ellipse((sgn * self.leg_x(), cy, z), rx + ease, ry + ease, 8, X, Y)

    def outward(self, p):
        """The direction from the bone under a point on the body to the point: which way is "out" there."""
        if (abs(p.x) > .15 and p.z > 1.33) or (abs(p.x) > .11 and p.z > 1.47):      # the arm, and the top of the shoulder
            return Vector((0.0, p.y - .067, p.z - 1.441)).normalized()
        if p.z < .90:
            return Vector((p.x - self.leg_x() * (1 if p.x > 0 else -1), p.y - self.leg_at(p.z)[0], 0.0)).normalized()
        return Vector((p.x, p.y - self.lean(p.z), 0.0)).normalized()

    def socket(self, name):
        """(point, bone) where something worn is fixed. Head points are given before the head is scaled, as the head itself is."""
        chin, y0, w = self.chin(), -.004 + self.lean(1.6), self.factor["face"]
        waist_w, front, back = self.torso_at(1.06)
        chest = self.torso_at(1.33)
        wrist = self.arm_radius(.70)
        points = {"face": (Vector((0.0, -.118 + y0, chin + .148)), HEAD),
                  "neck": (Vector((0.0, self.lean(1.53), 1.53)), "neck_01"),
                  "belt_front": (Vector((0.0, front - .02, 1.06)), PELVIS), "belt_back": (Vector((0.0, back + .02, 1.06)), PELVIS),
                  "belt_side": (Vector((waist_w + .02, 0.0, 1.06)), PELVIS), "back": (Vector((0.0, chest[2] + .04, 1.30)), "spine_02")}
        for side, sgn in (("l", 1), ("r", -1)):
            points[f"ear_{side}"] = (Vector((sgn * .114 * w, .022 + y0, chin + .140)), HEAD)
            points[f"wrist_{side}"] = (Vector((sgn * .70, .067, 1.441 + wrist)), f"lowerarm_{side}")
            points[f"hand_{side}"] = (Vector((sgn * .82, .064, 1.438)), f"hand_{side}")
        return points[name]

    # ------------------------------------------------------------ weights: a piece vertex moves as the skin under it
    def torso_weights(self, p, _i=0):
        return blend(p.z, TORSO_STOPS)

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

    def neck_radius(self):
        return .050 * self.factor["neck"] * (.86 if self.base == "woman" else 1.0)

    def skin_neck(self, skin, chin):
        """The neck, from down inside the collar up into the skull: at the back it meets the head's own curve at the height of the ears, so no
        ledge and no gap. It is measured as the finished figure is (the head grown), then shrunk back by each vertex's share of the head, and its
        turning is spread evenly from neck_01 at the collar to Head at the nape."""
        rows = self.neck_rows(chin)
        nape = rows[-2][0]
        stops = [(1.47, SPINE_TOP), (1.505, "neck_01"), (nape, HEAD)]
        grow = HEAD_SIZE[self.base]
        for run in self.bare(NECK, [row[0] for row in rows]):
            self.s.part()
            rings = []
            for z in run:
                front, back, rx = interpolate(z, rows)
                ring = []
                for p in ellipse((0, (front + back) / 2, z), rx, (back - front) / 2, 10, X, Y):
                    weights = blend(z, stops)
                    scale = 1.0 + (grow - 1.0) * weights.get(HEAD, 0.0) / sum(weights.values())
                    ring.append(self.s.vert(HEAD_PIVOT + (p - HEAD_PIVOT) / scale, weights))
                rings.append(ring)
            for low, high in zip(rings, rings[1:]):
                self.s.bridge(low, high, skin)

    def neck_rows(self, chin):
        """(height, front y, back y, half width) of the neck's rings, from the root up."""
        r, grow = self.neck_radius(), HEAD_SIZE[self.base]
        nape = HEAD_PIVOT.z + (chin + .062 - HEAD_PIVOT.z) * grow
        top = HEAD_PIVOT.z + (chin + .105 - HEAD_PIVOT.z) * grow
        behind = (.066 - .004 + self.lean(1.6)) * grow              # where the back of the head comes down to
        root = (1.505, self.lean(1.505) + .004 - r * 1.05, self.lean(1.505) + .004 + r * 1.05, r * 1.04)
        front = self.lean(1.55) + .006 - r
        between = [(root[0] + (nape - root[0]) * t, root[1] + (front - root[1]) * t, root[2] + (behind - root[2]) * t * t, r) for t in (.4, .7)]
        foot = (1.44, self.lean(1.44) + .002 - r * 1.1, self.lean(1.44) + .002 + r * 1.1, r * 1.15)
        return [foot, root, *between, (nape, front, behind + .002, r), (top, front + .004, behind - .002, r * .9)]

    def skin_body(self, skin, chin):
        """Torso, neck, arms, hands, legs and feet, less what the pieces cover."""
        rows = [row[0] for row in TORSOS[self.base]]
        cuts = [v for lo, hi in self.covered(TORSO) for v in (lo + OVERLAP, hi - OVERLAP) if rows[0] < v < rows[-1]]
        body = self.upper(sorted(set(rows) | set(cuts)), 0.0, skin, shown=self.seen(TORSO))
        self.sleeves(body, .74, 0.0, skin, shown=self.seen(ARM), edge=False)
        self.skin_neck(skin, chin)
        for side, sgn in (("l", 1), ("r", -1)):
            for run in self.bare(LEG, [row[0] for row in LEGS[self.base]]):
                self.s.loft([self.leg_skin(sgn, z) for z in run], self.leg_paint(skin, run), self.leg_weights(side))
            if not self.covered(HAND):
                self.draws_hand(self, side, sgn, skin)
            if not self.covered(FOOT):
                self.bare_foot(side, sgn, skin)

    def leg_paint(self, skin, heights):
        """The colour of each band of a bare leg: a sock where only the ankle shows, between a low shoe and a long trouser leg."""
        lows = [low for worn in self.pieces for part, low, _high in worn.covers if part == LEG and low > 0]
        tops = [high for worn in self.pieces if "footwear" in worn.fills for part, _low, high in worn.covers if part == LEG]
        long_legs = bool(lows) and min(lows) <= .2 and bool(tops) and max(tops) < .15
        return lambda band, _s: SOCK if long_legs and heights[band] < .2 else skin

    def bare_foot(self, side, sgn, colour):
        cx = sgn * self.leg_x()
        sections = [(.080, .030, .070), (.020, .042, .120), (-.070, .050, .066), (-.140, .040, .034)]
        rings = [[Vector((cx + x, y, z)) for x, z in ((-w, 0), (-w * .8, h * .7), (0, h), (w * .8, h * .7), (w, 0))] for y, w, h in sections]
        self.s.loft(rings, colour, lambda p, _i: blend(-p.y, [(.085, f"foot_{side}"), (.135, f"ball_{side}")]))

    # ------------------------------------------------------------ head and face
    def face(self, look):
        """The head with its face. look: skin, brow, mouth (swatch names). Returns what head pieces need."""
        own = {**FACE, **look.get("face", {})}
        chin = self.chin()
        head = {"chin": chin, "size": (self.factor["face"] * (.98 if self.base == "woman" else 1.02) * own["width"], 1.0, 1.0),
                "y": -.004 + self.lean(1.6)}
        first = self.head(FACE_HEAD, head, look["skin"])
        self.s.split_mirrored(first, keep_look=True)         # the same facets under both eyes, so that the skin round them lies on the face on both sides
        head["skull"] = len(self.s.faces)
        hit = self.s.surface(first)
        w = head["size"][0]
        big = {"woman": 1.10, "kid": 1.25}.get(self.base, 1.0) * own["eyes"]
        eyes = []
        for sgn in (1, -1):
            apart = own["apart"]
            eyes.append(self.calm_eye(hit, (sgn * .046 * w * apart, chin + .148), (.023 * big, .0115 * big), look))
            thick, rise = own["brow"], own["tilt"]
            brows = chin - (.0115 * big + .0075) * (1.0 - EYE_SIZE)          # down with the upper lid's top edge
            inner, middle, outer = (sgn * .022 * w * apart, brows + .181 - rise), (sgn * .050 * w * apart, brows + .189), (sgn * .075 * w * apart, brows + .182 + rise)
            self.bar(hit, *inner, *middle, .0042 * thick, look["brow"])
            self.bar(hit, *middle, *outer, .0036 * thick, look["brow"])
        self.nose(hit, head, look["skin"], own["nose"])
        if look.get("mouth"):
            curve = own["smile"]
            smile = [(-.030, .060 + .004 * curve), (-.013, .060 - .004 * curve), (.013, .060 - .004 * curve), (.030, .060 + .004 * curve)]
            for (x0, z0), (x1, z1) in zip(smile, smile[1:]):
                self.bar(hit, x0 * w * own["mouth"], chin + z0, x1 * w * own["mouth"], chin + z1, .0040, look["mouth"], proud=.004)
        self.ears(head, look["skin"])
        people_lids.add(self, *eyes, (look["skin"], PUPIL))
        head["first"], head["hit"] = first, hit
        return head

    def calm_eye(self, hit, centre, size, look):
        """A narrow almond of white, an iris that reaches both lids, and the upper lid over its top, so no white shows above it."""
        x, z = centre
        w, h = size
        k = EYE_SIZE                 # on every offset from the centre in the face's plane; how far each layer stands proud stays
        skin, pupil = look["skin"], look.get("eye", PUPIL)

        turns = self.turns(hit, x, z, w * k, travel=k)
        # the eye is one flat plane, leaning as the face does there, so the iris stays on the white wherever it slides
        slope = (hit(x + w * k, z, hit(x, z)) - hit(x - w * k, z, hit(x, z))) / (2 * w * k)
        front = min(hit(x + k * u, z + k * v, hit(x, z)) - slope * k * u for u in (-w, -w * .5, 0.0, w * .5, w) for v in (-h, 0.0, h))

        def lay(points, lift, colour, bone=HEAD):
            pts = [Vector((x + k * u, front + slope * k * u - lift, z + k * v)) for u, v in points]
            self.s.plate(pts, (0, lift + .010, 0), colour, bone)

        # the white is flat-ended, so that the iris can slide 8 mm to either side and stay on it; the lids cover what slides up or down
        lay(((-w, 0), (-w * .70, h), (w * .70, h), (w, 0), (w * .70, -h), (-w * .70, -h)), .0003, WHITE)
        lay(((-.0085, .001), (-.0060, h), (.0060, h), (.0085, .001), (.0055, .001 - h), (-.0055, .001 - h)), .0006, pupil, turns)
        lay(((.0010, .0045), (.0042, .0010), (.0072, .0045), (.0042, .0080)), .0008, WHITE, turns)
        lid = ((-w * 1.10, .0010), (-w * .70, h - .0022), (w * .70, h - .0022), (w * 1.10, .0010), (w * .73, h + .0075), (-w * .73, h + .0075))
        low = ((-w * 1.10, -.0006), (-w * .70, .0012 - h), (w * .70, .0012 - h), (w * 1.10, -.0006), (w * .73, -h - .0075), (-w * .73, -h - .0075))
        for points, lift in ((lid, .0011), (low, .0009)):
            people_lids.rim(self, [(x + k * u, z + k * v) for u, v in points], lambda at: front + slope * (at - x), lift, hit, skin, HEAD)
        for (u0, v0), (u1, v1) in zip(lid[:3], lid[1:4]):
            self.bar(lambda at, _z: front + slope * (at - x), x + k * u0, z + k * v0, x + k * u1, z + k * v1, .0017 * k, PUPIL, proud=people_lids.LINE)
        return Vector((x, front, z)), Vector((slope, -1.0, 0.0)), Vector((1.0, slope, 0.0)), k * w, k * h * 1.12, hit

    def nose(self, hit, head, colour, size=1.0):
        """A short nose with a blunt tip."""
        chin = head["chin"]
        out, width = [v * size for v in ((.017, .018) if self.base in ("woman", "kid") else (.023, .023))]
        z_top, z_low = chin + .158, chin + .096
        base = hit(0, z_low)
        points = [(0, hit(0, z_top) - .002, z_top), (width * .35, base - out, z_low + .010), (width, hit(width, z_low) + .002, z_low + .002),
                  (-width * .35, base - out, z_low + .010), (-width, hit(-width, z_low) + .002, z_low + .002), (0, base - .002, z_low - .010)]
        faces = [(0, 2, 1), (0, 1, 3), (0, 3, 4), (1, 2, 5), (1, 5, 3), (3, 5, 4), (0, 4, 5), (0, 5, 2)]
        self.s.solid(points, faces, colour, HEAD)

    def ears(self, head, colour):
        """A shallow cup on each side: its front edge sunk in the head, the rim standing out a little toward the back, hollowed in the middle."""
        chin, w, y0 = head["chin"], head["size"][0], head["y"]
        outline = ((.004, .112, .000), (.024, .108, .007), (.040, .140, .012), (.044, .176, .014), (.026, .188, .010), (.006, .174, .001))
        for sgn in (1, -1):
            roots = [Vector((sgn * .094 * w, y + y0, chin + z)) for y, z, _out in outline]
            rim = [Vector((sgn * (.102 * w + out), y + y0, chin + z)) for y, z, out in outline]
            hollow = Vector((sgn * (.100 * w + .002), .024 + y0, chin + .148))
            n = len(outline)
            faces = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)] + [(n + k, n + (k + 1) % n, 2 * n) for k in range(n)]
            self.s.solid(roots + rim + [hollow], faces, colour, HEAD)
