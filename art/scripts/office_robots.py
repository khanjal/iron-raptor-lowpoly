"""The office robots: three characters a player can be, on the people's skeleton, so that every clip and everything that is worn fits them.

Tin     1950s: a pressed-tin body like an enamelled stove, a dial panel, bellows at every joint, lamp eyes, three thick fingers and a spring aerial.
Modern  now: smooth pale shells over dark joints, a screen for a face with two round eyes, a carrying handle on its head.
Neon    the far future: dark plates with lit seams, a band for a visor, bare struts at the waist and two swept blades on its head.

They are machines: each part follows one bone and keeps its shape; only bellows, cables and the toes' joint bend. What stands up from the crown is a mesh
of its own ("Crest"), which a game hides under a hat. Sizes are in docs/assets/briefs/office-robots.md, in the skeleton's metres (1.83 m tall)."""

import math
from collections import namedtuple

from mathutils import Vector

import fresh_people
import gp_clips
import humanoid_rig
import quadruped_rig
from fresh_mesh import Skin, blend, ellipse

X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
SIDES = (("l", 1), ("r", -1))
CHEST, PELVIS, HEAD, NECK = "spine_03", "pelvis", "Head", "neck_01"
WAIST = ((1.00, PELVIS), (1.06, "spine_01"), (1.14, CHEST))          # how a soft waist is shared between the hips and the chest
THROAT = ((1.49, CHEST), (1.54, NECK), (1.59, HEAD))
HIP, KNEE, ANKLE = Vector((.089, -.001, .932)), Vector((.089, .001, .532)), Vector((.089, .036, .104))
SHOULDER, ELBOW, WRIST = Vector((.192, .065, 1.441)), Vector((.466, .070, 1.441)), Vector((.739, .065, 1.441))
EYE = Vector((.051, -.128, 1.734))                                  # between a person's eyes, so that glasses fit
TOE = -.113                                                         # where the foot bends
# each finger: its bones' starts along the arm, and how far across the hand it lies
FINGERS = {"index": ((.859, .899, .934, .972), .035), "middle": ((.861, .903, .937, .980), .060), "ring": ((.858, .897, .928, .968), .084),
           "pinky": ((.847, .887, .914, .948), .108)}
THUMB = (Vector((.776, .050, 1.430)), Vector((.800, .014, 1.399)), Vector((.839, -.006, 1.377)), Vector((.880, -.028, 1.355)))

Robot = namedtuple("Robot", "id label height draw")


class Machine(Skin):
    """A Skin with the parts a robot is made of."""

    def stack(self, colour, bone, rows, n=12, power=1.0):
        """A solid of level rings: rows of (z, half width, half depth, middle y); returns the number of its first face."""
        first = len(self.faces)
        self.loft([ellipse((0, y, z), a, b, n, X, Y, power) for z, a, b, y in rows], colour, bone)
        return first

    def tube(self, colour, bone, a, b, rows, n=8, power=1.0):
        """A solid along the line from a to b: rows of (share of the way, radius or (one, other))."""
        a, b = Vector(a), Vector(b)
        way = (b - a).normalized()
        u = way.cross(Z if abs(way.z) < .9 else Y).normalized()
        v = u.cross(way)
        rings = []
        for t, r in rows:
            one, other = r if isinstance(r, tuple) else (r, r)
            rings.append(ellipse(a.lerp(b, t), one, other, n, u, v, power))
        first = len(self.faces)
        self.loft(rings, colour, bone)
        return first

    def ball(self, colour, bone, at, r, n=8, rings=5):
        """A faceted ball round a joint."""
        at = Vector(at)
        rows = [(at.z + r * math.sin(a), max(r * math.cos(a), r * .05)) for a in (math.pi * (k / (rings - 1) - .5) for k in range(rings))]
        self.loft([ellipse((at.x, at.y, z), q, q, n, X, Y) for z, q in rows], colour, bone)

    def bellows(self, colour, bone, a, b, big, small, folds, n=10):
        """A ribbed sleeve from a to b. bone: a bone, or a function of a point."""
        rows = []
        for k in range(folds):
            rows += [(k / folds, small), ((k + .5) / folds, big)]
        return self.tube(colour, bone, a, b, [*rows, (1.0, small)], n)

    def disc(self, colour, bone, at, r, deep, way=-Y, n=12, edge=.88):
        """A round button on a surface: at is its middle there, deep how far it stands out."""
        at, way = Vector(at), Vector(way)
        return self.tube(colour, bone, at - way * .012, at + way * deep, ((0, r), (1, r * edge)), n)

    def face_mark(self, first, colour, outline):
        """Paint an outline (x, z) on the front of the solid that starts at face `first`."""
        self.inlay(first, outline, colour, where=lambda c: c.y < 0)


