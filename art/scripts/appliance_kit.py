"""A from-scratch trial of ten appliances and fixtures, written beside the shipped generators (nothing here replaces them).

Run with a Blender Python: `python art/scripts/fresh_appliances.py` writes one GLB per model into out/fresh/. site/ is not touched.

Every model keeps the shipped id's size, origin (floor, centre), facing (-Y), moving parts (role, pivot, axis, limit), slot positions and main
colours. Markers come from emitters.py through Prop.finish(), by name. Types (what makes each one read at 256 px):

  GI_Fridge_Retro_01    1950s single door: domed shoulders, long chrome lever and badge
  GI_Stove_01           freestanding electric range: four dark hobs, knob rail, windowed oven door, backsplash
  GI_Washer_01          front loader: big round porthole, soap drawer and dial
  GI_Microwave_01       countertop: wide dark window beside a keypad column
  GH_Toilet_01          close-coupled: oval seat ring with water, waisted foot, tank with a button
  GH_Tub_01             roll-top claw-foot bath: fat rim, raised on four feet, tap at the end
  GH_Sink_Bath_01       pedestal basin: scooped bowl, two cross taps, waisted column
  GI_VendingMachine_01  glass-front drink machine: red cabinet, lit header, rows of cans, delivery flap
  GH_WoodStove_01       cast-iron box stove: overhanging top, splayed legs, glowing door, tall flue
  GI_Toaster_01         retro two-slot chrome toaster: domed sides, dark ends, side lever
"""

import sys
from math import cos, sin, tau
from pathlib import Path

import bpy  # first: outside Blender's own Python, bmesh and mathutils only load after it
import bmesh
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))

import common  # noqa: E402
from props_lib import Prop  # noqa: E402

WHITE = "enamel_white"
CREAM = "enamel_cream"
LINER = "cream"
CHROME = "metal_galv"
DARK = "metal_dark"
BLACK = "black"
GLASS = "glass"
PORCELAIN = "porcelain"
RED = "cloth_red"
DOOR = "Door"
DOOR_COLOUR = "paint_white"


# ===== Outlines (2D, counter-clockwise) ===========================================================================
def rrect(u0, u1, v0, v1, rb, rt=None, seg=2):
    """A rounded rectangle; rb rounds the two low-v corners, rt the two high-v ones. seg=1 gives plain chamfers."""
    rt = rb if rt is None else rt
    corners = ((u1 - rb, v0 + rb, rb, -0.25), (u1 - rt, v1 - rt, rt, 0.0), (u0 + rt, v1 - rt, rt, 0.25), (u0 + rb, v0 + rb, rb, 0.5))
    pts = []
    for cu, cv, r, start in corners:
        for i in range(seg + 1):
            a = tau * (start + 0.25 * i / seg)
            pts.append((cu + r * cos(a), cv + r * sin(a)))
    return pts


def oval(cu, cv, ru, rv, n=12, p=2.0):
    """An ellipse (p=2) or a squarer superellipse (larger p)."""
    return [(cu + ru * u, cv + rv * v) for u, v in common._superellipse(n, p)]


def inset(outline, by):
    """The outline pulled in by about `by` metres, scaled about the middle of its bounding box."""
    us, vs = [p[0] for p in outline], [p[1] for p in outline]
    cu, cv = (min(us) + max(us)) / 2, (min(vs) + max(vs)) / 2
    su = 1 - 2 * by / (max(us) - min(us))
    sv = 1 - 2 * by / (max(vs) - min(vs))
    return [(cu + (u - cu) * su, cv + (v - cv) * sv) for u, v in outline]


def ring(axis, at, outline):
    """The outline as 3D points in the plane across `axis` at `at`."""
    place = {"x": lambda u, v: (at, u, v), "y": lambda u, v: (u, at, v), "z": lambda u, v: (u, v, at)}[axis]
    return [Vector(place(u, v)) for u, v in outline]


# ===== Solids =====================================================================================================
def _pour(p, faces):
    """Copy (face, colour) pairs into the prop. They go in bmeshes keyed by swatch number, apart from the ones Prop.box and Prop.cyl use by name:
    Prop.cyl recalculates the normals of everything in its bmesh, which turns a one-coloured part of a larger surface inside out."""
    for face, colour in faces:
        target = p._bm(common.swatch_index(colour))
        target.faces.new([target.verts.new(v.co) for v in face.verts])


