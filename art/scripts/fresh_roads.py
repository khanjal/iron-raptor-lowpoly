"""Road pieces on a 3 m module: straight, worn, crosswalk, corner, T, crossroads, manhole and rail crossing
(docs/assets/briefs/containers-street.md, group G).

Run through tools/build_site_assets.py, group "street_roads". The section and the line positions are in road_section.py. Front is -Y, the
road runs along Y, the origin is in the middle of the plan at road level.

Parts (size w x d x h m; where; what it sits on):
- straight, worn, crosswalk: one slab 6 x 6 x 0.15, top z 0; gutters, lines, repairs and cracks are colour in it.
- corner: one slab, a quarter ring 3..9 m about the corner (4.5, -4.5).
- T: one slab 12 x 9 less the two corners; a corner sidewalk (top 0.15) on each, against its curb line.
- crossroads: one slab 12 x 12 less four corners; four corner sidewalks.
- manhole: the slab with a 0.9 hole at (1.35, 0); iron frame ring in the hole, its ledge 0.04 down; brick shaft 0.61 inside x 1.45
  deep hung under the frame, a floor disc in its foot, rungs in its wall; the cover (part) on the ledge, hinged at its +Y edge.
- rail crossing: asphalt slabs 6 x 1.75 either side of the track; rubber panels fitted to the rails' sides between and beside them,
  down to -0.15; two rails 6 long (the track's section), heads at z 0; a 0.06 flangeway inside each rail.
"""

from math import pi
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_inlay as inlay
import fresh_lib as lib
import road_section as road
from fresh_lib import Prop, sweep

PIECES, piece = lib.registry()

SIDE = 6.0                                      # a straight piece
ENDS = (-SIDE / 2, SIDE / 2)


def _square(length=SIDE):
    return inlay.rect(-road.ROAD_HALF, -length / 2, road.ROAD_HALF, length / 2)


@piece("Road_Straight")
def straight():
    p = Prop("GR_Road_Straight_01")
    road.road(p, _square(), road.gutters(SIDE) + [road.dash()])
    return p


# ===== Worn =====================================================================================================
def _crack(points, width=0.055):
    """A sealed crack: a thin ragged band along a polyline."""
    side = []
    for i, (x, y) in enumerate(points):
        ax, ay = points[max(i - 1, 0)]
        bx, by = points[min(i + 1, len(points) - 1)]
        length = ((bx - ax) ** 2 + (by - ay) ** 2) ** 0.5
        nx, ny = (ay - by) / length, (bx - ax) / length
        w = width / 2 * (0.6 if i in (0, len(points) - 1) else 1.0)
        side.append(((x + nx * w, y + ny * w), (x - nx * w, y - ny * w)))
    return (road.BLACK, [a for a, _ in side] + [b for _, b in reversed(side)])


def _repair(x0, y0, x1, y1):
    """A square patch: a black sealed edge round darker asphalt."""
    return [(road.BLACK, inlay.rect(x0, y0, x1, y1)), ("rubber", inlay.rect(x0 + 0.04, y0 + 0.04, x1 - 0.04, y1 - 0.04))]


def _worn_dash():
    """What is left of the dash: ragged pieces inside its place."""
    w = road.DASH_WIDTH / 2
    scraps = (((-w, -1.5), (w, -1.5), (w, -0.98), (0.01, -0.9), (-w, -1.02)),
              ((-w, -0.82), (w, -0.76), (w, 0.1), (-0.015, 0.02), (-w, 0.18)),
              ((-w, 0.34), (0.02, 0.3), (0.02, 0.52), (-w, 0.48)),
              ((-w, 0.68), (w, 0.6), (w, 1.5), (-w, 1.5)))
    return [(road.YELLOW, list(s)) for s in scraps]


@piece("Road_Worn")
def worn():
    p = Prop("GR_Road_Straight_Worn_01")
    marks = road.gutters(SIDE) + _worn_dash()
    marks += _repair(0.7, -2.1, 1.9, -0.9) + _repair(-2.2, 0.8, -1.3, 1.7)
    for line in (((-2.6, -1.0), (-1.9, -0.8), (-1.5, -1.05), (-0.8, -0.9), (-0.3, -1.1)),
                 ((0.4, 0.6), (0.9, 1.0), (0.75, 1.5), (1.3, 2.1), (1.2, 2.7)),
                 ((1.3, 1.02), (1.8, 0.85), (2.5, 0.95)),
                 ((-1.0, -2.8), (-1.2, -2.3), (-0.85, -1.9))):
        marks.append(_crack(line))
    road.road(p, _square(), marks)
    return p


# ===== Crosswalk ================================================================================================
BAR, BAR_STEP, BAR_HALF = 0.45, 0.9, 1.2


