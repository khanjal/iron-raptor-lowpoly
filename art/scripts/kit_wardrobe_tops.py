"""Tops: shirts and blouses (see kit_pieces)."""

from fresh_mesh import blend, ellipse
from fresh_people import TORSO_STOPS, X
from kit_body import ARM, NECK, TORSO
from kit_pieces import LAYERS, SHIRT_EASE, SIDES, SPINE, TOP_EASE, Piece, piece, sleeve, square, steps, torso_tube


def patch(f, hit, corners, proud, colour):
    """A flat patch lying on a garment's front (hit: the ray finder over that garment)."""
    f.s.plate([(x, hit(x, z) - proud, z) for x, z in corners], (0, proud + .016, 0), colour, SPINE)


def shirt_front(f, hit, trim):
    """The placket with its buttons."""
    front = [(z, hit(0.0, z)) for z in (1.06, 1.20, 1.33, 1.44)]
    for (z0, y0), (z1, y1) in zip(front, front[1:]):
        pts = [(-.015, y0 - .006, z0), (.015, y0 - .006, z0), (.015, y1 - .006, z1), (-.015, y1 - .006, z1)]
        f.s.plate(pts, (0, .016, 0), trim, blend((z0 + z1) / 2, TORSO_STOPS))
    for z in (1.11, 1.22, 1.33):
        y = hit(0.0, z) - .011
        f.s.plate([(x, y, zz) for x, zz in square(-.007, .007, z - .007, z + .007)], (0, .010, 0), "straw", blend(z, TORSO_STOPS))


def shirt_chest(f, hit, sgn, colour, trim):
    """One chest pocket with its flap, and one wing of the open collar."""
    pocket = [(sgn * x, z) for x, z in square(.045, .125, 1.265, 1.345)]
    patch(f, hit, pocket, .009, colour)
    patch(f, hit, [(sgn * x, z) for x, z in square(.040, .130, 1.343, 1.368)], .015, trim)
    neck, lean = f.factor["neck"], f.lean(1.5)
    flap = [(sgn * .004, -.056 + lean, 1.545), (sgn * .072 * neck, -.040 + lean, 1.553), (sgn * .095, hit(sgn * .095, 1.475) - .012, 1.475),
            (sgn * .030, hit(sgn * .030, 1.465) - .012, 1.462)]
    f.s.plate(flap, (0, .022, .006), trim, SPINE)


def shirt_sleeve(f, side, sgn, end, colour, trim):
    sleeve(f, side, sgn, end, .009, colour)
    band = [f.arm_skin(sgn, x, ease) for x, ease in ((.690, .008), (.694, .018), (.736, .010))]
    f.s.loft(band, trim, f.arm_weights(side), caps=(False, False))


@piece
def work_shirt(colour="flannel", trim="barn_red"):
    """A long-sleeved shirt, tucked in: placket, buttons, two chest pockets and an open collar."""
    hem, end = 1.05, .725

    def draw(f, _head):
        start = len(f.s.faces)
        torso_tube(f, steps([1.10, 1.20, 1.33, 1.43, 1.505], hem, 1.53), SHIRT_EASE, colour)
        hit = f.s.surface(start)
        shirt_front(f, hit, trim)
        for side, sgn in SIDES:
            if not f.has("outer"):
                shirt_chest(f, hit, sgn, colour, trim)
            shirt_sleeve(f, side, sgn, end, colour, trim)

    return Piece(draw, ((TORSO, hem, 1.53), (ARM, 0.0, end), (NECK, 1.0, 1.515)), ("top",), LAYERS["tucked"])


@piece
def dress_top(colour="cream", bodice="wood_dark"):
    """A blouse with puffed short sleeves under a laced bodice."""
    hem, end, waist = 1.05, .31, 1.285

    def draw(f, _head):
        zs = steps([1.07, 1.13, 1.20, waist, 1.33, 1.38, 1.43, 1.47, 1.505], hem, 1.512)
        torso_tube(f, zs, SHIRT_EASE, lambda z: bodice if z < waist else colour)
        rings = [f.torso_skin(1.512, SHIRT_EASE), f.torso_skin(1.512, -.008)]
        f.s.loft(rings, colour, f.torso_weights, caps=(False, False))
        for side, sgn in SIDES:
            sleeve(f, side, sgn, end, .006, colour, puff=.022)
            band = [f.arm_skin(sgn, x, ease) for x, ease in ((end - .03, .006), (end - .026, .014), (end + .002, .012), (end + .004, .003))]
            f.s.loft(band, bodice, f.arm_weights(side), caps=(False, False))
            path = [(z, x) for z, x in ((waist - .01, .062), (1.36, .078), (1.435, .090), (1.50, .072))]
            strap = [ellipse((sgn * x, f.torso_at(z)[1] - SHIRT_EASE, z), .015, .009, 4, X, (0, .5, .5)) for z, x in path]
            f.s.loft(strap, bodice, f.torso_weights)

    return Piece(draw, ((TORSO, hem, 1.53), (ARM, 0.0, end)), ("top",), LAYERS["tucked"])


@piece
def tee(colour="rust", trim="cream"):
    """A short-sleeved top worn over the waistband, with a contrast neck and sleeve bands."""
    hem, end = 1.02, .36

    def draw(f, _head):
        torso_tube(f, steps([1.07, 1.20, 1.33, 1.43, 1.505], hem, 1.53), TOP_EASE, colour)
        neck = [f.torso_skin(z, ease) for z, ease in ((1.522, TOP_EASE + .006), (1.537, SHIRT_EASE))]
        f.s.loft(neck, trim, SPINE, caps=(False, False))
        for side, sgn in SIDES:
            sleeve(f, side, sgn, end, .010, colour)
            band = [f.arm_skin(sgn, x, ease) for x, ease in ((end - .030, .012), (end, .014))]
            f.s.loft(band, trim, f.arm_weights(side), caps=(False, False))

    return Piece(draw, ((TORSO, hem, 1.53), (ARM, 0.0, end), (NECK, 1.0, 1.515)), ("top",), LAYERS["top"])


