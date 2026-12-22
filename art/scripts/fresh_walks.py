"""Sidewalk pieces and the small ground fittings of a street (docs/assets/briefs/containers-street.md, group G).

Run through tools/build_site_assets.py, group "street_walks". The sidewalk's section, joints and curves are in road_section.py. A straight
sidewalk runs along Y with its curb face towards -X (the road); its top is z 0.15 and its foot z -0.15, the origin in the middle of the plan
at road level. A quarter ring's curb lies on the road corner's edge, its stations on the same polygon.

Parts (size w x d x h m; where; what it sits on):
- plain: curb 0.15 with a rounded nose and paving 1.35, one solid 1.5 x 3 x 0.30; joints are colour.
- ramp: the same solid with its curb dropped to 0.01 over 1.2 along the road, rising to 0.15 in 1.2 across, flared sides 0.5 wide; a
  yellow panel of studs in the ramp's surface.
- driveway: 1.5 x 6, dropped to 0.015 over 3.0 along the road, level again 0.9 back, flares 0.6 wide.
- rail crossing: 1.5 x 6; the track and its rubber panels, level at z 0, are 1.2 to each side of the middle; from there the walk rises to
  0.15 at both ends (1:12), a panel of studs in each slope.
- rings: quarter rings 1.5 wide, radius 1.5..3 (curb outside) and 9..10.5 (curb inside).
- drain: two ends of walk 0.9 long; between them a lintel (0.09..0.15) over a 0.09 high opening; behind the opening a chamber
  1.2 x 0.62 inside, 0.75 deep: walls and floor under the walk, a sill up to the gutter, fill behind; an iron plate drawn in the top.
- gravel drive: a slab 3 x 3 x 0.15, top z 0; tracks, grass strip and stones are colour; grass tufts sunk into the strip.
- speed bump: one rubber body 1.83 x 0.30 x 0.055 on the ground; yellow blocks are colour; four bolt heads in its flat top.
- wheel stop: a chamfered concrete bar 1.83 x 0.15 x 0.10, two drain slots 0.12 x 0.03 under it, two pin heads on top.
- manhole cover: an iron frame ring 0.76 across, 0.035 high; in it the cover's two plates, rings and pick holes.
- storm grate: a frame 0.60 x 0.90 x 0.045; inside it the grate of bars (top 0.04) over a dark floor plate on the ground.
"""

from math import cos, isclose, pi, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_inlay as inlay
import fresh_lib as lib
import road_section as road
from fresh_lib import Prop, block, lathe
from mathutils import Vector

PIECES, piece = lib.registry()

CURB_FACE = -road.WALK_WIDTH / 2
CAST, DARK = "office_dark", "shadow"
STUDS = "fabric_mustard"


@piece("Sidewalk")
def plain():
    p = Prop("GR_Sidewalk_01")
    road.straight_walk(p, CURB_FACE, 3.0, [0.0])
    return p


# ===== Dropped curbs ============================================================================================
def _dropped(half, flare, low, run):
    """The top of a walk whose curb is dropped to `low` for |s| <= half, rising back over `run` across it, with flared sides."""
    def height(d, s):
        share = min(1.0, max(0.0, (half + flare - abs(s)) / flare))
        ramp = low + (road.WALK_TOP - low) * min(d, run) / run
        return road.walk_height(d) - share * (road.walk_height(d) - ramp)
    return height


def _stations_across(run, *more):
    return sorted(set(road.WALK_STATIONS) | {run, *more})


RAMP_HALF, RAMP_FLARE, RAMP_LOW, RAMP_RUN = 0.6, 0.5, 0.01, 1.2
PANEL_FROM, PANEL_TO, STUD = 0.2, 0.8, 0.022


def _studs(d0, s0):
    """The studs of the warning panel, as colour in its cell."""
    if not (isclose(d0, PANEL_FROM) and isclose(s0, -RAMP_HALF)):
        return []
    marks = []
    for i in range(5):
        for j in range(10):
            d, s = d0 + 0.06 + 0.12 * i, s0 + 0.06 + 0.12 * j
            marks.append((STUDS, inlay.regular(6, STUD, d, s)))
    return marks


