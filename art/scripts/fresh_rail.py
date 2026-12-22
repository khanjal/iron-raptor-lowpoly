"""A length of railway track, its buffer stop, a crossing gate, a timber footbridge and a pipe culvert
(docs/assets/briefs/containers-street.md, group G).

Run through tools/build_site_assets.py, group "street_rail". The rail's section and gauge are in road_section.py, shared with the road's
rail crossing. The track runs along Y and stands on z 0 with its rail heads at z 0.425 (TRACK_TOP): beside the rail crossing piece,
whose rail heads are level with the road, it is placed at z -0.425.

Parts (size w x d x h m; where; what it sits on):
- track: ballast bed 3.6 wide at the ground, 3.1 at its top z 0.235, pebbles on it between the ties; five ties 2.6 x 0.23 x 0.18 from z 0.08 at 0.6,
  the first 0.3 from the end; under each rail a plate 0.3 x 0.16 x 0.015 on the tie; rails 3.0 long on the plates; one spike each side.
- buffer: z 0 is the top of the track's rails (place it at z 0.425). Under each side a rail bent from lying forward to upright; a strut
  rail from the post down to the back; the beam 2.4 x 0.2 x 0.25 across the fronts of the posts (top 1.3); two buffers on it.
- gate: a base plate and post; the machine box on the post; an axle out of the box's front; on it (part Arm) the hub, the 4 m arm,
  its counterweight behind and three lamps on top.
- footbridge: two beams 4.5 long on the ground at x +-0.6; planks across them; four posts a side bolted to the beams' outer faces;
  a top and a middle rail through the posts; a brace in each bay.
- culvert: a corrugated pipe 0.9 inside, 5.8 long, on the ground; a headwall 1.8 x 0.2 x 1.25 round each end with a coping; two
  wing walls splayed from each headwall.
"""

from pathlib import Path
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_inlay as inlay
import fresh_lib as lib
import road_section as road
from fresh_lib import Prop, block, lathe, prism
from mathutils import Vector

PIECES, piece = lib.registry()

IRON, BLACK, RED, WHITE = road.IRON, road.BLACK, "cloth_red", road.WHITE

# ===== Track ====================================================================================================
TRACK_HALF = 1.5
BALLAST_FOOT, BALLAST_HEAD, BALLAST_TOP = 1.8, 1.55, 0.235
TIE_FOOT, TIE_HEIGHT, PLATE_HEIGHT = 0.08, 0.18, 0.015
TIE_TOP = TIE_FOOT + TIE_HEIGHT
RAIL_FOOT = TIE_TOP + PLATE_HEIGHT
TRACK_TOP = RAIL_FOOT + road.RAIL_HEIGHT
TIE_STEP = 0.6
BED, STONES = "dead_wood", ("wood_grey", "wood_grey", "rock")
STONE_COUNT, TIE_WIDE = 94, 0.23


def _pebble(p, rng, x, y, radius):
    """A low rounded stone of five or six sides with a flat top, its foot sunk into the bed."""
    # seeded modelling variation, not security
    sides = 5 + rng.randrange(2)  # NOSONAR
    turn = rng.uniform(0.0, 360.0)  # NOSONAR
    high = radius * rng.uniform(0.3, 0.45)  # NOSONAR
    colour = rng.choice(STONES)  # NOSONAR
    foot = inlay.ring(sides, radius, BALLAST_TOP - 0.008, x, y, turn)
    top = inlay.ring(sides, radius * 0.62, BALLAST_TOP + high, x, y, turn)
    inlay.shell(p, [foot, top], lambda i, k: colour)
    inlay.face(p, colour, top)


def _clear(x, y, radius, placed):
    """Whether a stone here lies on no tie, under no rail and not on another stone."""
    ties = [-TRACK_HALF + TIE_STEP / 2 + TIE_STEP * k for k in range(5)]
    on_tie = abs(x) < 1.3 + radius and any(abs(y - t) < TIE_WIDE / 2 + radius for t in ties)
    under_rail = abs(abs(x) - road.RAIL_CENTRE) < road.FOOT_HALF + radius
    return not on_tie and not under_rail and all((x - u) ** 2 + (y - v) ** 2 > (0.9 * (radius + r)) ** 2 for u, v, r in placed)


