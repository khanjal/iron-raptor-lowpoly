"""Rough, true-to-size shapes of the US fire and ambulance set, for a look before the real models are built.

Run:  python art/scripts/fire_ems_rough.py        (headless bpy)
Writes comparison sheets to out/fire-ems/. Nothing is exported to the library. Sizes are in docs/assets/briefs/fire-ems.md.
-Y is forward, +X the driver's side, z 0 the road.
"""

import math
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import common  # noqa: E402
import fresh_vehicles as fv  # noqa: E402
import props_lib  # noqa: E402

ROOT = _HERE.parents[1]
OUT = ROOT / "out" / "fire-ems"

# What differs by country, in one place: another country's set is another row here.
COUNTRIES = {
    "us": {
        "tags": ["us"],
        "words": {"ambulance": "AMBULANCE", "fire": "FIRE", "rescue": "RESCUE"},
        # warning lamp colour by role: (lit swatch, unlit lens swatch)
        "lamps": {"ambulance": {"main": "red", "front_centre": "white", "rear_centre": "amber"},
                  "fire": {"main": "red", "front_centre": "white", "rear_centre": "amber"}},
        # ambulance paint: body, stripe, lettering
        "ambulance_paint": {"orange": ("enamel_white", "food_orange", "book_blue"),
                            "red": ("enamel_white", "label_red", "label_red"),
                            "blue": ("enamel_white", "truck_blue", "book_blue"),
                            "lime": ("hi_vis", "enamel_white", "rubber")},
        # fire paint: lower body, upper body (cab roof), stripe
        "fire_paint": {"red": ("label_red", "label_red", "enamel_white"),
                       "white_over_red": ("label_red", "enamel_white", "enamel_white"),
                       "lime": ("hi_vis", "hi_vis", "enamel_white")},
    },
}
US = COUNTRIES["us"]
LENS = {"red": ("glow_red", "book_red"), "white": ("glow_white", "paint_white"), "amber": ("glow_amber", "food_orange")}

GLASS, TRIM, DARK, METAL = "screen", "metal_galv", "metal_dark", "metal_galv"
LAMPS = {}                       # vehicle -> [(pos, size, colour)]


# ----- shared pieces ---------------------------------------------------------------------------------------------------------------
def span(p, c, x0, x1, y0, y1, z0, z1):
    fv.span(p, c, x0, x1, y0, y1, z0, z1)


def banded(p, hw, y0, y1, z0, z1, base, stripes=(), wheels=(), top=None, top_from=None):
    """A body box from z0 to z1 with its stripes as its own colour, opened over each wheel (y, radius)."""
    levels = {z0, z1}
    for a, b, _ in stripes:
        levels |= {a, b}
    if top_from:
        levels.add(top_from)
    levels |= {2 * r + 0.06 for _, r in wheels}
    levels = sorted(z for z in levels if z0 <= z <= z1)
    for lo, hi in zip(levels, levels[1:]):
        mid = (lo + hi) / 2
        colour = next((c for a, b, c in stripes if a < mid < b), top if top_from and mid > top_from else base)
        cuts = [(y - r - 0.08, y + r + 0.08) for y, r in wheels if mid < 2 * r + 0.06]
        at = y0
        for a, b in sorted(cuts):
            if a > at:
                span(p, colour, -hw, hw, at, min(a, y1), lo, hi)
            at = max(at, b)
        if at < y1:
            span(p, colour, -hw, hw, at, y1, lo, hi)


def wheels(p, axles, hw, r, w, dual=()):
    for i, y in enumerate(axles):
        for s in (-1, 1):
            x = s * (hw - w / 2 + 0.02)
            fv.wheel(p, f"Wheel_{i}{'L' if s > 0 else 'R'}", x, y, r, w)
            if i in dual:
                span(p, "rubber", x - s * w * 1.55, x - s * w * 0.55, y - r * 0.7, y + r * 0.7, r * 0.3, r * 1.7)
        span(p, DARK, -(hw - w), hw - w, y - 0.08, y + 0.08, r - 0.08, r + 0.08)
    span(p, "rubber_b", -hw * 0.45, hw * 0.45, axles[0], axles[-1], r - 0.05, r + 0.16)


def pane(p, pts, facing):
    p.poly(GLASS, pts, facing=facing)


def side_window(p, s, x, y0, y1, z0, z1):
    pane(p, [(s * (x + 0.006), y, z) for y, z in ((y0, z0), (y1, z0), (y1, z1), (y0, z1))], (s, 0, 0))


def end_window(p, way, y, x0, x1, z0, z1):
    pane(p, [(x, y + way * 0.006, z) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))], (0, way, 0))


def screen_and_roof(p, hw, y_foot, y_head, y_back, z_belt, z_roof, colour):
    """The upper half of a cab: a sloped windscreen, side windows and a roof."""
    fv.hexa(p, colour, [(-hw, y_foot, z_belt), (hw, y_foot, z_belt), (hw, y_back, z_belt), (-hw, y_back, z_belt)],
            [(-hw + 0.08, y_head, z_roof), (hw - 0.08, y_head, z_roof), (hw - 0.08, y_back, z_roof), (-hw + 0.08, y_back, z_roof)])
    lean = (y_head - y_foot) / (z_roof - z_belt)
    z0, z1 = z_belt + 0.06, z_roof - 0.09
    pane(p, [(x, y_foot + lean * (z - z_belt) - 0.012, z) for x, z in ((-hw + 0.13, z0), (hw - 0.13, z0), (hw - 0.17, z1), (-hw + 0.17, z1))],
         (0, -1, 0))
    for s in (-1, 1):
        def x_at(z):
            return s * (hw - 0.08 * (z - z_belt) / (z_roof - z_belt) + 0.008)
        pts = [(y_foot + lean * (z0 - z_belt) + 0.14, z0), (y_back - 0.09, z0), (y_back - 0.09, z1), (y_foot + lean * (z1 - z_belt) + 0.14, z1)]
        pane(p, [(x_at(z), y, z) for y, z in pts], (s, 0, 0))