def round_mark(x, z, r, n=12, flat=1.0):
    """A circle (or a flattened one) as an outline for face_mark."""
    return [(x + r * math.cos(math.tau * (k + .5) / n), z + r * flat * math.sin(math.tau * (k + .5) / n)) for k in range(n)]


def box_mark(x, z, wide, high):
    """A rectangle round (x, z)."""
    return [(x - wide / 2, z - high / 2), (x + wide / 2, z - high / 2), (x + wide / 2, z + high / 2), (x - wide / 2, z + high / 2)]


def other(point, sgn):
    """A point of the left side on the side sgn."""
    return Vector((point[0] * sgn, point[1], point[2]))


def soft(stops):
    """Weights that run along the height."""
    return lambda p, _ring: blend(p.z, stops)


def digit(s, swatches, bones, points, sizes, n, power):
    """A finger or thumb of three links, each on its own bone from one point to the next. sizes: (half width, half thickness) at the two ends of each."""
    for k, bone in enumerate(bones):
        near, far = sizes[k]
        s.tube(swatches[k], bone, *points[k], ((0, near), (1, far)), n, power)


def fingers(s, colour, tips, names, wide, thick, low=1.439):
    """Three links to a finger, each a little thinner than the one before it, and a thumb. tips: the swatch of the last links.
    names: {the finger whose bones it follows: how far across the hand it lies}."""
    swatches, shrink = (colour, colour, tips), (1.0, .9, .8)
    sizes = [((wide * q, thick * q), (wide * q * .86, thick * q * .86)) for q in shrink]
    round_sizes = [(r, r * .8) for r in (max(wide, thick) * (q + .1) for q in shrink)]
    for side, sgn in SIDES:
        for name, across in names.items():
            at = FINGERS[name][0]
            ends = (at[1] + .004, at[2] + .004, at[3])              # a link reaches a little into the next
            links = [((sgn * a, across, low), (sgn * b, across, low)) for a, b in zip(at, ends)]
            digit(s, swatches, [f"{name}_0{k}_{side}" for k in (1, 2, 3)], links, sizes, 6, .7)
        thumb = [other(point, sgn) for point in THUMB]
        digit(s, swatches, [f"thumb_0{k}_{side}" for k in (1, 2, 3)], list(zip(thumb, thumb[1:])), round_sizes, 6, .8)


def holds_foot(side):
    """The bones of a point of a foot: the ring at the toe's joint is shared, what is behind it is the foot's and what is before it the ball's."""
    foot_bone, ball = f"foot_{side}", f"ball_{side}"

    def holds(p, _ring):
        if abs(p.y - TOE) < .004:
            return {foot_bone: .5, ball: .5}
        return foot_bone if p.y > TOE else ball
    return holds


