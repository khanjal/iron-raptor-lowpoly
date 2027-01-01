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
    """A call headset: one ear cup, a pad on the other side, and a microphone on a boom."""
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
    (x0, z0), (x1, z1) = foot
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