def nose(p, hw, y0, y1, z0, z_hood, colour, wheel=None):
    """A bonnet with grille, headlamps and bumper, from the nose y0 back to y1."""
    banded(p, hw, y0, y1, z0, z_hood - 0.16, colour, wheels=[wheel] if wheel else ())
    fv.hexa(p, colour, [(x, y, z_hood - 0.16) for x, y in ((-hw, y0), (hw, y0), (hw, y1), (-hw, y1))],
            [(-hw + 0.12, y0 + 0.05, z_hood - 0.04), (hw - 0.12, y0 + 0.05, z_hood - 0.04), (hw - 0.07, y1, z_hood), (-hw + 0.07, y1, z_hood)])
    span(p, TRIM, -hw * 0.55, hw * 0.55, y0 - 0.03, y0, z0 + 0.18, z_hood - 0.22)
    for s in (-1, 1):
        span(p, "paint_white", s * hw * 0.62, s * hw * 0.92, y0 - 0.02, y0, z_hood - 0.40, z_hood - 0.24)
    span(p, TRIM, -hw - 0.02, hw + 0.02, y0 - 0.18, y0, z0 - 0.02, z0 + 0.16)


def mirrors(p, hw, y, z):
    for s in (-1, 1):
        span(p, DARK, s * hw, s * (hw + 0.16), y - 0.02, y + 0.02, z - 0.02, z + 0.02)
        span(p, DARK, s * (hw + 0.14), s * (hw + 0.22), y - 0.05, y + 0.05, z - 0.20, z + 0.14)


FONT = {"A": "010 101 111 101 101", "B": "110 101 110 101 110", "C": "011 100 100 100 011", "E": "111 100 110 100 111",
        "F": "111 100 110 100 100", "I": "111 010 010 010 111", "L": "100 100 100 100 111", "M": "101 111 111 101 101",
        "N": "101 111 111 111 101", "R": "110 101 110 101 101", "S": "011 100 010 001 110", "U": "101 101 101 101 111",
        "1": "010 110 010 010 111", "2": "110 001 010 100 111", "3": "110 001 010 001 110", "4": "101 101 111 001 001",
        "7": "111 001 010 010 010"}


def word(p, text, face, at, middle, z, h, colour, mirrored=False):
    """Block letters on a flat face: face "+x", "-x", "-y" or "+y", `at` the face's coordinate, `middle` along it."""
    cell = h / 5
    wide = len(text) * 4 * cell - cell
    way = {"+x": 1, "-x": -1, "-y": 1, "+y": -1}[face]
    out = 1 if face[0] == "+" else -1
    for n, letter in enumerate(text):
        for row, bits in enumerate(FONT[letter].split()):
            runs, start = [], None
            for i, bit in enumerate(bits + "0"):
                if bit == "1" and start is None:
                    start = i
                elif bit == "0" and start is not None:
                    runs.append((start, i))
                    start = None
            for a, b in runs:
                u0, u1 = (n * 4 * cell + k * cell - wide / 2 for k in (a, b))
                if mirrored:
                    u0, u1 = -u1, -u0
                lo, hi = z + h - (row + 1) * cell, z + h - row * cell
                corners = [(middle + way * u, v) for u, v in ((u0, lo), (u1, lo), (u1, hi), (u0, hi))]
                if face[1] == "x":
                    p.poly(colour, [(at + out * 0.008, u, v) for u, v in corners], facing=(out, 0, 0))
                else:
                    p.poly(colour, [(u, at + out * 0.008, v) for u, v in corners], facing=(0, out, 0))


def lamp(p, pos, size, role, service="ambulance"):
    colour = US["lamps"][service][role]
    p.box(LENS[colour][1], pos, size)
    LAMPS.setdefault(p.name, []).append((pos, size, colour))


def lightbar(p, y, z, half, service):
    span(p, DARK, -half, half, y - 0.11, y + 0.11, z, z + 0.04)
    for k, role in ((-1, "main"), (-0.5, "main"), (0, "front_centre"), (0.5, "main"), (1, "main")):
        lamp(p, (k * (half - 0.13), y, z + 0.095), (0.24, 0.2, 0.11), role, service)


def box_lamps(p, hw, y0, y1, z_top, service):
    """The upper corner lamps of a rescue body: front, sides, rear, and the rear centre."""
    z = z_top - 0.13
    for s in (-1, 1):
        lamp(p, (s * (hw - 0.22), y0 - 0.025, z), (0.26, 0.05, 0.16), "main", service)
        lamp(p, (s * (hw - 0.22), y1 + 0.025, z), (0.26, 0.05, 0.16), "main", service)
        for y in (y0 + 0.24, y1 - 0.24):
            lamp(p, (s * (hw + 0.025), y, z), (0.05, 0.26, 0.16), "main", service)
    lamp(p, (0, y1 + 0.025, z), (0.24, 0.05, 0.16), "rear_centre", service)


def face_lamps(p, hw, y_nose, y_fender, z_grille, z_fender, service):
    """Grille pair and the sideways intersection pair on the front fenders."""
    for s in (-1, 1):
        lamp(p, (s * 0.34, y_nose - 0.045, z_grille), (0.18, 0.04, 0.09), "main", service)
        lamp(p, (s * (hw + 0.025), y_fender, z_fender), (0.05, 0.18, 0.10), "main", service)


def rear_doors(p, hw, y, z0, z1, windows=True):
    span(p, DARK, -0.008, 0.008, y - 0.01, y + 0.004, z0, z1)
    for s in (-1, 1):
        if windows:
            end_window(p, 1, y, s * 0.16, s * 0.52, z1 - 0.62, z1 - 0.16)
        span(p, TRIM, s * 0.05, s * 0.10, y, y + 0.025, z0 + 0.75, z0 + 0.95)


def compartment_lines(p, s, x, ys, z0, z1):
    """Shut compartment doors, drawn as their seams and handles."""
    for y0, y1 in ys:
        for a, b, c, d in ((y0, y1, z0, z0 + 0.015), (y0, y1, z1 - 0.015, z1), (y0, y0 + 0.015, z0, z1), (y1 - 0.015, y1, z0, z1),
                           ((y0 + y1) / 2 - 0.08, (y0 + y1) / 2 + 0.08, z1 - 0.16, z1 - 0.12)):
            p.poly(DARK, [(s * (x + 0.007), u, v) for u, v in ((a, c), (b, c), (b, d), (a, d))], facing=(s, 0, 0))


# ----- ambulances ------------------------------------------------------------------------------------------------------------------
def module(p, hw, y0, y1, z0, z1, paint, wheel, stripe_z):
    body, stripe, ink = US["ambulance_paint"][paint]
    banded(p, hw, y0, y1, z0, z1, body, [(*stripe_z, stripe)], [wheel])
    for s in (-1, 1):
        compartment_lines(p, s, hw, [(y0 + 0.08, y0 + 0.75)], z0 + 0.55, z1 - 0.5)
        compartment_lines(p, s, hw, [(y1 - 0.72, y1 - 0.08)], wheel[1] * 2 + 0.12, z1 - 0.5)
        word(p, US["words"]["ambulance"], "+x" if s > 0 else "-x", s * hw, (y0 + y1) / 2, z1 - 0.42, 0.22, ink)
    side_window(p, -1, hw, y0 + 1.05, y0 + 1.65, 1.55, 2.05)                                     # the kerb-side door's window
    compartment_lines(p, -1, hw, [(y0 + 0.95, y0 + 1.75)], z0 + 0.15, z1 - 0.5)
    rear_doors(p, hw, y1, z0 + 0.15, z1 - 0.3)
    word(p, US["words"]["ambulance"], "+y", y1, 0, z1 - 0.26, 0.1, ink)
    span(p, METAL, -hw, hw, y1, y1 + 0.28, z0 - 0.06, z0 + 0.03)