def foot(s, colour, sole, rows, sole_high=.022, n=12):
    """A shoe-like foot: rows of (y, half width, top) from the heel to the toe, on a sole. It bends at the toe's joint."""
    (heel, *first), *middle, (toe, *last) = rows
    inside = [(heel - .004, *first), *middle, (toe + .004, *last)]              # the shoe ends inside the edge of its sole
    for side, sgn in SIDES:
        for swatch, grow, low, shape in ((sole, .005, 0.0, [(y, half, sole_high) for y, half, _top in rows]), (colour, 0.0, sole_high - .004, inside)):
            rings = [ellipse((sgn * HIP.x, y, (low + top) / 2), half + grow, (top - low) / 2, n, X, Z, .45) for y, half, top in shape]
            s.loft(rings, swatch, holds_foot(side))


# ===== Tin: 1950s =====================================================================================================
ENAMEL, CREAM, STEEL, RED, RUBBER, LAMP = "trailer_teal", "enamel_cream", "metal_galv", "label_red", "rubber", "glow_amber"
NEEDLE = "berry_red"                                                # the small red things, which are not painted with the hands


def tin_trunk(s):
    """A barrel of pressed tin with a dial panel, on hips like an upturned pan, with bellows between them."""
    s.stack(ENAMEL, PELVIS, ((.845, .095, .085, .012), (.875, .147, .112, .012), (.985, .150, .118, .010), (1.010, .135, .105, .010)), power=.55)
    s.stack(CREAM, PELVIS, ((.990, .155, .123, .010), (1.012, .155, .123, .010)), power=.55)
    rows = ((.985, .105, .085, .008), (1.010, .122, .100, .006), (1.030, .105, .085, .006), (1.050, .122, .100, .004), (1.070, .105, .085, .004), (1.092, .122, .100, .002), (1.115, .105, .085, 0))
    s.stack(RUBBER, soft(WAIST), rows)
    chest = s.stack(ENAMEL, CHEST, ((1.100, .130, .100, .005), (1.120, .158, .125, .003), (1.400, .170, .135, .003), (1.455, .155, .120, .008), (1.490, .105, .085, .012)), power=.5)
    s.stack(CREAM, CHEST, ((1.108, .163, .130, .003), (1.134, .165, .131, .003)), power=.5)
    s.face_mark(chest, CREAM, box_mark(0, 1.212, .200, .150))
    for x in (-.048, .048):
        s.disc(STEEL, CHEST, (x, -.126, 1.237), .036, .008)
        s.disc("paper", CHEST, (x, -.133, 1.237), .029, .004, edge=.97)
        s.plate([(x - .003, -.1375, 1.230), (x + .003, -.1375, 1.230), (x + math.copysign(.014, x), -.1375, 1.258)], (0, .003, 0), NEEDLE, CHEST)
    for k, swatch in enumerate((NEEDLE, "banana_yellow", "label_blue")):
        s.disc(swatch, CHEST, ((k - 1) * .052, -.126, 1.167), .013, .012, n=8)
    for x in (-.118, .118):
        for z in (1.17, 1.39):
            s.disc(STEEL, CHEST, (x, -.108 - (.006 if z > 1.3 else 0), z), .009, .012, n=6)
    s.tube(STEEL, CHEST, (0, .120, 1.300), (0, .158, 1.300), ((0, .050), (.8, .050), (1, .040)), 12)
    s.tube(RUBBER, CHEST, (0, .150, 1.300), (0, .162, 1.300), ((0, .024), (1, .020)), 8)


