"""Ordinary street vehicles from a few numbers each, near and far (traffic_fifties.py, traffic_today.py, traffic_neon.py;
docs/assets/briefs/street-traffic.md).

A vehicle is a body (rows from front, -Y, to back), a cabin on it, wheels, lamps and trim. Windows are solid panes in one swatch that nothing else
on the vehicle has, so that a game can draw a room behind them. The far version is one mesh.
"""

import sys
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy  # noqa: F401  before bmesh: the venv build only has it once bpy is in
import bmesh
from mathutils import Vector

import era_shapes as era
import fresh_lib as lib
from era_shapes import AMBER, BLACK, BOTTOM, CHROME, DARK, DECK, END, GLASS, LAMP, LOWER, MIDDLE, PILLAR, REAR, SCREEN, SIDES, TYRE, WHITE, WINDOW
from fresh_lib import Prop, block, rod, sweep

STEEL = "metal_dark"
SEAM = 0.012
LINE = 0.035                          # m, how high a line of light along a side is
ALLOY = ((1.0, 0.80, TYRE), (1.0, 1.0, TYRE), (0.06, 1.0, TYRE), (0.0, 0.92, TYRE), (0.02, 0.70, CHROME), (0.12, 0.60, STEEL), (0.06, 0.22, CHROME))
PLAIN = ((1.0, 0.80, TYRE), (1.0, 1.0, TYRE), (0.06, 1.0, TYRE), (0.0, 0.90, TYRE), (0.03, 0.62, WHITE), (0.18, 0.52, WHITE), (0.08, 0.22, CHROME))


@dataclass
class Plan:
    """What a vehicle is. rows = (y, share of the full width, height of the deck there, how much higher the underside is). cab = (y, height of
    the roof, what follows). A row's fifth value is the floor of an open well (a load bed, an open car's cabin)."""
    width: float
    low: float
    waist: float
    rows: list
    cab: list
    belt: float
    axles: tuple
    radius: float
    colour: str
    roof: str = ""
    glass: str = GLASS
    under: str = DARK
    line: str = ""                    # a line of light along the waist
    lower: str = ""                   # another color below the waist
    lean: float = 0.20                # how far the sides of the cabin lean in, per meter up
    cab_in: float = 0.11              # from the body's side to the foot of the windows
    tyre: float = 0.20
    wheel: tuple = ALLOY
    far_hub: tuple = (TYRE, CHROME)
    rear_roof: float = 0.0            # what the rear wheels are under, where the body ends before them
    doors: tuple = ()
    handles: tuple = ()
    front: tuple = ()                 # (x, z, width, height) of a lamp
    rear: tuple = ()
    grille: tuple = ()                # (z, width, height, color)
    bumper: tuple = ()                # (z front, z rear or 0 for none, height, color)
    tail: float = 0.0                 # where the rear lamps are, if not at the end of the body
    mirror: tuple = ()                # (y, z)
    round_lamps: bool = False
    plates: tuple = field(default=())  # (z front, z rear)


def pair(pieces, name, aid):
    """Register a model and its far version from one builder."""
    def deco(fn):
        pieces[name] = lambda: fn(Prop(f"{aid}_01"), False)
        pieces[f"{name}Far"] = lambda: fn(Prop(f"{aid}Far_01"), True)
        return fn
    return deco


# ===== Body =========================================================================================================
def sections(plan):
    """The stations of era_shapes.body from a plan's rows."""
    out = []
    for y, share, deck, lift, *well in plan.rows:
        half = plan.width / 2 * share
        mid = min(plan.waist, deck - 0.10)
        edge = (half - 0.004, mid + LINE) if plan.line else (half - 0.03, deck - 0.07)
        inner = (well[0], well[0]) if well else (deck, deck + 0.02)
        out.append((y, plan.low + lift, half - 0.06, half, mid, *edge, half - 0.12, *inner))
    return out


def arch(plan):
    return 2 * plan.radius + 0.025


def _under_body(plan):
    """The axles that stand in openings of the body, not behind its end."""
    return [y for y in plan.axles if y + plan.radius < plan.rows[-1][0]]


def _body_paint(plan):
    """paint(y, k): the color of face k of a ring at y."""
    wells = [(a[0], b[0]) for a, b in zip(plan.rows, plan.rows[1:]) if len(a) > 4 and len(b) > 4]
    fixed = [(MIDDLE, plan.line), (LOWER, plan.lower), ((BOTTOM,), plan.under)]
    lookup = {k: colour for faces, colour in fixed if colour for k in faces}

    def paint(y, k):
        if k in DECK and any(a < y < b for a, b in wells):
            return DARK
        return lookup.get(k, plan.colour)
    return paint


