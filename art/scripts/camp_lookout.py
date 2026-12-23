"""The campground map's fire lookout (GB_LookoutTower_01; docs/assets/briefs/campground-buildings.md): a glazed cab on four timber legs, a
catwalk round it and a switchback stair behind. Run through tools/build_site_assets.py, group "camp_lookout".

Positions are in metres round the middle of the tower, z up from the ground, the front towards -Y.
"""

import importlib
import itertools
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import props_lib
import big_parts as bp
import building_lamps
import big_building
import house_parts as hp
import camp_build as cb

for _m in (common, props_lib, bp, big_building, building_lamps, hp, cb):
    importlib.reload(_m)

NAME = "GB_LookoutTower_01"
FLOOR = 9.0                  # the catwalk and the cab floor
RISE, GOING = 0.1875, 0.28
STEPS = 12                   # risers of one flight
RUN = (STEPS - 1) * GOING    # a flight's length
LEG, LEG_AT = 0.35, 2.0
GIRTS = (2.2, 4.4, 6.6, 8.58)
BAYS = ((0.45, 2.1), (2.3, 4.3), (4.5, 6.5), (6.7, 8.5))          # the height each X brace runs over
DECK = 3.92                  # half the catwalk
RAIL_AT, RAIL_HIGH = 3.86, 1.07
GAP = (-3.06, -1.64)         # the two posts of the gap the stair comes through
# the stair: its two lanes between the rail lines, the landings' ends, its posts and girts
INNER, MIDDLE, OUTER = 4.05, 5.36, 6.68
LANES = {"near": (INNER, MIDDLE), "far": (MIDDLE, OUTER)}
EDGE = RUN / 2               # where the flights end and the landings begin
END = 3.15
POST_X, POST_Y = 3.2, (4.03, 6.72)
# (foot height, lane, way along x)
FLIGHTS = tuple((k * STEPS * RISE, ("far", "near")[k % 2], (1, -1)[k % 2]) for k in range(4))
STAIR_RAIL = 0.95
CAB, WALL = 2.3, 0.12
SILL, HEAD, TOP, CEILING = FLOOR + 0.9, FLOOR + 2.22, FLOOR + 2.5, FLOOR + 2.45
EAVE, APEX = 3.2, 13.0
DOOR_HALF, LEAF = 0.64, (1.28, 2.21)
LADDER_Y, RUNG = -2.34, 0.3
BOARD = 0.2                  # a floor board
MID_POSTS = (-LEG_AT, LEG_AT)          # posts of the stair in line with the tower's legs, where the ties and braces to it end
SIDES = ("front", "back", "west", "east")

C = {"leg": "teddy", "brace": "wood_dark", "tread": "tan_b", "deck": "hat_brown", "deck2": "bark", "footing": "concrete",
     "wall": "cream", "board": "wood_light", "board2": "tan", "trim": "dark_brown",
     "roof": "roof_green", "shutter": "pine", "glass": "clear_glass", "iron": "metal_dark", "ceiling": "tan_uniform", "ceiling2": "khaki_dark"}


def span(a, b):
    return (a, b) if a < b else (b, a)


def on_side(side, u, out):
    """A range along a side of the tower and a range of distances from the middle, as plan ranges (x, y)."""
    far = span(*((-out[0], -out[1]) if side in ("front", "west") else out))
    return (span(*u), far) if side in ("front", "back") else (far, span(*u))


def point(side, u, out, z):
    x, y = on_side(side, (u, u), (out, out))
    return (x[0], y[0], z)


def timber(soup, ends, size, colour):
    """A squared timber from ends[0] to ends[1], size = (across, deep), its ends cut square."""
    a, b = (Vector(p) for p in ends)
    way = (b - a).normalized()
    side = way.cross(Vector((0, 0, 1)) if abs(way.z) < 0.99 else Vector((1, 0, 0))).normalized()
    up = side.cross(way)
    w, d = size[0] / 2, size[1] / 2
    hp.solid(soup, [[tuple(p + side * i + up * j) for i, j in ((-w, -d), (w, -d), (w, d), (-w, d))] for p in (a, b)], colour)


