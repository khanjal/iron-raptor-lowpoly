"""What is worn on the ears and the face: headphones, glasses and the like (docs/assets/briefs/worn.md).

Run:  python art/scripts/worn_head.py
The ears' origin is the middle of the head between the ears; the face's is on the skin between the eyes.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import fresh_lib as lib
import holiday_lib as hol
import worn_forms as forms
import worn_lib as worn
from fresh_lib import Prop
from mathutils import Vector

PIECES, piece = lib.registry()
EYE_X, LENS_Y, HINGE_X = .052, -.018, .094


# ---- over the ears -------------------------------------------------------------------------------------------------------------------


def band(p, colour, pad, width=.032, thick=.012, low=.10):
    """A headband over the hair: a cushioned strip under a sprung one."""
    inside = forms.arch(low=low)
    hol.band(p, pad, [(x * 1.03, 0, z * 1.025) for x, _y, z in inside[3:-3]], width * .8, .010)
    hol.band(p, colour, [(x * 1.09, 0, z * 1.07) for x, _y, z in inside], width, thick)


def cup(p, side, colours, radius=.043):
    """An ear cup: a soft pad, a shell and a disc let into its outside. The axis runs out from the ear."""
    pad, shell, face = colours
    near = forms.EAR_X

    def turned(colour, rows):
        lib.lathe(p, colour, [(side * x, r) for x, r in rows], axis="x", n=12)

    turned(pad, ((near, radius * .80), (near + .006, radius), (near + .016, radius), (near + .021, radius * .86)))
    turned(shell, ((near + .018, radius * .92), (near + .024, radius * .98), (near + .038, radius * .90), (near + .046, radius * .66)))
    turned(face, ((near + .044, radius * .50), (near + .0485, radius * .46)))


@piece("Headphones")
def headphones():
    p = Prop("GW_Headphones_01")
    band(p, "trailer_teal", "rubber")
    for side in (1, -1):
        cup(p, side, ("rubber", "trailer_teal", "paint_white"))
        lib.sweep(p, "metal_galv", [(side * .1480, 0, .118), (side * .1490, 0, .034)], .007, n=6)
    return p


# ---- hair bands ----------------------------------------------------------------------------------------------------------------------


def hair_band(p, colour):
    """A thin band over the top of the hair, hugging it from ear to ear."""
    hol.band(p, colour, [(x * 1.03, 0, z * 1.02) for x, _y, z in forms.arch(low=.16)], .016, .007)


@piece("Headset")
def headset():
    """A call headset: two slim ear cups and a microphone on a boom."""
    p = Prop("GW_Headset_01")
    band(p, "office_dark", "rubber", width=.022, thick=.009)
    for side in (1, -1):
        cup(p, side, ("rubber", "office_dark", "label_blue"), radius=.036)
        lib.sweep(p, "metal_galv", [(side * .1480, 0, .118), (side * .1490, 0, .030)], .006, n=5)
    lib.sweep(p, "metal_dark", [(.152, -.006, -.010), (.153, -.050, -.040), (.138, -.108, -.066), (.098, -.152, -.078), (.062, -.166, -.080)], .0042, n=5)
    lib.tube(p, "rubber", "x", [(.030, .005, .005, -.168, -.080), (.036, .011, .011, -.168, -.080), (.056, .011, .011, -.168, -.080), (.064, .005, .005, -.168, -.080)], n=7)
    return p


@piece("CatHeadphones")
def cat_headphones():
    p = Prop("GW_CatHeadphones_01")
    band(p, "alien_violet", "rubber")
    for side in (1, -1):
        cup(p, side, ("rubber", "alien_violet", "glow_violet"))
        lib.sweep(p, "metal_galv", [(side * .1480, 0, .118), (side * .1490, 0, .034)], .007, n=5)
        ear(p, side, "alien_violet", "glow_violet", ((.106, .186), (.050, .214)), (.098, .292), .016)
    return p


@piece("Earmuffs")
def earmuffs():
    """Two balls of fleece on a sprung band."""
    p = Prop("GW_Earmuffs_01")
    hol.band(p, "metal_dark", [(x * 1.05, 0, z * 1.03) for x, _y, z in forms.arch(low=.06)], .014, .006)
    for side in (1, -1):
        rows = ((.000, .040), (.010, .056), (.030, .060), (.048, .046), (.056, .022))
        lib.lathe(p, "tile_blue", [(side * (forms.EAR_X + x), r) for x, r in rows], axis="x", n=9, phase=.2)
    return p


@piece("CatEars")
def cat_ears():
    p = Prop("GW_CatEars_01")
    hair_band(p, "black")
    for side in (1, -1):
        ear(p, side, "black", "pink", ((.092, .182), (.042, .206)), (.090, .284), .018)
    return p


def ear(p, side, colour, inside, foot, tip, deep):
    """A pointed ear standing on the hair band: a closed wedge with its hollow painted in the front."""
    a, b, c = (Vector((side * x, -deep, z)) for x, z in (foot[0], foot[1], tip))
    back = [Vector((side * x, deep, z)) for x, z in (foot[0], foot[1])]
    c.y = 0
    middle = (a + b + c) / 3
    hollow = [q.lerp(middle, .34) for q in (a, b, c)]
    faces = [(inside, hollow), *[(colour, (u, v, w, t)) for u, v, w, t in ((a, b, hollow[1], hollow[0]), (b, c, hollow[2], hollow[1]), (c, a, hollow[0], hollow[2]))],
             (colour, (back[1], back[0], c)), (colour, (back[0], a, c)), (colour, (b, back[1], c)), (colour, (a, back[0], back[1], b))]
    for tone, corners in faces:
        hol.facet(p, tone, corners if side < 0 else corners[::-1])


@piece("BunnyEars")
def bunny_ears():
    """Two long ears, one of them folded over half way."""
    p = Prop("GW_BunnyEars_01")
    hair_band(p, "paint_white")
    straight = ((.046, .204, .016, 0), (.054, .262, .030, 0), (.060, .342, .032, 0), (.064, .410, .018, 0), (.066, .434, .004, 0))
    folded = ((.046, .204, .016, 0), (.054, .262, .030, 0), (.062, .318, .032, -.004), (.072, .342, .030, -.026), (.088, .312, .026, -.046), (.100, .272, .012, -.050),
              (.104, .256, .003, -.050))
    for side, path in ((-1, straight), (1, folded)):
        long_ear(p, side, path)
    return p


def long_ear(p, side, path):
    """A flat ear along (x, z, half width, y), its inside painted on the front: past a fold that side looks back."""
    rings, insides = [], []
    for k, (x, z, w, y) in enumerate(path):
        (_, z0, _, y0), (_, z1, _, y1) = path[max(k - 1, 0)], path[min(k + 1, len(path) - 1)]
        front = Vector((0, z0 - z1, y1 - y0)).normalized()
        middle, half = Vector((side * x, y, z)), Vector((w, 0, 0))
        rings.append([middle - half, middle + front * .010, middle + half, middle - front * .010])
        insides.append([middle + half * across + front * (.010 - .005 * abs(across) * 2 + worn.LIFT) for across in (-.5, 0, .5)])
    lib.skin(p, "paint_white", rings)
    for low, high in zip(insides[:-2], insides[1:-1]):
        for k in (0, 1):
            hol.facet(p, "pink", (low[k], low[k + 1], high[k + 1], high[k]))


# ---- glasses -------------------------------------------------------------------------------------------------------------------------


def temples(p, colour, height=.006, thick=.0032):
    """The arms: a hinge at the frame's corner, straight back past the temple, and down behind the ear."""
    for side in (1, -1):
        lib.sweep(p, colour, [(side * (HINGE_X - .006), LENS_Y, height), (side * (HINGE_X + .010), LENS_Y + .008, height), (side * .125, .055, height),
                              (side * .131, .140, height - .004), (side * .129, .168, height - .030)], thick, n=4)


