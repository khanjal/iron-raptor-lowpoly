"""The alien ship's helm consoles (docs/assets/briefs/ship-interior.md): SF_HelmClean_01, SF_HelmGrown_01 and SF_HelmSalvage_01, all with the
same controls, the same three screens and the same place to stand (Slot_Use).

The screens (Screen_Heading, Screen_Ship, Screen_Scan) and the status light (Lamp_Strip) are meshes of their own, for the game to light and
draw on; they do not move and are listed as `surfaces` in interactions.json.

    runpy.run_path(r"<repo>/art/scripts/ship_helm.py", run_name="__main__")
"""
import importlib
import math
import sys
from itertools import product
from math import cos, sin, radians, pi, tau
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "art" / "scripts"))

from mathutils import Vector

import common
import props_lib
import ship_interior_lib as lib
from ship_kit import chain
importlib.reload(common)
importlib.reload(props_lib)

rod = props_lib.rod
SHELL, TRIM, GLOW = "alien_dark", "alien_gold", "glow_cyan"


class Plane:
    """A sloped surface of the desk, addressed by u (along X), v (up the slope) and h (off the surface)."""

    def __init__(self, a, b):
        """A surface from (y, z) a to b, running along X."""
        self.o = Vector((0, a[0], a[1]))
        self.tilt = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        self.t = radians(self.tilt)

    def at(self, u, v, h=0.0):
        c, s = cos(self.t), sin(self.t)
        return self.o + Vector((u, v * c - h * s, v * s + h * c))

    def up(self):
        """The unit vector square to the surface."""
        return (0.0, -sin(self.t), cos(self.t))

    def box(self, p, color, u, v, h, size):
        p.box(color, tuple(self.at(u, v, h)), size, rot=(self.tilt, 0, 0))


DECK = Plane((-0.40, 0.860), (0.05, 0.935))
FACE = Plane((0.05, 0.935), (0.375, 1.080))
SCREENS = {"Screen_Heading": (0.0, 0.52), "Screen_Ship": (-0.53, 0.40), "Screen_Scan": (0.53, 0.40)}
DECK_V = 0.19


# the salvaged screens never match: (width, up the face, height, across)
SALVAGED = {"Screen_Heading": (0.46, 0.18, 0.28, 0.02), "Screen_Ship": (0.30, 0.16, 0.23, -0.55), "Screen_Scan": (0.42, 0.19, 0.24, 0.52)}


def _heading_picture(p, u, v):
    hoop_pts = [FACE.at(u + 0.085 * cos(tau * k / 12), v + 0.085 * sin(tau * k / 12), 0.013) for k in range(13)]
    for a, b in zip(hoop_pts, hoop_pts[1:]):
        rod(p, GLOW, tuple(a), tuple(b), 0.012, 0.004)
    rod(p, "glow_amber", tuple(FACE.at(u, v, 0.014)), tuple(FACE.at(u + 0.055, v + 0.055, 0.014)), 0.016, 0.004)
    for s in (-1, 1):
        FACE.box(p, GLOW, u + s * 0.17, v, 0.013, (0.09, 0.012, 0.004))


def _ship_picture(p, u, v):
    """The height bar and the three gear legs."""
    for k in range(4):
        FACE.box(p, "glow_green", u - 0.09, v - 0.075 + 0.045 * k, 0.013, (0.05, 0.028, 0.004))
    FACE.box(p, GLOW, u + 0.06, v + 0.03, 0.013, (0.09, 0.03, 0.004))
    for dx in (-0.04, 0.0, 0.04):
        FACE.box(p, GLOW, u + 0.06 + dx, v - 0.02, 0.013, (0.012, 0.055, 0.004))


def _scan_picture(p, u, v):
    """The scanner's sweep."""
    for r in (0.04, 0.085):
        for k in range(10):
            a = pi * k / 9
            FACE.box(p, "glow_green", u + r * cos(a), v - 0.06 + r * sin(a), 0.013, (0.018, 0.018, 0.004))
    for du, dv in ((0.11, 0.05), (-0.1, -0.02)):
        FACE.box(p, "glow_red", u + du, v + dv, 0.013, (0.024, 0.024, 0.004))


