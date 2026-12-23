"""Handheld map scanners (AD_<Race>MapScanner_01): one hold by the rim, six outlines.

Run:  blender --python art/scripts/alien_scanners.py
The plan is in docs/assets/briefs/map-scanners.md. The holder stands at -Y. The origin is the middle of the map area's surface.

Parts every scanner has (m; angles from +X, so -Y is the near edge):
  lens body     the map area r 0.10, flat at z 0, one dark colour; a rim to r 0.125, 0.004 above the area, 0.013 thick under the
                thumb rests; a flat back with a shallow hump 0.12 across and 0.015 deep for the fingertips
  thumb rests   two dished ovals in the rim at -30 and -150 degrees
  buttons       Button1..Button3, slides in pockets of the rim beside the right rest, toward the holder
  Glow          a ring or marks of light between area and rim, or cells in the rim
  markers       Slot_Map, Grip_Rim, Grip_RimLeft (on the rests), a lamp at the glow
Thumb rests and buttons are one colour that stands out from the rim.
Ornaments are sunk into the outer edge of the rim, begin 25 degrees or more from a rest and never stand before the map as the holder
sees it; they leave the plate by up to 0.025:
  Grey          none: a plain lens
  Nordic        two folded wings: four layered feathers each, swept back along the rim, the longest outermost, tips rising
  Reptilian     a crested shield (three far points, one at the near edge), a great horn beside each rest curling up
  Insectoid     overlapping spurred carapace plates, two raised jaws, four legs bent down to the hump's depth, cells in the rim
  Shadow        uneven broken shards with pale edges round a black pool, tilted up and down
  Energy        four crescent segments raised on sloping ribs, a long crystal rising at the far end
"""

import sys
from math import cos, radians, sin
from pathlib import Path
from typing import NamedTuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scifi_kit as kit
from mathutils import Vector

PIECES, piece = kit.lib.registry()

AREA_R, AREA_Z = 0.10, 0.105                # heights as built; _finish lowers the model by AREA_Z
RIM_R, RIM_TOP = 0.125, 0.109
RIM_FLAT = (0.1048, 0.124)                  # buttons, cells and thumb rests are cut into it
LINE_IN, LINE_OUT = 0.1018, 0.1052          # the glow between area and rim
FLAT_BACK = 0.093                           # 0.013 under the floor of a thumb rest
BACK = ((0.030, 0.078), (0.048, 0.0805), (0.058, FLAT_BACK), (0.118, FLAT_BACK))
POCKET_DEEP, TRAVEL = 0.005, 0.002
KEYS = (-57.5, -49.5, -41.5)
KEY_HALF = 4.0
RESTS = (-30.0, -150.0)                     # 4 and 8 o'clock as the holder sees it
REST_HALF, REST_R = 7.5, 0.1146
REST_DEEP = 0.003
SINK_R = 0.118                              # where ornaments start, inside the rim
MARGIN = 0.007                              # the width of an ornament's coloured border
UP = Vector((0.0, 0.0, 1.0))
KNOB = ("Button1", "Button2", "Button3")

SCREEN, BLACK, NAVY = "screen", "black", "navy"
WARM, COOL = "warm", "cool"                 # lamp colours
GREY, WHITE, GOLD = "alien_grey", "enamel_white", "alien_gold"
HIDE, HIDE_DEEP, HORN = "leaf_dark", "pine", "horn_cream"
BEETLE, AMBER = "beetle_green", "glow_amber"
DUSK, DARKEST, PALE, DULL = "alien_dark", "shadow", "siding_grey", "metal_dark"
SILVER, DEEP_BLUE, CYAN = "metal_galv", "truck_blue", "glow_cyan"
LIGHT_KEY = "porcelain"                     # rests and buttons on a dark rim

