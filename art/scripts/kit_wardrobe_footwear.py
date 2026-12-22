"""Footwear: under the trousers, or over them with over=True (see kit_pieces)."""

from mathutils import Vector

from fresh_mesh import blend, ellipse
from fresh_people import X, Y
from kit_body import FOOT, LEG
from kit_pieces import LAYERS, SIDES, Piece, lip, piece


def low_boot(f, side, sgn, foot, colours):
    """The sole and upper of one boot; foot = (centre x, scale), colours = (upper, sole)."""
    (cx, k), (colour, sole) = foot, colours

    def bones(p, _i=0):
        return blend(-p.y, [(.085, f"foot_{side}"), (.135, f"ball_{side}")])

    outline = [(-.050, .082), (-.062, .030), (-.066, -.080), (-.074, -.135), (-.054, -.184), (-.012, -.200), (.040, -.192), (.068, -.155),
               (.066, -.085), (.052, .030), (.042, .082), (0, .094)]
    lift = [max(0.0, -y - .12) * .34 + max(0.0, y - .05) * .42 for _, y in outline]
    base = [Vector((cx + sgn * x * k, y * k + .012, up * k)) for (x, y), up in zip(outline, lift)]
    welt = [Vector((p.x, p.y, max(p.z, .012 * k) + .022 * k)) for p in base]
    f.s.loft([base, welt], sole, bones)
    sections = [(.078, .042, .112), (.042, .056, .137), (-.030, .060, .130), (-.095, .060, .096), (-.145, .067, .086), (-.184, .046, .064)]
    rings = []
    for y, w, h in sections:
        half = [(-w, .030), (-w * .92, h * .72), (-w * .45, h), (w * .45, h), (w * .92, h * .72), (w, .030)]
        lifted = max(0.0, -y - .12) * .30
        rings.append([Vector((cx + x * k, y * k + .012, (z + lifted) * k)) for x, z in half])
    f.s.loft(rings, colour, bones)


def shaft_of(f, side, sgn, k, colour, style):
    """The boot's leg and the lip that closes its top; style = (top, worn over the trousers)."""
    top, over = style
    wide = .038 if over else .011
    zs = [.075, top]
    shaft = [f.leg_skin(sgn, z, wide + (.007 if f.base == "kid" else 0.0)) if z > .1 else ellipse((sgn * f.leg_x(), .038, z), .056 * k, .062 * k, 8, X, Y) for z in zs]
    f.s.loft(shaft, colour, f.leg_weights(side), caps=(True, False))
    centre = Vector((sgn * f.leg_x(), f.leg_at(top)[0], top))
    # over trousers the top is closed almost to the middle, under their ends, so that a bent knee opens no way into the boot
    inward, deep = (.9 * (shaft[-1][0] - centre).length, .06) if over else (.014, .025)
    lip(f, shaft[-1], centre, inward, (0, 0, -deep), colour, f.leg_weights(side))


@piece
def boots(colour="wood_dark", sole="rubber", top=.235, size=.86, over=False):
    """Ankle boots: a sole with a lifted toe and a rounded heel (so a tipping foot does not sink), an upper and a shaft."""
    def draw(f, _head):
        for side, sgn in SIDES:
            foot = (sgn * (f.leg_x() + .004), size * f.factor["foot"] * (.94 if f.base == "woman" else 1.0))
            low_boot(f, side, sgn, foot, (colour, sole))
            shaft_of(f, side, sgn, foot[1], colour, (top, over))
    return Piece(draw, ((FOOT, 0.0, 1.0), (LEG, 0.0, top)), ("footwear",), LAYERS["top" if over else "under"], rise=top if over else 0.0)


@piece
def dress_shoes(colour="shoe_black", sole="rubber"):
    """Low polished shoes."""
    return boots(colour, sole, top=.115, size=.83)


@piece
def trainers(colour="paint_white", sole="denim"):
    """Low soft shoes with a bright sole."""
    return boots(colour, sole, top=.125, size=.87)


@piece
def flats(colour="book_red", sole="dark_brown"):
    """Slip-on shoes cut below the ankle."""
    return boots(colour, sole, top=.085, size=.79)


@piece
def wellingtons(colour="leaf_dark", sole="rubber"):
    """Tall rubber boots, worn over the trouser legs."""
    return boots(colour, sole, top=.40, size=.90, over=True)


@piece
def cowboy_boots(colour="leather_brown", sole="dark_brown"):
    """Mid-calf leather boots on a heel, worn under the trouser legs."""
    base = boots(colour, sole, top=.30, size=.84, over=True)

    def draw(f, head):
        base.draw(f, head)
        for side, sgn in SIDES:
            k = .84 * f.factor["foot"]
            x = sgn * (f.leg_x() + .004)
            heel = [(x - .040 * k, .045, .0), (x + .040 * k, .045, .0), (x + .040 * k, .085, .0), (x - .040 * k, .085, .0)]
            f.s.plate(heel, (0, 0, .030), sole, f"foot_{side}")

    return Piece(draw, base.covers, base.fills, base.layer, rise=base.rise)


@piece
def sandals(colour="leather_brown", sole="dark_brown"):
    """A flat sole and two straps over a bare foot."""
    def draw(f, _head):
        for side, sgn in SIDES:
            cx = sgn * f.leg_x()

            def bones(p, _i=0, side=side):
                return blend(-p.y, [(.085, f"foot_{side}"), (.135, f"ball_{side}")])

            outline = ((-.040, .095), (-.058, .010), (-.054, -.150), (-.020, -.166), (.030, -.160), (.056, -.120), (.050, .020), (.040, .095))
            flat = [Vector((cx + sgn * x, y, .001 + max(0.0, -y - .12) * .1)) for x, y in outline]
            f.s.loft([flat, [p + Vector((0, 0, .014)) for p in flat]], sole, bones)
            for y, w, h in ((-.095, .052, .066), (.020, .047, .124)):
                arch = [(-w - .006, .012), (-w * .8, h * .75), (0, h + .008), (w * .8, h * .75), (w + .006, .012)]
                strap = [[Vector((cx + x, y + d, z)) for x, z in arch] for d in (-.014, .014)]
                f.s.loft(strap, colour, bones, caps=(False, False))

    return Piece(draw, (), ("footwear",), LAYERS["under"])