def tin_head(s):
    """A pan of a head with a lid, round lamps for eyes and a loudspeaker for a mouth."""
    s.bellows(RUBBER, soft(THROAT), (0, .010, 1.480), (0, .004, 1.590), .062, .048, 3)
    skull = s.stack(ENAMEL, HEAD, ((1.572, .100, .100, 0), (1.590, .120, .118, 0), (1.800, .124, .121, 0), (1.822, .118, .115, 0)), power=.5)
    s.stack(CREAM, HEAD, ((1.800, .129, .126, 0), (1.822, .129, .126, 0), (1.850, .110, .107, 0), (1.872, .060, .058, 0), (1.876, .012, .012, 0)), power=.6)
    s.face_mark(skull, CREAM, box_mark(0, 1.640, .120, .062))
    for k in range(5):
        s.face_mark(skull, RUBBER, box_mark((k - 2) * .022, 1.640, .010, .044))
    for side, sgn in (("L", 1), ("R", -1)):
        at = (sgn * .051, -.116, EYE.z)
        s.disc(STEEL, HEAD, at, .039, .012)
        s.disc(LAMP, f"Eye_{side}", (at[0], -.126, EYE.z), .029, .010, edge=.6)
        s.tube(STEEL, HEAD, (sgn * .112, 0, EYE.z - .010), (sgn * .140, 0, EYE.z - .010), ((0, .034), (.7, .034), (1, .024)), 10)
        s.tube(NEEDLE, HEAD, (sgn * .135, 0, EYE.z - .010), (sgn * .152, 0, EYE.z - .010), ((0, .014), (1, .011)), 8)


def tin_limbs(s):
    for side, sgn in SIDES:
        up, low, hand = f"upperarm_{side}", f"lowerarm_{side}", f"hand_{side}"
        s.ball(CREAM, up, other(SHOULDER, sgn), .064)
        s.bellows(RUBBER, up, (sgn * .235, .066, 1.441), (sgn * .440, .070, 1.441), .040, .031, 4, 8)
        s.ball(STEEL, low, other(ELBOW, sgn), .043)
        s.tube(ENAMEL, low, (sgn * .480, .070, 1.441), (sgn * .715, .065, 1.441), ((0, .036), (.12, .044), (.86, .052), (1, .046)), 10)
        s.tube(CREAM, low, (sgn * .690, .065, 1.441), (sgn * .742, .065, 1.441), ((0, .056), (.7, .056), (1, .048)), 10)
        s.ball(STEEL, hand, other(WRIST, sgn), .030)
        s.tube(RED, hand, (sgn * .750, .068, 1.440), (sgn * .868, .068, 1.440), ((0, (.036, .020)), (.25, (.050, .024)), (1, (.054, .020))), 10, .6)
        s.ball(RUBBER, f"thigh_{side}", other(HIP, sgn), .046)
        s.bellows(RUBBER, f"thigh_{side}", (sgn * .089, 0, .900), (sgn * .089, .001, .570), .060, .049, 5, 8)
        s.ball(STEEL, f"calf_{side}", other(KNEE, sgn), .055)
        shin = ((.118, .050, .052), (.135, .066, .070), (.440, .060, .062), (.490, .046, .048))
        s.loft([ellipse((sgn * .089, .036 - .035 * (z - .104) / .428, z), a, b, 10, X, Y, .8) for z, a, b in shin], ENAMEL, f"calf_{side}")
        s.loft([ellipse((sgn * .089, .033, z), r, r + .003, 10, X, Y, .8) for z, r in ((.128, .070), (.152, .070))], CREAM, f"calf_{side}")
        s.ball(STEEL, f"foot_{side}", other(ANKLE, sgn), .046)
    fingers(s, STEEL, RED, {"index": .030, "middle": .066, "pinky": .102}, .0155, .014)
    foot(s, RED, RUBBER, ((.118, .040, .075), (.095, .058, .100), (-.030, .064, .102), (TOE, .067, .078), (-.190, .066, .070), (-.232, .046, .050)))


def tin_crest(s):
    s.tube(STEEL, HEAD, (0, 0, 1.868), (0, 0, 1.886), ((0, .026), (1, .018)), 10)
    s.bellows(STEEL, HEAD, (0, 0, 1.880), (0, 0, 1.950), .013, .006, 4, 6)
    s.ball(NEEDLE, HEAD, (0, 0, 1.966), .022, rings=4)


# ===== Modern =========================================================================================================
SHELL, ACCENT, JOINT, SCREEN, GAZE, GRIP = "enamel_white", "food_orange", "office_dark", "screen", "glow_cyan", "office_grey"