def footing(soup, x, y, half, top):
    soup.box((x - half, x + half), (y - half, y + half), (-0.05, top), C["footing"])


# ----- the tower ----------------------------------------------------------------------------------------------------
def legs(soup):
    for x, y in itertools.product((-LEG_AT, LEG_AT), repeat=2):
        footing(soup, x, y, 0.3, 0.35)
        soup.box((x - LEG / 2, x + LEG / 2), (y - LEG / 2, y + LEG / 2), (0.34, 8.75), C["leg"])


def girts_and_braces(soup):
    face = LEG_AT + LEG / 2
    for side in SIDES:
        for z in GIRTS:
            x, y = on_side(side, (-face - 0.08, face + 0.08), (face - 0.01, face + 0.09))
            soup.box(x, y, (z - 0.08, z + 0.08), C["leg"])
        for low, high in BAYS:
            for way, off in ((1, -0.03), (-1, 0.03)):
                timber(soup, (point(side, -way * LEG_AT, LEG_AT + off, low), point(side, way * LEG_AT, LEG_AT + off, high)),
                       (0.07, 0.14), C["brace"])


def catwalk_frame(soup):
    """The beams on the leg tops, the rim under the deck's edge and the knee braces out to it."""
    for s in (-1, 1):
        soup.box((-DECK + 0.05, DECK - 0.05), (s * LEG_AT - 0.08, s * LEG_AT + 0.08), (8.74, 8.93), C["leg"])
        soup.box((s * LEG_AT - 0.08, s * LEG_AT + 0.08), (-DECK + 0.03, DECK - 0.03), (8.75, 8.925), C["leg"])
        soup.box(span(s * (RAIL_AT - 0.08), s * (RAIL_AT + 0.04)), (-DECK + 0.04, DECK - 0.04), (8.76, 8.935), C["brace"])
        soup.box((-DECK + 0.05, DECK - 0.05), span(s * (RAIL_AT - 0.08), s * (RAIL_AT + 0.04)), (8.765, 8.93), C["brace"])
    for x, y in itertools.product((-LEG_AT, LEG_AT), repeat=2):
        sx, sy = (1 if x > 0 else -1), (1 if y > 0 else -1)
        timber(soup, ((x, y, 7.4), (sx * 3.5, y, 8.8)), (0.12, 0.12), C["brace"])
        timber(soup, ((x, y, 7.4), (x, sy * 3.5, 8.8)), (0.12, 0.12), C["brace"])


def deck(soup):
    """The catwalk and cab floor: boards in two close browns, with the lid of the hatch over the ladder under it."""
    boards = [-DECK + BOARD * i for i in range(1, int(2 * DECK / BOARD) + 1)]

    def paint(normal, centre):
        return C["deck2" if sum(b < centre[0] for b in boards) % 2 else "deck"]
    soup.box((-DECK, DECK), (-DECK, DECK), (FLOOR - 0.08, FLOOR), paint, cuts=(boards, (), ()))
    hatch(soup)


def framed(soup, x, y, z, width, colour):
    """Four strips round the rectangle x, y, over the heights z."""
    for at in x:
        soup.box((at - width / 2, at + width / 2), (y[0] - width / 2, y[1] + width / 2), z, colour)
    for at in y:
        soup.box((x[0] + width / 2 - 0.004, x[1] - width / 2 + 0.004), (at - width / 2, at + width / 2), (z[0] + 0.001, z[1] - 0.001), colour)


