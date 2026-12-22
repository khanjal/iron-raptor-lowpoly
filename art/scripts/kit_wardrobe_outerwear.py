"""Outerwear: jackets and coats, over any top (see kit_pieces)."""

from kit_body import ARM
from kit_pieces import LAYERS, OUTER_EASE, UNDER_EASE, Piece, armholes, piece, steps, torso_tube
from kit_wardrobe_bottoms import worn_over


def gap(z):
    """Half the opening of a coat at height z: narrow at the waist, a V up to the neck."""
    return .046 + .034 * max(0.0, min(1.0, (z - 1.22) / .28))


# round an open shell, from one edge of the front to the other
AROUND = [(12, 1), *[(k, k + 1) for k in range(1, 11)], (11, 13)]


def turned(f, outer, inner, pairs, colour):
    """The edge of a shell turned in: quads between two rings of vertex ids, for each (i, j) of pairs."""
    for i, j in pairs:
        f.s.face((outer[i], outer[j], inner[j], inner[i]), colour)


def edges(f, rows, inside, paints):
    """Turn a shell's front, hem and neck edges in to the inner ring. paints: the fronts', the hem's and the neck's swatches."""
    front, hem, neck = paints
    for edge, way in ((12, -1), (13, 1)):
        start = len(f.s.faces)
        for low, high, deep, deeper in zip(rows, rows[1:], inside, inside[1:]):
            f.s.face((low[edge], high[edge], deeper[edge], deep[edge]), front)
        f.s.aim(start, (way, -.3, 0))
    for row, paint, way in ((0, hem, -1), (-1, neck, 1)):
        start = len(f.s.faces)
        turned(f, rows[row], inside[row], AROUND, paint)
        f.s.aim(start, (0, 0, way))


def coat(f, colour, look):
    """An open coat: look is (hem, sleeve end or 0 for none, the hem band's swatch or None, the edges' swatch or None). One shell a constant distance
    out, its front, hem and neck edges turned in to give it thickness. Returns the ray finder over it."""
    hem, end, band_colour, facing = look
    zs = steps([1.07, 1.20, 1.33, 1.43, 1.505], hem, 1.525)
    out = OUTER_EASE + (.008 if worn_over(f) else 0.0)      # a loose top underneath wants more room
    start = len(f.s.faces)
    body = torso_tube(f, zs, out, lambda z: band_colour if band_colour and z < 1.07 else colour, gap)
    hit = f.s.surface(start)
    heights, rows, group = body
    inside = f.upper(heights, out - .016, colour, gap, shown=lambda _a, _b: False)[1]
    f.s.group = group
    edges(f, rows, inside, (facing or colour, band_colour or colour, facing or colour))
    if end:
        f.sleeves(body, end, lambda x: out - .006 if x < .3 else out - .018, lambda x: (facing or colour) if x > end - .045 else colour)
    else:
        armholes(f, body, colour)
    return hit


def open_coat(colour, look):
    end = look[1]
    covers = ((ARM, 0.0, end - .05),) if end else ()
    return Piece(lambda f, _head: coat(f, colour, look), covers, ("outer",), LAYERS["outer"])


@piece
def jacket(colour="denim", trim="wood_dark"):
    """An open work jacket to the hips: a gap down the front, faced edges, a hem band."""
    return open_coat(colour, (.98, .68, trim, trim))


@piece
def suit_jacket(colour="navy"):
    """A suit coat: one cloth throughout, longer than a work jacket, with a flat lapel down each side of the opening."""
    def draw(f, _head):
        hit = coat(f, colour, (.93, .70, None, None))
        for sgn in (1, -1):
            roll, peak, neck, fold = (gap(1.22) + .004, 1.22), (gap(1.42) + .052, 1.42), (gap(1.505) + .014, 1.505), (gap(1.43), 1.43)
            # one flat shape, made of two triangles that share its fold
            for shape in ((roll, peak, fold), (peak, neck, fold)):
                # the fold lies on the coat and the outer points stand up, so the lapel is a plane of its own
                f.s.plate([(sgn * x, hit(sgn * max(x, gap(z) + .006), z) - {peak[0]: .016, neck[0]: .006, roll[0]: .004}.get(x, .002), z)
                           for x, z in shape], (0, .012, 0), colour, "spine_03")

    return Piece(draw, ((ARM, 0.0, .65),), ("outer",), LAYERS["outer"])


@piece
def cardigan(colour="grey_suit", trim="grey_suit"):
    """A knitted coat that hangs open."""
    return open_coat(colour, (.98, .69, None, trim))


@piece
def hivis_vest(colour="hi_vis", stripe="metal_galv"):
    """A sleeveless open vest with two reflective bands, part of its own shell."""
    def draw(f, _head):
        zs = [1.00, 1.035, 1.07, 1.20, 1.235, 1.33, 1.43, 1.505, 1.525]
        body = torso_tube(f, zs, OUTER_EASE, lambda z: stripe if z < 1.035 or 1.20 < z < 1.235 else colour, gap)
        heights, rows, group = body
        inside = f.upper(heights, UNDER_EASE, colour, gap, shown=lambda _a, _b: False)[1]       # down to the skin: no slot between vest and shirt
        f.s.group = group
        edges(f, rows, inside, (stripe, stripe, stripe))
        armholes(f, body, colour)

    return Piece(draw, (), ("outer",), LAYERS["outer"])


@piece
def vest(colour="leather_brown", trim="wood_dark"):
    """A sleeveless waistcoat, open down the front."""
    return open_coat(colour, (1.00, 0.0, None, trim))