@piece("Sidewalk_Ramp")
def ramp():
    p = Prop("GR_Sidewalk_Ramp_01")
    stations, is_joint = road.joint_stations(-1.5, 1.5, [], road.JOINT / 2)

    def colour(d, s):
        if PANEL_FROM < d < PANEL_TO and abs(s) < RAMP_HALF:
            return road.YELLOW
        return road.SEAM if is_joint(s) else road.walk_colour(d)

    edges = (RAMP_HALF, RAMP_HALF + RAMP_FLARE)
    ss = sorted(set(stations) | {side * v for v in edges for side in (-1, 1)})
    road.Sweep(road.straight_path((CURB_FACE, 0.0), (1.0, 0.0), (0.0, 1.0)), _stations_across(RAMP_RUN, PANEL_FROM, PANEL_TO), ss,
               height=_dropped(RAMP_HALF, RAMP_FLARE, RAMP_LOW, RAMP_RUN), colour=colour, marks=_studs).build(p)
    return p


@piece("Sidewalk_Driveway")
def driveway():
    p = Prop("GR_Sidewalk_Driveway_01")
    half, flare, run = 1.5, 0.6, 0.9
    road.straight_walk(p, CURB_FACE, 6.0, [-half, 0.0, half], extra=[side * (half + flare) for side in (-1, 1)],
                       ds=_stations_across(run), height=_dropped(half, flare, 0.015, run))
    return p


# ===== Rail crossing ============================================================================================
WARN_D, WARN_S = (0.23, 1.43), (road.PANEL + 0.15, road.PANEL + 0.75)       # the studded panels: across the walk, and from the track


def _warned(d, s):
    return WARN_D[0] < d < WARN_D[1] and WARN_S[0] < abs(s) < WARN_S[1]


def _warning_studs(d0, s0):
    """The studs of a warning panel, given the corner of its cell nearest the curb and the near end."""
    if not isclose(d0, WARN_D[0]) or not any(isclose(s0, v) for v in (WARN_S[0], -WARN_S[1])):
        return []
    return [(STUDS, inlay.regular(6, STUD, d0 + 0.06 + 0.12 * i, s0 + 0.06 + 0.12 * j)) for i in range(10) for j in range(5)]


@piece("Sidewalk_RailCrossing")
def rail_crossing():
    """The walk beside the road's rail crossing: it comes down to the rails on both sides, and the track runs through it."""
    p = Prop("GR_Sidewalk_RailCrossing_01")
    half = 3.0
    stations, is_joint = road.joint_stations(-half, half, [-2.1, 2.1], road.JOINT / 2)

    def height(d, s):
        return road.walk_height(d) * (abs(s) - road.PANEL) / (half - road.PANEL)

    def colour(d, s):
        if _warned(d, s):
            return road.YELLOW
        return road.SEAM if is_joint(s) else road.walk_colour(d)

    path = road.straight_path((CURB_FACE, 0.0), (1.0, 0.0), (0.0, 1.0))
    for side in (-1, 1):
        ss = sorted({s for s in stations if s * side > 0} | {side * v for v in (road.PANEL, *WARN_S)})
        road.Sweep(path, _stations_across(WARN_D[0], WARN_D[1]), ss, height=height, colour=colour, marks=_warning_studs).build(p)
    road.level_crossing(p, road.WALK_WIDTH, (0,))
    return p


# ===== Quarter rings ============================================================================================
# each ring is centred on its plan: its centre of curvature is at (r, -r) of half its outer radius
@piece("Sidewalk_Inner")
def inner_ring():
    """Round the inside of the road corner: the curb at radius 3, the paving towards the centre."""
    p = Prop("GR_Sidewalk_Inner_01")
    road.curved_walk(p, (1.5, -1.5), 3.0, 1, 90.0, 180.0, 2)
    return p


@piece("Sidewalk_Outer")
def outer_ring():
    """Round the outside of the road corner: the curb at radius 9, the paving away from the centre."""
    p = Prop("GR_Sidewalk_Outer_01")
    road.curved_walk(p, (5.25, -5.25), 9.0, -1, 90.0, 180.0, 10)
    return p


# ===== Storm inlet ==============================================================================================
MOUTH_HALF, MOUTH_TOP = 0.6, 0.09
CHAMBER_FOOT, CHAMBER_WALL, CHAMBER_DEPTH = -0.75, 0.08, 0.7
PLATE_D, PLATE_HALF = (0.25, 0.75), 0.35


def _from_curb(d):
    return CURB_FACE + d


def _box(p, colour, d0, d1, half, z0, z1):
    block(p, colour, (_from_curb(d0), -half, z0), (_from_curb(d1), half, z1))


