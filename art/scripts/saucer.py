"""The Grey saucer shuttle (docs/assets/briefs/alien-ships.md): an 18 m saucer whose middle lowers to the ground as a round crew room 8 m across.

Run in Blender:  import runpy; runpy.run_path(r"<repo>/art/scripts/saucer.py", run_name="__main__")
Exports Assets/Art/Global/Ships/SH_GreySaucer_01.fbx.

Front -Y, doorway and ramp at +Y, origin on the ground under the middle. Exported landed: pod down, ramp down, legs out.
Parts (size in m; what it hangs on):
  body         18.1 across, z 3.0 to 8.4: the disc with its bay, leg grooves and dome recess, the dome (5.4 across), two lenses
  RimLight     18.2 across, a lit line on the rim's lower edge and a band under it (its own node beside the body, so a game can light it)
  ShipPod      8.56 across x 3.5: the round room with floor, wall, ceiling ribs, door frame and beam emitter; slides 2.75 down
  ShipRamp     2.4 x 2.3 x 0.12: the door, hinged at the floor's edge; lets down 100.5 degrees to a 3 cm lip (on ShipPod)
  LiftDisc     1.2 across x 0.08: from the room floor up to the dome floor (on ShipPod)
  ShipLeg_1..3 3.5 long with a 0.64 ball foot; hinged 4.9 m out, folding up into a groove in the belly
The stations (desk, terminals, helm, trophy case, camera, seats) are slots only; their places are left free.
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
from ship_kit import At, BLACK, CLEAR, box_bm, circle, dome, put, ring_solid, round_solid, yz_prism

Prop = props_lib.Prop

NAME = "SH_GreySaucer_01"
SKIN, TRIM, FLOORING, WALL, CEILING = "metal_galv", "metal_dark", "alien_dark", "alien_grey", "porcelain"
SIDES = 64
FLOOR, ROOM_R, ROOM_H = 0.45, 4.0, 3.0
POD_Z0, POD_R, POD_H = 0.25, 4.28, 3.5
BELLY, BAY_R, BAY_ROOF = 3.0, 4.4, 6.55
TRAVEL = BELLY - POD_Z0                      # the pod slides this far; it is built up, in flight
DECK = 6.65                                  # the dome's floor
FACE, THICK, GAP = 4.17, 0.12, 0.004         # the flat door face of the pod, the door's thickness and its play
DOOR_W, DOOR_H, HINGE_Y = 2.4, 2.3, FACE - THICK
LIP, TIP = 0.03, 0.03                        # the ramp's lip at the ground, and its thickness there
LIFT, LIFT_R = (1.45, -0.7), 0.6
LEG_ANGLES, HIP_R, LEG, FOOT = (30, 150, 270), 4.9, 3.5, 0.32
BOTTOM = ((4.4, 3.0), (6.6, 3.62), (8.98, 4.45))                  # (radius, height) of the belly
TOP = ((2.75, 6.92), (4.45, 6.66), (5.6, 6.22), (7.2, 5.5), (9.0, 4.64))
DOME = (2.7, 6.92, 1.45)                     # radius, foot height, rise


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
    """(hip, stowed end, deployed foot) as (radius, height): the stowed leg lies along the belly, the foot's ball just inside it."""
    hip = (HIP_R, along(BOTTOM, HIP_R) + 0.22)
    slope = 0.35
    for _ in range(8):
        end = HIP_R + LEG * cos(atan(slope))
        slope = (along(BOTTOM, end) + FOOT + 0.01 - hip[1]) / (end - HIP_R)
    end = (HIP_R + LEG * cos(atan(slope)), hip[1] + LEG * sin(atan(slope)))
    drop = hip[1] - FOOT
    return hip, end, (HIP_R + sqrt(LEG ** 2 - drop ** 2), FOOT)


def fold_degrees():
    hip, end, foot = leg_line()
    return degrees(atan2(end[1] - hip[1], end[0] - hip[0]) - atan2(foot[1] - hip[1], foot[0] - hip[0]))


