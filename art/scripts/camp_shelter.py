"""Tents, tarps, a screen house, a pop-up canopy and two hammocks (docs/assets/briefs/camping.md, Shelter).

Run:  blender --python art/scripts/camp_shelter.py
Cloth is a closed solid, hollow, with a floor sheet; door flaps are moving parts. Front (the door) is -Y, the ground is z = 0;
CP_Hammock_02 hangs between two tree trunks, its origin on the ground midway between them.
"""

import sys
from math import cos, pi, radians, sin, sqrt
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
import camp_lib as camp
import fresh_lib as lib
from camp_lib import Cloth, floor, guy, hoop, mesh_window, panel, tube
from fresh_lib import Prop
from mathutils import Vector

HINGE = "hinge"
ORANGE, CREAM, GREEN, TAN, BLUE, GREY = "basket_orange", "cream", "fabric_green", "tan", "fabric_blue", "fabric_grey"
NAVY, BASE, DARK, ZIP = "truck_blue", "office_dark", "metal_dark", "black"
MUSTARD = "fabric_mustard"
ALU, WOOD, ROPE, TARP_BLUE = "metal_galv", "log", "straw", "label_blue"
FLAP = 0.006            # m: a door flap's thickness
LAID = FLAP - 0.0004    # m: how far a shut flap's face stands out of the wall, so its back lies 0.4 mm inside it

PIECES, piece = lib.registry()


def _rect(hx, hy, cy=0.0):
    return [(-hx, cy - hy), (hx, cy - hy), (hx, cy + hy), (-hx, cy + hy)]


def _flap(p, role, faces, pivot, limit, inside, axis="z"):
    """A door flap: the faces [(points, colour)] as their own moving part."""
    with p.part(role, pivot=pivot, kind=HINGE, axis=axis, limit=limit):
        cloth = Cloth()
        for points, colour in faces:
            cloth.face(points, colour)
        cloth.commit(p, FLAP, inside=inside)


# ---- dome tents --------------------------------------------------------------------------------------------------------------------

DOME_R, DOME_H = 1.09, 1.26
LEVELS = (0, 9, 30, 50, 68, 90)                       # degrees up the dome; the door ends at the fourth
CORNERS = ((-1, -1), (1, -1), (1, 1), (-1, 1))


def _dome_size(t):
    """Half the width of the dome's ring and its height, `t` degrees up."""
    if t >= 90:
        return 0.0, DOME_H
    return DOME_R * cos(radians(t)) ** 0.85, DOME_H * sin(radians(t)) ** 0.95


def _dome_point(cy, t, side, u):
    """A point of the ring: side 0 is the front, u runs from one pole to the next; the sides between poles are drawn in."""
    r, z = _dome_size(t)
    a, b = CORNERS[side], CORNERS[(side + 1) % 4]
    pinch = 0.11 * sin(pi * u) if side and 0 < t < 90 else 0.0
    x = (a[0] + (b[0] - a[0]) * u) * r * (1 - pinch)
    y = (a[1] + (b[1] - a[1]) * u) * r * (1 - pinch)
    return Vector((x, cy + y, z * (1 - pinch * 0.7)))


def _seam(cy, t, u):
    """A front point of the ring. Up the doorway's two sides (u a quarter or three quarters) the seam runs straight in x from the foot
    to the head of the opening, so the door can turn about a line along its own edge without cutting into the fly."""
    point = _dome_point(cy, t, 0, u)
    if u in (0.25, 0.75) and t <= LEVELS[3]:
        foot, head = _dome_point(cy, 0, 0, u), _dome_point(cy, LEVELS[3], 0, u)
        point.x = foot.x + (head.x - foot.x) * point.z / head.z
    return point