def _chamber(p):
    """The pit under the walk: four walls and a floor, the sill in the mouth and the fill behind it."""
    half = MOUTH_HALF + CHAMBER_WALL
    far = CHAMBER_DEPTH + CHAMBER_WALL
    u = [_from_curb(0.0), _from_curb(CHAMBER_WALL), _from_curb(CHAMBER_DEPTH), _from_curb(far)]
    v = [-half, -MOUTH_HALF, MOUTH_HALF, half]
    inlay.lattice(p, CAST, u, v, lambda a, b, w: Vector((a, b, -road.SLAB if w else CHAMBER_FOOT)), lambda i, j: (i, j) != (1, 1))
    _box(p, road.CONCRETE, 0.0, far, half, CHAMBER_FOOT - CHAMBER_WALL, CHAMBER_FOOT)
    _box(p, road.CONCRETE, 0.0, CHAMBER_WALL, MOUTH_HALF, -road.SLAB, 0.0)
    # the fill: dark where it is seen through the mouth, concrete at the back of the walk
    _box(p, DARK, CHAMBER_DEPTH, CHAMBER_DEPTH + 0.02, MOUTH_HALF, -road.SLAB, MOUTH_TOP)
    _box(p, road.CONCRETE, CHAMBER_DEPTH + 0.02, road.WALK_WIDTH, MOUTH_HALF, -road.SLAB, MOUTH_TOP)


@piece("Sidewalk_Drain")
def drain():
    p = Prop("GR_Sidewalk_Drain_01")
    ds = sorted(set(road.WALK_STATIONS) | set(PLATE_D))
    path = road.straight_path((CURB_FACE, 0.0), (1.0, 0.0), (0.0, 1.0))
    _, is_joint = road.joint_stations(-1.5, 1.5, [], road.JOINT / 2)
    for end in ((-1.5, -1.5 + road.JOINT / 2, -MOUTH_HALF), (MOUTH_HALF, 1.5 - road.JOINT / 2, 1.5)):
        road.Sweep(path, ds, list(end), colour=road.jointed(is_joint)).build(p)

    def lintel(d, s):
        if PLATE_D[0] < d < PLATE_D[1] and abs(s) < PLATE_HALF:
            return road.IRON if abs(s) < PLATE_HALF - 0.05 else CAST
        return road.walk_colour(d)

    stations = [-MOUTH_HALF, -PLATE_HALF, -PLATE_HALF + 0.05, PLATE_HALF - 0.05, PLATE_HALF, MOUTH_HALF]
    road.Sweep(path, ds, stations, colour=lintel, bottom=MOUTH_TOP, ends=(False, False)).build(p)
    _chamber(p)
    return p


# ===== Gravel drive =============================================================================================
GRAVEL, TRACK, GRASS, BLADE = "wood_grey", "hair_grey", "grass", "leaf_dark"


def _stones(rng, marks, count):
    """Stray stones as colour, clear of the slab's ends."""
    for _ in range(count):
        x, y = rng.uniform(-1.44, 1.44), rng.uniform(-1.44, 1.44)
        colour = rng.choice(("rock", "concrete", "fur_grey", "tan_uniform"))
        marks.append((colour, inlay.regular(3 + rng.below(3), rng.uniform(0.018, 0.045), x, y, turn=rng.uniform(0, 120))))


def _ragged(rng, x, half):
    """A strip along the drive about x with uneven edges; its two ends are the same on every piece, so that drives join."""
    ys = [-1.5 + 0.25 * k for k in range(13)]
    edges = []
    for side in (-1, 1):
        edges.append([(x + side * half + (rng.uniform(-0.05, 0.05) if 0 < k < 12 else 0.0), y) for k, y in enumerate(ys)])
    return edges[1] + edges[0][::-1]


def _tuft(p, x, y, size, turn):
    for k in range(3):
        a = turn + 2 * pi * k / 3
        # each blade has its own thin foot beside the middle, sunk in the slab
        out, side = (cos(a), sin(a)), (-sin(a), cos(a))
        base = [(x + out[0] * u + side[0] * v, y + out[1] * u + side[1] * v, -0.004) for u, v in ((0.008, -0.01), (0.022, 0.0), (0.008, 0.01))]
        tip = (x + size * 0.6 * out[0], y + size * 0.6 * out[1], size)
        colour = BLADE if k == 0 else GRASS
        for b0, b1 in zip(base, base[1:] + base[:1]):
            inlay.face(p, colour, [b0, b1, tip])
        inlay.face(p, colour, base[::-1])