# hole outlines of buttons and cells: (along the rim, outward) in -1..1, from the left tip round by the inner side
LENS = ((-0.92, 0.0), (-0.4, -0.7), (0.4, -0.7), (0.92, 0.0), (0.4, 0.7), (-0.4, 0.7))
HEX = ((-0.9, 0.0), (-0.45, -0.8), (0.45, -0.8), (0.9, 0.0), (0.45, 0.8), (-0.45, 0.8))
WEDGE = ((-0.9, -0.2), (-0.6, -0.8), (0.6, -0.8), (0.9, -0.2), (0.6, 0.75), (-0.6, 0.75))
PEARL = ((-0.65, 0.0), (-0.32, -0.6), (0.32, -0.6), (0.65, 0.0), (0.32, 0.6), (-0.32, 0.6))
SHARD = ((-0.9, -0.3), (-0.2, -0.85), (0.65, -0.5), (0.9, 0.15), (0.1, 0.85), (-0.7, 0.55))
GEM = ((-0.9, 0.0), (-0.3, -0.7), (0.3, -0.7), (0.9, 0.0), (0.3, 0.7), (-0.3, 0.7))
OVAL = ((-0.94, 0.0), (-0.66, -0.63), (0.0, -0.89), (0.66, -0.63), (0.94, 0.0), (0.66, 0.63), (0.0, 0.89), (-0.66, 0.63))


class Skin(NamedTuple):
    """The colours and button shape of one race's lens body."""
    back: str           # hump and flat back
    edge: str           # the rounded outer edge
    top: str            # the rim's face
    area: str           # the map area
    rest: str           # the dished floor of a thumb rest
    shape: tuple        # button outline
    wall: str           # button pocket
    knob: tuple         # button (side, top)


# ---- the common lens ---------------------------------------------------------------------------------------------------------------

def _angles():
    """Column edges round the disc: one column for each thumb rest and button, the others about 22 degrees."""
    turns = {-22.5 + 22.5 * k for k in range(9)}
    turns |= {180.0, -157.5, -142.5, -122.25, -102.0, -81.75}
    for mid in KEYS:
        turns |= {mid - KEY_HALF, mid + KEY_HALF}
    turns |= {mid + side * REST_HALF for mid in RESTS for side in (-1, 1)}
    return sorted(turns)


ANGLES = _angles()


def _at(angle, radius, z):
    a = radians(angle)
    return Vector((cos(a) * radius, sin(a) * radius, z))


def _sector(mid, half, radii=RIM_FLAT):
    """The rim quad about `mid` degrees: inner a, inner b, outer c, outer d, at the rim top."""
    inner, outer = radii
    return [_at(mid - half, inner, RIM_TOP), _at(mid + half, inner, RIM_TOP),
            _at(mid + half, outer, RIM_TOP), _at(mid - half, outer, RIM_TOP)]


def _hole_points(quad, shape):
    """`shape` mapped into the rim quad (inner a, inner b, outer c, outer d)."""
    a, b, c, d = quad
    out = []
    for u, v in shape:
        s, t = (u + 1) / 2, (v + 1) / 2
        out.append(a.lerp(b, s).lerp(d.lerp(c, s), t))
    return out


def _inlay(shell, corners, shape, colours, deep):
    """Fill the quad `corners` round a six-point hole; the hole gets a face of its own, `deep` below (0 = painted in the surface).
    `colours` is (round the hole, its walls, its floor)."""
    a, b, c, d = corners
    ground, wall, floor = colours
    spots = _hole_points([shell.verts[i] for i in corners], shape)
    top = [shell.vert(q) for q in spots]
    left, t1, t2, right, b2, b1 = top
    for loop in ((a, b, t2, t1), (b, right, t2), (b, c, right), (c, b2, right), (c, d, b1, b2), (d, left, b1), (d, a, left), (a, t1, left)):
        shell.face(loop, ground)
    if not deep:
        shell.face(top, floor)
        return
    low = [shell.vert(q - UP * deep) for q in spots]
    for k in range(6):
        shell.face((top[k], top[(k + 1) % 6], low[(k + 1) % 6], low[k]), wall)
    shell.face(low, floor)


