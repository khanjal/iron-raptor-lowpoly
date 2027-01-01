"""Pictures for a workspace wall: eight posters, three framed abstract prints and a framed certificate.

Run:  python art/scripts/cube_posters.py
Front is -Y; the origin is the middle of the back, on the wall. A poster is an 18 x 24 inch sheet held by a pin in each corner. Every picture is
colour in the sheet's own face. Briefs: docs/assets/briefs/workspace-decor.md.
"""

from math import cos, pi, radians, sin
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import cube_lib as cube
from cube_lib import Prop
import fresh_lib as lib
from decor_shapes import oval, star, turned

PIECES, piece = lib.registry()

W, H = 0.457, 0.610                 # 18 x 24 inches
PAPER, CREAM, BLACK, NAVY, WHITE = "paper", "cream", "black", "navy", "paint_white"
ORANGE, YELLOW, RED, TEAL, PINK, GREEN = "food_orange", "paint_yellow", "cloth_red", "trailer_teal", "fabric_pink", "book_green"


def _poster(number, pins=RED, w=W, h=H, margin=0.018):
    """The sheet with its pins, and the picture inside its margin."""
    p = Prop(f"GD_Poster_{number:02d}")
    face = cube.sheet(p, PAPER, w, h, 0.002)
    for x in (-w / 2 + 0.011, w / 2 - 0.011):
        for z in (-h / 2 + 0.011, h / 2 - 0.011):
            lib.lathe(p, pins, [(face - 0.006, 0.005), (face + 0.001, 0.007)], centre=(x, z), axis="y", n=6)
    return p, cube.Picture(p, w - 2 * margin, h - 2 * margin, face)


