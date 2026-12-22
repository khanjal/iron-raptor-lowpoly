"""Footwear: under the trousers, or over them with over=True (see kit_pieces)."""

from mathutils import Vector

from fresh_mesh import blend, ellipse
from fresh_people import X, Y
from kit_body import FOOT, LEG
from kit_pieces import LAYERS, SIDES, Piece, lip, piece


@piece
def boots(colour="wood_dark", sole="rubber", top=.235, size=.86, over=False):
    """Ankle boots: a sole with a lifted toe and a rounded heel (so a tipping foot does not sink), an upper and a shaft."""
    wide = .038 if over else .011

    def draw(f, _head):
        for side, sgn in SIDES:
            cx, k = sgn * (f.leg_x() + .004), size * f.factor["foot"] * (.94 if f.base == "woman" else 1.0)

            def bones(p, _i=0, side=side):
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
            zs = [.075, top]
            shaft = [f.leg_skin(sgn, z, wide + (.007 if f.base == "kid" else 0.0)) if z > .1 else ellipse((sgn * f.leg_x(), .038, z), .056 * k, .062 * k, 8, X, Y) for z in zs]
            f.s.loft(shaft, colour, f.leg_weights(side), caps=(True, False))
            lip(f, shaft[-1], (sgn * f.leg_x(), f.leg_at(top)[0], top), .014, (0, 0, -.025), colour, f.leg_weights(side))

    return Piece(draw, ((FOOT, 0.0, 1.0), (LEG, 0.0, top)), ("footwear",), LAYERS["top" if over else "under"], rise=top if over else 0.0)


@piece
def dress_shoes(colour="shoe_black", sole="rubber"):
    """Low polished shoes."""
    return boots(colour, sole, top=.115, size=.83)