def _ballast(p):
    bed = [(-BALLAST_FOOT, 0.0), (BALLAST_FOOT, 0.0), (BALLAST_HEAD, BALLAST_TOP), (-BALLAST_HEAD, BALLAST_TOP)]
    road.extrude(p, road.along_y(bed, (-TRACK_HALF, TRACK_HALF)), lambda i, k: BED)
    rng = random.Random(11)  # NOSONAR: seeded modelling variation
    placed = []
    while len(placed) < STONE_COUNT:
        # seeded modelling variation, not security
        radius = rng.uniform(0.04, 0.07)  # NOSONAR
        x = rng.uniform(radius - 1.5, 1.5 - radius)  # NOSONAR
        y = rng.uniform(radius - TRACK_HALF, TRACK_HALF - radius)  # NOSONAR
        if _clear(x, y, radius, placed):
            placed.append((x, y, radius))
            _pebble(p, rng, x, y, radius)


def _fastening(p, x, y):
    """The plate under a rail on one tie, and the spikes holding the rail's foot."""
    block(p, IRON, (x - 0.15, y - 0.08, TIE_TOP), (x + 0.15, y + 0.08, RAIL_FOOT))
    for side in (-1, 1):
        u = x + side * (road.FOOT_HALF + 0.008)
        v = y + side * 0.045
        block(p, "rust", (u - 0.014, v - 0.018, RAIL_FOOT - 0.004), (u + 0.014, v + 0.018, RAIL_FOOT + 0.022))


@piece("RailTrack")
def track():
    p = Prop("GR_RailTrack_01")
    _ballast(p)
    for k in range(5):
        y = -TRACK_HALF + TIE_STEP / 2 + TIE_STEP * k
        block(p, "dark_brown", (-1.3, y - TIE_WIDE / 2, TIE_FOOT), (1.3, y + TIE_WIDE / 2, TIE_TOP))
        for side in (-1, 1):
            _fastening(p, side * road.RAIL_CENTRE, y)
    for side in (-1, 1):
        road.straight_rail(p, "y", side * road.RAIL_CENTRE, RAIL_FOOT, 2 * TRACK_HALF)
    return p


# ===== Buffer stop ==============================================================================================
POST_Y, BEAM_FOOT, BEAM_TOP, BEAM_HALF = 0.0, 1.05, 1.3, 1.2


def _bent(p, x, path):
    """A rail bent along a (y, z) path of its foot: the head lies to the left of the way the path goes."""
    pts = [Vector((0.0, y, z)) for y, z in path]
    heads = [(b - a).normalized() for a, b in zip(pts, pts[1:])]
    rings = []
    for i, here in enumerate(pts):
        before, after = heads[max(i - 1, 0)], heads[min(i, len(heads) - 1)]
        along = (before + after).normalized()
        up = Vector((0.0, -along.z, along.y))
        stretch = 1.0 / max(along.dot(before), 0.5)
        rings.append([Vector((x + u, here.y, here.z)) + up * (v * stretch) for u, v in road.RAIL_SECTION])
    road.extrude(p, rings, road.rail_colour)


def _buffer(p, x):
    face = POST_Y - road.RAIL_HEIGHT - 0.2
    z = (BEAM_FOOT + BEAM_TOP) / 2
    lathe(p, IRON, [(face - 0.02, 0.09), (face + 0.005, 0.09)], centre=(x, z), axis="y", n=12)
    lathe(p, IRON, [(face - 0.17, 0.055), (face - 0.015, 0.055)], centre=(x, z), axis="y", n=12)
    lathe(p, BLACK, [(face - 0.215, 0.11), (face - 0.2, 0.125), (face - 0.165, 0.125)], centre=(x, z), axis="y", n=14)


@piece("RailBuffer")
def buffer_stop():
    p = Prop("GR_RailBuffer_01")
    for side in (-1, 1):
        x = side * road.RAIL_CENTRE
        _bent(p, x, ((-0.75, 0.0), (-0.3, 0.0), (-0.08, 0.1), (0.0, 0.3), (0.0, 1.25)))
        _bent(p, x + side * 0.003, ((-0.13, 1.141), (0.65, 0.0), (0.95, 0.0)))
        for y in (-0.62, 0.82):
            block(p, "rust", (x - 0.095, y - 0.05, 0.002), (x + 0.095, y + 0.05, 0.035), cut=0.006)
    back = POST_Y - road.RAIL_HEIGHT + 0.005
    front = back - 0.2
    xs = [-BEAM_HALF + 0.24 * k for k in range(11)]
    profile = [(front, BEAM_FOOT), (back, BEAM_FOOT), (back, BEAM_TOP), (front, BEAM_TOP)]
    road.extrude(p, road.along_x(profile, xs), lambda i, k: RED if i % 2 == 0 else WHITE)
    for side in (-1, 1):
        _buffer(p, side * road.RAIL_CENTRE)
    return p