def hatch(soup):
    """The shut lid over the ladder, part of the deck: underneath, pale boards in a frame with two cross battens and a ring, so that it reads
    as shut from the ground; on top a panel in a frame, 2 cm proud at most, and a flat ring."""
    x, y = (-0.4, 0.4), (-2.96, -2.33)
    joints = [x[0] + BOARD * i for i in range(1, 4)]

    def pale(_normal, centre):
        return C["board2" if sum(j < centre[0] for j in joints) % 2 else "board"]
    soup.box(x, y, (8.885, 8.925), pale, cuts=(joints, (), ()))
    framed(soup, x, y, (8.87, 8.928), 0.092, C["trim"])
    for at in (y[0] + 0.17, y[1] - 0.17):
        soup.box((x[0] + 0.03, x[1] - 0.03), (at - 0.035, at + 0.035), (8.862, 8.89), C["brace"])
    middle = sum(y) / 2
    framed(soup, (-0.07, 0.07), (middle - 0.06, middle + 0.06), (8.864, 8.889), 0.022, C["iron"])
    soup.box(x, y, (FLOOR - 0.01, FLOOR + 0.01), C["brace"])
    framed(soup, x, y, (FLOOR - 0.008, FLOOR + 0.018), 0.06, C["trim"])
    framed(soup, (-0.07, 0.07), (y[0] + 0.1, y[0] + 0.22), (FLOOR + 0.006, FLOOR + 0.02), 0.018, C["iron"])


def ladder(soup):
    footing(soup, 0.0, LADDER_Y, 0.34, 0.03)
    for x in (-0.23, 0.23):
        soup.box((x - 0.022, x + 0.022), (LADDER_Y - 0.03, LADDER_Y + 0.03), (0.02, 8.888), C["iron"])
        for z in GIRTS:
            soup.box((x - 0.018, x + 0.018), (LADDER_Y, -(LEG_AT + LEG / 2 + 0.07)), (z - 0.03, z + 0.03), C["iron"])
    for n in range(1, int(8.8 / RUNG) + 1):
        soup.box((-0.225, 0.225), (LADDER_Y - 0.016, LADDER_Y + 0.016), (n * RUNG - 0.016, n * RUNG + 0.016), C["iron"])


def guard(soup, start, end, z, high, spacing=1.3):
    """A level rail: posts, a top rail and a middle rail from start = (x, y) to end, on the floor at z."""
    a, b = Vector((*start, z)), Vector((*end, z))
    n = max(1, int((b - a).length / spacing + 0.999))
    for i in range(n + 1):
        p = a.lerp(b, i / n)
        soup.box((p.x - 0.04, p.x + 0.04), (p.y - 0.04, p.y + 0.04), (z - 0.01, z + high - 0.02), C["leg"])
    for h, size in ((high - 0.035, (0.09, 0.07)), (high / 2, (0.05, 0.09))):
        timber(soup, (a + Vector((0, 0, h)), b + Vector((0, 0, h))), size, C["leg"])


def catwalk_rail(soup):
    r = RAIL_AT
    for start, end in (((-r, -r), (r, -r)), ((r, -r), (r, r)), ((-r, r), (-r, -r)), ((-r, r), (GAP[0], r)), ((GAP[1], r), (r, r))):
        guard(soup, start, end, FLOOR, RAIL_HIGH)


# ----- the stair ----------------------------------------------------------------------------------------------------
def nose(foot, way, d):
    """(x, height of the line over the treads' noses) at the distance d along a flight."""
    return way * (d - EDGE), foot + RISE * (d / GOING + 1)


def sloped(soup, flight, y, ends, over, colour):
    """A board that follows a flight: over the distances `ends`, its underside over = (low, high) above the line of the noses."""
    foot, _, way = flight
    (x0, z0), (x1, z1) = (nose(foot, way, d) for d in ends)
    hp.prism_y(soup, [(x0, z0 + over[0]), (x1, z1 + over[0]), (x1, z1 + over[1]), (x0, z0 + over[1])], y, colour)


def stringer(soup, flight, y):
    foot, _, way = flight
    (x0, z0), (x1, z1) = nose(foot, way, 0.0), nose(foot, way, RUN)
    outline = [(x0, z0 + 0.02), (x1, z1 + 0.02), (x1, z1 - 0.32)]
    if foot:
        outline.append((x0, z0 - 0.32))
    else:                                                          # the lowest flight stands on the ground
        outline += [(nose(foot, way, (0.32 / RISE - 1) * GOING)[0], 0.0), (x0, 0.0)]
    hp.prism_y(soup, outline, y, C["leg"])


