"""Tops: shirts and blouses (see kit_pieces)."""

from mathutils import Vector

from fresh_mesh import ellipse
from fresh_people import X
from kit_body import ARM, NECK, SHOULDER_LIFT, TORSO
from kit_pieces import LAYERS, SHIRT_EASE, SIDES, SPINE, TOP_EASE, Piece, piece, square, steps, torso_tube


def collar_wing(f, hit, sgn, colour):
    """One wing of an open collar, lying flat on the shirt from the neck out to its point."""
    outline = ((.004, 1.478), (.030, 1.455), (.078, 1.482), (.046, 1.512))
    front = [Vector((sgn * x, hit(sgn * x, z) - .007, z)) for x, z in outline]
    f.s.plate(front, (0, .016, 0), colour, SPINE)


def front_of(f):
    """Whether a face's middle is on the front of the body, for an inlay."""
    return lambda middle: middle.y < f.lean(middle.z)


def inlay_front(f, start, x0, x1, low, high, colour):
    """A rectangle of another colour in the front of the garment whose faces begin at `start`."""
    f.s.inlay(start, square(x0, x1, low, high), colour, front_of(f))


# a swatch a little darker, for the flaps and plackets of a shirt that is all one colour
SHADE = {"tan_uniform": "leather_brown", "denim": "navy", "flannel": "barn_red", "paint_white": "concrete", "linen": "concrete"}


def shirt_front(f, start, trim):
    """The placket with its buttons, cut into the shirt."""
    inlay_front(f, start, -.015, .015, 1.065, 1.44, trim)
    for z in (1.11, 1.22, 1.33):
        inlay_front(f, start, -.008, .008, z - .008, z + .008, "straw")


def shirt_chest(f, start, sgn, colour, trim):
    """One chest pocket: its seam down the sides and along the foot, and its buttoned flap."""
    x0, x1 = sorted(sgn * x for x in (.045, .120))
    inlay_front(f, start, x0, x1, 1.262, 1.350, trim)
    inlay_front(f, start, x0 + .007, x1 - .007, 1.270, 1.340, colour)
    inlay_front(f, start, x0, x1, 1.335, 1.362, trim)
    middle = (x0 + x1) / 2
    inlay_front(f, start, middle - .007, middle + .007, 1.340, 1.354, "straw")


@piece
def work_shirt(colour="flannel", trim="barn_red"):
    """A long-sleeved shirt, tucked in: placket, buttons, two chest pockets and an open collar."""
    hem, end = 1.05, .725

    def draw(f, _head):
        start = len(f.s.faces)
        body = torso_tube(f, steps([1.10, 1.20, 1.33, 1.43, 1.505], hem, 1.53), SHIRT_EASE, colour)
        f.sleeves(body, end, .009, lambda x: trim if x > .66 else colour)
        hit = f.s.surface(start)
        shade = trim if trim != colour else SHADE.get(colour, "dark_brown")
        if not f.has("tie"):
            shirt_front(f, start, shade)
        for _side, sgn in SIDES:
            if not f.has("outer"):
                shirt_chest(f, start, sgn, colour, shade)
                collar_wing(f, hit, sgn, trim)

    return Piece(draw, ((TORSO, hem, 1.53), (ARM, 0.0, end), (NECK, 1.0, 1.515)), ("top",), LAYERS["tucked"])


@piece
def dress_top(colour="cream", bodice="wood_dark"):
    """A blouse with puffed short sleeves under a laced bodice."""
    hem, end, waist = 1.05, .31, 1.285

    def draw(f, _head):
        zs = steps([1.07, 1.13, 1.20, waist, 1.33, 1.38, 1.43, 1.47, 1.505], hem, 1.53)
        start = len(f.s.faces)
        body = torso_tube(f, zs, SHIRT_EASE, lambda z: bodice if z < waist else colour)
        f.sleeves(body, end, .006, lambda x: bodice if x > end - .03 else colour, puff=.022)
        collar(f, ((1.522, SHIRT_EASE + .004), (1.537, SHIRT_EASE)), colour)
        for _side, sgn in SIDES:                      # the bodice's straps, woven into the blouse from the front, over the shoulder and down the back
            x0, x1 = sorted(sgn * x for x in (.064, .094))
            f.s.inlay(start, square(x0, x1, waist - .01, 2.0), bodice)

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


