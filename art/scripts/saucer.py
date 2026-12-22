"""The Grey saucer shuttle (docs/assets/briefs/alien-ships.md): an 18 m saucer whose middle lowers to the ground as a round crew room 8 m across.

Run in Blender:  import runpy; runpy.run_path(r"<repo>/art/scripts/saucer.py", run_name="__main__")
Exports Assets/Art/Global/Ships/SH_GreySaucer_01.fbx.

Front -Y, doorway and ramp at +Y, origin on the ground under the middle. Exported landed: pod down, ramp down, legs out.
Parts (size in m; what it hangs on):
  body             18 across: the disc with its bay, leg grooves and pad wells, a step ring and a seam ring, five finned vents, 16 portholes,
                   the clear dome (5.4 across) over the bridge (two seats, a curved console), no belly openings
  ShipPod          8.64 across x 3.5, narrower at the floor: the round room with 12 ribs, four fold-down seats and two framed terminal niches; slides 2.75 down
  ShipRamp         2.4 x 2.3 x 0.12: the door, hinged at the floor's edge; lets down 100.5 degrees to a 3 cm lip (on ShipPod)
  LiftDisc         1.2 across x 0.08: from the room floor up to the dome floor (on ShipPod)
  ShipLeg_1..3     3.45 long, cylinder and piston with a flap that closes its groove; hinged 4.9 m out
  ShipLegPad_1..3  a flat 0.9 m foot pad on an ankle that keeps it level with the ground, or with the belly when stowed (on ShipLeg_n)
Lamps, each a node of its own: RimLight, PodRing, PortholeLight (beside the body); DoorLight, WallLight, CeilingLight, LiftLight (on ShipPod);
RampLight (on ShipRamp).
The stations (desk, terminals, trophy case, camera) are slots only; their places are left free. The seats are built; Seat_n and Helm (the pilot's
place, in the left-hand seat at the console) are the places to sit on them.
"""

import importlib
import sys
from math import atan, atan2, cos, degrees, radians, sin, sqrt
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))
for _n in ("common", "props_lib", "emitters", "ship_kit"):
    _m = sys.modules.get(_n)
    if _m is not None and Path(getattr(_m, "__file__", "") or "").resolve().parent != _HERE:
        sys.modules.pop(_n, None)

import bmesh
from mathutils import Matrix, Vector

import common
import props_lib
import ship_kit
for _m in (common, props_lib, ship_kit):
    importlib.reload(_m)
from ship_kit import At, box_bm, circle, dome, put, ring_solid, round_solid, yz_prism

Prop = props_lib.Prop

NAME = "SH_GreySaucer_01"
POD = "ShipPod"                              # the lowering room's node
SKIN, TRIM, FLOORING, WALL, CEILING = "metal_galv", "metal_dark", "siding_grey", "paint_white", "porcelain"
TEAL, LAMP, SEAT, GLASS = "glow_cyan", "glow_white", "alien_grey", "clear_glass"
GREEN, AMBER = "glow_green", "glow_amber"
SIDES = 64
FLOOR, ROOM_R, ROOM_H = 0.45, 4.0, 3.0
POD_Z0, POD_R, POD_H = 0.25, 4.28, 3.5
BELLY, BAY_R, BAY_ROOF = 3.0, 4.4, 6.55
TRAVEL = BELLY - POD_Z0                      # the pod slides this far; it is built up, in flight
DECK = 6.65                                  # the dome's floor
FACE, THICK, GAP = 4.17, 0.12, 0.004         # the flat door face of the pod, the door's thickness and its play
DOOR_W, DOOR_H, HINGE_Y = 2.4, 2.3, FACE - THICK
ROLL = (75, 60, 45, 30, 15, 0, -15, -30, -45, -60, -76)     # the door's rounded foot: degrees round the hinge from level
TROUGH = ((0, 0.152), (15, 0.152), (30, 0.147), (45, 0.14), (60, 0.122), (75, 0.122), (90, 0.122))    # (degrees under level, radius) round the hinge
LIP, TIP = 0.03, 0.03                        # the ramp's lip at the ground, and its thickness there
LIFT, LIFT_R = (1.45, -0.7), 0.6
LEG_ANGLES, HIP_R, LEG = (30, 150, 270), 4.9, 3.45
PAD_R, ANKLE, RIDE = 0.45, 0.19, 0.22        # foot pad radius; the ankle's height over the pad's sole; a stowed leg's axis above the belly
BOTTOM = ((4.4, 3.0), (6.6, 3.62), (8.98, 4.45))                  # (radius, height) of the belly
TOP = ((2.75, 6.92), (3.35, 6.90), (3.40, 6.82), (4.45, 6.66), (5.6, 6.22), (5.67, 6.1885), (7.2, 5.5), (9.0, 4.64))
DOME = (2.7, 6.92, 1.45)                     # radius, foot height, rise
HALF = 180 / SIDES                           # half a facet of the hull, degrees
VENTS = tuple((2 * k + 1) * HALF for k in range(13, 18))       # one arc aft, each in the middle of a facet
PORTS = tuple((2 * (4 * k + 1) + 1) * HALF for k in range(16))
VENT, PORT = (0.34, 0.22, 0.058), (0.18, 0.28, 0.035)          # half length down the slope, half width, depth
FINS, FRAME = (-0.2, 0.0, 0.2), 0.008                          # fin middles down the slope; the depth of a flush frame's step
NICHES, SEATS = (225, 315), (5, 36, 175, 200)
RIBS = (20, 52, 68, 112, 128, 160, 188, 212, 245, 270, 295, 335)


