"""Parts the buildings share: hollow walls with openings, framed clear windows, plank and panel doors, gable roofs, porches.

Colours are logical slots (@wall, @trim...) that buildings.py maps to palette colours, one mapping per skin.
"""

from collections import namedtuple

import bmesh
import doors
import props_lib
import wrecks
from shapes import CLEAR_GLASS, CONCRETE, METAL_GALV, WOOD_GREY, hull, prism_x, prism_y

SLOT_TRIM = "@trim"
SLOT_ROOF = "@roof"
SLOT_DOOR = "@door"
SLOT_WALL = "@wall"
SLOT_BASE = "@base"
SLOT_FLOOR = "@floor"

THICK = props_lib.T
rod = props_lib.rod

Plan = namedtuple("Plan", "w d z0")          # a rectangular footprint and the height its walls start at


def win(off, w=1.0, sill=0.9, h=1.2):
    """A window opening: offset along its wall, width, sill height, height."""
    return (off, w, sill, h)


def face(plan, side):
    """at(u, out, z) and size(du, depth, dz) for one wall: u runs along it as its openings are measured, out points away from the house."""
    hw, hd = plan.w / 2, plan.d / 2
    frames = {"front": ((-hw, -hd), (1, 0), (0, -1)), "back": ((hw, hd), (-1, 0), (0, 1)),
              "left": ((-hw, hd), (0, -1), (-1, 0)), "right": ((hw, -hd), (0, 1), (1, 0))}
    (x0, y0), (ux, uy), (ox, oy) = frames[side]

    def at(u, out, z):
        return (x0 + ux * u + ox * out, y0 + uy * u + oy * out, plan.z0 + z)

    def size(du, depth, dz):
        return (du, depth, dz) if ux else (depth, du, dz)

    return at, size, (ox, oy, 0)


def walls(p, plan, height, sides, thick=THICK, colour=SLOT_WALL):
    """Four hollow walls with bare holes. `sides` maps front, back, left and right to openings; corners are shared without overlapping faces."""
    hw, hd, h = plan.w / 2, plan.d / 2, thick / 2
    runs = (("front", (-hw - h, -hd), (hw + h, -hd), h), ("back", (hw + h, hd), (-hw - h, hd), h),
            ("left", (-hw, hd - h), (-hw, -hd + h), -h), ("right", (hw, -hd + h), (hw, hd - h), -h))
    for side, a, b, shift in runs:
        cut = list(sides.get(side, ())) + wrecks.ACTIVE.get("holes", {}).get((side, plan.z0), [])
        openings = [(off + shift, w, sill, oh) for off, w, sill, oh in cut]
        props_lib.wall_run(p, colour, a, b, plan.z0, height, openings, thick=thick, fill=False, frame=False)


def paint_band(p, colour, paint, z0, z1, where):
    """Colour a band of a surface instead of laying a strip on it: the faces of `colour` picked by where(centre, normal) are split at
    heights z0 and z1, and what lies between them moves to `paint`. Call it after everything else in `paint` is built: a later box
    there recalculates the normals of the whole colour and may turn these flat faces round."""
    bm = p.parts[props_lib.THEME.get(colour, colour)]

    def picked():
        bm.normal_update()
        return [f for f in bm.faces if where(f.calc_center_median(), f.normal)]

    for z in (z0, z1):
        faces = picked()
        geom = list({x for f in faces for x in (f, *f.edges, *f.verts)})
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0.0, 0.0, z), plane_no=(0.0, 0.0, 1.0))
    band = [f for f in picked() if z0 < f.calc_center_median().z < z1]
    for f in band:
        p.poly(paint, [v.co.copy() for v in f.verts], facing=f.normal.copy())
    bmesh.ops.delete(bm, geom=band, context="FACES")


