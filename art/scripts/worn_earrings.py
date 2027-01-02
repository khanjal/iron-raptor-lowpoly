"""Twelve pairs of earrings: hoops, pearl studs, gem drops, stars, feathers, round clip-ons, tassels, light bars, cherries, a sun and a moon, dice and daisies
(docs/assets/briefs/worn.md, "Earrings").

Run:  python art/scripts/worn_earrings.py
The origin is the wear point `lobes`, midway between the earlobes: the outer face of a lobe is at x = worn_forms.LOBE_X, its lowest point .009 down for a head of the usual size.
"""

import sys
from math import cos, pi, radians, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import fresh_lib as lib
import holiday_lib as hol
import worn_forms as forms
import worn_lib as worn
from fresh_lib import Prop
from mathutils import Vector

PIECES, piece = lib.registry()
GOLD, PALE_GOLD, STEEL, WHITE, PEARL, DARK, RED, YELLOW = "gold", "golden", "metal_galv", "paint_white", "porcelain", "metal_dark", "berry_red", "paint_yellow"
BLUE, SKY, TEAL, GREEN, LIGHT, VIOLET, NAVY = "label_blue", "tile_blue", "trailer_teal", "plant_green", "glow_cyan", "glow_violet", "navy"
SIDES = (1, -1)
UP = Vector((0, 0, 1))
HANG = -.0165                                # where a pendant's loop is, below the lobe


class Ear:
    """Places at one ear. turn: how far what hangs there looks ahead of straight out to the side, in degrees."""

    def __init__(self, side, turn=35, down=0.0):
        a = radians(turn)
        self.side = side
        self.out = Vector((side * cos(a), -sin(a), 0))
        self.across = UP.cross(self.out)
        self.at = Vector((side * (forms.LOBE_X + .0032), 0, down))

    def __call__(self, u, v, w=0.0):
        """u to the right as seen from outside, v up, w outwards."""
        return self.at + self.across * u + UP * v + self.out * w

    def slab(self, p, colour, outline, near, far, bevel=0.0):
        """A flat piece that looks outwards, between two depths."""
        pts = lib.counter_clockwise(outline)
        levels = [(near, lib.inset(pts, bevel)), (near + bevel, pts), (far - bevel, pts), (far, lib.inset(pts, bevel))] if bevel else [(near, pts), (far, pts)]
        lib.skin(p, colour, [[self(u, v, w) for u, v in ring] for w, ring in levels])

    def mark(self, p, colour, outline, w):
        """Paint on a face that looks outwards at depth w."""
        worn.mark(p, colour, outline, lambda u, v: self(u, v, w))

    def turned(self, p, colour, profile, n=8):
        """A round piece hanging upright: (height, radius) pairs."""
        lib.skin(p, colour, [[self(r * cos(2 * pi * k / n), v, r * sin(2 * pi * k / n)) for k in range(n)] for v, r in profile])


def stud(p, colour, side, radius=.0050):
    """The button on the lobe that the rest hangs from, its post in the ear."""
    x = forms.LOBE_X
    lib.lathe(p, colour, [(side * v, r) for v, r in ((x - .010, .0016), (x - .0005, .0016), (x - .0004, radius), (x + .0030, radius), (x + .0052, radius * .5))], axis="x", n=7)


def loop(p, colour, ear, top=-.0005, low=HANG, wire=.0013):
    """A long link from the stud down past the lobe."""
    middle, half = (top + low) / 2, (top - low) / 2 + .002
    lib.sweep(p, colour, [ear(.0032 * sin(2 * pi * k / 8), middle + half * cos(2 * pi * k / 8)) for k in range(8)], wire, n=3, closed=True)


@piece("HoopEarrings")
def hoop_earrings():
    """A pair of plain round hoops."""
    p = Prop("GW_HoopEarrings_01")
    for side in SIDES:
        ear = Ear(side, turn=-10)
        lib.sweep(p, GOLD, [ear(.0275 * sin(2 * pi * k / 20), -.0265 + .0275 * cos(2 * pi * k / 20)) for k in range(20)], .0027, n=6, closed=True)
        stud(p, PALE_GOLD, side, .0040)
    return p