def along(table, r):
    """The height of a profile at radius r."""
    for (r0, z0), (r1, z1) in zip(table, table[1:]):
        if r <= r1:
            return z0 + (z1 - z0) * (r - r0) / (r1 - r0)
    return table[-1][1]


def polar(r, deg, z=0.0):
    return Vector((r * cos(radians(deg)), r * sin(radians(deg)), z))


def cylinder(r, z0, z1, x=0.0, y=0.0, n=SIDES):
    bm = round_solid([(z0, r), (z1, r)], n)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(x, y, 0.0))
    return bm


def turned(bm, deg):
    bmesh.ops.transform(bm, matrix=Matrix.Rotation(radians(deg), 4, "Z"), verts=bm.verts)
    return bm


def leg_line():
    """(hip, stowed ankle, deployed ankle) as (radius, height): the stowed leg lies along the belly in its groove."""
    hip = (HIP_R, along(BOTTOM, HIP_R) + RIDE)
    slope = 0.35
    for _ in range(12):
        end = HIP_R + LEG * cos(atan(slope))
        slope = (along(BOTTOM, end) + RIDE - hip[1]) / (end - HIP_R)
    end = (HIP_R + LEG * cos(atan(slope)), hip[1] + LEG * sin(atan(slope)))
    drop = hip[1] - ANKLE
    return hip, end, (HIP_R + sqrt(LEG ** 2 - drop ** 2), ANKLE)


def fold_degrees():
    hip, end, foot = leg_line()
    return degrees(atan2(end[1] - hip[1], end[0] - hip[0]) - atan2(foot[1] - hip[1], foot[0] - hip[0]))


def belly_tilt():
    return degrees(atan((BOTTOM[2][1] - BOTTOM[1][1]) / (BOTTOM[2][0] - BOTTOM[1][0])))


def rod_bm(a, b, radius, n=10):
    """A round bar from a to b."""
    bm = round_solid([(0.0, radius), ((b - a).length, radius)], n)
    turn = Vector((0, 0, 1)).rotation_difference(b - a).to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=Matrix.Translation(a) @ turn, verts=bm.verts)
    return bm


def leg_bays():
    """The grooves the stowed legs lie in and the round wells for their pads."""
    hip, end, _ = leg_line()
    slope = (end[1] - hip[1]) / (end[0] - hip[0])
    up = radians(belly_tilt())
    axis = Vector((-sin(up), 0, cos(up)))
    cutters = []
    for deg in LEG_ANGLES:
        pts = [(4.5, 2.0), (4.5, hip[1] + slope * (4.5 - hip[0]) + 0.22), (end[0], end[1] + 0.22), (end[0], 2.0)]
        groove = ship_kit.solid([[(r, y, z) for r, z in pts] for y in (-0.21, 0.21)])
        ankle = Vector((end[0], 0, end[1]))
        well = rod_bm(ankle - axis * 1.2, ankle + axis * 0.14, PAD_R + 0.04, n=20)
        cutters += [turned(groove, deg), turned(well, deg)]
    return cutters


def on_hull(d, deg):
    """The frame of the upper hull's facet at bearing deg, d out from the middle: x down the slope, y round, z out of the surface."""
    c = cos(radians(HALF))
    r = d / c
    for (r0, z0), (r1, z1) in zip(TOP, TOP[1:]):
        if r <= r1:
            break
    slope = (z1 - z0) / (r1 - r0) / c
    a = radians(deg)
    x = Vector((cos(a), sin(a), slope)).normalized()
    y = Vector((-sin(a), cos(a), 0))
    z = x.cross(y)
    m = Matrix((x, y, z)).transposed().to_4x4()
    m.translation = Vector((d * cos(a), d * sin(a), along(TOP, r)))
    return m