def modern_trunk(s):
    s.stack(SHELL, PELVIS, ((.845, .095, .074, .012), (.872, .142, .100, .010), (.960, .142, .108, .008), (1.000, .122, .092, .006)), 14, .8)
    s.stack(JOINT, soft(WAIST), ((.980, .100, .076, .006), (1.040, .088, .068, .004), (1.100, .096, .074, .002), (1.140, .110, .085, .002)), 14)
    chest = s.stack(SHELL, CHEST, ((1.090, .100, .082, .003), (1.120, .128, .105, .002), (1.250, .152, .128, 0), (1.380, .168, .128, .004), (1.450, .150, .105, .012), (1.486, .085, .070, .012)), 14, .8)
    s.stack(JOINT, CHEST, ((1.470, .078, .066, .012), (1.498, .070, .060, .010)), 14)
    s.face_mark(chest, ACCENT, box_mark(0, 1.205, .190, .022))
    s.face_mark(chest, JOINT, round_mark(0, 1.325, .032))
    s.face_mark(chest, GAZE, round_mark(0, 1.325, .020))
    s.stack(SHELL, CHEST, ((1.160, .070, .030, .110), (1.180, .085, .042, .112), (1.380, .085, .042, .114), (1.400, .070, .030, .110)), 10, .5)


def modern_head(s):
    """A rounded box lying on its side, its whole front a dark screen."""
    s.tube(JOINT, soft(THROAT), (0, .010, 1.480), (0, .004, 1.600), ((0, .046), (.5, .044), (1, .042)), 12)
    rows = ((1.580, .070, .070), (1.598, .104, .104), (1.640, .126, .122), (1.790, .129, .124), (1.836, .110, .106), (1.862, .066, .066), (1.870, .014, .014))
    s.stack(SHELL, HEAD, [(z, a, b, .002) for z, a, b in rows], 16, .7)
    screen = len(s.faces)
    flat, deep = -.1275, -.090
    outline = ellipse((0, 0, 1.718), .104, .068, 20, X, Z, .55)
    inner = ellipse((0, 0, 1.718), .096, .060, 20, X, Z, .55)
    s.loft([[Vector((p.x, y, p.z)) for p in ring] for ring, y in ((outline, deep), (outline, flat + .004), (inner, flat))], SCREEN, HEAD)
    for side, sgn in (("L", 1), ("R", -1)):
        s.disc(GAZE, f"Eye_{side}", (sgn * .047, flat + .001, EYE.z), .019, .003, edge=.95)
        s.tube(ACCENT, HEAD, (sgn * .118, .004, 1.715), (sgn * .142, .004, 1.715), ((0, .036), (.75, .036), (1, .028)), 12)
    smile = [(x, 1.690 - .011 * (1 - (x / .024) ** 2)) for x in (-.024, -.016, -.008, 0, .008, .016, .024)]
    for (x0, z0), (x1, z1) in zip(smile, smile[1:]):
        s.face_mark(screen, GAZE, [(x0, z0), (x1, z1), (x1, z1 + .006), (x0, z0 + .006)])


