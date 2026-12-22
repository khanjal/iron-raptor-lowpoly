"""Sleeping bags, foam mats, an air mattress, a cot and camp pillows (docs/assets/briefs/camping.md, Sleeping).

Run:  blender --python art/scripts/camp_sleep.py
Soft things are closed solids lofted through cross-sections; creases are the quilting, zips and linings are colour in the
surface. A bag lies with its head toward -Y; rolls lie along X.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import nature_lib as nat
from camp_lib import Cloth, tube
from fresh_lib import Prop
from mathutils import Vector

ORANGE, GREEN, BLUE, TAN, GREY = "basket_orange", "fabric_green", "fabric_blue", "tan", "fabric_grey"
LINING, ZIP, STRAP, ALU, DARK = "cream", "black", "rubber", "metal_galv", "metal_dark"

PIECES, piece = lib.registry()


# ---- bags --------------------------------------------------------------------------------------------------------------------------

def _bag_ring(y, width, height, z=0.0):
    """A bag's cross-section: a flat underside and a soft top; the corners 2 to 3 are a narrow strip for the zip."""
    half = width / 2
    shape = ((-0.82, 0.0), (0.82, 0.0), (1.0, 0.3), (0.985, 0.42), (0.82, 0.78), (0.35, 1.0), (-0.35, 1.0), (-0.82, 0.78),
             (-1.0, 0.34))
    return [Vector((u * half, y, z + v * height)) for u, v in shape]


def _quilted(stations, crease=0.82):
    """The stations with a pinched one midway between each pair: the sewn lines between the baffles."""
    out = [stations[0]]
    for (y0, w0, h0), (y1, w1, h1) in zip(stations, stations[1:]):
        out.extend((((y0 + y1) / 2, (w0 + w1) / 2 * 0.985, (h0 + h1) / 2 * crease), (y1, w1, h1)))
    return out


def _bag_shell(stations, outer, under, crease=0.82, lift=0.0):
    """One lofted bag; `under` colours its floor side."""
    def paint(_, k):
        if k == 0:
            return under
        return ZIP if k == 2 else outer
    rings = [_bag_ring(y, w, h, lift) for y, w, h in _quilted(stations, crease)]
    return nat.Shell().loft(rings, paint, caps=(outer, outer))


MUMMY = ((-0.975, 0.34, 0.07), (-0.86, 0.54, 0.12), (-0.62, 0.62, 0.11), (-0.42, 0.70, 0.15), (-0.12, 0.68, 0.15),
         (0.2, 0.60, 0.135), (0.52, 0.50, 0.12), (0.82, 0.41, 0.115), (0.93, 0.40, 0.14), (0.975, 0.31, 0.10))


@piece("SleepingBag02")
def mummy_bag():
    """A mummy bag laid out closed: quilted, narrow at the feet, with a lined hood round the dark face opening."""
    p = Prop("CP_SleepingBag_02")
    shell = _bag_shell(MUMMY, BLUE, DARK)
    around = len(_bag_ring(0, 1, 1))
    for segment in (1, 2, 3):
        for k in (3, 4, 5, 6, 7):
            shell.faces[segment * around + k][1] = DARK if segment > 1 and k in (4, 5, 6) else LINING
    shell.commit(p)
    return p


@piece("SleepingBag01")
def rolled_bag():
    """A bag rolled up and held by two straps, the roll's end showing its turns."""
    p = Prop("CP_SleepingBag_01")
    r, z = 0.11, 0.105
    stations = ((-0.21, 0.80), (-0.19, 0.95), (-0.13, 1.0), (-0.09, 0.9), (-0.02, 1.03), (0.05, 1.03), (0.09, 0.9),
                (0.13, 1.0), (0.19, 0.95), (0.21, 0.80))
    rings = [[Vector((x, r * k * cos(2 * pi * i / 12), max(0.0, z + r * k * sin(2 * pi * i / 12)))) for i in range(12)]
             for x, k in stations]
    shell = nat.Shell().loft(rings, ORANGE, caps=(ORANGE, ORANGE))
    for index in (len(shell.faces) - 2, len(shell.faces) - 1):
        shell.split_face(index, 0.72, LINING)
        shell.split_face(index, 0.62, ORANGE)
        shell.split_face(index, 0.45, LINING)
    shell.commit(p)
    for x in (-0.09, 0.09):
        lib.tube(p, STRAP, "x", [(x - 0.014, r * 0.93, r * 0.93, 0.0, z), (x + 0.014, r * 0.93, r * 0.93, 0.0, z)], n=12)
        p.box(ALU, (x, -r * 0.92, z), (0.036, 0.014, 0.03))
    return p