def _thumb_rest(shell, corners, ground, floor):
    """A shallow dished oval in the rim quad `corners`."""
    a, b, c, d = corners
    quad = [shell.verts[i] for i in corners]
    centre = sum(quad, Vector()) / 4
    rim = _hole_points(quad, OVAL)
    lip = [shell.vert(q) for q in rim]
    bowl = [shell.vert(centre.lerp(q, 0.55) - UP * (REST_DEEP * 0.75)) for q in rim]
    deep = shell.vert(centre - UP * REST_DEEP)
    p0, p1, p2, p3, p4, p5, p6, p7 = lip
    for loop in ((a, b, p2), (a, p2, p1), (a, p1, p0), (b, p4, p3), (b, p3, p2), (b, c, p4), (c, p5, p4), (c, p6, p5),
                 (c, d, p6), (d, p7, p6), (d, p0, p7), (d, a, p0)):
        shell.face(loop, ground)
    for k in range(8):
        shell.face((lip[k], lip[(k + 1) % 8], bowl[(k + 1) % 8], bowl[k]), floor)
        shell.face((bowl[k], bowl[(k + 1) % 8], deep), floor)


def _rim_face(shell, quad, mid, skin, cells):
    """One face of the rim's flat: a thumb rest, a button pocket, a painted cell or plain."""
    if any(abs(mid - rest) < 1.0 for rest in RESTS):
        _thumb_rest(shell, quad, skin.top, skin.rest)
    elif any(abs(mid - key) < 1.0 for key in KEYS):
        _inlay(shell, quad, skin.shape, (skin.top, skin.wall, skin.wall), POCKET_DEEP)
    elif any(abs(mid - cell) < 1.0 for cell in cells):
        _inlay(shell, quad, HEX, (skin.top, skin.top, skin.back), 0.0)
    else:
        shell.face((quad[3], quad[2], quad[1], quad[0]), skin.top)


def _lens(p, skin, cells=()):
    """The body every scanner shares; `cells` are the column middles that get a painted six-sided cell."""
    inner, outer = RIM_FLAT
    profile = [*BACK, (RIM_R, 0.098), (RIM_R, 0.106), (outer, RIM_TOP), (inner, RIM_TOP), (0.1015, RIM_TOP), (AREA_R, AREA_Z)]
    colours = [skin.back] * 3 + [skin.edge] * 3 + [skin.top] * 3
    shell = kit.nat.Shell()
    rows = [[shell.vert(_at(a, r, z)) for a in ANGLES] for r, z in profile]
    n = len(ANGLES)
    flat = profile.index((outer, RIM_TOP))
    for band, (low, high) in enumerate(zip(rows, rows[1:])):
        for k in range(n):
            j = (k + 1) % n
            mid = ANGLES[k] + ((ANGLES[j] - ANGLES[k]) % 360.0) / 2
            if band == flat:
                _rim_face(shell, (high[k], high[j], low[j], low[k]), mid, skin, cells)
            else:
                shell.face((low[k], low[j], high[j], high[k]), colours[band])
    shell.face(rows[0], skin.back)
    shell.face(rows[-1], skin.area)
    shell.commit(p)
    for index, key in enumerate(KEYS):
        quad = _sector(key, KEY_HALF)
        _button(p, index, _hole_points(quad, skin.shape), sum(quad, Vector()) / 4, skin.knob)


