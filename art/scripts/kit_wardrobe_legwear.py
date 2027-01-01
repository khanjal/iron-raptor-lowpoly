"""Bottoms for the office and for home, and the skirts of dresses and lower halves of one-piece suits (see kit_pieces)."""

from kit_body import LEG, TORSO, THIGH
from kit_pieces import LAYERS, SIDES, TROUSER_EASE, Piece, lip, piece, square, steps
from kit_wardrobe_bottoms import ankle_free, breeches, hem_height, legwear, on_the_side, tube

HEM = .125                    # where long trousers end: on the shoe
KNIT_CUFF = .225              # below this a jogger's leg is gathered
GATHERED = .025               # how far off the ankle that is: clear of a boot
WAIST = (1.085, .026)         # a skirt's top, outside a tucked-in shirt


def front_of_leg(f, sgn):
    """Whether a face's middle is on the front of this leg, for an inlay."""
    return lambda middle: middle.x * sgn > 0 and middle.y < f.leg_at(middle.z)[0] - .01


def slant_pockets(f, start, seam):
    """The slanting pocket openings at both hips and the line of the fly."""
    for _side, sgn in SIDES:
        line = [(sgn * x, z) for x, z in ((.098, 1.035), (.104, 1.035), (.134, .945), (.128, .945))]
        f.s.inlay(start, line, seam, lambda middle: middle.y < 0)
    f.s.inlay(start, square(-.002, .002, .93, 1.04), seam, lambda middle: middle.y < 0)


@piece
def chinos(colour="tan_uniform", belt="leather_brown", buckle="gold", seam="khaki_dark"):
    """Trim cotton trousers with slanting pockets and a belt."""
    def draw(f, _head):
        start = len(f.s.faces)
        breeches(f, colour, belt, buckle, hem_height(f, HEM), (.011, None))
        slant_pockets(f, start, seam)

    return legwear(.19, draw)


@piece
def suit_trousers(colour="rubber_b", belt="black_b", buckle="gold", crease="black_b"):
    """Dress trousers with a pressed crease down each leg."""
    def draw(f, _head):
        start = len(f.s.faces)
        breeches(f, colour, belt, buckle, hem_height(f, HEM), (.014, None))
        for _side, sgn in SIDES:
            x = sgn * f.leg_x()
            f.s.inlay(start, square(x - .0025, x + .0025, .10, .88), crease, front_of_leg(f, sgn))

    return legwear(.19, draw)


@piece
def joggers(colour="fabric_grey", trim="enamel_cream"):
    """Soft trousers gathered at the ankle, with a drawstring and a stripe down the side."""
    def draw(f, _head):
        start = len(f.s.faces)
        gathered(f, colour, colour, .018)
        for _side, sgn in SIDES:
            cy = f.leg_at(.6)[0]
            f.s.inlay(start, square(cy - .011, cy + .011, KNIT_CUFF, .90), trim, lambda middle, leg=sgn * f.leg_x(): on_the_side(leg, middle), axes=(1, 2))
            low, high = sorted((sgn * .006, sgn * .014))
            f.s.inlay(start, square(low, high, .985, 1.055), trim, lambda middle: middle.y < 0)

    return legwear(.19, draw)


@piece
def walking_shorts(colour="fabric_blue", belt="leather_brown", buckle="gold", seam="screen"):
    """Tailored shorts to above the knee, with a belt."""
    def draw(f, _head):
        start = len(f.s.faces)
        breeches(f, colour, belt, buckle, .645, (.013, None))
        slant_pockets(f, start, seam)

    return legwear(.665, draw)


def gathered(f, colour, cuff, ease):
    """Trousers with an elastic waist, their legs gathered into knitted cuffs."""
    hem = hem_height(f, .145)
    top = [(1.085, TROUSER_EASE + .007), (1.045, TROUSER_EASE + .007), (.97, TROUSER_EASE)]
    zs = steps([.16, KNIT_CUFF, .27, .39, .49, .57, .70, THIGH], hem, THIGH + .02)[::-1]
    rows = [(z, GATHERED if z < KNIT_CUFF else ease) for z in zs]
    ring, ends = f.breeches(top, rows, lambda z: cuff if z < KNIT_CUFF + .005 else colour)
    finish(f, ring, ends, (colour, cuff), (hem, GATHERED))


def finish(f, ring, ends, paints, end):
    """Turn in the waist and both hems of a pair of trousers. paints: (waist, hems); end: (height, ease) of the hems."""
    hem, ease = end
    for (side, sgn), edge in zip(SIDES, ends):
        lip(f, edge, (sgn * f.leg_x(), f.leg_at(hem)[0], hem), ease + .009, (0, 0, .025), paints[1], ankle_free(f, side))
    _w, front, back = f.torso_at(1.085)
    lip(f, ring, (0, (front + back) / 2, 1.085), TROUSER_EASE + .022, (0, 0, -.02), paints[0], f.torso_weights)


