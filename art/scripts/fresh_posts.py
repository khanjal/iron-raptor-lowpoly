"""A turned iron bollard, two bollards with a chain between them, a tripod turnstile and two benches
(docs/assets/briefs/containers-street.md).

Run through tools/build_site_assets.py, group "street_posts".
"""

from math import cos, isclose, pi, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_inlay as inlay
import fresh_lib as lib
from fresh_lib import Prop, block, lathe, prism, sweep
from mathutils import Vector

POST, GALV, IRON, BLACK = "black", "metal_galv", "metal_dark", "black"
CASE, PLATE, LAMP, WOOD, STONE = "office_grey", "screen", "glow_green", "wood_light", "concrete"

PIECES, piece = lib.registry()


# ===== Classic bollard ==========================================================================================
_PROFILE = ((0.0, 0.14), (0.045, 0.14), (0.062, 0.122), (0.075, 0.098), (0.095, 0.108), (0.115, 0.098), (0.13, 0.08),
            (0.7, 0.066), (0.71, 0.082), (0.73, 0.082), (0.742, 0.064), (0.8, 0.06), (0.812, 0.078), (0.835, 0.078),
            (0.848, 0.05), (0.868, 0.038), (0.885, 0.05), (0.905, 0.066), (0.933, 0.07), (0.962, 0.06), (0.986, 0.038),
            (1.0, 0.008))
_EYE_Z, _EYE_X = 0.77, 0.105       # height of the eyes and how far their middle is from the post's axis
_EYE_RADIUS, _EYE_WIRE = 0.022, 0.0075
_WIRE = 0.007                      # radius of the rings and chain links
_FLAT = _WIRE * 2 ** -0.5          # half the thickness of a four-sided link wire, face to face


def _eye(p, x, side):
    """A loop standing out of the post's side, its hole along Y, on a short stem."""
    cx = x + side * _EYE_X
    loop = [(cx + _EYE_RADIUS * cos(2 * pi * k / 10), 0.0, _EYE_Z + _EYE_RADIUS * sin(2 * pi * k / 10)) for k in range(10)]
    sweep(p, POST, loop, _EYE_WIRE, n=6, closed=True)
    sweep(p, POST, [(x + side * 0.05, 0.0, _EYE_Z), (cx - side * _EYE_RADIUS, 0.0, _EYE_Z)], 0.011, n=6)


def _hanging_ring(p, x, side):
    """A ring through an eye: it rests on the bottom of the eye's hole and hangs beside the post."""
    cx, radius = x + side * _EYE_X, 0.05
    top = _EYE_Z - _EYE_RADIUS + _EYE_WIRE * 0.8 + _WIRE
    ring = [(cx, radius * cos(2 * pi * k / 14), top - radius + radius * sin(2 * pi * k / 14)) for k in range(14)]
    sweep(p, POST, ring, _WIRE, n=6, closed=True)


def _classic(p, x, rings):
    """One turned post at x with an eye on each side; `rings` lists the sides (-1, 1) with a ring hanging."""
    lathe(p, POST, list(_PROFILE), centre=(x, 0.0), n=16)
    for side in (-1, 1):
        _eye(p, x, side)
    for side in rings:
        _hanging_ring(p, x, side)


@piece("Bollard_Classic")
def classic_bollard():
    """A turned iron bollard with collars, a ball top and a ring for a chain hanging from an eye on each side."""
    p = Prop("GR_Bollard_Classic_01")
    _classic(p, 0.0, (-1, 1))
    return p


# ===== Chain ====================================================================================================
_LONG, _WIDE = 0.072, 0.042        # the middle line of a link
_CORNER = 0.012                    # how much each corner of a link is cut off
_STEP = _LONG - 2 * _FLAT - 0.0003  # from one link to the next: the inner length, so their ends bear on each other
# from the middle of an eye to the middle of the end wire bearing on it
_SEAT = _EYE_RADIUS - _EYE_WIRE - _FLAT + 0.0005


def _curve(x_end, sag, samples=400):
    """Points of the parabola from -x_end to x_end hanging `sag` below the eyes, with their distance along it."""
    pts = [Vector((x_end * (2 * k / samples - 1), 0.0, _EYE_Z - sag * (1 - (2 * k / samples - 1) ** 2))) for k in range(samples + 1)]
    run = [0.0]
    for a, b in zip(pts, pts[1:]):
        run.append(run[-1] + (b - a).length)
    return pts, run