def _button(p, index, spots, pivot, colours):
    """One button slide in its pocket (outline `spots`, the same `pivot` for every shape): its sides sit SEAT into the pocket walls; it sinks TRAVEL."""
    centre = sum(spots, Vector()) / len(spots)
    edge = [q + (q - centre).normalized() * kit.SEAT for q in spots]
    low = [q - UP * 0.0025 for q in edge]
    high = [q + UP * 0.0006 for q in edge]
    crown = [centre.lerp(q, 0.55) + UP * 0.0013 for q in edge]
    side, top = colours
    with p.part(KNOB[index], pivot=tuple(pivot), kind="slide", axis="z", limit=-TRAVEL):
        kit.loft(p, [low, high, crown], [side, top], caps=(side, top))


def _glow_part(p):
    return p.part("Glow", pivot=(0.0, 0.0, RIM_TOP), kind="slide", axis="z", limit=0.0)


def _line(p, colour, arcs=None):
    """The glow part: a low ridge of light round the area, along each (from, to) arc in degrees; without arcs the whole ring."""
    base = RIM_TOP - kit.SEAT
    section = ((LINE_IN, base), ((LINE_IN + LINE_OUT) / 2, RIM_TOP + 0.0007), (LINE_OUT, base))
    with _glow_part(p):
        if arcs is None:
            shell = kit.nat.Shell()
            rows = [[shell.vert(_at(a, r, z)) for a in ANGLES] for r, z in section]
            n = len(ANGLES)
            for one, two in zip(rows, rows[1:] + rows[:1]):
                for k in range(n):
                    shell.face((one[k], one[(k + 1) % n], two[(k + 1) % n], two[k]), colour)
            shell.commit(p)
            return
        for start, stop in arcs:
            turns = [start] + [a for a in ANGLES if start + 2 < a < stop - 2] + [stop]
            kit.loft(p, [[_at(a, r, z) for r, z in section] for a in turns], colour)


def _inset(p, outline, colour):
    """A flat piece of light lying SEAT into the rim top."""
    kit.loft(p, [[Vector((q.x, q.y, z)) for q in outline] for z in (RIM_TOP - kit.SEAT, RIM_TOP + 0.0009)], colour)


def _lower(p, by):
    """Move everything built so far, moving parts and their pivots included, down by `by`."""
    groups = list(p.groups.values())
    for bm in [*p.parts.values(), *(bm for g in groups for bm in g["parts"].values())]:
        for vert in bm.verts:
            vert.co.z -= by
    for g in groups:
        g["pivot"] = g["pivot"] - UP * by


def _finish(p, lamp, angle=90.0, radius=(LINE_IN + LINE_OUT) / 2):
    """Origin to the map area's surface, then the slot, the two grips and the lamp, over the glow at `angle` and `radius`."""
    _lower(p, AREA_Z)
    p.slot("Map", (0.0, 0.0, 0.0), size=(2 * AREA_R, 2 * AREA_R, 0.005))
    for name, angle in zip(("Rim", "RimLeft"), RESTS):
        p.emit("grip", name, pos=tuple(_at(angle, REST_R, RIM_TOP - REST_DEEP - AREA_Z)))
    kit.lamp(p, "Glow", tuple(_at(angle, radius, 0.012)), colour=lamp)
    return p


# ---- ornaments ---------------------------------------------------------------------------------------------------------------------

def _mirrored(stations):
    """(angle, radius) stations of the right side as those of the left, in rising order of angle."""
    return [(180.0 - angle, radius) for angle, radius in reversed(stations)]


def _blade(p, stations, colours, top=0.1035, thick=0.0055):
    """A thin plate standing off the rim along (angle, outer radius[, rise of its outer edge]) stations, sunk to SINK_R. `colours` is
    (under, edge, margin, face)."""
    under, edge, margin, face = colours
    rings = []
    for angle, out, *rise in stations:
        up = rise[0] if rise else 0.0
        border = max(out - MARGIN, SINK_R + 0.001)
        part = up * (border - SINK_R) / (out - SINK_R)
        rings.append([_at(angle, SINK_R, top - thick), _at(angle, out, top - thick * 0.75 + up), _at(angle, out, top + up),
                      _at(angle, border, top + part), _at(angle, SINK_R, top)])
    around = (under, edge, margin, face, under)
    kit.loft(p, rings, lambda _, k: around[k], caps=(edge, edge))


