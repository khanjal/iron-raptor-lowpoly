"""For the hair, the nose, the neck, the wrist and the back: a small hat with a net, a flower, butterfly clips; a duck's bill, a carrot and a pig's snout; a ruff;
a corsage; a wind-up key, two foam swords and a sloth that holds on (docs/assets/briefs/worn.md, "For a party").

Run:  python art/scripts/worn_party.py
Each item's origin is its wear point, as in worn_hats.py, worn_head.py and worn_body.py.
"""

import sys
from math import cos, pi, radians, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import fresh_lib as lib
import holiday_lib as hol
import worn_body as body
import worn_forms as forms
import worn_lib as worn
from fresh_lib import Prop
from mathutils import Vector

PIECES, piece = lib.registry()
GOLD, STEEL, WHITE, YELLOW, BLACK, CREAM = "gold", "metal_galv", "paint_white", "paint_yellow", "black", "cream"
SKY, GREEN, PINK, ORANGE, VIOLET, BROWN = "tile_blue", "plant_green", "pink", "food_orange", "alien_violet", "dark_brown"
ROSE, WINE, FUR = "fabric_pink", "fabric_red", "teddy"
SIDES = (1, -1)


class Spot:
    """A place on something, with the way it faces: u across, v along, w outwards."""

    def __init__(self, at, out, up=(0, -1, 0)):
        self.at, self.out = Vector(at), Vector(out).normalized()
        self.across = Vector(up).cross(self.out).normalized()
        self.up = self.out.cross(self.across)

    def __call__(self, u, v, w=0.0):
        return self.at + self.across * u + self.up * v + self.out * w

    def slab(self, p, colour, outline, near, far, bevel=0.0):
        pts = lib.counter_clockwise(outline)
        levels = [(near, pts), (far - bevel, pts), (far, lib.inset(pts, bevel))] if bevel else [(near, pts), (far, pts)]
        lib.skin(p, colour, [[self(u, v, w) for u, v in ring] for w, ring in levels])

    def rings(self, p, colour, rows, n=10):
        """A round piece standing on the spot: (height, radius across, radius along) rows."""
        lib.skin(p, colour, [[self(a * cos(2 * pi * k / n), b * sin(2 * pi * k / n), w) for k in range(n)] for w, a, b in rows])


def on_hair(angle, y=0.0, lift=0.0):
    """A spot on the hair where a hair band lies: angle from the crown towards the left ear, in degrees."""
    t = radians(90 - angle)
    x, z = (half * abs(v) ** (2 / forms.BAND_BOX) * (1 if v >= 0 else -1) for half, v in ((forms.BAND_X, cos(t)), (forms.BAND_Z, sin(t))))
    out = Vector(((abs(x) / forms.BAND_X) ** (forms.BAND_BOX - 1) / forms.BAND_X * (1 if x >= 0 else -1), 0, (abs(z) / forms.BAND_Z) ** (forms.BAND_BOX - 1) / forms.BAND_Z)).normalized()
    return Spot(Vector((x, y, z)) + out * lift, out)


def petal(p, colour, place, turn, long, wide, rise, curl=.010, root=.006, thick=.0022):
    """A soft petal from the middle outwards, cupped, with a lip that falls back."""
    c, s = cos(turn), sin(turn)
    rows = []
    for t, w, h in ((0, .28, 0), (.35, .80, .55), (.70, 1, 1), (.92, .70, .85), (1, .30, .55)):
        r, half = root + (long - root) * t, wide / 2 * w
        top = [(r, -half, rise * h + curl * .35), (r, 0, rise * h), (r, half, rise * h + curl * .35)]
        rows.append([place(a * c - b * s, a * s + b * c, d) for a, b, d in (*top, *((a, b, d - thick) for a, b, d in top[::-1]))])
    lib.skin(p, colour, rows)


# ---- in the hair -----------------------------------------------------------------------------------------------------------------------