@piece("PearlEarrings")
def pearl_earrings():
    """A pearl on each ear in a gold cup."""
    p = Prop("GW_PearlEarrings_01")
    x = forms.LOBE_X
    for side in SIDES:
        lib.lathe(p, GOLD, [(side * v, r) for v, r in ((x - .010, .0018), (x - .0008, .0018), (x - .0006, .0060), (x + .0030, .0088), (x + .0044, .0088))], axis="x", n=9)
        lib.lathe(p, PEARL, [(side * (x + .0095 + .0098 * sin(t)), max(.0098 * cos(t), .0024)) for t in (-1.2, -.7, -.25, .25, .7, 1.25)], axis="x", n=10)
    return p


@piece("DropEarrings")
def drop_earrings():
    """A cut drop under a small clear stone, in a silver setting."""
    p = Prop("GW_DropEarrings_01")
    for side in SIDES:
        stud(p, STEEL, side, .0062)
        ear = Ear(side)
        lib.lathe(p, WHITE, [(side * (forms.LOBE_X + v), r) for v, r in ((.0022, .0046), (.0062, .0040), (.0078, .0020))], axis="x", n=6)
        loop(p, STEEL, ear, top=-.0045, low=-.0185)
        ear.turned(p, STEEL, ((-.0240, .0046), (-.0185, .0030), (-.0165, .0014)), n=6)
        for k, (v, r, below, s) in enumerate(((-.0225, .0040, -.0340, .0088), (-.0340, .0088, -.0425, .0102), (-.0425, .0102, -.0520, .0022))):
            for i in range(6):
                a, b = 2 * pi * i / 6, 2 * pi * (i + 1) / 6
                hol.facet(p, SKY if (i + k) % 2 else BLUE, [ear(q * cos(t), h, q * sin(t)) for q, h, t in ((r, v, a), (r, v, b), (s, below, b), (s, below, a))])
        for v, r, flip in ((-.0225, .0040, False), (-.0520, .0022, True)):
            ring = [ear(r * cos(2 * pi * i / 6), v, r * sin(2 * pi * i / 6)) for i in range(6)]
            hol.facet(p, BLUE, ring[::-1] if not flip else ring)
    return p


def chain(p, colour, ear, start, end):
    """Three links on a line down."""
    long = (start - end) / 3
    for k in range(3):
        top = start - k * long
        across = .0026 if k % 2 else .0008
        deep = .0008 if k % 2 else .0026
        lib.sweep(p, colour, [ear(across * sin(2 * pi * i / 6), top - long / 2 + (long / 2 + .0012) * cos(2 * pi * i / 6), deep * sin(2 * pi * i / 6)) for i in range(6)], .0010, n=3, closed=True)


@piece("StarEarrings")
def star_earrings():
    """A large star on a short chain under a small one."""
    p = Prop("GW_StarEarrings_01")
    for side in SIDES:
        ear = Ear(side)
        stud(p, STEEL, side, .0030)
        ear.slab(p, STEEL, worn.star(5, .0090, .0042), .0018, .0046, bevel=.0008)
        chain(p, STEEL, ear, -.0040, -.0265)
        ear.slab(p, YELLOW, worn.star(5, .0165, .0075, at=(0, -.0420)), -.0020, .0022, bevel=.0010)
    return p


@piece("FeatherEarrings")
def feather_earrings():
    """Two feathers, a long and a short one, tied under a bead."""
    p = Prop("GW_FeatherEarrings_01")
    for side in SIDES:
        ear = Ear(side)
        stud(p, STEEL, side)
        loop(p, STEEL, ear)
        hol.ball(p, RED, ear(0, -.0215), .0058, n=7)
        ear.turned(p, STEEL, ((-.0330, .0036), (-.0262, .0030)), n=6)
        for colour, tip, long, lean, deep in ((TEAL, NAVY, .062, side * -.10, .0014), (WHITE, TEAL, .044, side * .30, -.0016)):
            half = [(.0006, 0), (.0052, .12), (.0078, .34), (.0080, .58), (.0066, .78), (.0006, 1)]
            outline = [(w, -long * t) for w, t in half] + [(-w * .8, -long * t) for w, t in half[::-1]]
            place = [(u * cos(lean) - v * sin(lean), -.0310 + u * sin(lean) + v * cos(lean)) for u, v in outline]
            ear.slab(p, colour, place, deep - .0006, deep + .0006)
            ends = [place[k] for k in (4, 5, 6, 7)]
            ear.slab(p, tip, ends, deep - .0010, deep + .0010)
            a, b = (ear(-v * sin(lean), -.0310 + v * cos(lean), deep) for v in (.002, -long * .93))
            lib.sweep(p, STEEL, [a, b], [.0014, .0007], n=4)
    return p


