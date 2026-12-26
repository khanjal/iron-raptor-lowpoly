"""Headwear: each says in hat_line how high the hair under it still shows, and clears hair HAT_ROOM thick (see kit_pieces)."""

from dataclasses import replace

from mathutils import Vector

from fresh_people import HEAD
from kit_pieces import LAYERS, Piece, lip, piece, laid


def lining(f, ring, colour):
    """The underside of a hat's crown, facing down: without it one looks up past the hair into the hat and out through it."""
    start = len(f.s.faces)
    f.s.face([f.s.vert(p, HEAD) for p in ring], colour)
    f.s.aim(start, (0, 0, -1))


@piece
def cap(colour="flannel", badge="straw"):
    """A feed cap: a tall front panel and a short peak tipped up, so it does not shade the eyes."""
    def draw(f, head):
        chin, y0, w = head["chin"], head["y"], head["size"][0]
        outline = ((0, -.120), (.070, -.108), (.114, -.040), (.116, .050), (.074, .118), (0, .134), (-.074, .118), (-.116, .050), (-.114, -.040), (-.070, -.108))
        rings = [[Vector((x * k * w, yy * k + y0 + dy, chin + z + (-.012 if yy > 0 else 0) + (lift if yy < -.05 else 0))) for x, yy in outline]
                 for z, k, dy, lift in ((.228, 1.01, 0, .004), (.272, 1.01, 0, .012), (.320, .76, .010, .020), (.340, .34, .012, .010))]
        start = len(f.s.faces)
        f.s.loft(rings, colour, HEAD, caps=(False, True))
        front = f.s.surface(start)
        lining(f, rings[0], colour)
        lip(f, rings[0], (0, y0, chin + .228), .012, (0, 0, .018), colour, HEAD)
        peak = [(-.082, -.100, .234), (-.070, -.168, .244), (-.030, -.190, .247), (.030, -.190, .247), (.070, -.168, .244), (.082, -.100, .234), (0, -.112, .244)]
        f.s.plate([(x * w, y + y0, chin + z) for x, y, z in peak], (0, 0, -.012), colour, HEAD)
        laid(f, [(x, chin + z) for x, z in ((-.030, .250), (.030, .250), (.024, .290), (-.024, .290))], .004, badge, HEAD, front)

    return Piece(draw, (), ("headwear",), LAYERS["worn"], hat_line=.226)


OUTLINE = ((0, -.120), (.070, -.108), (.114, -.040), (.118, .050), (.076, .122), (0, .138), (-.076, .122), (-.118, .050), (-.114, -.040), (-.070, -.108))


@piece
def brim_hat(colour="straw", band="wood_dark"):
    """A wide-brimmed hat, tipped back a little so that the eyes stay in the light."""
    def draw(f, head):
        chin, y0, w = head["chin"], head["y"], head["size"][0]

        def ring(z, k, tip=0.0):
            return [Vector((x * k * w, y * k + y0, chin + z - tip * y)) for x, y in OUTLINE]

        brim = [ring(.228, 1.01, .15), ring(.224, 1.62, .15), ring(.236, 1.62, .15), ring(.242, 1.04, .15)]
        f.s.loft(brim, colour, HEAD, caps=(False, False))
        lining(f, ring(.230, 1.02, .15), colour)
        crown = [ring(.228, 1.03, .15), ring(.272, 1.02, .08), ring(.315, .92), ring(.345, .60)]
        f.s.loft(crown, lambda row, _s: band if row == 0 else colour, HEAD, caps=(False, True))

    return Piece(draw, (), ("headwear",), LAYERS["worn"], hat_line=.226)


def shaped(head, scale, z, tip=0.0):
    """A ring of the hat's outline at height z above the chin, scaled; tip lifts the front."""
    chin, y0, w = head["chin"], head["y"], head["size"][0]
    sx, sy = scale if isinstance(scale, tuple) else (scale, scale)
    return [Vector((x * sx * w, y * sy + y0, chin + z - tip * y)) for x, y in OUTLINE]


def crowned(f, head, colour, band, brim, rows):
    """A brimmed hat: brim (scale, tip, droop) round the hat line, then a crown of rows (scale, height); the first band of the crown is the hat band."""
    wide, tip, droop = brim
    if wide:
        disc = [shaped(head, 1.01, .228, tip), shaped(head, wide, .224 - droop, tip), shaped(head, wide, .236 - droop, tip),
                shaped(head, 1.04, .242, tip)]
        f.s.loft(disc, colour, HEAD, caps=(False, False))
    crown = [shaped(head, scale, z, tip if z < .26 else 0.0) for scale, z in rows]
    f.s.loft(crown, lambda row, _s: band if row == 0 else colour, HEAD, caps=(False, True))
    lining(f, shaped(head, rows[0][0], rows[0][1], tip), colour)


def hat(brim, rows, colour, band):
    def draw(f, head):
        crowned(f, head, colour, band, brim, rows)

    return Piece(draw, (), ("headwear",), LAYERS["worn"], hat_line=.226)


@piece
def campaign_hat(colour="hat_brown", band="gold"):
    """The ranger's flat stiff brim and tall pinched crown."""
    piece = hat((1.75, .05, 0.0), ((1.03, .228), (1.00, .262), (.92, .325), ((.40, .62), .370)), colour, band)

    def draw(f, head, worn=piece.draw):
        worn(f, head)
        f.s.nap = 16.0                       # degrees it is tipped over the eyes, lying down (people_tuck)

    return replace(piece, draw=draw)


