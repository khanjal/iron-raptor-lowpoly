"""A tail sitting: it has no bones (it is the pelvis's), so the seated shape swings it. Straight behind, it would run through the backrest of any chair
(the calves stand 4.5 cm from the seat's edge), so it leaves the hips to the sitter's left, lies on the seat beside them, drapes over its side edge
past the backrest's post and ends on the floor, curled forward.

A rig takes part by rig["tail_line"] (JSON rows y, z, half width, half depth of the tail's rings at rest, root first) with the vertices of the tail
listed in mesh["seat_tail"].
"""

import json

import numpy as np
from mathutils import Vector

MARK = "seat_tail"
LINE = "tail_line"
SEAT_TOP = 0.45
SINK = 0.004                   # metres its underside goes into the seat
SIDE = 0.21                    # half the seat's width
OUT = 0.07                     # metres it passes outside the seat's side edge
BACK = 0.155                   # behind the chair's middle, at most: the backrest's face is 0.17 behind it
FLOOR_GAP = 0.004


def _curve(corners, steps=24):
    """Points along a smooth line through the corners (Catmull-Rom)."""
    ends = [corners[0] * 2 - corners[1], *corners, corners[-1] * 2 - corners[-2]]
    out = []
    for a, b, c, d in zip(ends, ends[1:], ends[2:], ends[3:]):
        for i in range(steps):
            u = i / steps
            out.append(0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    out.append(corners[-1])
    return out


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


def _frames(points):
    """(tangent, up) at every point of a polyline, the up carried along without twisting."""
    out, up = [], Vector((0.0, 0.0, 1.0))
    for k, point in enumerate(points):
        tangent = (points[min(k + 1, len(points) - 1)] - points[max(k - 1, 0)]).normalized()
        if out:
            up = out[-1][0].rotation_difference(tangent) @ up
        up = (up - tangent * up.dot(tangent)).normalized()
        out.append((tangent, up))
    return out


def _new_line(old, radius, depth, chair_y):
    """The swung tail's middle line (world): as long as the old one, through fixed corners beside the seat."""
    root = old[0]
    y = chair_y + BACK - radius[2]       # as far back as the backrest lets it: hanging arms stay in front of it, standing
    on = SEAT_TOP + depth[2] - SINK
    low = radius[-3] + FLOOR_GAP
    far = SIDE + OUT + radius[3]
    corners = [root, Vector((0.10, y, max(on, root.z - 0.02))), Vector((SIDE, y, on + 0.01)), Vector((far, y, SEAT_TOP - 0.01)),
               Vector((far + 0.07, y - 0.01, 0.20)), Vector((far + 0.09, y - 0.09, low)), Vector((far + 0.06, y - 0.30, low)),
               Vector((far - 0.02, y - 0.55, low)), Vector((far - 0.10, y - 0.80, low))]
    return _curve(corners)


def move(rig, rest, world, tail, chair):
    """How each vertex of the tail has to move (world metres) from where the sitting rig has it: rest and world are all vertices at rest (rig space)
    and posed (world), tail says which are the tail's; chair: how far ahead of the root the chair's middle is."""
    rows = json.loads(rig[LINE])
    pelvis = rig.pose.bones["pelvis"]
    carry = rig.matrix_world @ pelvis.matrix @ pelvis.bone.matrix_local.inverted()
    scale = rig.scale.x
    rest_line = [Vector((0.0, y, z)) for y, z, _rx, _rz in rows]
    old = [carry @ p for p in rest_line]
    old_len = _along(old)
    new = _new_line(old, [rx * scale for _y, _z, rx, _rz in rows], [rz * scale for _y, _z, _rx, rz in rows], -chair)
    new_len = _along(new)
    old_frames = _frames(old)
    resampled = [_at(new, new_len, s) for s in old_len]
    new_frames = _frames(resampled)
    segments = [(a, b - a) for a, b in zip(rest_line, rest_line[1:])]
    out = np.zeros_like(world)
    for i in np.flatnonzero(tail):
        p = Vector(rest[i][:3])
        best = None
        for k, (a, way) in enumerate(segments):
            u = (p - a).dot(way) / way.length_squared
            low, high = (-10.0 if k == 0 else 0.0), (10.0 if k == len(segments) - 1 else 1.0)
            u = min(high, max(low, u))
            off = (p - a - way * u).length
            if best is None or off < best[0]:
                best = off, k, u
        _off, k, u = best
        s = old_len[k] + (old_len[k + 1] - old_len[k]) * u
        here = Vector(world[i])
        got = []
        for frames, at, index in ((old_frames, _at(old, old_len, s), None), (new_frames, _at(new, new_len, s), None)):
            tangent = frames[k][0].lerp(frames[k + 1][0], min(1.0, max(0.0, u))).normalized()
            up = frames[k][1].lerp(frames[k + 1][1], min(1.0, max(0.0, u)))
            up = (up - tangent * up.dot(tangent)).normalized()
            got.append((at, tangent, up, tangent.cross(up)))
        (at0, t0, u0, s0), (at1, t1, u1, s1) = got
        d = here - at0
        there = at1 + t1 * d.dot(t0) + u1 * d.dot(u0) + s1 * d.dot(s0)
        there.z = max(there.z, FLOOR_GAP)
        out[i] = there - here
    return out