def modern_limbs(s):
    for side, sgn in SIDES:
        up, low, hand, thigh, calf = (f"{bone}_{side}" for bone in ("upperarm", "lowerarm", "hand", "thigh", "calf"))
        s.ball(JOINT, up, other(SHOULDER, sgn), .052)
        s.tube(SHELL, up, (sgn * .205, .066, 1.441), (sgn * .435, .070, 1.441), ((0, .050), (.10, .060), (.75, .046), (1, .036)), 10)
        s.ball(JOINT, low, other(ELBOW, sgn), .039)
        s.tube(SHELL, low, (sgn * .492, .070, 1.441), (sgn * .742, .065, 1.441), ((0, .034), (.20, .046), (.90, .033), (1, .028)), 10)
        s.tube(ACCENT, low, (sgn * .672, .0655, 1.441), (sgn * .690, .0655, 1.441), ((0, .040), (1, .0385)), 10)
        s.ball(JOINT, hand, other(WRIST, sgn), .026)
        s.tube(SHELL, hand, (sgn * .752, .070, 1.440), (sgn * .864, .070, 1.440), ((0, (.030, .016)), (.3, (.046, .020)), (1, (.052, .015))), 10, .7)
        s.ball(JOINT, thigh, other(HIP, sgn), .046)
        s.loft([ellipse((sgn * .089, 0, z), a, b, 12, X, Y) for z, a, b in ((.545, .026, .028), (.575, .040, .044), (.600, .054, .058), (.800, .068, .074), (.895, .060, .066), (.915, .048, .052))], SHELL, thigh)
        s.ball(JOINT, calf, other(KNEE, sgn), .048)
        shin = ((.125, .036, .038), (.150, .044, .046), (.390, .056, .062), (.475, .050, .054), (.495, .038, .042))
        s.loft([ellipse((sgn * .089, .036 - .035 * (z - .104) / .428, z), a, b, 12, X, Y) for z, a, b in shin], SHELL, calf)
        s.loft([ellipse((sgn * .089, .0285, z), r, r + .002, 12, X, Y) for z, r in ((.185, .0495), (.203, .0505))], ACCENT, calf)
        s.ball(JOINT, f"foot_{side}", other(ANKLE, sgn), .040)
    fingers(s, JOINT, GRIP, {name: across for name, (_at, across) in FINGERS.items()}, .0105, .0100)
    foot(s, SHELL, JOINT, ((.105, .030, .060), (.085, .044, .088), (-.020, .050, .098), (TOE, .053, .068), (-.185, .049, .056), (-.222, .030, .040)))


def modern_crest(s):
    """A handle to carry it by."""
    points = [(x, .004, z) for x, z in ((-.058, 1.850), (-.056, 1.886), (-.040, 1.902), (.040, 1.902), (.056, 1.886), (.058, 1.850))]
    rings = [[Vector(p) + d for d in (Vector((0, .013, 0)), out * .008, Vector((0, -.013, 0)), out * -.008)]
             for p, out in zip(points, (X * -1, (Z - X).normalized(), (Z * 2 - X).normalized(), (Z * 2 + X).normalized(), (Z + X).normalized(), X))]
    s.loft(rings, ACCENT, HEAD)


# ===== Neon: the far future ===========================================================================================
PLATE, UNDER, SEAM, VISOR, STRUT, EDGE = "alien_dark", "black", "glow_violet", "glow_cyan", "metal_dark", "alien_violet"


def neon_trunk(s):
    s.stack(PLATE, PELVIS, ((.845, .090, .072, .012), (.872, .146, .096, .010), (.965, .150, .105, .008), (1.000, .128, .085, .006)), 8, .85)
    s.stack(UNDER, soft(WAIST), ((.985, .070, .055, .008), (1.040, .058, .046, .006), (1.100, .062, .050, .004), (1.150, .080, .062, .004)), 8)
    for sgn in (1, -1):
        s.tube(STRUT, soft(WAIST), (sgn * .100, -.010, .985), (sgn * .092, -.010, 1.130), ((0, .013), (.5, .013), (.52, .008), (1, .008)), 6)
    chest = s.stack(PLATE, CHEST, ((1.095, .080, .068, .003), (1.130, .115, .095, .002), (1.290, .158, .132, -.002), (1.400, .172, .122, .006), (1.455, .150, .098, .014), (1.488, .080, .068, .012)), 8, .85)
    for sgn in (1, -1):
        line = [(sgn * .020, 1.190), (sgn * .030, 1.190), (sgn * .100, 1.330), (sgn * .090, 1.330)]
        s.face_mark(chest, SEAM, line)
        s.face_mark(chest, EDGE, [(sgn * .040, 1.345), (sgn * .118, 1.345), (sgn * .104, 1.400), (sgn * .050, 1.400)])
    s.face_mark(chest, SEAM, [(0, 1.262), (.022, 1.292), (0, 1.322), (-.022, 1.292)])
    spine = ((1.150, .093), (1.240, .111), (1.330, .119), (1.410, .111))
    for z, y in spine:
        s.tube(SEAM, CHEST, (-.030, y, z), (.030, y, z), ((0, .010), (1, .010)), 6)