def _feather(p, side, spine):
    """One flat feather along `spine`, (angle, radius, z, half width) from its shoulder to its point: white, gold at both margins,
    blue underneath. side +1 is the right."""
    points = [_at(angle, radius, z) for angle, radius, z, _ in spine]
    points = [Vector((side * q.x, q.y, q.z)) for q in points]
    rings = []
    for i, (mid, station) in enumerate(zip(points, spine)):
        way = points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]
        across = Vector((-way.y, way.x, 0.0)).normalized() * station[3]
        rings.append([mid + across, mid + across * 0.5, mid - across * 0.5, mid - across, mid - UP * 0.0045])
    around = (GOLD, WHITE, GOLD, DEEP_BLUE, DEEP_BLUE)
    kit.loft(p, rings, lambda _, k: around[k], caps=(GOLD, GOLD))


def _wings(p):
    """Two folded wings: feathers from a shoulder beside each rest, swept back to the far edge, each shorter one lying on the longer
    one outside it."""
    feathers = (((0, 0.128, 0.104, 0.012), (22, 0.133, 0.106, 0.0155), (48, 0.137, 0.112, 0.0165), (68, 0.146, 0.121, 0.012),
                 (80, 0.172, 0.131, 0.001)),
                ((0, 0.124, 0.1052, 0.0115), (20, 0.129, 0.109, 0.0155), (40, 0.133, 0.116, 0.0145), (62, 0.159, 0.128, 0.001)),
                ((0, 0.122, 0.1064, 0.0105), (18, 0.125, 0.112, 0.0135), (31, 0.130, 0.119, 0.012), (45, 0.158, 0.130, 0.001)),
                ((-2, 0.120, 0.1076, 0.009), (13, 0.123, 0.115, 0.0125), (28, 0.153, 0.128, 0.001)))
    for side in (1, -1):
        for spine in feathers:
            _feather(p, side, spine)


def _horn(p, side):
    """A thick horn rooted in the shield beside a rest, curving out, forward and up past the far corner. side +1 is the right."""
    path = [Vector((side * x, y, z)) for x, y, z in ((0.113, 0.016, 0.100), (0.134, 0.034, 0.102), (0.138, 0.070, 0.108),
                                                     (0.136, 0.108, 0.117), (0.128, 0.134, 0.126), (0.115, 0.129, 0.131))]
    kit.sweep(p, HORN, path, (0.012, 0.0115, 0.0098, 0.0072, 0.0048, 0.001), n=5)


def _jaw(p, side):
    """One of the two curved jaws at the far edge. side +1 is the right."""
    path = [Vector((side * x, y, z)) for x, y, z in ((0.028, 0.124, 0.100), (0.048, 0.143, 0.107), (0.033, 0.160, 0.117),
                                                     (0.006, 0.166, 0.123))]
    kit.sweep(p, HORN, path, (0.009, 0.0078, 0.0052, 0.001), n=4)


def _leg(p, side, spine):
    """A jointed leg: (x, y) of its root in the shell, its knee above the rim and its foot down beside the hump. side +1 is the
    right."""
    path = [Vector((side * x, y, z)) for (x, y), z in zip(spine, (0.100, 0.117, 0.0795))]
    kit.sweep(p, HORN, path, (0.0072, 0.0064, 0.0012), n=4)


