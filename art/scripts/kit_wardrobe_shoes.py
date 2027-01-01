"""Shoes for the office and for home (see kit_pieces)."""

from mathutils import Vector

from fresh_mesh import blend
from kit_body import FOOT, LEG
from kit_pieces import LAYERS, SIDES, Piece, piece, square
from kit_wardrobe_footwear import boots

LOW = .112                    # the top of a low shoe: just over where the bare leg of a closet's bottoms ends


def on_shoe(size, top, colours, details):
    """Low shoes (kit_wardrobe_footwear.boots) with details: details(figure, side, sign, (centre x, scale), first face of the pair)."""
    base = boots(*colours, top=top, size=size)

    def draw(f, head):
        start = len(f.s.faces)
        base.draw(f, head)
        for side, sgn in SIDES:
            scale = size * f.factor["foot"] * (.94 if f.base == "woman" else 1.0)
            details(f, side, sgn, (sgn * (f.leg_x() + .004), scale), start)

    return Piece(draw, base.covers, base.fills, base.layer)


def sole_bones(side):
    """The weights of a point of the shoe, heel to toe."""
    return lambda p, _i=0: blend(-p.y, [(.085, f"foot_{side}"), (.135, f"ball_{side}")])


def upward(sgn):
    """Whether a face is on top of this side's shoe, for an inlay."""
    return lambda middle: middle.x * sgn > 0 and .030 < middle.z < .16


def arch(cx, k, y, size):
    """A strap's line over the instep at y: size = (half width, height)."""
    w, h = size
    return [Vector((cx + x * k, y * k + .012, z * k)) for x, z in ((-w, .030), (-w * .92, h * .72), (-w * .45, h), (w * .45, h), (w * .92, h * .72), (w, .030))]


@piece
def loafers(colour="hat_brown", sole="terracotta", strap="brown_coat"):
    """Slip-on leather shoes with a strap across the instep."""
    def details(f, side, _sgn, foot, _start):
        cx, k = foot
        rows = [arch(cx, k, -.058, (.064, .122)), arch(cx, k, -.086, (.064, .106))]
        f.s.loft(rows, strap, sole_bones(side))

    return on_shoe(.83, LOW, (colour, sole), details)


@piece
def sneakers(colour="enamel_cream", sole="horn_cream", laces="tennis_yellow"):
    """Canvas shoes with a pale sole and laces."""
    def details(f, _side, sgn, foot, start):
        cx, k = foot
        for y in (-.118, -.094, -.070, -.046):
            f.s.inlay(start, square(cx - .026 * k, cx + .026 * k, y * k, (y + .010) * k), laces, upward(sgn), axes=(0, 1))

    return on_shoe(.87, LOW + .006, (colour, sole), details)


@piece
def high_tops(colour="alien_green", sole="horn_cream", laces="tennis_yellow"):
    """Canvas boots laced up over the ankle."""
    def details(f, _side, sgn, foot, start):
        cx, k = foot
        for y in (-.112, -.082, -.052):
            f.s.inlay(start, square(cx - .026 * k, cx + .026 * k, y * k, (y + .010) * k), laces, upward(sgn), axes=(0, 1))
        for z in (.135, .158):
            f.s.inlay(start, square(cx - .020, cx + .020, z, z + .008), laces, lambda middle: middle.x * sgn > 0 and middle.y < .02)

    return on_shoe(.87, .185, (colour, sole), details)


@piece
def chelsea_boots(colour="bark", sole="rust_dark", elastic="dirt"):
    """Plain ankle boots with an elastic panel at each side."""
    def details(f, _side, sgn, foot, start):
        f.s.inlay(start, square(.018, .058, .10, .195), elastic, lambda middle: middle.x * sgn > 0, axes=(1, 2))

    return on_shoe(.85, .21, (colour, sole), details)


@piece
def rain_boots(colour="tractor_green", sole="glass_brown", band="wood_dark"):
    """Ankle-high rubber boots with a band round the foot."""
    def details(f, _side, _sgn, _foot, start):
        f.s.inlay(start, square(-1.0, 1.0, .034, .044), band)

    return on_shoe(.89, .20, (colour, sole), details)