def facing_y(y):
    """A `where` for paint_band: the faces of the plane Y = y that look away from the middle."""
    way = 1.0 if y > 0 else -1.0
    return lambda centre, normal: abs(centre.y - y) < 1e-4 and normal.y * way > 0.99


def window(p, plan, side, opening, thick=THICK, trim=SLOT_TRIM):
    """A framed window: one outward pane of clear glass, a cross of glazing bars, jambs, a lintel and a proud sill."""
    off, w, sill, h = opening
    at, size, _ = face(plan, side)
    t = thick / 2
    mid = off + w / 2
    state = wrecks.ACTIVE.get("windows", {}).get((side, off, plan.z0))
    for u in (off, off + w):
        p.box(trim, at(u, t - 0.01, sill + h / 2), size(0.09, 0.09, h))
    p.box(trim, at(mid, t - 0.002, sill + h + 0.03), size(w + 0.22, 0.11, 0.12))
    p.box(trim, at(mid, t + 0.01, sill - 0.03), size(w + 0.26, 0.13, 0.08))
    if state == "broken":
        wrecks.shards(p, at, off, sill, w, h, t)
        return
    if state == "boarded":
        wrecks.boards(p, at, off, sill, w, h, t)
        return
    p.box(CLEAR_GLASS, at(mid, t - 0.069, sill + h / 2), size(w, 0.008, h))
    for u0, u1, z0, z1 in ((mid - 0.03, mid + 0.03, sill, sill + h), (off, mid - 0.03, sill + h * 0.53, sill + h * 0.53 + 0.06),
                           (mid + 0.03, off + w, sill + h * 0.53, sill + h * 0.53 + 0.06)):
        p.box(trim, at((u0 + u1) / 2, t - 0.061, (z0 + z1) / 2), size(u1 - u0, 0.01, z1 - z0))


def door(p, plan, side, opening, thick=THICK, colour=SLOT_DOOR, trim=SLOT_TRIM, floor=0.15, design=None, leaf=None):
    """A doorway in its frame: the front one opens (doors.swing_door), the others are closed leaves with two raised panels and a knob."""
    off, w, _, h = opening
    at, size, _ = face(plan, side)
    t = thick / 2
    mid = off + w / 2
    for u in (off, off + w):
        p.box(trim, at(u, t - 0.012, h / 2 + 0.002), size(0.12, 0.1, h - 0.004))
    p.box(trim, at(mid, t - 0.004, h + 0.04), size(w + 0.26, 0.12, 0.12))
    state = wrecks.ACTIVE.get("doors", {}).get((side, off))
    if state == "gone":
        if side == "front":
            doors.threshold(p, at, size, off, w, floor, thick, trim)
        return
    if side == "front":
        if leaf:
            side_light(p, at, size, (off + leaf, w - leaf, h), floor, trim, thick)
            opening = (off, leaf, opening[2], h)
        doors.swing_door(p, at, size, opening, floor, thick, colour, trim, detail=SLOT_FLOOR, design=design, broken=state == "hanging")
        return
    p.box(colour, at(mid, t - 0.08, h / 2), size(w - 0.02, 0.06, h - 0.02))
    for z, high in ((h * 0.27, h * 0.36), (h * 0.72, h * 0.38)):
        p.box(colour, at(mid, t - 0.047, z), size(w * 0.64, 0.02, high))
    p.box(METAL_GALV, at(off + w * 0.86, t - 0.025, h * 0.48), size(0.07, 0.06, 0.07))


def side_light(p, at, size, span, floor, trim, thick):
    """The fixed glazing that fills the rest of a wide doorway beside its leaf: a mullion, a low panel and a closed pane."""
    off, w, h = span
    p.box(trim, at(off + 0.03, 0.0, h / 2 + 0.002), size(0.06, thick - 0.01, h - 0.004))
    p.box(trim, at(off + 0.06 + (w - 0.06) / 2, 0.0, (floor + 0.5) / 2 + 0.001), size(w - 0.06, thick - 0.06, floor + 0.5))
    p.box(CLEAR_GLASS, at(off + 0.06 + (w - 0.06) / 2, 0.0, (floor + 0.5 + h) / 2), size(w - 0.055, 0.008, h - floor - 0.495))


