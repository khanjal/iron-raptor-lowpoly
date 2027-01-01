"""Tops for the office: shirts, knitwear, a blouse, and the top halves of dresses and one-piece suits (see kit_pieces)."""

from mathutils import Vector

from fresh_mesh import ellipse
from fresh_people import X
from kit_body import ARM, NECK, TORSO
from kit_pieces import LAYERS, SHIRT_EASE, SIDES, SPINE, TOP_EASE, Piece, piece, square, steps, torso_tube
from kit_wardrobe_tops import collar, collar_wing, front_of, inlay_front, knit, pull_on, surface_y

RINGS = [1.07, 1.20, 1.33, 1.43, 1.505]          # the body's own heights, where a top bends
TUCKED = 1.05
CUFF = .66                    # how far along the arm a cuff starts


def tucked(end, draw, neck=1.515):
    """A shirt worn inside the waistband."""
    return Piece(draw, ((TORSO, TUCKED, 1.53), (ARM, 0.0, end), (NECK, 1.0, neck)), ("top",), LAYERS["tucked"])


def buttons(f, start, heights, colour):
    """Buttons down the middle of the front, cut into the cloth."""
    for z in heights:
        inlay_front(f, start, -.006, .006, z - .006, z + .006, colour)


def diamond(x, z, wide, high):
    """The corners of a diamond about (x, z)."""
    return ((x - wide, z), (x, z - high), (x + wide, z), (x, z + high))


def chest_pocket(f, start, x0, x1, low, high, seam, colour):
    """A patch pocket: its seam round three sides, its top edge open."""
    inlay_front(f, start, x0, x1, low, high, seam)
    inlay_front(f, start, x0 + .004, x1 - .004, low + .005, high - .004, colour)


def wings(f, start, colour):
    """Both points of a shirt's collar."""
    hit = f.s.surface(start)
    for _side, sgn in SIDES:
        collar_wing(f, hit, sgn, colour)


@piece
def dress_shirt(colour="enamel_white", trim="siding_blue"):
    """A plain buttoned shirt, tucked in: a pointed collar, cuffs, a placket and one chest pocket."""
    def draw(f, _head):
        start = len(f.s.faces)
        body = torso_tube(f, steps(RINGS, TUCKED, 1.53), SHIRT_EASE, colour)
        f.sleeves(body, .725, .009, lambda x: trim if x > CUFF else colour)
        for x in (-.016, .016):
            inlay_front(f, start, x - .002, x + .002, 1.065, 1.47, trim)
        buttons(f, start, (1.11, 1.20, 1.29, 1.38), trim)
        chest_pocket(f, start, .050, .110, 1.275, 1.350, trim, colour)
        wings(f, start, trim)

    return tucked(.725, draw)


@piece
def rolled_shirt(colour="siding_blue", trim="label_white"):
    """The same shirt late in the day: open at the neck, the sleeves rolled to the elbow."""
    end = .50

    def draw(f, _head):
        start = len(f.s.faces)
        body = torso_tube(f, steps(RINGS, TUCKED, 1.53), SHIRT_EASE, colour)
        f.sleeves(body, end, lambda x: .017 if x > .43 else .010, lambda x: trim if x > .43 else colour)
        f.s.inlay(start, ((-.030, 1.54), (0.0, 1.40), (.030, 1.54)), "skin", front_of(f))
        for x in (-.016, .016):
            inlay_front(f, start, x - .002, x + .002, 1.065, 1.40, trim)
        buttons(f, start, (1.11, 1.20, 1.29), trim)
        wings(f, start, colour)

    return tucked(end, draw)


@piece
def holiday_shirt(colour="trailer_teal", flowers="enamel_cream", middles="food_orange"):
    """A loose short-sleeved shirt with big flowers, for a Friday."""
    end = .38

    def draw(f, _head):
        start = len(f.s.faces)
        body = torso_tube(f, steps(RINGS, 1.00, 1.53), TOP_EASE, colour)
        f.sleeves(body, end, .018, colour)
        f.s.inlay(start, ((-.034, 1.54), (0.0, 1.40), (.034, 1.54)), "skin", front_of(f))
        for x, z in ((-.085, 1.36), (.080, 1.29), (-.055, 1.20), (.100, 1.13), (-.110, 1.09)):
            f.s.inlay(start, diamond(x, z, .034, .034), flowers)
            f.s.inlay(start, diamond(x, z, .009, .009), middles)
        inlay_front(f, start, -.002, .002, 1.005, 1.40, flowers)
        wings(f, start, colour)

    return pull_on(1.00, end, draw)


@piece
def breton_top(colour="enamel_cream", stripe="navy"):
    """A long-sleeved jersey with navy stripes."""
    hem, bars = 1.02, (1.075, 1.165, 1.255, 1.345)

    def draw(f, _head):
        stops = sorted({hem, 1.53, *RINGS, *bars, *[z + .026 for z in bars]})
        start = len(f.s.faces)
        body = torso_tube(f, stops, TOP_EASE, lambda z: stripe if any(b < z < b + .026 for b in bars) else colour)
        f.sleeves(body, .72, .011, colour)
        for x in (.40, .56):
            for _side, sgn in SIDES:
                low, high = sorted((sgn * x, sgn * (x + .026)))
                f.s.inlay(start, square(low, high, -1.0, 1.0), stripe, axes=(0, 1))
        collar(f, ((1.522, TOP_EASE + .006), (1.537, SHIRT_EASE)), colour)

    return pull_on(hem, .72, draw)