def _dome_cloth(p, cy, colour, top):
    """The fly and walls as one sheet, with a doorway left open in the curved front: half the front, four fifths up."""
    rows = [[_seam(cy, t, s / 4) if s < 4 else _dome_point(cy, t, s // 4, (s % 4) / 4) for s in range(16)] for t in LEVELS]
    rows = [row + row[:1] for row in rows]

    def paint(i, _):
        if i == 0:
            return BASE
        return top if i == len(LEVELS) - 2 else colour
    cloth = Cloth()
    cloth.grid(rows, paint, skip={(i, j) for i in range(3) for j in (1, 2)})
    cloth.commit(p, inside=(0, cy, 0.3))
    floor(p, _rect(DOME_R - 0.006, DOME_R - 0.006, cy))


def _dome_poles(p, cy):
    """Two bent poles from corner to corner, the second passing over the first, and a corner cord to a peg at each foot."""
    for number, (a, b) in enumerate(((0, 2), (1, 3))):
        path = []
        for corner, levels in ((a, LEVELS[:-1]), (b, LEVELS[-2::-1])):
            out = Vector((CORNERS[corner][0], CORNERS[corner][1], 0)) * (0.009 / sqrt(2))
            if corner == b:
                path.append(Vector((0, cy, DOME_H + 0.01 + 0.02 * number)))
            path.extend(_dome_point(cy, t, corner, 0.0) + out + Vector((0, 0, 0.004)) for t in levels)
        tube(p, ALU, path, 0.012)
    for sx, sy in CORNERS:
        guy(p, (sx * (DOME_R + 0.004), cy + sy * (DOME_R + 0.004), 0.025), (sx * (DOME_R + 0.12), cy + sy * (DOME_R + 0.12)))


def _door_edge(cy):
    """The doorway's right side as points up the dome's front: the three levels of the opening and a lap above it."""
    edge = [_seam(cy, t, 0.75) for t in LEVELS[:4]]
    above = edge[-1].lerp(_dome_point(cy, LEVELS[4], 0, 0.75), 0.07)
    return edge + [above]


def _door_hinge(cy):
    """The door's hinge line: beside its straight left seam, 2.8 cm out from the door's edge and set forward to the seam's furthest bulge,
    so the edge lifts off the fly instead of cutting into it."""
    seam = [_seam(cy, t, 0.25) for t in LEVELS[:4]]
    foot, head = seam[0], seam[-1]
    bulge = max(foot.lerp(head, q.z / head.z).y - q.y for q in seam)
    pivot = foot + Vector((-0.04, -bulge - FLAP, 0))
    return pivot, (head - foot).normalized()


def _dome_door(p, cy, colour, limit):
    """The front door lying in the dome's curve, a zip down its middle, hinged along its tilted left seam."""
    rows = [[Vector((x, edge.y - LAID, edge.z)) for x in (-edge.x - 0.012, -0.011, 0.011, edge.x + 0.012)]
            for edge in _door_edge(cy)]
    pivot, axis = _door_hinge(cy)
    with p.part("Door", pivot=pivot, kind=HINGE, axis=[round(v, 8) for v in axis], limit=limit):
        cloth = Cloth()
        cloth.grid(rows, lambda _, j: ZIP if j == 1 else colour)
        cloth.commit(p, FLAP, inside=(0, cy, 0.3))


@piece("TentDome01")
def dome_tent():
    """A square dome tent: two crossed poles over flat panels, a dark tub floor and a curved door that swings aside."""
    p = Prop("CP_TentDome_01")
    _dome_cloth(p, 0.0, ORANGE, CREAM)
    _dome_poles(p, 0.0)
    _dome_door(p, 0.0, CREAM, -120)
    return p


@piece("TentDome02")
def dome_porch():
    """The dome with a porch fly stretched forward over a hoop."""
    p = Prop("CP_TentDome_02")
    cy, front = 0.4, -1.5
    _dome_cloth(p, cy, GREEN, TAN)
    _dome_poles(p, cy)
    _dome_door(p, cy, TAN, -54)
    hoop_line = [(-0.9, 0.0), (-0.89, 0.66), (-0.76, 1.08), (-0.45, 1.21), (0.0, 1.25)]
    back = [_dome_point(cy, t, 0, 0.0) + Vector((-0.008, -0.008, 0.014)) for t in LEVELS[1:-1]]
    back = [_dome_point(cy, 0, 0, 0.0) + Vector((-0.008, -0.008, 0.0))] + back[1:]
    back.append(Vector((0.0, cy, DOME_H + 0.035)))
    ahead = [Vector((x, front, z)) for x, z in hoop_line]
    rows = [line + [Vector((-v.x, v.y, v.z)) for v in line[-2::-1]] for line in (ahead, back)]
    middle = [a.lerp(b, 0.5) - Vector((0, 0, 0.0 if k in (0, len(rows[0]) - 1) else -0.025)) for k, (a, b) in enumerate(zip(*rows))]
    cloth = Cloth()
    cloth.grid([rows[0], middle, rows[1]], lambda i, j: TAN if j in (3, 4) else GREEN)
    cloth.commit(p, inside=(0, -0.7, 0.2))
    tube(p, ALU, [v + Vector((v.x * 0.012, 0, 0.004)) for v in rows[0]], 0.012)
    for side in (-1, 1):
        guy(p, (side * 0.9, front, 0.03), (side * 1.12, front - 0.18))
        guy(p, (side * 0.45, front, 1.21), (side * 0.95, front - 0.5))
    return p


# ---- ridge tents -------------------------------------------------------------------------------------------------------------------

A, L, H = 0.75, 1.05, 1.17            # the A-frame tent: half width, half length, ridge height
DOOR, DOOR_SIDE, DOOR_TOP = 0.3, 0.6, 0.98


def _side_edge(s, y, k, parts=3):
    """Point k of `parts` up the sloping edge of an end wall."""
    return Vector((s * A * (1 - k / max(1, parts)), y, H * k / max(1, parts)))


def _ridge_front(cloth, y, colour, parts=3):
    """The door end: a wall either side of the pointed doorway, meeting above it."""
    for s in (-1, 1):
        points = [_side_edge(s, y, 0, parts), (s * DOOR, y, 0), (s * DOOR, y, DOOR_SIDE), (0, y, DOOR_TOP)]
        points.extend(_side_edge(s, y, k, parts) for k in range(parts, 0, -1))
        cloth.face(points, colour)


def _ridge_door(p, s, y, colour):
    """One half of the doorway, hinged up its outer side; a dark zip down the middle."""
    top = DOOR_TOP + 0.015
    edge = 0.025
    near = top - (top - DOOR_SIDE - 0.015) * edge / DOOR
    front = y - LAID
    faces = [([(s * DOOR, front, 0), (s * edge, front, 0), (s * edge, front, near), (s * DOOR, front, DOOR_SIDE + 0.015)], colour),
             ([(s * edge, front, 0), (s * 0.001, front, 0), (s * 0.001, front, top), (s * edge, front, near)], ZIP)]
    _flap(p, "DoorLeft" if s < 0 else "DoorRight", faces, (s * DOOR, front, 0), 105 * s, (0, 0, 0.4))


def _a_poles(p, y, out):
    """An A of two poles over one end, crossing above the ridge side by side; `out` points away from the tent."""
    for number, s in enumerate((-1, 1)):
        here = y + out * (0.008 + 0.022 * number)
        foot = Vector((s * (A + 0.015), here, 0))
        apex = Vector((0, here, H + 0.02))
        tube(p, ALU, [foot, foot.lerp(apex, 1.07)], 0.012)


@piece("TentRidge01")
def ridge_tent():
    """An A-frame tent: two sagging slopes, a two-flap door, an A of poles at each end, guy lines and pegs."""
    p = Prop("CP_TentRidge_01")
    cloth = Cloth()
    for s in (-1, 1):
        rows = panel(((s * A, -L, 0), (s * A, L, 0), (0, L, H), (0, -L, H)), 4, 3, 0.04, (-s * 0.84, 0, -0.54))
        cloth.grid(rows, lambda i, j: BASE if i == 0 else BLUE)
    _ridge_front(cloth, -L, BLUE)
    cloth.face([_side_edge(-1, L, k) for k in range(4)] + [_side_edge(1, L, k) for k in range(2, -1, -1)], BLUE)
    cloth.commit(p, inside=(0, 0, 0.4))
    floor(p, _rect(A - 0.008, L - 0.004))
    _ridge_door(p, -1, -L, CREAM)
    _ridge_door(p, 1, -L, CREAM)
    for end in (-1, 1):
        _a_poles(p, end * L, end)
        guy(p, (0, end * (L + 0.02), H + 0.015), (0, end * (L + 0.65)))
        for s in (-1, 1):
            guy(p, (s * A, end * (L - 0.02), 0.012), (s * (A + 0.14), end * (L + 0.1)))
    return p


def _solo_section(y, a, h):
    return [Vector((x * a, y, z * h)) for x, z in ((-1, 0), (-0.96, 0.5), (-0.6, 0.88), (0, 1), (0.6, 0.88), (0.96, 0.5), (1, 0))]


@piece("TentSolo01")
def solo_tent():
    """A low one-person tunnel tent: three hoops, the highest at the door."""
    p = Prop("CP_TentSolo_01")
    stations = ((-1.1, 0.45, 0.92), (-0.55, 0.43, 0.8), (0.0, 0.43, 0.78), (0.55, 0.40, 0.63), (1.1, 0.39, 0.55))
    rows = [_solo_section(*s) for s in stations]
    cloth = Cloth()
    cloth.grid(rows, lambda i, j: BASE if j in (0, 5) else MUSTARD)
    front = rows[0]
    dx, dh = 0.6 * 0.45, 0.62
    for s, ends in ((-1, (0, 1, 2)), (1, (6, 5, 4))):
        corners = [front[ends[0]], (s * dx, -1.1, 0), (s * dx, -1.1, dh), front[ends[2]], front[ends[1]]]
        cloth.face(corners, MUSTARD)
    cloth.face([(-dx, -1.1, dh), (dx, -1.1, dh), front[4], front[3], front[2]], MUSTARD)
    cloth.face(rows[-1], MUSTARD)
    cloth.commit(p, inside=(0, 0, 0.25))
    floor(p, [(-0.44, -1.096), (0.44, -1.096), (0.385, 1.096), (-0.385, 1.096)])
    y = -1.1 - LAID
    top = dh + 0.015
    _flap(p, "Door", [([(-dx, y, 0), (dx - 0.025, y, 0), (dx - 0.025, y, top), (-dx, y, top)], GREY),
                      ([(dx - 0.025, y, 0), (dx + 0.012, y, 0), (dx + 0.012, y, top), (dx - 0.025, y, top)], ZIP)],
          (-dx, y, 0), -105, (0, 0, 0.3))
    for k, inset in ((0, 0.008), (2, 0.0), (4, -0.008)):
        line = rows[k]
        tube(p, ALU, [v * 1.0 + Vector((v.x * 0.02, inset, 0.008 if v.z else 0.0)) for v in line], 0.011)
    for s in (-1, 1):
        guy(p, (s * 0.295, -1.092, 0.752), (s * 0.75, -1.45))
    guy(p, (0, 1.1, 0.555), (0, 1.5))
    for s in (-1, 1):
        guy(p, (s * 0.455, -1.092, 0.02), (s * 0.6, -1.2))
        guy(p, (s * 0.395, 1.092, 0.02), (s * 0.54, 1.2))
    return p


# ---- cabin and wall tents ----------------------------------------------------------------------------------------------------------

HW, HD, EAVE, RIDGE, RX = 1.8, 1.35, 1.9, 2.25, 0.9
XS = (-1.8, -1.5, -1.45, -0.75, -0.7, -0.46, 0.0, 0.46, 0.7, 0.75, 1.45, 1.5, 1.8)
YS = (-1.35, -0.5, -0.45, 0.45, 0.5, 1.35)
ZS = (0.0, 0.8, 0.85, 1.40, 1.45, 1.84, EAVE)


def _fan(cloth, edge, middle, colour):
    """Triangles from `middle` to every side of the closed line `edge`."""
    for a, b in zip(edge, edge[1:] + edge[:1]):
        cloth.face((a, b, middle), colour)


def _framed(columns):
    """Paint for a wall: a tan frame on the cells round the window columns."""
    def paint(i, j):
        return TAN if 1 <= i <= 3 and any(abs(j - c) <= 1 for c in columns) else GREEN
    return paint


def _cabin_walls(cloth):
    door = {(i, j) for i in range(5) for j in (5, 6)}
    windows = {(2, 2), (2, 9)}
    cloth.grid([[Vector((x, -HD, z)) for x in XS] for z in ZS], _framed((2, 9)), skip=door | windows)
    cloth.grid([[Vector((x, HD, z)) for x in XS] for z in ZS], _framed((2, 9)), skip=windows)
    for s in (-1, 1):
        cloth.grid([[Vector((s * HW, y, z)) for y in YS] for z in ZS], _framed((2,)), skip={(2, 2)})


def _cabin_roof(cloth):
    middle = (EAVE + RIDGE) / 2 - 0.035
    for s in (-1, 1):
        edge = [(x, s * HD, EAVE) for x in XS] + [(RX, 0, RIDGE), (0, 0, RIDGE), (-RX, 0, RIDGE)]
        _fan(cloth, edge, (0, s * HD / 2, middle), TAN)
        edge = [(s * HW, y, EAVE) for y in YS] + [(s * RX, 0, RIDGE)]
        _fan(cloth, edge, (s * (HW + RX) / 2, 0, middle + 0.008), TAN)


def _cabin_frame(p):
    """Upright poles at the corners, rails along the eaves, hips and ridge, and a guy from every corner."""
    ox, oy = HW + 0.014, HD + 0.014
    corners = [(sx * ox, sy * oy) for sx, sy in CORNERS]
    for (x, y), (sx, sy) in zip(corners, CORNERS):
        tube(p, DARK, [(x, y, 0), (x, y, EAVE + 0.01)], 0.02)
        tube(p, DARK, [(x, y, EAVE), (sx * RX, 0, RIDGE + 0.012)], 0.015)
        guy(p, (x, y, EAVE), (sx * (HW + 0.45), sy * (HD + 0.45)))
    for (x0, y0), (x1, y1) in zip(corners, corners[1:] + corners[:1]):
        tube(p, DARK, [(x0, y0, EAVE), (x1, y1, EAVE)], 0.015)
    tube(p, DARK, [(-RX - 0.02, 0, RIDGE + 0.014), (RX + 0.02, 0, RIDGE + 0.014)], 0.015)


def _cabin_door(p):
    """The door panel with its mesh window, open behind like the walls', and the zip pull that slides up its free edge."""
    y = -HD - LAID
    xs, zs = (-0.46, -0.3, 0.3, 0.43, 0.475), (0.0, 0.9, 1.4, 1.855)
    with p.part("Door", pivot=(-0.46, y, 0), kind=HINGE, axis="z", limit=-105):
        cloth = Cloth()
        cloth.grid([[Vector((x, y, z)) for x in xs] for z in zs], lambda i, j: ZIP if j == 3 else TAN, skip={(1, 1)})
        cloth.commit(p, FLAP, inside=(0, 0, 0.9))
        mesh_window(p, (0.0, y + FLAP / 2, 1.15), (0.6, 0.5), "y")
    with p.part("ZipPull", pivot=(0.452, y - 0.008, 0.12), kind="slide", axis="z", limit=1.65, on="Door"):
        p.box(ALU, (0.452, y - 0.0045, 0.12), (0.024, 0.01, 0.055))
        p.box(ROPE, (0.452, y - 0.009, 0.085), (0.012, 0.006, 0.05))


@piece("TentCabin01")
def cabin_tent():
    """A family cabin tent: upright walls with mesh windows, a hip roof, a standing-height door and an outside frame."""
    p = Prop("CP_TentCabin_01")
    cloth = Cloth()
    _cabin_walls(cloth)
    _cabin_roof(cloth)
    cloth.commit(p, inside=(0, 0, 0.9))
    floor(p, _rect(HW - 0.004, HD - 0.004))
    for s in (-1, 1):
        for x in (-1.1, 1.1):
            mesh_window(p, (x, s * (HD - 0.004), 1.125), (0.7, 0.55), "y")
        mesh_window(p, (s * (HW - 0.004), 0, 1.125), (0.9, 0.55), "x", TAN)
    _cabin_frame(p)
    _cabin_door(p)
    return p


WW, WD, WE, WR = 1.5, 1.2, 1.0, 2.2
WDOOR, WTOP = 0.4, 1.82                   # its doorway: half width and height
     # the wall tent: half width, half depth, eave and ridge
WZ = (0.0, 0.1, 0.9, 1.0)
WY = (-1.2, -0.6, 0.0, 0.6, 1.2)


def _wall_edge(s, y, k):
    """Point k of 3 up the sloping edge of a gable."""
    return Vector((s * WW * (1 - k / 3), y, WE + (WR - WE) * k / 3))


def _wall_gables(cloth):
    for s in (-1, 1):
        points = [(s * WW, -WD, 0), (s * WDOOR, -WD, 0), (s * WDOOR, -WD, WTOP), (0, -WD, WTOP)]
        points += [_wall_edge(s, -WD, k) for k in (3, 2, 1, 0)] + [(s * WW, -WD, z) for z in (0.9, 0.1)]
        cloth.face(points, TAN)
    back = [(-WW, WD, z) for z in WZ] + [_wall_edge(-1, WD, k) for k in (1, 2, 3)]
    back += [_wall_edge(1, WD, k) for k in (2, 1)] + [(WW, WD, z) for z in WZ[::-1]]
    cloth.face(back, TAN)


def _wall_fittings(p):
    """Wooden ridge and upright poles, the rolled side tied under the eave, and the collar for a stove pipe."""
    tube(p, WOOD, [(0, WD - 0.07, 0), (0, WD - 0.07, WR - 0.08)], 0.03, n=6)
    y = -(WD - 0.07)
    for s in (-1, 1):
        post = (s * (WDOOR + 0.05), y, 1.80)
        tube(p, WOOD, [(post[0], y, 0), post], 0.03, n=6)
        tube(p, WOOD, [post, (0, y, WR - 0.08)], 0.028, n=6)
    tube(p, WOOD, [(0, -WD - 0.14, WR - 0.066), (0, WD + 0.14, WR - 0.066)], 0.048, n=6)
    tube(p, CREAM, [(WW + 0.045, -0.64, 0.925), (WW + 0.045, 0.64, 0.925)], 0.062, n=8)
    for y in (-0.35, 0.35):
        hoop(p, "wood_dark", (WW + 0.045, y, 0.925), 0.062, 0.008, (0, 1, 0))
    node = panel(((-WW, -WD, WE), (-WW, WD, WE), (0, WD, WR), (0, -WD, WR)), 4, 3, 0.02, (0.62, 0, -0.78))[1][3]
    normal = Vector((-(WR - WE), 0, WW)).normalized()
    tube(p, ZIP, [node - normal * 0.004, node + normal * 0.007], 0.085, n=8)
    hoop(p, DARK, node + normal * 0.008, 0.095, 0.016, normal)


@piece("TentWall01")
def wall_tent():
    """A canvas wall tent: low walls, a steep roof on a wooden ridge pole, one side rolled up, a stove collar."""
    p = Prop("CP_TentWall_01")
    cloth = Cloth()
    for s in (-1, 1):
        rows = panel(((s * WW, -WD, WE), (s * WW, WD, WE), (0, WD, WR), (0, -WD, WR)), 4, 3, 0.02, (-s * 0.62, 0, -0.78))
        cloth.grid(rows, CREAM)
        cloth.grid([[Vector((s * WW, y, z)) for y in WY] for z in WZ], lambda i, j: "wood_dark" if i == 0 else TAN,
                   skip={(1, 1), (1, 2)} if s > 0 else ())
    _wall_gables(cloth)
    cloth.commit(p, inside=(0, 0, 0.8))
    floor(p, _rect(WW - 0.004, WD - 0.004), colour="wood_dark")
    y = -WD - LAID
    for s, role in ((-1, "DoorLeft"), (1, "DoorRight")):
        top = WTOP + 0.015
        faces = [([(s * WDOOR, y, 0), (s * 0.04, y, 0), (s * 0.04, y, top), (s * WDOOR, y, top)], CREAM),
                 ([(s * 0.04, y, 0), (s * 0.002, y, 0), (s * 0.002, y, top), (s * 0.04, y, top)], "wood_dark")]
        _flap(p, role, faces, (s * WDOOR, y, 0), 105 * s, (0, 0, 0.8))
    _wall_fittings(p)
    for y in (-WD + 0.01, WD - 0.01):
        for s in (-1, 1):
            guy(p, (s * WW, y, WE), (s * (WW + 0.55), y))
    guy(p, (-WW, 0, WE), (-WW - 0.55, 0))
    return p


# ---- fallen and torn ---------------------------------------------------------------------------------------------------------------

def _heap(x, y):
    """The height of the fallen dome's cloth at (x, y): a few humps, flat on the ground at the edge."""
    humps = ((-0.25, 0.1, 0.5, 0.42), (0.5, 0.35, 0.33, 0.3), (0.35, -0.45, 0.22, 0.35), (-0.6, -0.4, 0.2, 0.28))
    edge = max(0.0, 1 - (x / 1.2) ** 6) * max(0.0, 1 - (y / 1.05) ** 6)
    return 0.012 + edge * max(h * max(0.0, 1 - ((x - a) ** 2 + (y - b) ** 2) / (w * w * 2.6)) for a, b, h, w in humps)


def _heap_point(rng, i, j):
    x, y = -1.2 + 0.3 * j, -1.05 + 0.3 * i
    if 0 < i < 7 and 0 < j < 8:
        x, y = x + rng.uniform(-0.09, 0.09), y + rng.uniform(-0.09, 0.09)
    else:
        x, y = x * rng.uniform(0.9, 1.0), y * rng.uniform(0.9, 1.0)
    return Vector((x, y, _heap(x, y) + rng.uniform(0.0, 0.03)))


def _heap_rows():
    rng = Random(41)
    return [[_heap_point(rng, i, j) for j in range(9)] for i in range(8)]


def _on_heap(rows, i, j, lift=0.012):
    return rows[i][j] + Vector((0, 0, lift))


@piece("TentCollapsed01")
def collapsed_tent():
    """A fallen dome: the cloth in folds on the ground, one pole poking up through it, another lying across."""
    p = Prop("CP_TentCollapsed_01")
    rows = _heap_rows()
    cloth = Cloth()

    def paint(i, j):
        if i == 0 or j == 0:
            return BASE
        return CREAM if (i in (3, 4) and j > 2) else ORANGE
    cloth.grid(rows, paint)
    cloth.commit(p, up=True)
    floor(p, [(-0.85, -0.7), (0.95, -0.75), (1.28, 0.98), (-0.8, 0.75)], top=0.008)
    peak = max((pt for row in rows[2:6] for pt in row[2:6]), key=lambda v: v.z)
    broken = [Vector((-1.14, -1.0, 0.0)), Vector((-0.72, -0.62, 0.34)), peak + Vector((0, 0, -0.02)),
              peak + Vector((0.34, 0.2, 0.3)), peak + Vector((0.6, 0.34, 0.33))]
    tube(p, ALU, broken, 0.012)
    tube(p, DARK, [broken[-1], broken[-1] + Vector((0.07, 0.05, -0.06))], 0.009)
    across = [Vector((1.3, -1.12, 0.012))] + [_on_heap(rows, i, 8 - i) for i in range(1, 7)] + [Vector((-1.22, 1.12, 0.012))]
    tube(p, ALU, across, 0.012)
    guy(p, (-1.14, -1.0, 0.012), (-1.45, -1.2))
    guy(p, (1.3, -1.12, 0.012), (1.45, -1.35))
    guy(p, _on_heap(rows, 7, 8, 0.0), (1.45, 1.2))
    return p


TORN_Y = (-1.05, -0.7, -0.35, 0.0, 0.35, 0.7, 1.05)
TORN_H = (1.17, 1.1, 0.96, 0.74, 0.55, 0.44, 0.38)


def _torn_point(s, j, k):
    """Point j along and k of 4 up one slope of the ridge tent whose back pole is gone."""
    a = A + 0.02 * j
    v = k / 4
    sag = 0.05 * sin(pi * j / 6) * sin(pi * v) * (1 + 0.8 * j / 6)
    return Vector((s * (a * (1 - v) - sag * 0.8), TORN_Y[j], max(0.0, TORN_H[j] * v - sag * 0.6)))


def _torn_side(cloth, s):
    """One slope of the torn tent; the one at -X has the hole, its edges pulled ragged."""
    ragged = {(2, 3): (0.07, 0.03), (3, 3): (-0.05, -0.09), (1, 3): (0.02, 0.06), (2, 2): (0.0, 0.11), (2, 4): (-0.09, 0.0)}
    rows = [[_torn_point(s, j, k) for j in range(7)] for k in range(5)]
    hole = set()
    if s < 0:
        hole = {(1, 2), (1, 3), (2, 2), (2, 3)}
        for (k, j), (along, up) in ragged.items():
            rows[k][j] = rows[k][j] + Vector((up * 0.6, along, up))
    cloth.grid(rows, lambda i, _: BASE if i == 0 else GREEN, skip=hole)


def _torn_cloth():
    cloth = Cloth()
    for s in (-1, 1):
        _torn_side(cloth, s)
    for s in (-1, 1):
        points = [_torn_point(s, 0, 0), (s * DOOR, -L, 0), (s * DOOR, -L, DOOR_SIDE), (0, -L, DOOR_TOP)]
        cloth.face(points + [_torn_point(s, 0, k) for k in (4, 3, 2, 1)], GREEN)
    cloth.face([_torn_point(-1, 6, k) for k in range(5)] + [_torn_point(1, 6, k) for k in (3, 2, 1, 0)], GREEN)
    return cloth


def _torn_tongue(p):
    """The torn piece hanging out of the hole, still sewn along the hole's top edge."""
    lift = Vector((-0.6, 0, 0.8)) * 0.002
    top = [_torn_point(-1, j, 4).lerp(_torn_point(-1, j, 3), 0.8) + lift for j in (2, 3, 4)]
    low = [Vector((-0.72, -0.34, 0.32)), Vector((-0.93, -0.02, 0.17)), Vector((-0.76, 0.2, 0.34))]
    mid = [a.lerp(b, 0.5) + Vector((-0.09, 0, 0.02)) for a, b in zip(top, low)]
    cloth = Cloth()
    cloth.grid([low, mid, top], GREEN)
    cloth.commit(p, 0.006, inside=(0, 0, 0.0))


@piece("TentTorn01")
def torn_tent():
    """A ridge tent in a bad way: the back end sunk with one pole down, a hole ripped in a side and one door flap left."""
    p = Prop("CP_TentTorn_01")
    _torn_cloth().commit(p, inside=(0, 0, 0.2))
    _torn_tongue(p)
    floor(p, [(-A + 0.008, -L + 0.004), (A - 0.008, -L + 0.004), (A + 0.1, L - 0.004), (-A - 0.1, L - 0.004)])
    _ridge_door(p, 1, -L, CREAM)
    _a_poles(p, -L, -1)
    tube(p, ALU, [(0.0, L - 0.02, TORN_H[-1] + 0.012), (0.55, L + 0.22, 0.17), (1.35, L + 0.3, 0.012)], 0.012)
    tube(p, ALU, [(-A - 0.14, L + 0.008, 0.012), (-0.45, L + 0.006, 0.16), (-0.1, L, 0.33)], 0.012)
    guy(p, (0, -L - 0.02, H + 0.015), (0, -L - 0.65))
    for s in (-1, 1):
        guy(p, (s * A, -L + 0.02, 0.012), (s * (A + 0.14), -L - 0.1))
    guy(p, (-A - 0.095, L - 0.02, 0.012), (-A - 0.3, L + 0.15))
    return p


# ---- tarps -------------------------------------------------------------------------------------------------------------------------

@piece("Tarp01")
def lean_to():
    """A lean-to: a tarp from two poles at the front down to pegs at the back."""
    p = Prop("CP_Tarp_01")
    rows = panel(((-1.2, -0.9, 1.7), (1.2, -0.9, 1.7), (1.2, 1.1, 0.012), (-1.2, 1.1, 0.012)), 4, 5, 0.09, (0, -0.4, -0.92))
    cloth = Cloth()
    cloth.grid(rows, lambda i, j: CREAM if i == 0 else TARP_BLUE)
    cloth.commit(p, 0.007, up=True)
    for s in (-1, 1):
        tube(p, WOOD, [(s * 1.2, -0.9, 0), (s * 1.2, -0.9, 1.76)], 0.025, n=6)
        guy(p, (s * 1.2, -0.9, 1.72), (s * 1.6, -1.6))
        guy(p, (s * 1.19, 1.09, 0.012), (s * 1.38, 1.26))
    guy(p, (0, 1.095, 0.012), (0, 1.3))
    return p


def _wing(cloth, a, b, c, colour, n=4):
    """A sagging triangle of cloth from the ridge a-b down to the corner c."""
    def at(i, j):
        u, v = i / max(1, n), j / max(1, n)
        belly = 27 * u * v * max(0.0, 1 - u - v) * 0.07
        return a + (b - a) * u + (c - a) * v - Vector((0, 0, belly))
    for i in range(n):
        for j in range(n - i):
            cloth.face((at(i, j), at(i + 1, j), at(i, j + 1)), colour)
            if i + j < n - 1:
                cloth.face((at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)), colour)


@piece("Tarp02")
def diamond_tarp():
    """A square tarp pitched diamond-wise over a ridge rope between two poles, its side corners guyed low."""
    p = Prop("CP_Tarp_02")
    north, south = Vector((0, -1.25, 1.45)), Vector((0, 1.25, 1.45))
    cloth = Cloth()
    for s in (-1, 1):
        _wing(cloth, north, south, Vector((s * 1.2, 0, 0.32)), GREEN)
    cloth.commit(p, 0.007, up=True)
    tube(p, ROPE, [(0, -1.6, 1.437), (0, 1.6, 1.437)], 0.008, n=4)
    for s in (-1, 1):
        tube(p, WOOD, [(0, s * 1.6, 0), (0, s * 1.6, 1.5)], 0.028, n=6)
        guy(p, (0, s * 1.6, 1.46), (0, s * 2.3))
        guy(p, (s * 1.195, 0, 0.32), (s * 1.6, 0))
    return p


# ---- screen house and canopy ---------------------------------------------------------------------------------------------------------

SH, SE, SP = 1.47, 1.85, 2.1           # the screen house: half width at the posts, eave and peak
JAMB = 0.463


def _screen_walls(p):
    """A low cloth skirt round three and a half sides, mesh above it."""
    line = [(JAMB, -SH), (SH, -SH), (SH, 0), (SH, SH), (0, SH), (-SH, SH), (-SH, 0), (-SH, -SH), (-JAMB, -SH)]
    cloth = Cloth()
    cloth.grid([[Vector((x, y, z)) for x, y in line] for z in (0.0, 0.32)], GREEN)
    cloth.commit(p, inside=(0, 0, 0.16))
    high = (0.3 + SE) / 2
    size = SE - 0.3
    mesh_window(p, (0, SH - 0.004, high), (2 * SH, size), "y", GREEN)
    for s in (-1, 1):
        mesh_window(p, (s * (SH - 0.004), 0, high), (2 * SH, size), "x", GREEN)
        mesh_window(p, (s * (SH + JAMB) / 2, -SH + 0.004, high), (SH - JAMB, size), "y")


def _screen_roof(p):
    hr = 1.56
    ring = [(-hr, -hr), (0, -hr), (hr, -hr), (hr, 0), (hr, hr), (0, hr), (-hr, hr), (-hr, 0)]
    low = [Vector((x, y, SE)) for x, y in ring]
    mid = [Vector((x * 0.5, y * 0.5, (SE + SP) / 2 - (0.0 if x and y else 0.035))) for x, y in ring]
    top = [Vector((0, 0, SP))] * 9
    cloth = Cloth()
    cloth.grid([low + low[:1], mid + mid[:1], top], lambda i, j: TAN if i == 0 else CREAM)
    cloth.commit(p, inside=(0, 0, 1.0))
    tube(p, DARK, [(0, 0, SP - 0.02), (0, 0, SP + 0.06)], 0.02)


def _screen_door(p):
    """A framed mesh door with a kick panel, hinged on its left."""
    x, y = 0.422, -SH           # the stiles stop just short of the jamb posts; two knuckles hang the door on the left one
    with p.part("Door", pivot=(-x, y, 0), kind=HINGE, axis="z", limit=-100):
        for s in (-1, 1):
            tube(p, ALU, [(s * x, y, 0.012), (s * x, y, 1.824)], 0.018)
        for z in (0.2, 1.55):
            tube(p, DARK, [(-x, y, z), (-x, y, z + 0.08)], 0.0196, n=8)
        for z in (0.027, 0.5, 1.809):
            tube(p, ALU, [(-x, y, z), (x, y, z)], 0.016)
        cloth = Cloth()
        cloth.grid([[Vector((a, y - 0.004, z)) for a in (-x, x)] for z in (0.027, 0.5)], GREEN)
        cloth.commit(p, inside=(0, 0, 0.3))
        mesh_window(p, (0, y, 1.1545), (2 * x, 1.309), "y")
        p.box(DARK, (x - 0.06, y - 0.02, 1.0), (0.03, 0.02, 0.1))
        p.box(DARK, (x - 0.03, y - 0.008, 1.0), (0.06, 0.012, 0.025))


@piece("ScreenHouse01")
def screen_house():
    """A screen house: corner and door posts, mesh walls over a low skirt, a peaked roof and a framed door."""
    p = Prop("CP_ScreenHouse_01")
    _screen_walls(p)
    _screen_roof(p)
    floor(p, _rect(SH - 0.004, SH - 0.004), top=0.008)
    for sx, sy in CORNERS:
        tube(p, ALU, [(sx * SH, sy * SH, 0), (sx * SH, sy * SH, SE + 0.01)], 0.028, n=6)
        guy(p, (sx * SH, sy * SH, SE - 0.02), (sx * (SH + 0.45), sy * (SH + 0.45)))
    for s in (-1, 1):
        tube(p, ALU, [(s * JAMB, -SH, 0), (s * JAMB, -SH, SE)], 0.025, n=6)
    for s in (-1, 1):
        tube(p, ALU, [(-SH, s * SH, SE), (SH, s * SH, SE)], 0.025, n=6)
        tube(p, ALU, [(s * SH, -SH, SE - 0.004), (s * SH, SH, SE - 0.004)], 0.025, n=6)
    _screen_door(p)
    return p


def _truss(p, place):
    """One side of the canopy's scissor frame. `place(along, out, z)` gives a point; crossing tubes lie side by side on a pivot."""
    tube(p, ALU, [place(-1.47, 0, 2.0), place(1.47, 0, 2.0)], 0.012)
    for a, b in ((-1.47, 0.0), (0.0, 1.47)):
        tube(p, DARK, [place(a, 0.008, 1.83), place(b, 0.008, 1.995)], 0.011)
        tube(p, DARK, [place(a, -0.008, 1.995), place(b, -0.008, 1.83)], 0.011)
        middle = (a + b) / 2
        tube(p, ALU, [place(middle, -0.024, 1.9125), place(middle, 0.024, 1.9125)], 0.013, n=6)
    tube(p, ALU, [place(0, 0, 1.81), place(0, 0, 2.01)], 0.014)


def _canopy_roof(p):
    hr = 1.5
    ring = [(-hr, -hr), (0, -hr), (hr, -hr), (hr, 0), (hr, hr), (0, hr), (-hr, hr), (-hr, 0)]
    eave = [Vector((x, y, 2.02)) for x, y in ring]
    hem = [Vector((x, y, 1.85)) for x, y in ring]
    mid = [Vector((x * 0.5, y * 0.5, 2.3 - (0.0 if x and y else 0.06))) for x, y in ring]
    top = [Vector((0, 0, 2.58))] * 9
    cloth = Cloth()
    cloth.grid([hem + hem[:1], eave + eave[:1], mid + mid[:1], top], lambda i, j: CREAM if i == 0 else NAVY)
    cloth.commit(p, 0.006, inside=(0, 0, 1.6))
    tube(p, ALU, [(0, 0, 2.54), (0, 0, 2.62)], 0.022, n=6)


@piece("Canopy01")
def canopy():
    """A pop-up canopy: four legs on foot plates, scissor trusses between them, a peaked top with a valance."""
    p = Prop("CP_Canopy_01")
    for sx, sy in CORNERS:
        x, y = sx * 1.47, sy * 1.47
        p.box(ALU, (x, y, 1.015), (0.05, 0.05, 2.01))
        p.box(DARK, (x, y, 0.01), (0.14, 0.14, 0.02))
        p.box(DARK, (x, y, 1.05), (0.062, 0.062, 0.09))
        tube(p, ALU, [(x, y, 1.99), (0, 0, 2.556)], 0.012)
    _truss(p, lambda t, n, z: (t, -1.47 - n, z))
    _truss(p, lambda t, n, z: (t, 1.47 + n, z))
    _truss(p, lambda t, n, z: (-1.47 - n, t, z))
    _truss(p, lambda t, n, z: (1.47 + n, t, z))
    _canopy_roof(p)
    return p


# ---- hammocks ------------------------------------------------------------------------------------------------------------------------

def _hammock_bed(p, low, high, colours):
    """A gathered cloth sling: deep and wide in the middle, narrow and high at the ends."""
    def section(x):
        t = (x / 1.05) ** 2
        half = 0.04 + 0.38 * (1 - t) ** 0.8
        height = low + (high - low) * t
        return [Vector((x, half * v, height + 0.13 * (1 - t) * v * v)) for v in (-1, -0.62, -0.22, 0.22, 0.62, 1)]
    rows = [section(-1.05 + 0.21 * i) for i in range(11)]
    cloth = Cloth()
    cloth.grid(rows, lambda i, j: colours[1] if j in (1, 3) else colours[0])
    cloth.commit(p, up=True)
    for s in (-1, 1):
        tube(p, ROPE, [(s * 1.03, -0.045, high), (s * 1.03, 0.045, high)], 0.018)


@piece("Hammock01")
def post_hammock():
    """A striped hammock slung between two posts."""
    p = Prop("CP_Hammock_01")
    _hammock_bed(p, 0.45, 0.85, (ORANGE, CREAM))
    for s in (-1, 1):
        x = s * 1.54
        tube(p, WOOD, [(x, 0, 0), (x, 0, 1.36)], 0.065, n=7)
        tube(p, "wood_light", [(x, 0, 1.352), (x, 0, 1.366)], 0.054, n=7)
        tube(p, "wood_dark", [(x, 0, 0), (x, 0, 0.05)], 0.1, n=7)
        eye = (x - s * 0.09, 0, 1.2)
        hoop(p, DARK, eye, 0.032, 0.008, (0, 1, 0))
        tube(p, ROPE, [(s * 1.035, 0, 0.85), (x - s * 0.12, 0, 1.2)], 0.012)
    return p


TREE_X = 1.66          # m: the middle of each of CP_Hammock_02's trunks, either side
TRUNK = ((0.0, 0.11), (0.12, 0.076), (1.0, 0.062), (2.0, 0.05))       # (height, radius), the root flare to the cut top


def _trunk_radius(z):
    for (z0, r0), (z1, r1) in zip(TRUNK, TRUNK[1:]):
        if z <= z1:
            return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    return TRUNK[-1][1]


def _tree_strap(p, x, z):
    """A webbing strap right round the trunk at x."""
    n, radius = 16, _trunk_radius(z)
    section = ((radius - 0.01, z - 0.025), (radius + 0.008, z - 0.025), (radius + 0.008, z + 0.025), (radius - 0.01, z + 0.025))
    angles = [2 * pi * (k + 0.5) / max(1, n) for k in range(n)]
    rings = [[Vector((x + r * cos(a), r * sin(a), h)) for r, h in section] for a in angles]
    lib.skin(p, "black", rings, cap=False, wrap=True)


def _tree(p, s, stub):
    """A slim trunk, cut off pale at the top, with the stub of a branch pointing away from the hammock at height `stub`."""
    x = s * TREE_X
    lib.sweep(p, "bark", [(x, 0, z) for z, _ in TRUNK], [r for _, r in TRUNK], n=9)
    lib.sweep(p, "wood_light", [(x, 0, 1.992), (x, 0, 2.008)], 0.042, n=9)
    tube(p, "bark", [(x + s * 0.02, 0, stub), (x + s * 0.15, 0.03, stub + 0.09)], 0.022, n=6)


@piece("Hammock02")
def bare_hammock():
    """A camping hammock strapped between two slim trees, with a rain fly draped over its ridge line."""
    p = Prop("CP_Hammock_02")
    low, high, hung, peak = 0.45, 0.93, 1.17, 1.62
    _hammock_bed(p, low, high, (GREEN, TAN))
    ridge = [Vector((x, 0, peak - 0.012 * (x / 1.2) ** 2 + 0.012)) for x in (-1.2, -0.6, 0.0, 0.6, 1.2)]
    cloth = Cloth()
    for s in (-1, 1):
        hem = [Vector((x, s * w, z)) for x, w, z in ((-1.2, 0.012, peak - 0.002), (-0.6, 0.38, peak - 0.14),
                                                     (0.0, 0.72, peak - 0.27), (0.6, 0.38, peak - 0.14),
                                                     (1.2, 0.012, peak - 0.002))]
        mid = [a.lerp(b, 0.5) - Vector((0, 0, 0.015)) for a, b in zip(hem, ridge)]
        cloth.grid([hem, mid, ridge], TARP_BLUE)
    cloth.commit(p, 0.007, up=True)
    tie = TREE_X - _trunk_radius(peak)
    line = [(-tie, 0, peak - 0.012)] + [v + Vector((0, 0, -0.012)) for v in ridge] + [(tie, 0, peak - 0.012)]
    tube(p, ROPE, line, 0.009, n=4)
    for s, stub in ((-1, 1.8), (1, 1.42)):
        _tree(p, s, stub)
        _tree_strap(p, s * TREE_X, hung)
        _tree_strap(p, s * TREE_X, peak - 0.012)
        eye = Vector((s * (TREE_X - _trunk_radius(hung) - 0.004), 0, hung))
        tube(p, ROPE, [(s * 1.035, 0, high), eye], 0.012)
        for side in (-1, 1):
            tube(p, camp.CORD, [(0.0, side * 0.715, peak - 0.268), eye], 0.005, n=3)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Camping")