def _carapace(p):
    """Overlapping shell plates, each ending in a spur: two pairs down the far sides, a head plate between them, a pair at the near
    edge."""
    plates = (([(-5, 0.121), (8, 0.130), (35, 0.146), (38, 0.122)], BEETLE, 0.1035, 0.0055),
              ([(32, 0.121), (46, 0.130), (73, 0.146), (76, 0.122)], HIDE, 0.1020, 0.0048))
    for stations, face, top, thick in plates:
        for side in (stations, _mirrored(stations)):
            _blade(p, side, (HIDE, HORN, face, face), top, thick)
    head = [(70, 0.121), (80, 0.133), (90, 0.137), (100, 0.133), (110, 0.121)]
    _blade(p, head, (HIDE, HORN, BEETLE, BEETLE), 0.1040, 0.0062)
    _blade(p, [(-125, 0.121), (-112, 0.128), (-94, 0.131), (-88, 0.122)], (HIDE, HORN, BEETLE, BEETLE), 0.1035, 0.0055)
    _blade(p, [(-92, 0.122), (-86, 0.131), (-68, 0.128), (-55, 0.121)], (HIDE, HORN, HIDE, HIDE), 0.1020, 0.0048)


def _shards(p):
    """Uneven broken plates, each pointed somewhere else, with pale broken edges. Neighbours lie at two heights."""
    shards = ((-5, 4, 14, 0.147, 0.021), (20, 36, 40, 0.162, -0.018), (43, 48, 66, 0.150, 0.025), (70, 90, 95, 0.140, -0.014),
              (98, 103, 118, 0.168, 0.019), (123, 142, 146, 0.156, -0.021), (150, 155, 170, 0.148, 0.024),
              (172, 180, 185, 0.140, -0.016), (-125, -116, -102, 0.134, -0.014), (-98, -82, -78, 0.132, -0.011),
              (-74, -68, -55, 0.134, -0.016))
    for i, (start, point, stop, far, rise) in enumerate(shards):
        face, top, thick = (DARKEST, 0.1035, 0.0055) if i % 2 else (DUSK, 0.1020, 0.0062)
        _blade(p, [(start, 0.121), (point, far, rise), (stop, 0.121)], (DARKEST, PALE, PALE, face), top, thick)


def _segment(p, stations, lift):
    """A crescent of the outer ring: (angle, outer radius) stations, 0.010 clear of the rim and `lift` above its foot."""
    low, high = 0.099 + lift, 0.104 + lift
    rings = [[_at(a, 0.135, low), _at(a, out, low + 0.0005), _at(a, out, high), _at(a, 0.135, high)] for a, out in stations]
    kit.loft(p, rings, DEEP_BLUE)


def _rib(p, angle, lift):
    """A short beam sloping from inside the rim up into a segment."""
    across = _at(angle + 90, 0.0028, 0.0)
    corners = ((-1, 0.0996), (1, 0.0996), (1, 0.1025), (-1, 0.1025))
    rings = [[_at(angle, r, z + up) + across * s for s, z in corners] for r, up in ((SINK_R, 0.0), (0.1385, lift))]
    kit.loft(p, rings, SILVER)


def _outer_ring(p):
    """Four segments on two ribs each, the far pair higher, and a long crystal rising at the far end."""
    low = [(-4, 0.1395), (8, 0.147), (24, 0.149), (40, 0.1395)]
    high = [(46, 0.1395), (56, 0.155), (68, 0.158), (83, 0.1395)]
    for stations, lift, ribs in ((low, 0.017, (6, 30)), (high, 0.022, (54, 74))):
        for side in (stations, _mirrored(stations)):
            _segment(p, side, lift)
        for angle in ribs:
            _rib(p, angle, lift)
            _rib(p, 180 - angle, lift)
    kit.crystal(p, CYAN, _at(90, 0.121, 0.101), (0, 1, 0.4), 0.0068, 0.050, n=5)


# ---- the six -----------------------------------------------------------------------------------------------------------------------

@piece("Grey")
def grey():
    """Grey: one seamless lens with a ring of light and three lens-shaped buttons."""
    p = kit.Prop("AD_GreyMapScanner_01")
    _lens(p, Skin(GREY, GREY, GREY, SCREEN, DULL, LENS, DULL, (DULL, DULL)))
    _line(p, "glow_green")
    return _finish(p, "green")