PICTURES = {"Screen_Heading": _heading_picture, "Screen_Ship": _ship_picture, "Screen_Scan": _scan_picture}


def screens(p, frame, salvage=False):
    for name, (u, w) in SCREENS.items():
        v, d = 0.18, 0.27
        if salvage:
            w, v, d, u = SALVAGED[name]
        FACE.box(p, frame, u, v, 0.000, (w + 0.04, d + 0.04, 0.012))
        with lib.surface(p, name):
            FACE.box(p, "screen", u, v, 0.008, (w, d, 0.008))
            PICTURES[name](p, u, v)


def controls(p, style):
    knob = {"clean": TRIM, "grown": "horn_cream", "salvage": "metal_galv"}[style]
    well = {"clean": SHELL, "grown": "shadow", "salvage": "black"}[style]
    D = DECK
    t = D.tilt

    def seat(u, w, d):
        D.box(p, well, u, DECK_V, 0.004, (w, d, 0.012))

    # landing gear: a rocker behind a three-leg mark
    seat(-0.64, 0.14, 0.20)
    for dx in (-0.03, 0.0, 0.03):
        D.box(p, GLOW, -0.64 + dx, 0.055, 0.004, (0.012, 0.045, 0.006))
    with p.part("Control_Gear", pivot=tuple(D.at(-0.64, DECK_V, 0.0)), axis="x", limit=40):
        rod(p, "metal_dark", tuple(D.at(-0.64, DECK_V, 0.005)), tuple(D.at(-0.64, DECK_V + 0.03, 0.085)), 0.028)
        D.box(p, "hi_vis", -0.64, DECK_V + 0.035, 0.095, (0.09, 0.045, 0.035))
    # height: a long throttle
    seat(-0.40, 0.11, 0.28)
    with p.part("Control_Height", pivot=tuple(D.at(-0.40, DECK_V, 0.0)), axis="x", limit=-50):
        for s in (-1, 1):
            rod(p, "metal_dark", tuple(D.at(-0.40 + s * 0.028, DECK_V, 0.004)), tuple(D.at(-0.40 + s * 0.028, DECK_V - 0.02, 0.13)), 0.014)
        rod(p, knob, tuple(D.at(-0.458, DECK_V - 0.02, 0.135)), tuple(D.at(-0.342, DECK_V - 0.02, 0.135)), 0.04)
    # heading: a palm orb in a ring
    c = D.at(0.0, DECK_V, 0.008)
    with lib.turned(p, c, t):
        lib.hoop(p, knob, 0.105, 0.135, c.z - 0.028, c.z + 0.022, 12, 0, (c.x, c.y))
    with p.part("Control_Heading", pivot=tuple(c), kind="spin", axis=D.up(), limit=360), lib.turned(p, c, t):
        props_lib.ball(p, "glow_violet" if style == "grown" else GLOW, (c.x, c.y, c.z + 0.012), 0.088, n=10, squash=0.85, rings=4)
    for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        D.box(p, knob, dx * 0.175, DECK_V + dy * 0.155, 0.004, (0.03, 0.03, 0.008))
    # scanner: a turning dial
    s = D.at(0.30, DECK_V, 0.0)
    with lib.turned(p, s, t):
        lib.hoop(p, well, 0.062, 0.082, s.z - 0.014, s.z + 0.012, 10, 0, (s.x, s.y))
    with p.part("Control_Scanner", pivot=tuple(s), kind="spin", axis=D.up(), limit=360):
        p.cyl(knob, tuple(D.at(0.30, DECK_V, 0.030)), 0.058, 0.05, n=10, rot=(t, 0, 0))
        D.box(p, "glow_green", 0.30, DECK_V + 0.022, 0.058, (0.016, 0.062, 0.012))
    # beam: a button under a guard
    seat(0.48, 0.13, 0.15)
    with p.part("Control_Beam", pivot=tuple(D.at(0.48, DECK_V, 0.0)), kind="slide", axis="z", limit=-0.01):
        p.cyl("glow_green", tuple(D.at(0.48, DECK_V, 0.028)), 0.040, 0.04, n=10, rot=(t, 0, 0))
    for sx in (-1, 1):
        a, m, b = D.at(0.48 + sx * 0.056, DECK_V - 0.07, 0.006), D.at(0.48 + sx * 0.056, DECK_V, 0.085), D.at(0.48 + sx * 0.056, DECK_V + 0.07, 0.006)
        rod(p, "hi_vis", tuple(a), tuple(m), 0.016)
        rod(p, "hi_vis", tuple(m), tuple(b), 0.016)
    # power: the big red lever
    seat(0.66, 0.11, 0.26)
    with p.part("Control_Power", pivot=tuple(D.at(0.66, DECK_V, 0.0)), axis="x", limit=70):
        rod(p, "metal_galv", tuple(D.at(0.66, DECK_V, 0.004)), tuple(D.at(0.66, DECK_V + 0.075, 0.125)), 0.028)
        props_lib.ball(p, "glow_red", tuple(D.at(0.66, DECK_V + 0.08, 0.135)), 0.038, n=8, rings=3)


