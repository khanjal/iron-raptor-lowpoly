"""What goes on over a top at the office (see kit_pieces)."""

from kit_body import ARM
from kit_pieces import LAYERS, SIDES, Piece, piece, square
from kit_wardrobe_outerwear import coat, gap, open_coat
from kit_wardrobe_shirts import hood_back

SLEEVE = .70


def on_front(f):
    """Whether a face's middle is on the front of the body, for an inlay."""
    return lambda middle: middle.y < f.lean(middle.z)


def over(look, colour, details, end=0.0):
    """An open jacket with details drawn on it: details(figure, its first face)."""
    def draw(f, _head):
        start = len(f.s.faces)
        coat(f, colour, look, seat=True)
        details(f, start)

    return Piece(draw, ((ARM, 0.0, end - .05),) if end else (), ("outer",), LAYERS["outer"])


def lapels(f, start, colour):
    """A notched lapel down each side of the opening."""
    for _side, sgn in SIDES:
        roll, peak, notch, neck, fold = (gap(1.20), 1.20), (gap(1.41) + .050, 1.41), (gap(1.43) + .026, 1.435), (gap(1.52) + .018, 1.52), (gap(1.43) - .006, 1.43)
        for shape in ((roll, peak, fold), (peak, notch, fold), (notch, neck, fold)):
            f.s.inlay(start, [(sgn * x, z) for x, z in shape], colour, on_front(f))


@piece
def blazer(colour="navy", lapel="screen", button="alien_gold"):
    """A tailored jacket: notched lapels, two buttons, a breast pocket, two flapped pockets and buttons at the cuff."""
    def details(f, start):
        lapels(f, start, lapel)
        front = on_front(f)
        for z in (1.17, 1.07):
            f.s.inlay(start, square(.052, .066, z - .007, z + .007), button, front)
        f.s.inlay(start, square(.105, .150, 1.335, 1.347), lapel, front)
        for _side, sgn in SIDES:
            low, high = sorted((sgn * .078, sgn * .145))
            f.s.inlay(start, square(low, high, 1.015, 1.042), lapel, front)

    return over((.93, SLEEVE, None, None), colour, details, SLEEVE)


@piece
def fleece_vest(colour="metal_dark", trim="alien_dark", zip_colour="office_grey"):
    """The zipped fleece vest of every finance floor, worn open, with a zipped chest pocket."""
    def details(f, start):
        front = on_front(f)
        f.s.inlay(start, square(.085, .150, 1.26, 1.365), trim, front)
        f.s.inlay(start, square(.088, .147, 1.345, 1.351), zip_colour, front)

    return over((.97, 0.0, trim, zip_colour), colour, details)


@piece
def puffer_vest(colour="truck_blue", seam="book_blue", edge="tractor_green"):
    """A quilted vest, stitched across in bands."""
    def details(f, start):
        for z in (1.09, 1.17, 1.25, 1.33, 1.41):
            f.s.inlay(start, square(-.5, .5, z, z + .007), seam)

    return over((.97, 0.0, None, edge), colour, details)


@piece
def zip_hoodie(colour="fur_grey", trim="stucco"):
    """A hooded sweatshirt worn unzipped, with cords and two front pockets."""
    def details(f, start):
        front = on_front(f)
        for _side, sgn in SIDES:
            low, high = sorted((sgn * (gap(1.42) + .004), sgn * (gap(1.42) + .013)))
            f.s.inlay(start, square(low, high, 1.34, 1.46), trim, front)
            pocket = [(sgn * x, z) for x, z in ((.060, 1.03), (.140, 1.03), (.140, 1.08), (.095, 1.14), (.060, 1.14))]
            f.s.inlay(start, pocket, trim, front)
        hood_back(f, colour)

    return over((.96, SLEEVE, None, None), colour, details, SLEEVE)


@piece
def denim_jacket(colour="truck_blue", stitch="siding_blue"):
    """A short denim jacket with two flapped chest pockets and pale stitching."""
    def details(f, start):
        front = on_front(f)
        for _side, sgn in SIDES:
            low, high = sorted((sgn * .088, sgn * .148))
            f.s.inlay(start, square(low, high, 1.335, 1.362), stitch, front)
            f.s.inlay(start, square(low + .004, high - .004, 1.339, 1.358), colour, front)
            for x in (.100, .136):
                seam = [(sgn * (x - .0015), 1.08), (sgn * (x + .0015), 1.08), (sgn * (x + .0015), 1.33), (sgn * (x - .0015), 1.33)]
                f.s.inlay(start, seam, stitch, front)

    return over((1.0, SLEEVE, stitch, None), colour, details, SLEEVE)


@piece
def long_cardigan(colour="dough", trim="crust"):
    """A soft long cardigan with a ribbed edge and two patch pockets."""
    def details(f, start):
        front = on_front(f)
        for _side, sgn in SIDES:
            low, high = sorted((sgn * .070, sgn * .145))
            f.s.inlay(start, square(low, high, .965, 1.075), trim, front)
            f.s.inlay(start, square(low + .005, high - .005, .970, 1.062), colour, front)

    return over((.93, SLEEVE, None, trim), colour, details, SLEEVE)


@piece
def windbreaker(colour="plant_green", trim="paint_yellow"):
    """A light jacket with a bright yoke and cuffs."""
    return open_coat(colour, (.98, SLEEVE, trim, trim))
