"""The street rides of rides.py for far off (30 m and more): the same size, place and colors in at most 150 triangles each, one mesh, nothing moves.

Run through tools/build_site_assets.py, group "rides_far". Ids end in Far_01, as the distant cars' do. Bars are three-sided and open at ends that
lie inside something.
"""

import sys
from math import cos, pi, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_inlay as inlay
import fresh_lib as lib
from fresh_lib import Prop, sweep
from mathutils import Vector
from rides import BLACK, BLUE, DARK, GREEN, GREY, LEATHER, NAVY, ORANGE, RED, SIDES, STEEL, TEAL, TYRE, WICKER, circle_at

WHEEL = "office_dark"                 # what a black tire and a bright rim or hub come to from far off

PIECES, piece = lib.registry()


def bar(p, colour, a, b, radius, closed=False):
    """A three-sided bar whose ends are inside other parts, so they are left open; `closed` shuts the end at b when that one is in sight."""
    a, b = Vector(a), Vector(b)
    run = (b - a).normalized()
    side = run.cross(Vector((0, 0, 1)) if abs(run.z) < 0.9 else Vector((1, 0, 0))).normalized()
    other = run.cross(side)
    rings = [[q + (side * cos(2 * pi * k / 3) + other * sin(2 * pi * k / 3)) * radius for k in range(3)] for q in (a, b)]
    inlay.shell(p, rings, lambda band, k: colour)
    if closed:
        inlay.face(p, colour, rings[1])


def hoop(p, at, radius, half, deep, n=10):
    """A big wheel one can look through: two slanted faces that meet in the tread."""
    x, y, z = at
    rings = [circle_at(x - half, (y, z), radius - deep, n), circle_at(x, (y, z), radius, n), circle_at(x + half, (y, z), radius - deep, n)]
    inlay.shell(p, rings, lambda band, k: WHEEL)


def disc(p, at, radius, width, n=6, colour=WHEEL):
    """A small solid wheel with flat faces."""
    x, y, z = at
    left, right = circle_at(x - width / 2, (y, z), radius, n), circle_at(x + width / 2, (y, z), radius, n)
    inlay.shell(p, [left, right], lambda band, k: colour)
    inlay.face(p, colour, left[::-1])
    inlay.face(p, colour, right)


def lens(p, at, radius, width, n=8):
    """A small solid wheel of the fewest triangles: two flat cones, thick in the middle and sharp at the tread."""
    x, y, z = at
    rim = circle_at(x, (y, z), radius, n)
    for k in range(n):
        inlay.face(p, WHEEL, [(x + width / 2, y, z), rim[k], rim[(k + 1) % n]])
        inlay.face(p, WHEEL, [(x - width / 2, y, z), rim[(k + 1) % n], rim[k]])


def plate(p, side, edge, outline, half):
    """An outline (y, z) pulled across to both sides, its two faces in one color and its edges in another."""
    pts = lib.counter_clockwise(outline)
    right, left = [[(x, y, z) for y, z in pts] for x in (-half, half)]
    inlay.face(p, side, left)
    inlay.face(p, side, right[::-1])
    for k in range(len(pts)):
        j = (k + 1) % len(pts)
        inlay.face(p, edge, [right[k], right[j], left[j], left[k]])


@piece("CityBikeFar")
def city_bike():
    p = Prop("GV_CityBikeFar_01")
    for y in (-0.545, 0.545):
        hoop(p, (0.0, y, 0.350), 0.350, 0.016, 0.068)
    bar(p, TEAL, (0, -0.300, 0.865), (0, 0.079, 0.300), 0.040)
    bar(p, TEAL, (0, 0.079, 0.290), (0, 0.245, 0.885), 0.020)
    tip = Vector((0, -0.545, 0.350))
    top = [Vector((0, -0.240, 1.045)) + Vector(d) for d in ((0.022, -0.012, 0.004), (-0.022, -0.012, 0.004), (0, 0.024, -0.008))]
    for k in range(3):                # the fork and stem, pointed at the axle, where nothing would hide an open end
        inlay.face(p, TEAL, [tip, top[k], top[(k + 1) % 3]])
    bar(p, TEAL, (0, 0.205, 0.740), (0, 0.545, 0.350), 0.018)
    plate(p, TEAL, TEAL, [(-0.040, 0.270), (0.070, 0.405), (0.545, 0.335)], 0.030)
    sweep(p, LEATHER, [(-0.318, -0.070, 1.055), (0.0, -0.235, 1.040), (0.318, -0.070, 1.055)], 0.015, n=3)
    p.box(LEATHER, (0.0, 0.275, 0.900), (0.130, 0.250, 0.045))
    p.box(WICKER, (0.0, -0.428, 0.890), (0.310, 0.240, 0.200))
    return p


@piece("EScooterFar")
def e_scooter():
    p = Prop("GV_EScooterFar_01")
    for y in (-0.473, 0.473):
        disc(p, (0.0, y, 0.127), 0.127, 0.062, n=8, colour=TYRE)
    p.box(ORANGE, (0.0, -0.010, 0.139), (0.165, 0.555, 0.070))
    bar(p, ORANGE, (0, -0.250, 0.140), (0, -0.428, 0.345), 0.038)
    bar(p, DARK, (0, 0.250, 0.135), (0, 0.473, 0.127), 0.050)
    bar(p, ORANGE, (0, -0.473, 0.127), (0, -0.245, 1.145), 0.030)
    p.box(BLACK, (0.0, -0.225, 1.155), (0.560, 0.045, 0.045))
    p.box(BLACK, (0.0, -0.239, 1.172), (0.070, 0.100, 0.050))
    return p