@piece
def wide_trousers(colour="fabric_green", waistband="roof_green"):
    """High-waisted trousers that fall wide from the hip."""
    def draw(f, _head):
        hem = .11
        top = [(1.085, TROUSER_EASE + .007), (1.045, TROUSER_EASE + .007), (.97, TROUSER_EASE)]
        zs = steps([.16, .27, .39, .49, .57, .70, THIGH], hem, THIGH + .02)[::-1]
        rows = [(z, .016 + .030 * (THIGH + .02 - z) / (THIGH + .02 - hem)) for z in zs]
        ring, ends = f.breeches(top, rows, lambda z: waistband if z > 1.04 else colour)
        finish(f, ring, ends, (waistband, colour), (hem, .046))

    return legwear(.19, draw)


@piece
def pajama_bottoms(colour="fabric_blue", check="tile_green"):
    """Loose checked night trousers."""
    def draw(f, _head):
        start = len(f.s.faces)
        breeches(f, colour, colour, None, HEM, (.022, None))
        for z in (.39, .70):          # where the cloth has a ring anyway, which costs the fewest triangles
            f.s.inlay(start, square(-.5, .5, z, z + .014), check)
        for _side, sgn in SIDES:
            x = sgn * (f.leg_x() + .012)
            f.s.inlay(start, square(x - .004, x + .004, .14, 1.0), check, lambda middle, sgn=sgn: middle.x * sgn > 0)

    return legwear(.19, draw)


@piece
def coverall_legs(colour="tan_c", trim="wood_grey"):
    """The lower half of a boiler suit: roomy legs with knee patches, no belt."""
    def draw(f, _head):
        start = len(f.s.faces)
        breeches(f, colour, colour, None, HEM, (.021, None))
        f.s.inlay(start, square(-.004, .004, .93, 1.09), trim, lambda middle: middle.y < 0)
        for _side, sgn in SIDES:
            x = sgn * f.leg_x()
            f.s.inlay(start, square(x - .042, x + .042, .47, .62), trim, front_of_leg(f, sgn))

    return legwear(.19, draw)


@piece
def creature_legs(colour="white_b", cuff="tan_d"):
    """The lower half of a fleece creature suit: loose legs gathered at the ankle."""
    return legwear(.19, lambda f, _head: gathered(f, colour, cuff, .030))


def skirt(hem, draw):
    """A skirt reaching down to the height hem."""
    return Piece(draw, ((TORSO, 0.0, 1.085), (LEG, hem + .05, 1.2)), ("bottom",), LAYERS["bottom"])


def flared(f, hem, wide, deep):
    """(height, half width, front y, back y) of a skirt from the waist to the hem, which is `wide` further out at each side and `deep` in front and behind
    than the hips: smooth from the hip down."""
    waist, out = WAIST
    w, front, back = f.torso_at(waist)
    hip_w, hip_front, hip_back = f.torso_at(.94)
    top, hip = (w + out, front - out, back + out), (hip_w + .032, hip_front - .032, hip_back + .028)
    rows = [(waist, *top), (1.045, *(a + (b - a) * .30 for a, b in zip(top, hip))), (.94, *hip)]
    for z in (.85, .76, .66, .58, hem):
        if z > hem + .03 or z == hem:
            share = (.94 - z) / (.94 - hem)
            rows.append((z, hip[0] + wide * share, hip[1] - deep * share, hip[2] + deep * share))
    return rows


def banded(f, rows, waistband, colour):
    """A skirt's two walls with its waistband."""
    tube(f, rows, [waistband] + [colour] * (len(rows) - 2), colour)


@piece
def day_skirt(colour="flannel", waistband="rust_dark"):
    """A flared skirt to just above the knee, for a dress (dress_bodice) or by itself."""
    return skirt(.58, lambda f, _head: banded(f, flared(f, .58, .060, .050), waistband, colour))


@piece
def pencil_skirt(colour="black_b", waistband="office_dark"):
    """A narrow skirt to above the knee."""
    return skirt(.64, lambda f, _head: banded(f, flared(f, .64, .004, .010), waistband, colour))


@piece
def plaid_skirt(colour="roof_green", check="corn_cob", waistband="dark_brown"):
    """A short flared skirt in a check."""
    hem = .66

    def draw(f, _head):
        start = len(f.s.faces)
        rows = flared(f, hem, .060, .050)
        banded(f, rows, waistband, colour)
        outside = range(start, start + 2 * 12 * (len(rows) - 1))          # the outer wall; the inner one stays plain
        for z in (.69, .76):
            f.s.inlays.append((outside, list(square(-.5, .5, z, z + .012)), check, None, (0, 2), 0.0))
        for x in (-.105, .004, .113):
            f.s.inlays.append((outside, list(square(x - .005, x + .005, hem + .004, 1.045)), check, None, (0, 2), 0.0))

    return skirt(hem, draw)