def type_i(name, paint="orange"):
    p = props_lib.Prop(name)
    body, stripe, ink = US["ambulance_paint"][paint]
    front, rear, r = -2.45, 1.65, 0.43
    wheels(p, [front, rear], 1.18, r, 0.3, dual=(1,))
    nose(p, 1.02, -3.40, -2.02, 0.62, 1.50, body, (front, r))
    banded(p, 1.02, -2.02, -0.55, 0.55, 1.45, body, [(1.02, 1.24, stripe)])
    screen_and_roof(p, 1.02, -2.02, -1.60, -0.55, 1.45, 2.22, body)
    mirrors(p, 1.02, -1.92, 1.6)
    module(p, 1.22, -0.45, 3.40, 0.62, 2.75, paint, (rear, r), (1.02, 1.24))
    span(p, DARK, -0.5, 0.5, -0.55, -0.45, 1.0, 2.0)
    word(p, US["words"]["ambulance"], "-y", -3.445, 0, 1.135, 0.10, ink, mirrored=True)
    box_lamps(p, 1.22, -0.45, 3.40, 2.75, "ambulance")
    lamp(p, (0, -0.475, 2.62), (0.24, 0.05, 0.16), "front_centre")
    face_lamps(p, 1.02, -3.40, -3.05, 1.06, 1.25, "ambulance")
    return p


def type_ii(name, paint="red"):
    p = props_lib.Prop(name)
    body, stripe, ink = US["ambulance_paint"][paint]
    hw, front, rear, r = 1.03, -1.95, 1.80, 0.36
    wheels(p, [front, rear], 1.04, r, 0.24)
    nose(p, hw, -2.99, -1.95, 0.42, 1.25, body, (front, r))
    banded(p, hw, -1.95, 3.0, 0.42, 1.35, body, [(0.98, 1.20, stripe)], [(front, r), (rear, r)])
    screen_and_roof(p, hw, -2.25, -1.35, -0.75, 1.35, 2.28, body)
    banded(p, hw, -0.75, 3.0, 1.35, 2.28, body)
    fv.hexa(p, body, [(x, y, 2.28) for x, y in ((-hw + 0.08, -1.30), (hw - 0.08, -1.30), (hw - 0.02, 3.0), (-hw + 0.02, 3.0))],
            [(x, y, 2.66) for x, y in ((-hw + 0.2, -0.75), (hw - 0.2, -0.75), (hw - 0.15, 2.96), (-hw + 0.15, 2.96))])
    mirrors(p, hw, -1.72, 1.55)
    for s in (-1, 1):
        word(p, US["words"]["ambulance"], "+x" if s > 0 else "-x", s * hw, 1.0, 1.48, 0.20, ink)
        side_window(p, s, hw, 2.15, 2.75, 1.70, 2.15)
    compartment_lines(p, -1, hw, [(-0.55, 0.60)], 0.55, 2.2)
    rear_doors(p, hw, 3.0, 0.55, 2.2)
    word(p, US["words"]["ambulance"], "-y", -2.99, 0, 0.885, 0.09, ink, mirrored=True)
    span(p, METAL, -hw, hw, 3.0, 3.22, 0.34, 0.43)
    for s in (-1, 1):
        lamp(p, (s * (hw - 0.3), -0.79, 2.42), (0.3, 0.05, 0.13), "main")
        lamp(p, (s * (hw - 0.28), 3.025, 2.12), (0.24, 0.05, 0.14), "main")
        for y in (-0.45, 2.7):
            lamp(p, (s * (hw - 0.005), y, 2.12), (0.05, 0.26, 0.14), "main")
    lamp(p, (0, -0.79, 2.46), (0.28, 0.05, 0.13), "front_centre")
    lamp(p, (0, 3.025, 2.34), (0.24, 0.05, 0.12), "rear_centre")
    face_lamps(p, hw, -2.99, -2.55, 0.90, 1.02, "ambulance")
    return p


def type_iii(name, paint="blue"):
    p = props_lib.Prop(name)
    body, stripe, ink = US["ambulance_paint"][paint]
    front, rear, r = -2.70, 1.75, 0.40
    wheels(p, [front, rear], 1.17, r, 0.28, dual=(1,))
    nose(p, 0.99, -3.55, -2.45, 0.55, 1.34, body, (front, r))
    banded(p, 0.99, -2.45, -0.90, 0.52, 1.38, body, [(1.02, 1.24, stripe)], [(front, r)])
    screen_and_roof(p, 0.99, -2.55, -1.95, -0.90, 1.38, 2.18, body)
    mirrors(p, 0.99, -2.35, 1.55)
    module(p, 1.22, -0.80, 3.55, 0.62, 2.82, paint, (rear, r), (1.02, 1.24))
    fv.hexa(p, body, [(x, y, 2.18) for x, y in ((-1.0, -1.75), (1.0, -1.75), (1.0, -0.8), (-1.0, -0.8))],
            [(x, y, 2.55) for x, y in ((-0.95, -1.25), (0.95, -1.25), (0.95, -0.8), (-0.95, -0.8))])
    span(p, DARK, -0.6, 0.6, -0.90, -0.80, 0.9, 2.1)
    word(p, US["words"]["ambulance"], "-y", -3.595, 0, 1.01, 0.09, ink, mirrored=True)
    box_lamps(p, 1.22, -0.80, 3.55, 2.82, "ambulance")
    lamp(p, (0, -0.825, 2.69), (0.24, 0.05, 0.16), "front_centre")
    face_lamps(p, 0.99, -3.55, -3.20, 0.98, 1.12, "ambulance")
    return p


