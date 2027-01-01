"""Hats (docs/assets/briefs/worn.md). Each is built round the head's room in worn_forms.py; its origin is the middle of the head at the hat's line.

Run:  python art/scripts/worn_hats.py
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import fresh_lib as lib
import holiday_lib as hol
import worn_lib as worn
from fresh_lib import Prop
from mathutils import Vector

PIECES, piece = lib.registry()


def peak(p, colour, under, reach, half=5, drop=.030, start=(1.05, -.006), rise=0.0):
    """A cap's peak: from the rim's front columns out over the eyes, its sides bent down."""
    rim = worn.ring(start[0], start[1])
    columns = [rim[k % 16] for k in range(-half + 1, half)]
    wide = max(abs(q.x) for q in columns)
    rows = []
    for share in (1.0, .62, .25, -.06):
        row = []
        for q in columns:
            side = q.x / wide
            out = reach * share * (1 - abs(side) ** 2.6) ** .5 if share > 0 else reach * share
            row.append(Vector((q.x * (1 - .05 * max(share, 0)), q.y - out, q.z - drop * side * side * max(share, 0) + rise * max(share, 0) * (1 - side * side))))
        rows.append(row)
    worn.plate(p, rows, colour, under, (0, 0, .005))


@piece("BaseballCap")
def baseball_cap():
    p = Prop("GW_BaseballCap_01")
    rows = [worn.ring(s, z) for s, z in ((1.045, -.016), (1.055, .030), (1.035, .072), (.90, .112), (.62, .142), (.24, .158))]
    worn.shell(p, rows, lambda i, j: "paint_white" if j in (14, 15, 0, 1) and i < 3 else "label_blue", "linen", top=(0, 0, .162))
    lib.lathe(p, "navy", [(.156, .010), (.164, .009), (.168, .004)], n=8)
    peak(p, "navy", "navy", .088)
    return p

def crown(p, rows, paint, lining, top, lift=0.0):
    """A crown from (scale, height) rows, the lower ones tipped with the brim."""
    rings = [worn.ring(scale, z, lift if z < .03 else 0.0) for scale, z in rows]
    worn.shell(p, rings, paint, lining, top=top)


def bands(colour, band, rows=1):
    """A crown in one colour with a hat band in its lowest rows."""
    return lambda i, _j: band if i < rows else colour


@piece("PompomBeanie")
def pompom_beanie():
    p = Prop("GW_PompomBeanie_01")
    rows = [worn.ring(s, z) for s, z in ((1.05, .036), (1.045, .074), (.93, .112), (.66, .146), (.28, .164))]
    worn.shell(p, rows, lambda i, _j: "berry_red", "book_red", top=(0, 0, .168))
    cuff = [worn.ring(s, z) for s, z in ((1.03, -.034), (1.11, -.030), (1.12, .030), (1.07, .042), (1.03, .040))]
    hol.surface(p, [*cuff, cuff[0]], lambda _i, j: "paint_white" if j % 2 else "linen")
    for k in range(3):                                       # a ball of yarn: three turned over one another
        turn = Vector((.006 * cos(2 * pi * k / 3), .006 * sin(2 * pi * k / 3), .196 + .003 * k))
        hol.ball(p, "paint_white" if k else "linen", turn, .033 - .002 * k, n=7 + k)
    return p


@piece("Fedora")
def fedora():
    """A soft brim turned down in front, and a crown creased along the top and pinched at the front."""
    p = Prop("GW_Fedora_01")
    rim = worn.ring(1.05, .002)
    edge = [Vector((q.x * 1.42, q.y * 1.36, .010 - .016 * max(0.0, -q.y / .16) + .010 * max(0.0, q.y / .16))) for q in rim]
    worn.brim(p, rim, edge, "fabric_brown", "dark_brown")
    rows = [worn.ring(s, z) for s, z in ((1.05, -.004), (1.045, .030), (1.01, .075), (.93, .118), (.80, .142))]
    for i, pinch in ((3, .80), (4, .62)):                    # the pinch: the front drawn in from both sides
        for j in (1, 2, 14, 15):
            rows[i][j].x *= pinch
    for q in rows[4]:
        q.z -= .018 * max(0.0, q.y / .16)
    worn.shell(p, rows, bands("fabric_brown", "black"), "dark_brown", top=(0, .01, .116))
    return p


@piece("CowboyHat")
def cowboy_hat():
    p = Prop("GW_CowboyHat_01")
    rim = worn.ring(1.05, .002)
    middle = [Vector((q.x * 1.36, q.y * 1.34, .003 + .12 * max(0.0, abs(q.x) - .09))) for q in rim]
    edge = [Vector((q.x * 1.66, q.y * 1.62, .004 - .012 * abs(q.y) / .16 + .55 * max(0.0, abs(q.x) - .06))) for q in rim]
    worn.brim(p, rim, [middle, edge], "tan", "teddy")
    rows = [worn.ring(s, z) for s, z in ((1.05, -.004), (1.045, .026), (1.00, .080), (.92, .130), (.74, .164))]
    for i, pinch in ((3, .84), (4, .70)):
        for j in (1, 2, 14, 15):
            rows[i][j].x *= pinch
    worn.shell(p, rows, bands("tan", "leather_brown"), "teddy", top=(0, 0, .136))
    worn.flat(p, "gold", lib.chamfered(0, .011, .014, .010, .004), -.160, .012)
    return p


@piece("BucketHat")
def bucket_hat():
    p = Prop("GW_BucketHat_01")
    rim = worn.ring(1.05, .006)
    edge = [Vector((q.x * 1.30, q.y * 1.30, -.032)) for q in rim]
    worn.brim(p, rim, edge, "fabric_mustard", "golden")
    rows = [worn.ring(s, z) for s, z in ((1.05, -.002), (1.04, .012), (1.00, .078), (.93, .124))]
    worn.shell(p, rows, bands("fabric_mustard", "golden"), "golden", top=(0, 0, .136))
    return p


@piece("Beret")
def beret():
    """A headband and a wide soft disc slid to one side."""
    p = Prop("GW_Beret_01")
    def slid(scale, z, over):
        return [q + Vector((.030 * over, .010 * over, -.110 * over * q.x * 1.6)) for q in worn.ring(scale, z)]

    rows = [slid(s, z, k) for s, z, k in ((1.04, -.004, 0), (1.05, .018, .1), (1.34, .052, .9), (1.32, .084, 1), (1.02, .124, 1), (.50, .146, 1))]
    worn.shell(p, rows, bands("fabric_red", "black"), "black", top=(.030, .010, .150), lined=2)
    lib.sweep(p, "fabric_red", [(.030, .010, .145), (.032, .010, .168), (.038, .010, .176)], .005, n=5)
    return p


@piece("FlatCap")
def flat_cap():
    """Its top slopes from a high back to a short stiff peak that it lies on."""
    p = Prop("GW_FlatCap_01")
    def sloped(scale, z, slope, ahead=0.0):
        return [Vector((q.x, q.y - ahead, z + slope * (q.y + .158))) for q in worn.ring(scale, 0)]

    rows = [sloped(s, z, k, a) for s, z, k, a in ((1.045, -.010, 0, 0), (1.10, .020, .06, .012), (1.12, .060, .10, .016), (1.00, .100, .09, .010), (.62, .136, .05, 0))]
    worn.shell(p, rows, lambda _i, j: "wood_grey" if min(j, 15 - j) % 4 < 2 else "dead_wood", "dark_brown", top=(0, .01, .150), lined=2)
    peak(p, "dark_brown", "dark_brown", .058, half=5, drop=.022, start=(1.07, .004))
    hol.ball(p, "dark_brown", (0, .01, .150), .009, n=6)
    return p


@piece("TopHat")
def top_hat():
    p = Prop("GW_TopHat_01")
    rim = worn.ring(1.05, .002)
    edge = [Vector((q.x * 1.38, q.y * 1.30, .002 + .16 * max(0.0, abs(q.x) - .07))) for q in rim]
    worn.brim(p, rim, edge, "black", "rubber")
    rows = [worn.ring(s, z) for s, z in ((1.05, -.004), (1.03, .036), (.99, .130), (1.04, .232))]
    worn.shell(p, rows, bands("black", "berry_red"), "rubber", top=(0, 0, .234))
    return p


@piece("SunHat")
def sun_hat():
    """Woven straw: rings of two shades in a wide brim, and a ribbon."""
    p = Prop("GW_SunHat_01")
    rim = worn.ring(1.05, .002)
    rings = [[Vector((q.x * k, q.y * k, z + .012 * cos(4 * pi * j / 16) * (k - 1))) for j, q in enumerate(rim)] for k, z in ((1.28, -.004), (1.52, -.012), (1.78, -.024))]
    worn.brim(p, rim, rings, "straw", "hay")
    rows = [worn.ring(s, z) for s, z in ((1.05, -.004), (1.04, .034), (1.00, .080), (.84, .122), (.48, .146))]
    worn.shell(p, rows, lambda i, _j: "fabric_pink" if i == 0 else ("straw" if i % 2 else "hay"), "hay", top=(0, 0, .152))
    return p


@piece("Visor")
def visor():
    """An open-topped sports visor: a padded band and a long peak."""
    p = Prop("GW_Visor_01")
    rows = [worn.ring(s, z) for s, z in ((1.05, -.014), (1.055, .030), (1.01, .032), (1.005, -.014))]
    hol.surface(p, [*rows, rows[0]], lambda i, _j: "tennis_yellow" if i < 2 else "paint_white")
    peak(p, "tennis_yellow", "fabric_green", .100, drop=.030)
    return p


@piece("ChefHat")
def chef_hat():
    """A tall band and a full pleated top that flops over it."""
    p = Prop("GW_ChefHat_01")
    def pleated(scale, z):
        return [Vector((q.x * (1.05 if j % 2 else .95), q.y * (1.05 if j % 2 else .95), z)) for j, q in enumerate(worn.ring(scale, z))]

    rows = [worn.ring(1.05, -.014), worn.ring(1.05, .070), pleated(1.30, .118), pleated(1.38, .172), pleated(1.14, .218), pleated(.54, .236)]
    worn.shell(p, rows, lambda i, _j: "linen" if i == 0 else "enamel_white", "linen", top=(0, 0, .234), lined=2)
    return p


@piece("WizardHat")
def wizard_hat():
    """A floppy brim and a tall cone that bends over at the tip, with stars cut from gold cloth."""
    p = Prop("GW_WizardHat_01")
    rim = worn.ring(1.05, .002)
    edge = [Vector((q.x * 1.62, q.y * 1.58, -.012 + .010 * cos(6 * pi * j / 16))) for j, q in enumerate(rim)]
    worn.brim(p, rim, edge, "grape_purple", "navy")
    rows = []
    for scale, z, x, y in ((1.05, -.004, 0, 0), (1.03, .036, 0, 0), (.92, .110, 0, 0), (.66, .190, .004, .006), (.42, .262, .014, .020), (.22, .318, .040, .046)):
        rows.append([q + Vector((x, y, 0)) for q in worn.ring(scale, z)])
    worn.shell(p, rows, bands("grape_purple", "gold"), "navy", top=(.082, .088, .350))
    for side, z, size in ((.5, .078, .021), (2.5, .138, .017), (-2.5, .070, .018), (5.5, .074, .021), (-5.5, .142, .017), (-.5, .146, .014)):
        patch(p, rows, side * pi / 8, z, worn.star(5, size, size * .45), "glow_amber", painted=True)       # (each within one side of the cone)
    return p


def patch(p, rows, turn, z, outline, colour, painted=False):
    """A flat cut-out on a crown, set in or only painted: laid on the surface at `turn` radians from the front and height z, in the plane it has there."""
    def at(angle, height):
        for low, high in zip(rows, rows[1:]):
            if low[0].z <= height <= high[0].z:
                share = (height - low[0].z) / (high[0].z - low[0].z)
                ring = [a.lerp(b, share) for a, b in zip(low, high)]
                place = angle / (2 * pi) * 16 % 16
                return ring[int(place)].lerp(ring[(int(place) + 1) % 16], place % 1)
        raise ValueError("no surface there")

    middle = at(turn, z)
    along = (at(turn + .12, z) - at(turn - .12, z)).normalized()
    up = at(turn, z + .012) - at(turn, z - .012)
    up = (up - along * up.dot(along)).normalized()
    out = along.cross(up)
    if painted:
        worn.mark(p, colour, outline, lambda u, v: middle + along * u + up * v)
        return
    front = [middle + along * u + up * v + out * .0025 for u, v in outline]
    if lib.area(outline) < 0:
        front.reverse()
    lib.skin(p, colour, [[q - out * .0085 for q in front], front])


@piece("Crown")
def gold_crown():
    """A king's circlet: eight points with pearls, a jewelled band and a velvet cap inside."""
    p = Prop("GW_Crown_01")
    tops = [.112 if j % 2 == 0 else .058 for j in range(16)]
    outer = [worn.ring(1.05, -.006), worn.ring(1.06, .034), [Vector((q.x * 1.08, q.y * 1.08, t)) for q, t in zip(worn.ring(1.05, 0), tops)]]
    inner = [[Vector((q.x * .965, q.y * .965, q.z - (.003 if i == 2 else 0))) for q in row] for i, row in enumerate(outer)]
    hol.surface(p, [*outer, *inner[::-1], outer[0]], lambda _i, _j: "gold")
    for j, q in enumerate(outer[2]):
        if j % 2 == 0:
            worn.pearl(p, "paint_white", q + Vector((0, 0, .004)), .0095)
    for j in range(16):
        side = 2 * pi * j / 16
        if j % 2 == 0:
            patch(p, outer[:2], side, .014, [(0, -.014), (.011, 0), (0, .014), (-.011, 0)], "berry_red" if j % 4 == 0 else "label_blue", .005)
    crown(p, ((1.00, .010), (.99, .060), (.90, .100), (.62, .126)), "fabric_red", "book_red", (0, 0, .134))
    return p