def skin(p, rings, colours, loop=False):
    """One closed surface through the rings. colours: one name, or one per band (plus, without loop, one for each end cap)."""
    n = len(rings[0])
    bands = len(rings) if loop else len(rings) - 1
    if isinstance(colours, str):
        colours = [colours] * (bands + 2)
    bm = bmesh.new()
    verts = [[bm.verts.new(pt) for pt in r] for r in rings]
    faces = []
    for i in range(bands):
        a, b = verts[i], verts[(i + 1) % len(verts)]
        faces += [(bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k])), colours[i]) for k in range(n)]
    if not loop:
        faces.append((bm.faces.new(verts[0]), colours[bands]))
        faces.append((bm.faces.new(verts[-1][::-1]), colours[bands + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    _pour(p, faces)
    bm.free()


def slab(p, colour, outline, axis, a, b, bev=0.008):
    """The outline extruded from a to b along axis, both edges chamfered."""
    small = inset(outline, bev)
    skin(p, [ring(axis, a, small), ring(axis, a + bev, outline), ring(axis, b - bev, outline), ring(axis, b, small)], colour)


def block(p, colour, lo, hi, r=0.012, bev=0.006, axis="y"):
    """A box from corner lo to corner hi with chamfered edges; `axis` is the one the outline is extruded along."""
    i = "xyz".index(axis)
    u, v = [k for k in range(3) if k != i]
    slab(p, colour, rrect(lo[u], hi[u], lo[v], hi[v], r, seg=1), axis, lo[i], hi[i], bev)


def frame(p, colour, outer, hole, axis, front, back, bev=0.006):
    """A slab with a hole through it (the outlines have the same point count), its front outer edge chamfered."""
    step = bev if back > front else -bev
    skin(p, [ring(axis, front, inset(outer, bev)), ring(axis, front + step, outer), ring(axis, back, outer), ring(axis, back, hole),
             ring(axis, front, hole)], colour, loop=True)


def disc(p, colour, centre, radius, depth, n=10, axis="y"):
    p.cyl(colour, centre, radius, depth, n=n, axis=axis)


def legs(p, colour, xs, ys, height, radius=0.02):
    """Four little feet from the floor up into the body."""
    for x in xs:
        for y in ys:
            p.cyl(colour, (x, y, height / 2), radius, height, n=6, top_radius=radius * 1.3)


# ===== Kitchen ====================================================================================================
def fridge_retro():
    p = Prop("GI_Fridge_Retro_01")
    body = rrect(-0.36, 0.36, 0.055, 1.6, 0.04, 0.15, seg=3)
    front = rrect(-0.332, 0.332, 0.06, 1.595, 0.035, 0.14, seg=3)
    hole = rrect(-0.31, 0.31, 0.125, 1.545, 0.03, 0.11, seg=3)
    skin(p, [ring("y", 0.35, inset(body, 0.03)), ring("y", 0.31, body), ring("y", -0.33, body), ring("y", -0.365, front),
             ring("y", -0.365, hole), ring("y", 0.30, hole)], [CREAM] * 4 + [LINER, CREAM, LINER])
    for top in (0.405, 0.705, 1.005, 1.275):
        p.box(LINER, (0, 0.0075, top - 0.012), (0.63, 0.605, 0.024))
    legs(p, CHROME, (-0.28, 0.28), (-0.30, 0.28), 0.075, 0.022)
    with p.part(DOOR, pivot=(0.33, -0.37, 0.86), axis="z", limit=100):
        back = rrect(-0.33, 0.33, 0.085, 1.57, 0.04, 0.13, seg=3)
        skin(p, [ring("y", -0.37, back), ring("y", -0.405, body), ring("y", -0.418, inset(body, 0.008)), ring("y", -0.425, inset(body, 0.03))], CREAM)
        for z in (0.35, 0.65, 0.95):                                   # door shelves, in the depth of the gasket gap when shut
            block(p, LINER, (-0.26, -0.374, z), (0.26, -0.335, z + 0.05), r=0.008)
        for z in (1.06, 1.36):                                         # the lever's two posts
            disc(p, CHROME, (-0.27, -0.428, z), 0.016, 0.03, n=8)
        block(p, CHROME, (-0.292, -0.455, 1.02), (-0.248, -0.432, 1.40), r=0.012)
        block(p, CHROME, (-0.255, -0.443, 1.352), (-0.14, -0.421, 1.388), r=0.01)
        block(p, CHROME, (-0.075, -0.433, 1.355), (0.075, -0.421, 1.39), r=0.012, bev=0.004)        # badge
        block(p, CHROME, (-0.30, -0.431, 0.155), (0.30, -0.421, 0.175), r=0.006, bev=0.003)         # low trim strip
    for name, pos, size in (("Crisper", 0.13, (0.6, 0.55, 0.3)), ("Shelf1", 0.41, (0.6, 0.55, 0.27)), ("Shelf2", 0.71, (0.6, 0.55, 0.27)),
                            ("Shelf3", 1.01, (0.6, 0.55, 0.22))):
        p.slot(name, (0, 0, pos), size)
    p.slot("Freezer1", (0, 0.05, 1.28), (0.55, 0.45, 0.25))
    return p


def _hob(p, x, y, radius):
    disc(p, DARK, (x, y, 0.915), radius, 0.014, n=8, axis="z")
    disc(p, BLACK, (x, y, 0.921), radius * 0.55, 0.012, n=6, axis="z")


def stove():
    p = Prop("GI_Stove_01")
    body = rrect(-0.3, 0.3, 0.05, 0.9, 0.02, seg=1)
    oven = rrect(-0.25, 0.25, 0.2, 0.73, 0.03, seg=1)
    skin(p, [ring("y", 0.32, inset(body, 0.015)), ring("y", 0.30, body), ring("y", -0.335, body), ring("y", -0.345, inset(body, 0.008)),
             ring("y", -0.345, oven), ring("y", 0.27, oven)], [WHITE] * 4 + [DARK, WHITE, DARK])
    for x in (-0.245, -0.08, 0.08, 0.245):
        disc(p, BLACK, (x, -0.362, 0.83), 0.03, 0.036, n=8)
        p.box(CHROME, (x, -0.381, 0.83), (0.009, 0.006, 0.05))
    block(p, BLACK, (-0.295, -0.34, 0.888), (0.295, 0.27, 0.915), r=0.02, bev=0.005, axis="z")
    for x, y, radius in ((-0.14, -0.17, 0.105), (0.14, -0.17, 0.08), (-0.14, 0.11, 0.08), (0.14, 0.11, 0.105)):
        _hob(p, x, y, radius)
    block(p, WHITE, (-0.3, 0.255, 0.87), (0.3, 0.315, 1.1), r=0.025, bev=0.01)          # backsplash
    block(p, BLACK, (-0.11, 0.248, 0.99), (0.11, 0.26, 1.05), r=0.008, bev=0.003)       # clock
    for k in range(4):                                                                  # oven rack
        p.box(CHROME, (-0.18 + 0.12 * k, 0.0, 0.3), (0.012, 0.56, 0.01))
    p.box(CHROME, (0, -0.26, 0.296), (0.512, 0.012, 0.012))
    legs(p, DARK, (-0.25, 0.25), (-0.29, 0.26), 0.07)
    with p.part(DOOR, pivot=(0, -0.345, 0.06), axis="x", limit=90):
        outer = rrect(-0.29, 0.29, 0.06, 0.775, 0.02, seg=1)
        window = rrect(-0.21, 0.21, 0.27, 0.62, 0.035, seg=1)
        frame(p, WHITE, outer, window, "y", -0.377, -0.347)
        frame(p, BLACK, inset(window, -0.022), inset(window, 0.004), "y", -0.381, -0.373, bev=0.003)
        p.box(GLASS, (0, -0.362, 0.445), (0.43, 0.01, 0.36))
        for x in (-0.22, 0.22):
            p.box(CHROME, (x, -0.382, 0.71), (0.03, 0.018, 0.026))
        disc(p, CHROME, (0, -0.391, 0.71), 0.012, 0.52, n=8, axis="x")
    p.slot("Oven", (0, 0, 0.31), (0.46, 0.46, 0.4))
    for side, x in (("L", -0.14), ("R", 0.14)):
        p.slot(f"Burner{side}", (x, -0.12, 0.921), (0.2, 0.2, 0.3))
    return p


def washer():
    p = Prop("GI_Washer_01")
    body = rrect(-0.3, 0.3, 0.04, 0.87, 0.03, seg=3)
    # one point of the circle for each of the outline's, starting below and to the right as the rounded rectangle does
    turns = [tau * (k / len(body) - 0.21875) for k in range(len(body))]
    mouth = [(0.2 * cos(a), 0.41 + 0.2 * sin(a)) for a in turns]
    skin(p, [ring("y", 0.333, inset(body, 0.02)), ring("y", 0.31, body), ring("y", -0.33, body), ring("y", -0.34, inset(body, 0.008)),
             ring("y", -0.34, mouth), ring("y", -0.29, inset(mouth, 0.012)), ring("y", 0.18, mouth)],
         [WHITE] * 4 + [DARK, DARK, WHITE, DARK])
    block(p, WHITE, (-0.3, -0.352, 0.862), (0.3, 0.333, 0.9), r=0.015, bev=0.008, axis="z")             # worktop
    block(p, DOOR_COLOUR, (-0.265, -0.352, 0.72), (-0.05, -0.33, 0.83), r=0.012)                        # soap drawer
    p.box(DARK, (-0.158, -0.355, 0.8), (0.11, 0.008, 0.022))
    disc(p, CHROME, (0.075, -0.358, 0.775), 0.048, 0.04, n=10)
    p.box(DARK, (0.075, -0.381, 0.795), (0.012, 0.008, 0.04))
    block(p, BLACK, (0.155, -0.346, 0.745), (0.265, -0.334, 0.81), r=0.008, bev=0.003)                  # display
    block(p, DARK, (-0.27, -0.343, 0.06), (0.27, -0.333, 0.13), r=0.008, bev=0.003)                     # toe panel
    legs(p, DARK, (-0.25, 0.25), (-0.29, 0.27), 0.055, 0.025)
    with p.part(DOOR, pivot=(-0.26, -0.34, 0.4), axis="z", limit=-110):
        rim, glass = oval(0, 0.41, 0.245, 0.245, n=14), oval(0, 0.41, 0.165, 0.165, n=14)
        frame(p, DOOR_COLOUR, rim, glass, "y", -0.372, -0.343, bev=0.012)
        frame(p, CHROME, oval(0, 0.41, 0.18, 0.18, n=14), oval(0, 0.41, 0.155, 0.155, n=14), "y", -0.378, -0.366, bev=0.003)
        skin(p, [ring("y", -0.35, oval(0, 0.41, 0.17, 0.17, n=10)), ring("y", -0.375, oval(0, 0.41, 0.12, 0.12, n=10)),
                 ring("y", -0.383, oval(0, 0.41, 0.05, 0.05, n=10))], GLASS)
        block(p, CHROME, (0.182, -0.387, 0.355), (0.218, -0.366, 0.465), r=0.01)
    p.slot("Drum", (0, 0, 0.04), (0.4, 0.5, 0.36))
    return p


def microwave():
    p = Prop("GI_Microwave_01")
    body = rrect(-0.25, 0.25, 0.015, 0.3, 0.025, seg=2)
    cavity = rrect(-0.23, 0.095, 0.03, 0.27, 0.012, seg=2)
    skin(p, [ring("y", 0.1955, inset(body, 0.012)), ring("y", 0.18, body), ring("y", -0.195, body), ring("y", -0.2025, inset(body, 0.006)),
             ring("y", -0.2025, cavity), ring("y", 0.155, cavity)], [WHITE] * 4 + [DARK, WHITE, DARK])
    disc(p, CHROME, (-0.07, -0.02, 0.034), 0.13, 0.012, n=14, axis="z")                   # turntable
    block(p, CHROME, (0.122, -0.215, 0.028), (0.242, -0.199, 0.285), r=0.012, bev=0.004)  # control panel
    block(p, BLACK, (0.137, -0.219, 0.232), (0.227, -0.213, 0.268), r=0.006, bev=0.002)
    for col in range(3):
        for row in range(3):
            p.box(DARK, (0.15 + 0.032 * col, -0.217, 0.2 - 0.032 * row), (0.022, 0.008, 0.02))
    block(p, DARK, (0.145, -0.222, 0.055), (0.219, -0.213, 0.095), r=0.01, bev=0.003)     # start
    legs(p, DARK, (-0.21, 0.21), (-0.16, 0.15), 0.025, 0.014)
    with p.part(DOOR, pivot=(-0.25, -0.2025, 0.15), axis="z", limit=-105):
        outer = rrect(-0.249, 0.116, 0.02, 0.295, 0.02, seg=2)
        window = rrect(-0.215, 0.05, 0.062, 0.253, 0.025, seg=2)
        frame(p, WHITE, outer, window, "y", -0.228, -0.2045, bev=0.005)
        frame(p, DARK, inset(window, -0.016), inset(window, 0.004), "y", -0.232, -0.222, bev=0.002)
        p.box(GLASS, (-0.0825, -0.215, 0.1575), (0.272, 0.008, 0.198))
        for z in (0.075, 0.24):
            p.box(CHROME, (0.088, -0.233, z), (0.018, 0.016, 0.018))
        block(p, CHROME, (0.077, -0.2425, 0.055), (0.099, -0.236, 0.26), r=0.006, bev=0.002)
    p.slot("Inside", (-0.05, 0, 0.04), (0.3, 0.28, 0.2))
    return p


def _toaster_shell(p):
    """The toaster's domed body with its two slots cut in: one closed surface, lofted along x."""
    half = [(-0.062, 0.028), (-0.074, 0.048), (-0.076, 0.135), (-0.062, 0.173), (-0.045, 0.185)]
    profile = half + [(-y, z) for y, z in reversed(half)]
    xs = (-0.128, -0.078, -0.042, 0.042, 0.078, 0.128)
    bm = bmesh.new()
    rows = [[bm.verts.new((x, y, z)) for y, z in profile] for x in xs]
    dark = []
    n, lid = len(profile), len(half) - 1
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        slot = i in (1, 3)
        for k in range(n):
            if not (slot and k == lid):
                bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
        if slot:
            floor = [bm.verts.new((v.co.x, v.co.y, 0.075)) for v in (a[lid], a[lid + 1], b[lid + 1], b[lid])]
            top = [a[lid], a[lid + 1], b[lid + 1], b[lid]]
            dark += [bm.faces.new(floor)] + [bm.faces.new((top[k], top[(k + 1) % 4], floor[(k + 1) % 4], floor[k])) for k in range(4)]
    bm.faces.new(rows[0])
    bm.faces.new(rows[-1][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    _pour(p, [(face, BLACK if face in dark else CHROME) for face in bm.faces])
    bm.free()


def toaster():
    p = Prop("GI_Toaster_01")
    _toaster_shell(p)
    end = rrect(-0.07, 0.07, 0.028, 0.178, 0.025, 0.045, seg=2)
    for x0, x1 in ((-0.142, -0.124), (0.124, 0.142)):
        slab(p, DARK, end, "x", x0, x1, bev=0.006)
    block(p, BLACK, (-0.146, -0.08, 0.01), (0.146, 0.08, 0.034), r=0.025, bev=0.005, axis="z")       # base plate
    legs(p, BLACK, (-0.11, 0.11), (-0.055, 0.055), 0.014, 0.012)
    p.box(BLACK, (0.1425, 0, 0.1045), (0.004, 0.016, 0.075))                                             # the lever's track
    disc(p, CHROME, (0.145, -0.038, 0.062), 0.018, 0.012, n=10, axis="x")                                # browning dial
    with p.part("Lever", pivot=(0.14, 0.0, 0.14), kind="slide", axis="z", limit=-0.05):
        p.box(CHROME, (0.147, 0, 0.135), (0.014, 0.008, 0.008))
        block(p, BLACK, (0.149, -0.024, 0.126), (0.162, 0.024, 0.144), r=0.005, bev=0.003)
    for side, x in (("L", -0.06), ("R", 0.06)):
        p.slot(f"Slot{side}", (x, 0, 0.1), (0.03, 0.11, 0.1))
    return p


# ===== Bathroom ===================================================================================================
def toilet():
    p = Prop("GH_Toilet_01")
    n = 14
    foot = [(0.0, 0.11, 0.17, -0.04), (0.045, 0.095, 0.145, -0.035), (0.17, 0.09, 0.13, -0.045), (0.29, 0.165, 0.185, -0.08),
            (0.385, 0.188, 0.195, -0.08)]
    rings = [ring("z", z, oval(0, cy, rx, ry, n=n, p=2.3)) for z, rx, ry, cy in foot]
    rings += [ring("z", z, oval(0, cy, rx, ry, n=n)) for z, rx, ry, cy in ((0.385, 0.145, 0.15, -0.085), (0.31, 0.11, 0.115, -0.08),
                                                                           (0.26, 0.055, 0.06, -0.07))]
    skin(p, rings, [PORCELAIN] * 8 + ["water_blue"])
    frame(p, PORCELAIN, oval(0, -0.08, 0.205, 0.2, n=n), oval(0, -0.09, 0.128, 0.135, n=n), "z", 0.412, 0.38, bev=0.008)
    block(p, PORCELAIN, (-0.17, 0.06, 0.26), (0.17, 0.2, 0.383), r=0.03, bev=0.015, axis="z")           # the neck behind the bowl
    for x in (-0.085, 0.085):
        block(p, CHROME, (x - 0.022, 0.092, 0.39), (x + 0.022, 0.13, 0.425), r=0.008, bev=0.004)        # seat hinges
    block(p, PORCELAIN, (-0.2, 0.11, 0.36), (0.2, 0.275, 0.615), r=0.03, bev=0.012, axis="z")           # tank
    block(p, PORCELAIN, (-0.21, 0.098, 0.605), (0.21, 0.28, 0.645), r=0.03, bev=0.01, axis="z")         # its lid
    disc(p, CHROME, (0, 0.188, 0.648), 0.032, 0.016, n=10, axis="z")
    return p


def _claw_foot(p, sx, sy):
    path = ((0.0, 0.60, 0.245, 0.045), (0.035, 0.595, 0.235, 0.022), (0.09, 0.57, 0.215, 0.028), (0.17, 0.555, 0.2, 0.05))
    skin(p, [ring("z", z, oval(sx * x, sy * y, r, r, n=6)) for z, x, y, r in path], CHROME)


def tub():
    p = Prop("GH_Tub_01")
    n = 20
    shell = ((0.11, 0.62, 0.22), (0.19, 0.73, 0.305), (0.38, 0.80, 0.345), (0.555, 0.81, 0.35), (0.575, 0.85, 0.375), (0.62, 0.845, 0.372),
             (0.62, 0.77, 0.305), (0.3, 0.67, 0.25), (0.22, 0.56, 0.19))
    rings = [ring("z", z, oval(0, 0, rx, ry, n=n, p=3.0)) for z, rx, ry in shell]
    skin(p, rings, [PORCELAIN] * 10)
    water = oval(0, 0, 0.737, 0.29, n=n, p=3.0)
    slab(p, "tile_blue", water, "z", 0.43, 0.48, bev=0.004)
    for sx in (-1, 1):
        for sy in (-1, 1):
            _claw_foot(p, sx, sy)
    p.cyl(CHROME, (0.805, 0, 0.66), 0.024, 0.11, n=8)                                                   # tap column on the rim
    disc(p, CHROME, (0.74, 0, 0.71), 0.018, 0.15, n=8, axis="x")
    p.cyl(CHROME, (0.67, 0, 0.695), 0.018, 0.04, n=8)
    for sy in (-1, 1):
        p.cyl(CHROME, (0.805, sy * 0.085, 0.645), 0.016, 0.07, n=8)
        p.box(CHROME, (0.805, sy * 0.085, 0.686), (0.07, 0.018, 0.018))
        p.box(CHROME, (0.805, sy * 0.085, 0.6865), (0.018, 0.07, 0.015))
    disc(p, CHROME, (0.805, 0, 0.732), 0.03, 0.036, n=8, axis="z")
    return p


def sink_bath():
    p = Prop("GH_Sink_Bath_01")
    column = ((0.0, 0.13, 0.11), (0.04, 0.115, 0.095), (0.14, 0.07, 0.065), (0.55, 0.062, 0.058), (0.72, 0.09, 0.08), (0.8, 0.13, 0.11))
    skin(p, [ring("z", z, oval(0, 0.05, rx, ry, n=10)) for z, rx, ry in column], PORCELAIN)
    n = 20
    shell = ((0.74, 0.15, 0.11, -0.01, 3), (0.8, 0.235, 0.165, -0.02, 3), (0.87, 0.268, 0.19, -0.02, 4), (0.875, 0.275, 0.198, -0.02, 4),
             (0.915, 0.275, 0.198, -0.02, 4), (0.915, 0.225, 0.13, -0.06, 3), (0.85, 0.18, 0.1, -0.055, 2.5), (0.81, 0.06, 0.04, -0.05, 2))
    skin(p, [ring("z", z, oval(0, cy, rx, ry, n=n, p=q)) for z, rx, ry, cy, q in shell], PORCELAIN)
    disc(p, CHROME, (0, -0.05, 0.812), 0.025, 0.008, n=8, axis="z")
    block(p, PORCELAIN, (-0.265, 0.12, 0.905), (0.265, 0.21, 0.945), r=0.025, bev=0.012, axis="z")      # tap deck
    p.cyl(CHROME, (0, 0.165, 0.985), 0.022, 0.09, n=8, top_radius=0.018)
    block(p, CHROME, (-0.018, 0.04, 1.015), (0.018, 0.18, 1.045), r=0.01, bev=0.004)
    p.cyl(CHROME, (0, 0.055, 1.005), 0.013, 0.03, n=8)
    for sx in (-1, 1):
        p.cyl(CHROME, (sx * 0.15, 0.165, 0.97), 0.02, 0.055, n=8)
        p.box(CHROME, (sx * 0.15, 0.165, 1.0), (0.08, 0.02, 0.018))
        p.box(CHROME, (sx * 0.15, 0.165, 1.0005), (0.02, 0.08, 0.015))
    return p


# ===== Service and utilities ======================================================================================
def _cans(p, top):
    colours = ("basket_orange", "tile_green", "paint_yellow", "water_blue", "berry_red")
    offset = int(top * 10) % len(colours)
    for k in range(3):
        x = -0.27 + 0.17 * k
        colour = colours[(k + offset) % len(colours)]
        p.cyl(colour, (x, -0.338, top + 0.07), 0.052, 0.15, n=5, top_radius=0.036)


def _vending_door(p):
    outer = rrect(-0.425, 0.425, 0.385, 1.895, 0.03, seg=1)
    window = rrect(-0.37, 0.165, 0.485, 1.64, 0.025, seg=1)
    frame(p, RED, outer, window, "y", -0.4305, -0.415, bev=0.005)
    frame(p, CHROME, inset(window, -0.022), inset(window, 0.004), "y", -0.4325, -0.424, bev=0.002)
    p.box("clear_glass", (-0.1025, -0.4215, 1.0625), (0.545, 0.006, 1.165))
    p.box("glow_cyan", (0, -0.4305, 1.772), (0.72, 0.005, 0.125))            # lit header
    p.box(BLACK, (0.3025, -0.4305, 1.23), (0.175, 0.005, 0.74))                   # selection column
    p.box("glow_green", (0.3025, -0.433, 1.53), (0.135, 0.005, 0.06))
    for row in range(4):
        p.box(CHROME, (0.3025, -0.433, 1.4 - 0.085 * row), (0.12, 0.006, 0.042))
    p.box(CHROME, (0.3025, -0.433, 0.95), (0.016, 0.006, 0.07))                                         # coin slot
    p.box(CHROME, (0.3875, -0.4315, 0.72), (0.025, 0.007, 0.16))                    # handle


def vending_machine():
    p = Prop("GI_VendingMachine_01")
    upper = rrect(-0.425, 0.425, 0.375, 1.9, 0.045, seg=1)
    stock = rrect(-0.39, 0.19, 0.43, 1.73, 0.02, seg=1)
    skin(p, [ring("y", 0.4315, inset(upper, 0.02)), ring("y", 0.41, upper), ring("y", -0.405, upper), ring("y", -0.41, inset(upper, 0.006)),
             ring("y", -0.41, stock), ring("y", 0.32, stock)], [RED] * 4 + [DARK, RED, DARK])
    lower = rrect(-0.42, 0.42, 0.05, 0.38, 0.02, seg=1)
    tray = rrect(-0.27, 0.07, 0.1, 0.325, 0.02, seg=1)
    skin(p, [ring("y", 0.427, inset(lower, 0.02)), ring("y", 0.405, lower), ring("y", -0.41, lower), ring("y", -0.415, inset(lower, 0.005)),
             ring("y", -0.415, tray), ring("y", -0.08, tray)], [RED] * 4 + [BLACK, RED, BLACK])
    frame(p, CHROME, inset(tray, -0.025), inset(tray, 0.002), "y", -0.4275, -0.413, bev=0.004)
    for top in (0.5525, 0.8525, 1.1525, 1.4525):
        p.box(CHROME, (-0.1, -0.03, top - 0.011), (0.6, 0.71, 0.02))
        _cans(p, top)
    block(p, DARK, (-0.39, -0.39, 0.0), (0.39, 0.39, 0.065), r=0.02, bev=0.008, axis="z")              # plinth
    with p.part(DOOR, pivot=(-0.425, -0.415, 1.1), axis="z", limit=-100):
        _vending_door(p)
    with p.part("Flap", pivot=(-0.1, -0.43, 0.32), axis="x", limit=-60):
        block(p, DARK, (-0.265, -0.4305, 0.105), (0.065, -0.42, 0.322), r=0.015, bev=0.002)
        p.box(CHROME, (-0.1, -0.4305, 0.15), (0.16, 0.004, 0.018))
        disc(p, CHROME, (-0.1, -0.424, 0.318), 0.006, 0.352, n=6, axis="x")                      # hinge pin, into the frame
    for k, top in enumerate((0.5575, 0.8575, 1.1575, 1.4575)):
        p.slot(f"Row{k + 1}", (-0.1, 0, top), (0.5, 0.55, 0.27))
    p.slot("Tray", (-0.1, -0.25, 0.04), (0.3, 0.2, 0.2))
    return p


def wood_stove():
    p = Prop("GH_WoodStove_01")
    body = rrect(-0.235, 0.235, 0.17, 0.66, 0.02, seg=2)
    fire = rrect(-0.165, 0.165, 0.27, 0.57, 0.02, seg=2)
    skin(p, [ring("y", 0.19, inset(body, 0.012)), ring("y", 0.175, body), ring("y", -0.17, body), ring("y", -0.18, inset(body, 0.008)),
             ring("y", -0.18, fire), ring("y", -0.14, fire)], [BLACK] * 4 + [DARK, BLACK, DARK])
    for k, x in enumerate((-0.1, -0.035, 0.035, 0.1)):                                    # flames behind the door
        p.cyl("glow_amber", (x, -0.145, 0.34 + 0.02 * (k % 2)), 0.038, 0.12 + 0.05 * (k % 2), n=6, top_radius=0.006)
    p.box("food_orange", (0, -0.141, 0.291), (0.28, 0.012, 0.045))
    block(p, DARK, (-0.275, -0.233, 0.645), (0.275, 0.23, 0.7), r=0.045, bev=0.016, axis="z")          # top plate
    block(p, DARK, (-0.255, -0.215, 0.145), (0.255, 0.205, 0.185), r=0.035, bev=0.01, axis="z")        # base plate
    block(p, DARK, (-0.17, -0.232, 0.178), (0.17, -0.172, 0.215), r=0.012)                            # ash lip
    for sx in (-1, 1):
        for sy in (-1, 1):
            path = ((0.0, 0.232, 0.196, 0.028), (0.03, 0.225, 0.188, 0.018), (0.09, 0.19, 0.155, 0.022), (0.16, 0.195, 0.16, 0.042))
            skin(p, [ring("z", z, oval(sx * x, sy * y, r, r, n=6)) for z, x, y, r in path], BLACK)
    p.cyl(BLACK, (0, 0.08, 1.235), 0.062, 1.11, n=10)
    for z, radius, height in ((0.715, 0.09, 0.05), (1.28, 0.074, 0.04), (1.78, 0.074, 0.04)):
        p.cyl(DARK, (0, 0.08, z), radius, height, n=10)
    with_door = rrect(-0.19, 0.19, 0.245, 0.595, 0.04, seg=2)
    window = rrect(-0.12, 0.12, 0.31, 0.52, 0.07, seg=2)
    frame(p, DARK, with_door, window, "y", -0.205, -0.178, bev=0.008)
    for x in (-0.04, 0.04):
        p.box(BLACK, (x, -0.19, 0.415), (0.01, 0.01, 0.23))
    disc(p, CHROME, (0.155, -0.214, 0.42), 0.014, 0.03, n=8)
    p.box(CHROME, (0.155, -0.23, 0.385), (0.022, 0.012, 0.09))
    for z in (0.29, 0.54):
        p.box(BLACK, (-0.195, -0.19, z), (0.03, 0.028, 0.045))
    return p


MODELS = (fridge_retro, stove, washer, microwave, toilet, tub, sink_bath, vending_machine, wood_stove, toaster)


def build(out):
    """Build every model into Blender and write its GLB into `out`; returns the Prop names."""
    common.configure(out=str(out), glb=str(out), formats="glb")
    names = []
    for fn in MODELS:
        prop = fn()
        name = prop.name
        _, coll = prop.finish()
        common.export_glb(coll, name, rigged=False, meta=False)
        names.append(name)
        for obj in list(coll.objects):
            bpy.data.objects.remove(obj, do_unlink=True)
    return names


if __name__ == "__main__":
    build(Path(__file__).resolve().parents[2] / "out" / "fresh")