def old_wagon(name, paint="red"):
    """A long, low car-based ambulance of the early 1970s with a raised roof."""
    p = props_lib.Prop(name)
    body, stripe, _ = US["ambulance_paint"][paint]
    hw, front, rear, r = 1.0, -2.10, 1.75, 0.37
    wheels(p, [front, rear], 1.0, r, 0.22)
    nose(p, hw, -3.15, -1.30, 0.34, 1.08, body, (front, r))
    banded(p, hw, -1.30, 3.20, 0.32, 1.08, body, [(0.82, 0.92, stripe)], [(front, r), (rear, r)])
    screen_and_roof(p, hw - 0.04, -1.30, -0.80, 0.25, 1.08, 1.62, body)
    fv.hexa(p, body, [(x, y, 1.08) for x, y in ((-0.96, 0.25), (0.96, 0.25), (0.96, 3.16), (-0.96, 3.16))],
            [(x, y, 1.90) for x, y in ((-0.86, 0.45), (0.86, 0.45), (0.86, 3.04), (-0.86, 3.04))])
    for s in (-1, 1):
        for y0, y1 in ((0.55, 1.6), (1.75, 2.75)):
            pane(p, [(s * (0.96 - 0.10 * (z - 1.08) / 0.82 + 0.008), y, z) for y, z in ((y0, 1.18), (y1, 1.18), (y1, 1.62), (y0, 1.62))],
                 (s, 0, 0))
        word(p, US["words"]["ambulance"], "+x" if s > 0 else "-x", s * hw, 0.45, 0.58, 0.14, stripe)
        span(p, TRIM, s * hw, s * (hw + 0.012), -3.1, -2.56, 0.66, 0.70)
    rear_doors(p, 0.9, 3.21, 0.45, 1.06, windows=False)
    end_window(p, 1, 3.15, -0.6, 0.6, 1.18, 1.55)
    span(p, TRIM, -hw, hw, 3.20, 3.34, 0.36, 0.52)
    for y in (-0.55, 2.75):
        z = 1.62 if y < 0 else 1.90
        span(p, TRIM, -0.14, 0.14, y - 0.14, y + 0.14, z - 0.02, z + 0.06)
        lamp(p, (0, y, z + 0.14), (0.22, 0.22, 0.17), "main")
    for s in (-1, 1):
        lamp(p, (s * 0.62, 0.70, 1.94), (0.2, 0.16, 0.11), "main")
    return p


# ----- fire ------------------------------------------------------------------------------------------------------------------------
def ink_for(paint):
    return "rubber" if paint == "lime" else "gold"


def crew_cab(p, hw, y0, y1, paint, r, front):
    """A custom cab-forward fire cab, the engine under it between the seats."""
    low, high, stripe = US["fire_paint"][paint]
    banded(p, hw, y0, y1, 0.62, 1.82, low, [(1.28, 1.44, stripe)], [(front, r)])
    fv.hexa(p, high, [(x, y, 1.82) for x, y in ((-hw, y0), (hw, y0), (hw, y1), (-hw, y1))],
            [(x, y, 2.80) for x, y in ((-hw + 0.06, y0 + 0.16), (hw - 0.06, y0 + 0.16), (hw - 0.06, y1), (-hw + 0.06, y1))])
    for x0, x1 in ((-hw + 0.1, -0.03), (0.03, hw - 0.1)):
        pane(p, [(x0, y0 - 0.008, 1.90), (x1, y0 - 0.008, 1.90), (x1, y0 + 0.14 - 0.008, 2.68), (x0, y0 + 0.14 - 0.008, 2.68)], (0, -1, 0))
    for s in (-1, 1):
        for a, b in ((y0 + 0.28, y0 + 1.15), (y0 + 1.45, y1 - 0.15)):
            pane(p, [(s * (hw - 0.06 * (z - 1.82) / 0.98 + 0.008), y, z) for y, z in ((a, 1.92), (b, 1.92), (b, 2.62), (a, 2.62))], (s, 0, 0))
            compartment_lines(p, s, hw, [(a - 0.05, b + 0.05)], 0.75 if a > front else 1.45, 1.82)
        word(p, US["words"]["fire"], "+x" if s > 0 else "-x", s * hw, y1 - 0.55, 1.52, 0.22, ink_for(paint))
    span(p, TRIM, -hw * 0.6, hw * 0.6, y0 - 0.035, y0, 0.95, 1.55)
    for s in (-1, 1):
        span(p, "paint_white", s * 0.78, s * 1.08, y0 - 0.03, y0, 0.98, 1.16)
    span(p, METAL, -hw - 0.03, hw + 0.03, y0 - 0.42, y0, 0.55, 0.85)
    mirrors(p, hw, y0 + 0.12, 2.15)
    lightbar(p, y0 + 0.42, 2.80, hw - 0.1, "fire")
    face_lamps(p, hw, y0 - 0.0, y0 + 0.30, 1.70, 1.05, "fire")


def rear_fire_lamps(p, hw, y, z_high, z_low=1.0):
    for s in (-1, 1):
        lamp(p, (s * (hw - 0.18), y + 0.025, z_high), (0.2, 0.05, 0.2), "main", "fire")
        lamp(p, (s * (hw - 0.18), y + 0.025, z_low), (0.2, 0.05, 0.14), "main", "fire")
        lamp(p, (s * (hw + 0.025), y - 0.25, z_low), (0.05, 0.2, 0.12), "main", "fire")
    lamp(p, (0, y + 0.025, z_high), (0.3, 0.05, 0.16), "rear_centre", "fire")


def ladder_run(p, x, y0, y1, z, width=0.5, rung=0.35):
    """A ground or aerial ladder lying along the truck: two rails and rungs."""
    for s in (-1, 1):
        span(p, METAL, x + s * width / 2 - 0.025, x + s * width / 2 + 0.025, y0, y1, z, z + 0.08)
    for i in range(int((y1 - y0) / rung)):
        y = y0 + 0.2 + i * rung
        if y < y1 - 0.05:
            span(p, METAL, x - width / 2, x + width / 2, y, y + 0.04, z + 0.02, z + 0.05)


def side_ladder(p, x, s, y0, y1, z0, z1):
    for z in (z0, z1):
        span(p, METAL, s * x, s * (x + 0.07), y0, y1, z, z + 0.06)
    for i in range(int((y1 - y0) / 0.4)):
        y = y0 + 0.15 + i * 0.4
        span(p, METAL, s * (x + 0.02), s * (x + 0.05), y, y + 0.04, z0, z1 + 0.03)