PROFILE = [(-0.40, 0.860), (0.05, 0.935), (0.375, 1.080), (0.400, 1.040), (0.300, 0.840), (-0.02, 0.760), (-0.34, 0.780), (-0.40, 0.820)]
USE = (0.0, -0.62, 0.0)


def body_loft(p, color, stations, profile=None):
    profile = profile or PROFILE
    cy = sum(y for y, z in profile) / len(profile)
    cz = sum(z for y, z in profile) / len(profile)
    lib.loft(p, color, [[(x, cy + (y - cy) * k, cz + (z - cz) * k) for y, z in profile] for x, k in stations])


def console_clean(name="SF_HelmClean_01"):
    p = props_lib.Prop(name)
    body_loft(p, "alien_grey", [(-0.80, 0.72), (-0.77, 0.95), (-0.72, 1.0), (0.72, 1.0), (0.77, 0.95), (0.80, 0.72)])
    DECK.box(p, SHELL, 0.0, 0.205, -0.004, (1.50, 0.39, 0.012))
    for sx in (-1, 1):
        rings = []
        for z, x, y, w, d in ((0.0, 0.56, 0.02, 0.34, 0.66), (0.05, 0.55, 0.03, 0.24, 0.52), (0.30, 0.50, 0.08, 0.13, 0.26), (0.55, 0.50, 0.07, 0.14, 0.28), (0.79, 0.58, 0.05, 0.26, 0.52)):
            rings.append([(sx * x + w / 2 * cos(tau * k / 10), y + d / 2 * sin(tau * k / 10), z) for k in range(10)])
        lib.loft(p, "alien_grey", rings)
        lib.hoop(p, TRIM, 0.05, 0.078, 0.34, 0.37, 10, 0, (sx * 0.50, 0.08))
    p.box("alien_grey", (0, 0.20, 0.79), (1.0, 0.08, 0.09))
    rod(p, TRIM, (-0.73, -0.394, 0.842), (0.73, -0.394, 0.842), 0.018)
    with lib.surface(p, "Lamp_Strip"):
        rod(p, GLOW, (-0.62, -0.352, 0.786), (0.62, -0.352, 0.786), 0.016)
    screens(p, SHELL)
    controls(p, "clean")
    p.slot("Use", USE, (0.6, 0.45, 2.1))
    return p


GROWN_PROFILE = [(-0.40, 0.860), (0.05, 0.935), (0.375, 1.080), (0.400, 1.040), (0.300, 0.850), (-0.02, 0.750), (-0.397, 0.755)]


def resin_cell(p, x, z, r, color):
    """A hexagonal cell let into the front: a bone rim standing 5 mm out, the glowing resin 3 mm back inside it."""
    def hexa(rr, y):
        return [Vector((x + rr * cos(tau * k / 6), y, z + rr * sin(tau * k / 6))) for k in range(6)]
    out, inn = hexa(r, -0.403), hexa(r * 0.72, -0.403)
    for k in range(6):
        quad = [out[k], out[(k + 1) % 6], inn[(k + 1) % 6], inn[k]]
        lib.loft(p, "horn_cream", [quad, [q + Vector((0, 0.03, 0)) for q in quad]])
    with lib.surface(p, "Lamp_Strip"):
        lib.loft(p, color, [hexa(r * 0.74, -0.400), hexa(r * 0.74, -0.390)])