def neon_head(s):
    """A wedge of a helmet with one lit band across it."""
    s.tube(UNDER, soft(THROAT), (0, .010, 1.480), (0, .004, 1.600), ((0, .044), (.5, .041), (1, .038)), 8)
    for sgn in (1, -1):
        s.tube(SEAM, soft(THROAT), (sgn * .050, .000, 1.485), (sgn * .046, .004, 1.600), ((0, .007), (1, .007)), 6)
    rows = ((1.572, .046, .070, -.030), (1.600, .084, .098, -.018), (1.675, .116, .122, -.004), (1.760, .124, .128, .002), (1.830, .108, .112, .008), (1.872, .056, .064, .012), (1.878, .012, .014, .012))
    skull = s.stack(PLATE, HEAD, rows, 10, .85)
    s.face_mark(skull, UNDER, [(-.060, 1.655), (-.034, 1.606), (.034, 1.606), (.060, 1.655)])
    for k in range(3):
        s.face_mark(skull, SEAM, box_mark((k - 1) * .022, 1.634, .006, .022))
    band = [(-.116, 1.752), (-.098, 1.716), (.098, 1.716), (.116, 1.752)]
    s.face_mark(skull, UNDER, [(-.118, 1.762), (-.102, 1.706), (.102, 1.706), (.118, 1.762)])
    s.face_mark(skull, VISOR, band)
    for side, sgn in (("L", 1), ("R", -1)):
        s.plate([(sgn * .026, -.1209, 1.729), (sgn * .050, -.1175, 1.726), (sgn * .056, -.1135, 1.744), (sgn * .030, -.1199, 1.740)], (0, .012, 0), "glow_white", f"Eye_{side}")
        s.tube(EDGE, HEAD, (sgn * .108, .010, 1.725), (sgn * .136, .014, 1.730), ((0, .040), (.7, .034), (1, .020)), 6)