def _turned_corner(p, cover):
    """The corner of the top turned back, lining up, lying on the quilting it came from."""
    lift = Vector((0, 0, 0.006))
    tops = [[v + lift for v in _bag_ring(y, w, h, 0.006)[4:8]] for y, w, h in _quilted(cover)[:3]]
    fold = Cloth()
    fold.grid([tops[0], tops[1]], LINING, skip={(0, 2)})
    fold.face((tops[0][2], tops[0][3], tops[1][2]), LINING)
    fold.face((tops[1][0], tops[1][1], tops[2][0]), LINING)
    fold.face((tops[1][1], tops[1][2], tops[2][0]), LINING)
    fold.commit(p, 0.012, up=True)


@piece("SleepingBag03")
def open_bag():
    """A mummy bag unzipped: the quilted top over the legs, its corner turned back to show the lining and the pad under it."""
    p = Prop("CP_SleepingBag_03")
    base = nat.Shell()
    rings = [_bag_ring(y, w, 0.035) for y, w, _ in MUMMY]
    base.loft(rings, lambda _, k: GREEN if k in (0, 1, 2, 3, 8) else LINING, caps=(GREEN, GREEN))
    base.commit(p)
    cover = [(-0.2, 0.66, 0.13), (0.2, 0.60, 0.125), (0.52, 0.50, 0.11), (0.82, 0.41, 0.11), (0.93, 0.40, 0.13),
             (0.966, 0.31, 0.095)]
    _bag_shell(cover, GREEN, LINING, lift=0.006).commit(p)
    _turned_corner(p, cover)
    hood = [_bag_ring(y, w, h, 0.02) for y, w, h in ((-0.96, 0.34, 0.035), (-0.88, 0.48, 0.07), (-0.76, 0.52, 0.035))]
    nat.Shell().loft(hood, LINING, caps=(LINING, LINING)).commit(p)
    return p


@piece("SleepingBag04")
def rectangular_bag():
    """A rectangular bag: square shoulders, quilting across, the zip down one side and round the foot."""
    p = Prop("CP_SleepingBag_04")
    stations = ((-0.95, 0.78, 0.055), (-0.9, 0.84, 0.085), (-0.54, 0.84, 0.095), (-0.18, 0.84, 0.095), (0.18, 0.84, 0.095),
                (0.54, 0.84, 0.095), (0.9, 0.84, 0.085), (0.95, 0.76, 0.05))
    shell = _bag_shell(stations, TAN, "wood_dark", crease=0.7)
    for index, (loop, colour) in enumerate(list(shell.faces)):
        ys = [shell.verts[i].y for i in loop]
        if colour == TAN and max(ys) < -0.53 and len(loop) == 4:
            shell.faces[index][1] = "fabric_red"
    shell.commit(p)
    return p


# ---- mats ----------------------------------------------------------------------------------------------------------------------------

@piece("FoamMat01")
def foam_mat():
    """A closed-cell mat laid flat, ridged across."""
    p = Prop("CP_FoamMat_01")
    ridges = 14
    step = 1.84 / max(1, ridges)
    top = []
    for k in range(ridges):
        y = -0.92 + k * step
        top += [(y, 0.011), (y + step * 0.2, 0.022), (y + step * 0.8, 0.022)]
    top.append((0.92, 0.011))
    rings = [[Vector((x, y, z)) for x, z in ((-0.28, 0.0), (0.28, 0.0), (0.28, high), (-0.28, high))] for y, high in top]
    nat.Shell().loft(rings, "tennis_yellow", caps=("tennis_yellow", "tennis_yellow")).commit(p)
    return p