def flight(soup, spec):
    foot, lane, way = spec
    low, high = LANES[lane]
    for i in range(1, STEPS):
        x = span(way * ((i - 1) * GOING - 0.02 - EDGE), way * (i * GOING - EDGE))
        soup.box(x, (low + 0.006, high - 0.006), (foot + i * RISE - 0.06, foot + i * RISE), C["tread"])     # housed in the stringers
    for y in (low, high):
        side = 1 if y == low else -1
        stringer(soup, spec, span(y - side * 0.025, y + side * 0.035))
        for d in (0.0, RUN / 2, RUN):
            px, pz = nose(foot, way, d)
            soup.box((px - 0.035, px + 0.035), (y - 0.035, y + 0.035), (pz - 0.1, pz + STAIR_RAIL + 0.03), C["leg"])
        for over in ((STAIR_RAIL - 0.04, STAIR_RAIL + 0.03), (0.48, 0.54)):
            sloped(soup, spec, (y - 0.032, y + 0.032), (-0.03, RUN + 0.03), over, C["leg"])
    if not foot:
        soup.box((-EDGE - 0.36, -EDGE + 0.5), (low - 0.02, high + 0.04), (-0.05, 0.015), C["footing"])


def landing(soup, side, z, lanes):
    """The half landing at the end `side` (+-1) at the height z, over the lanes (y0, y1), and what carries it."""
    y0, y1 = lanes
    x = span(side * (EDGE - 0.006), side * END)                  # over the stringers' ends, not flush with them
    joints = [y0 + BOARD * i for i in range(1, int((y1 - y0) / BOARD) + 1)]

    def paint(_normal, centre):
        return C["deck2" if sum(j < centre[1] for j in joints) % 2 else "deck"]
    soup.box(x, (y0, y1), (z - 0.08, z), paint, cuts=((), joints, ()))
    for y in POST_Y:
        soup.box((-POST_X, POST_X), (y - 0.05, y + 0.05), (z - 0.25, z - 0.07), C["leg"])
    for at in (side * (EDGE + 0.05), side * (END - 0.07)):
        soup.box((at - 0.05, at + 0.05), (POST_Y[0] + 0.006, POST_Y[1] - 0.006), (z - 0.22, z - 0.075), C["brace"])
    for leg in (-LEG_AT, LEG_AT):
        soup.box((leg - 0.06, leg + 0.06), (LEG_AT, POST_Y[0] + 0.02), (z - 0.21, z - 0.09), C["brace"])


def stair_posts(soup):
    for x in MID_POSTS:
        footing(soup, x, POST_Y[0], 0.2, 0.2)
        soup.box((x - 0.07, x + 0.07), (POST_Y[0] - 0.09, POST_Y[0] + 0.05), (0.19, FLOOR - 0.12), C["leg"])
    tops = {-1: (FLOOR + RAIL_HIGH, FLOOR - 0.05), 1: (FLOOR - 0.05, FLOOR - 0.05)}
    for side, heights in tops.items():
        for y, top in zip(POST_Y, heights):
            footing(soup, side * POST_X, y, 0.2, 0.2)
            soup.box((side * POST_X - 0.09, side * POST_X + 0.09), (y - 0.09, y + 0.09), (0.19, top), C["leg"])