def dress(p, plan, sides, thick=THICK, trim=SLOT_TRIM, door_colour=SLOT_DOOR, floor=0.15, front=None):
    """Fill every opening of a floor: a door where the sill is 0 (floor is the inside floor's height there), else a window."""
    for side, openings in sides.items():
        for opening in openings:
            if opening[2] != 0:
                window(p, plan, side, opening, thick=thick, trim=trim)
                continue
            design, colour, *leaf = front if front and side == "front" else (None, door_colour)
            door(p, plan, side, opening, thick=thick, colour=colour, trim=trim, floor=floor, design=design, leaf=next(iter(leaf), None))


def floors(p, plan, heights, colour=SLOT_FLOOR, holes=None):
    """Slabs inside the walls, one with its top at each height, so a room seen through a window has a floor and a ceiling.
    `holes` maps a height to the (x0, x1, y0, y1) of a stair opening in that floor."""
    hw, hd = (plan.w - THICK / 2) / 2, (plan.d - THICK / 2) / 2
    for z in heights:
        hole = (holes or {}).get(z)
        pieces = [(-hw, hw, -hd, hd)]
        if hole:
            x0, x1, y0, y1 = hole
            pieces = [(-hw, x0, -hd, hd), (x1, hw, -hd, hd), (x0, x1, -hd, y0), (x0, x1, y1, hd)]
        for a, b, c, d in pieces:
            p.box(colour, ((a + b) / 2, (c + d) / 2, plan.z0 + z - 0.0605), (b - a, d - c, 0.117))              # its top 2 mm shy of the wall tops


def corner_boards(p, plan, height, width=0.24, colour=SLOT_TRIM):
    for x in (-1, 1):
        for y in (-1, 1):
            if (x, y) in wrecks.ACTIVE.get("no_corner", ()):
                continue
            p.box(colour, (x * (plan.w / 2 + 0.07), y * (plan.d / 2 + 0.07), plan.z0 + height / 2 - 0.003), (width, width, height - 0.006))


Roof = namedtuple("Roof", "z_eave rise over along")


def gable(p, plan, roof, thick=0.18):
    """Two roof slabs, a ridge cap, the gable walls under them and white barge boards. Outer size: the footprint plus the overhang."""
    along_x = roof.along == "x"
    span, run = (plan.d, plan.w) if along_x else (plan.w, plan.d)
    half, end = span / 2 + roof.over, run / 2 + roof.over
    ze, top = plan.z0 + roof.z_eave, plan.z0 + roof.z_eave + roof.rise
    prism = prism_x if along_x else prism_y
    holes = wrecks.ACTIVE.get("roof", {})
    for s in (-1, 1):
        if s in holes:
            wrecks.holed_slope(p, SLOT_ROOF, prism, (s * half, ze), (0, top), (-end, end), holes[s], thick)
        else:
            prism(p, SLOT_ROOF, [(s * half, ze), (0, top), (0, top - thick), (s * half, ze - thick)], -end, end)
        wrecks.rust_on_slope(p, prism, (s * half, ze), (0, top), wrecks.ACTIVE.get("rust_roof", {}).get(s, ()))
        for x0 in (-end - 0.012, end - 0.098):
            prism(p, SLOT_TRIM, [(s * (half + 0.012), ze - 0.012), (0, top - 0.012), (0, top - thick - 0.07), (s * (half + 0.012), ze - thick - 0.07)],
                  x0, x0 + 0.11)
    wall_top = top - thick + 0.03
    for s in (-1, 1):
        centre = s * run / 2
        prism(p, SLOT_WALL, [(-span / 2, ze - 0.05), (span / 2, ze - 0.05), (0, wall_top - 0.02)], centre - THICK / 2 + 0.004, centre + THICK / 2 - 0.004)
    prism(p, SLOT_ROOF, [(-0.2, top - 0.1), (0.2, top - 0.1), (0, top - 0.004)], -end + 0.12, end - 0.12)