def _grown_leg(p, sx, front):
    """One bone leg with its branches: the front ones into ribs under the deck, the back ones up behind it."""
    y = front * 0.30
    knee = (sx * 0.56, front * 0.13, 0.56)
    lib.horn(p, "horn_cream", [(sx * 0.70, y, 0.045), (sx * 0.64, y * 0.82, 0.13), (sx * 0.52, front * 0.15, 0.34), knee], [0.12, 0.085, 0.07, 0.095])
    lib.disc(p, "horn_cream", 0.085, 0.0, 0.05, 8, 0, (sx * 0.70, y))
    if front < 0:                                   # front legs branch into the ribs under the deck and round the ends
        branches = (([knee, (sx * 0.70, -0.24, 0.68), (sx * 0.765, -0.345, 0.775), (sx * 0.735, -0.385, 0.865)], (0.085, 0.065, 0.048, 0.022)),
                    ([knee, (sx * 0.44, -0.24, 0.69), (sx * 0.36, -0.33, 0.752), (sx * 0.33, -0.372, 0.772)], (0.075, 0.055, 0.040, 0.024)),
                    ([knee, (sx * 0.34, -0.06, 0.66), (sx * 0.12, -0.16, 0.730), (sx * 0.05, -0.30, 0.760)], (0.065, 0.048, 0.040, 0.026)))
    else:
        branches = (([knee, (sx * 0.70, 0.24, 0.70), (sx * 0.765, 0.350, 0.87), (sx * 0.730, 0.375, 1.055)], (0.085, 0.065, 0.045, 0.020)),
                    ([knee, (sx * 0.38, 0.22, 0.70), (sx * 0.22, 0.28, 0.84)], (0.075, 0.055, 0.035)))
    for pts, w in branches:
        lib.horn(p, "horn_cream", pts, w)


def console_grown(name="SF_HelmGrown_01"):
    p = props_lib.Prop(name)
    body_loft(p, "alien_violet", [(-0.73, 0.90), (-0.62, 0.99), (0.62, 0.99), (0.73, 0.90)], GROWN_PROFILE)
    DECK.box(p, "shadow", 0.0, 0.205, -0.006, (1.40, 0.38, 0.014))
    for sx, front in product((-1, 1), repeat=2):
        _grown_leg(p, sx, front)
    for x, z, r, c in ((-0.56, 0.808, 0.034, "glow_amber"), (-0.475, 0.806, 0.046, "alien_green"), (-0.20, 0.806, 0.046, "alien_green"), (-0.115, 0.800, 0.034, "glow_amber"),
                       (0.0, 0.808, 0.030, "alien_green"), (0.14, 0.806, 0.046, "glow_amber"), (0.225, 0.814, 0.032, "alien_green"), (0.50, 0.806, 0.046, "alien_green"), (0.585, 0.800, 0.032, "glow_amber")):
        resin_cell(p, x, z, r, c)
    screens(p, "shadow")
    controls(p, "grown")
    p.slot("Use", USE, (0.6, 0.45, 2.1))
    return p


def _patched_deck(p):
    """Plates of five kinds bolted side by side."""
    for x0, x1, col, lift in ((-0.80, -0.51, "rust", 0.004), (-0.52, -0.21, "office_grey", -0.002), (-0.22, 0.20, "metal_galv", 0.002),
                              (0.19, 0.585, "tractor_green", -0.001), (0.575, 0.80, "office_dark", 0.006)):
        DECK.box(p, col, (x0 + x1) / 2, 0.215, lift - 0.006, (x1 - x0, 0.43, 0.016))
        for u, v in product((x0 + 0.03, x1 - 0.03), (0.03, 0.39)):
            DECK.box(p, "black", u, v, lift + 0.003, (0.016, 0.016, 0.008))