def stair_braces(soup):
    """X braces on the stair's two ends and two long sides, and between it and the tower's back legs. The end you walk in at stays open
    below the first landing on it."""
    x_end, (near, far) = POST_X, POST_Y
    for side, bays in ((1, BAYS), (-1, BAYS[2:])):
        for (low, high), (way, off) in itertools.product(bays, ((1, -0.028), (-1, 0.028))):
            y0, y1 = (near, far) if way > 0 else (far, near)
            timber(soup, ((side * x_end + off, y0, low), (side * x_end + off, y1, high)), (0.06, 0.12), C["brace"])
    for y, (low, high), (way, off) in itertools.product(POST_Y, BAYS, ((1, -0.028), (-1, 0.028))):
        timber(soup, ((-way * x_end, y + off, low), (way * x_end, y + off, high)), (0.06, 0.12), C["brace"])
    for x, (low, high), (way, off) in itertools.product((-LEG_AT, LEG_AT), BAYS[:3], ((1, -0.028), (-1, 0.028))):
        ends = (LEG_AT, near) if way > 0 else (near, LEG_AT)
        timber(soup, ((x + off, ends[0], low), (x + off, ends[1], high)), (0.06, 0.1), C["brace"])


def stair(soup):
    for spec in FLIGHTS:
        flight(soup, spec)
    both = (INNER - 0.02, POST_Y[1] - 0.012)
    for side, z in ((1, 2.25), (-1, 4.5), (1, 6.75)):
        landing(soup, side, z, both)
        guard(soup, (side * (END - 0.05), INNER), (side * (END - 0.05), OUTER), z, STAIR_RAIL)
        for y in (INNER, OUTER):
            guard(soup, (side * EDGE, y), (side * (END - 0.05), y), z, STAIR_RAIL)
    landing(soup, -1, FLOOR, (DECK, MIDDLE + 0.056))
    guard(soup, (-END + 0.05, RAIL_AT), (-END + 0.05, MIDDLE), FLOOR, RAIL_HIGH)
    guard(soup, (-END + 0.05, MIDDLE), (-EDGE, MIDDLE), FLOOR, RAIL_HIGH)
    stair_posts(soup)
    stair_braces(soup)


# ----- the cab ------------------------------------------------------------------------------------------------------
def panes(side):
    """The ranges along a side that are windows: three a side, one each way of the door at the back."""
    inner = CAB - 0.14
    if side == "back":
        return ((-inner, -DOOR_HALF - 0.1), (DOOR_HALF + 0.1, inner))
    third = (2 * inner - 2 * 0.08) / 3
    return tuple((-inner + i * (third + 0.08), -inner + i * (third + 0.08) + third) for i in range(3))


def boarded(side, rows):
    """The paint of a piece of wall: painted outside, inside and on its underside two tones of wood in rows."""
    into = {"front": (0, 1), "back": (0, -1), "west": (1, 0), "east": (-1, 0)}[side]

    def paint(normal, centre):
        if normal[0] * into[0] + normal[1] * into[1] < 0.5 and normal[2] > -0.5:
            return C["wall"]
        return C["board2" if sum(r < centre[2] for r in rows) % 2 else "board"]
    return paint


def low_wall(soup, side, u):
    """Boards up to the sill."""
    x, y = on_side(side, u, (CAB - WALL, CAB))
    rows = [FLOOR + 0.18 * i for i in range(1, 5)]
    soup.box(x, y, (FLOOR - 0.01, SILL), boarded(side, rows), cuts=((), (), rows))
    x, y = on_side(side, u, (CAB - WALL - 0.02, CAB + 0.01))
    soup.box(x, y, (SILL - 0.01, SILL + 0.04), C["trim"])


def window(soup, side, u):
    """One pane in its frame with an upright and a level glazing bar."""
    a, b = u
    mid = CAB - WALL / 2

    def bar(along, z, deep=0.035):
        x, y = on_side(side, along, (mid - deep, mid + deep))
        soup.box(x, y, z, C["trim"])
    bar((a, a + 0.05), (SILL + 0.02, HEAD))
    bar((b - 0.05, b), (SILL + 0.02, HEAD))
    bar((a + 0.04, b - 0.04), (SILL + 0.03, SILL + 0.09), 0.03)
    bar((a + 0.04, b - 0.04), (HEAD - 0.06, HEAD + 0.01), 0.03)
    bar(((a + b) / 2 - 0.015, (a + b) / 2 + 0.015), (SILL + 0.08, HEAD - 0.05), 0.02)
    bar((a + 0.04, b - 0.04), (SILL + 0.78, SILL + 0.81), 0.017)
    x, y = on_side(side, (a + 0.04, b - 0.04), (mid - 0.006, mid + 0.006))
    soup.box(x, y, (SILL + 0.08, HEAD - 0.05), C["glass"])


