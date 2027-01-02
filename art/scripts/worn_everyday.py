"""What people wear on an ordinary day: a head scarf, a turban, a head wrap, a kippah, a bike helmet, a hard hat, a sweatband, hearing aids, earbuds, a pencil behind
the ear, a face mask, a travel pillow, headphones round the neck, a stethoscope, a camera on its strap, a tape measure and two pins
(docs/assets/briefs/worn.md, "Everyday").

Run:  python art/scripts/worn_everyday.py
Each item's origin is its wear point, as in worn_hats.py, worn_head.py and worn_body.py.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import fresh_lib as lib
import holiday_lib as hol
import worn_forms as forms
import worn_lib as worn
from decor_shapes import blob
from fresh_lib import Prop
from mathutils import Vector

PIECES, piece = lib.registry()
WHITE, BLACK, RED, GOLD, STEEL, DARK, RUBBER, CREAM, NAVY = "paint_white", "black", "berry_red", "gold", "metal_galv", "metal_dark", "rubber", "cream", "navy"
GOLDEN, TEAL, SKY, YELLOW, ORANGE, BLUE, GREEN, PINK, PURPLE = "golden", "trailer_teal", "tile_blue", "paint_yellow", "food_orange", "label_blue", "apple_green", "pink", "alien_violet"


def double(p, rows, paint, lining, wall=.03):
    """Cloth all round from rings (the first is the open edge): an outside, an inside drawn in by a share of each ring, and the fold between them."""
    inner = []
    for row in rows:
        centre = worn.middle(row)
        inner.append([centre + (q - centre) * (1 - wall) for q in row])
    hol.surface(p, rows, paint if callable(paint) else lambda _i, _j: paint)
    hol.surface(p, inner, lambda _i, _j: lining, flip=True)
    hol.surface(p, [inner[0], rows[0]], lambda _i, _j: lining)


# ---- heads ---------------------------------------------------------------------------------------------------------------------------

@piece("HeadScarf")
def head_scarf():
    """A head scarf that frames the face, covers hair, ears and neck, and lies on the shoulders. Made for a head whose hair is left out under it."""
    p = Prop("GW_HeadScarf_01")
    n = 18

    def loop(y, slope, half, low, high, box=2.3):
        """An upright ring round the head, the opening for the face or a slice further back: its front leans by slope."""
        power, mid, tall, out = 2 / box, (low + high) / 2, (high - low) / 2, []
        for k in range(n):
            u, v = (abs(t) ** power * (1 if t >= 0 else -1) for t in (cos(2 * pi * k / n), sin(2 * pi * k / n)))
            out.append(Vector((-half * u, y - slope * v, mid + tall * v)))
        return out
    hood = [loop(-.116, .010, .090, -.226, -.006), loop(-.090, .010, .126, -.246, .060), loop(-.020, 0, .146, -.258, .132), loop(.064, 0, .148, -.258, .142), loop(.142, 0, .128, -.244, .116),
            loop(.184, 0, .076, -.180, .060)]
    double(p, hood, TEAL, TEAL, wall=.02)
    hol.fan(p, TEAL, hood[-1], worn.middle(hood[-1]) + Vector((0, .006, 0)))
    lib.sweep(p, TEAL, hood[0], .0060, n=5, closed=True)
    drape = [[Vector((rx * sin(2 * pi * k / n), cy - ry * cos(2 * pi * k / n), z - dip * cos(2 * pi * k / n) ** 2)) for k in range(n)]
             for rx, ry, cy, z, dip in ((.226, .186, .006, -.338, .050), (.184, .164, .010, -.300, .030), (.132, .132, .014, -.262, .012), (.108, .112, .016, -.214, 0))]
    double(p, drape, TEAL, TEAL)
    lib.sweep(p, TEAL, [(.060, -.104, -.222), (.112, -.108, -.250), (.150, -.100, -.288)], [.012, .016, .006], n=6)
    hol.ball(p, GOLD, (.096, -.122, -.240), .0065, n=6)
    return p


@piece("Turban")
def turban():
    """A turban: long folds that cross over the forehead, with a small cloth of another colour showing below the crossing."""
    p = Prop("GW_Turban_01")
    rows = ((1.05, -.020), (1.14, .018), (1.20, .064), (1.17, .110), (1.00, .150), (.66, .178))
    worn.shell(p, [worn.ring(s, z) for s, z in rows], ORANGE, ORANGE, top=(0, .01, .190))

    def skin_at(turn, z):
        """A point on the crown: turn from the front towards the wearer's left, and its height."""
        scale = forms.table([(height, share) for share, height in rows], z)
        ring = forms.outline(scale, z, 48)
        return Vector(ring[round(48 * turn / (2 * pi)) % 48])
    for k in range(5):
        for side in (1, -1):
            stretch = [skin_at(side * t, -.008 + .029 * k + .060 * sin(max(t, -.28)) * (1 - .12 * k)) for t in (-.28, 0, .4, 1.0, 1.7, 2.4, 3.0)]
            lib.sweep(p, ORANGE, stretch, [.006, .014, .016, .016, .016, .014, .006], n=5)
    worn.flat(p, NAVY, [(-.046, -.022), (.046, -.022), (0, .020)], -.1865, .0060)
    return p