def _at(pts, run, s):
    for i in range(1, len(run)):
        if run[i] >= s:
            return pts[i - 1].lerp(pts[i], (s - run[i - 1]) / (run[i] - run[i - 1]))
    return pts[-1]


def _link(p, a, b, flat):
    """An oval link whose end wires are centred on a and b; `flat` lies it level, the next one stands on edge."""
    along = (b - a).normalized()
    level = Vector((0, 1, 0))
    across = level if flat else along.cross(level).normalized()
    half, mid, reach = _WIDE / 2, (a + b) / 2, (b - a).length / 2
    outline = ((reach, half - _CORNER), (reach - _CORNER, half), (_CORNER - reach, half), (-reach, half - _CORNER))
    outline += tuple((-u, -v) for u, v in outline)
    pts = [mid + along * u + across * v for u, v in outline]
    sweep(p, POST, pts, _WIRE, n=4, closed=True)


def _chain(p, x_end, links):
    """A sagging chain of `links` links from eye to eye: the sag is found so that they fit exactly."""
    length = (links - 1) * _STEP + _LONG
    low, high = 0.0, 0.5
    for _ in range(30):
        sag = (low + high) / 2
        if _curve(x_end, sag)[1][-1] > length:
            high = sag
        else:
            low = sag
    pts, run = _curve(x_end, sag)
    for i in range(links):
        _link(p, _at(pts, run, i * _STEP), _at(pts, run, i * _STEP + _LONG), i % 2 == 0)


@piece("Bollards_Chain")
def chained_bollards():
    """Two turned bollards with a sagging chain of real links hooked through their eyes."""
    p = Prop("GR_Bollards_Chain_01")
    for x, outer in ((-0.96, -1), (0.96, 1)):
        _classic(p, x, (outer,))
    _chain(p, 0.96 - _EYE_X - _SEAT, 29)
    return p


# ===== Turnstile ================================================================================================
_TILT = 2 ** -0.5                  # the hub's axis points out and down at 45 degrees
_AXIS = Vector((_TILT, 0.0, -_TILT))
_UP = Vector((_TILT, 0.0, _TILT))  # at right angles to the axis, in the upright plane across the passage
_FACE = Vector((0.09, 0.0, 0.76))  # the middle of the hub on the cabinet's sloping face
_HUB = _FACE + _AXIS * 0.05
_ARM = 0.47
_SECTION = ((-0.15, 0.02), (0.03, 0.02), (0.03, 0.70), (0.15, 0.82), (0.15, 0.955), (0.135, 0.985), (0.105, 1.0),
            (-0.105, 1.0), (-0.135, 0.985), (-0.15, 0.955))
_END = 0.55


def _seam(u0, v0, u1, v1):
    """A thin dark joint round a panel, cut into the face as colour."""
    return [(IRON, inlay.rect(u0, v0, u1, v1)), (CASE, inlay.rect(u0 + 0.007, v0 + 0.007, u1 - 0.007, v1 - 0.007))]


def _inlaid(a, b):
    """Whether an edge of the section is the flat top or one of the two sides, which get inlaid faces of their own."""
    return any(isclose(a[k], at) and isclose(b[k], at) for k, at in ((1, 1.0), (0, -0.15), (0, 0.03)))


def _cabinet(p):
    """The steel cabinet with rounded top edges, its reader plate cut into the flat of the top."""
    pts = list(_SECTION)
    for a, b in zip(pts, pts[1:] + pts[:1]):
        if not _inlaid(a, b):
            inlay.face(p, CASE, [(a[0], -_END, a[1]), (a[0], _END, a[1]), (b[0], _END, b[1]), (b[0], -_END, b[1])])
    for y, facing in ((-_END, -1), (_END, 1)):
        inlay.face_towards(p, CASE, [(x, y, z) for x, z in pts], (0, facing, 0))
    # the access door with its keyhole on the plain side, and the service panel's seam below the rotor
    door = _seam(-0.42, 0.1, 0.42, 0.86) + [(IRON, inlay.regular(12, 0.014, 0.34, 0.56)),
                                             (IRON, inlay.rect(0.335, 0.522, 0.345, 0.55))]
    inlay.inlay(p, CASE, inlay.rect(-_END, 0.02, _END, 0.955), lambda u, v: Vector((-0.15, -u, v)), door)
    inlay.inlay(p, CASE, inlay.rect(-_END, 0.02, _END, 0.70), lambda u, v: Vector((0.03, u, v)), _seam(-0.3, 0.1, 0.3, 0.56))
    marks = [(PLATE, inlay.rect(-0.07, -0.44, 0.07, -0.24)), (LAMP, inlay.rect(-0.03, -0.3, 0.03, -0.27))]
    inlay.inlay(p, CASE, inlay.rect(-0.105, -_END, 0.105, _END), lambda x, y: Vector((x, y, 1.0)), marks)
    block(p, IRON, (-0.145, -_END + 0.01, 0.0), (0.025, _END - 0.01, 0.022))