# ===== Crossing gate ============================================================================================
PIVOT_Y, PIVOT_Z = -0.2, 1.05
ARM_LENGTH, ARM_HALF = 4.0, 0.02
BOX_FRONT, BOX_FOOT, BOX_TOP = -0.15, 0.8, 1.25
ARM_STEP = 0.5


def _arm_bar(p):
    """The arm, striped, tapering from the hub to its tip."""
    xs = [0.04] + [ARM_STEP * k for k in range(1, 9)]
    rings = []
    for x in xs:
        half = 0.06 - 0.028 * x / ARM_LENGTH
        rings.append([(x, PIVOT_Y + v, PIVOT_Z + z) for v, z in ((-ARM_HALF, -half), (ARM_HALF, -half), (ARM_HALF, half), (-ARM_HALF, half))])
    road.extrude(p, rings, lambda i, k: RED if i % 2 == 0 else WHITE)


def _arm_lamp(p, x):
    top = PIVOT_Z + 0.06 - 0.028 * x / ARM_LENGTH
    block(p, BLACK, (x - 0.05, PIVOT_Y - 0.03, top - 0.008), (x + 0.05, PIVOT_Y + 0.03, top + 0.09), cut=0.008)
    for side in (-1, 1):
        y = PIVOT_Y + side * 0.03
        lathe(p, "label_red", [(y - 0.006, 0.033), (y + 0.006, 0.033)], centre=(x, top + 0.043), axis="y", n=12)


@piece("RailGate")
def gate():
    p = Prop("GR_RailGate_01")
    block(p, road.CONCRETE, (-0.25, -0.25, 0.0), (0.25, 0.25, 0.06), cut=0.02)
    lathe(p, "metal_galv", [(0.055, 0.12), (0.08, 0.12), (0.085, 0.07), (BOX_FOOT + 0.01, 0.07)], n=12)
    block(p, "office_grey", (-0.22, BOX_FRONT, BOX_FOOT), (0.22, 0.15, BOX_TOP), cut=0.02)
    block(p, IRON, (-0.24, BOX_FRONT + 0.01, BOX_TOP - 0.01), (0.24, 0.17, BOX_TOP + 0.03), cut=0.008)
    lathe(p, IRON, [(PIVOT_Y - 0.03, 0.018), (BOX_FRONT + 0.01, 0.018)], centre=(0.0, PIVOT_Z), axis="y", n=10)
    with p.part("Arm", pivot=(0.0, PIVOT_Y, PIVOT_Z), kind="hinge", axis="y", limit=-85):
        lathe(p, IRON, [(PIVOT_Y - 0.035, 0.085), (PIVOT_Y + 0.035, 0.085)], centre=(0.0, PIVOT_Z), axis="y", n=14)
        _arm_bar(p)
        for x in (1.3, 2.6, 3.92):
            _arm_lamp(p, x)
        block(p, IRON, (-0.5, PIVOT_Y - 0.018, PIVOT_Z - 0.04), (-0.04, PIVOT_Y + 0.018, PIVOT_Z + 0.04))
        block(p, BLACK, (-0.76, PIVOT_Y - 0.045, PIVOT_Z - 0.14), (-0.46, PIVOT_Y + 0.035, PIVOT_Z + 0.09), cut=0.015)
    return p


# ===== Footbridge ===============================================================================================
BRIDGE_HALF, DECK_HALF = 2.25, 0.75
BEAM_X, BEAM_WIDE, BEAM_HIGH, PLANK = 0.6, 0.12, 0.2, 0.045
DECK_TOP = BEAM_HIGH + PLANK
POSTS = (-2.19, -0.73, 0.73, 2.19)
RAIL_TOP_Z = DECK_TOP + 1.0
TIMBER, BEAMS = "wood_light", "wood_dark"


