"""What people hold and read in a chair: an open newspaper, an open magazine, a tablet and a see-through tablet.

Run:  python art/scripts/reading_things.py
They lie face up with the reader at -Y, metres, origin in the middle of the footprint. In the papers the left half ("LeftHalf") and one leaf ("Page")
turn about the fold, so a game can hold them in a shallow V, turn a page or close them: the front page is behind the left half, as in a real one.
Parts tables and what each follows: docs/assets/briefs/reading-things.md.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import holiday_lib as hol
from cube_lib import Picture, Prop
from decor_shapes import block, flat, oval, rrect, turned

PIECES, piece = lib.registry()

PAPER, INK, GREY, PALE = "paper", "black", "fabric_grey", "metal_galv"
TEAL, MUSTARD, TERRACOTTA, CREAM, NAVY = "trailer_teal", "fabric_mustard", "terracotta", "enamel_cream", "navy"
CYAN, SHELL, VIOLET, WHITE, GREEN = "glow_cyan", "alien_dark", "glow_violet", "glow_white", "glow_green"
AMBER, RED, WOOD = "glow_amber", "glow_red", "wood_dark"
HELD, TURNED = 20, 156                                        # how far the left half lifts, and the leaf turns: short of meeting when both do
LIGHT, PICTURE, LAMP = "Light", "Picture", "lamp"
ABOVE, BELOW = (0, 0, 1), (0, 0, -1)
STEP = 0.0172                                                # from one printed line to the next
LEAF, AIR = 0.0006, 0.0004                                   # a loose leaf's thickness, and the gap under and over it


# ===== Print =========================================================================================================

def _lines(art, colour, x, top, wide, count, step=STEP, thick=0.0058):
    """A column of text as bars, its last line short; returns where the next thing can start."""
    for k in range(count):
        long = wide * (0.55 if k == count - 1 else 1.0)
        art.draw(colour, turned(x - (wide - long) / 2, top - thick / 2 - k * step, long, thick))
    return top - count * step


def _skyline(art, x, z, w, h, colours, towers=(0.45, 0.75, 0.55, 0.9, 0.6, 0.4)):
    """A printed picture: a sky, a sun and a row of towers. colours: sky, sun, then the towers' in turn."""
    sky, sun, *walls = colours
    art.draw(sky, turned(x, z, w, h))
    art.draw(sun, oval(x - w * 0.22, z + h * 0.20, h * 0.17, h * 0.17, 18))
    each = w / len(towers)
    for k, tall in enumerate(towers):
        high = h * tall * 0.8
        art.draw(walls[k % len(walls)], turned(x - w / 2 + each * (k + 0.5), z - h / 2 + high / 2, each * 0.86, high))


NEWS = (PALE, PAPER, GREY, "grey_suit")


def _news_left(art, w, h):
    top = h / 2
    art.word(INK, "NEW DESKS", 0, top - 0.030, 0.026)
    art.draw(INK, turned(0, top - 0.053, w - 0.028, 0.003))
    _skyline(art, -0.041, top - 0.118, 0.160, 0.105, NEWS)
    for k in range(3):
        x = -0.082 + 0.082 * k
        start = top - (0.066 if k == 2 else 0.186)
        _lines(art, GREY, x, start, 0.070, int((start + top - 0.014) / STEP))


def _news_right(art, w, h):
    top = h / 2
    art.word(INK, "COFFEE TIME", 0, top - 0.030, 0.022)
    art.draw(INK, turned(0, top - 0.053, w - 0.028, 0.003))
    for k in range(3):
        x = -0.082 + 0.082 * k
        _lines(art, GREY, x, top - 0.066, 0.070, 7 if k else 17)
    _skyline(art, 0.041, -0.075, 0.152, 0.120, NEWS, (0.6, 0.35, 0.8, 0.5, 0.7))
    _lines(art, GREY, 0.041, -0.146, 0.152, 2)


def _news_front(art, w, h):
    top = h / 2
    art.word(INK, "CITY NEWS", 0, top - 0.032, 0.032, 0.8)
    for z in (0.058, 0.064):
        art.draw(INK, turned(0, top - z, w - 0.028, 0.002))
    art.word(INK, "NEW PARK OPEN", 0, top - 0.087, 0.022)
    _skyline(art, 0, top - 0.172, w - 0.036, 0.120, NEWS)
    for k in range(3):
        _lines(art, GREY, -0.082 + 0.082 * k, top - 0.245, 0.070, 7)