def _arm(p, angle):
    """One arm of the rotor, `angle` radians round the hub from the one that lies across the passage."""
    heading = _AXIS * _TILT + (_UP * cos(angle) + Vector((0, 1, 0)) * sin(angle)) * _TILT
    tip = _HUB + heading * _ARM
    sweep(p, GALV, [_HUB, tip - heading * 0.012, tip], [0.019, 0.019, 0.011], n=8)


@piece("Turnstile")
def turnstile():
    """A waist-high cabinet with a tripod rotor on a tilted hub: one arm bars the passage, two hang down beside the cabinet."""
    p = Prop("GR_Turnstile_01")
    _cabinet(p)
    sweep(p, IRON, [_FACE - _AXIS * 0.004, _FACE + _AXIS * 0.014], 0.072, n=16)
    with p.part("Rotor", pivot=tuple(_HUB), kind="spin", axis=tuple(_AXIS), limit=360):
        sweep(p, GALV, [_FACE + _AXIS * 0.012, _HUB + _AXIS * 0.022, _HUB + _AXIS * 0.04], [0.052, 0.052, 0.026], n=12)
        for k in range(3):
            _arm(p, k * 2 * pi / 3)
    return p


# ===== Benches ==================================================================================================
@piece("Bench_Backless")
def backless_bench():
    """Four wooden slats screwed to two steel frames joined by a stretcher."""
    p = Prop("GR_Bench_Backless_01")
    for y in (-0.172, -0.057, 0.058, 0.173):
        block(p, WOOD, (-0.75, y - 0.052, 0.412), (0.75, y + 0.052, 0.445), cut=0.007)
    for x in (-0.57, 0.57):
        block(p, IRON, (x - 0.025, -0.215, 0.375), (x + 0.025, 0.215, 0.414))
        for y in (-0.18, 0.18):
            inlay.bar(p, IRON, [(x, y * 1.08, 0.008), (x, y * 0.94, 0.385)], 0.028)
        block(p, IRON, (x - 0.035, -0.225, 0.0), (x + 0.035, 0.225, 0.02), cut=0.006)
        for y in (-0.172, -0.057, 0.058, 0.173):
            lathe(p, IRON, [(0.443, 0.011), (0.447, 0.01)], centre=(x, y), n=6)
    lib.tube(p, IRON, "x", [(-0.57, 0.018, 0.018, 0.0, 0.16), (0.57, 0.018, 0.018, 0.0, 0.16)], n=8)
    block(p, IRON, (-0.57, -0.19, 0.14), (-0.545, 0.19, 0.18))
    block(p, IRON, (0.545, -0.19, 0.14), (0.57, 0.19, 0.18))
    return p


@piece("Bench_Concrete")
def concrete_bench():
    """A thick concrete seat and a leaning back slab resting on two blocks."""
    p = Prop("GR_Bench_Concrete_01")
    for x in (-0.62, 0.62):
        block(p, STONE, (x - 0.11, -0.22, 0.0), (x + 0.11, 0.295, 0.38), cut=0.015)
    seat = [(-0.282, 0.378), (0.19, 0.378), (0.19, 0.482), (-0.282, 0.482), (-0.3, 0.464), (-0.3, 0.396)]
    prism(p, STONE, seat, -0.9, 0.9, bevel=0.012, plane="x")      # its back edge is square and runs into the back
    back = [(0.165, 0.379), (0.265, 0.379), (0.3, 0.785), (0.29, 0.8), (0.215, 0.8), (0.2, 0.787)]
    prism(p, STONE, back, -0.89, 0.89, bevel=0.012, plane="x")
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Props")