@piece("Road_Crosswalk")
def crosswalk():
    """Six bars along the road, and a stop line in the arriving lane 1.2 m before them."""
    p = Prop("GR_Road_Crosswalk_01")
    marks = road.gutters(SIDE)
    for k in range(6):
        x = (k - 2.5) * BAR_STEP
        marks.append((road.WHITE, inlay.rect(x - BAR / 2, -BAR_HALF, x + BAR / 2, BAR_HALF)))
    near = BAR_HALF + 1.2
    marks.append((road.WHITE, inlay.rect(0.0, -near - road.STOP_WIDTH, road.ASPHALT_HALF, -near)))
    marks.append((road.WHITE, inlay.rect(-road.ASPHALT_HALF, near, 0.0, near + road.STOP_WIDTH)))
    road.road(p, _square(), marks)
    return p


# ===== Corner ===================================================================================================
CORNER_CENTRE = (4.5, -4.5)
INNER, OUTER = 3.0, 9.0
DASH_ON_CURVE, END_GAP = 2.0, 1.5


def _sector(r0, r1, a0, a1, steps):
    return road.arc(CORNER_CENTRE, r1, a0, a1, steps) + road.arc(CORNER_CENTRE, r0, a1, a0, steps)


def _curve_dash(start):
    """A dash on the middle of the curve from `start` metres along it (from the -Y end)."""
    mid = (INNER + OUTER) / 2
    a0, a1 = [180 - (start + k) / mid * 180 / pi for k in (0.0, DASH_ON_CURVE)]
    half = road.DASH_WIDTH / 2
    return (road.YELLOW, _sector(mid - half, mid + half, a0, a1, 8))


@piece("Road_Corner")
def corner():
    p = Prop("GR_Road_Corner_01")
    length = (INNER + OUTER) / 2 * pi / 2
    marks = [(road.GUTTER_COLOUR, _sector(INNER, INNER + road.GUTTER, 90, 180, road.ARC_STEPS)),
             (road.GUTTER_COLOUR, _sector(OUTER - road.GUTTER, OUTER, 90, 180, road.ARC_STEPS)),
             _curve_dash(END_GAP), _curve_dash(length - END_GAP - DASH_ON_CURVE)]
    road.road(p, _sector(INNER, OUTER, 90, 180, road.ARC_STEPS), marks)
    return p


# ===== Junctions ================================================================================================
class Corner:
    """The curb round one corner of a junction: in the leg's curb (x = sx * 3) from the leg's end, round the return and along the
    crossing road's curb (y = junction) to the piece's side. sy points from the junction out along the leg."""

    def __init__(self, sx, sy, junction, leg_end, side_end):
        self.sx, self.sy, self.junction, self.leg_end, self.side_end = sx, sy, junction, leg_end, side_end
        self.centre = (sx * (road.ROAD_HALF + road.RETURN_RADIUS), junction + sy * road.RETURN_RADIUS)
        self.a_leg = 180.0 if sx > 0 else 0.0
        above = 270.0 if sx > 0 else -90.0
        self.a_side = 90.0 if sy < 0 else above

    def line(self, offset):
        """The curb line moved `offset` into the road: from the leg's end to the side's end."""
        x = self.sx * (road.ROAD_HALF - offset)
        points = [(x, self.leg_end)]
        points += road.arc(self.centre, road.RETURN_RADIUS + offset, self.a_leg, self.a_side, road.RETURN_STEPS)
        points.append((self.side_end, self.junction - self.sy * offset))
        return points

    def gutter(self):
        return (road.GUTTER_COLOUR, self.line(0.0) + self.line(road.GUTTER)[::-1])

    def walk(self, p):
        """The sidewalk round the corner, against the curb line."""
        x = self.sx * road.ROAD_HALF
        tangent_y, tangent_x = self.centre[1], self.centre[0]
        leg = self._run(road.straight_path((x, 0.0), (self.sx, 0.0), (0.0, 1.0)), self.leg_end, tangent_y)
        leg[0].ends = leg[1]
        leg[0].build(p)
        side = self._run(road.straight_path((0.0, self.junction), (0.0, self.sy), (1.0, 0.0)), self.side_end, tangent_x)
        side[0].ends = side[1]
        side[0].build(p)
        half = road.JOINT / 2 / (road.RETURN_RADIUS * pi / 2)
        stations, is_joint = road.joint_stations(0.0, 1.0, [], half)
        ss = sorted(set(stations) | {k / road.RETURN_STEPS for k in range(road.RETURN_STEPS + 1)})
        turn = road.arc_path(self.centre, road.RETURN_RADIUS, 1, self.a_leg, self.a_side, road.RETURN_STEPS)
        road.Sweep(turn, road.WALK_STATIONS, ss, colour=road.jointed(is_joint), ends=(False, False)).build(p)

    @staticmethod
    def _run(pos, end, tangent):
        """A straight stretch from the piece's end to where the return starts, walled only at the piece's end."""
        lo, hi = sorted((end, tangent))
        stations, is_joint = road.joint_stations(lo, hi, [], road.JOINT / 2)
        walled = (lo == end, hi == end)
        return road.Sweep(pos, road.WALK_STATIONS, stations, colour=road.jointed(is_joint)), walled