def _handrail(p, side):
    face = BEAM_X + BEAM_WIDE / 2
    x0, x1 = sorted((side * face, side * (face + 0.085)))      # just inside the planks' ends
    mid = (x0 + x1) / 2
    for y in POSTS:
        block(p, BEAMS, (x0, y - 0.045, 0.0), (x1, y + 0.045, RAIL_TOP_Z + 0.01), cut=0.008)
        for z in (0.06, 0.14):
            lathe(p, IRON, [(side * (face + 0.08), 0.016), (side * (face + 0.095), 0.016)][::side], centre=(y, z), axis="x", n=8)
    block(p, TIMBER, (mid - 0.06, -BRIDGE_HALF, RAIL_TOP_Z), (mid + 0.06, BRIDGE_HALF, RAIL_TOP_Z + 0.055), cut=0.012)
    block(p, TIMBER, (mid - 0.022, POSTS[0], DECK_TOP + 0.48), (mid + 0.022, POSTS[-1], DECK_TOP + 0.56))
    for k, (a, b) in enumerate(zip(POSTS, POSTS[1:])):
        low, high = (a, b) if k % 2 == 0 else (b, a)
        inward = 0.035 if high > low else -0.035
        outline = [(low + inward, DECK_TOP + 0.02), (low + inward, DECK_TOP + 0.1), (high - inward, RAIL_TOP_Z + 0.02),
                   (high - inward, RAIL_TOP_Z - 0.06)]
        prism(p, BEAMS, outline, mid - 0.016, mid + 0.016, plane="x")


@piece("Footbridge")
def footbridge():
    p = Prop("GR_Footbridge_01")
    for side in (-1, 1):
        x = side * BEAM_X
        block(p, BEAMS, (x - BEAM_WIDE / 2, -BRIDGE_HALF, 0.0), (x + BEAM_WIDE / 2, BRIDGE_HALF, BEAM_HIGH), cut=0.01)
    step = 2 * BRIDGE_HALF / 30
    for k in range(30):
        y = -BRIDGE_HALF + step * k
        block(p, TIMBER, (-DECK_HALF, y + 0.006, BEAM_HIGH), (DECK_HALF, y + step - 0.006, DECK_TOP))
    for side in (-1, 1):
        _handrail(p, side)
    return p


# ===== Culvert ==================================================================================================
BORE, RIB, SKIN = 0.45, 0.03, 0.022
AXIS_Z = BORE + RIB + SKIN                        # the pipe lies on the ground
PIPE_HALF, HOLE_RADIUS, SIDES = 2.9, 0.462, 16
END_Y, WALL_THICK, WALL_HALF, WALL_TOP = 3.0, 0.2, 0.9, 1.25


def _pipe(p):
    """The corrugated pipe: its inside and outside, both ribbed, and the rings closing its ends."""
    count = 34
    ys = [-PIPE_HALF + 2 * PIPE_HALF * k / count for k in range(count + 1)]
    radii = [BORE + (RIB if k % 2 else 0.0) for k in range(count + 1)]
    inner, outer = [[[(u, y, AXIS_Z + v) for u, v in inlay.regular(SIDES, r + extra)] for y, r in zip(ys, radii)] for extra in (0.0, SKIN)]
    loop = outer + inner[::-1] + outer[:1]
    for a, b in zip(loop, loop[1:]):
        _band(p, a, b)


def _band(p, a, b):
    for k in range(SIDES):
        inlay.face(p, "metal_galv", [a[k], b[k], b[(k + 1) % SIDES], a[(k + 1) % SIDES]])


def _headwall(p, end):
    """The wall round one end of the pipe (end -1 front, 1 back), its coping and wing walls."""
    place = inlay.plane((0.0, end * END_Y, 0.0), (-end, 0.0, 0.0), (0.0, 0.0, 1.0))
    outline = inlay.rect(-WALL_HALF, 0.0, WALL_HALF, WALL_TOP)
    hole = inlay.regular(SIDES, HOLE_RADIUS, 0.0, AXIS_Z, turn=0.0)
    inlay.slab(p, road.CONCRETE, outline, place, WALL_THICK, holes=[hole])
    y0, y1 = sorted((end * (END_Y - WALL_THICK - 0.02), end * (END_Y + 0.02)))
    block(p, road.CURB, (-WALL_HALF - 0.02, y0, WALL_TOP), (WALL_HALF + 0.02, y1, WALL_TOP + 0.09), cut=0.015)
    for side in (-1, 1):
        near = [(side * WALL_HALF, end * END_Y), (side * WALL_HALF, end * (END_Y - WALL_THICK))]
        far = [(side * 1.45, end * (END_Y + 0.55)), (side * 1.59, end * (END_Y + 0.41))]
        rings = [[(a[0], a[1], 0.0), (b[0], b[1], 0.0), (b[0], b[1], top), (a[0], a[1], top)]
                 for (a, b), top in ((near, WALL_TOP), (far, 0.35))]
        lib.skin(p, road.CONCRETE, rings)


@piece("Culvert")
def culvert():
    p = Prop("GR_Culvert_01")
    _pipe(p)
    for end in (-1, 1):
        _headwall(p, end)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Street")