def _news_back(art, w, h):
    top = h / 2
    _skyline(art, 0, top - 0.090, w - 0.036, 0.140, NEWS, (0.3, 0.5, 0.95, 0.6, 0.35))
    art.word(INK, "IN THE PARK", 0, top - 0.184, 0.020)
    for k in range(2):
        _lines(art, GREY, -0.061 + 0.122 * k, top - 0.208, 0.108, 9)


def _mug(art, x, z, r, colour):
    """A cup from the side, with its handle and two curls of steam."""
    art.disc(colour, x + r * 0.95, z - r * 0.05, r * 0.55)
    art.disc(CREAM, x + r * 0.95, z - r * 0.05, r * 0.30)
    art.draw(colour, rrect(x, z - r * 0.1, r * 1.9, r * 1.8, r * 0.3, 2))
    for s in (-1, 1):
        art.line(colour, [(x + s * r * 0.35, z + r * 1.1), (x + s * r * 0.35 + r * 0.15, z + r * 1.4), (x + s * r * 0.35, z + r * 1.7)], r * 0.14)


def _lounge(art, x, z, u):
    """An armchair on splayed legs, with a lamp beside it. u: the chair's width."""
    for s in (-1, 1):
        art.line(WOOD, [(x + s * u * 0.30, z - u * 0.25), (x + s * u * 0.40, z - u * 0.55)], u * 0.06)
    art.draw(TERRACOTTA, rrect(x, z + u * 0.20, u * 0.80, u * 0.80, u * 0.16, 3))
    art.draw("book_red", rrect(x, z - u * 0.10, u * 0.66, u * 0.22, u * 0.06, 2))
    for s in (-1, 1):
        art.draw(TERRACOTTA, rrect(x + s * u * 0.42, z - u * 0.05, u * 0.18, u * 0.48, u * 0.08, 2))
    lamp = x + u * 0.86
    art.draw(WOOD, turned(lamp, z + u * 0.10, u * 0.035, u * 1.30), turned(lamp, z - u * 0.55, u * 0.34, u * 0.05))
    art.draw(MUSTARD, [(lamp - u * 0.26, z + u * 0.66), (lamp + u * 0.26, z + u * 0.66), (lamp + u * 0.15, z + u * 1.02), (lamp - u * 0.15, z + u * 1.02)])


def _mag_left(art, w, h):
    _skyline(art, 0, 0.043, w - 0.020, h - 0.106, (TERRACOTTA, CREAM, TEAL, MUSTARD, NAVY), (0.5, 0.35, 0.95, 0.6, 0.8))
    _lines(art, GREY, 0, -0.078, w - 0.024, 3)


def _mag_right(art, w, h):
    top = h / 2
    art.word(NAVY, "SIT DOWN", 0, top - 0.028, 0.022)
    _lines(art, GREY, -0.050, top - 0.052, 0.080, 12)
    art.draw(TEAL, turned(0.048, top - 0.100, 0.088, 0.096))
    _lounge(art, 0.034, top - 0.113, 0.046)
    _lines(art, GREY, 0.048, top - 0.158, 0.088, 5)


def _mag_front(art, w, h):
    art.fill(TEAL)
    art.word(CREAM, "HOME", 0, h / 2 - 0.040, 0.042, 0.9)
    art.disc(MUSTARD, -0.045, 0.040, 0.026)
    art.draw("wood_light", turned(0, -h / 2 + 0.030, w, 0.060))
    _lounge(art, -0.018, -0.040, 0.096)


def _mag_back(art, w, h):
    art.fill(MUSTARD)
    art.disc(CREAM, 0, 0.022, w * 0.315, 24)
    _mug(art, -0.008, 0.008, 0.030, TERRACOTTA)
    art.word(CREAM, "FRESH", 0, -h / 2 + 0.052, 0.020)
    art.word(CREAM, "COFFEE", 0, -h / 2 + 0.024, 0.016)