def placed(bm, m):
    bmesh.ops.transform(bm, matrix=m, verts=bm.verts)
    return bm


def panel(m, x0, x1, y0, y1, z0, z1):
    return placed(box_bm(x0, x1, y0, y1, z0, z1), m)


def oval(m, rx, ry, z0, z1, n=10):
    bm = round_solid([(z0, 1.0), (z1, 1.0)], n)
    bmesh.ops.scale(bm, verts=bm.verts, vec=(rx, ry, 1.0))
    return placed(bm, m)


def disc_face(m, rx, ry, z, n=10):
    """One flat oval, facing out of the hull."""
    bm = bmesh.new()
    bm.faces.new([bm.verts.new((rx * cos(radians(360 * k / n)), ry * sin(radians(360 * k / n)), z)) for k in range(n)])
    return placed(bm, m)


def oval_ring(m, rx, ry, inner, outer, z0, z1, n=10):
    bm = ring_solid([(inner, z0), (outer, z0), (outer, z1), (inner, z1)], n)
    bmesh.ops.scale(bm, verts=bm.verts, vec=(rx, ry, 1.0))
    return placed(bm, m)


VENT_AT = [on_hull(6.35, d) for d in VENTS]
PORT_AT = [on_hull(7.95, d) for d in PORTS]


def recessed(c, n):
    """The colour of a point in a vent or a porthole: the sunk frame and walls are trim, the tops of a vent's fins are hull."""
    for m in VENT_AT:
        q = m.inverted() @ c
        if abs(q.x) < VENT[0] + 0.05 and abs(q.y) < VENT[1] + 0.05 and -0.09 < q.z < -0.002:
            fin = abs(q.z + FRAME) < 0.002 and abs(q.y) < VENT[1] and any(abs(q.x - f) < 0.036 for f in FINS) and n.dot(m.col[2].to_3d()) > 0.9
            return SKIN if fin else TRIM
    for m in PORT_AT:
        q = m.inverted() @ c
        if (q.x / PORT[0]) ** 2 + (q.y / PORT[1]) ** 2 < 1.45 and -0.09 < q.z < -0.002:
            return TRIM
    return None


def hull_cuts():
    """The vents (a flush frame's step, then the slots between the fins) and the portholes (the step, then the well)."""
    hx, hy, deep = VENT
    rx, ry, down = PORT
    cutters = []
    for m in VENT_AT:
        cutters.append(panel(m, -hx - 0.045, hx + 0.045, -hy - 0.045, hy + 0.045, -FRAME, 0.3))
        edges = [-hx] + [e for f in FINS for e in (f - 0.035, f + 0.035)] + [hx]
        cutters += [panel(m, a, b, -hy, hy, -deep, 0.2) for a, b in zip(edges[::2], edges[1::2])]
    for m in PORT_AT:
        cutters += [oval(m, rx * 1.18, ry * 1.18, -FRAME, 0.3), oval(m, rx, ry, -down, 0.2)]
    return cutters


def in_leg_bay(c, n, r):
    if n.z > 0.35 or not 4.42 < r < 8.75 or not along(BOTTOM, r) + 0.04 < c.z < along(BOTTOM, r) + 0.8:
        return False
    for deg in LEG_ANGLES:
        a = radians(deg)
        if c.x * cos(a) + c.y * sin(a) > 0 and abs(c.y * cos(a) - c.x * sin(a)) < PAD_R + 0.08:
            return True
    return False


def hull_colour(c, n):
    r = sqrt(c.x * c.x + c.y * c.y)
    if Vector((c.x - LIFT[0], c.y - LIFT[1])).length < 0.66 and BAY_ROOF - 0.01 < c.z < DECK + 0.01:
        return TRIM
    if r < 2.32 and c.z > DECK - 0.01:
        return FLOORING if n.z > 0.7 and c.z < DECK + 0.01 else WALL
    if r < BAY_R + 0.01 and c.z < BAY_ROOF + 0.01:
        return TRIM
    sunk = recessed(c, n)
    if sunk:
        return sunk
    if in_leg_bay(c, n, r):
        return TRIM
    if r > 8.9 and 4.44 < c.z < 4.65:
        return TRIM                                                                 # the rim's own face
    if 5.6 < r < 5.67 and n.z > 0.5 and c.z > 5.5:
        return TRIM                                                                 # the seam ring, flush
    return SKIN