def _arc(cx, cz, r, a0, a1, n):
    return [(cx + r * cos(radians(a0 + (a1 - a0) * k / n)), cz + r * sin(radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


@piece("PosterLake")
def poster_lake():
    """A mountain lake at sunrise, in the manner of a travel poster."""
    p, art = _poster(2, GREEN)
    art.fill("siding_blue")
    art.draw("siding_yellow", turned(0, 0.01, 0.5, 0.16))
    art.disc(ORANGE, 0.06, 0.075, 0.058, 16)
    art.draw("fabric_blue", [(-0.22, -0.03), (-0.22, 0.09), (-0.16, 0.14), (-0.10, 0.215), (-0.055, 0.15), (-0.01, 0.10), (0.05, 0.04), (0.10, -0.03)])
    art.draw(WHITE, [(-0.155, 0.146), (-0.10, 0.215), (-0.055, 0.15), (-0.08, 0.135), (-0.10, 0.155), (-0.125, 0.13)])
    art.draw(NAVY, [(0.0, -0.03), (0.06, 0.03), (0.13, 0.115), (0.17, 0.085), (0.22, 0.12), (0.22, -0.03)])
    art.draw(TEAL, turned(0, -0.14, 0.5, 0.23))
    art.draw(ORANGE, turned(0.06, -0.055, 0.10, 0.008), turned(0.055, -0.08, 0.07, 0.008), turned(0.065, -0.105, 0.045, 0.008))
    art.draw("pine", [(-0.22, -0.31), (0.22, -0.31), (0.22, -0.20), (0.08, -0.235), (-0.06, -0.19), (-0.22, -0.15)])
    for x, low, high in ((-0.165, -0.19, 0.075), (-0.10, -0.20, -0.005), (0.165, -0.235, 0.02)):
        part = (high - low) / 3
        art.draw("pine", *([(x - 0.046 + 0.01 * k, low + part * k), (x + 0.046 - 0.01 * k, low + part * k), (x, low + part * (k + 1.25) if k < 2 else high)]
                           for k in range(3)))
    return p


@piece("PosterPlanet")
def poster_planet():
    """A ringed planet over a small moon, and a rocket on its way."""
    p, art = _poster(3, YELLOW)
    art.fill(NAVY)
    tilt = radians(-18)

    def ring(rx, rz, a0, a1, n):
        out = []
        for k in range(n + 1):
            a = radians(a0 + (a1 - a0) * k / n)
            x, z = rx * cos(a), rz * sin(a)
            out.append((0.01 + x * cos(tilt) - z * sin(tilt), 0.06 + x * sin(tilt) + z * cos(tilt)))
        return out

    def band(a0, a1, n):
        return ring(0.195, 0.05, a0, a1, n) + ring(0.14, 0.03, a1, a0, n)

    art.draw("siding_yellow", band(0, 180, 9))
    art.disc("terracotta", 0.01, 0.06, 0.105, 20)
    art.draw(ORANGE, [q for q in _arc(0.01, 0.06, 0.105, 20, 160, 8)])
    art.draw(CREAM, turned(0.01, 0.07, 0.18, 0.014, -18))
    art.draw("siding_yellow", band(180, 360, 9))
    art.disc("hair_grey", -0.12, -0.19, 0.045, 12)
    art.disc("fur_grey", -0.13, -0.18, 0.012, 7)
    art.disc("fur_grey", -0.105, -0.205, 0.008, 6)
    x, z, turn = 0.115, -0.165, radians(-28)

    def ship(points):
        return [(x + u * cos(turn) - v * sin(turn), z + u * sin(turn) + v * cos(turn)) for u, v in points]

    art.draw(ORANGE, ship([(-0.012, -0.05), (0.012, -0.05), (0.0, -0.095)]))
    art.draw(RED, ship([(-0.036, -0.056), (0, -0.01), (0.036, -0.056), (0.0, -0.038)]))
    art.draw(WHITE, ship([(-0.018, -0.045), (0.018, -0.045), (0.022, 0.0), (0.014, 0.04), (0.0, 0.065), (-0.014, 0.04), (-0.022, 0.0)]))
    art.draw("truck_blue", ship(oval(0, 0.012, 0.009, 0.009, 8)))
    for u, v, r in ((-0.15, 0.23, 0.017), (0.15, 0.245, 0.011), (0.17, -0.03, 0.012), (-0.17, -0.05, 0.009), (0.0, -0.13, 0.009), (0.02, -0.255, 0.013), (-0.03, 0.25, 0.008)):
        art.draw(WHITE, star(u, v, r, r * 0.35, 4))
    return p


@piece("PosterCat")
def poster_cat():
    """A ginger cat hanging on to a branch by its front paws."""
    p, art = _poster(4, TEAL)
    art.fill("tile_blue")
    art.disc("siding_yellow", 0.0, -0.02, 0.175, 22)
    coat, pale, dark = "orange_cat", CREAM, "terracotta"
    art.draw(coat, [(0.03, -0.15), (0.075, -0.19), (0.115, -0.185), (0.135, -0.14), (0.155, -0.145), (0.145, -0.205), (0.095, -0.225), (0.045, -0.20), (0.01, -0.165)])
    for s in (-1, 1):                                                                       # arms up, hind legs dangling
        art.draw(coat, [(s * 0.03, 0.03), (s * 0.07, 0.03), (s * 0.085, 0.17), (s * 0.05, 0.17)])
        art.draw(coat, [(s * 0.012, -0.14), (s * 0.066, -0.12), (s * 0.062, -0.225), (s * 0.024, -0.225)])
        art.draw(pale, oval(s * 0.043, -0.225, 0.024, 0.015, 10))
    art.draw(coat, [(-0.055, 0.05), (0.055, 0.05), (0.064, -0.08), (0.066, -0.14), (0.03, -0.17), (-0.03, -0.17), (-0.066, -0.14), (-0.064, -0.08)])
    art.draw(pale, oval(0, -0.085, 0.036, 0.068, 12))
    art.draw("bark", [(-0.22, 0.135), (0.22, 0.155), (0.22, 0.185), (-0.22, 0.172)], [(0.11, 0.16), (0.19, 0.255), (0.205, 0.245), (0.145, 0.16)])
    art.draw("plant_green", oval(0.185, 0.245, 0.03, 0.014, 8), oval(0.155, 0.235, 0.014, 0.026, 8), oval(-0.17, 0.19, 0.016, 0.03, 8))
    for s in (-1, 1):
        art.draw(pale, oval(s * 0.067, 0.163, 0.023, 0.02, 10))
        art.draw(coat, [(s * 0.018, 0.09), (s * 0.063, 0.075), (s * 0.06, 0.132)])
        art.draw(PINK, [(s * 0.032, 0.09), (s * 0.055, 0.082), (s * 0.054, 0.115)])
    art.draw(coat, oval(0, 0.055, 0.068, 0.053, 14))
    art.draw(dark, *(turned(x, 0.093, 0.007, 0.024) for x in (-0.016, 0.0, 0.016)))
    art.draw(pale, oval(0, 0.034, 0.03, 0.02, 10))
    art.draw(WHITE, *(oval(s * 0.028, 0.063, 0.016, 0.017, 10) for s in (-1, 1)))
    art.draw(BLACK, *(oval(s * 0.027, 0.063, 0.008, 0.013, 8) for s in (-1, 1)))
    art.draw(dark, [(-0.007, 0.045), (0.007, 0.045), (0, 0.037)])
    return p


@piece("PosterLeaf")
def poster_leaf():
    """One big split leaf on cream, like a page of a plant book."""
    p, art = _poster(5, "bark")
    art.fill(CREAM)
    green, light = "pine", "leaf_dark"
    left = [(0.0, 0.205), (-0.055, 0.19), (-0.115, 0.145), (-0.15, 0.085), (-0.05, 0.07), (-0.163, 0.045), (-0.168, -0.01), (-0.05, 0.01), (-0.158, -0.055),
            (-0.135, -0.105), (-0.045, -0.045), (-0.108, -0.145), (-0.06, -0.185), (-0.025, -0.095), (0.0, -0.235)]
    art.draw(green, left)
    art.draw(light, [(-x, z) for x, z in reversed(left)])
    art.line(CREAM, [(0, 0.215), (0, -0.20)], 0.006)
    for z, far in ((0.13, 0.105), (0.06, 0.135), (-0.005, 0.14), (-0.06, 0.11)):
        for s in (-1, 1):
            art.line(CREAM, [(0, z), (s * far * 0.72, z - far * 0.16)], 0.004)
    art.line(light, [(0, 0.205), (0.01, 0.245), (0.03, 0.275)], 0.009)
    return p


@piece("PosterCoffee")
def poster_coffee():
    """A cup of coffee on a saucer, steam, and the word."""
    p, art = _poster(6, BLACK)
    art.fill("fabric_mustard")
    art.disc("terracotta", 0, 0.03, 0.165, 24)
    for x in (-0.045, 0.0, 0.045):
        art.line(CREAM, [(x, 0.085), (x - 0.014, 0.11), (x + 0.012, 0.145), (x - 0.006, 0.175)], 0.011)
    art.draw(WHITE, oval(0, -0.082, 0.15, 0.022, 18))
    art.draw("hair_grey", oval(0, -0.078, 0.08, 0.010, 14))
    art.draw(WHITE, oval(0.108, 0.005, 0.042, 0.04, 14))
    art.draw("terracotta", oval(0.105, 0.006, 0.024, 0.023, 12))
    art.draw(WHITE, [(-0.102, 0.055), (0.102, 0.055), (0.094, -0.01), (0.066, -0.058), (0.04, -0.076), (-0.04, -0.076), (-0.066, -0.058), (-0.094, -0.01)])
    art.draw("hair_grey", oval(0, 0.055, 0.102, 0.02, 18))
    art.draw("dark_brown", oval(0, 0.052, 0.09, 0.014, 18))
    art.word(BLACK, "COFFEE", 0, -0.215, 0.085, 0.8)
    return p


@piece("PosterSunset")
def poster_sunset():
    """A striped sun going down behind a glowing grid, between two palms."""
    p, art = _poster(7, TEAL)
    low = -0.07
    art.fill("grape_purple")
    art.draw("berry_red", turned(0, 0.02, 0.5, 0.18))
    art.disc(ORANGE, 0, 0.055, 0.135, 22)
    art.draw(YELLOW, [q for q in _arc(0, 0.055, 0.135, 22, 158, 9)])
    art.draw("berry_red", *(turned(0, z, 0.28, t) for z, t in ((0.07, 0.007), (0.035, 0.011), (0.0, 0.015), (-0.038, 0.018))))
    art.draw(NAVY, turned(0, (low - 0.31) / 2, 0.5, 0.31 + low))
    glow = TEAL
    art.line(glow, [(-0.23, low), (0.23, low)], 0.005)
    for z in (-0.095, -0.13, -0.18, -0.245):
        art.line(glow, [(-0.23, z), (0.23, z)], 0.004)
    for k in range(-3, 4):
        art.line(glow, [(k * 0.036, low), (k * 0.135, -0.30)], 0.004)
    for s, foot, high in ((-1, 0.178, 0.125), (1, 0.19, 0.065)):
        top = (s * (foot - 0.028), high)
        art.line(BLACK, [(s * foot, low - 0.012), (s * (foot - 0.006), (low + high) / 2), top], 0.010)
        for a, long in ((12, 0.07), (55, 0.062), (110, 0.062), (160, 0.07), (200, 0.06), (-25, 0.06)):
            way = (cos(radians(a)), sin(radians(a)))
            tip = (top[0] + way[0] * long, top[1] + way[1] * long * 0.6 - 0.018)
            bend = (top[0] + way[0] * long * 0.5, top[1] + way[1] * long * 0.5 + 0.012)
            under = (top[0] + way[0] * long * 0.45, top[1] + way[1] * long * 0.45 - 0.008)
            art.draw(BLACK, [top, bend, tip, under])
    return p


@piece("PosterShapes")
def poster_shapes():
    """Half rounds and quarters stacked on a grid of 3 by 4, a mid-century pattern."""
    p, art = _poster(8, BLACK)
    art.fill(CREAM)
    cell = 0.1385
    tones = ("terracotta", NAVY, "fabric_mustard", "tile_green", PINK)
    for row in range(4):
        for col in range(3):
            x, z = (col - 1) * cell, (1.5 - row) * cell
            kind, tone = (row * 2 + col) % 4, tones[(row * 3 + col) % 5]
            half = cell / 2
            if kind == 0:
                art.draw(tone, _arc(x, z - half, half, 0, 180, 10))
                art.draw(tones[(row + col + 2) % 5], _arc(x, z, half, 0, 180, 10))
            elif kind == 1:
                art.draw(tone, turned(x, z, cell, cell))
                art.disc(CREAM, x, z, half * 0.62, 14)
            elif kind == 2:
                art.draw(tone, [(x - half, z - half), *_arc(x - half, z - half, cell, 0, 90, 8)])
                art.draw(CREAM, [(x - half, z - half), *_arc(x - half, z - half, cell * 0.55, 0, 90, 7)])
            else:
                art.draw(tone, _arc(x - half, z, half, -90, 90, 10), _arc(x, z, half, -90, 90, 10))
    return p


@piece("PosterFocus")
def poster_focus():
    """The black-bordered office motivator: one rower on a still lake, and one word."""
    p, art = _poster(9, "metal_galv", H, W, margin=0.006)
    art.fill(BLACK)
    view = cube.Picture(p, 0.47, 0.262, -0.002, centre=(0.0, 0.06))
    view.fill("siding_yellow")
    view.draw(ORANGE, turned(0, 0.02, 0.5, 0.05))
    view.disc(YELLOW, -0.10, 0.045, 0.032, 14)
    view.draw("fabric_blue", [(-0.24, 0.0), (-0.24, 0.05), (-0.19, 0.075), (-0.13, 0.03), (-0.06, 0.02), (0.02, 0.07), (0.07, 0.105), (0.13, 0.06), (0.18, 0.08), (0.24, 0.04), (0.24, 0.0)])
    view.draw(NAVY, turned(0, -0.07, 0.5, 0.14))
    view.draw(ORANGE, turned(-0.10, -0.018, 0.08, 0.006), turned(-0.095, -0.034, 0.055, 0.006), turned(-0.105, -0.05, 0.035, 0.005))
    view.draw("wood_dark", [(0.0, -0.06), (0.15, -0.06), (0.125, -0.084), (0.022, -0.084)])
    view.draw(BLACK, [(0.055, -0.062), (0.095, -0.062), (0.09, -0.022), (0.065, -0.022)])
    view.disc(BLACK, 0.079, -0.009, 0.013, 10)
    view.line("wood_light", [(0.03, -0.1), (0.08, -0.045), (0.118, -0.018)], 0.005)
    art.word(WHITE, "FOCUS", 0, -0.145, 0.05, 0.6)
    art.draw("hair_grey", turned(0, -0.195, 0.24, 0.005))
    return p


# ---- framed -------------------------------------------------------------------------------------------------------------------------

def _print(number):
    """A 12 x 16 inch print in a thin oak frame, a wide mount round the picture."""
    p = Prop(f"GD_Frame_Abstract_{number:02d}")
    w, h = 0.345, 0.447
    face = cube.framed(p, w, h, "wood_light", PAPER, border=0.014)
    return p, cube.Picture(p, w - 0.028 - 0.07, h - 0.028 - 0.07, face)


@piece("FrameArches")
def frame_arches():
    """Arches one in another under a sun."""
    p, art = _print(1)
    art.fill(CREAM)
    art.disc("fabric_mustard", 0.055, 0.115, 0.032, 14)
    for r, colour in ((0.098, "terracotta"), (0.076, CREAM), (0.066, PINK), (0.044, CREAM), (0.034, "fabric_brown")):
        art.draw(colour, [(-0.01 + r, -0.175), *_arc(-0.01, -0.03, r, 0, 180, 12), (-0.01 - r, -0.175)])
    return p


@piece("FrameStones")
def frame_stones():
    """Balanced stones with one thin line through them."""
    p, art = _print(2)
    art.fill("linen")
    for colour, x, z, rx, rz, turn in (("fabric_blue", 0.0, -0.105, 0.088, 0.038, 0.0), ("tile_green", 0.012, -0.033, 0.066, 0.034, 0.1),
                                       ("fabric_mustard", -0.01, 0.033, 0.05, 0.032, 0.3), (NAVY, 0.006, 0.086, 0.032, 0.021, 0.2)):
        art.draw(colour, [(x + rx * cos(a), z + rz * sin(a + turn * 0.4)) for a in (2 * pi * k / 14 for k in range(14))])
    art.line(BLACK, [(-0.10, -0.15), (0.10, -0.143)], 0.003)
    art.disc("terracotta", -0.07, 0.125, 0.022, 12)
    return p


@piece("FrameWaves")
def frame_waves():
    """Layered waves, dark at the foot."""
    p, art = _print(3)
    art.fill(CREAM)
    art.disc("terracotta", -0.02, 0.085, 0.05, 16)
    for k, colour in enumerate(("tile_blue", TEAL, "fabric_blue", NAVY)):
        base = 0.04 - 0.052 * k
        top = [(x, base + 0.018 * sin(x * 34 + k * 1.9) + 0.008 * sin(x * 15 + k)) for x in (-0.13 + 0.026 * i for i in range(11))]
        art.draw(colour, [(-0.13, -0.19), (0.13, -0.19), *reversed(top)])
    return p


@piece("FrameCertificate")
def frame_certificate():
    """A letter-size certificate behind glass: a gold rule, a title, a name line, a ribboned seal."""
    p = Prop("GD_Frame_Certificate_01")
    w, h = 0.335, 0.272
    face = cube.framed(p, w, h, BLACK, PAPER, border=0.02, depth=0.02, sunk=0.009)
    art = cube.Picture(p, 0.279, 0.216, face)
    art.draw("gold", turned(0, 0, 0.267, 0.204))
    art.draw("lamp_shade", turned(0, 0, 0.257, 0.194))
    art.draw(PAPER, turned(0, 0, 0.237, 0.174))
    art.word(NAVY, "AWARD", 0, 0.055, 0.034, 0.7)
    for z, wide, tall in ((0.018, 0.13, 0.005), (0.006, 0.09, 0.005)):
        art.draw("fur_grey", turned(0, z, wide, tall))
    art.line(NAVY, [(-0.05, -0.02), (-0.034, -0.009), (-0.03, -0.022), (-0.012, -0.01), (0.0, -0.021), (0.02, -0.011), (0.045, -0.018)], 0.003)
    art.draw(BLACK, turned(0, -0.028, 0.15, 0.002))
    art.draw("fur_grey", turned(-0.065, -0.063, 0.07, 0.0025))
    art.draw(RED, [(0.062, -0.05), (0.078, -0.05), (0.072, -0.084), (0.064, -0.077), (0.055, -0.083)], [(0.074, -0.05), (0.09, -0.05), (0.097, -0.083), (0.088, -0.077), (0.08, -0.084)])
    art.draw("gold", star(0.076, -0.046, 0.023, 0.0195, 12))
    art.disc("siding_yellow", 0.076, -0.046, 0.013, 12)
    return p


if __name__ == "__main__":
    common.palette_image()
    lib.run(PIECES, "Decor")