def pumper(name, paint="red"):
    p = props_lib.Prop(name)
    low, _, stripe = US["fire_paint"][paint]
    hw, front, rear, r = 1.26, -2.85, 2.45, 0.55
    wheels(p, [front, rear], 1.25, r, 0.34, dual=(1,))
    crew_cab(p, hw, -4.65, -1.55, paint, r, front)
    span(p, METAL, -hw, hw, -1.50, -0.45, 0.75, 2.30)                                           # the pump panel
    for s in (-1, 1):
        for i, y in enumerate((-1.30, -1.0, -0.70)):
            fv.disc(p, "gold" if i % 2 else DARK, "x", (s * (hw + 0.02), y, 1.25), 0.11, 8, s, deep=0.03)
            fv.disc(p, "paint_white", "x", (s * (hw + 0.02), y, 1.75), 0.08, 8, s, deep=0.03)
        span(p, METAL, s * hw, s * (hw + 0.22), -1.5, -0.45, 0.55, 0.62)
        fv._rod(p, DARK, (s * (hw + 0.1), -0.45, 0.66), (s * (hw + 0.1), 2.0, 0.66), 0.16) if s < 0 else None
    for s in (-1, 1):
        banded_side = [(s * 0.78, s * hw)]
        for x0, x1 in banded_side:
            for lo, hi, col in ((0.62, 1.28, low), (1.28, 1.44, stripe), (1.44, 2.20, low)):
                for a, b in ((-0.40, rear - 0.65), (rear + 0.65, 4.55)):
                    span(p, col, x0, x1, a, b, lo, hi)
                if lo >= 1.2:
                    span(p, col, x0, x1, rear - 0.65, rear + 0.65, lo, hi)
        compartment_lines(p, s, hw, [(-0.35, 0.55), (0.62, 1.75)], 0.70, 2.12)
        compartment_lines(p, s, hw, [(3.15, 4.45)], 0.70, 2.12)
        compartment_lines(p, s, hw, [(1.82, 3.08)], 1.42, 2.12)
    span(p, METAL, -0.78, 0.78, -0.40, 4.55, 1.55, 1.62)                                        # hose bed floor
    for k, x in enumerate((-0.52, 0.0, 0.52)):
        span(p, "linen" if k != 1 else "hay", x - 0.24, x + 0.24, -0.3, 4.40, 1.62, 2.02)
    span(p, low, -0.78, 0.78, 4.45, 4.55, 0.62, 1.55)
    side_ladder(p, hw + 0.03, -1, -0.3, 4.4, 2.28, 2.68)                                         # ground ladders, kerb side
    for y in (0.3, 3.8):
        span(p, DARK, -hw - 0.04, -hw + 0.06, y, y + 0.06, 2.20, 2.30)
    for s in (-1, 1):
        fv._rod(p, "rubber_b", (s * (hw + 0.09), -0.3, 2.36 if s > 0 else 2.12), (s * (hw + 0.09), 3.4, 2.36 if s > 0 else 2.12), 0.12)
    span(p, METAL, -hw, hw, 4.55, 4.90, 0.55, 0.68)
    span(p, METAL, -0.80, 0.80, 4.47, 4.55, 2.00, 2.12)                                       # the bar over the hose bed, for the amber
    rear_fire_lamps(p, hw, 4.55, 2.06)
    return p


def aerial(name, paint="red"):
    """A rear-mount aerial: the turntable over the back axles, the ladder lying forward over the cab."""
    p = props_lib.Prop(name)
    low, _, stripe = US["fire_paint"][paint]
    hw, front, r = 1.27, -3.95, 0.55
    wheels(p, [front, 2.75, 4.10], 1.26, r, 0.34)
    crew_cab(p, hw, -5.75, -2.65, paint, r, front)
    for lo, hi, col in ((0.62, 1.28, low), (1.28, 1.44, stripe), (1.44, 2.15, low)):
        for a, b in ((-2.55, 2.07), (4.78, 5.75)):
            span(p, col, -hw, hw, a, b, lo, hi)
        if lo >= 1.2:
            span(p, col, -hw, hw, 2.07, 4.78, lo, hi)
    for s in (-1, 1):
        compartment_lines(p, s, hw, [(-2.45, -1.45), (-1.38, -0.2), (-0.13, 0.9), (0.97, 2.0)], 0.70, 2.07)
        for y in (-0.3, 5.15):                                                                  # stabilisers, stowed
            span(p, DARK, s * (hw - 0.02), s * (hw + 0.03), y, y + 0.35, 0.45, 1.2)
        side_ladder(p, hw + 0.03, s, -1.2, 1.9, 2.20, 2.5) if s < 0 else None
    fv.disc(p, DARK, "z", (0, 3.45, 2.32), 0.95, 12, 1, deep=0.18)                               # turntable
    span(p, low, -0.55, 0.55, 3.2, 4.1, 2.32, 2.95)
    span(p, DARK, 0.6, 0.95, 3.3, 3.75, 2.32, 2.85)                                              # operator's stand
    for i, (w, lift, y0) in enumerate(((0.95, 0.0, -4.4), (0.78, 0.12, -5.1), (0.62, 0.24, -5.8))):
        z = 2.95 + lift
        ladder_run(p, 0, y0, 4.3 - i * 0.2, z, w, 0.75)
        for s in (-1, 1):
            x = s * w / 2
            span(p, METAL, x - 0.02, x + 0.02, y0, 4.3 - i * 0.2, z + 0.30, z + 0.34)
            for k in range(int((4.3 - i * 0.2 - y0) / 1.1) + 1):
                y = y0 + k * 1.1
                span(p, METAL, x - 0.015, x + 0.015, y, y + 0.03, z + 0.08, z + 0.30)
    span(p, DARK, -0.1, 0.1, -2.45, -2.3, 2.15, 2.95)                                            # ladder cradle
    span(p, METAL, -hw, hw, 5.75, 6.10, 0.55, 0.68)
    rear_fire_lamps(p, hw, 5.75, 1.95)
    return p


def work_cab(p, hw, y_nose, y_cab, y_back, paint, r, front, z_hood=1.62, z_roof=2.55):
    """A commercial conventional cab with a bonnet (tanker, brush truck)."""
    low, high, stripe = US["fire_paint"][paint]
    nose(p, hw, y_nose, y_cab, 0.68, z_hood, low, (front, r))
    banded(p, hw, y_cab, y_back, 0.66, z_hood - 0.04, low, [(1.18, 1.32, stripe)], [(front, r)])
    screen_and_roof(p, hw, y_cab, y_cab + 0.40, y_back, z_hood - 0.04, z_roof, high)
    mirrors(p, hw, y_cab + 0.15, z_hood + 0.2)
    for s in (-1, 1):
        word(p, US["words"]["fire"], "+x" if s > 0 else "-x", s * hw, (y_cab + y_back) / 2, z_hood - 0.27, 0.18, ink_for(paint))
    lightbar(p, y_cab + 0.70, z_roof, hw - 0.12, "fire")
    face_lamps(p, hw, y_nose, y_nose + 0.35, z_hood - 0.36, z_hood - 0.30, "fire")