@piece
def ballet_flats(colour="berry_red", sole="rust_dark", bow="label_red"):
    """Low shoes that leave the top of the foot bare, with a small bow."""
    def details(f, side, sgn, foot, start):
        cx, k = foot
        bare = ((cx - .036 * k, -.085 * k), (cx + .036 * k, -.085 * k), (cx + .052 * k, .012), (cx + .052 * k, .050), (cx - .052 * k, .050), (cx - .052 * k, .012))
        f.s.inlay(start, bare, "skin", lambda middle: middle.x * sgn > 0 and middle.z > .050, axes=(0, 1))
        f.s.inlay(start, square(cx - .2, cx + .2, .085, .2), "skin", lambda middle: middle.x * sgn > 0 and middle.y > -.02)
        y, z = -.093 * k + .012, .099 * k
        for way in (-1, 1):
            wing = [Vector((cx + way * x * k, y + d, z + up)) for x, d, up in ((0, 0, .004), (.020, -.008, .004), (.020, .008, .010))]
            f.s.plate(wing, (0, 0, -.010), bow, f"foot_{side}")

    return on_shoe(.80, LOW, (colour, sole), details)


@piece
def bunny_slippers(colour="pink", sole="wallpaper", dark="bark"):
    """Fluffy slippers with a face and two long ears."""
    def details(f, side, sgn, foot, start):
        cx, k = foot
        for way in (-1, 1):
            root = Vector((cx + way * .026 * k, -.068 * k, .100 * k))
            ear = [root + Vector((way * x, y, z)) for x, y, z in ((-.013, 0, 0), (.013, 0, 0), (.022, .016, .046), (.012, .024, .066), (-.004, .018, .050))]
            f.s.plate(ear, (0, .014, .002), sole, f"foot_{side}")
            x = cx + way * .024 * k
            f.s.inlay(start, square(x - .006, x + .006, -.150 * k, -.136 * k), dark, upward(sgn), axes=(0, 1))
        f.s.inlay(start, square(cx - .007, cx + .007, -.168 * k, -.156 * k), dark, lambda middle: upward(sgn)(middle) and middle.z > .055, axes=(0, 1))

    return on_shoe(.92, LOW, (colour, sole), details)


@piece
def socks(colour="wing_blue", toe="lemon"):
    """No shoes: a pair of socks with contrasting toes."""
    def draw(f, _head):
        start = len(f.s.faces)
        for side, sgn in SIDES:
            f.bare_foot(side, sgn, colour)
            rings = [f.leg_skin(sgn, z, .004) for z in (.060, .10, .16, .215)]
            f.s.loft(rings, colour, f.leg_weights(side))
        f.s.inlay(start, square(-1.0, 1.0, -.5, -.098), toe, axes=(0, 1))

    return Piece(draw, ((FOOT, 0.0, 1.0), (LEG, 0.0, LOW)), ("footwear",), LAYERS["under"])


@piece
def socks_and_sandals(colour="leather_brown", sole="wood_grey", sock="corn_cob"):
    """Two broad straps over thick socks, and not sorry about it."""
    def draw(f, _head):
        for side, sgn in SIDES:
            f.bare_foot(side, sgn, sock)
            f.s.loft([f.leg_skin(sgn, z, .005) for z in (.060, .10, .16, .225)], sock, f.leg_weights(side))
            cx = sgn * f.leg_x()
            outline = ((-.046, .096), (-.060, .010), (-.057, -.150), (-.022, -.168), (.030, -.162), (.058, -.120), (.054, .020), (.046, .096))
            flat = [Vector((cx + sgn * x, y, max(0.0, -y - .12) * .1)) for x, y in outline]
            f.s.loft([flat, [p + Vector((0, 0, .018)) for p in flat]], sole, sole_bones(side))
            for y, w, h in ((-.100, .050, .056), (.000, .047, .100)):
                over = [(-w - .008, .010), (-w * .86, h * .78), (0, h + .010), (w * .86, h * .78), (w + .008, .010)]
                f.s.loft([[Vector((cx + x, y + d, z)) for x, z in over] for d in (-.017, .017)], colour, sole_bones(side))

    return Piece(draw, ((FOOT, 0.0, 1.0), (LEG, 0.0, LOW)), ("footwear",), LAYERS["under"])