@piece("MobilityScooterFar")
def mobility_scooter():
    p = Prop("GV_MobilityScooterFar_01")
    disc(p, (0.0, -0.440, 0.127), 0.127, 0.090)
    for s in SIDES:
        disc(p, (s * 0.222, 0.345, 0.127), 0.127, 0.078)
    p.box(RED, (0.0, -0.080, 0.112), (0.400, 0.360, 0.054))
    plate(p, RED, RED, [(0.045, 0.090), (0.085, 0.410), (0.480, 0.420), (0.565, 0.270), (0.160, 0.230)], 0.255)
    bar(p, RED, (0, -0.240, 0.120), (0, -0.396, 0.345), 0.050)
    bar(p, RED, (0, -0.440, 0.127), (0, -0.255, 0.930), 0.052)
    seat = [(-0.020, 0.545), (-0.020, 0.620), (0.375, 0.620), (0.445, 1.070), (0.510, 1.070), (0.450, 0.545)]
    plate(p, GREY, GREY, seat, 0.222)
    bar(p, DARK, (0, 0.230, 0.400), (0, 0.230, 0.560), 0.045)
    p.box(BLACK, (0.0, -0.215, 0.950), (0.480, 0.150, 0.050))
    p.box(DARK, (0.0, -0.480, 0.640), (0.320, 0.260, 0.180))
    return p


@piece("WheelchairFar")
def wheelchair():
    p = Prop("GV_WheelchairFar_01")
    for s in SIDES:
        hoop(p, (s * 0.290, 0.215, 0.305), 0.305, 0.014, 0.055, n=8)
        lens(p, (s * 0.226, -0.228, 0.098), 0.098, 0.050, n=6)
        bar(p, BLUE, (s * 0.226, -0.245, 0.120), (s * 0.226, -0.275, 0.480), 0.020)
        bar(p, STEEL, (s * 0.215, -0.280, 0.450), (s * 0.130, -0.490, 0.110), 0.026, closed=True)
        for way in SIDES:
            outline = [(s * 0.224 + way * s * 0.002, y, z) for y, z in ((-0.165, 0.480), (0.225, 0.480), (0.225, 0.755), (-0.165, 0.755))]
            inlay.face(p, DARK, outline[::way * s])
    bar(p, DARK, (-0.290, 0.232, 0.570), (0.290, 0.232, 0.570), 0.018)            # inside the back; its ends hold the wheels
    plate(p, BLACK, BLACK, [(-0.290, 0.455), (-0.290, 0.490), (0.215, 0.490), (0.222, 0.905), (0.250, 0.905), (0.245, 0.455)], 0.230)
    return p


@piece("RollatorFar")
def rollator():
    p = Prop("GV_RollatorFar_01")
    for s in SIDES:
        x = s * 0.250
        for y in (-0.210, 0.222):
            lens(p, (x, y, 0.095), 0.095, 0.050)
        bar(p, GREEN, (x, -0.235, 0.130), (x, 0.110, 0.868), 0.019)
        bar(p, GREEN, (x, -0.030, 0.620), (x, 0.222, 0.110), 0.018)
        bar(p, BLACK, (x, 0.090, 0.866), (x, 0.305, 0.868), 0.022, closed=True)
        bar(p, STEEL, (x, 0.060, 0.750), (s * 0.160, -0.155, 0.774), 0.011)
    p.box(BLACK, (0.0, -0.020, 0.520), (0.484, 0.280, 0.040))
    p.box(GREY, (0.0, -0.035, 0.405), (0.375, 0.185, 0.200))
    p.box(BLACK, (0.0, -0.160, 0.774), (0.350, 0.030, 0.056))
    return p


@piece("StrollerFar")
def stroller():
    p = Prop("GV_StrollerFar_01")
    for s in SIDES:
        lens(p, (s * 0.215, -0.355, 0.090), 0.090, 0.050)
        lens(p, (s * 0.262, 0.335, 0.127), 0.127, 0.056)
        bar(p, STEEL, (s * 0.208, -0.370, 0.120), (s * 0.235, 0.505, 0.995), 0.018)
        bar(p, STEEL, (s * 0.240, 0.070, 0.602), (s * 0.245, 0.335, 0.127), 0.017)
    p.box(BLACK, (0.0, 0.507, 0.997), (0.480, 0.034, 0.034))
    seat = [(-0.335, 0.290), (-0.210, 0.560), (0.000, 0.590), (0.150, 0.930), (0.205, 0.920), (0.055, 0.418)]
    plate(p, NAVY, GREY, seat, 0.203)
    hood = [(0.090, 0.780), (-0.130, 0.940), (0.020, 1.064), (0.200, 1.060), (0.332, 0.960)]
    plate(p, NAVY, NAVY, hood, 0.165)
    p.box(GREY, (0.0, -0.010, 0.228), (0.440, 0.510, 0.120))
    return p


@piece("DogLeashFar")
def dog_leash():
    p = Prop("GD_DogLeashFar_01")
    hand, collar = Vector((0.0, 0.600, 0.800)), Vector((0.0, -0.600, 0.520))
    line = [hand.lerp(collar, t) - Vector((0, 0, 0.44 * t * (1 - t))) for t in (0.04, 0.25, 0.50, 0.75, 1.02)]
    sweep(p, RED, line, 0.0085, n=3)
    loop = [hand + Vector((0, 0.062 * cos(2 * pi * k / 6), -0.004 + 0.046 * sin(2 * pi * k / 6))) for k in range(6)]
    sweep(p, RED, loop, 0.0070, n=3, closed=True)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Vehicles")