def tanker(name, paint="red"):
    p = props_lib.Prop(name)
    low, _, stripe = US["fire_paint"][paint]
    hw, front, r = 1.22, -3.55, 0.54
    wheels(p, [front, 1.95, 3.30], 1.22, r, 0.32)
    work_cab(p, 1.18, -4.65, -3.0, -1.45, paint, r, front, 1.80, 2.78)
    fv.hexa(p, low, *[[(x, y, z) for x, z in ((-0.85, 1.22), (0.85, 1.22), (1.2, 1.55), (1.2, 2.45), (0.85, 2.80), (-0.85, 2.80),
                                             (-1.2, 2.45), (-1.2, 1.55))] for y in (-1.25, 4.45)])
    for s in (-1, 1):
        word(p, US["words"]["fire"], "+x" if s > 0 else "-x", s * 1.2, 0.4, 1.75, 0.45, ink_for(paint))
        span(p, stripe, s * 1.2, s * 1.215, -1.25, 4.45, 1.55, 1.68)
        for a, b in ((-1.25, 1.3), (3.95, 4.45)):
            span(p, low, s * 0.7, s * hw, a, b, 0.65, 1.22)
        compartment_lines(p, s, hw, [(-1.15, 0.0), (0.08, 1.2)], 0.70, 1.18)
        span(p, DARK, s * 0.9, s * hw, 1.30, 3.95, 1.14, 1.22)                                   # fenders
    fv._rod(p, "rubber_b", (-1.28, -1.0, 2.35), (-1.28, 3.8, 2.35), 0.2)                        # hard suction hose
    fv._rod(p, "rubber_b", (1.28, -1.0, 2.35), (1.28, 3.8, 2.35), 0.2)
    fv.disc(p, METAL, "y", (0, 4.47, 1.75), 0.22, 10, 1, deep=0.05)                             # dump valve
    span(p, METAL, -0.3, 0.3, 0.2, 0.8, 2.80, 2.86)                                             # fill hatch
    span(p, METAL, -hw, hw, 4.45, 4.75, 0.66, 0.78)
    rear_fire_lamps(p, 1.05, 4.45, 2.30, 1.40)
    return p


def brush(name, paint="red"):
    p = props_lib.Prop(name)
    low, _, stripe = US["fire_paint"][paint]
    front, rear, r = -2.05, 1.95, 0.48
    wheels(p, [front, rear], 1.18, r, 0.32, dual=(1,))
    work_cab(p, 1.02, -3.05, -1.70, 0.25, paint, r, front)
    for s in (-1, 1):
        for a, b, z in ((0.40, rear - 0.6, 0.66), (rear - 0.6, rear + 0.6, 1.06), (rear + 0.6, 3.25, 0.66)):
            span(p, low, s * 0.62, s * 1.17, a, b, z, 1.45)
        compartment_lines(p, s, 1.17, [(0.45, 1.30), (2.62, 3.20)], 0.72, 1.40)
    span(p, METAL, -1.17, 1.17, 0.40, 3.25, 1.45, 1.50)
    span(p, "enamel_white", -0.65, 0.65, 0.60, 2.20, 1.50, 2.20)                                 # the water tank
    span(p, DARK, -0.5, 0.1, 2.40, 2.95, 1.50, 1.92)                                             # pump
    fv.disc(p, "label_red", "x", (0.55, 2.7, 1.85), 0.3, 10, 1, deep=0.4)                        # hose reel
    for s in (-1, 1):                                                                            # brush guard
        fv._rod(p, DARK, (s * 0.8, -3.28, 0.6), (s * 0.8, -3.28, 1.55), 0.08)
    for z in (1.0, 1.52):
        fv._rod(p, DARK, (-1.0, -3.28, z), (1.0, -3.28, z), 0.08)
    for y in (0.45, 3.15):
        fv._rod(p, DARK, (-1.05, y, 1.5), (-1.05, y, 2.25), 0.05)
    fv._rod(p, DARK, (-1.05, 0.45, 2.25), (-1.05, 3.15, 2.25), 0.05)
    rear_fire_lamps(p, 1.15, 3.25, 1.34, 0.85)
    return p


def chief(name, paint="red"):
    p = props_lib.Prop(name)
    low, high, stripe = US["fire_paint"][paint]
    hw, front, rear, r = 1.01, -1.65, 1.40, 0.41
    wheels(p, [front, rear], 1.01, r, 0.28)
    nose(p, hw, -2.65, -1.20, 0.45, 1.30, low, (front, r))
    banded(p, hw, -1.20, 2.68, 0.42, 1.28, low, [(0.86, 1.02, stripe)], [(front, r), (rear, r)])
    screen_and_roof(p, hw, -1.20, -0.55, 2.66, 1.28, 1.92, high)
    for s in (-1, 1):
        for y in (0.15, 1.35):
            span(p, high, s * (hw - 0.075), s * (hw - 0.02), y, y + 0.10, 1.30, 1.88)
        word(p, US["words"]["fire"], "+x" if s > 0 else "-x", s * hw, -0.45, 1.06, 0.17, ink_for(paint))
        compartment_lines(p, s, hw, [(-0.95, 0.15), (0.22, 1.20)], 0.50, 1.26)
    mirrors(p, hw, -1.05, 1.40)
    lightbar(p, -0.20, 1.92, 0.72, "fire")
    face_lamps(p, hw, -2.65, -2.30, 0.92, 1.05, "fire")
    for s in (-1, 1):
        lamp(p, (s * 0.6, 2.705, 1.78), (0.22, 0.05, 0.08), "main", "fire")
    lamp(p, (0, 2.705, 1.78), (0.3, 0.05, 0.08), "rear_centre", "fire")
    return p