@piece("Road_T")
def t_junction():
    """A through road along X with a leg to -Y."""
    p = Prop("GR_Road_T_01")
    west, east = [Corner(sx, -1, -1.5, -4.5, sx * 6.0) for sx in (-1, 1)]
    outline = east.line(0.0) + [(6.0, 4.5), (-6.0, 4.5)] + west.line(0.0)[::-1]
    middle = 1.5
    marks = [east.gutter(), west.gutter(), (road.GUTTER_COLOUR, inlay.rect(-6.0, 4.5 - road.GUTTER, 6.0, 4.5))]
    marks += [(road.YELLOW, inlay.rect(x - road.DASH_LENGTH / 2, middle - road.DASH_WIDTH / 2,
                                       x + road.DASH_LENGTH / 2, middle + road.DASH_WIDTH / 2)) for x in (-3.0, 3.0)]
    marks.append((road.WHITE, inlay.rect(0.0, -2.1, road.ASPHALT_HALF, -2.1 + road.STOP_WIDTH)))
    marks.append(road.dash(-3.0, -2.1))
    road.road(p, outline, marks)
    for c in (west, east):
        c.walk(p)
    return p


def _quarter_turned(points, turns):
    """Points turned by quarter turns about the middle."""
    for _ in range(turns % 4):
        points = [(-y, x) for x, y in points]
    return points


@piece("Road_Crossroads")
def crossroads():
    p = Prop("GR_Road_Crossroads_01")
    se, ne = Corner(1, -1, -3.0, -6.0, 6.0), Corner(1, 1, 3.0, 6.0, 6.0)
    nw, sw = Corner(-1, 1, 3.0, 6.0, -6.0), Corner(-1, -1, -3.0, -6.0, -6.0)
    outline = se.line(0.0) + ne.line(0.0)[::-1] + nw.line(0.0) + sw.line(0.0)[::-1]
    marks = [c.gutter() for c in (se, ne, nw, sw)]
    stop = inlay.rect(0.0, -3.75, road.ASPHALT_HALF, -3.75 + road.STOP_WIDTH)
    stub = road.dash(-4.5, -3.75)[1]
    for turns in range(4):
        marks += [(road.WHITE, _quarter_turned(stop, turns)), (road.YELLOW, _quarter_turned(stub, turns))]
    road.road(p, outline, marks)
    for c in (se, ne, nw, sw):
        c.walk(p)
    return p


# ===== Manhole ==================================================================================================
HOLE = (1.35, 0.0)                              # in the middle of one lane
FRAME_OUT, SEAT, BORE = 0.45, 0.38, 0.305
LEDGE, SHAFT_FOOT, SHAFT_FLOOR = -0.04, -1.6, -1.5
WALL_OUT = 0.43
COURSE, MORTAR = 0.12, 0.015
BRICK = "brick"


def _shaft(p):
    """The brick wall of the shaft, mortar courses as colour, and its floor."""
    levels = [SHAFT_FOOT]
    z = SHAFT_FLOOR
    while z + COURSE < -road.SLAB:
        levels += [z, z + MORTAR]
        z += COURSE
    levels += [z, z + MORTAR, -road.SLAB]
    levels = sorted({round(v, 4) for v in levels if v <= -road.SLAB})
    mortar = {round(SHAFT_FLOOR + COURSE * k, 4) for k in range(20)}
    outer = [inlay.ring(24, WALL_OUT, z, *HOLE) for z in (SHAFT_FOOT, -road.SLAB)]
    inner = [inlay.ring(24, BORE, z, *HOLE) for z in levels]
    inlay.shell(p, outer, lambda i, k: BRICK)
    inlay.shell(p, inner[::-1], lambda i, k: "wood_grey" if levels[len(levels) - 2 - i] in mortar else BRICK)
    inlay.shell(p, [outer[-1], inner[-1]], lambda i, k: BRICK)
    inlay.shell(p, [inner[0], outer[0]], lambda i, k: BRICK)
    inlay.turned(p, "screen", [(SHAFT_FOOT + 0.01, BORE + 0.01), (SHAFT_FLOOR, BORE + 0.01)], 24, centre=HOLE)