def _spare_switches(p):
    """Mismatched switches along the back of the deck."""
    for k, (u, col, h) in enumerate(((-0.27, "glow_red", 0.035), (-0.215, "paint_white", 0.055), (-0.165, "black", 0.02),
                                     (0.165, "gold", 0.04), (0.215, "glow_green", 0.018), (0.262, "cloth_red", 0.05))):
        DECK.box(p, "black", u, 0.355, 0.004, (0.036, 0.05, 0.016))
        DECK.box(p, col, u, 0.355 + (0.01 if k % 2 else -0.01), 0.012 + h / 2, (0.018, 0.018, h))


def console_salvage(name="SF_HelmSalvage_01"):
    p = props_lib.Prop(name)
    body_loft(p, "metal_dark", [(-0.76, 0.93), (0.76, 0.93)])
    _patched_deck(p)
    for x0, x1, z0, col in ((-0.74, -0.30, 0.775, "paint_yellow"), (-0.29, 0.16, 0.768, "office_grey"), (0.20, 0.72, 0.782, "rust_dark")):
        p.box(col, ((x0 + x1) / 2, -0.392, z0 + 0.035), (x1 - x0, 0.03, 0.09))
    for k in range(5):
        p.box("black", (-0.68 + k * 0.085, -0.409, 0.81), (0.03, 0.006, 0.075), rot=(0, 30, 0))
    with lib.surface(p, "Lamp_Strip"):
        for k, col in enumerate(("glow_amber", "glow_red", "glow_green", "glow_amber")):
            p.box(col, (0.30 + k * 0.07, -0.412, 0.818), (0.035, 0.014, 0.035 if k != 1 else 0.022))
    for x in (-0.66, -0.56):
        rod(p, "metal_galv", (x, -0.28, 0.045), (x + 0.06, -0.05, 0.80), 0.055)
        rod(p, "metal_galv", (x, 0.30, 0.045), (x + 0.06, 0.05, 0.80), 0.055)
    p.box("metal_dark", (-0.575, 0.01, 0.30), (0.17, 0.40, 0.035))
    for y in (-0.28, 0.30):
        p.box("black", (-0.61, y, 0.028), (0.25, 0.15, 0.056))
    p.box("tractor_green", (0.52, 0.04, 0.28), (0.40, 0.46, 0.44))
    for y in (-0.16, 0.24):
        p.box("black", (0.52, y, 0.032), (0.46, 0.12, 0.064))
    p.box("office_dark", (0.52, -0.195, 0.27), (0.32, 0.016, 0.34))
    for z in (0.20, 0.27, 0.34):
        p.box("black", (0.52, -0.206, z), (0.22, 0.010, 0.025))
    p.box("metal_dark", (0.52, 0.05, 0.64), (0.14, 0.14, 0.30))
    for col, pts, w in (("black", [(-0.56, 0.20, 0.80), (-0.45, 0.26, 0.50), (-0.10, 0.28, 0.34), (0.20, 0.26, 0.40), (0.40, 0.20, 0.42)], 0.028),
                        ("barn_red", [(-0.30, 0.22, 0.82), (-0.12, 0.30, 0.58), (0.15, 0.30, 0.62), (0.40, 0.22, 0.48)], 0.018),
                        ("paint_yellow", [(0.10, 0.20, 0.80), (0.22, 0.24, 0.55), (0.36, 0.16, 0.45)], 0.018)):
        chain(p, col, pts, w)
    _spare_switches(p)
    screens(p, "rust_dark", salvage=True)
    FACE.box(p, "paint_yellow", -0.335, 0.30, 0.004, (0.09, 0.05, 0.012))
    controls(p, "salvage")
    p.slot("Use", USE, (0.6, 0.45, 2.1))
    return p


BUILDERS = (console_clean, console_grown, console_salvage)


def run():
    for build in BUILDERS:
        prop = build()
        obj, coll = prop.finish()
        lib.unlist(prop.name)
        print(common.stats(obj))
        common.export_fbx(coll, f"Assets/Art/Global/SciFi/{prop.name}.fbx")
    props_lib.write_interactions()


if __name__ == "__main__":
    run()