def classic(name, paint="red"):
    """An open-cab pumper of the 1950s with a rounded bonnet and fenders."""
    p = props_lib.Prop(name)
    low, _, stripe = US["fire_paint"][paint]
    front, rear, r = -2.45, 2.05, 0.50
    wheels(p, [front, rear], 1.13, r, 0.28)

    def hump(y, hw, top, base=0.85):
        k = hw * 0.55
        return [(-hw, y, base), (hw, y, base), (hw, y, top - 0.35), (k, y, top), (-k, y, top), (-hw, y, top - 0.35)]

    for a, b in (((-3.75, 0.45, 1.50), (-3.45, 0.66, 1.78)), ((-3.45, 0.66, 1.78), (-1.75, 0.78, 1.90))):
        fv.hexa(p, low, hump(*a), hump(*b))
    span(p, TRIM, -0.36, 0.36, -3.79, -3.75, 0.92, 1.42)
    for s in (-1, 1):
        for y, lo in ((front, 0.62), (rear, 0.62)):
            arc = [(y + (r + 0.13) * math.cos(math.radians(a)), r + (r + 0.13) * math.sin(math.radians(a))) for a in (165, 125, 90, 55, 15)]
            for (y0, z0), (y1, z1) in zip(arc, arc[1:]):
                fv.prism(p, low, [(y0, z0), (y1, z1), (y1, z1 + 0.12), (y0, z0 + 0.12)], s * 0.75, s * 1.18)
        fv.disc(p, "paint_white", "y", (s * 0.85, -3.02, 1.30), 0.14, 10, -1, deep=0.2)
        span(p, "wood_dark", s * 0.95, s * 1.18, -1.75, 1.35, 0.55, 0.62)                        # running board
        span(p, low, s * 0.98, s * 1.08, -1.75, -0.20, 0.85, 1.55)                              # open cab sides
        fv._rod(p, "gold", (s * 0.95, 3.3, 1.9), (s * 0.95, 3.3, 2.35), 0.04)
    span(p, low, -1.0, 1.0, -1.85, -1.72, 0.8, 1.92)
    end_window(p, -1, -1.86, -0.9, 0.9, 1.95, 2.35)
    fv._rod(p, TRIM, (-0.94, -1.82, 1.92), (-0.94, -1.82, 2.38), 0.05)
    fv._rod(p, TRIM, (0.94, -1.82, 1.92), (0.94, -1.82, 2.38), 0.05)
    fv._rod(p, TRIM, (-0.94, -1.82, 2.38), (0.94, -1.82, 2.38), 0.05)
    span(p, "leather_brown", -0.95, 0.95, -0.75, -0.25, 1.0, 1.40)                              # bench seat
    span(p, "leather_brown", -0.95, 0.95, -0.35, -0.20, 1.35, 1.85)
    span(p, "rubber_b", -1.0, 1.0, -1.75, -0.20, 0.72, 0.85)
    fv.disc(p, DARK, "y", (0.5, -1.1, 1.62), 0.26, 10, 1, deep=0.04)
    span(p, METAL, -0.95, 0.95, -0.20, 0.55, 0.8, 1.85)                                          # midship pump panel
    for s in (-1, 1):
        for y in (0.0, 0.33):
            fv.disc(p, "gold", "x", (s * 0.97, y, 1.25), 0.12, 8, s, deep=0.03)
        for a, b, z in ((0.55, rear - 0.6, 0.62), (rear - 0.6, rear + 0.6, 1.14), (rear + 0.6, 3.40, 0.62)):
            span(p, low, s * 0.70, s * 1.02, a, b, z, 1.75)
        span(p, stripe, s * 1.02, s * 1.028, 0.60, 3.35, 1.52, 1.58)
        word(p, US["words"]["fire"], "+x" if s > 0 else "-x", s * 1.028, 2.0, 1.18 if s > 0 else 1.18, 0.24, "gold")
    for x in (-0.36, 0.36):
        span(p, "hay", x - 0.32, x + 0.32, 0.65, 3.30, 1.30, 1.90)
    side_ladder(p, 1.10, -1, 0.5, 3.4, 1.92, 2.28)
    fv._rod(p, "rubber_b", (1.12, 0.5, 2.0), (1.12, 3.4, 2.0), 0.18)
    span(p, "wood_dark", -1.05, 1.05, 3.40, 3.75, 0.62, 0.70)                                   # tailboard
    span(p, TRIM, -1.05, 1.05, -3.95, -3.78, 0.62, 0.78)
    fv.disc(p, "gold", "y", (0.0, -1.95, 2.02), 0.13, 10, -1, deep=0.12)                        # bell
    for pos in ((0.0, -3.0, 2.02), (-0.92, -1.82, 2.50), (0.92, -1.82, 2.50)):
        lamp(p, pos, (0.2, 0.2, 0.18), "main", "fire")
    for s in (-1, 1):
        lamp(p, (s * 0.75, 3.43, 1.65), (0.16, 0.05, 0.16), "main", "fire")
    span(p, DARK, -0.05, 0.05, -3.05, -2.95, 1.86, 1.93)
    return p


SET = [
    ("Ambulance Type I", type_i), ("Ambulance Type II", type_ii), ("Ambulance Type III", type_iii), ("Ambulance 1970s", old_wagon),
    ("Pumper", pumper), ("Aerial ladder", aerial), ("Tanker", tanker), ("Brush truck", brush), ("Chief's SUV", chief),
    ("1950s pumper", classic),
]


# ----- sheets ----------------------------------------------------------------------------------------------------------------------
def material(name, rgb, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nodes = m.node_tree.nodes
    nodes.clear()
    out, glow = nodes.new("ShaderNodeOutputMaterial"), nodes.new("ShaderNodeEmission")
    glow.inputs["Color"].default_value = (*rgb, 1)
    glow.inputs["Strength"].default_value = strength
    m.node_tree.links.new(glow.outputs[0], out.inputs[0])
    return m


def build(fn, key, paint=None):
    prop = fn(f"FE_{key}", paint) if paint else fn(f"FE_{key}")
    lamps = LAMPS.get(prop.name, [])
    obj, coll = prop.finish()
    pts = [o.matrix_world @ Vector(c) for o in coll.all_objects if o.type == "MESH" for c in o.bound_box]
    size = [max(q[i] for q in pts) - min(q[i] for q in pts) for i in (1, 0, 2)]
    tris = 0
    for o in coll.all_objects:
        if o.type == "MESH":
            o.data.calc_loop_triangles()
            tris += len(o.data.loop_triangles)
    return obj, coll, lamps, size, tris


def move(coll, offset):
    for o in coll.all_objects:
        if o.parent is None:
            o.location += offset
    bpy.context.view_layer.update()


def farmer(offset, turn):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(ROOT / "site" / "models" / "GP_Farmer_01.glb"))
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        if o.parent is None:
            o.rotation_mode = "XYZ"
            o.rotation_euler.z += turn
            o.location += offset
        if o.animation_data:
            o.animation_data_clear()
    for o in new:
        if o.name.startswith("Icosphere"):
            o.hide_render = True
    bpy.context.view_layer.update()


def camera(direction, centre, width, res_x, res_y):
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    bpy.context.scene.collection.objects.link(cam)
    d = Vector(direction).normalized()
    cam.data.type, cam.data.ortho_scale = "ORTHO", width
    cam.location = centre + d * 80
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    scene = bpy.context.scene
    scene.camera = cam
    scene.render.resolution_x, scene.render.resolution_y = res_x, res_y
    return cam