def _rung(p, z, wall_y):
    """A step iron: a U let into the wall, its tread 0.11 m out from it."""
    x = HOLE[0]
    near = wall_y - 0.11
    sweep(p, "rust", [(x - 0.12, wall_y + 0.04, z), (x - 0.12, near, z), (x + 0.12, near, z), (x + 0.12, wall_y + 0.04, z)], 0.012, n=6)


def _frame(p):
    """The iron frame ring in the road, with the ledge the cover rests on."""
    profile = ((0.0, FRAME_OUT), (-road.SLAB, FRAME_OUT), (-road.SLAB, BORE), (LEDGE, BORE), (LEDGE, SEAT - road.COVER_TAPER), (0.0, SEAT))
    rings = [inlay.ring(24, r, z, *HOLE) for z, r in profile[::-1]]
    rings.append(rings[0])
    inlay.shell(p, rings, lambda i, k: road.COVER_FRAME)


@piece("Road_Manhole")
def manhole():
    p = Prop("GR_Road_Manhole_01")
    road.road(p, _square(), road.gutters(SIDE) + [road.dash()], holes=[road.circle(24, FRAME_OUT, *HOLE)])
    _frame(p)
    _shaft(p)
    for k in range(4):
        _rung(p, -0.4 - 0.3 * k, HOLE[1] + (BORE ** 2 - 0.12 ** 2) ** 0.5)
    hinge = HOLE[1] + SEAT
    with p.part("Cover", pivot=(HOLE[0], hinge, 0.0), kind="hinge", axis="x", limit=-105):
        road.cover_disc(p, HOLE, SEAT - 0.0005, LEDGE, 0.0)
    return p


# ===== Rail crossing ============================================================================================
PANEL = 1.25                                    # outer edge of the rubber panels from the track's middle
FLANGE, FLANGE_DEPTH = 0.06, 0.05
RAIL_BASE = -road.RAIL_HEIGHT


def _fit(side):
    """The side of the rail below its head as (off the rail's middle, z), from just under the head down to the panel's foot."""
    top = RAIL_BASE
    points = [(road.WEB_HALF, top + road.FOOT_TOP), (road.FOOT_HALF, top + road.FOOT_EDGE), (road.FOOT_HALF, RAIL_BASE)]
    return [(side * u, z) for u, z in points]


def _outer_panel(sign):
    """The panel beside a rail, on the field side: against the head and the web, down to the foot."""
    c = road.RAIL_CENTRE
    chamfer = [(road.HEAD_HALF, 0.0), (road.HEAD_HALF, RAIL_BASE + road.HEAD_EDGE), (road.WEB_HALF, RAIL_BASE + road.HEAD_FOOT)]
    profile = [(c + u, z) for u, z in chamfer + _fit(1)] + [(PANEL, RAIL_BASE), (PANEL, 0.0)]
    return [(sign * u, z) for u, z in profile]


def _inner_panel():
    """The panel between the rails, short of each by the flangeway, its lips running under the flangeways to the webs."""
    c = road.RAIL_CENTRE
    edge = c - road.HEAD_HALF - FLANGE
    half = [(edge, 0.0), (edge, -FLANGE_DEPTH)] + [(c + u, z) for u, z in [(-road.WEB_HALF, -FLANGE_DEPTH)] + _fit(-1)]
    return half + [(-u, z) for u, z in reversed(half)]


def _panel(p, profile):
    """A row of rubber panels along the track, the joints between them as colour."""
    xs = [-3.0]
    for k in (-2, -1, 0, 1, 2):
        xs += [k - 0.01, k + 0.01]
    xs.append(3.0)
    road.extrude(p, road.along_x(profile, xs), lambda i, k: road.BLACK if i % 2 else road.RUBBER)


@piece("Road_RailCrossing")
def rail_crossing():
    p = Prop("GR_Road_RailCrossing_01")
    gap = PANEL + 0.6
    for side in (-1, 1):
        y0, y1 = sorted((side * PANEL, side * 3.0))
        marks = [(road.GUTTER_COLOUR, inlay.rect(a, y0, a + road.GUTTER, y1)) for a in (-road.ROAD_HALF, road.ASPHALT_HALF)]
        a, b = sorted((side * gap, side * (gap + road.STOP_WIDTH)))
        x0, x1 = sorted((0.0, -side * road.ASPHALT_HALF))
        marks.append((road.WHITE, inlay.rect(x0, a, x1, b)))
        road.road(p, inlay.rect(-road.ROAD_HALF, y0, road.ROAD_HALF, y1), marks)
        _panel(p, _outer_panel(side))
        road.straight_rail(p, "x", side * road.RAIL_CENTRE, RAIL_BASE, SIDE)
    _panel(p, _inner_panel())
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Street")
