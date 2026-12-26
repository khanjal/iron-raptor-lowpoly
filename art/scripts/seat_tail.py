"""A tail sitting. It has a chain of bones of its own, tail_01 to tail_08 from the hips, so that it keeps its length as it moves: at rest they turn
with the pelvis and the tail is as modelled. Straight behind, it would run through the backrest of any chair (the calves stand 4.5 cm from the seat's
edge), so for sitting its joints turn to carry it off the hips to the sitter's left, over the side of the seat past the backrest's post, and onto the
floor, curled forward.

A rig takes part by rig["tail_line"] (JSON rows y, z, half width, half depth of the tail's rings at rest, root first) with the vertices of the tail
listed in mesh["seat_tail"].
"""

import json
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

MARK = "seat_tail"
LINE = "tail_line"
BONES = tuple(f"tail_{n:02}" for n in range(1, 9))
SEAT_TOP = 0.45
SINK = 0.004                   # metres its underside goes into the seat
SIDE = 0.21                    # half the seat's width
OUT = 0.08                     # metres it passes outside the seat's side edge
BACK = 0.155                   # behind the chair's middle, at most: the backrest's face is 0.17 behind it
MARGIN = 0.02                  # and what grows on it stands out this much further than its rings
FLOOR_GAP = 0.006
ROUNDS = 3                     # times the corners of the seated way are cut: a joint passing a sharp one would jump


def _along(points):
    """The length of a polyline up to each of its points."""
    out = [0.0]
    for a, b in zip(points, points[1:]):
        out.append(out[-1] + (b - a).length)
    return out


def _at(points, lengths, s):
    """The point a length s along a polyline, going on straight past its ends."""
    k = max(0, min(len(points) - 2, int(np.searchsorted(lengths, s, side="right")) - 1))
    return points[k].lerp(points[k + 1], (s - lengths[k]) / max(1e-9, lengths[k + 1] - lengths[k]))


def joints(rows):
    """(the places of the joints, root first and the tip last; the half depth of the tail at each) at rest, rig space."""
    line = [Vector((0.0, y, z)) for y, z, _rx, _rz in rows]
    lengths = _along(line)
    places = [lengths[-1] * k / len(BONES) for k in range(len(BONES) + 1)]
    return [_at(line, lengths, s) for s in places], [float(np.interp(s, lengths, [row[3] for row in rows])) for s in places]


def add_bones(rig, rows):
    """The chain of the tail's bones, under the pelvis."""
    places, _depths = joints(rows)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    bones = rig.data.edit_bones
    parent = bones["pelvis"]
    for name, head, tail in zip(BONES, places, places[1:]):
        bone = bones.new(name)
        bone.head, bone.tail, bone.roll, bone.parent = head, tail, 0.0, parent
        parent = bone
    bpy.ops.object.mode_set(mode="OBJECT")


def weigh(skin, marked, rows):
    """Give the tail's vertices (their numbers in `skin`, a fresh_mesh.Skin) to its bones, shared with the neighbour near a joint."""
    places, _depths = joints(rows)
    lengths = _along(places)
    for i in marked:
        p = skin.verts[i]
        best = None
        for k, (a, b) in enumerate(zip(places, places[1:])):
            way = b - a
            u = min(1.0, max(0.0, (p - a).dot(way) / way.length_squared))
            off = (p - a - way * u).length
            if best is None or off < best[0]:
                best = off, k, u
        _off, k, u = best
        s = lengths[k] + (lengths[k + 1] - lengths[k]) * u
        middles = [(a + b) / 2 for a, b in zip(lengths, lengths[1:])]
        names, middles = ["pelvis", *BONES], [-middles[0], *middles]              # the root is the hips'
        n = max(0, min(len(middles) - 2, int(np.searchsorted(middles, s, side="right")) - 1))
        share = min(1.0, max(0.0, (s - middles[n]) / (middles[n + 1] - middles[n])))
        skin.weights[i] = {name: part for name, part in ((names[n], 1.0 - share), (names[n + 1], share)) if part > 0.001}