def label(text, pos, rotation, size=0.5):
    curve = bpy.data.curves.new("label", "FONT")
    curve.body, curve.size, curve.align_x = text, size, "CENTER"
    o = bpy.data.objects.new("label", curve)
    o.location, o.rotation_euler = pos, rotation
    m = material("ink", (0.01, 0.01, 0.012), 1.0)
    m.diffuse_color = (0.02, 0.02, 0.02, 1)
    curve.materials.append(m)
    bpy.context.scene.collection.objects.link(o)


def workbench():
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    shading = scene.display.shading
    shading.light, shading.color_type = "STUDIO", "TEXTURE"
    shading.show_specular_highlight = False
    shading.background_type = "VIEWPORT"
    shading.background_color = (0.62, 0.66, 0.70)
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "Standard"
    world = bpy.data.worlds.new("day")
    world.color = (0.36, 0.40, 0.45)
    scene.view_settings.exposure = 0.45
    scene.world = world


def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    LAMPS.clear()


def sheet(path, entries, direction, columns, cell_w, cell_h, side, px_per_m=62):
    """entries: (title, builder, paint). Each in its own cell of one orthographic picture, the farmer beside its nose."""
    clear()
    d = Vector(direction).normalized()
    rot = (-d).to_track_quat("-Z", "Y")
    right, up = rot @ Vector((1, 0, 0)), rot @ Vector((0, 1, 0))
    rows = math.ceil(len(entries) / columns)
    facts = []
    for i, (title, fn, paint) in enumerate(entries):
        col, row = i % columns, i // columns
        at = right * (col * cell_w) - up * (row * cell_h)
        _, coll, _, size, tris = build(fn, str(i), paint)
        nose_y = min((o.matrix_world @ Vector(c)).y for o in coll.all_objects if o.type == "MESH" for c in o.bound_box)
        move(coll, at)
        farmer(at + Vector((-0.3 if side else -1.9, nose_y - 0.75, 0)), -math.pi / 2 if side else -math.radians(30))
        text = f"{title}   {size[0]:.1f} x {size[1]:.1f} x {size[2]:.1f} m   {tris} tris" if paint is None else title
        label(text, at - up * (0.95 if side else 1.95) + d * 8, rot.to_euler(), 0.42)
        facts.append((title, size, tris))
    centre = right * ((columns - 1) * cell_w / 2) - up * ((rows - 1) * cell_h / 2) + up * 1.3
    width, height = columns * cell_w, rows * cell_h
    camera(direction, centre, max(width, height), int(width * px_per_m), int(height * px_per_m))
    workbench()
    bpy.context.scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    return facts


def night(path, fn, direction, width):
    """The lamps lit: an emitting face over each lens and a small light in front of it."""
    clear()
    _, _, lamps, size, _ = build(fn, "night")
    colours = {"red": (1.0, 0.02, 0.01), "white": (0.85, 0.92, 1.0), "amber": (1.0, 0.36, 0.01)}
    glow = {k: material(f"lit_{k}", v, 5.0 if k != "white" else 3.0) for k, v in colours.items()}
    for pos, dims, colour in lamps:
        bpy.ops.mesh.primitive_cube_add(size=1, location=pos)
        cube = bpy.context.object
        cube.scale = [v + 0.015 for v in dims]
        cube.data.materials.append(glow[colour])
        light = bpy.data.lights.new("l", "POINT")
        light.color, light.energy, light.shadow_soft_size = colours[colour], 14, 0.08
        o = bpy.data.objects.new("l", light)
        out = Vector((pos[0], 0, 0)).normalized() if dims[0] <= dims[1] and abs(pos[0]) > 0.5 else Vector((0, 0, 0))
        if dims[1] < dims[0]:
            out = Vector((0, -1 if pos[1] < 0 else 1, 0))
        o.location = Vector(pos) + out * 0.2 + Vector((0, 0, 0.08 if out.length == 0 else 0))
        bpy.context.scene.collection.objects.link(o)
    bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, -0.002))
    road = bpy.data.materials.new("road")
    road.use_nodes = True
    bsdf = next(n for n in road.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (0.05, 0.05, 0.055, 1)
    bsdf.inputs["Roughness"].default_value = 0.8
    bpy.context.object.data.materials.append(road)
    scene = bpy.context.scene
    world = bpy.data.worlds.new("night")
    world.use_nodes = True
    back = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    back.inputs["Color"].default_value = (0.02, 0.028, 0.06, 1)
    back.inputs["Strength"].default_value = 0.6
    scene.world = world
    moon = bpy.data.lights.new("moon", "SUN")
    moon.color, moon.energy = (0.55, 0.65, 1.0), 0.25
    sun = bpy.data.objects.new("moon", moon)
    sun.rotation_euler = (math.radians(45), 0, math.radians(-25))
    scene.collection.objects.link(sun)
    camera(direction, Vector((0, 0, 1.4)), width, 1000, 640)
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 48
    scene.cycles.use_denoising = True
    scene.render.threads_mode, scene.render.threads = "FIXED", 4
    scene.view_settings.view_transform = "Standard"
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def main(only):
    OUT.mkdir(parents=True, exist_ok=True)
    entries = [(t, f, None) for t, f in SET]
    if "day" in only:
        facts = sheet(OUT / "sheet-three-quarter.png", entries, (-0.62, -1.0, 0.45), 2, 15.0, 6.6, False)
        for title, size, tris in facts:
            print(f"FACT {title}: {size[0]:.2f} x {size[1]:.2f} x {size[2]:.2f} m, {tris} tris")
        sheet(OUT / "sheet-side.png", entries, (-1.0, 0.0, 0.0), 2, 15.0, 5.0, True)
    if "paint" in only:
        paints = [(f"Type III, {k}", type_iii, k) for k in US["ambulance_paint"]]
        paints += [(f"Pumper, {k.replace('_', ' ')}", pumper, k) for k in US["fire_paint"]]
        sheet(OUT / "sheet-paints.png", paints, (-0.62, -1.0, 0.45), 4, 11.5, 7.2, False)
    if "night" in only:
        for key, fn, width in (("ambulance", type_iii, 9.5), ("engine", pumper, 12.0)):
            night(OUT / f"night-{key}-front.png", fn, (-0.75, -1.0, 0.42), width)
            night(OUT / f"night-{key}-rear.png", fn, (0.75, 1.0, 0.42), width)


if __name__ == "__main__":
    main(sys.argv[1:] or ["day", "paint", "night"])