@piece("Nordic")
def nordic():
    """Nordic: a white lens between two folded wings with gold edges, deep blue pearls and rests, a white ring of light."""
    p = kit.Prop("AD_NordicMapScanner_01")
    _lens(p, Skin(DEEP_BLUE, GOLD, WHITE, NAVY, DEEP_BLUE, PEARL, DEEP_BLUE, (DEEP_BLUE, DEEP_BLUE)))
    _wings(p)
    _line(p, "glow_white")
    return _finish(p, COOL)


@piece("Reptilian")
def reptilian():
    """Reptilian: a crested shield with gold bands and two great horns, wedge buttons, amber slots."""
    p = kit.Prop("AD_ReptilianMapScanner_01")
    _lens(p, Skin(HIDE_DEEP, GOLD, HIDE, SCREEN, HORN, WEDGE, HIDE_DEEP, (HORN, HORN)))
    colours = (HIDE_DEEP, GOLD, GOLD, HIDE)
    right = [(-5, 0.121), (8, 0.128), (27, 0.128), (50, 0.164), (68, 0.136)]
    _blade(p, [*right, (90, 0.160), *_mirrored(right)], colours)
    _blade(p, [(-125, 0.121), (-106, 0.128), (-90, 0.137), (-74, 0.128), (-55, 0.121)], colours)
    for side in (1, -1):
        _horn(p, side)
    with _glow_part(p):
        for angle in (33.75, 56.25, 78.75, 101.25, 123.75, 146.25):
            _inset(p, [_at(angle - 5, LINE_IN, 0), _at(angle + 5, LINE_IN, 0), _at(angle + 3.5, LINE_OUT, 0),
                       _at(angle - 3.5, LINE_OUT, 0)], AMBER)
    return _finish(p, WARM)


@piece("Insectoid")
def insectoid():
    """Insectoid: overlapping carapace plates, two jaws, six-sided cells in the rim (some lit) and six-sided buttons."""
    p = kit.Prop("AD_InsectoidMapScanner_01")
    _lens(p, Skin(HIDE, BEETLE, BEETLE, SCREEN, HORN, HEX, HIDE, (HORN, HORN)), cells=(33.75, 78.75, 101.25, 146.25))
    _carapace(p)
    for side in (1, -1):
        _jaw(p, side)
        for spine in (((0.119, 0.018), (0.141, 0.036), (0.146, 0.004)), ((0.096, 0.074), (0.132, 0.102), (0.147, 0.076))):
            _leg(p, side, spine)
    with _glow_part(p):
        for angle in (11.25, 56.25, 123.75, 168.75):
            _inset(p, _hole_points(_sector(angle, 7.5, (0.107, 0.121)), HEX), AMBER)
    return _finish(p, WARM, angle=56.25, radius=0.114)


@piece("Shadow")
def shadow():
    """Shadow: broken shards round a black pool, shard buttons, one slit of light broken round the area."""
    p = kit.Prop("AD_ShadowMapScanner_01")
    _lens(p, Skin(DUSK, PALE, DUSK, BLACK, LIGHT_KEY, SHARD, DULL, (LIGHT_KEY, LIGHT_KEY)))
    _shards(p)
    _line(p, "glow_white", ((-66, -24), (26, 72), (80, 154), (-154, -116)))
    return _finish(p, COOL)


@piece("Energy")
def energy():
    """Energy Being: a thin ring with four segments carried on ribs, a long crystal at the far end, a plain dark map disc."""
    p = kit.Prop("AD_EnergyMapScanner_01")
    _lens(p, Skin(DEEP_BLUE, SILVER, SILVER, SCREEN, NAVY, GEM, NAVY, (NAVY, NAVY)))
    _outer_ring(p)
    _line(p, CYAN)
    return _finish(p, COOL)


if __name__ == "__main__":
    kit.lib.run(PIECES, "Props")