@piece("ClipEarrings")
def clip_earrings():
    """Round enamel clip-ons of the 1950s: a domed middle in a fluted gold rim."""
    p = Prop("GW_ClipEarrings_01")
    x = forms.LOBE_X
    for side in SIDES:
        ring = lib.oval(20, .0165, .0165, flute=.90)
        lib.skin(p, GOLD, [[(side * (x + v), a * s, b * s - .001) for a, b in ring] for v, s in ((.0004, .86), (.0024, 1), (.0052, .94), (.0066, .78))])
        lib.lathe(p, RED, [(side * (x + v), r) for v, r in ((.0050, .0120), (.0078, .0112), (.0102, .0078), (.0112, .0030))], centre=(0, -.001), axis="x", n=12)
        for k in range(6):
            a = 2 * pi * k / 6
            worn.pearl(p, GOLD, (side * (x + .0098), .0088 * cos(a), -.001 + .0088 * sin(a)), .0017)
        lib.sweep(p, GOLD, [(side * (x + .0015), .001, -.0140), (side * (x - .006), .003, -.0165), (side * (x - .016), .004, -.0120), (side * (x - .018), .002, -.0020)], .0020, n=4)       # the clip, round the lobe
        lib.lathe(p, GOLD, [(side * (x - .0200), .0062), (side * (x - .0172), .0062)], centre=(.002, -.001), axis="x", n=8)
    return p


@piece("TasselEarrings")
def tassel_earrings():
    """Silk tassels under a gold cap."""
    p = Prop("GW_TasselEarrings_01")
    for side in SIDES:
        ear = Ear(side)
        stud(p, GOLD, side, .0058)
        loop(p, GOLD, ear)
        ear.turned(p, GOLD, ((-.0275, .0062), (-.0225, .0060), (-.0185, .0040), (-.0165, .0014)), n=8)
        n = 12
        rings = [[ear(r * (1 if k % 2 else .78) * cos(2 * pi * k / n), v, r * (1 if k % 2 else .78) * sin(2 * pi * k / n)) for k in range(n)] for v, r in ((-.0640, .0098), (-.0500, .0090), (-.0330, .0066), (-.0265, .0052))]
        lib.skin(p, "fabric_pink", rings)
        ear.turned(p, GOLD, ((-.0345, .0070), (-.0318, .0070)), n=8)
    return p


@piece("LightEarrings")
def light_earrings():
    """Bars of light in a dark frame, hung from a lit stud: for a neon night."""
    p = Prop("GW_LightEarrings_01")
    for side in SIDES:
        ear = Ear(side)
        stud(p, DARK, side, .0064)
        lib.lathe(p, VIOLET, [(side * (forms.LOBE_X + v), r) for v, r in ((.0034, .0040), (.0062, .0036))], axis="x", n=8)
        loop(p, DARK, ear, top=-.0040)
        outer = [(-.0085, -.0170), (.0085, -.0170), (.0085, -.0560), (0, -.0655), (-.0085, -.0560)]
        inner = [(-.0052, -.0203), (.0052, -.0203), (.0052, -.0546), (0, -.0605), (-.0052, -.0546)]
        near, far = -.0022, .0022
        pts, hole = (lib.counter_clockwise(q) for q in (outer, inner))
        lib.skin(p, DARK, [[ear(u, v, w) for u, v in ring] for w, ring in ((near, pts), (far, pts), (far, hole), (near, hole))], wrap=True)
        ear.slab(p, LIGHT, inner, -.0012, .0012)
        for v in (-.0310, -.0430):
            ear.slab(p, DARK, [(-.0054, v - .0012), (.0054, v - .0012), (.0054, v + .0012), (-.0054, v + .0012)], -.0020, .0020)
    return p


@piece("CherryEarrings")
def cherry_earrings():
    """A pair of cherries on their stalks, with a leaf."""
    p = Prop("GW_CherryEarrings_01")
    for side in SIDES:
        ear = Ear(side)
        stud(p, GREEN, side, .0042)
        for u, v, lean in ((-.0095, -.0440, -.002), (.0092, -.0375, .003)):
            lib.sweep(p, GREEN, [ear(0, -.0010, .0006), ear(u * .35, v * .40), ear(u, v + .0090, lean)], .0013, n=4)
            at = ear(u, v, lean)
            lib.lathe(p, RED, [(at.z + h * .0096, r * .0102) for h, r in ((-1, .30), (-.62, .80), (0, 1), (.62, .84), (.92, .40), (.78, .12))], centre=(at.x, at.y), n=9)
        leaf = [(0, -.0030), (side * .0090, -.0010), (side * .0175, -.0055), (side * .0240, -.0140), (side * .0130, -.0130), (side * .0050, -.0090)]
        ear.slab(p, GREEN, leaf, .0006, .0020)
    return p


