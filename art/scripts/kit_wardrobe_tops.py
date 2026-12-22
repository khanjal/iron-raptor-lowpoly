"""Tops: shirts and blouses (see kit_pieces)."""

from mathutils import Vector

from fresh_mesh import blend, ellipse
from fresh_people import TORSO_STOPS, X
from kit_body import ARM, NECK, TORSO
from kit_pieces import LAYERS, SHIRT_EASE, SIDES, SPINE, TOP_EASE, Piece, piece, square, steps, torso_tube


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


@piece
def work_shirt(colour="flannel", trim="barn_red"):
    """A long-sleeved shirt, tucked in: placket, buttons, two chest pockets and an open collar."""
    hem, end = 1.05, .725

    def draw(f, _head):
        start = len(f.s.faces)
        body = torso_tube(f, steps([1.10, 1.20, 1.33, 1.43, 1.505], hem, 1.53), SHIRT_EASE, colour)
        f.sleeves(body, end, .009, lambda x: trim if x > .66 else colour)
        hit = f.s.surface(start)
        if not f.has("tie"):
            shirt_front(f, hit, trim)
        for _side, sgn in SIDES:
            if not f.has("outer"):
                shirt_chest(f, hit, sgn, colour, trim)

    return Piece(draw, ((TORSO, hem, 1.53), (ARM, 0.0, end), (NECK, 1.0, 1.515)), ("top",), LAYERS["tucked"])


@piece
def dress_top(colour="cream", bodice="wood_dark"):
    """A blouse with puffed short sleeves under a laced bodice."""
    hem, end, waist = 1.05, .31, 1.285

    def draw(f, _head):
        zs = steps([1.07, 1.13, 1.20, waist, 1.33, 1.38, 1.43, 1.47, 1.505], hem, 1.512)
        body = torso_tube(f, zs, SHIRT_EASE, lambda z: bodice if z < waist else colour)
        f.sleeves(body, end, .006, lambda x: bodice if x > end - .03 else colour, puff=.022)
        rings = [f.torso_skin(1.512, SHIRT_EASE), f.torso_skin(1.512, -.008)]
        f.s.loft(rings, colour, f.torso_weights, caps=(False, False))
        for _side, sgn in SIDES:
            path = [(z, x) for z, x in ((waist - .01, .062), (1.36, .078), (1.435, .090), (1.50, .072))]
            strap = [ellipse((sgn * x, f.torso_at(z)[1] - SHIRT_EASE, z), .015, .009, 4, X, (0, .5, .5)) for z, x in path]
            f.s.loft(strap, bodice, f.torso_weights)

    return Piece(draw, ((TORSO, hem, 1.53), (ARM, 0.0, end)), ("top",), LAYERS["tucked"])


@piece
def tee(colour="rust", trim="cream"):
    """A short-sleeved top worn over the waistband; the trim colours the neck band and sleeve ends."""
    hem, end = 1.02, .36

    def draw(f, _head):
        body = torso_tube(f, steps([1.07, 1.20, 1.33, 1.43, 1.505], hem, 1.53), TOP_EASE, colour)
        collar(f, ((1.522, TOP_EASE + .006), (1.537, SHIRT_EASE)), trim)
        f.sleeves(body, end, .010, lambda x: trim if x > .31 else colour)

    return pull_on(hem, end, draw)


@piece
def sweater(colour="cream", trim="cream"):
    """A long-sleeved crew-neck with ribbed hem and cuffs."""
    def draw(f, _head):
        knit(f, colour, trim, 1.02, .72)
        collar(f, ((1.522, TOP_EASE + .006), (1.540, SHIRT_EASE)), trim)

    return pull_on(1.02, .72, draw)


def knit(f, colour, trim, hem, end):
    """The body and sleeves of a pull-on top; end: how far along the arm the sleeves reach."""
    body = torso_tube(f, steps([1.07, 1.20, 1.33, 1.43, 1.505], hem, 1.53), TOP_EASE, lambda z: trim if z < 1.07 else colour)
    f.sleeves(body, end, .011, lambda x: trim if x > end - .05 else colour)


def collar(f, rows, colour):
    """A band round the neck: rows of (height, ease)."""
    f.s.loft([f.torso_skin(z, ease) for z, ease in rows], colour, SPINE, caps=(False, False))


def pull_on(hem, end, draw, neck=1.515):
    covers = [(TORSO, hem, 1.53), (NECK, 1.0, neck)]
    if end:
        covers.append((ARM, 0.0, end))
    return Piece(draw, tuple(covers), ("top",), LAYERS["top"])


def surface_y(f, x, z, side, ease):
    """The y of the torso ease off the skin at (x, z); side -1 the front, 1 the back."""
    ring = f.torso_skin(z, ease)
    half = ring[:4] if side < 0 else [ring[6], ring[5], ring[4], ring[3]]
    for a, b in zip(half, half[1:]):
        if abs(x) <= abs(b.x):
            return a.y + (b.y - a.y) * (abs(x) - abs(a.x)) / max(1e-6, abs(b.x) - abs(a.x))
    return half[-1].y


@piece
def tank_top(colour="paint_white", trim="paint_white"):
    """A sleeveless top cut straight under the arms, on two narrow straps."""
    hem, edge = 1.05, 1.36

    def draw(f, _head):
        rows = torso_tube(f, [hem, 1.07, 1.20, 1.33, edge], SHIRT_EASE, lambda z: trim if z > 1.33 else colour)[1]
        group = f.s.group
        inside = f.upper([hem, 1.07, 1.20, 1.33, edge], .002, colour, shown=lambda _a, _b: False)[1]
        f.s.group = group
        start = len(f.s.faces)
        for k in range(12):                       # the top edge turned in to the skin
            f.s.face((rows[-1][k], rows[-1][(k + 1) % 12], inside[-1][(k + 1) % 12], inside[-1][k]), trim)
        f.s.aim(start, (0, 0, 1))
        for _side, sgn in SIDES:
            front = [(z, surface_y(f, .085, z, -1, .012)) for z in (edge - .01, 1.43, 1.505)]
            back = [(z, surface_y(f, .085, z, 1, .012)) for z in (1.505, 1.43, edge - .01)]
            path = [*front, (1.548, -.004 + f.lean(1.53)), *back]
            strap = [[Vector((sgn * (.085 + d), y, z + (.010 if z > 1.49 else 0.0))) for d in (-.013, .013)] for z, y in path]
            for (a, b), (c, d) in zip(strap, strap[1:]):
                f.s.plate([a, b, d, c], (0, 0, -.008), trim, SPINE)

    return Piece(draw, ((TORSO, hem, edge),), ("top",), LAYERS["tucked"])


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