@piece
def fedora(colour="black", band="grey_suit"):
    """A soft narrow brim, down at the front, and a creased crown."""
    return hat((1.45, -.06, .004), ((1.04, .228), (1.02, .264), (.94, .322), ((.55, .80), .346)), colour, band)


@piece
def cowboy_hat(colour="leather_brown", band="wood_dark"):
    """A wide brim curled up at the sides and a high crown."""
    def draw(f, head):
        start = len(f.s.verts)
        crowned(f, head, colour, band, (1.85, .06, 0.0), ((1.03, .228), (1.00, .266), (.90, .346), ((.45, .75), .372)))
        for v in f.s.verts[start:]:
            v.z += max(0.0, abs(v.x) - .12) * .55

    return Piece(draw, (), ("headwear",), LAYERS["worn"], hat_line=.226)


@piece
def bucket_hat(colour="corn_green", band="leaf_dark"):
    """A short drooping brim all round."""
    return hat((1.38, 0.0, .040), ((1.04, .228), (1.02, .260), (.90, .322), (.60, .338)), colour, band)


@piece
def hard_hat(colour="paint_yellow", band="metal_galv"):
    """A domed shell with a short brim and a ridge over the top."""
    def draw(f, head):
        chin, y0 = head["chin"], head["y"]
        crowned(f, head, colour, colour, (1.22, -.04, 0.0), ((1.10, .228), (1.08, .275), (.90, .325), (.50, .352)))
        ridge = ((-.090, .300), (-.050, .350), (.040, .366), (.100, .330))
        for (y1, z1), (y2, z2) in zip(ridge, ridge[1:]):
            f.s.plate([(-.012, y1 + y0, chin + z1), (.012, y1 + y0, chin + z1), (.012, y2 + y0, chin + z2), (-.012, y2 + y0, chin + z2)],
                      (0, 0, -.016), band, HEAD)

    return Piece(draw, (), ("headwear",), LAYERS["worn"], hat_line=.226)


@piece
def beanie(colour="cloth_red", band="book_red"):
    """A knitted cap with a turned-up edge."""
    piece = hat((0, 0.0, 0.0), ((1.09, .205), (1.11, .250), (.98, .315), (.55, .365), (.12, .378)), colour, band)

    def draw(f, head, worn=piece.draw):
        worn(f, head)
        f.s.soft = f.s.layer                 # knitted: a pillow flattens it, it does not slide (people_tuck)

    return replace(piece, draw=draw)


@piece
def police_hat(colour="navy", badge="gold"):
    """A peaked cap: a flat wide top, a dark band, a short shiny peak and a badge."""
    def draw(f, head):
        chin, y0, w = head["chin"], head["y"], head["size"][0]
        crowned(f, head, colour, "rubber", (0, 0.0, 0.0), ((1.03, .228), (1.03, .262), (1.30, .312), (1.20, .336)))
        peak = ((-.080, -.104, .236), (-.064, -.158, .226), (.064, -.158, .226), (.080, -.104, .236))
        f.s.plate([(x * w, y + y0, chin + z) for x, y, z in peak], (0, 0, -.012), "rubber", HEAD)
        f.s.plate([(x, -.138 + y0, chin + z) for x, z in ((-.018, .266), (.018, .266), (0, .306))], (0, .020, 0), badge, HEAD)

    return Piece(draw, (), ("headwear",), LAYERS["worn"], hat_line=.226)


@piece
def straw_hat(colour="straw", band="barn_red"):
    """A wide flat brim and a low round crown."""
    return hat((1.90, 0.0, .016), ((1.03, .228), (1.02, .262), (.88, .312), (.50, .330)), colour, band)


@piece
def helmet(colour="cloth_red", band="rubber"):
    """A cycle helmet: a deep shell with vents and a chin strap."""
    def draw(f, head):
        chin, y0, w = head["chin"], head["y"], head["size"][0]
        crowned(f, head, colour, band, (0, 0.0, 0.0), ((1.10, .205), (1.13, .262), (.95, .332), (.45, .366)))
        for x in (-.040, .040):
            f.s.plate([(x - .008, y0 - .060, chin + .360), (x + .008, y0 - .060, chin + .360), (x + .008, y0 + .060, chin + .360),
                       (x - .008, y0 + .060, chin + .360)], (0, 0, -.016), band, HEAD)
        for sgn in (1, -1):
            strap = [(sgn * .118 * w, y0 - .004, chin + .215), (sgn * .112 * w, y0 + .012, chin + .215),
                     (sgn * .050 * w, y0 - .082, chin + .006), (sgn * .050 * w, y0 - .098, chin + .006)]
            f.s.plate(strap, (sgn * .008, 0, 0), band, HEAD)

    return Piece(draw, (), ("headwear",), LAYERS["worn"], hat_line=.205)


@piece
def headscarf(colour="book_blue", band="cream"):
    """A cloth tied over the head, its ends hanging at the nape."""
    def draw(f, head):
        chin, y0 = head["chin"], head["y"]
        crowned(f, head, colour, band, (0, 0.0, 0.0), ((1.07, .200), (1.08, .240), (.96, .290), (.58, .322), (.15, .334)))
        for sgn in (1, -1):
            tail = [(0, y0 + .118, chin + .205), (sgn * .050, y0 + .130, chin + .110), (sgn * .012, y0 + .134, chin + .100)]
            f.s.plate(tail, (0, .014, 0), colour, HEAD)

    return Piece(draw, (), ("headwear",), LAYERS["worn"], hat_line=.200)
