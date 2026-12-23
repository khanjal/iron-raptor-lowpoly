"""Outerwear: jackets and coats, over any top (see kit_pieces)."""

from kit_body import ARM, LEG, NECK, PELVIS, TORSO
from kit_pieces import LAYERS, OUTER_EASE, SHIRT_EASE, SPINE, TOP_EASE, UNDER_EASE, Piece, armholes, piece, square, steps, torso_tube
from kit_wardrobe_bottoms import skirt_rows, skirt_weights, tube, worn_over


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

LAP = .995                 # below this height a coat rides on the thighs


SEAT = (.83, .97)             # up this stretch (the upper end is the ring the trousers are widest at) the back of a long coat goes over to the hips, as the seat of the trousers under it does


def ride(f, first, seat):
    """The tails of a coat, below the hips, ride on the thighs like a skirt, so that sitting and running do not bring a leg through them. With `seat`,
    the back stays on the hips as far as the seat does: a squat folds the thighs away from under it."""
    for i in range(first, len(f.s.verts)):
        if f.s.verts[i].z < LAP:
            p = f.s.verts[i]
            weights = skirt_weights(p)
            hips = max(0.0, min(1.0, (p.z - SEAT[0]) / (SEAT[1] - SEAT[0]))) if seat and p.y > 0 else 0.0
            if hips:
                weights = {bone: share * (1.0 - hips) for bone, share in weights.items()}
                weights[PELVIS] = weights.get(PELVIS, 0.0) + hips
            f.s.weights[i] = weights


def coat(f, colour, look, seat=False):
    """An open coat: look is (hem, sleeve end or 0 for none, the hem band's swatch or None, the edges' swatch or None). One shell a constant distance
    out, its front, hem and neck edges turned in to give it thickness. Returns the ray finder over it."""
    hem, end, band_colour, facing = look
    zs = steps([*((SEAT[1],) if seat else ()), 1.07, 1.20, 1.33, 1.43, 1.505], hem, 1.525)
    out = OUTER_EASE + (.008 if worn_over(f) else 0.0)      # a loose top underneath wants more room
    start, first = len(f.s.faces), len(f.s.verts)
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
    ride(f, first, seat)
    f.hangs = True
    return hit


def open_coat(colour, look):
    end = look[1]
    covers = ((ARM, 0.0, end - .05),) if end else ()
    return Piece(lambda f, _head: coat(f, colour, look, seat=True), covers, ("outer",), LAYERS["outer"])


@piece
def jacket(colour="denim", trim="wood_dark"):
    """An open work jacket to the hips: a gap down the front, faced edges, a hem band."""
    return open_coat(colour, (.98, .68, trim, trim))


@piece
def suit_jacket(colour="navy"):
    """A suit coat: one cloth throughout, longer than a work jacket, with a satin lapel down each side of the opening."""
    def draw(f, _head):
        start = len(f.s.faces)
        coat(f, colour, (.93, .70, None, None), seat=True)
        for sgn in (1, -1):
            roll, peak, neck, fold = (gap(1.22), 1.22), (gap(1.42) + .052, 1.42), (gap(1.52) + .016, 1.52), (gap(1.43) - .006, 1.43)
            for shape in ((roll, peak, fold), (peak, neck, fold)):           # two triangles that share the fold
                f.s.inlay(start, [(sgn * x, z) for x, z in shape], "rubber", lambda middle: middle.y < f.lean(middle.z))

    return Piece(draw, ((ARM, 0.0, .65),), ("outer",), LAYERS["outer"])


@piece
def cardigan(colour="grey_suit", trim="grey_suit"):
    """A knitted coat that hangs open."""
    return open_coat(colour, (.98, .69, None, trim))


@piece
def hivis_vest(colour="hi_vis", stripe="metal_galv"):
    """A sleeveless open vest with two reflective bands, part of its own shell."""
    def draw(f, _head):
        zs = [1.03, 1.035, 1.07, 1.20, 1.235, 1.33, 1.43, 1.505, 1.525]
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
    return open_coat(colour, (.98, 0.0, None, trim))


ROBE_BEHIND = .15           # the robe is longer than a skirt: behind the knee it goes with the shin from higher still, or a crouch brings the leg through it


@piece
def robe(colour="linen", sash="straw"):
    """A long robe: a high collar, wide open sleeves, a sash, and a skirt to the shins with a band down its front and round its hem."""
    hem, end, wrist = .30, .72, .45

    def draw(f, _head):
        start = len(f.s.faces)
        body = torso_tube(f, steps([1.07, 1.20, 1.33, 1.43, 1.505], 1.04, 1.53), TOP_EASE, colour)
        f.sleeves(body, end, lambda x: .012 + .055 * max(0.0, x - wrist) / (end - wrist), lambda x: sash if x > end - .04 else colour)
        collar = [f.torso_skin(z, ease) for z, ease in ((1.515, TOP_EASE + .004), (1.565, SHIRT_EASE + .006), (1.590, SHIRT_EASE + .008))]
        f.s.loft(collar, colour, SPINE, caps=(False, False))
        skirt = skirt_rows(f, hem, (1.085, TOP_EASE - .002))
        tube(f, skirt, [colour] * (len(skirt) - 3) + [sash, sash], sash, ROBE_BEHIND)
        f.s.inlay(start, square(-.018, .018, hem, 1.53), sash, lambda middle: middle.y < f.lean(middle.z))
        belt = [f.torso_skin(z, ease) for z, ease in ((1.050, SHIRT_EASE), (1.050, TOP_EASE + .010), (1.112, TOP_EASE + .010), (1.112, SHIRT_EASE))]
        rows = f.s.loft(belt, sash, f.torso_weights, caps=(False, False))
        f.s.bridge(rows[-1], rows[0], sash)

    return Piece(draw, ((TORSO, 0.0, 1.53), (NECK, 1.0, 1.515), (ARM, 0.0, wrist), (LEG, .62, 1.2)), ("top", "bottom", "robe"), LAYERS["top"])