@piece("Drive_Gravel")
def gravel():
    p = Prop("GR_Drive_Gravel_01")
    rng = road.Scatter(7)
    marks = [(TRACK, _ragged(rng, x, 0.28)) for x in (-0.8, 0.8)]
    marks.append((GRASS, _ragged(rng, 0.0, 0.27)))
    _stones(rng, marks, 90)
    inlay.slab(p, GRAVEL, inlay.rect(-1.5, -1.5, 1.5, 1.5), lambda x, y: Vector((x, y, 0.0)), road.SLAB, marks=marks)
    for k in range(30):
        x, y = rng.uniform(-0.2, 0.2), -1.4 + 2.8 * (k + rng.uniform(0.2, 0.8)) / 30
        _tuft(p, x, y, rng.uniform(0.07, 0.11), rng.uniform(0.0, 2.0))
    return p


# ===== Speed bump and wheel stop ================================================================================
BUMP = ((-0.15, 0.0), (0.15, 0.0), (0.135, 0.012), (0.07, 0.048), (0.035, 0.055), (-0.035, 0.055), (-0.07, 0.048),
        (-0.135, 0.012))
BUMP_HALF, BLOCK = 0.915, 0.183


@piece("SpeedBump")
def speed_bump():
    p = Prop("GR_SpeedBump_01")
    low = [(y * 0.85, z * 0.6) for y, z in BUMP]
    xs = [-BUMP_HALF + 0.03] + [-BUMP_HALF + BLOCK * k for k in range(1, 10)] + [BUMP_HALF - 0.03]
    ends = [[(side * BUMP_HALF, y, z) for y, z in low] for side in (-1, 1)]
    rings = [ends[0], *road.along_x(BUMP, xs), ends[1]]

    def paint(band, edge):
        sloped = edge in (1, 2, 6, 7)
        return road.YELLOW if sloped and band % 2 == 1 and 0 < band < len(rings) - 2 else road.RUBBER

    road.extrude(p, rings, paint)
    for x in (-0.64, -0.275, 0.275, 0.64):
        lathe(p, "metal_galv", [(0.05, 0.016), (0.0555, 0.016)], centre=(x, 0.0), n=8)
    return p


STOP = ((-0.075, 0.0), (0.075, 0.0), (0.075, 0.062), (0.047, 0.1), (-0.047, 0.1), (-0.075, 0.062))
SLOT_Z = 0.03


@piece("WheelStop")
def wheel_stop():
    p = Prop("GR_WheelStop_01")
    notched = [(y, max(z, SLOT_Z)) for y, z in STOP]
    xs = (-0.915, -0.51, -0.39, 0.39, 0.51, 0.915)
    for k, (a, b) in enumerate(zip(xs, xs[1:])):
        road.extrude(p, road.along_x(notched if k % 2 else STOP, (a, b)), lambda i, e: road.CONCRETE)
    for x in (-0.68, 0.68):
        lathe(p, road.IRON, [(0.095, 0.022), (0.103, 0.022)], centre=(x, 0.0), n=10)
        lathe(p, "rust", [(0.102, 0.009), (0.106, 0.009)], centre=(x, 0.0), n=8)
    return p


# ===== Loose cover and grate ====================================================================================
@piece("ManholeCover")
def manhole_cover():
    p = Prop("GR_ManholeCover_01")
    profile = ((0.0, 0.38), (0.022, 0.38), (0.035, 0.366), (0.035, 0.32), (0.0, 0.32 - road.COVER_TAPER))
    rings = [inlay.ring(24, r, z) for z, r in profile]
    inlay.shell(p, rings + rings[:1], lambda i, k: road.COVER_FRAME)
    road.cover_disc(p, (0.0, 0.0), 0.32, 0.0, 0.035)
    return p


@piece("StormGrate")
def storm_grate():
    p = Prop("GR_StormGrate_01")
    outer = [(-0.3, -0.45), (0.3, -0.45), (0.3, 0.45), (-0.3, 0.45)]
    inner = [(-0.245, -0.395), (0.245, -0.395), (0.245, 0.395), (-0.245, 0.395)]
    lib.frame(p, CAST, outer, inner, 0.0, 0.045, bevel=0.006)
    lib.prism(p, DARK, inner, 0.0, 0.006)
    xs = (-0.245, -0.222, -0.012, 0.012, 0.222, 0.245)
    ys = [-0.395] + [-0.395 + 0.0465 + 0.059 * k + w for k in range(12) for w in (0.0, 0.025)]
    ys = [y for y in ys if y < 0.37] + [0.395]
    if len(ys) % 2:
        del ys[-2]
    inlay.lattice(p, road.IRON, xs, ys, lambda x, y, w: Vector((x, y, 0.025 if w else 0.04)),
                  lambda i, j: i % 2 == 0 or j % 2 == 0)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Street")