@piece
def quarter_zip(colour="book_green", trim="beetle_green", zip_colour="metal_galv"):
    """A fleece pullover with a stand-up collar and a short zip."""
    def draw(f, _head):
        start = len(f.s.faces)
        knit(f, colour, trim, 1.02, .72)
        collar(f, ((1.515, TOP_EASE + .004), (1.556, SHIRT_EASE + .010), (1.566, SHIRT_EASE + .004)), trim)
        inlay_front(f, start, -.010, .010, 1.36, 1.57, trim)
        inlay_front(f, start, -.003, .003, 1.37, 1.57, zip_colour)
        inlay_front(f, start, -.007, .007, 1.355, 1.375, zip_colour)

    return pull_on(1.02, .72, draw, 1.55)


def shirt_in_a_v(f, start, edge, shirt, low):
    """A V neck with the shirt in it: the knitted edge, the shirt and its collar."""
    f.s.inlay(start, ((-.070, 1.54), (0.0, low - .018), (.070, 1.54)), edge, front_of(f))
    f.s.inlay(start, ((-.058, 1.54), (0.0, low), (.058, 1.54)), shirt, front_of(f))
    wings(f, start, shirt)


@piece
def v_neck_sweater(colour="alien_violet", trim="grape_purple", shirt="paper"):
    """A fine sweater over a shirt, whose collar and cuffs show."""
    def draw(f, _head):
        start = len(f.s.faces)
        body = torso_tube(f, steps(RINGS, 1.02, 1.53), TOP_EASE, lambda z: trim if z < 1.07 else colour)

        def sleeve(x):
            if x > .69:
                return shirt
            return trim if x > .64 else colour

        f.sleeves(body, .725, .011, sleeve)
        shirt_in_a_v(f, start, trim, shirt, 1.36)

    return pull_on(1.02, .725, draw)


@piece
def argyle_vest(colour="fabric_mustard", trim="brick", shirt="egg_white"):
    """A sleeveless sweater with a column of diamonds, over a white shirt."""
    def draw(f, _head):
        start = len(f.s.faces)
        body = torso_tube(f, steps(RINGS, 1.02, 1.53), TOP_EASE, lambda z: trim if z < 1.07 else colour)
        knitted = range(start, len(f.s.faces))
        f.sleeves(body, .725, .010, shirt)
        for x, heights in ((-.075, (1.13, 1.23, 1.33)), (0.0, (1.13, 1.23)), (.075, (1.13, 1.23, 1.33))):
            for z in heights:
                f.s.inlays.append((knitted, list(diamond(x, z, .034, .046)), trim, front_of(f), (0, 2), 0.0))
        shirt_in_a_v(f, start, trim, shirt, 1.37)

    return pull_on(1.02, .725, draw)


@piece
def festive_sweater(colour="label_red", trim="pine", snow="white_b"):
    """A winter sweater with a row of trees, snow above and below, and a band round the cuffs."""
    def draw(f, _head):
        start = len(f.s.faces)
        knit(f, colour, trim, 1.01, .72)
        collar(f, ((1.522, TOP_EASE + .006), (1.545, SHIRT_EASE)), trim)
        for x in (-.10, 0.0, .10):
            for low, wide, high in ((1.190, .034, .045), (1.220, .025, .040)):
                f.s.inlay(start, ((x - wide, low), (x + wide, low), (x, low + high)), trim, front_of(f))
        for z, across in ((1.13, (-.10, 0.0, .10)), (1.225, (-.05, .05)), (1.345, (-.10, 0.0, .10))):
            for x in across:
                f.s.inlay(start, diamond(x, z, .010, .012), snow, front_of(f))

    return pull_on(1.01, .72, draw)


@piece
def bow_blouse(colour="fabric_pink", bow="wing_blue"):
    """A soft blouse, tucked in, with full sleeves and a bow at the neck."""
    def draw(f, _head):
        start = len(f.s.faces)
        body = torso_tube(f, steps(RINGS, TUCKED, 1.53), SHIRT_EASE + .003, colour)
        f.sleeves(body, .715, .006, colour, puff=.016)
        collar(f, ((1.515, SHIRT_EASE + .010), (1.545, SHIRT_EASE + .003)), bow)
        hit = f.s.surface(start)
        for _side, sgn in SIDES:
            loop = ((.004, 1.497), (.050, 1.472), (.054, 1.520), (.004, 1.507))
            tail = ((.002, 1.500), (.016, 1.494), (.044, 1.405), (.020, 1.400))
            for outline, proud in ((tail, .006), (loop, .012)):
                f.s.plate([Vector((sgn * x, hit(sgn * x, min(z, 1.50)) - proud, z)) for x, z in outline], (0, .012, 0), bow, SPINE)
        knot = ((-.010, 1.492), (.010, 1.492), (.010, 1.512), (-.010, 1.512))
        f.s.plate([Vector((x, hit(0.0, 1.49) - .020, z)) for x, z in knot], (0, .020, 0), bow, SPINE)

    return tucked(.715, draw)