@piece("HeadWrap")
def head_wrap():
    """A tall patterned head wrap, tied in front in a big knot with two loops."""
    p = Prop("GW_HeadWrap_01")
    tones = (RED, GOLDEN, RED, NAVY, RED, GOLDEN)
    rows = ((1.05, -.014), (1.10, .024), (1.16, .066), (1.20, .108), (1.16, .150), (.96, .184), (.56, .204))
    worn.shell(p, [worn.ring(s, z, lift=-.018) for s, z in rows], lambda i, j: tones[(i + (min(j, 15 - j) // 2)) % 6], RED, top=(0, .02, .214))
    hol.ball(p, RED, (0, -.196, .090), .034, n=8)
    for side in (1, -1):
        lib.sweep(p, RED, [(side * .016, -.198, .096), (side * .066, -.212, .126), (side * .104, -.206, .156), (side * .096, -.192, .186), (side * .050, -.188, .168), (side * .012, -.190, .112)],
                  [.014, .026, .026, .024, .024, .014], n=6)
        lib.sweep(p, GOLDEN, [(side * .012, -.204, .076), (side * .046, -.208, .050), (side * .066, -.200, .030)], [.012, .020, .006], n=6)
    return p


@piece("Kippah")
def kippah():
    """A small round cap on the back of the crown, in panels with a trimmed edge."""
    p = Prop("GW_Kippah_01")
    n = 14

    def on_hair(x, y):
        """A place on top of the highest hair, which falls away to the sides and, faster and faster, to the back."""
        return Vector((x, y, forms.BAND_Z + .012 - 2.4 * x * x - 41 * max(y, 0.0) ** 3))
    rings = [[on_hair(r * sin(2 * pi * k / n), .040 - r * cos(2 * pi * k / n)) - Vector((0, 0, sunk)) for k in range(n)] for r, sunk in ((.0660, .028), (.0665, .003), (.0610, -.001), (.0420, -.003), (.0200, -.004))]
    double(p, rings, lambda i, _j: WHITE if i == 1 else NAVY, NAVY, wall=.01)
    hol.fan(p, NAVY, rings[-1], on_hair(0, .040) + Vector((0, 0, .0045)))
    return p


@piece("BikeHelmet")
def bike_helmet():
    """A bicycle helmet: ribs with air slots between them, a pale rim, and straps that meet under the chin."""
    p = Prop("GW_BikeHelmet_01")
    worn.shell(p, [worn.ring(s, z) for s, z in ((1.06, -.012), (1.12, .018), (1.14, .060), (1.05, .108), (.82, .142), (.44, .162))], DARK, BLACK, top=(0, 0, .168))
    for x, wide in ((0, .015), (.050, .014), (-.050, .014), (.100, .013), (-.100, .013)):
        out = 1 - (abs(x) / .172) ** 2.2
        path = [(x * (1.0 if abs(a) < 1.3 else .86), -.192 * out ** .5 * sin(a), .030 + (.150 * out ** .42) * cos(a)) for a in (pi * (k / 8 - .5) for k in range(9))]
        lib.sweep(p, SKY, path, [wide * s for s in (.5, .9, 1, 1, 1, 1, 1, .9, .5)], n=5)
    for side in (1, -1):
        lib.sweep(p, WHITE, [(side * 1.16 * x, 1.16 * y, .018) for x, y, _z in (forms.outline(1.0, 0, 48)[k] for k in range(0, 25, 4))], .0100, n=4)
        for y in (-.070, .050):
            lib.sweep(p, BLACK, [(side * .148, y, .006), (side * .132, y * .45 - .010, -.100), (side * .118, -.018, -.135)], .0042, n=4)
        lib.sweep(p, BLACK, [(side * .118, -.018, -.130), (side * .088, -.050, -.215), (0, -.066, -.254)], .0042, n=4)
    lib.block(p, RUBBER, (-.016, -.074, -.262), (.016, -.056, -.246))
    return p


@piece("HardHat")
def hard_hat():
    """A safety helmet with three ridges over the top and a peak in front."""
    p = Prop("GW_HardHat_01")
    worn.shell(p, [worn.ring(s, z) for s, z in ((1.08, -.004), (1.10, .030), (1.08, .070), (.98, .112), (.74, .148), (.36, .168))], YELLOW, BLACK, top=(0, 0, .173))
    rim = worn.ring(1.09, .004)
    edge = [Vector((q.x * 1.10, q.y * (1.10 + .30 * max(0.0, -q.y / .172) ** 3), -.006 - .010 * max(0.0, -q.y / .172))) for q in rim]
    worn.brim(p, rim, edge, YELLOW, YELLOW, thick=.005)
    for x, top, reach in ((0, .178, .172), (.048, .172, .166), (-.048, .172, .166)):
        lib.sweep(p, YELLOW, [(x, -reach, .044), (x, -reach * .86, .104), (x, -reach * .50, top - .016), (x, 0, top), (x, reach * .50, top - .016), (x, reach * .86, .104), (x, reach, .044)],
                  [.005, .010, .011, .011, .011, .010, .005], n=5)
    worn.flat(p, WHITE, lib.chamfered(0, .030, .030, .014, .004), -.170, .008)
    return p


@piece("Sweatband")
def sweatband():
    """A towelling band round the forehead with two stripes."""
    p = Prop("GW_Sweatband_01")
    rows = [worn.ring(s, z) for s, z in ((.980, -.014), (1.014, -.008), (1.022, .004), (1.022, .010), (1.022, .016), (1.022, .022), (1.014, .034), (.980, .040))]
    hol.surface(p, rows, lambda i, _j: {2: RED, 4: BLUE}.get(i, WHITE))
    hol.surface(p, [rows[0], rows[-1]], lambda _i, _j: WHITE, flip=True)
    return p


# ---- ears ----------------------------------------------------------------------------------------------------------------------------

@piece("HearingAids")
def hearing_aids():
    """A hearing aid behind each ear: a curved case, a thin tube over the ear and a soft tip in it."""
    p = Prop("GW_HearingAids_01")
    for side in (1, -1):
        lib.sweep(p, CREAM, [(side * .122, .020, .046), (side * .128, .036, .036), (side * .130, .044, .012), (side * .126, .042, -.014)], [.0060, .0095, .0105, .0070], n=7)
        lib.rod(p, DARK, (side * .137, .043, .016), (side * .142, .043, .016), .0032, n=6)
        lib.sweep(p, WHITE, [(side * .122, .022, .046), (side * .128, .002, .046), (side * .134, -.014, .026), (side * .126, -.014, .006)], .0024, n=5)
        hol.ball(p, "fabric_grey", (side * .124, -.013, .005), .0070, n=7)
    return p


@piece("Earbuds")
def earbuds():
    """A pair of wireless earbuds with short stems."""
    p = Prop("GW_Earbuds_01")
    for side in (1, -1):
        blob(p, WHITE, (side * .124, -.010, .004), (.012, .013, .013), n=8, rings=3)
        lib.sweep(p, WHITE, [(side * .131, -.013, .004), (side * .133, -.017, -.014), (side * .131, -.022, -.040)], [.0075, .0062, .0055], n=7)
        lib.sweep(p, STEEL, [(side * .1311, -.0219, -.0395), (side * .1309, -.0226, -.0430)], .0057, n=7)
    return p


@piece("EarPencil")
def ear_pencil():
    """A pencil kept behind the right ear."""
    p = Prop("GW_EarPencil_01")
    back, tip = Vector((-.134, .078, .056)), Vector((-.119, -.100, .034))
    for colour, a, b, r in ((PINK, 0, .07, (.0052, .0052)), (STEEL, .065, .12, (.0056, .0056)), (YELLOW, .115, .84, (.0054, .0054)), ("wood_light", .84, .95, (.0052, .0018)), (DARK, .945, 1, (.0019, .0003))):
        lib.sweep(p, colour, [back.lerp(tip, a), back.lerp(tip, b)], list(r), n=6)
    return p


# ---- face ----------------------------------------------------------------------------------------------------------------------------

@piece("FaceMask")
def face_mask():
    """A pleated face mask over nose and mouth, with loops round the ears."""
    p = Prop("GW_FaceMask_01")
    steps = (-1, -.72, -.40, 0, .40, .72, 1)
    rows = ((-.024, .060, -.018, .012), (-.048, .082, -.027, .010), (-.078, .090, -.026, .020), (-.106, .088, -.018, .026), (-.130, .070, -.008, .024), (-.146, .044, .002, .010))
    front = [[Vector((half * u, edge + (out - edge) * (1 - abs(u) ** 1.9), z)) for u in steps] for z, half, out, edge in rows]
    back = [[q + Vector((0, .005, 0)) for q in row] for row in front]
    last = len(steps) - 1
    for i in range(len(rows) - 1):
        for j in range(last):
            hol.facet(p, SKY, (front[i][j], front[i + 1][j], front[i + 1][j + 1], front[i][j + 1]))
            hol.facet(p, WHITE, (back[i][j + 1], back[i + 1][j + 1], back[i + 1][j], back[i][j]))
        for j, turn in ((0, False), (last, True)):
            side = (back[i][j], back[i + 1][j], front[i + 1][j], front[i][j])
            hol.facet(p, WHITE, side[::-1] if turn else side)
    for j in range(last):
        hol.facet(p, WHITE, (front[0][j], front[0][j + 1], back[0][j + 1], back[0][j]))
        hol.facet(p, WHITE, (back[-1][j], back[-1][j + 1], front[-1][j + 1], front[-1][j]))
    for i in (1, 2, 3, 4):
        lib.sweep(p, SKY, [q + Vector((0, -.0008, 0)) for q in front[i]], .0024, n=4)
    lib.sweep(p, WHITE, [q + Vector((0, -.001, -.004)) for q in front[0][1:-1]], .0026, n=4)
    for side in (1, -1):
        lib.sweep(p, WHITE, [(side * .060, .013, -.027), (side * .088, .024, -.020), (side * .118, .080, -.004), (side * .128, .146, .016), (side * .131, .168, -.002), (side * .124, .156, -.036), (side * .114, .085, -.084),
                             (side * .094, .030, -.110), (side * .068, .023, -.128)], .0024, n=4)
    return p


# ---- neck and chest ------------------------------------------------------------------------------------------------------------------

@piece("TravelPillow")
def travel_pillow():
    """A soft pillow in the shape of a U round the neck, closed with a cord in front."""
    p = Prop("GW_TravelPillow_01")
    turns = [.52 + (2 * pi - 1.04) * k / 14 for k in range(15)]
    path = [(.122 * sin(t), .020 - .118 * cos(t), .020 - .012 * cos(t)) for t in turns]
    lib.sweep(p, BLUE, path, [.022, .036, .041, *[.042] * 9, .041, .036, .022], n=8)
    for k in (4, 10):
        lib.sweep(p, WHITE, [Vector(path[k]).lerp(Vector(path[k - 1]), .18), Vector(path[k]).lerp(Vector(path[k + 1]), .18)], .0435, n=8)
    lib.sweep(p, DARK, [path[0], (.030, -.110, .004), (0, -.118, .000), (-.030, -.110, .004), path[-1]], .0036, n=5)
    lib.block(p, DARK, (-.009, -.126, -.006), (.009, -.112, .007), cut=.002)
    return p


@piece("NeckHeadphones")
def neck_headphones():
    """Headphones taken off and worn round the neck, the cups on the collarbones."""
    p = Prop("GW_NeckHeadphones_01")
    turns = [.85 + (2 * pi - 1.70) * k / 12 for k in range(13)]
    lib.sweep(p, DARK, [(.108 * sin(t), .004 - .094 * cos(t) + .006 * max(0.0, -cos(t)), .002 + .012 * cos(t)) for t in turns], [.007, .008, .009, *[.010] * 7, .009, .008, .007], n=6)
    for side in (1, -1):
        for colour, lift, size, deep in ((RUBBER, -.004, .034, .014), (RED, .010, .036, .013), (STEEL, .022, .018, .004)):
            blob(p, colour, (side * (.078 + lift * .35), -.080 - lift * .75, .004 + lift * .55), (size, size, deep), n=10, rings=2, rot=(52, 0, side * 24))
    return p


SIDE_STRAND = (*forms.STRAND[:5], (.074, -.110, -.050), (.070, -.142, -.100), (.067, -.163, -.150), (.065, -.180, -.200), (.063, -.184, -.250))


def hung(gap, count=len(SIDE_STRAND)):
    """One side of something laid round the neck, from the nape down the left of the chest, gap in front of it."""
    return [Vector(q) + Vector((0, -gap if k > 2 else 0, gap if k < 4 else 0)) for k, q in enumerate(SIDE_STRAND[:count])]


@piece("Stethoscope")
def stethoscope():
    """A stethoscope round the neck: the chest piece on the left, the two ear tubes on the right."""
    p = Prop("GW_Stethoscope_01")
    left, right = hung(.005), worn.mirror(hung(.005, 8))
    lib.sweep(p, TEAL, left[::-1] + [Vector(q) for q in right[1:]], .0052, n=6)
    x, y, z = left[-1]
    lib.rod(p, STEEL, (x, y, z + .006), (x, y - .002, z - .016), .0060, n=7)
    lib.lathe(p, STEEL, [(y + .004, .019), (y - .004, .023), (y - .012, .023), (y - .014, .020)], centre=(x, z - .034), axis="y", n=14)
    lib.lathe(p, WHITE, [(y - .012, .0195), (y - .0150, .0190)], centre=(x, z - .034), axis="y", n=14)
    fork = Vector(right[-1])
    hol.ball(p, TEAL, fork, .0085, n=7)
    for off in (.022, -.022):
        end = fork + Vector((off, -.022, -.112))
        lib.sweep(p, STEEL, [fork, fork + Vector((off * .9, -.012, -.036)), fork + Vector((off * 1.1, -.020, -.084)), end], .0034, n=5)
        hol.ball(p, BLACK, end, .0070, n=6)
    return p


@piece("NeckCamera")
def neck_camera():
    """A camera hanging on the chest from a broad strap."""
    p = Prop("GW_NeckCamera_01")
    for path in (hung(.003), worn.mirror(hung(.003))):
        worn.ribbon(p, RED, path, [Vector((q.x, q.y - .02, max(q.z, 0) * 2)) for q in map(Vector, path)], .022, .003)
    y = -.190
    for side in (1, -1):
        lib.sweep(p, STEEL, [(side * .0635, y + .003, -.236), (side * .0635, y + .001, -.252), (side * .066, y - .010, -.268)], .0048, n=5)
    lib.block(p, BLACK, (-.070, y - .042, -.342), (.070, y, -.264), cut=.006)
    lib.block(p, STEEL, (-.068, y - .040, -.268), (.068, y - .002, -.254), cut=.005)
    lib.block(p, STEEL, (-.022, y - .042, -.258), (.022, y - .004, -.238), cut=.006)
    lib.lathe(p, BLACK, [(y - .038, .034), (y - .074, .033), (y - .078, .029), (y - .066, .025)], centre=(0, -.304), axis="y", n=16)
    lib.lathe(p, STEEL, [(y - .054, .0348), (y - .060, .0348)], centre=(0, -.304), axis="y", n=16)
    lib.lathe(p, "glass", [(y - .060, .026), (y - .070, .018)], centre=(0, -.304), axis="y", n=14)
    lib.lathe(p, GOLD, [(-.257, .0075), (-.247, .0070)], centre=(-.050, y - .020), n=8)
    return p


@piece("TapeMeasure")
def tape_measure():
    """A tailor's tape laid round the neck, its ends hanging down in front."""
    p = Prop("GW_TapeMeasure_01")
    for side, count in ((1, 10), (-1, 9)):
        path = [Vector((side * q.x, q.y, q.z)) for q in hung(.004, count)]
        ways = [Vector((q.x, q.y - .02, max(q.z, 0) * 2)) for q in path]
        worn.ribbon(p, YELLOW, path, ways, .020, .0022)
        for k in range(3, count - 1):
            for share, long in ((.2, .012), (.5, .020), (.8, .012)):
                a, b = path[k].lerp(path[k + 1], share - .045), path[k].lerp(path[k + 1], share + .045)
                worn.ribbon(p, BLACK, [a, b], [ways[k]] * 2, long, .0030)
        end, run = path[-1], (path[-1] - path[-2]).normalized()
        worn.ribbon(p, STEEL, [end - run * .004, end + run * .008], [ways[-1]] * 2, .0220, .0036)
    return p


def striped_pin(key, colours):
    """A round enamel pin with level stripes, the first on top, and a metal rim."""
    p = Prop(key)
    r, count = .0235, len(colours)
    lib.lathe(p, GOLD, [(0, r), (-.005, r + .0025), (-.0066, r + .0015), (-.0066, r - .001)], axis="y", n=20)
    for k, colour in enumerate(colours):
        heights = [r - 2 * r * (k + share / 3) / count for share in range(4)]
        side = [(max(0.0, r * r - z * z) ** .5, z) for z in heights]
        outline = side + [(-x, z) for x, z in side[::-1] if x > 1e-6]
        worn.mark(p, colour, outline, worn.front(-.0066))
    return p


@piece("RainbowPin")
def rainbow_pin():
    """The rainbow in six stripes."""
    return striped_pin("GW_RainbowPin_01", (RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE))


@piece("RainbowPinTrans")
def trans_pin():
    """The transgender flag: blue, pink, white, pink, blue."""
    return striped_pin("GW_RainbowPin_02", ("water_blue", PINK, WHITE, PINK, "water_blue"))


@piece("RainbowPinBi")
def bi_pin():
    """The bisexual flag: two of five stripes in the palette's nearest to its deep pink, one violet, two blue."""
    return striped_pin("GW_RainbowPin_03", (RED, RED, PURPLE, BLUE, BLUE))


@piece("RibbonPin")
def ribbon_pin():
    """A folded ribbon pinned to the chest, the sign of many causes: the colour says which."""
    p = Prop("GW_RibbonPin_01")
    path = [(-.016, -.034), (.004, -.002), (.0125, .018), (.008, .030), (0, .034), (-.008, .030), (-.0125, .018), (-.004, -.002), (.016, -.034)]
    depth = (.0018, .0020, .0024, .0028, .0032, .0036, .0042, .0050, .0050)
    rings = []
    for k, (x, z) in enumerate(path):
        (x0, z0), (x1, z1) = path[max(k - 1, 0)], path[min(k + 1, len(path) - 1)]
        across = Vector((z1 - z0, 0, x0 - x1)).normalized() * .0055
        at = Vector((x, -depth[k], z))
        rings.append([at - across, at + across, at + across + Vector((0, -.0016, 0)), at - across + Vector((0, -.0016, 0))])
    lib.skin(p, RED, rings)
    hol.ball(p, GOLD, (0, -.0070, .004), .0030, n=6)
    lib.rod(p, GOLD, (0, 0, .004), (0, -.0070, .004), .0012, n=5)
    return p


if __name__ == "__main__":
    common.palette_image()
    lib.run(PIECES, worn.FOLDER)