@piece("SunMoonEarrings")
def sun_moon_earrings():
    """The sun on one ear and the moon on the other."""
    p = Prop("GW_SunMoonEarrings_01")
    for side in SIDES:
        ear = Ear(side)
        stud(p, GOLD, side, .0046)
        chain(p, GOLD, ear, -.0020, -.0200)
        mid = -.0365
        if side == 1:
            rays = worn.star(10, .0175, .0110, at=(0, mid))
            ear.slab(p, YELLOW, rays, -.0014, .0014)
            ear.slab(p, YELLOW, lib.circle(12, .0098, 0, mid), -.0030, .0030, bevel=.0012)
        else:
            arc = [(.0165 * cos(t), mid + .0165 * sin(t)) for t in (radians(a) for a in range(50, 311, 20))]
            bite = [(.0075 + .0130 * cos(t), mid + .0130 * sin(t)) for t in (radians(a) for a in range(268, 91, -22))]
            ear.slab(p, STEEL, arc + bite, -.0022, .0022)
            ear.slab(p, YELLOW, worn.star(5, .0058, .0026, at=(.0072, mid)), -.0012, .0012)
            lib.rod(p, GOLD, ear(.0072, mid + .0140), ear(.0072, mid + .0045), .0007, n=3)
    return p


@piece("DiceEarrings")
def dice_earrings():
    """A die on each ear, its chain in the middle of the one."""
    p = Prop("GW_DiceEarrings_01")
    half = .0098
    for side in SIDES:
        ear = Ear(side, turn=38)
        stud(p, STEEL, side, .0042)
        chain(p, STEEL, ear, -.0015, -.0235)
        mid = -.0330
        ear.slab(p, RED, lib.chamfered(0, mid, half, half, .0016), -half, half, bevel=.0014)
        pips = {"front": ((-.5, -.5), (0, 0), (.5, .5)), "side": ((-.5, -.5), (.5, .5), (-.5, .5), (.5, -.5), (0, 0)), "back": ((-.5, -.5), (.5, .5), (-.5, .5), (.5, -.5))}
        faces = {"front": lambda u, v, ear=ear: ear(u, mid + v, half), "back": lambda u, v, ear=ear: ear(-u, mid + v, -half), "side": lambda u, v, ear=ear: ear(half, mid + v, -u)}
        for name, spots in pips.items():
            for u, v in spots:
                worn.mark(p, WHITE, lib.circle(6, .0018, u * .0098, v * .0098), faces[name])
        for u, v in [(a, b) for a in (-.5, .5) for b in (-.5, 0, .5)]:
            worn.mark(p, WHITE, lib.circle(6, .0018, u * .0098, v * .0098), lambda a, b, ear=ear: ear(a, mid - half, b))
        worn.mark(p, WHITE, lib.circle(8, .0034), lambda a, b, ear=ear: ear(a, mid + half, -b))
        for u, v in pips["back"][:2]:
            worn.mark(p, WHITE, lib.circle(6, .0018, u * .0098, v * .0098), lambda a, b, ear=ear: ear(-half, mid + b, a))
    return p


@piece("DaisyEarrings")
def daisy_earrings():
    """An enamel daisy on each ear."""
    p = Prop("GW_DaisyEarrings_01")
    for side in SIDES:
        ear = Ear(side, turn=12, down=-.001)
        stud(p, GOLD, side, .0040)
        n = 10
        for k in range(n):
            a = 2 * pi * k / n
            petal = [(.0035, -.0022), (.0120, -.0046), (.0172, -.0030), (.0184, 0), (.0172, .0030), (.0120, .0046), (.0035, .0022)]
            deep = .0008 if k % 2 else 0
            ear.slab(p, WHITE, [(u * cos(a) - v * sin(a), u * sin(a) + v * cos(a)) for u, v in petal], .0002 + deep, .0022 + deep)
        ear.slab(p, YELLOW, lib.circle(9, .0062), .0010, .0062, bevel=.0016)
    return p


if __name__ == "__main__":
    common.palette_image()
    lib.run(PIECES, worn.FOLDER)