def disc(p):
    profile = [(z, r) for r, z in BOTTOM] + [(z, r) for r, z in reversed(TOP)]
    cutters = [cylinder(BAY_R, 1.0, BAY_ROOF), cylinder(2.3, DECK, 9.0),
               cylinder(LIFT_R + 0.04, BAY_ROOF - 0.2, DECK + 0.1, *LIFT, n=24), *leg_bays()]
    cutters += hull_cuts()
    put(p, round_solid(profile, SIDES), hull_colour, cutters)
    radius, rim, rise = DOME
    foot = rim + 0.07                                                                # the glass stands on its frame
    dome(p, [circle(radius * cos(a), foot + rise * sin(a), SIDES) for a in (radians(90 * k / 6) for k in range(6))]
         + [circle(0.03, foot + rise, SIDES)], GLASS)
    ship_kit.ring(p, TRIM, (0, 0, rim), radius - 0.05, radius + 0.12, 0.07, n=SIDES)
    portholes(p)
    bridge(p)


def portholes(p):
    for m in PORT_AT:
        put(p, disc_face(m, PORT[0] * 0.995, PORT[1] * 0.995, -0.014), GLASS)


def union(solids):
    return ship_kit.cut(solids[0], solids[1:], "UNION")


def framed(bm, x, y, z, yaw):
    """A solid drawn about the origin, set down there and turned."""
    return placed(bm, Matrix.Translation((x, y, z)) @ Matrix.Rotation(radians(yaw), 4, "Z"))


def seat_solids(half, front, rear, z0, z1, top):
    """A seat's pan, its front edge rounded, and its back, narrowing in a curve to the top."""
    pan = [(rear, z0), (rear, z1), (front + 0.06, z1), (front + 0.015, z1 - 0.012), (front, (z0 + z1) / 2), (front + 0.015, z0 + 0.012), (front + 0.06, z0)]
    w = half - 0.02
    back = [(-w, z0 + 0.04), (w, z0 + 0.04), (w - 0.02, top - 0.2), (w - 0.06, top - 0.07), (w - 0.14, top), (0.14 - w, top), (0.06 - w, top - 0.07), (0.02 - w, top - 0.2)]
    return [yz_prism(pan, -half, half), ship_kit.solid([[(x, y, z) for x, z in back] for y in (rear - 0.06, rear + 0.02)])]