def _body(p, far, plan):
    stations, paint = sections(plan), _body_paint(plan)
    if far:
        era.far_body(p, stations, paint, (plan.colour, plan.colour))
        return

    def seamed(y, k):
        door = any(abs(y - at) < SEAM / 2 for at in plan.doors)
        return BLACK if door and k not in (BOTTOM, *DECK) else paint(y, k)
    cuts = [y + d for y in plan.doors for d in (-SEAM / 2, SEAM / 2)]
    era.body(p, era.with_cuts(era.with_arches(stations, _under_body(plan), plan.radius, arch(plan)), cuts), seamed, (plan.colour, plan.colour))


def half_at(plan, y):
    """Half the width of the body at `y`."""
    return era.between(sections(plan), y)[3]


# ===== Cabin ========================================================================================================
def _cabin_rows(plan):
    rows = []
    foot = plan.width / 2 - plan.cab_in
    for y, roof, kind in plan.cab:
        up = roof - plan.belt
        if up < 0.20:
            rows.append((y, roof - 0.015, foot - 0.01, roof, foot - 0.05, foot, kind))
            continue
        drop = min(0.09, up * 0.2)
        side = foot - plan.lean * (up - drop)
        rows.append((y, roof - drop, side, roof, side - 0.11, foot, kind))
    return rows


def _cabin(p, far, plan):
    if not plan.cab:
        return
    roof, rows = plan.roof or plan.colour, _cabin_rows(plan)
    era.cabin(p, rows, plan.belt, (roof, roof, plan.glass))
    if far:
        return
    ends = [(rows[0], rows[1])] if rows[0][-1] == SCREEN else []
    ends += [(rows[-1], rows[-2])] if rows[-2][-1] == SCREEN else []
    for low, high in ends:
        era.screen_frame(p, roof, (low[0], low[4], low[3] - 0.005), (high[0], high[4], high[3] - 0.012), 0.020)


# ===== Markings =====================================================================================================
def _clip(bm, faces, at, way):
    """Cut faces along the plane through `at`; those on the side `way` points to."""
    geom = list({x for f in faces for x in (f, *f.edges, *f.verts)})
    cut = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=at, plane_no=way, dist=1e-5)["geom"]
    return [f for f in cut if isinstance(f, bmesh.types.BMFace) and (f.calc_center_median() - at).dot(way) > 1e-6]


def picture(p, ground, colour, outline, sides=SIDES, outer=False):
    """Paint an outline on the side walls: what of the color `ground` lies in it becomes `colour`, in the surface itself. outline = the corners
    (y, z) of a convex shape, in order. outer = leave out walls that face inward, such as the inside of a rail."""
    for s in sides:
        _paint(p, ground, colour, [Vector((0, y, z)) for y, z in outline], Vector((s, 0, 0)), outer)


def picture_back(p, ground, colour, outline):
    """The same on the rear wall; outline = corners (x, z)."""
    _paint(p, ground, colour, [Vector((x, 0, z)) for x, z in outline], Vector((0, 1, 0)))


def picture_front(p, ground, colour, outline, least=0.5):
    """The same on walls that face forward; outline = corners (x, z). least = how squarely they must face it: low for a sloping nose."""
    _paint(p, ground, colour, [Vector((x, 0, z)) for x, z in outline], Vector((0, -1, 0)), least=least)


def picture_top(p, ground, colour, outline):
    """The same on faces that look up; outline = corners (x, y)."""
    _paint(p, ground, colour, [Vector((x, y, 0)) for x, y in outline], Vector((0, 0, 1)))


def _paint(p, ground, colour, corners, facing, outer=False, least=0.5):
    middle = sum(corners, Vector()) / len(corners)
    base, mark = p._bm(ground), p._bm(colour)
    base.normal_update()
    faces = [f for f in base.faces if f.normal.dot(facing) > least and not (outer and f.calc_center_median().dot(facing) < 0)]
    for at, to in zip(corners, [*corners[1:], corners[0]]):
        way = (to - at).cross(facing)
        faces = _clip(base, faces, at, way if (middle - at).dot(way) > 0 else -way)
    for f in faces:
        mark.faces.new([mark.verts.new(v.co) for v in f.verts]).normal_update()
    bmesh.ops.delete(base, geom=faces, context="FACES")


def strip(y0, y1, z0, z1):
    return [(y0, z0), (y1, z0), (y1, z1), (y0, z1)]


# ===== Trim =========================================================================================================
def _lamps(p, far, plan, at, colour, spots, way):
    for x, z, w, h in spots:
        for s in SIDES:
            if plan.round_lamps and not far:
                era.round_lamp(p, colour, (s * x, at + way * 0.03, z), w / 2, -way * 0.09)
            else:
                p.box(colour, (s * x, at, z), (w, 0.07, h))