@piece("Fascinator")
def fascinator():
    """A little round hat worn to one side on a hidden band, with a curled feather and a stiff net over the brow: a wedding in the 1950s."""
    p = Prop("GW_Fascinator_01")
    lib.sweep(p, BLACK, [(x, 0, z * .995) for x, _y, z in forms.arch(low=.10)], .0040, n=4)
    spot = on_hair(24, y=-.034, lift=-.012)
    spot.rings(p, WINE, ((0, .074, .078), (.008, .078, .082), (.020, .072, .076), (.032, .052, .056), (.037, .022, .024)), n=14)
    spot.rings(p, BLACK, ((.0060, .0795, .0835), (.0150, .0765, .0805)), n=14)
    bow = on_hair(24, y=-.034, lift=.020)
    for s in SIDES:
        bow.slab(p, BLACK, [(0, -.010), (s * .030, -.022), (s * .034, 0), (s * .030, .016), (0, .006)], .002, .012, bevel=.003)
    bow.rings(p, BLACK, ((.000, .010, .011), (.016, .008, .009)), n=8)
    stem = [(.018, -.006, .012), (.034, -.012, .016), (.052, -.026, .040), (.062, -.040, .078), (.050, -.060, .108), (.020, -.074, .118), (-.006, -.072, .108)]
    path = [bow(*q) for q in stem]
    lib.sweep(p, WINE, path, [.0026, .0026, .0024, .0020, .0017, .0014, .0010], n=4)
    for k in range(2, 7):                                            # the vane, wider in the middle
        for s in SIDES:
            wide = (.014, .024, .027, .023, .012)[k - 2]
            a, b = path[k - 1], path[k]
            run = (b - a).normalized()
            out = (bow.across - run * bow.across.dot(run)).normalized() * s
            quad = [a, b, b + out * wide - run * .012, a + out * wide * .8 - run * .016]
            worn.two_sided(p, WINE, quad, apart=.0006)
    front = [Vector((x, y, z)) for x, y, z in ((-.060, -.110, .176), (-.020, -.146, .170), (.030, -.158, .160), (.078, -.146, .142), (.118, -.106, .124))]
    low = [Vector((x, y, z)) for x, y, z in ((-.088, -.152, .070), (-.036, -.190, .050), (.026, -.198, .044), (.088, -.180, .050), (.134, -.128, .066))]
    crown = [spot(u, v, .010) for u, v in ((-.066, .038), (-.036, .066), (.002, .078), (.040, .066), (.068, .036))]
    rows = [crown, front, low]
    for k in range(4):
        for a, b in zip(rows, rows[1:]):
            for q, r in ((a[k], b[k + 1]), (a[k + 1], b[k])):
                lib.rod(p, BLACK, q, r, .0009, n=3)
    lib.sweep(p, BLACK, low, .0012, n=3)
    return p


@piece("HairFlower")
def hair_flower():
    """A large hibiscus worn over the left ear, on a clip, with a leaf."""
    p = Prop("GW_HairFlower_01")
    spot = on_hair(58, y=-.014, lift=.002)
    spot.slab(p, GREEN, [(-.020, -.006), (.020, -.006), (.020, .006), (-.020, .006)], -.012, .006)
    for k in range(5):
        petal(p, ROSE, spot, 2 * pi * k / 5 + .3, .058, .052, .018)
    spot.rings(p, WINE, ((.000, .010, .010), (.012, .012, .012), (.018, .006, .006)), n=8)
    lib.sweep(p, YELLOW, [spot(0, 0, .014), spot(.004, .006, .034), spot(.006, .014, .050)], [.0032, .0028, .0024], n=5)
    for k in range(5):
        a = 2 * pi * k / 5
        worn.pearl(p, YELLOW, spot(.006 + .0052 * cos(a), .014 + .0052 * sin(a), .051), .0030)
    for turn in (-.25, 2.6):
        petal(p, GREEN, on_hair(58, y=-.014, lift=-.004), turn, .074, .026, .006, root=.020)
    return p


@piece("ButterflyClips")
def butterfly_clips():
    """Four small butterfly clips in bright colors, two on each side."""
    p = Prop("GW_ButterflyClips_01")
    upper = [(.0015, .002), (.006, .016), (.017, .022), (.024, .015), (.020, .004), (.008, -.001)]
    lower = [(.0015, 0), (.012, -.003), (.018, -.010), (.012, -.018), (.004, -.012)]
    for angle, y, colour in ((36, -.014, VIOLET), (58, .012, SKY), (-36, -.014, SKY), (-58, .012, VIOLET)):
        spot = on_hair(angle, y=y, lift=-.001)
        spot.slab(p, STEEL, [(-.004, -.016), (.004, -.016), (.004, .016), (-.004, .016)], -.010, .003)
        lib.sweep(p, STEEL, [spot(0, -.015, .005), spot(0, 0, .007), spot(0, .014, .005)], [.0016, .0032, .0022], n=5)
        for s in SIDES:
            tilt = Spot(spot(0, 0, .0045), spot.out - spot.across * s * .45, up=spot.up)
            for outline, tone in ((upper, colour), (lower, PINK)):
                tilt.slab(p, tone, [(s * u, v) for u, v in outline], .0004, .0030, bevel=.0008)
    return p