def bridge(p):
    """What shows through the dome: a curved console with lit screens, two seats, the lit edge of the lift's opening."""
    section = [(1.55, 0.001), (2.1, 0.001), (2.1, 0.99), (2.02, 0.95), (1.66, 0.76), (1.55, 0.72)]
    screens = (TEAL, TEAL, GREEN, None, TEAL, TEAL, TEAL, None, AMBER, TEAL, TEAL, None, GREEN, TEAL)
    bearings = [226 + 5.8 * k for k in range(len(screens) + 1)]

    def colour(c, n):
        r = sqrt(c.x * c.x + c.y * c.y)
        k = min(len(screens) - 1, max(0, int((degrees(atan2(c.y, c.x)) % 360 - 226) // 5.8)))
        if n.z > 0.5 and 1.66 < r < 2.02 and screens[k]:
            return screens[k]
        return TRIM
    put(p, ship_kit.solid([[polar(r, a, DECK + z) for r, z in section] for a in bearings]), colour)
    for a in (242, 298):
        post = round_solid([(0.001, 0.12), (0.43, 0.12)], 12)
        boxes = [(x - 0.04, x + 0.04, -0.17, 0.27, 0.58, 0.66) for x in (-0.3, 0.3)]
        boxes += [(x - 0.03, x + 0.03, 0.16, 0.24, 0.44, 0.6) for x in (-0.29, 0.29)]
        at = polar(1.0, a, DECK)
        put(p, framed(union([post] + seat_solids(0.28, -0.28, 0.3, 0.41, 0.51, 1.43) + [box_bm(*b) for b in boxes]), at.x, at.y, at.z, a + 90),
            lambda c, n: SEAT if c.z > DECK + 0.4 and n.z > -0.5 else TRIM)


def in_room(c):
    """Whether a point of the pod is a face of the round room or its doorway, not of the shell."""
    r = sqrt(c.x * c.x + c.y * c.y)
    z = c.z - TRAVEL
    if not (r < ROOM_R + 0.2 and c.y < FACE - 0.001 and FLOOR - 0.04 <= z <= FLOOR + ROOM_H + 0.01):
        return False
    return r < ROOM_R + 0.01 or (abs(c.x) < DOOR_W / 2 + 0.01 and c.y < HINGE_Y + 0.01) or z < FLOOR + 1.3


def room_colour(c, n):
    r = sqrt(c.x * c.x + c.y * c.y)
    if n.z > 0.7:
        return TRIM if r > 3.99 and c.y > HINGE_Y - 0.27 else FLOORING
    if n.z < -0.7:
        return CEILING
    bearing = degrees(atan2(c.y, c.x)) % 360
    for d, screen in zip(NICHES, (GREEN, AMBER)):                                    # bank, launch
        if r > 4.0 and abs(bearing - d) < 11:
            return screen if c.x * cos(radians(d)) + c.y * sin(radians(d)) > 4.154 else TRIM
    return TRIM if c.y > 3.7 and abs(c.x) < DOOR_W / 2 + 0.01 else WALL


def pod_colour(c, n):
    if in_room(c):
        return room_colour(c, n)
    if Vector((c.x - LIFT[0], c.y - LIFT[1])).length < 0.66 and c.z - TRAVEL > FLOOR + ROOM_H - 0.01:
        return TRIM
    return SKIN


def pod_body(p):
    z0, floor = POD_Z0 + TRAVEL, FLOOR + TRAVEL
    shell = round_solid([(z0, 3.95), (z0 + 0.12, 4.235), (z0 + POD_H - 0.2, 4.32), (z0 + POD_H, 3.95)], SIDES)
    half = DOOR_W / 2
    cutters = [cylinder(ROOM_R, floor - 0.03, floor + ROOM_H),
               box_bm(-half - 0.16, half + 0.16, FACE, 6.0, 0.0, 12.0),                      # the flat face the door sits flush in
               box_bm(-half - GAP, half + GAP, HINGE_Y, 6.0, floor, floor + DOOR_H + GAP),
               box_bm(-half - 0.002, half + 0.002, 3.0, HINGE_Y + 0.001, floor, floor + DOOR_H),             # the straight threshold ends at the hinge
               yz_prism([(HINGE_Y, floor + 0.001)] + [(HINGE_Y + r * cos(radians(b)), floor - r * sin(radians(b))) for b, r in TROUGH],
                        -half - GAP, half + GAP),                                                      # the trough the door's foot rolls in
               yz_prism([(HINGE_Y + 0.001, floor - 0.0005), (HINGE_Y - 0.19, floor - 0.01), (HINGE_Y - 0.19, floor - 0.123), (HINGE_Y + 0.001, floor - 0.123)],
                        -half - GAP, half + GAP),                                                      # and under the floor, where it swings in
               cylinder(LIFT_R + 0.04, floor + ROOM_H - 0.2, z0 + POD_H + 0.2, *LIFT, n=24)]
    for deg in (225, 315):                                                           # niches: the terminals stand back in the wall
        cutters.append(turned(box_bm(3.7, 4.15, -0.7, 0.7, floor, floor + 1.2), deg))
        cutters.append(turned(box_bm(4.1, 4.158, -0.48, 0.48, floor + 0.52, floor + 1.04), deg))          # the screen, a shallow step in the niche's back
    porch = box_bm(-half - 0.16, half + 0.16, 3.6, FACE + 0.02, z0 + 0.02, floor + DOOR_H + 0.16)   # fills the round wall out to the face
    put(p, ship_kit.cut(shell, [porch], "UNION"), pod_colour, cutters)
    floor_rings(p, floor)
    ceiling = floor + ROOM_H
    skin = ROOM_R * cos(radians(HALF)) - 0.001                                      # just inside the wall's flats
    frame = [ring_solid([(0.6, ceiling - 0.08), (0.83, ceiling - 0.08), (0.83, ceiling - 0.001), (0.6, ceiling - 0.001)], 24)]
    for deg in RIBS:                                                                 # twelve ribs, up the wall and in over the ceiling
        inner = 2.35 if abs(deg - 334) < 22 else 0.8                                # clear of the lift's shaft
        frame.append(turned(box_bm(skin - 0.065, skin, -0.05, 0.05, floor + 0.001, ceiling - 0.001), deg))
        frame.append(turned(box_bm(inner, skin - 0.03, -0.05, 0.05, ceiling - 0.06, ceiling - 0.002), deg))
    put(p, union(frame), TRIM)
    for deg in NICHES:                                                               # the frames of the terminal niches
        bars = [box_bm(3.86, 3.912, s * 0.75 - 0.05, s * 0.75 + 0.05, floor + 0.001, floor + 1.22) for s in (-1, 1)]
        bars.append(box_bm(3.855, 3.915, -0.8, 0.8, floor + 1.21, floor + 1.29))
        put(p, turned(union(bars), deg), TRIM)
    for deg in SEATS:                                                                # fold-down seats on the wall
        solids = seat_solids(0.28, -0.26, 0.23, 0.48, 0.56, 1.31) + [box_bm(-0.3, 0.3, 0.18, 0.24, 0.45, 0.59)]
        solids += [rod_bm(Vector((x, -0.14, 0.5)), Vector((x, 0.22, 0.14)), 0.028, n=6) for x in (-0.22, 0.22)]
        solids += [box_bm(x - 0.05, x + 0.05, 0.18, 0.25, 0.08, 0.2) for x in (-0.22, 0.22)]
        at = polar(3.72, deg, floor)
        put(p, framed(union(solids), at.x, at.y, at.z, deg - 90), lambda c, n, floor=floor: SEAT if c.z > floor + 0.46 else TRIM)
    p.cyl(TRIM, (0, 0, z0 - 0.04), 1.1, 0.08, n=24)                                  # the beam emitter
    p.cyl(GREEN, (0, 0, z0 - 0.095), 0.72, 0.03, n=24)


def floor_rings(p, floor):
    """The room's floor, in rings round the lift disc: the tops of a slab cut ring by ring, so the pattern is colour in one flat surface."""
    slab = round_solid([(floor - 0.03, ROOM_R), (floor, ROOM_R)], SIDES)

    def round_lift(r):
        return cylinder(r, floor - 0.1, floor + 0.1, *LIFT, n=32)
    plate = box_bm(-DOOR_W / 2, DOOR_W / 2, HINGE_Y - 0.27, 6.0, floor - 0.1, floor + 0.1)    # the threshold plate, flush

    def tops(piece, colour):
        piece.normal_update()
        dst = p._bm(colour)
        for f in piece.faces:
            if f.normal.z > 0.9 and f.calc_center_median().z > floor - 0.005:
                dst.faces.new([dst.verts.new(v.co) for v in f.verts]).normal_update()
        piece.free()
    tops(ship_kit.cut(box_bm(-DOOR_W / 2 - 0.002, DOOR_W / 2 + 0.002, HINGE_Y - 0.27, HINGE_Y, floor - 0.002, floor), [cylinder(ROOM_R, floor - 0.1, floor + 0.1)], "INTERSECT"), TRIM)
    edges = (0.0, 0.85, 0.97, 1.6, 1.72, 9.0)
    for k, (r0, r1) in enumerate(zip(edges, edges[1:])):
        piece = ship_kit.cut(slab.copy(), [round_lift(r1)], "INTERSECT")
        if r0:
            piece = ship_kit.cut(piece, [round_lift(r0)])
        tops(ship_kit.cut(piece, [plate]), TRIM if k % 2 else FLOORING)
    slab.free()


def ramp(p):
    """The door, built shut: flush in the pod's face, hinged on its inner top edge at the floor so that nothing opens between it and the floor."""
    floor = FLOOR + TRAVEL
    down = degrees(atan2(sqrt(DOOR_H ** 2 - (FLOOR - LIP) ** 2), -(FLOOR - LIP)))
    inner = [(0.0, u) for u in (0.0, 0.23, 0.46, 0.69, 0.92, 1.15, 1.38, 1.61, 1.84, 2.07, DOOR_H)]
    foot = [(THICK * cos(radians(b)), THICK * sin(radians(b))) for b in ROLL]     # round about the hinge: a knuckle that rolls in its trough
    outline = [*inner, (TIP, DOOR_H), (THICK, 1.6), (THICK, 0.17), *foot]

    def colour(c, n):
        if n.y < -0.9 and c.y < HINGE_Y + 0.01 and c.z > floor:
            return TRIM if int((c.z - floor) / 0.23) % 2 else FLOORING                  # treads in the surface
        return SKIN
    with p.part("ShipRamp", pivot=(0, HINGE_Y, floor), kind="hinge", axis="x", limit=round(-down, 3), rest=round(-down, 3), under=(POD,), on=POD):
        put(p, yz_prism([(HINGE_Y + d, floor + u) for d, u in outline], -DOOR_W / 2, DOOR_W / 2), colour)


def lift_disc(p):
    floor = FLOOR + TRAVEL
    with p.part("LiftDisc", pivot=(*LIFT, floor), kind="slide", axis="z", limit=round(DECK - 0.08 - FLOOR, 3), under=(POD,), on=POD):
        p.cyl(TRIM, (*LIFT, floor + 0.04), LIFT_R, 0.08, n=24)
        ship_kit.ring(p, GREEN, (*LIFT, floor + 0.07), LIFT_R - 0.14, LIFT_R - 0.08, 0.014, n=24)


def legs(p):
    hip, _, foot = leg_line()
    fold, tilt = fold_degrees(), belly_tilt()
    for k, deg in enumerate(LEG_ANGLES):
        a, b = polar(hip[0], deg, hip[1]), polar(foot[0], deg, foot[1])
        side = Vector((-sin(radians(deg)), cos(radians(deg)), 0))
        u = (b - a).normalized()
        inward = side.cross(u).normalized()
        if inward.dot(polar(1.0, deg)) > 0:
            inward = -inward                                                         # the face that closes the groove when stowed
        axis = [round(v, 6) for v in side]
        with p.part(f"ShipLeg_{k + 1}", pivot=tuple(a), kind="hinge", axis=axis, limit=round(fold, 3)):
            cylinder_ = rod_bm(a, a + u * 2.15, 0.17, n=12)
            pin = rod_bm(a - side * 0.209, a + side * 0.209, 0.11, n=12)
            collar = rod_bm(a + u * 1.95, a + u * 2.2, 0.2, n=12)
            piston = rod_bm(a + u * 2.0, b, 0.1, n=10)
            axle = rod_bm(b - side * 0.19, b + side * 0.19, 0.07, n=8)
            flap = ship_kit.solid([[a + u * s + side * w + inward * t for w, t in ((-0.19, 0.16), (0.19, 0.16), (0.19, 0.2), (-0.19, 0.2))]
                                   for s in (0.75, 2.75)])

            def colour(c, n, a=a, u=u, inward=inward):
                q = c - a
                return SKIN if q.dot(inward) > 0.155 and 0.74 < q.dot(u) < 2.76 else TRIM
            put(p, ship_kit.cut(cylinder_, [pin, collar, piston, axle, flap], "UNION"), colour)
        with p.part(f"ShipLegPad_{k + 1}", pivot=tuple(b), kind="hinge", axis=axis, limit=round(tilt - fold, 3), on=f"ShipLeg_{k + 1}"):
            pad = round_solid([(0.0, PAD_R - 0.02), (0.02, PAD_R), (0.07, PAD_R), (0.1, 0.34)], 16)
            boss = round_solid([(0.08, 0.16), (ANKLE + 0.04, 0.12)], 12)
            for bm in (pad, boss):
                bmesh.ops.translate(bm, verts=bm.verts, vec=(b.x, b.y, 0.0))
            put(p, ship_kit.cut(pad, [boss], "UNION"), TRIM)
        p.slot(f"ShipFoot_{k + 1}", (b.x, b.y, 0.0), size=(2 * PAD_R, 2 * PAD_R, 0.0))


def markers(p):
    """Where the other branches' stations go. Positions are with everything shut (the pod up), as the slot rule asks."""
    floor = FLOOR + TRAVEL
    bank, launch = polar(3.72, 225, floor), polar(3.72, 315, floor)
    p.slot("Desk", (0, -3.4, floor), size=(1.6, 0.9, 0.93), part=POD)
    p.slot("Bank", tuple(bank), size=(1.31, 0.7, 1.08), part=POD)
    p.slot("Launch", tuple(launch), size=(1.31, 0.7, 1.08), part=POD)
    p.slot("TrophyCase", (-2.7, 1.9, floor), size=(1.0, 1.0, 2.0), part=POD)
    p.slot("Camera", (2.7, -2.65, floor + 2.5), size=(0.2, 0.2, 0.2), part=POD)
    for k, deg in enumerate(SEATS):
        p.slot(f"Seat_{k + 1}", tuple(polar(3.67, deg, floor + 0.56)), size=(0.56, 0.5, 0.0), part=POD)
    p.slot("Helm", tuple(polar(1.02, 298, DECK + 0.51)), size=(0.5, 0.5, 0.0))     # in the left-hand pilot's seat, at the console


def lamp(coll, name, colour, solids, parent=None, pivot=(0, 0, 0)):
    """A lamp as a node of its own for a game to light; on a moving part it is that part's child."""
    parts = [common.new_mesh_object(f"{name}{k}", bm, coll, colour, flat=True) for k, bm in enumerate(solids)]
    light = common.join(parts, name)
    if parent is not None:
        for v in light.data.vertices:
            v.co -= Vector(pivot)
        light.parent = coll.objects[common.name_prefix() + parent]
    return light


def arcs(skip, r0, r1, z0, z1):
    """A ring of facets round the room, left out over the bearings in skip."""
    runs, run = [], []
    for k in range(SIDES):
        mid = (2 * k + 1) * HALF
        if any(lo < mid < hi for lo, hi in skip):
            runs, run = runs + [run] if run else runs, []
        else:
            run = run or [2 * k * HALF]
            run.append(2 * (k + 1) * HALF)
    runs = runs + [run] if run else runs
    return [ship_kit.solid([[polar(r, a, z) for r, z in ((r0, z0), (r1, z0), (r1, z1), (r0, z1))] for a in run]) for run in runs]


def lamps(coll):
    floor = FLOOR + TRAVEL
    ceiling = floor + ROOM_H
    half = DOOR_W / 2
    pod = {"parent": POD, "pivot": (0, 0, POD_Z0 + TRAVEL)}

    def under(r0, r1, low, high):
        b0, b1 = along(BOTTOM, r0), along(BOTTOM, r1)
        return ring_solid([(r0, b0 - low), (r1, b1 - low), (r1, b1 + high), (r0, b0 + high)], SIDES)
    lamp(coll, "RimLight", TEAL, [ring_solid([(8.97, 4.40), (9.09, 4.40), (9.09, 4.50), (8.97, 4.50)], SIDES), under(8.63, 8.965, 0.06, 0.02)])
    lamp(coll, "PodRing", TEAL, [under(4.41, 4.64, 0.05, 0.01)])
    lamp(coll, "PortholeLight", LAMP, [disc_face(m, PORT[0] * 1.03, PORT[1] * 1.03, -PORT[2] + 0.008) for m in PORT_AT])
    door = [box_bm(*sorted((s * (half + 0.04), s * (half + 0.11))), FACE - 0.005, FACE + 0.015, floor + 0.02, floor + DOOR_H + 0.05) for s in (-1, 1)]
    door.append(box_bm(-half - 0.12, half + 0.12, FACE - 0.005, FACE + 0.018, floor + DOOR_H + 0.035, floor + DOOR_H + 0.11))
    lamp(coll, "DoorLight", TEAL, [union(door)], **pod)
    skip = [(70, 110)] + [(d - 12, d + 12) for d in NICHES]
    niche = [turned(box_bm(3.97, 4.06, -0.55, 0.55, floor + 1.17, floor + 1.205), d) for d in NICHES]
    lamp(coll, "WallLight", LAMP, arcs(skip, 3.92, 4.01, floor - 0.005, floor + 0.06)
         + [ring_solid([(3.92, ceiling - 0.075), (4.01, ceiling - 0.075), (4.01, ceiling + 0.004), (3.92, ceiling + 0.004)], SIDES)] + niche, **pod)
    lamp(coll, "CeilingLight", LAMP, [cylinder(0.62, ceiling - 0.05, ceiling + 0.003, n=24)], **pod)
    lamp(coll, "LiftLight", GREEN, [ring_solid([(0.63, ceiling - 0.03), (0.76, ceiling - 0.03), (0.76, ceiling + 0.004), (0.63, ceiling + 0.004)], 24, *LIFT)], **pod)
    lamp(coll, "RampLight", TEAL, [box_bm(*sorted((s * 1.11, s * 1.16)), HINGE_Y - 0.008, HINGE_Y + 0.004, floor + 0.25, floor + 2.2) for s in (-1, 1)],
         parent="ShipRamp", pivot=(0, HINGE_Y, floor))
    return ("RimLight", "PodRing", "PortholeLight", "DoorLight", "WallLight", "CeilingLight", "LiftLight", "RampLight")


def grey_saucer():
    p = Prop(NAME)
    disc(p)
    with p.part(POD, pivot=(0, 0, POD_Z0 + TRAVEL), kind="slide", axis="z", limit=-TRAVEL, rest=-TRAVEL):
        pod_body(p)
    ramp(p)
    lift_disc(p)
    legs(p)
    markers(p)
    return p


def settle(entries):
    """What the kit cannot say for itself: nested parts turn about where they are once the pod is down, and the slanted legs are exported out."""
    for role in ("ShipRamp", "LiftDisc"):
        entries[role]["pivot"][2] = round(entries[role]["pivot"][2] - TRAVEL, 4)
    for k in range(len(LEG_ANGLES)):
        for role in (f"ShipLeg_{k + 1}", f"ShipLegPad_{k + 1}"):
            entries[role]["rest"] = entries[role]["limit"]


def run():
    prop = grey_saucer()
    obj, coll = prop.finish()
    lit = lamps(coll)
    entry = props_lib.INTERACTIONS[prop.name]
    entry["surfaces"] = sorted(lit)                  # the game lights them; they are not moving parts
    settle(entry["parts"])
    print(common.stats(obj))
    common.export_fbx(coll, f"Assets/Art/Global/Ships/{prop.name}.fbx")
    props_lib.write_interactions()
    print("saucer done")


if __name__ == "__main__":
    run()
