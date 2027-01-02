"""Ordinary street vehicles from a few numbers each, near and far (traffic_fifties.py, traffic_today.py, traffic_neon.py;
docs/assets/briefs/street-traffic.md).

A vehicle is a body (rows from front, -Y, to back), a cabin on it, wheels, lamps and trim. Windows are solid panes in one swatch that nothing else
on the vehicle has, so that a game can draw a room behind them. The far version is one mesh.
"""

import sys
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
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


def _body(p, far, plan):
    stations, wells = sections(plan), [(a[0], b[0]) for a, b in zip(plan.rows, plan.rows[1:]) if len(a) > 4 and len(b) > 4]

    def paint(y, k):
        if k == BOTTOM:
            return plan.under
        if k in MIDDLE and plan.line:
            return plan.line
        if k in LOWER and plan.lower:
            return plan.lower
        if k in DECK and any(a < y < b for a, b in wells):
            return DARK
        return plan.colour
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
def leaning(rows, belt, y, z):
    """Where the side wall of a cabin is at (y, z): half its width there."""
    for a, b in zip(rows, rows[1:]):
        if a[0] <= y <= b[0]:
            t = (y - a[0]) / (b[0] - a[0])
            top, side, foot = (a[k] + (b[k] - a[k]) * t for k in (1, 2, 5))
            return foot + (side - foot) * (z - belt) / (top - belt)
    raise ValueError(f"no wall at {y}")


def cabin_wall(plan):
    """wall(y, z) of a plan's cabin, for `picture`."""
    rows = _cabin_rows(plan)
    return lambda y, z: leaning(rows, plan.belt, y, z)


def body_wall(plan):
    """wall(y, z) of a plan's body below the waist."""
    def wall(y, z):
        _, low, w_low, w_mid, mid, *_ = era.between(sections(plan), y)
        return w_low + (w_mid - w_low) * (z - low) / (mid - low)
    return wall


def picture(p, colour, wall, outline, sides=SIDES, proud=0.006):
    """A flat marking on both side walls: an outline (y, z) laid on the wall, which may lean."""
    for s in sides:
        rows = [[(s * (wall(y, z) + out), y, z) for y, z in outline] for out in (-0.03, proud)]
        lib.skin(p, colour, rows)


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
            side = half_at(plan, y - way * 0.35)
            path = era.both([(side - 0.01, y - way * 0.32, z), (half + 0.03, y + way * 0.02, z), (half * 0.7, y + way * 0.09, z), (0.0, y + way * 0.11, z)])
            sweep(p, CHROME, path, tall / 2, n=4)
            for s in SIDES:
                rod(p, STEEL, (s * 0.45, y - way * 0.12, z), (s * 0.45, y + way * 0.08, z), 0.03, n=4)
        elif chrome:
            p.box(colour, (0, y + way * 0.01, z), (2 * half + 0.08, 0.15, tall))
        else:
            p.box(colour, (0, y - way * 0.01, z), (2 * half - 0.01, 0.10, tall))


def _trim(p, far, plan):
    front, back = plan.rows[0][0], plan.tail or plan.rows[-1][0]
    if plan.grille:
        z, w, h, colour = plan.grille
        p.box(colour, (0, front - 0.002, z), (w, 0.05, h))
        if not far and colour == CHROME:
            for k in range(3):
                p.box(BLACK, (0, front - 0.004, z + h * (k - 1) * 0.30), (w * 0.94, 0.06, h * 0.13))
    _lamps(p, far, plan, front, LAMP, plan.front, -1)
    _lamps(p, far, plan, back, REAR, plan.rear, 1)
    if plan.bumper:
        _bumpers(p, far, plan, front, plan.rows[-1][0])
    if far:
        return
    if plan.plates:
        reach = 0.15 if plan.bumper and plan.bumper[3] == CHROME else 0.045
        p.box(WHITE, (0, front - reach, plan.plates[0]), (0.30, 0.05, 0.13))
        p.box(WHITE, (0, back + 0.012, plan.plates[1]), (0.30, 0.05, 0.13))
    for y, z in plan.handles:
        for s in SIDES:
            p.box(CHROME, (s * (half_at(plan, y) - 0.012), y, z), (0.05, 0.15, 0.025))
    if plan.mirror:
        y, z = plan.mirror
        for s in SIDES:
            x = plan.width / 2 - plan.cab_in
            rod(p, BLACK, (s * (x - 0.05), y, z), (s * (x + 0.13), y, z + 0.06), 0.018, n=4)
            p.box(plan.roof or plan.colour, (s * (x + 0.17), y, z + 0.08), (0.15, 0.07, 0.12))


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
           "block", "body_wall", "cabin_wall", "frame_rails", "half_at", "leaning", "lib", "pair", "panes", "picture", "rod", "strip", "sweep", "vehicle"]