# ---- on the nose ---------------------------------------------------------------------------------------------------------------------

def across(y, z, half, tall, n=10):
    """An upright oval at depth y."""
    return [(half * cos(2 * pi * k / n), y, z + tall * sin(2 * pi * k / n)) for k in range(n)]


def on_face(near, far, k):
    """Places on one side of a piece drawn through rings: u across the side (0 to 1), t from the near ring to the far one."""
    a, b, c, d = (Vector(q) for q in (near[k], near[(k + 1) % len(near)], far[k], far[(k + 1) % len(far)]))
    return lambda u, t: a.lerp(b, u).lerp(c.lerp(d, u), t)


@piece("DuckBill")
def duck_bill():
    """A duck's bill that sits on the nose: a broad upper half over a shorter lower one."""
    p = Prop("GW_DuckBill_01")
    upper = [across(y, z, half, tall) for y, z, half, tall in ((.006, -.036, .027, .034), (-.020, -.040, .033, .030), (-.046, -.050, .034, .017), (-.072, -.055, .041, .010), (-.092, -.054, .041, .007), (-.104, -.052, .026, .004))]
    lib.skin(p, ORANGE, upper)
    lib.skin(p, "golden", [across(y, z, half, tall) for y, z, half, tall in ((.004, -.066, .022, .008), (-.040, -.069, .029, .0062), (-.070, -.0705, .034, .0052), (-.084, -.069, .020, .0032))])
    for u in (.22, .78):   # on top, the one side that is flat
        worn.mark(p, BROWN, [(u + .11 * cos(2 * pi * i / 6), .74 + .15 * sin(2 * pi * i / 6)) for i in range(6)], on_face(upper[1], upper[2], 2))
    return p


@piece("CarrotNose")
def carrot_nose():
    """A snowman's nose: a carrot, a little crooked."""
    p = Prop("GW_CarrotNose_01")
    path = ((.004, -.044, 0, .0235), (-.020, -.045, 0, .0220), (-.042, -.047, .001, .0178), (-.064, -.0495, .003, .0135), (-.086, -.0505, .003, .0090), (-.104, -.0500, .001, .0040))
    rings = [[(x + r * cos(2 * pi * k / 8), y, z + r * sin(2 * pi * k / 8)) for k in range(8)] for y, z, x, r in path]
    lib.skin(p, ORANGE, rings)
    for row, side, t in ((0, 1, .8), (1, 2, .6), (1, 0, .3), (1, 3, .9), (2, 1, .5), (2, 3, .4), (3, 2, .5), (3, 0, .3)):
        worn.mark(p, "rust", [(.10, t), (.50, t - .11), (.90, t), (.50, t + .11)], on_face(rings[row], rings[row + 1], side))
    return p


@piece("PigSnout")
def pig_snout():
    """A pig's snout with two nostrils."""
    p = Prop("GW_PigSnout_01")
    lib.skin(p, PINK, [across(y, -.046, half, tall, 12) for y, half, tall in ((.006, .029, .026), (-.018, .027, .024), (-.034, .030, .0265), (-.040, .033, .029), (-.048, .033, .029), (-.052, .029, .025))])
    for s in SIDES:
        worn.mark(p, WINE, [(s * .0115 + .0052 * cos(2 * pi * k / 8), -.046 + .0092 * sin(2 * pi * k / 8)) for k in range(8)], worn.front(-.052))
    return p


# ---- neck and wrist ------------------------------------------------------------------------------------------------------------------

@piece("Ruff")
def ruff():
    """A starched collar of deep folds, as worn four hundred years ago."""
    p = Prop("GW_Ruff_01")
    folds, rows = 26, []
    for r, high in ((.060, .004), (.088, .0125), (.118, .0190), (.138, .0200)):
        for_ring = []
        for k in range(folds * 2):
            a = 2 * pi * k / (folds * 2) - pi / 2
            lift = high if k % 2 else -high
            for_ring.append(Vector((r * 1.04 * cos(a), .010 + r * sin(a), .030 + lift + .05 * (r - .060) * sin(a))))
        rows.append(for_ring)
    down = Vector((0, 0, .0035))
    hol.surface(p, [[q + down for q in row] for row in rows[::-1]], lambda _i, _j: WHITE)
    hol.surface(p, [[q - down for q in row] for row in rows[::-1]], lambda _i, _j: CREAM, flip=True)
    hol.surface(p, [[q - down for q in rows[-1]], [q + down for q in rows[-1]]], lambda _i, _j: CREAM)
    lib.skin(p, GOLD, [[(r * 1.04 * cos(2 * pi * k / 20), .010 + r * sin(2 * pi * k / 20), z) for k in range(20)] for r, z in ((.058, .014), (.066, .018), (.066, .042), (.058, .046))], wrap=True)
    return p