# ===== The papers ====================================================================================================

def _spread(name, w, h, leaves, pages, cover):
    """An open paper: half the leaves to each side of the fold and one loose leaf on the right. leaves: (thickness, how much smaller than the whole)
    from the bottom up; pages: what is printed on the left, the right, the front and the back; cover: the colour of the lowest leaf."""
    p = Prop(name)
    half = w / 2
    top = sum(thick for thick, _ in leaves)
    left, right, front, back = pages
    fold = top + AIR + LEAF / 2                              # half shut against half with the loose leaf between them

    def half_of(s):
        z = 0.0
        for k, (thick, less) in enumerate(leaves):
            a, b = sorted((0.0, s * (half - less)))
            flat(p, cover if k == 0 else PAPER, [(a, -h / 2 + less), (b, -h / 2 + less), (b, h / 2 - less), (a, h / 2 - less)], z, z + thick)
            z += thick

    def printed(face, s, view, draw):
        draw(Picture(p, half, h, face, (s * half / 2, 0.0), view), half, h)

    half_of(1)
    printed(top, 1, ABOVE, right)
    printed(0.0, 1, BELOW, back)
    with p.part("LeftHalf", pivot=(0, 0, fold), kind="hinge", axis="y", limit=HELD):
        half_of(-1)
        printed(top, -1, ABOVE, left)
        printed(0.0, -1, BELOW, front)
    less = leaves[-1][1] + 0.001
    with p.part("Page", pivot=(0, 0, fold), kind="hinge", axis="y", limit=-TURNED):
        low = top + AIR
        flat(p, PAPER, [(0.0006, -h / 2 + less), (half - less, -h / 2 + less), (half - less, h / 2 - less), (0.0006, h / 2 - less)], low, low + LEAF)
        printed(low + LEAF, 1, ABOVE, right)
        printed(low, 1, BELOW, left)
    return p


@piece("NewspaperOpen")
def newspaper_open():
    """A tabloid lying open: two pages of headlines, pictures and columns, a front page and a back page under them."""
    return _spread("GD_Newspaper_Open_01", 0.560, 0.380, ((0.0016, 0.0), (0.0014, 0.0025)), (_news_left, _news_right, _news_front, _news_back), PAPER)


@piece("MagazineOpen")
def magazine_open():
    """A homes magazine lying open: a full picture against a page of text, a teal cover with an armchair, a coffee advert on the back."""
    return _spread("GD_Magazine_Open_01", 0.420, 0.275, ((0.0008, 0.0), (0.0030, 0.0020)), (_mag_left, _mag_right, _mag_front, _mag_back), CREAM)


# ===== The tablets ===================================================================================================

@piece("Tablet")
def tablet():
    """A tablet lying face up: a thin grey body, a black rim round a lit picture with a clock line, two rows of apps and a dock, buttons, a back lens."""
    p = Prop("GD_Tablet_01")
    w, h, deep = 0.270, 0.175, 0.0062
    block(p, "metal_dark", (0, 0), (w, h), 0.012, 0.0, deep, 0.0012, steps=3)
    glass = deep + 0.0008
    flat(p, INK, rrect(0, 0, w - 0.004, h - 0.004, 0.0105, 3), deep - 0.001, glass)
    art = Picture(p, w - 0.004, h - 0.004, glass, (0, 0), ABOVE)
    sw, sh = w - 0.020, h - 0.020
    art.draw("truck_blue", rrect(0, 0, sw, sh, 0.004, 2))
    art.draw("label_blue", [(-sw / 2 + 0.004, -sh / 2), (sw / 2 - 0.004, -sh / 2), (sw / 2, -sh / 2 + 0.004), (sw / 2, 0.020), (0.030, -0.030), (-sw / 2, 0.006)])
    art.draw(WHITE, turned(-0.086, 0.056, 0.050, 0.010), turned(-0.094, 0.044, 0.034, 0.004))
    for row, colours in enumerate(((GREEN, AMBER, RED, WHITE, CYAN), (AMBER, CYAN, WHITE, GREEN, VIOLET))):
        for k, colour in enumerate(colours):
            art.draw(colour, rrect(-0.088 + 0.044 * k, 0.019 - 0.034 * row, 0.022, 0.022, 0.005, 2))
    art.draw(PALE, rrect(0, -0.060, 0.130, 0.022, 0.006, 2))
    for k, colour in enumerate((CYAN, GREEN, WHITE, RED)):
        art.draw(colour, rrect(-0.045 + 0.030 * k, -0.060, 0.015, 0.015, 0.0035, 2))
    art.disc(GREY, 0, sh / 2 + 0.004, 0.0018, 8)
    for x, wide in ((-0.105, 0.014), (-0.075, 0.030)):                                  # power and volume, on the long edge
        p.box(PALE, (x, h / 2 + 0.0001, deep * 0.5), (wide, 0.0016, 0.0024))
    back = Picture(p, w - 0.0024, h - 0.0024, 0.0, (0, 0), BELOW)
    back.disc(INK, -w / 2 + 0.020, h / 2 - 0.020, 0.0075, 14)
    back.disc(PALE, -w / 2 + 0.020, h / 2 - 0.020, 0.0030, 10)
    return p