def shutter(soup, side, u):
    """A shutter swung up level over its window, propped by two stays from the eave."""
    a, b = u
    x, y = on_side(side, (a + 0.02, b - 0.02), (CAB - 0.01, CAB + 0.84))
    soup.box(x, y, (HEAD + 0.03, HEAD + 0.08), C["shutter"])
    for at in (a + 0.14, b - 0.14):
        timber(soup, (point(side, at, CAB + 0.76, HEAD + 0.07), point(side, at, CAB + 0.76, CEILING + 0.06)), (0.03, 0.03), C["iron"])


def cab_side(soup, side):
    outer, inner = CAB, CAB - WALL
    door = DOOR_HALF if side == "back" else 0.0
    for u in ((-outer + 0.13, -door), (door, outer - 0.13)) if door else ((-outer + 0.13, outer - 0.13),):
        low_wall(soup, side, u)
    for u in panes(side):
        window(soup, side, u)
        shutter(soup, side, u)
    uprights = [(-DOOR_HALF - 0.1, -DOOR_HALF), (DOOR_HALF, DOOR_HALF + 0.1)] if door else [
        (one[1], two[0]) for one, two in zip(panes(side), panes(side)[1:])]
    for u in uprights:
        x, y = on_side(side, u, (inner - 0.008, outer + 0.008))
        soup.box(x, y, (FLOOR - 0.005, HEAD + 0.005), C["trim"])
    x, y = on_side(side, (-outer + 0.12, outer - 0.12), (inner + 0.005, outer - 0.005))
    rows = [HEAD + 0.14]
    soup.box(x, y, (HEAD, TOP - 0.005), boarded(side, rows), cuts=((), (), rows))


def cab(soup):
    for x, y in itertools.product((-1, 1), repeat=2):
        soup.box(span(x * (CAB - 0.14), x * (CAB + 0.01)), span(y * (CAB - 0.14), y * (CAB + 0.01)), (FLOOR - 0.01, TOP), C["trim"])
    for side in SIDES:
        cab_side(soup, side)
    reach = CAB - 0.03
    joints = [-reach + BOARD * i for i in range(1, int(2 * reach / BOARD) + 1)]

    def paint(_normal, centre):
        return C["ceiling2" if sum(j < centre[0] for j in joints) % 2 else "ceiling"]
    soup.box((-reach, reach), (-reach, reach), (CEILING, TOP + 0.02), paint, cuts=(joints, (), ()))


def roof(soup):
    def ring(half, z):
        return [(-half, -half, z), (half, -half, z), (half, half, z), (-half, half, z)]
    hp.solid(soup, [ring(EAVE, TOP), ring(EAVE, TOP + 0.1)], C["trim"])
    hp.solid(soup, [ring(EAVE - 0.04, TOP + 0.09), ring(0.12, APEX)], C["roof"])
    for x, y in itertools.product((-1, 1), repeat=2):
        timber(soup, ((x * (EAVE - 0.06), y * (EAVE - 0.06), TOP + 0.11), (x * 0.1, y * 0.1, APEX + 0.02)), (0.09, 0.07), C["trim"])
    soup.box((-0.16, 0.16), (-0.16, 0.16), (APEX - 0.06, APEX + 0.06), C["trim"])
    cb.pole(soup, ((0, 0, APEX), (0, 0, APEX + 0.65)), 0.02, C["iron"], n=6)
    cb.pole(soup, ((0, 0, APEX + 0.63), (0, 0, APEX + 0.7)), 0.035, C["iron"], n=6)