def leg_bays():
    """The grooves and foot pockets the stowed legs lie in."""
    hip, end, _ = leg_line()
    slope = (end[1] - hip[1]) / (end[0] - hip[0])
    cutters = []
    for deg in LEG_ANGLES:
        pts = [(4.5, 2.0), (4.5, hip[1] + slope * (4.5 - hip[0]) + 0.22), (end[0], end[1] + 0.22), (end[0], 2.0)]
        groove = ship_kit.solid([[(r, y, z) for r, z in pts] for y in (-0.21, 0.21)])
        pocket = cylinder(FOOT + 0.04, 2.0, end[1] + FOOT + 0.02, end[0], 0.0, n=16)
        cutters += [turned(groove, deg), turned(pocket, deg)]
    return cutters


def hull_colour(c, n):
    r = sqrt(c.x * c.x + c.y * c.y)
    if Vector((c.x - LIFT[0], c.y - LIFT[1])).length < 0.66 and BAY_ROOF - 0.01 < c.z < DECK + 0.01:
        return TRIM
    if r < 2.32 and c.z > DECK - 0.01:
        return FLOORING if n.z > 0.7 and c.z < DECK + 0.01 else WALL
    if r < BAY_R + 0.01 and c.z < BAY_ROOF + 0.01:
        return TRIM
    if BAY_R + 0.02 < r < 8.9 and along(BOTTOM, r) + 0.04 < c.z < along(TOP, r) - 0.04:
        return TRIM                                                                 # inside a leg's groove
    if r > 8.9 and 4.44 < c.z < 4.65:
        return TRIM                                                                 # the rim's own face
    deg = degrees(atan2(c.y, c.x))
    if 6.0 < r < 7.0 and n.z > 0.5 and 56 < deg < 124 and int((deg - 56) // 15) % 2 == 0:
        return BLACK                                                                # heat: flush dark panels aft
    return SKIN


def disc(p):
    profile = [(z, r) for r, z in BOTTOM] + [(z, r) for r, z in reversed(TOP)]
    cutters = [cylinder(BAY_R, 1.0, BAY_ROOF), cylinder(2.3, DECK, 9.0),
               cylinder(LIFT_R + 0.04, BAY_ROOF - 0.2, DECK + 0.1, *LIFT, n=24), *leg_bays()]
    put(p, round_solid(profile, SIDES), hull_colour, cutters)
    radius, rim, rise = DOME
    foot = rim + 0.07                                                                # the glass stands on its frame
    dome(p, [circle(radius * cos(a), foot + rise * sin(a), SIDES) for a in (radians(90 * k / 8) for k in range(8))]
         + [circle(0.03, foot + rise, SIDES)], "clear_tint")
    ship_kit.ring(p, TRIM, (0, 0, rim), radius - 0.05, radius + 0.12, 0.07, n=SIDES)
    half = 180 / SIDES
    for deg in (44 * 2 * half + half, 51 * 2 * half + half):                        # down lenses, colour in the belly (mid-facet)
        z = along(BOTTOM, 7.9 / cos(radians(half)))
        ship_kit.inlay(p, SKIN, BLACK, tuple(polar(7.9, deg, z)), (0.42, 0.6, 0.02), rot=(degrees(atan((BOTTOM[2][1] - BOTTOM[1][1]) / (BOTTOM[2][0] - BOTTOM[1][0]))), 0, deg - 90))


def pod_colour(c, n):
    r = sqrt(c.x * c.x + c.y * c.y)
    z = c.z - TRAVEL
    inside = r < ROOM_R + 0.2 and FLOOR - 0.01 <= z <= FLOOR + ROOM_H + 0.01
    if inside and (r < ROOM_R + 0.01 or (abs(c.x) < DOOR_W / 2 + 0.01 and c.y < HINGE_Y + 0.01) or z < FLOOR + 1.3):
        if n.z > 0.7:
            return FLOORING
        if n.z < -0.7:
            return CEILING
        return TRIM if c.y > 3.7 and abs(c.x) < DOOR_W / 2 + 0.01 else WALL
    if Vector((c.x - LIFT[0], c.y - LIFT[1])).length < 0.66 and z > FLOOR + ROOM_H - 0.01:
        return TRIM
    return SKIN


def pod_body(p):
    z0, floor = POD_Z0 + TRAVEL, FLOOR + TRAVEL
    shell = round_solid([(z0, 3.9), (z0 + 0.25, POD_R), (z0 + POD_H - 0.2, POD_R), (z0 + POD_H, 3.95)], SIDES)
    half = DOOR_W / 2
    cutters = [cylinder(ROOM_R, floor, floor + ROOM_H),
               box_bm(-half - 0.16, half + 0.16, FACE, 6.0, 0.0, 12.0),                      # the flat face the door sits flush in
               box_bm(-half - GAP, half + GAP, HINGE_Y, 6.0, floor - 0.15, floor + DOOR_H + GAP),
               box_bm(-half, half, 3.0, HINGE_Y + 0.001, floor, floor + DOOR_H),             # the straight threshold ends at the hinge
               box_bm(-half - GAP, half + GAP, HINGE_Y - 0.19, HINGE_Y + 0.001, floor - 0.15, floor - 0.02),   # room for the door's tail
               cylinder(LIFT_R + 0.04, floor + ROOM_H - 0.2, z0 + POD_H + 0.2, *LIFT, n=24)]
    for deg in (225, 315):                                                           # niches: the terminals stand back in the wall
        cutters.append(turned(box_bm(3.7, 4.15, -0.7, 0.7, floor, floor + 1.2), deg))
    porch = box_bm(-half - 0.16, half + 0.16, 3.6, FACE + 0.02, z0 + 0.1, floor + DOOR_H + 0.16)   # fills the round wall out to the face
    put(p, ship_kit.cut(shell, [porch], "UNION"), pod_colour, cutters)
    ship_kit.inlay(p, FLOORING, TRIM, (0, HINGE_Y - 0.14, floor), (DOOR_W - 0.02, 0.26, 0.02))          # the threshold plate
    for sx in (-1, 1):
        ship_kit.inlay(p, SKIN, TRIM, (sx * (half + 0.07), FACE, floor + DOOR_H / 2), (0.08, 0.02, DOOR_H - 0.04))
    ceiling = floor + ROOM_H
    for deg in (10, 55, 100, 145, 190, 235, 280):                                    # ceiling ribs; none where the lift goes up
        At(p, 0, 0, ceiling, yaw=deg).box(TRIM, (2.475, 0, -0.03), (2.95, 0.14, 0.06))
    ship_kit.ring(p, TRIM, (0, 0, ceiling - 0.08), 0.75, 1.0, 0.08, n=24)
    p.cyl("glow_white", (0, 0, ceiling - 0.025), 0.6, 0.05, n=24)
    p.cyl(TRIM, (0, 0, z0 - 0.04), 1.1, 0.08, n=24)                                  # the beam emitter
    p.cyl("glow_green", (0, 0, z0 - 0.095), 0.72, 0.03, n=24)


def ramp(p):
    """The door, built shut: flush in the pod's face, hinged on its inner top edge at the floor so that nothing opens between it and the floor."""
    floor = FLOOR + TRAVEL
    down = degrees(atan2(sqrt(DOOR_H ** 2 - (FLOOR - LIP) ** 2), -(FLOOR - LIP)))
    inner = [(0.0, u) for u in (0.0, 0.23, 0.46, 0.69, 0.92, 1.15, 1.38, 1.61, 1.84, 2.07, DOOR_H)]
    outline = [*inner, (TIP, DOOR_H), (THICK, 1.6), (THICK, -0.147), (THICK - 0.03, -0.147), (THICK - 0.03, 0.0)]

    def colour(c, n):
        if n.y < -0.9 and c.y < HINGE_Y + 0.01 and c.z > floor:
            return TRIM if int((c.z - floor) / 0.23) % 2 else FLOORING                  # treads in the surface
        return SKIN
    with p.part("ShipRamp", pivot=(0, HINGE_Y, floor), kind="hinge", axis="x", limit=round(-down, 3), rest=round(-down, 3), on="ShipPod"):
        put(p, yz_prism([(HINGE_Y + d, floor + u) for d, u in outline], -DOOR_W / 2, DOOR_W / 2), colour)


def lift_disc(p):
    floor = FLOOR + TRAVEL
    with p.part("LiftDisc", pivot=(*LIFT, floor), kind="slide", axis="z", limit=round(DECK - 0.08 - FLOOR, 3), on="ShipPod"):
        p.cyl(TRIM, (*LIFT, floor + 0.04), LIFT_R, 0.08, n=24)
        ship_kit.ring(p, "glow_green", (*LIFT, floor + 0.07), LIFT_R - 0.14, LIFT_R - 0.08, 0.014, n=24)


def legs(p):
    hip, _, foot = leg_line()
    for k, deg in enumerate(LEG_ANGLES):
        a, b = polar(hip[0], deg, hip[1]), polar(foot[0], deg, foot[1])
        side = Vector((-sin(radians(deg)), cos(radians(deg)), 0))
        across = side.cross(b - a).normalized()
        with p.part(f"ShipLeg_{k + 1}", pivot=tuple(a), kind="hinge", axis=[round(v, 6) for v in side], limit=round(fold_degrees(), 3)):
            strut = ship_kit.solid([[v + side * s + up * t for s, t in ((-0.12, -0.12), (0.12, -0.12), (0.12, 0.12), (-0.12, 0.12))]
                                    for v, up in ((a, across), (b, across))])
            pin = ship_kit.turned_solid([(-0.209, 0.11), (0.209, 0.11)], n=12, axis="x")
            bmesh.ops.transform(pin, matrix=Matrix.Translation(a) @ Matrix.Rotation(radians(deg + 90), 4, "Z"), verts=pin.verts)
            pad = ship_kit.round_solid([(FOOT * sin(radians(e)), FOOT * cos(radians(e))) for e in range(-90, 91, 30)], 10)
            bmesh.ops.translate(pad, verts=pad.verts, vec=b)
            put(p, ship_kit.cut(strut, [pin, pad], "UNION"), TRIM)
        p.slot(f"ShipFoot_{k + 1}", (b.x, b.y, 0.0), size=(2 * FOOT, 2 * FOOT, 0.0))


def markers(p):
    """Where the other branches' stations go. Positions are with everything shut (the pod up), as the slot rule asks."""
    floor = FLOOR + TRAVEL
    bank, launch = polar(3.72, 225, floor), polar(3.72, 315, floor)
    p.slot("Desk", (0, -3.4, floor), size=(1.6, 0.9, 0.93), part="ShipPod")
    p.slot("Bank", tuple(bank), size=(1.31, 0.7, 1.08), part="ShipPod")
    p.slot("Launch", tuple(launch), size=(1.31, 0.7, 1.08), part="ShipPod")
    p.slot("TrophyCase", (-2.7, 1.9, floor), size=(1.0, 1.0, 2.0), part="ShipPod")
    p.slot("Camera", (2.7, -2.65, floor + 2.5), size=(0.2, 0.2, 0.2), part="ShipPod")
    for k, x in enumerate((3.0, -3.0)):
        p.slot(f"Seat_{k + 1}", (x, 0.6, floor + 0.56), size=(0.7, 0.8, 0.0), part="ShipPod")
    p.slot("Helm", (0, -1.3, DECK), size=(1.6, 0.8, 1.08))


def rim_light(coll):
    """The lit rim as a node of its own, beside the body (a child mesh would be read as a moving part)."""
    line = ring_solid([(8.97, 4.40), (9.09, 4.40), (9.09, 4.50), (8.97, 4.50)], SIDES)
    b0, b1 = along(BOTTOM, 8.66), along(BOTTOM, 8.9)
    band = ring_solid([(8.66, b0 - 0.035), (8.9, b1 - 0.035), (8.9, b1 + 0.02), (8.66, b0 + 0.02)], SIDES)
    parts = [common.new_mesh_object(f"RimLight{k}", bm, coll, "glow_cyan", flat=True) for k, bm in enumerate((line, band))]
    light = common.join(parts, "RimLight")
    return light


def grey_saucer():
    p = Prop(NAME)
    disc(p)
    with p.part("ShipPod", pivot=(0, 0, POD_Z0 + TRAVEL), kind="slide", axis="z", limit=-TRAVEL, rest=-TRAVEL):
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
        entries[f"ShipLeg_{k + 1}"]["rest"] = entries[f"ShipLeg_{k + 1}"]["limit"]


def run():
    prop = grey_saucer()
    obj, coll = prop.finish()
    rim_light(coll)
    settle(props_lib.INTERACTIONS[prop.name]["parts"])
    print(common.stats(obj))
    common.export_fbx(coll, f"Assets/Art/Global/Ships/{prop.name}.fbx")
    props_lib.write_interactions()
    print("saucer done")


if __name__ == "__main__":
    run()