@piece("Corsage")
def corsage():
    """A rose with two buds on a ribbon round the wrist."""
    p = Prop("GW_Corsage_01")
    body.wristband(p, SKY, width=.016, thick=.004)
    top = Spot((0, 0, forms.WRIST + .002), (0, 0, 1), up=(1, 0, 0))
    for turn in (.4, 2.2, 3.9):
        petal(p, GREEN, top, turn, .036, .016, .004, root=.006)
    for ring, (count, long, wide, rise, base) in enumerate(((5, .024, .028, .008, .002), (4, .016, .022, .015, .004))):
        spot = Spot(top(0, 0, base), top.out, up=(1, 0, 0))
        for k in range(count):
            petal(p, CREAM if ring % 2 else WHITE, spot, 2 * pi * k / count + ring * .5, long, wide, rise, root=.002)
    top.rings(p, CREAM, ((.006, .005, .005), (.017, .0085, .0085), (.026, .0070, .0070), (.030, .0030, .0030)), n=7)
    for u, v in ((.026, .016), (-.022, .022)):
        lib.sweep(p, GREEN, [top(u * .3, v * .3, .001), top(u, v, .008)], .0018, n=4)
        bud = Spot(top(u, v, .007), top.out + (top.across * u + top.up * v) * 12, up=(1, 0, 0))
        bud.rings(p, WHITE, ((0, .0030, .0030), (.006, .0062, .0062), (.013, .0045, .0045), (.018, .0012, .0012)), n=6)
    for s in SIDES:
        lib.sweep(p, SKY, [(s * .004, -.030, forms.WRIST * .72), (s * .008, -.046, forms.WRIST * .30), (s * .013, -.050, -.018)], [.0022, .0038, .0044], n=4)
    return p


# ---- on the back ---------------------------------------------------------------------------------------------------------------------

@piece("WindUpKey")
def wind_up_key():
    """The key of a clockwork toy, in the middle of the back."""
    p = Prop("GW_WindUpKey_01")
    z = -.190
    lib.lathe(p, STEEL, [(.000, .030), (.014, .030), (.018, .024)], centre=(0, z), axis="y", n=12)
    lib.lathe(p, GOLD, [(.014, .0100), (.088, .0100)], centre=(0, z), axis="y", n=8)
    lib.lathe(p, GOLD, [(.040, .0140), (.050, .0140)], centre=(0, z), axis="y", n=8)
    lib.lathe(p, GOLD, [(.084, .0190), (.118, .0190)], centre=(0, z), axis="y", n=8)
    for s in SIDES:
        outer, inner = ([(s * (.062 + a * cos(t)), z + b * sin(t)) for t in (2 * pi * k / 14 for k in range(14))] for a, b in ((.050, .046), (.024, .022)))
        outer, inner = (lib.counter_clockwise(q) for q in (outer, inner))
        lib.frame(p, GOLD, outer, inner, .092, .110, bevel=.003, plane="y")
    return p