@piece("PropellerCap")
def propeller_cap():
    p = Prop("GW_PropellerCap_01")
    colours = ("berry_red", "paint_yellow", "truck_blue", "tractor_green")
    rows = [worn.ring(s, z) for s, z in ((1.045, -.014), (1.05, .030), (1.01, .072), (.86, .110), (.56, .138), (.20, .150))]
    worn.shell(p, rows, lambda _i, j: colours[j // 2 % 4], "linen", top=(0, 0, .153))
    peak(p, "berry_red", "berry_red", .062)
    lib.lathe(p, "metal_galv", [(.148, .010), (.160, .005), (.186, .005)], n=6)
    for side in (1, -1):                                     # the blades, pitched opposite ways
        ring = [[(side * x, side * (-w), .186 - w * .5), (side * x, side * w, .186 + w * .5), (side * x, side * w, .189 + w * .5), (side * x, side * (-w), .189 - w * .5)]
                for x, w in ((.004, .006), (.040, .017), (.078, .020), (.092, .010))]
        lib.skin(p, "food_orange", ring)
    hol.ball(p, "metal_galv", (0, 0, .190), .009, n=6)
    return p


@piece("GraduationCap")
def graduation_cap():
    p = Prop("GW_GraduationCap_01")
    crown(p, ((1.05, -.014), (1.05, .050), (1.00, .120)), "navy", "black", (0, 0, .122))
    half = .172
    lib.prism(p, "navy", [(0, -half * 1.3), (half * 1.3, 0), (0, half * 1.3), (-half * 1.3, 0)], .122, .131, bevel=.002)
    lib.lathe(p, "gold", [(.129, .012), (.137, .010), (.140, .004)], n=8)
    lib.sweep(p, "gold", [(0, 0, .135), (.090, -.050, .1345), (.138, -.076, .1345), (.146, -.081, .124), (.147, -.081, .060)], .0036, n=5)
    lib.lathe(p, "gold", [(.064, .005), (.056, .009), (.046, .006), (.040, .010), (.000, .015)], centre=(.147, -.081), n=8)
    return p


@piece("SantaHat")
def santa_hat():
    """A fur band and a red cone that falls over to one side with a white ball."""
    p = Prop("GW_SantaHat_01")
    path = ((1.05, .020, 0, 0, 0), (1.01, .070, 0, 0, 0), (.86, .120, .006, 0, .1), (.64, .158, .030, .006, .5), (.44, .172, .078, .014, 1.1), (.30, .150, .126, .020, 1.9))
    rows = []
    for scale, z, x, y, lean in path:
        rows.append([Vector((x + q.x * cos(lean), y + q.y, z - q.x * sin(lean))) for q in worn.ring(scale, 0)])
    worn.shell(p, rows, "cloth_red", "book_red", top=(.158, .024, .104), lined=2)
    cuff = [worn.ring(s, z) for s, z in ((1.02, -.028), (1.13, -.026), (1.17, .002), (1.13, .034), (1.00, .038))]
    hol.surface(p, [*cuff, cuff[0]], lambda _i, _j: "paint_white")
    hol.ball(p, "paint_white", (.162, .025, .086), .034, n=8)
    return p


# ---- flowers -----------------------------------------------------------------------------------------------------------------------

@piece("FlowerCrown")
def flower_crown():
    """A twisted vine with flowers, larger in front."""
    p = Prop("GW_FlowerCrown_01")
    vine = [q + Vector((0, 0, .010 + (.005 if j % 2 else -.005))) for j, q in enumerate(worn.ring(1.03, 0))]
    lib.sweep(p, "leaf_dark", vine, .008, n=5, closed=True)
    flowers = ("fabric_pink", "paint_white", "fabric_pink", "lemon")
    for j, q in enumerate(vine):
        out = Vector((q.x, q.y, 0)).normalized()
        front = 1.25 if j in (15, 0, 1) else .95
        if j % 2 == 0:
            worn.blossom(p, q + out * .008, out, .026 * front, flowers[j // 2 % 4], "gold")
        else:
            worn.leaf_pair(p, q, out)
    return p


if __name__ == "__main__":
    common.palette_image()
    lib.run(PIECES, worn.FOLDER)