def rims(p, frame, lens, outline, thick=.0036, bridge=.012):
    """Two lenses in their frames, each an outline (x from the lens's middle towards the temple, z), and the bridge over the nose."""
    for side in (1, -1):
        loop = [(side * (EYE_X + x), LENS_Y, z) for x, z in outline]
        lib.sweep(p, frame, loop, thick, n=4, closed=True)
        worn.flat(p, lens, [(x, z) for x, _y, z in loop], LENS_Y + .001, .002)
    inner = EYE_X + min(x for x, _z in outline)
    lib.sweep(p, frame, [(-inner, LENS_Y, bridge - .003), (-inner * .4, LENS_Y - .003, bridge), (inner * .4, LENS_Y - .003, bridge), (inner, LENS_Y, bridge - .003)],
              thick, n=4)


@piece("GlassesRound")
def glasses_round():
    p = Prop("GW_GlassesRound_01")
    rims(p, "gold", "clear_glass", lib.oval(14, .036, .036), thick=.0032)
    temples(p, "gold", thick=.0028)
    return p


def eyeglasses(name, frame, lens, outline, thick=.0042, bridge=.010):
    p = Prop(name)
    rims(p, frame, lens, outline, thick=thick, bridge=bridge)
    temples(p, frame, thick=thick * .9)
    return p


@piece("GlassesSquare")
def glasses_square():
    return eyeglasses("GW_GlassesSquare_01", "black", "clear_glass", lib.chamfered(.001, -.002, .037, .027, .008), thick=.0048)