def shoulder_strap(f, sgn, low, width, ease, colour):
    """A strap from the height low in front, over the shoulder and down to the same height behind, lying ease off the skin."""
    heights = [low, *(z for z in (1.33, 1.38, 1.43, 1.47) if z > low + .02)]
    front = [(z, surface_y(f, .080, z, -1, ease)) for z in heights]
    back = [(z, surface_y(f, .080, z, 1, ease)) for z in reversed(heights)]
    top = 1.505 + SHOULDER_LIFT * .8 + ease
    path = [*front, (top, -.004 + f.lean(1.53)), *back]
    strap = [[Vector((sgn * (.074 + d), y, z)) for d in (-width / 2, width / 2)] for z, y in path]
    for (a, b), (c, d) in zip(strap, strap[1:]):
        out = Vector((0, a.y + c.y - 2 * f.lean(1.4), max(0.0, a.z + c.z - 2.9))).normalized()
        f.s.plate([a, b, d, c], tuple(-out * .010), colour, f.torso_weights(a.lerp(c, .5)))


# the tank top's upper edge: how far each column of the ring, front centre to back centre, stands off a level cut
SCOOP = (-.035, .012, .004, -.055, -.008, .012, -.012)


@piece
def tank_top(colour="paint_white", trim="paint_white"):
    """A sleeveless top, scooped at the neck and under the arms, on two narrow straps."""
    hem, edge = 1.05, 1.36

    def draw(f, _head):
        rows = torso_tube(f, [hem, 1.07, 1.20, 1.33, edge], SHIRT_EASE, lambda z: trim if z > 1.33 else colour)[1]
        group = f.s.group
        inside = f.upper([hem, 1.07, 1.20, 1.33, edge], .002, colour, shown=lambda _a, _b: False)[1]
        f.s.group = group
        for k in range(12):                       # cut away under the arms, scooped at the neck in front and behind
            for ring in (rows[-1], inside[-1]):
                f.s.verts[ring[k]].z += SCOOP[min(k, 12 - k)]
        start = len(f.s.faces)
        for k in range(12):                       # the top edge turned in to the skin
            f.s.face((rows[-1][k], rows[-1][(k + 1) % 12], inside[-1][(k + 1) % 12], inside[-1][k]), trim)
        f.s.aim(start, (0, 0, 1))
        for _side, sgn in SIDES:
            shoulder_strap(f, sgn, edge - .01, .026, .012, trim)

    return Piece(draw, ((TORSO, hem, edge),), ("top",), LAYERS["tucked"])


@piece
def polo(colour="leaf_dark", trim="paint_white"):
    """Short sleeves, a folded collar and two buttons."""
    def draw(f, _head):
        start = len(f.s.faces)
        knit(f, colour, colour, 1.02, .36)
        hit = f.s.surface(start)
        for z in (1.40, 1.45):
            inlay_front(f, start, -.008, .008, z - .008, z + .008, trim)
        for sgn in (1, -1):
            collar_wing(f, hit, sgn, trim)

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
        collar(f, ((1.515, TOP_EASE + .012), (1.550, TOP_EASE)), colour)
        hood = []
        for z, w, d in ((1.34, .040, .012), (1.43, .100, .026), (1.50, .085, .028)):
            back = surface_y(f, w * .7, z, 1, TOP_EASE)                      # measured off the middle, where the back is furthest forward
            hood.append(ellipse((0, back + d - .014, z), w, d, 8, X, (0, 1, 0)))
        f.s.loft(hood, colour, SPINE)
        f.s.inlay(start, ((-.095, 1.065), (.095, 1.065), (.062, 1.19), (-.062, 1.19)), trim, front_of(f))     # the pouch
        for sgn in (1, -1):
            x0, x1 = sorted(sgn * x for x in (.018, .029))
            inlay_front(f, start, x0, x1, 1.37, 1.48, trim)                  # a cord

    return pull_on(1.00, .72, draw)