@piece
def pajama_top(colour="tile_blue", piping="banana_yellow"):
    """A loose night shirt with piped edges and a pocket."""
    def draw(f, _head):
        start = len(f.s.faces)
        body = torso_tube(f, steps(RINGS, .99, 1.53), TOP_EASE, lambda z: piping if z < 1.0 else colour)
        f.sleeves(body, .70, .017, lambda x: piping if x > .69 else colour)
        f.s.inlay(start, ((-.036, 1.54), (0.0, 1.40), (.036, 1.54)), "skin", front_of(f))
        inlay_front(f, start, .010, .016, 1.0, 1.40, piping)
        buttons(f, start, (1.08, 1.19, 1.30), piping)
        chest_pocket(f, start, .050, .115, 1.255, 1.345, piping, colour)
        wings(f, start, piping)

    return pull_on(.99, .70, draw)


@piece
def dress_bodice(colour="cap_red", trim="berry_red"):
    """The upper half of a day dress: short sleeves, a round neck and a belt (its skirt is day_skirt)."""
    end = .33

    def draw(f, _head):
        body = torso_tube(f, steps(RINGS, TUCKED, 1.53), SHIRT_EASE, colour)
        f.sleeves(body, end, .008, lambda x: trim if x > end - .02 else colour)
        collar(f, ((1.515, SHIRT_EASE + .006), (1.532, SHIRT_EASE)), trim)

    return tucked(end, draw)


@piece
def wrap_bodice(colour="water_blue", edge="label_blue"):
    """The upper half of a wrap dress: long sleeves and a crossed front."""
    def draw(f, _head):
        start = len(f.s.faces)
        body = torso_tube(f, steps(RINGS, TUCKED, 1.53), SHIRT_EASE, colour)
        f.sleeves(body, .70, .010, lambda x: edge if x > .68 else colour)
        f.s.inlay(start, ((-.062, 1.54), (.006, 1.335), (.062, 1.54)), edge, front_of(f))
        f.s.inlay(start, ((-.050, 1.54), (.004, 1.360), (.050, 1.54)), "skin", front_of(f))
        f.s.inlay(start, ((.010, 1.336), (.000, 1.348), (-.110, 1.085), (-.100, 1.075)), edge, front_of(f))

    return tucked(.70, draw)


@piece
def coverall_top(colour="basket_orange", trim="concrete", zip_colour="metal_galv"):
    """The upper half of a boiler suit: a long zip, two flapped pockets and a name patch."""
    def draw(f, _head):
        start = len(f.s.faces)
        body = torso_tube(f, steps(RINGS, TUCKED, 1.53), SHIRT_EASE + .004, colour)
        f.sleeves(body, .72, .013, lambda x: trim if x > .68 else colour)
        inlay_front(f, start, -.004, .004, 1.055, 1.50, zip_colour)
        for _side, sgn in SIDES:
            x0, x1 = sorted((sgn * .045, sgn * .120))
            chest_pocket(f, start, x0, x1, 1.255, 1.345, trim, colour)
            inlay_front(f, start, x0, x1, 1.325, 1.350, trim)
        wings(f, start, trim)

    return tucked(.72, draw)


@piece
def creature_top(colour="apple_green", belly="apple_yellow"):
    """The upper half of a fleece creature suit: a pale belly, a hood with two ears on the back, loose sleeves."""
    def draw(f, _head):
        start = len(f.s.faces)
        body = torso_tube(f, steps(RINGS, 1.00, 1.53), TOP_EASE, colour)
        f.sleeves(body, .72, .020, lambda x: belly if x > .69 else colour)
        collar(f, ((1.515, TOP_EASE + .012), (1.550, TOP_EASE)), colour)
        oval = [(.085 * c, 1.19 + .150 * s) for c, s in ((1, 0), (.8, .6), (.35, .94), (-.35, .94), (-.8, .6), (-1, 0), (-.9, -.9), (.9, -.9))]
        f.s.inlay(start, oval, belly, front_of(f))
        hood_back(f, colour)
        for _side, sgn in SIDES:
            root = Vector((sgn * .055, surface_y(f, .05, 1.47, 1, TOP_EASE) + .024, 1.475))
            ear = [root + Vector((sgn * x, 0.0, z)) for x, z in ((-.034, 0.0), (.034, 0.0), (.032, .040), (.016, .066), (-.016, .066), (-.032, .040))]
            f.s.plate(ear, (0, .024, 0), belly, SPINE)

    return pull_on(1.00, .72, draw)


def hood_back(f, colour):
    """A hood lying on the back."""
    rows = []
    for z, w, d in ((1.34, .040, .012), (1.43, .100, .026), (1.50, .085, .028)):
        back = surface_y(f, w * .7, z, 1, TOP_EASE)
        rows.append(ellipse((0, back + d - .014, z), w, d, 8, X, (0, 1, 0)))
    f.s.loft(rows, colour, SPINE)