@piece("GlassesCatEye")
def glasses_cat_eye():
    return eyeglasses("GW_GlassesCatEye_01", "grape_purple", "clear_glass",
                      [(-.034, .010), (-.030, -.014), (-.014, -.026), (.012, -.026), (.030, -.012), (.050, .030), (.026, .023), (-.010, .019)], thick=.0046)


@piece("GlassesHeart")
def glasses_heart():
    return eyeglasses("GW_GlassesHeart_01", "berry_red", "clear_violet", worn.heart(.076, steps=8, at=(.001, -.002)), thick=.0044, bridge=.014)


@piece("GlassesStar")
def glasses_star():
    return eyeglasses("GW_GlassesStar_01", "paint_yellow", "clear_cyan", worn.star(5, .045, .024, at=(.002, -.003)), thick=.0044, bridge=.014)


@piece("Aviators")
def aviators():
    """Teardrop lenses in thin wire, with a second bar over the bridge."""
    p = eyeglasses("GW_Aviators_01", "gold", "alien_dark",
                   [(-.033, .014), (-.034, -.002), (-.022, -.024), (.002, -.034), (.026, -.028), (.039, -.006), (.038, .014), (.024, .020), (-.018, .020)], thick=.0030, bridge=.004)
    lib.sweep(p, "gold", [(-.036, LENS_Y, .020), (-.016, LENS_Y - .003, .0225), (.016, LENS_Y - .003, .0225), (.036, LENS_Y, .020)], .0026, n=4)
    return p


@piece("Sunglasses")
def sunglasses():
    return eyeglasses("GW_Sunglasses_01", "rubber", "black",
                      [(-.036, .020), (-.034, -.006), (-.020, -.026), (.018, -.027), (.034, -.010), (.042, .022), (.020, .024), (-.016, .022)], thick=.0060, bridge=.012)


@piece("Monocle")
def monocle():
    """One lens over the left eye, on a fine chain that hooks over the ear."""
    p = Prop("GW_Monocle_01")
    loop = [(EYE_X + x, LENS_Y, z) for x, z in lib.oval(14, .034, .034)]
    lib.sweep(p, "gold", loop, .0042, n=4, closed=True)
    worn.flat(p, "clear_glass", [(x, z) for x, _y, z in loop], LENS_Y + .001, .002)
    worn.pearl(p, "gold", (EYE_X + .038, LENS_Y, -.006), .006)
    lib.sweep(p, "gold", [(EYE_X + .038, LENS_Y, -.008), (.096, .004, -.040), (.117, .048, -.046), (.128, .096, -.022), (.131, .136, .004), (.129, .162, -.024)], .0018, n=4)
    return p


@piece("EyePatch")
def eye_patch():
    p = Prop("GW_EyePatch_01")
    outline = [(-.032, .022), (-.034, .000), (-.022, -.024), (.000, -.034), (.022, -.024), (.034, .000), (.032, .022), (.000, .028)]
    rings = [[(EYE_X + x * k, y + abs(x * k) * .12, z * k) for x, z in outline] for k, y in ((1.0, .004), (1.0, -.008), (.66, -.015))]
    lib.skin(p, "black", rings)
    for path in ([(EYE_X + .026, -.005, .018), (.100, .010, .030), (.122, .060, .042), (.116, .110, .048)],
                 [(EYE_X - .026, -.006, .020), (.000, -.014, .042), (-.050, -.008, .064), (-.096, .018, .080), (-.112, .064, .088), (-.108, .100, .090)]):
        lib.sweep(p, "leather_brown", path, .0042, n=4)
    return p


@piece("Moustache")
def moustache():
    """A full handlebar with curled ends, on the lip."""
    p = Prop("GW_Moustache_01")
    for side in (1, -1):
        path = [(side * x, y, z) for x, y, z in ((-.002, -.010, -.071), (.016, -.014, -.073), (.036, -.008, -.082), (.054, .002, -.084), (.068, .008, -.072), (.070, .008, -.058))]
        lib.sweep(p, "dark_brown", path, [.008, .0115, .0100, .0068, .0042, .0018], n=6)
    return p


LIP = ((.0, .0075), (.015, .0092), (.030, .0108), (.045, .0145), (.060, .0230), (.075, .0340), (.095, .0520))      # how far back the face is, by x
JAW = ((-.160, .0330), (-.130, .0180), (-.115, .0100), (-.095, .0), (.0, .0))                                       # and how much more, by z


def read_off(points, at):
    for (a, u), (b, v) in zip(points, points[1:]):
        if at <= b:
            return u + (v - u) * max(0.0, at - a) / (b - a)
    return points[-1][1]