@piece
def sweater(colour="cream", trim="cream"):
    """A long-sleeved crew-neck with ribbed hem and cuffs."""
    hem, end = 1.02, .72

    def draw(f, _head):
        torso_tube(f, steps([1.07, 1.20, 1.33, 1.43, 1.505], hem, 1.53), TOP_EASE, lambda z: trim if z < 1.07 else colour)
        neck = [f.torso_skin(z, ease) for z, ease in ((1.522, TOP_EASE + .006), (1.540, SHIRT_EASE))]
        f.s.loft(neck, trim, SPINE, caps=(False, False))
        for side, sgn in SIDES:
            sleeve(f, side, sgn, end, .012, colour)
            band = [f.arm_skin(sgn, x, ease) for x, ease in ((end - .05, .013), (end - .046, .019), (end + .004, .017))]
            f.s.loft(band, trim, f.arm_weights(side), caps=(False, False))

    return Piece(draw, ((TORSO, hem, 1.53), (ARM, 0.0, end), (NECK, 1.0, 1.515)), ("top",), LAYERS["top"])


def knit(f, colour, trim, hem, end):
    """The body and sleeves of a pull-on top; end: how far along the arm the sleeves reach, 0 for none."""
    torso_tube(f, steps([1.07, 1.20, 1.33, 1.43, 1.505], hem, 1.53), TOP_EASE, lambda z: trim if z < 1.07 else colour)
    for side, sgn in SIDES:
        if end:
            sleeve(f, side, sgn, end, .011, colour)
            band = [f.arm_skin(sgn, x, ease) for x, ease in ((end - .030, .012), (end, .015))]
            f.s.loft(band, trim, f.arm_weights(side), caps=(False, False))


def collar(f, rows, colour):
    """A band round the neck: rows of (height, ease)."""
    f.s.loft([f.torso_skin(z, ease) for z, ease in rows], colour, SPINE, caps=(False, False))


def pull_on(hem, end, draw, neck=1.515):
    covers = [(TORSO, hem, 1.53), (NECK, 1.0, neck)]
    if end:
        covers.append((ARM, 0.0, end))
    return Piece(draw, tuple(covers), ("top",), LAYERS["top"])


@piece
def cap_sleeve_top(colour="paint_white", trim="paint_white"):
    """A light summer top with sleeves that only cap the shoulder."""
    def draw(f, _head):
        knit(f, colour, trim, 1.02, .24)
        collar(f, ((1.522, TOP_EASE + .006), (1.535, SHIRT_EASE)), trim)

    return pull_on(1.02, .24, draw)


@piece
def polo(colour="leaf_dark", trim="paint_white"):
    """Short sleeves, a folded collar and two buttons."""
    def draw(f, _head):
        start = len(f.s.faces)
        knit(f, colour, colour, 1.02, .36)
        hit = f.s.surface(start)
        for sgn in (1, -1):
            flap = [(sgn * .004, -.056, 1.545), (sgn * .070, -.040, 1.553), (sgn * .085, hit(sgn * .085, 1.47) - .012, 1.47),
                    (sgn * .022, hit(sgn * .022, 1.46) - .012, 1.46)]
            f.s.plate(flap, (0, .020, .006), trim, SPINE)
        for z in (1.40, 1.45):
            y = hit(0.0, z) - .009
            f.s.plate([(x, y, zz) for x, zz in square(-.007, .007, z - .007, z + .007)], (0, .010, 0), trim, SPINE)

    return pull_on(1.02, .36, draw)


@piece
def turtleneck(colour="metal_dark"):
    """Long sleeves and a rolled neck."""
    def draw(f, _head):
        knit(f, colour, colour, 1.02, .72)
        collar(f, ((1.515, TOP_EASE + .004), (1.555, SHIRT_EASE + .004), (1.575, SHIRT_EASE - .002)), colour)

    return pull_on(1.02, .72, draw, 1.56)


@piece
def hoodie(colour="book_blue", trim="metal_galv"):
    """A loose sweatshirt: a hood lying on the back, a pouch in front and two cords."""
    def draw(f, _head):
        start = len(f.s.faces)
        knit(f, colour, trim, 1.00, .72)
        hit = f.s.surface(start)
        collar(f, ((1.515, TOP_EASE + .012), (1.550, TOP_EASE)), colour)
        back = f.torso_at(1.43)[2] + TOP_EASE
        hood = [ellipse((0, back + y, z), w, d, 8, X, (0, 1, 0)) for z, y, w, d in ((1.34, .004, .040, .012), (1.43, .030, .100, .034), (1.52, .018, .085, .040))]
        f.s.loft(hood, colour, SPINE)
        pouch = [f.torso_skin(z, TOP_EASE + .007) for z in (1.07, 1.11, 1.17)]
        start = len(f.s.faces)
        f.s.loft(pouch, trim, f.torso_weights, caps=(False, False))
        f.hidden.update(i for i in range(start, len(f.s.faces)) if max(f.s.verts[v].y for v in f.s.faces[i]) > -.03 or i - start >= 8)
        for sgn in (1, -1):
            patch(f, hit, [(sgn * x, z) for x, z in square(.018, .028, 1.37, 1.47)], .010, trim)

    return pull_on(1.00, .72, draw)