def neon_limbs(s):
    for side, sgn in SIDES:
        up, low, hand, thigh, calf = (f"{bone}_{side}" for bone in ("upperarm", "lowerarm", "hand", "thigh", "calf"))
        s.ball(UNDER, up, other(SHOULDER, sgn), .060)
        s.tube(PLATE, up, (sgn * .185, .066, 1.450), (sgn * .330, .068, 1.446), ((0, .040), (.15, (.066, .058)), (.55, (.064, .056)), (1, .042)), 6)
        s.tube(SEAM, up, (sgn * .326, .068, 1.446), (sgn * .340, .068, 1.446), ((0, .036), (1, .036)), 6)
        s.tube(UNDER, up, (sgn * .330, .068, 1.441), (sgn * .450, .070, 1.441), ((0, .030), (1, .028)), 6)
        s.ball(STRUT, low, other(ELBOW, sgn), .038)
        s.tube(PLATE, low, (sgn * .490, .070, 1.441), (sgn * .742, .065, 1.441), ((0, .030), (.18, .048), (.75, .040), (1, .030)), 6)
        s.tube(EDGE, low, (sgn * .650, .066, 1.441), (sgn * .682, .066, 1.441), ((0, .0475), (1, .045)), 6)
        s.ball(UNDER, hand, other(WRIST, sgn), .026)
        s.tube(PLATE, hand, (sgn * .752, .070, 1.440), (sgn * .864, .070, 1.440), ((0, (.028, .015)), (.35, (.046, .021)), (1, (.051, .014))), 8, .7)
        s.ball(UNDER, thigh, other(HIP, sgn), .046)
        s.loft([ellipse((sgn * .089, 0, z), a, b, 6, X, Y) for z, a, b in ((.548, .026, .028), (.580, .042, .046), (.615, .056, .062), (.810, .076, .082), (.900, .060, .066))], PLATE, thigh)
        s.ball(STRUT, calf, other(KNEE, sgn), .048)
        s.loft([ellipse((sgn * .089, .036 - .035 * (z - .104) / .428, z), a, b, 6, X, Y) for z, a, b in ((.122, .032, .036), (.150, .046, .050), (.400, .060, .070), (.490, .042, .046))], PLATE, calf)
        s.loft([ellipse((sgn * .089, .0263, z), a, a + .006, 6, X, Y) for z, a in ((.215, .0535), (.231, .0545))], SEAM, calf)
        s.plate([(sgn * .060, -.050, .500), (sgn * .118, -.050, .500), (sgn * .108, -.060, .572), (sgn * .070, -.060, .572)], (0, .045, 0), EDGE, calf)
        s.ball(UNDER, f"foot_{side}", other(ANKLE, sgn), .038)
    fingers(s, STRUT, EDGE, {name: across for name, (_at, across) in FINGERS.items()}, .0100, .0095)
    foot(s, PLATE, SEAM, ((.108, .026, .062), (.085, .042, .092), (-.020, .050, .100), (TOE, .053, .066), (-.190, .044, .048), (-.240, .018, .034)), .016, 10)


def neon_crest(s):
    """Two blades swept back from the temples."""
    for sgn in (1, -1):
        s.plate([(sgn * .070, -.020, 1.835), (sgn * .060, .070, 1.850), (sgn * .080, .190, 1.930), (sgn * .084, .100, 1.905)], (sgn * .010, 0, 0), EDGE, HEAD)
        s.plate([(sgn * .066, .020, 1.842), (sgn * .060, .064, 1.846), (sgn * .078, .176, 1.9225)], (sgn * -.006, 0, -.002), SEAM, HEAD)


ROBOTS = {
    "tin": Robot("GP_Robot_Tin_01", "Tin robot", 1.80, (tin_trunk, tin_head, tin_limbs, tin_crest)),
    "modern": Robot("GP_Robot_Modern_01", "Modern robot", 1.74, (modern_trunk, modern_head, modern_limbs, modern_crest)),
    "neon": Robot("GP_Robot_Neon_01", "Neon robot", 1.82, (neon_trunk, neon_head, neon_limbs, neon_crest)),
}
CREST = "Crest"


def build_into(key, coll, clips):
    """One robot in the given collection with its clips keyed; returns its rig. Its height is without the crest."""
    robot = ROBOTS[key]
    *parts, crest = robot.draw
    rig = humanoid_rig.build(f"{robot.id}_Rig", coll)
    humanoid_rig.add_eyes(rig, {side: (other(EYE, sgn), other(EYE, sgn) + Vector((0, -.02, 0))) for side, sgn in (("L", 1), ("R", -1))})
    humanoid_rig.add_hand_slots(rig)
    body = Machine()
    for draw in parts:
        draw(body)
    mesh = body.make(robot.id, coll)
    quadruped_rig.bind(mesh, rig)
    rig.scale = (robot.height / max(v.z for v in body.verts),) * 3
    for clip in clips:
        fresh_people.key_clip(rig, clip, *gp_clips.CLIPS[clip])
    top = Machine()
    crest(top)
    extra = top.make(f"{robot.id}_{CREST}", coll)
    quadruped_rig.bind(extra, rig)
    extra["option_group"], extra["option"], extra["option_order"], extra["option_default"], extra["option_none"] = CREST, "Shown", 0, True, "None"
    return rig
