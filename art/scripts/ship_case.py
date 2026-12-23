"""The alien ship's trophy cases (docs/assets/briefs/ship-interior.md), in four styles:

SF_TrophyCase<Style>_01..03   one, two or three rings of six niches that each turn on the case's axis, a place of honor on top
SF_TrophyStand<Style>_01      one tall place instead of the rings (Slot_Tall, up to 1 m high and 0.55 across) with a lamp over it
SF_TrophyCarousel<Style>_01   three rings behind a cover that hides the back, so the game can swap what stands in a niche out of sight

Every niche is a slot (Slot_<ring>_<niche>) that rides on its ring and has a lamp of its own (Lamp_Niche_<ring>_<niche>; Lamp_Top is the
place of honor's),  the place of honor is Slot_Top, and Slot_Plaque marks the blank plaque.
The carousel's entry in interactions.json lists the ring turns at which each niche is out of sight.

    runpy.run_path(r"<repo>/art/scripts/ship_case.py", run_name="__main__")
"""
import importlib
import sys
from contextlib import contextmanager
from math import cos, pi, sin, radians
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "art" / "scripts"))

import bmesh
from mathutils import Vector

import common
import props_lib
import ship_interior_lib as lib
importlib.reload(common)
importlib.reload(props_lib)

#              shell          trim          glow          inside         accent
STYLES = {"Royal":   ("alien_dark", "alien_gold", "glow_cyan", "alien_violet", "alien_gold"),
          "Clean":   ("alien_grey", "alien_grey", "glow_cyan", "alien_dark", "alien_gold"),
          "Grown":   ("alien_violet", "horn_cream", "glow_amber", "shadow", "horn_cream"),
          "Salvage": ("metal_dark", "metal_galv", "glow_amber", "office_grey", "rust")}
# the widths of a post from its foot to its head, by style
POSTS = {"Royal": (0.050, 0.026, 0.016, 0.026, 0.050), "Clean": (0.022,) * 5,
         "Grown": (0.056, 0.022, 0.040, 0.018, 0.046), "Salvage": (0.030,) * 5}
SALVAGE_WALLS = ("office_grey", "rust", "tractor_green", "office_dark", "rust_dark", "metal_galv")
SALVAGE_POSTS = ("metal_galv", "rust", "metal_galv", "office_dark", "rust_dark", "metal_galv")

NICHES = 6
BASE_H = 0.38
RING_H = 0.45
CAR_PITCH = 0.456                  # the carousel's rings keep a hair of air between them
CASE_R, CAR_R = 0.50, 0.468        # nothing below the place of honor reaches past CASE_R: crew walk by carrying boxes
SLOT_R = 0.315
HOOD_HALF = 95.0                   # the cover: degrees either side of straight back
HOOD_IN, HOOD_OUT = CAR_R + 0.020, CAR_R + 0.029
pol = lib.pol


@contextmanager
def placed(p, z=0.0, scale=1.0):
    """Everything added inside is widened by `scale` (x and y) and lifted by z."""
    parts = p._cur["parts"] if p._cur is not None else p.parts
    before = {colour: len(bm.verts) for colour, bm in parts.items()}
    try:
        yield
    finally:
        for colour, bm in parts.items():
            bm.verts.ensure_lookup_table()
            for v in bm.verts[before.get(colour, 0):]:
                v.co = Vector((v.co.x * scale, v.co.y * scale, v.co.z + z))


def bar(p, color, a, rin, rout, w, z0, z1):
    """A radial box at azimuth a from radius rin to rout, w wide."""
    p.box(color, tuple(pol(a, (rin + rout) / 2, (z0 + z1) / 2)), (rout - rin, w, z1 - z0), rot=(0, 0, a))


def gem(p, color, c, r, rz):
    c = Vector(c)
    mid = [c + Vector((r, 0, 0)), c + Vector((0, r, 0)), c - Vector((r, 0, 0)), c - Vector((0, r, 0))]
    for i in range(4):
        a, b = mid[i], mid[(i + 1) % 4]
        for tip in (c + Vector((0, 0, rz)), c - Vector((0, 0, rz))):
            p.poly(color, [a, b, tip], away_from=c)