@piece("TabletHolo")
def tablet_holo():
    """A see-through tablet: a clear pane between two dark grips, lit along its edges, with a drawing of light in the pane that can be switched off."""
    p = Prop("GD_Tablet_Holo_01")
    w, h, grip, deep = 0.340, 0.200, 0.024, 0.016
    pane = w - grip * 1.2
    low, high = deep / 2 - 0.0015, deep / 2 + 0.0015
    flat(p, "clear_cyan", turned(0, 0, pane, h), low, high)
    for s in (-1, 1):
        x = s * (w - grip) / 2
        block(p, SHELL, (x, 0), (grip, h * 0.64), 0.007, 0.0, deep, 0.003, steps=2)
        back = Picture(p, grip - 0.007, h * 0.60, 0.0, (x, 0), BELOW)                  # rubber bands across the back of the grip
        back.draw("rubber", *(turned(0, -0.030 + 0.030 * k, 0.014, 0.010) for k in range(3)))
        block(p, "metal_dark", (x, h * 0.20), (grip * 0.5, 0.016), 0.003, deep - 0.001, deep + 0.0012, 0.0005, steps=2)
    with p.part(LIGHT, pivot=(0, 0, 0), kind=LAMP, limit=0):
        for s in (-1, 1):
            p.box(CYAN, (s * (w / 2 - grip - 0.0008), 0, deep / 2), (0.0036, h * 0.58, deep * 0.62))
            p.box(CYAN, (0, s * h / 2, deep / 2), (pane, 0.0036, 0.0046))
    with p.part(PICTURE, pivot=(0, 0, 0), kind=LAMP, limit=0):
        def lit(colour, outline):
            flat(p, colour, outline, high - 0.0006, high + 0.0006)
        ring = [oval(-0.082, 0.012, r, r, 20) for r in (0.046, 0.038)]
        lib.frame(p, CYAN, ring[0], ring[1], high - 0.0006, high + 0.0006)
        lit(VIOLET, oval(-0.082, 0.012, 0.022, 0.022, 14))
        for k, tall in enumerate((0.022, 0.038, 0.030, 0.056, 0.046, 0.070)):
            lit(VIOLET if k == 5 else CYAN, turned(0.010 + 0.020 * k, -0.034 + tall / 2, 0.012, tall))
        for k, wide in enumerate((0.110, 0.084, 0.098)):
            lit(WHITE if k == 0 else CYAN, turned(0.004 + wide / 2, 0.072 - 0.012 * k, wide, 0.0045))
        lit(CYAN, turned(0, -0.060, 0.250, 0.003))
        for k in range(5):
            lit(VIOLET if k == 1 else CYAN, turned(-0.100 + 0.050 * k, -0.077, 0.026, 0.012))
    for part in (LIGHT, PICTURE):
        p.emit("light", part, pos=(0, h / 2 if part == LIGHT else 0.0, deep / 2), colour="cool", range=0.8, intensity=0.05, flicker=False, when="on", shape="point",
               part=part, shine=hol.SHINE)
    p.trait("power", "blackout")
    return p


if __name__ == "__main__":
    lib.run(PIECES, hol.FOLDER)