def whisker(p, colour, path, free=0.0):
    """Hair lying on the face along a path of (x, z, half width, how far it stands out), the same on both sides; a path that starts at x = 0 is one piece.
    A ridge that slopes to the skin above and below, its back just under the skin. free: below this height it hangs straight down, clear of the face."""
    def ring(k, side):
        x, z, half, proud = path[k]
        (x0, z0), (x1, z1) = path[max(k - 1, 0)][:2], path[min(k + 1, len(path) - 1)][:2]
        along = Vector((x1 - x0, z1 - z0)) if k else Vector((1.0, 0.0))
        up = Vector((-along.y, along.x)).normalized() * half
        points = []
        for share, out in ((1.0, -.0035), (.45, 1.0), (-.40, .85), (-1.0, -.0035)):
            a, b = x + up.x * share, z + up.y * share
            skin = read_off(LIP, abs(a)) + read_off(JAW, max(b, free) if free else b)
            points.append((side * a, skin - (proud * out if out > 0 else out), b))
        return points

    last = len(path) - 1
    if path[0][0] == 0.0:
        lib.skin(p, colour, [*(ring(k, -1) for k in range(last, 0, -1)), ring(0, 1), *(ring(k, 1) for k in range(1, last + 1))])
    else:
        for side in (1, -1):
            lib.skin(p, colour, [ring(k, side) for k in range(last + 1)])


@piece("MoustacheClassic")
def moustache_classic():
    """Trimmed, from under the nose to the corners of the mouth."""
    p = Prop("GW_MoustacheClassic_01")
    whisker(p, "dark_brown", ((0, -.080, .0085, .008), (.018, -.080, .0115, .011), (.036, -.084, .0100, .010), (.050, -.092, .0060, .006), (.057, -.099, .0015, .001)))
    return p


@piece("MoustacheChevron")
def moustache_chevron():
    """Thick and broad, covering the upper lip, its ends cut off square."""
    p = Prop("GW_MoustacheChevron_01")
    whisker(p, "dark_brown", ((0, -.083, .0125, .012), (.020, -.084, .0155, .014), (.040, -.090, .0145, .012), (.056, -.099, .0100, .007)))
    return p


@piece("MoustacheWalrus")
def moustache_walrus():
    """Bushy, hanging over the mouth and past its corners."""
    p = Prop("GW_MoustacheWalrus_01")
    whisker(p, "dark_brown", ((0, -.0895, .0190, .016), (.020, -.090, .0220, .020), (.040, -.098, .0210, .018), (.056, -.113, .0150, .012), (.064, -.130, .0050, .004)))
    return p


@piece("MoustacheHorseshoe")
def moustache_horseshoe():
    """Across the lip and straight down both sides of the mouth to the jaw."""
    p = Prop("GW_MoustacheHorseshoe_01")
    whisker(p, "dark_brown", ((0, -.080, .0090, .009), (.022, -.080, .0105, .011), (.044, -.085, .0110, .011), (.057, -.099, .0095, .010), (.058, -.122, .0090, .009),
                              (.055, -.146, .0080, .007)))
    return p


@piece("MoustachePencil")
def moustache_pencil():
    """A thin line above the lip, parted under the nose."""
    p = Prop("GW_MoustachePencil_01")
    whisker(p, "dark_brown", ((.004, -.086, .0028, .0035), (.022, -.085, .0036, .0045), (.042, -.090, .0030, .0040), (.054, -.097, .0010, .0010)))
    return p


@piece("MoustacheImperial")
def moustache_imperial():
    """Large whiskers brushed out over the cheeks and turned up at the ends."""
    p = Prop("GW_MoustacheImperial_01")
    whisker(p, "dark_brown", ((0, -.078, .0080, .010), (.018, -.080, .0120, .014), (.040, -.088, .0130, .016), (.060, -.090, .0105, .016), (.075, -.081, .0080, .016),
                              (.086, -.066, .0050, .015), (.092, -.045, .0012, .011)))
    return p


@piece("MoustacheLong")
def moustache_long():
    """Thin, its two ends hanging far below the chin."""
    p = Prop("GW_MoustacheLong_01")
    whisker(p, "dark_brown", ((0, -.079, .0060, .007), (.022, -.080, .0075, .009), (.042, -.087, .0070, .009), (.053, -.103, .0060, .009), (.056, -.135, .0055, .010),
                              (.055, -.175, .0045, .010), (.053, -.212, .0012, .008)), free=-.115)
    return p


@piece("ClownNose")
def clown_nose():
    p = Prop("GW_ClownNose_01")
    props_ball(p, "berry_red", (0, -.029, -.046), .027)
    return p


def props_ball(p, colour, centre, radius):
    """A faceted ball turned about the axis that points ahead."""
    x, y, z = centre
    rows = ((-1.0, .30), (-.62, .80), (0.0, 1.0), (.62, .80), (1.0, .30))
    lib.lathe(p, colour, [(y + radius * at, radius * r) for at, r in rows], centre=(x, z), axis="y", n=9)


if __name__ == "__main__":
    common.palette_image()
    lib.run(PIECES, worn.FOLDER)