# ===== the rings ====================================================================================================

def _post(p, style, k, a, radius, top, h):
    """The post between two niches, with what the style puts on it."""
    _, trim, _, _, _ = STYLES[style]
    rad, tan = pol(a, 1), pol(a + 90, 1)
    rings = []
    for z, w, r in zip((0.03, h * 0.26, h * 0.55, h * 0.82, top + 0.001), POSTS[style], (0.022, 0.024, 0.028, 0.024, 0.022)):
        c = rad * (radius - r) + Vector((0, 0, z))
        rings.append([c + rad * (sx * 0.015) + tan * (sy * w / 2) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    lib.loft(p, SALVAGE_POSTS[k] if style == "Salvage" else trim, rings)
    if style == "Salvage":
        bar(p, "paint_yellow" if k % 2 else "metal_dark", a, radius - 0.05, radius - 0.006, 0.07, 0.03, 0.075)
        bar(p, "black", a, radius - 0.009, radius - 0.001, 0.016, 0.044, 0.060)
    if style == "Grown":
        gem(p, "alien_green" if k % 2 else "glow_amber", rad * (radius - 0.018) + Vector((0, 0, h * 0.55)), 0.016, 0.030)
    if style in ("Royal", "Grown"):                       # pointed arches
        for sign in (-1, 1):
            foot = rad * (radius - 0.05)
            tri = [foot + Vector((0, 0, top)), foot + pol(a + sign * 90, 0.085, top), foot + Vector((0, 0, top - 0.11))]
            lib.loft(p, trim, [tri, [q + rad * 0.014 for q in tri]])


def ring(p, style, radius, height, closed=False, signs=False):
    """A ring of six niches standing on z = 0, on round plates."""
    shell, trim, glow, inside, accent = STYLES[style]
    core, sides = 0.11, 24
    lib.disc(p, shell, radius, 0.0, 0.02, sides, -90)
    lib.hoop(p, accent, radius - 0.03, radius - 0.004, 0.02, 0.032, sides, -90)
    lib.disc(p, inside, radius - 0.03, 0.02, 0.032, sides, -90)
    top = height - (0.014 if closed else 0.0)
    if closed:
        lib.disc(p, shell, radius, top, height, sides, -90)
    lib.disc(p, inside, core, 0.03, top + 0.001, NICHES, -90 + 180 / NICHES)
    for k in range(NICHES):
        a = -90 + 180 / NICHES + k * 360 / NICHES
        bar(p, SALVAGE_WALLS[k] if style == "Salvage" else inside, a, core * 0.9, radius - 0.035, 0.016, 0.03, top + 0.001)
        _post(p, style, k, a, radius, top, height)
        c = -90 + k * 360 / NICHES
        at = pol(c, SLOT_R)
        lib.disc(p, shell, 0.075, 0.030, 0.034, 10, c, (at.x, at.y))
        lib.hoop(p, glow, 0.075, 0.092, 0.030, 0.037, 10, c, (at.x, at.y))
        core_a = core * cos(pi / NICHES)
        bar(p, trim, c, core_a - 0.004, core_a + 0.042, 0.055, top - 0.05, top - 0.035)
        if signs:
            bar(p, "horn_cream", c, radius - 0.022, radius - 0.009, 0.14, 0.003, 0.029)


# ===== the fixed pieces =============================================================================================

def base(p, style):
    """The claw-footed foot with the plaque, up to BASE_H."""
    shell, trim, glow, _, _ = STYLES[style]
    widen = CASE_R / 0.45
    ph = -90 + 180 / 7
    with placed(p, scale=widen):
        lib.disc(p, shell, 0.43, 0.0, 0.035, 14)
        props_lib.lathe(p, shell, [(0.035, 0.385), (0.10, 0.33), (0.21, 0.30), (0.30, 0.36), (0.34, 0.42)], n=14)
        lib.hoop(p, glow, 0.295, 0.318, 0.19, 0.225, 14)
        lib.disc(p, shell, 0.446, 0.335, 0.362, 7, ph)
        for k in range(7):
            a = ph + k * 360 / 7
            lib.horn(p, trim, [pol(a, 0.42, 0.019), pol(a, 0.36, 0.09), pol(a, 0.32, 0.21), pol(a, 0.37, 0.30), pol(a, 0.425, 0.345)],
                 [0.05, 0.035, 0.022, 0.035, 0.035])
        lib.disc(p, trim, 0.11, 0.36, BASE_H, 12)                       # the bearing the rings turn on
        p.box(shell, (0, -0.325, 0.135), (0.24, 0.09, 0.10))
        p.box(trim, (0, -0.372, 0.135), (0.26, 0.012, 0.12))
        p.box("screen", (0, -0.381, 0.135), (0.22, 0.008, 0.08))
    p.slot("Plaque", (0, -0.385 * widen, 0.135), (0.22 * widen, 0.002, 0.08))


def honor(p, style, z, radius=CASE_R, sides=24, phase=None):
    """The place of honor: a lit disk that turns by itself between three horns."""
    shell, trim, _, inside, accent = STYLES[style]
    phase = -90 + 180 / sides if phase is None else phase
    with placed(p, z):
        lib.disc(p, shell, radius, 0.0, 0.028, sides, phase)
        lib.hoop(p, accent, radius - 0.03, radius - 0.004, 0.028, 0.040, sides, phase)
        props_lib.lathe(p, shell, [(0.028, 0.30), (0.052, 0.19)], n=14)
        for a in (90, 25, 155):
            lib.horn(p, trim, [pol(a, radius - 0.06, 0.035), pol(a, radius - 0.02, 0.14), pol(a, radius - 0.06, 0.27), pol(a, 0.29, 0.37),
                           pol(a, 0.235, 0.39)], [0.06, 0.05, 0.036, 0.022, 0.008])
            gem(p, "glow_violet", pol(a, radius - 0.043, 0.19), 0.022, 0.042)
    with lib.surface(p, "Lamp_Top", pivot=(0, 0, z + 0.056)):
        lib.hoop(p, "glow_white", 0.165, 0.200, z + 0.051, z + 0.062, 14)
    with p.part("Honor", pivot=(0, 0, z + 0.052), kind="spin", axis="z", limit=360), placed(p, z):
        lib.disc(p, trim, 0.155, 0.052, 0.068, 14)
        lib.disc(p, inside, 0.125, 0.066, 0.072, 14)
    p.slot("Top", (0, 0, z + 0.072), (0.40, 0.40, 0.40), part="Honor")
    p.emit("light", "Top", pos=(0, 0, z + 0.06), colour="cool", range=1.5)


def neck(p, style, z, length):
    """Stands in for the rings not there yet, so the place of honor stays at one height."""
    shell, trim, glow, inside, _ = STYLES[style]
    with placed(p, z, 1.1):
        lib.disc(p, shell, 0.30, 0.0, 0.03, 14)
        lib.disc(p, shell, 0.30, length - 0.03, length, 14)
        lib.hoop(p, trim, 0.30, 0.33, 0.0, 0.018, 14)
        lib.hoop(p, trim, 0.30, 0.33, length - 0.018, length, 14)
        props_lib.lathe(p, inside, [(0.02, 0.10), (length * 0.5, 0.045), (length - 0.02, 0.10)], n=8)
        lib.hoop(p, glow, 0.042, 0.068, length * 0.5 - 0.02, length * 0.5 + 0.02, 8)
        for k in range(3):
            a0 = 90 + k * 120
            pts = [pol(a0 + 70 * t, 0.29 - 0.15 * sin(pi * t), 0.012 + (length - 0.024) * t) for t in (0, 0.2, 0.4, 0.6, 0.8, 1.0)]
            lib.horn(p, trim, pts, [0.06, 0.038, 0.028, 0.028, 0.038, 0.06])


# ===== the cover ====================================================================================================

PANELS = 5
EDGE = (0.0, 0.08, 0.5, 0.92, 1.0)
# where the cover's facets break across a panel, for the styles that need other breaks than EDGE
COLUMNS = {"Grown": (0.0, 0.08, 0.22, 0.36, 0.45, 0.5, 0.55, 0.64, 0.78, 0.92, 1.0)}
LINE = 0.016                       # the clean cover's one inlaid line, as a share of a ring's height either side of its middle
PLATES = ("metal_dark", "rust", "office_grey", "metal_galv", "tractor_green", "rust_dark")


def _cell(style, panel, row, i, j, half):
    """The colour of one triangle of a panel of the cover: cell (i, j) of its 4 x 4, `half` 1 for the triangle toward the panel's middle."""
    shell, _, _, inside, accent = STYLES[style]
    border = i in (0, 3) or j in (0, 3)
    if style == "Royal":                                                          # a gold diamond in a violet frame
        if border:
            return inside
        return accent if half else shell
    plate = PLATES[(panel * 2 + row * 3 + (j > 1)) % len(PLATES)]                  # salvage: two plates a panel, never matched
    if border and j == 0 and panel % 2 == 0:
        return "paint_yellow"
    return "black" if border and i != 0 and j == 3 else plate


def _rib_bands(u):
    """[(height, color of what lies below it)] up one column of the grown cover at u across a panel, as shares of a ring's height."""
    shell, trim, glow, inside, _ = STYLES["Grown"]
    out = abs(2 * u - 1)                                   # 0 on the spine, 1 at the panel's edge
    spine = out < 0.12
    bands = []
    for k in range(2):
        mid = 0.34 + k / 2 if spine else 0.34 + k / 2 - 0.23 * out ** 2          # a rib leaves the spine and droops
        half = 0.13 if spine else 0.085 * (1 - 0.85 * out ** 2)                   # and tapers (the spine's joint is thickest)
        bands += [(mid - half - 0.07, glow if spine else shell), (mid - half, shell if spine else inside), (mid + half, trim)]
    return bands + [(1.0, glow if spine else shell)]


def _fill_column(p, at, facing, sides, bands):
    """One column of a panel, filled band by band between the heights on its two sides."""
    u0, u1 = sides
    low = [0.0, 0.0]
    for (v0, color), (v1, _) in zip(*bands):
        high = [min(max(v0, low[0]), 1.0), min(max(v1, low[1]), 1.0)]
        pts = []
        for u, v in ((u0, low[0]), (u1, low[1]), (u1, high[1]), (u0, high[0])):
            point = at(u, v)
            if not any((point - other).length < 1e-6 for other in pts):
                pts.append(point)
        if len(pts) > 2:
            p.poly(color, pts, facing=facing)
        low = high


def _rib_panel(p, at, facing):
    """The grown cover: a jointed spine down the middle of a panel with tapering ribs drooping from it, the same left and right."""
    cols = COLUMNS["Grown"]
    for u0, u1 in zip(cols, cols[1:]):
        middle = (u0 + u1) / 2
        if 0.45 <= middle <= 0.55:                         # the spine's facet is straight across
            left = right = _rib_bands(0.5)
        else:                                              # ribs run out from the spine's edge
            left, right = _rib_bands(u0), _rib_bands(u1)
        _fill_column(p, at, facing(middle), (u0, u1), (left, right))


def _plain_panel(p, at, facing, inlaid):
    """The clean cover: plain, with one fine line of light around it on the middle ring."""
    shell, _, glow, _, _ = STYLES["Clean"]
    cuts = [(0.0, 1.0, shell)]
    if inlaid:
        cuts = [(0.0, 0.5 - LINE, shell), (0.5 - LINE, 0.5 + LINE, glow), (0.5 + LINE, 1.0, shell)]
    for u0, u1 in zip(EDGE, EDGE[1:]):
        for v0, v1, color in cuts:
            p.poly(color, [at(u0, v0), at(u1, v0), at(u1, v1), at(u0, v1)], facing=facing((u0 + u1) / 2))


def _panel(p, style, panel, row, z0, z1):
    """One panel of the cover's outer face: the pattern is colour in the surface."""
    a0 = 90 - HOOD_HALF + panel * 2 * HOOD_HALF / PANELS
    wide = 2 * HOOD_HALF / PANELS

    def at(u, v):
        return pol(a0 + u * wide, HOOD_OUT, z0 + v * (z1 - z0))

    def facing(u):
        return tuple(pol(a0 + u * wide, 1))
    if style == "Grown":
        _rib_panel(p, at, facing)
        return
    if style == "Clean":
        _plain_panel(p, at, facing, row == 1)
        return
    for i in range(4):
        for j in range(4):
            u0, u1, v0, v1 = EDGE[i], EDGE[i + 1], EDGE[j], EDGE[j + 1]
            corners = [at(u0, v0), at(u1, v0), at(u1, v1), at(u0, v1)]
            # split so the half nearer the panel's middle is one triangle: the four of them make a diamond
            inner = {(1, 1): 2, (2, 1): 3, (2, 2): 0, (1, 2): 1}.get((i, j))
            if inner is None:
                p.poly(_cell(style, panel, row, i, j, 0), corners, facing=facing((u0 + u1) / 2))
                continue
            order = [corners[(inner + k) % 4] for k in range(4)]
            for half, tri in ((1, order[:2] + [order[3]]), (0, order[1:])):
                p.poly(_cell(style, panel, row, i, j, half), tri, facing=facing((u0 + u1) / 2))


def cover(p, style, rings):
    """The static back of the carousel, from the base to the place of honor."""
    shell, trim, _, _, _ = STYLES[style]
    top = rings * CAR_PITCH + 0.002
    foot = -0.019                                        # down onto the base's top plate: no slit under the cover
    cols = COLUMNS.get(style, EDGE)
    angs = [90 - HOOD_HALF + 2 * HOOD_HALF * u / PANELS + 2 * HOOD_HALF / PANELS * e for u in range(PANELS) for e in cols[:-1]] + [90 + HOOD_HALF]
    with placed(p, BASE_H):
        for a0, a1 in zip(angs, angs[1:]):
            mid = pol((a0 + a1) / 2, 1)
            p.poly(shell, [pol(a0, HOOD_IN, foot), pol(a1, HOOD_IN, foot), pol(a1, HOOD_IN, top), pol(a0, HOOD_IN, top)], facing=tuple(-mid))
            for z, up in ((foot, -1), (top, 1)):
                p.poly(trim, [pol(a0, HOOD_IN, z), pol(a1, HOOD_IN, z), pol(a1, HOOD_OUT, z), pol(a0, HOOD_OUT, z)], facing=(0, 0, up))
        for panel in range(PANELS):
            for row in range(rings):
                _panel(p, style, panel, row, foot if row == 0 else row * CAR_PITCH, top if row == rings - 1 else (row + 1) * CAR_PITCH)
        for a in (90 - HOOD_HALF, 90 + HOOD_HALF):
            bar(p, trim, a, CAR_R + 0.004, CASE_R - 0.001, 0.028, foot, top + 0.001)     # a lip into the gap: no grazing look past the mouth


def hidden_turns(niche):
    """The turns of a ring (degrees about +Z from rest) at which niche 1..6 is wholly behind the cover."""
    rest = -90 + (niche - 1) * 360 / NICHES
    lo, hi = 90 - HOOD_HALF + 180 / NICHES, 90 + HOOD_HALF - 180 / NICHES
    return [round((lo - rest) % 360, 1), round((hi - rest) % 360, 1)]


# ===== the models ===================================================================================================

def _turning_ring(p, style, r, z, radius, height, **extra):
    """Ring number r (1 is the lowest) as a part that turns, its niches as slots and a light of its own."""
    with p.part(f"Ring{r}", pivot=(0, 0, z), kind="spin", axis="z", limit=360), placed(p, z):
        ring(p, style, radius, height, **extra)
    for n in range(NICHES):
        at = pol(-90 + n * 360 / NICHES, SLOT_R, z + 0.037)
        p.slot(f"{r}_{n + 1}", (round(at.x, 4), round(at.y, 4), at.z), (0.30, 0.30, 0.36), part=f"Ring{r}")
    top = height - (0.014 if extra.get("closed") else 0.0)
    for n in range(NICHES):              # each niche's lamp is its own mesh, so the game can light the filled ones alone
        at = pol(-90 + n * 360 / NICHES, 0.11 * cos(pi / NICHES) + 0.016, z + top - 0.082)
        with lib.surface(p, f"Lamp_Niche_{r}_{n + 1}", pivot=tuple(at), on=f"Ring{r}"):
            gem(p, "glow_white", at, 0.024, 0.036)
    p.emit("light", f"Ring{r}", pos=(0, 0, z + height - 0.05), colour="cool", range=1.2)


def case(style, rings):
    p = props_lib.Prop(f"SF_TrophyCase{style}_{rings:02d}")
    base(p, style)
    for k in range(rings):
        _turning_ring(p, style, k + 1, BASE_H + k * RING_H, CASE_R, RING_H)
    if rings < 3:
        neck(p, style, BASE_H + rings * RING_H, (3 - rings) * RING_H)
    honor(p, style, BASE_H + 3 * RING_H)
    return p


def carousel(style):
    p = props_lib.Prop(f"SF_TrophyCarousel{style}_01")
    base(p, style)
    for k in range(3):
        _turning_ring(p, style, k + 1, BASE_H + k * CAR_PITCH + 0.003, CAR_R, CAR_PITCH - 0.006, closed=True, signs=True)
    cover(p, style, 3)
    honor(p, style, BASE_H + 3 * CAR_PITCH + 0.003, radius=CASE_R - 0.0005, sides=36, phase=0)
    return p


def stand(style):
    """One tall place on the case's foot, under a lamp that three horns hold up."""
    shell, trim, glow, _, _ = STYLES[style]
    p = props_lib.Prop(f"SF_TrophyStand{style}_01")
    base(p, style)
    with placed(p, BASE_H, CASE_R / 0.45):
        lib.disc(p, shell, 0.40, 0.0, 0.05, 14)
        props_lib.lathe(p, shell, [(0.05, 0.34), (0.10, 0.24)], n=14)
        lib.hoop(p, glow, 0.17, 0.20, 0.098, 0.108, 14)
        for a in (90, 25, 155):
            lib.horn(p, trim, [pol(a, 0.37, 0.04), pol(a, 0.42, 0.30), pol(a, 0.36, 0.66), pol(a, 0.34, 1.00), pol(a, 0.24, 1.18), pol(a, 0.03, 1.22)],
                     [0.07, 0.055, 0.03, 0.035, 0.04, 0.035])
        lib.disc(p, trim, 0.07, 1.19, 1.25, 8)
    with lib.surface(p, "Lamp_Tall", pivot=(0, 0, BASE_H + 1.17)), placed(p, BASE_H):
        props_lib.lathe(p, "glow_white", [(1.14, 0.02), (1.175, 0.06), (1.195, 0.055)], n=8)
    p.slot("Tall", (0, 0, BASE_H + 0.10), (0.55, 0.55, 1.0))
    p.emit("light", "Tall", pos=(0, 0, BASE_H + 1.13), colour="cool", range=1.5)
    return p


def build_one(prop):
    obj, coll = prop.finish()
    lib.unlist(prop.name)
    print(common.stats(obj))
    common.export_fbx(coll, f"Assets/Art/Global/SciFi/{prop.name}.fbx")


def run():
    for style in STYLES:
        for rings in (1, 2, 3):
            build_one(case(style, rings))
        build_one(stand(style))
        prop = carousel(style)
        build_one(prop)
        props_lib.INTERACTIONS[prop.name]["hidden"] = {f"{r}_{n}": hidden_turns(n) for r in (1, 2, 3) for n in range(1, NICHES + 1)}
    props_lib.write_interactions()


if __name__ == "__main__":
    run()