def porch(p, x0, x1, y_wall, depth, posts, eave_z):
    """A boarded deck in front of a wall with square posts, a sloping roof and a rail between the outer posts."""
    if wrecks.ACTIVE.get("porch"):
        wrecks.sagging_porch(p, x0, x1, y_wall, depth, posts, eave_z, SLOT_TRIM, SLOT_ROOF, *wrecks.ACTIVE["porch"])
        return
    y_out = y_wall - depth
    p.box(WOOD_GREY, ((x0 + x1) / 2, (y_wall + y_out) / 2, 0.125), (x1 - x0, depth, 0.25))
    for x in posts:
        p.box(SLOT_TRIM, (x, y_out + 0.18, (0.2 + eave_z) / 2), (0.18, 0.18, eave_z - 0.2))
        p.box(SLOT_TRIM, (x, y_out + 0.18, 0.4), (0.28, 0.28, 0.32))
    prism_x(p, SLOT_ROOF, [(y_out - 0.2, eave_z - 0.08), (y_out - 0.2, eave_z + 0.08), (y_wall - 0.02, eave_z + 0.42), (y_wall - 0.02, eave_z + 0.26)],
            x0 - 0.2, x1 + 0.2)
    p.box(SLOT_TRIM, ((x0 + x1) / 2, y_out + 0.18, eave_z - 0.04), (x1 - x0 - 0.1, 0.12, 0.16))


def rail(p, a, b, z=1.05, gap=0.8, base=0.203):
    """A porch or landing rail from a to b (x, y): a top rail on balusters (gone when the porch has sagged)."""
    if wrecks.ACTIVE.get("porch"):
        return
    length = abs(b[0] - a[0]) + abs(b[1] - a[1])
    n = max(int(length / gap), 1)
    rod(p, SLOT_TRIM, (a[0], a[1], z), (b[0], b[1], z), 0.09, 0.07)
    for i in range(n + 1):
        x, y = a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n
        p.box(SLOT_TRIM, (x, y, (z + base) / 2), (0.05, 0.05, z - base))


def steps(p, x, y_top, width, count, rise, run=0.3, colour=WOOD_GREY):
    """Steps running out toward -Y from y_top."""
    for i in range(count):
        high = rise * (count - i)
        p.box(colour, (x, y_top - run * (i + 0.5), high / 2), (width, run, high))


def chimney(p, x, y, z0, z1, side=1.1, colour="brick"):
    """A brick stack with a corbelled cap and a flue."""
    if wrecks.ACTIVE.get("chimney_down"):                                  # broken off above the roof: a ragged stump
        z1 -= wrecks.ACTIVE["chimney_down"]
        p.box(colour, (x, y, (z0 + z1) / 2), (side, side, z1 - z0))
        for dx, dy, high in ((-0.25, -0.25, 0.45), (0.25, -0.25, 0.2), (-0.25, 0.25, 0.25)):
            p.box(colour, (x + dx * side, y + dy * side, z1 + high / 2 - 0.02), (side * 0.48, side * 0.48, high))
        return
    p.box(colour, (x, y, (z0 + z1 - 0.3) / 2), (side, side, z1 - 0.3 - z0))
    p.box(colour, (x, y, z1 - 0.22), (side + 0.18, side + 0.18, 0.2))
    p.box(CONCRETE, (x, y, z1 - 0.1), (side + 0.05, side + 0.05, 0.08))
    hull(p, "black", [(x + a, y + b, c) for a in (-side / 4, side / 4) for b in (-side / 4, side / 4) for c in (z1 - 0.08, z1)])