def door_leaf():
    """The cab door, hinged at its left as you stand inside, opening into the cab: (the frame's parts, the leaf, the hinge)."""
    hinge = (-DOOR_HALF, CAB - WALL, FLOOR)
    leaf = bp.Solids()
    x0, y0 = hinge[0] + 0.003, hinge[1] + 0.002
    y = (y0, y0 + 0.045)
    x1 = x0 + LEAF[0] - 0.006
    leaf.box((x0, x1), y, (FLOOR + 0.006, FLOOR + 1.1), C["shutter"])
    for side in ((x0, x0 + 0.14), (x1 - 0.14, x1)):
        leaf.box(side, y, (FLOOR + 1.09, FLOOR + LEAF[1]), C["shutter"])
    leaf.box((x0 + 0.13, x1 - 0.13), y, (FLOOR + 2.05, FLOOR + LEAF[1]), C["shutter"])
    leaf.box((x0 + 0.13, x1 - 0.13), (y0 + 0.016, y0 + 0.028), (FLOOR + 1.09, FLOOR + 2.06), C["glass"])
    leaf.box((x1 - 0.17, x1 - 0.05), (y0 - 0.05, y0 + 0.095), (FLOOR + 1.0, FLOOR + 1.035), C["iron"])
    return leaf, hinge


# ----- the model ----------------------------------------------------------------------------------------------------
def lamps():
    """The electric lamp: a dome in the middle of the cab's ceiling, switched on the door's post on its latch side (the cab's
    walls are glass at switch height)."""
    out = building_lamps.Lamps()
    out.add("Cab", "dome", (0.0, 0.0, CEILING), switch=(DOOR_HALF + 0.05, CAB - WALL - 0.008, FLOOR + 1.2), switch_face="-y")
    return out


class Lookout:
    """The tower (the root), the cab and catwalk deck, the roof and the door."""

    def __init__(self):
        self.tower, self.cab, self.roof = bp.Solids(), bp.Solids(), bp.Solids()
        for part in (legs, girts_and_braces, catwalk_frame, ladder, stair, catwalk_rail):
            part(self.tower)
        deck(self.cab)
        cab(self.cab)
        roof(self.roof)

    def finish(self):
        coll = common.fresh_collection(NAME)
        common.setup_scene()
        pre = common.name_prefix()

        def thing(name, soup, origin=(0.0, 0.0, 0.0), parent=None, base=(0.0, 0.0, 0.0)):
            points = [Vector(v) - Vector(origin) for v in soup.verts]
            obj = bpy.data.objects.new(pre + name, big_building.Building._mesh(pre + name, points, soup))
            coll.objects.link(obj)
            obj.parent, obj.location = parent, Vector(origin) - Vector(base)
            return obj
        root = thing(NAME, self.tower)
        floor = thing("Storey1", self.cab, (0.0, 0.0, FLOOR), root)
        top = thing("Roof", self.roof, (0.0, 0.0, TOP), root)
        for k, (obj, label) in enumerate(((floor, "Floor 1"), (top, "Roof"))):
            obj["storey"], obj["storey_name"] = k, label
        leaf, hinge = door_leaf()
        thing("CabDoor", leaf, hinge, floor, (0.0, 0.0, FLOOR))
        slot = bpy.data.objects.new(f"{pre}Slot_FireFinder", None)
        coll.objects.link(slot)
        slot.parent, slot.location = root, (0.0, 0.0, FLOOR)
        props_lib.INTERACTIONS[NAME] = {
            "parts": {"CabDoor": {"kind": "hinge", "axis": "z", "pivot": [round(v, 4) for v in hinge], "limit": -95.0, "rest": 0.0}},
            "slots": {"FireFinder": {"position": [0.0, 0.0, FLOOR], "size": [0.9, 0.9, 1.1]}}}
        lamps().place(coll, root, props_lib.INTERACTIONS[NAME], walls=floor, ceiling=floor)
        return root, coll


def build():
    return Lookout()


if __name__ == "__main__":
    if common.wanted(NAME):
        _, built = build().finish()
        common.export_fbx(built, f"Assets/Art/Global/Buildings/Camp/{NAME}.fbx")
    props_lib.write_interactions()
    print("camp lookout done")