def _bumpers(p, far, plan, front, back):
    low, high, tall, colour = plan.bumper
    chrome = colour == CHROME
    for y, z, way in ((front, low, -1), (back, high, 1)):
        if not z:
            continue
        half = half_at(plan, y)
        if chrome and not far:
            room = min(abs(y - axle) for axle in plan.axles) - plan.radius - tall / 2 - 0.03
            wrap = max(0.0, min(0.32, room))    # its ends stop before the tire
            side = half_at(plan, y - way * (wrap + 0.03))
            path = era.both([(side - 0.01, y - way * wrap, z), (half + 0.03, y + way * 0.02, z), (half * 0.7, y + way * 0.09, z), (0.0, y + way * 0.11, z)])
            sweep(p, CHROME, path, tall / 2, n=4)
            for s in SIDES:
                rod(p, STEEL, (s * 0.45, y - way * 0.12, z), (s * 0.45, y + way * 0.08, z), 0.03, n=4)
        elif chrome:
            p.box(colour, (0, y + way * 0.01, z), (2 * half + 0.08, 0.15, tall))
        else:
            p.box(colour, (0, y - way * 0.01, z), (2 * half - 0.01, 0.10, tall))


def _grille(p, far, plan, front):
    z, w, h, colour = plan.grille
    p.box(colour, (0, front - 0.002, z), (w, 0.05, h))
    if not far and colour == CHROME:
        for k in range(3):
            p.box(BLACK, (0, front - 0.004, z + h * (k - 1) * 0.30), (w * 0.94, 0.06, h * 0.13))


def _plates(p, plan, front, back):
    reach = 0.15 if plan.bumper and plan.bumper[3] == CHROME else 0.045
    p.box(WHITE, (0, front - reach, plan.plates[0]), (0.30, 0.05, 0.13))
    p.box(WHITE, (0, back + 0.012, plan.plates[1]), (0.30, 0.05, 0.13))


def _mirrors(p, plan):
    y, z = plan.mirror
    for s in SIDES:
        x = plan.width / 2 - plan.cab_in
        rod(p, BLACK, (s * (x - 0.05), y, z), (s * (x + 0.13), y, z + 0.06), 0.018, n=4)
        p.box(plan.roof or plan.colour, (s * (x + 0.17), y, z + 0.08), (0.15, 0.07, 0.12))


def _trim(p, far, plan):
    front, back = plan.rows[0][0], plan.tail or plan.rows[-1][0]
    if plan.grille:
        _grille(p, far, plan, front)
    _lamps(p, far, plan, front, LAMP, plan.front, -1)
    _lamps(p, far, plan, back, REAR, plan.rear, 1)
    if plan.bumper:
        _bumpers(p, far, plan, front, plan.rows[-1][0])
    if far:
        return
    if plan.plates:
        _plates(p, plan, front, back)
    for y, z in plan.handles:
        for s in SIDES:
            p.box(CHROME, (s * (half_at(plan, y) - 0.012), y, z), (0.05, 0.15, 0.025))
    if plan.mirror:
        _mirrors(p, plan)


def _wheels(p, far, plan):
    if far:
        era.far_wheels(p, plan.axles, plan.radius, plan.width / 2 + 0.015, plan.tyre, plan.far_hub)
        if plan.rear_roof:            # the axle under a truck's frame
            y = plan.axles[1]
            p.box(STEEL, (0, y, (plan.radius + plan.rear_roof) / 2), (plan.width - 0.30, 0.24, plan.rear_roof - plan.radius + 0.12))
        return
    profile = [(deep * plan.tyre, share * plan.radius, colour) for deep, share, colour in plan.wheel]
    roofs = (arch(plan), plan.rear_roof or arch(plan))
    era.wheels(p, plan.axles, plan.radius, plan.width / 2 - 0.025, plan.tyre, roofs, profile)


def vehicle(p, far, plan):
    """Body, cabin, trim and wheels of a plan."""
    _body(p, far, plan)
    _cabin(p, far, plan)
    _trim(p, far, plan)
    _wheels(p, far, plan)
    return p


def panes(first, last, count, roof, post=0.12):
    """Rows of a cabin for `count` side windows between two places, a post between each two."""
    step = (last - first + post) / count
    out = []
    for k in range(count):
        at = first + step * k
        out += [(at, roof, WINDOW), (at + step - post, roof, PILLAR)]
    return out


def frame_rails(p, y0, y1, z, colour=STEEL, half=0.42):
    """The frame of a truck behind its cab."""
    block(p, colour, (-half, y0, z - 0.22), (half, y1, z))


__all__ = ["AMBER", "BLACK", "CHROME", "DARK", "END", "GLASS", "LAMP", "PILLAR", "PLAIN", "REAR", "SCREEN", "SIDES", "STEEL", "TYRE", "WHITE", "WINDOW", "Plan",
           "block", "frame_rails", "half_at", "lib", "pair", "panes", "picture", "picture_back", "picture_front", "rod", "strip", "sweep", "vehicle"]