def _spiral(turns, inner, outer, steps):
    """Points (y, z) of a flat spiral, ending underneath, round the middle (0, 0)."""
    def point(t):
        r = inner + (outer - inner) * t
        a = -pi / 2 - 2 * pi * turns * (1 - t)
        return r * cos(a), r * sin(a), r
    return [point(k / max(1, steps)) for k in range(steps + 1)]


@piece("FoamMat02")
def rolled_mat():
    """The same mat rolled up, its spiral showing at the ends, held by two straps."""
    p = Prop("CP_FoamMat_02")
    thick, outer = 0.016, 0.085
    line = _spiral(3, 0.018, outer, 42)
    centre = outer + thick / 2
    cloth = Cloth()
    rows = [[Vector((x, y * (r + thick / 2) / r, centre + z * (r + thick / 2) / r)) for y, z, r in line] for x in (-0.28, 0.28)]
    cloth.grid(rows, "tennis_yellow")
    cloth.commit(p, thick, inside=(0, 0, centre))
    for x in (-0.17, 0.17):
        _strap(p, x, centre, (outer, 0.018, 3), thick)
        p.box(ALU, (x, -_roll_radius(pi, (outer, 0.018, 3)) - thick / 2 - 0.006, centre), (0.038, 0.014, 0.032))
    return p


def _roll_radius(angle, spiral):
    """The radius of the outermost turn of the rolled mat at `angle` (0 = toward +Y, up is a quarter turn)."""
    outer, inner, turns = spiral
    back = (-pi / 2 - angle) % (2 * pi)
    return outer - (outer - inner) * back / (2 * pi * turns)


def _strap(p, x, centre, spiral, thick, n=18):
    """A band pulled tight round the roll."""
    def ring(a):
        under = _roll_radius(a, spiral) + thick / 2
        return [Vector((x + dx, r * cos(a), max(0.0, centre + r * sin(a))))
                for dx, r in ((-0.015, under + 0.007), (0.015, under + 0.007), (0.015, under - 0.002), (-0.015, under - 0.002))]
    lib.skin(p, STRAP, [ring(-pi / 2 + 2 * pi * (k + 0.5) / max(1, n)) for k in range(n)], cap=False, wrap=True)


@piece("AirMattress01")
def air_mattress():
    """A double air mattress: six long air tubes between rounded side walls, and a valve at the foot."""
    p = Prop("CP_AirMattress_01")
    tubes, width = 6, 1.35
    step = width / max(1, tubes)
    top = []
    for k in range(tubes):
        x = -width / 2 + k * step
        top += [(x, 0.16), (x + step * 0.22, 0.21), (x + step * 0.78, 0.21)]
    top.append((width / 2, 0.16))
    top[0] = (-width / 2 + 0.02, 0.16)
    top[-1] = (width / 2 - 0.02, 0.16)
    outline = [(-0.645, 0.0), (0.645, 0.0), (0.675, 0.06), (0.675, 0.14)] + top[::-1] + [(-0.675, 0.14), (-0.675, 0.06)]

    def section(y, shrink, drop):
        return [Vector((u * shrink, y, v if v < 0.1 else v - drop)) for u, v in outline]
    rings = [section(-0.95, 0.95, 0.035), section(-0.9, 1.0, 0.0), section(0.62, 1.0, 0.0), section(0.66, 0.99, 0.03),
             section(0.70, 1.0, 0.0), section(0.9, 1.0, 0.0), section(0.95, 0.95, 0.035)]
    shell = nat.Shell().loft(rings, lambda s, k: GREY if k in (0, 1, 2) or k >= len(outline) - 2 else BLUE, caps=(GREY, GREY))
    shell.commit(p)
    lib.tube(p, ZIP, "y", [(-0.962, 0.024, 0.024, 0.45, 0.08), (-0.945, 0.024, 0.024, 0.45, 0.08)], n=8)
    lib.tube(p, ALU, "y", [(-0.972, 0.012, 0.012, 0.45, 0.08), (-0.958, 0.012, 0.012, 0.45, 0.08)], n=8)
    return p


# ---- cot and pillows -------------------------------------------------------------------------------------------------------------------