def _seated_way(root, radius, depth, chair_y):
    """The line (rig space times scale: world) a sitting tail follows from its root: fixed corners beside the seat."""
    y = chair_y + BACK - MARGIN - max(radius[1:len(radius) // 2])   # as far back as the backrest lets it: hanging arms stay in front, standing
    on = SEAT_TOP + depth[2] - SINK
    low = radius[-3] + FLOOR_GAP
    far = SIDE + OUT + radius[3]
    return [root, Vector((0.10, y, max(on, root.z - 0.02))), Vector((SIDE, y, on + 0.01)), Vector((SIDE + OUT, y, on)), Vector((far + 0.03, y, SEAT_TOP - 0.05)),
            Vector((far + 0.07, y - 0.01, 0.20)), Vector((far + 0.09, y - 0.09, low)), Vector((far + 0.06, y - 0.30, low)),
            Vector((far - 0.02, y - 0.55, low)), Vector((far - 0.10, y - 0.80, low)), Vector((far - 0.40, y - 1.60, low))]


def _rounded(way):
    """The way with its corners cut, again and again (the ends stay)."""
    for _ in range(ROUNDS):
        way = [way[0], *[a.lerp(b, f) for a, b in zip(way, way[1:]) for f in (0.25, 0.75)], way[-1]]
    return way


def _on_way(way, lengths, long):
    """Where the joints of bones `long` sit, each on the way and its bone's length from the one before. The place is found to a hair, not to a step:
    as the root moves, a joint slides along."""
    out, s = [way[0]], 0.0
    for length in long:
        low = s
        while (_at(way, lengths, s) - out[-1]).length < length:
            low, s = s, s + 0.01
        for _ in range(20):
            middle = (low + s) / 2
            low, s = (middle, s) if (_at(way, lengths, middle) - out[-1]).length < length else (low, middle)
        out.append(_at(way, lengths, s))
    return out


def _swung(now, want, share):
    """A direction `share` of the way from one to another, its bearing and its rise each on their own: the tail swings out sideways, and never dips
    under both the ways it goes between (the shortest turn would send it through the floor on the way)."""
    a, b = math.atan2(now.x, now.y), math.atan2(want.x, want.y)
    bearing = a + ((b - a + math.pi) % (2.0 * math.pi) - math.pi) * share
    low, high = (math.asin(max(-1.0, min(1.0, v.z))) for v in (now, want))
    rise = low + (high - low) * share
    return Vector((math.sin(bearing) * math.cos(rise), math.cos(bearing) * math.cos(rise), math.sin(rise)))


def turns(root, hips, rows, scale, share, chair_y):
    """For each bone of the tail in turn, the turn (world) from where it then is to where it goes, `share` of the way from as modelled to as it sits.
    root: the first joint's place in the world; hips: how the pelvis is turned from as modelled."""
    places, depths = joints(rows)
    line = [Vector((0.0, y, z)) for y, z, _rx, _rz in rows]
    lengths = _along(line)
    widths = [float(np.interp(lengths[-1] * k / len(BONES), lengths, [row[2] for row in rows])) * scale for k in range(len(BONES) + 1)]
    way = _rounded(_seated_way(root, widths, [d * scale for d in depths], chair_y))
    way_lengths = _along(way)
    seated = _on_way(way, way_lengths, [(b - a).length * scale for a, b in zip(places, places[1:])])
    head, turned = root.copy(), hips.copy()
    for k in range(len(BONES)):
        along = places[k + 1] - places[k]
        now = turned @ along.normalized()
        want = (seated[k + 1] - seated[k]).normalized()
        aim = _swung(now, want, share) if share > 0.0 else now.copy()
        long = along.length * scale
        floor = depths[k + 1] * scale + FLOOR_GAP
        if head.z + aim.z * long < floor:                                 # along the floor, then, not through it
            rise = max(-1.0, min(1.0, (floor - head.z) / long))
            flat = Vector((aim.x + 0.15 * want.x, aim.y + 0.15 * want.y, 0.0))  # (a bone hanging straight down levels the way it is bound)
            flat = flat.normalized() if flat.length > 1e-6 else Vector((0.0, 1.0, 0.0))
            aim = flat * (1.0 - rise * rise) ** 0.5 + Vector((0.0, 0.0, rise))
        spin = now.rotation_difference(aim)
        yield spin
        turned = spin @ turned
        head = head + aim.normalized() * long


def pose(rig, share, chair_y):
    """Turn the posed rig's tail `share` of the way from as modelled to as it sits by a chair whose middle is at chair_y (world), every joint clear of
    the floor. The rest of the body is posed first."""
    if LINE not in rig:
        return
    for name in BONES:
        pb = rig.pose.bones[name]
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion, pb.location, pb.scale = (1, 0, 0, 0), (0, 0, 0), (1, 1, 1)
    bpy.context.view_layer.update()
    world = rig.matrix_world
    own = world.to_quaternion().inverted()
    pelvis = rig.pose.bones["pelvis"]
    hips = (world @ pelvis.matrix @ pelvis.bone.matrix_local.inverted() @ world.inverted()).to_quaternion()
    spins = turns(world @ rig.pose.bones[BONES[0]].head, hips, json.loads(rig[LINE]), rig.scale.x, share, chair_y)
    for name, spin in zip(BONES, spins):
        pb = rig.pose.bones[name]
        local = (own @ spin @ own.inverted()).to_matrix().to_4x4()
        at = Matrix.Translation(pb.head.copy())
        pb.matrix = at @ local @ at.inverted() @ pb.matrix
        bpy.context.view_layer.update()