@piece("FoamSwords")
def foam_swords():
    """Two foam toy swords crossed on the back."""
    p = Prop("GW_FoamSwords_01")
    body.thin_straps(p, BROWN)
    lib.block(p, BROWN, (-.070, .006, -.282), (.070, .022, -.190), cut=.003)
    for s, y, blade in ((1, .034, SKY), (-1, .062, ORANGE)):
        long = Vector((s * .64, 0, .77)).normalized()
        wide = Vector((long.z, 0, -long.x))
        mid = Vector((0, y, -.215))

        def at(a, b, c, long=long, wide=wide, mid=mid):
            return mid + long * a + wide * b + Vector((0, c, 0))
        rows = ((-.310, .004, .003), (-.285, .017, .008), (.110, .019, .009))
        lib.skin(p, blade, [[at(a, b, c) for b, c in ((-w, 0), (-w * .35, -t), (w * .35, -t), (w, 0), (w * .35, t), (-w * .35, t))] for a, w, t in rows])
        lib.skin(p, YELLOW, [[at(a, b, c) for b, c in ((-.050, -.011), (.050, -.011), (.050, .011), (-.050, .011))] for a in (.108, .130)])
        lib.sweep(p, BLACK, [at(.128, 0, 0), at(.205, 0, 0)], .0105, n=7)
        worn.pearl(p, YELLOW, at(.214, 0, 0), .0165, n=8)
        loop = ((-.024, 0), (-.010, -.0125), (.010, -.0125), (.024, 0), (.010, .0125), (-.010, .0125))
        lib.skin(p, BROWN, [[at(a, b, c) for b, c in loop] for a in (-.064, -.036)])
    lib.block(p, BROWN, (.020, .020, -.264), (.044, .056, -.242), cut=.002)                      # holds the outer loop off the plate
    return p


@piece("SlothPack")
def sloth_pack():
    """A plush sloth that holds on to the shoulders: a small bag in disguise."""
    p = Prop("GW_SlothPack_01")
    ways = forms.away(forms.STRAP, forms.STRAP_MIDDLE)
    for path, face in ((forms.STRAP, ways), (worn.mirror(forms.STRAP), worn.mirror(ways))):
        worn.ribbon(p, FUR, path, face, .032, .013)
    for s in SIDES:
        lib.sweep(p, FUR, [(s * .086, .012, -.066), (s * .078, .032, -.090), (s * .050, .050, -.150)], [.017, .024, .030], n=6)                 # the shoulders
        lib.sweep(p, FUR, [(s * .142, .016, -.362), (s * .100, .046, -.345), (s * .070, .060, -.330)], [.014, .018, .020], n=5)
    lib.skin(p, FUR, [[(a * cos(2 * pi * k / 10), y + b * sin(2 * pi * k / 10), z) for k in range(10)]
                       for z, a, b, y in ((-.400, .050, .034, .050), (-.380, .100, .056, .062), (-.310, .128, .070, .074), (-.230, .118, .066, .070), (-.160, .088, .052, .056), (-.125, .056, .036, .044))])
    head = (.078, -.078)
    lib.skin(p, FUR, [[(a * cos(2 * pi * k / 10), head[0] + b * sin(2 * pi * k / 10), head[1] + h) for k in range(10)]
                       for h, a, b in ((-.072, .030, .028), (-.054, .070, .060), (-.008, .090, .072), (.036, .074, .060), (.058, .034, .030))])
    face = Spot((0, head[0] + .050, head[1] - .006), (0, 1, 0), up=(0, 0, 1))
    face.rings(p, CREAM, ((0, .070, .050), (.018, .066, .046), (.030, .046, .032)), n=10)
    for s in SIDES:
        patch = Spot(face(s * .030, .003, .0270), face.out + face.across * s * .24, up=(-s * .45, 0, 1))
        patch.rings(p, BROWN, ((-.008, .029, .0165), (.0050, .025, .0135)), n=8)
        patch.rings(p, BLACK, ((.0045, .0075, .0075), (.0098, .0044, .0044)), n=6)
        foot = Vector((s * .098, .112, -.372))
        lib.sweep(p, FUR, [(s * .086, .080, -.340), foot, foot + Vector((s * .012, .030, .004))], [.032, .030, .024], n=6)
        for k in (-1, 0, 1):
            tip = foot + Vector((s * .012 + k * .012, .026, .004))
            lib.sweep(p, CREAM, [tip, tip + Vector((0, .010, .010)), tip + Vector((0, .008, .024))], [.0050, .0044, .0014], n=4)
    face.rings(p, BLACK, ((.026, .0130, .0090), (.0370, .0080, .0056)), n=6)
    lib.sweep(p, BLACK, [face(u, v, w) for u, v, w in ((-.024, -.015, .0265), (-.012, -.0215, .0300), (.012, -.0215, .0300), (.024, -.015, .0265))], .0018, n=4)
    lib.sweep(p, BROWN, [(.060, .1085, -.190), (.050, .1290, -.240), (.037, .1342, -.240), (-.037, .1342, -.240), (-.050, .1290, -.240), (-.060, .1085, -.190)], .0026, n=3)
    return p


if __name__ == "__main__":
    common.palette_image()
    lib.run(PIECES, worn.FOLDER)