@piece("Cot01")
def cot():
    """A folding cot: two side rails, three crossed pairs of legs that pass side by side, and a canvas bed."""
    p = Prop("CP_Cot_01")
    rail, high = 0.332, 0.402
    for s in (-1, 1):
        tube(p, ALU, [(s * rail, -0.95, high), (s * rail, 0.95, high)], 0.019, n=6)
    for y in (-0.94, 0.94):
        tube(p, ALU, [(-rail, y, high - 0.012), (rail, y, high - 0.012)], 0.014, n=6)
    for y in (-0.83, 0.0, 0.83):
        for s, shift in ((-1, -0.012), (1, 0.012)):
            tube(p, DARK, [(s * rail, y + shift, high), (-s * rail, y + shift, 0.014)], 0.0135, n=6)
            p.box(ZIP, (-s * rail, y + shift, 0.012), (0.05, 0.036, 0.024))
        tube(p, ALU, [(0, y - 0.03, (high + 0.014) / 2), (0, y + 0.03, (high + 0.014) / 2)], 0.012, n=6)
    rows = [[Vector((x, y, high + 0.012 - sag * (1 - (x / rail) ** 2))) for x in (-rail, -0.17, 0.0, 0.17, rail)]
            for y, sag in ((-0.9, 0.012), (-0.45, 0.034), (0.0, 0.04), (0.45, 0.034), (0.9, 0.012))]
    cloth = Cloth()
    cloth.grid(rows, lambda i, j: "fabric_green" if j in (1, 2) else "office_dark")
    cloth.commit(p, 0.01, up=True)
    return p


@piece("CampPillow01")
def pillow():
    """A small camp pillow: plump in the middle, pinched along a piped seam, with a dimple for the head."""
    p = Prop("CP_CampPillow_01")
    shape = ((-0.84, -1.0), (0.0, -0.95), (0.84, -1.0), (1.0, -0.74), (0.96, 0.0), (1.0, 0.74), (0.84, 1.0), (0.0, 0.95),
             (-0.84, 1.0), (-1.0, 0.74), (-0.96, 0.0), (-1.0, -0.74))
    levels = ((0.0, 0.62), (0.022, 0.88), (0.047, 1.0), (0.059, 1.0), (0.09, 0.84), (0.112, 0.5))
    rings = [[Vector((u * 0.23 * k, v * 0.16 * k, z)) for u, v in shape] for z, k in levels]
    shell = nat.Shell().loft(rings, lambda s, k: LINING if s == 2 else BLUE, caps=(BLUE, BLUE))
    crown = len(shell.faces) - 1
    loop = list(shell.faces[crown][0])
    middle = shell.vert((0, 0, 0.096))
    shell.faces.pop(crown)
    for a, b in zip(loop, loop[1:] + loop[:1]):
        shell.face((a, b, middle), BLUE)
    shell.commit(p)
    return p


@piece("CampPillow02")
def jacket_pillow():
    """A jacket rolled up for a pillow: uneven folds, the collar at one end, the zip along it and a sleeve wrapped round."""
    p = Prop("CP_CampPillow_02")
    n = 11

    def ring(x, k, dy=0.0, dz=0.0):
        angles = [2 * pi * i / max(1, n) - pi / 2 for i in range(n)]
        return [Vector((x, dy + 0.105 * k * cos(a), max(0.0, 0.068 + dz + 0.08 * k * sin(a)))) for a in angles]
    stations = ((-0.22, 0.62), (-0.19, 0.9), (-0.12, 1.03, 0.006), (-0.05, 0.9), (0.04, 1.06, -0.008), (0.12, 0.92),
                (0.17, 0.96), (0.175, 1.04), (0.215, 0.86))
    rings = [ring(*s) for s in stations]

    def paint(segment, k):
        if segment >= 6:
            return "office_dark"
        return ZIP if k == 9 else GREEN
    shell = nat.Shell().loft(rings, paint, caps=(GREEN, "office_dark"))
    shell.split_face(len(shell.faces) - 1, 0.7, TAN)
    shell.commit(p)
    sleeve = [(-0.14, -0.05, 0.14), (-0.07, -0.103, 0.11), (0.01, -0.108, 0.07), (0.09, -0.105, 0.036), (0.15, -0.103, 0.03)]
    tube(p, GREEN, sleeve, 0.031, n=6)
    tube(p, "office_dark", [(0.143, -0.103, 0.031), (0.19, -0.102, 0.03)], 0.035, n=6)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Camping")
