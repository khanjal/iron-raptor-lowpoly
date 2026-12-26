"""A Shadow's loose strips, sitting. Each is a surface of its own, held at one end: pressed flat like a cape it shrank to a stub or thinned to a line,
so where it would go through the chair it is turned whole about its root instead, the least way that clears the seat, the backrest and the body,
and keeps its length and width.
"""

import math

import numpy as np
from mathutils import Matrix

import clip_kit
import gp_seat

YAWS = range(0, 131, 10)              # degrees a strip may turn from the back toward the side
PITCHES = range(-40, 121, 10)         # degrees its end may rise (or, below none, drop)
ROOT_IN = 0.07                        # metres of its root that may be in the body
IN_BODY = 0.015                       # metres the rest of it may be


def _spread(faces, world, steps=5):
    """Points all over triangles, not at their corners alone: a long strip can pass through a backrest between two of them."""
    a, b, c = (world[faces[:, k]] for k in range(3))
    return np.concatenate([a + (b - a) * i / steps + (c - a) * j / steps for i in range(steps + 1) for j in range(steps + 1 - i)])


def strips(rig):
    """The vertex numbers (over all the rig's meshes in turn) of each loose surface that is cloth that hangs or trails from end to end."""
    found, start = [], 0
    for obj in clip_kit._meshes(rig):
        marked = set(obj.get(gp_seat.TRAILS, ())) | set(obj.get(gp_seat.HEMS, ()))
        near = {i: set() for i in range(len(obj.data.vertices))}
        for edge in obj.data.edges:
            a, b = edge.vertices
            near[a].add(b)
            near[b].add(a)
        seen = set()
        for first in sorted(marked):
            if first in seen:
                continue
            group, todo = {first}, [first]
            while todo:
                for j in near[todo.pop()] - group:
                    group.add(j)
                    todo.append(j)
            seen |= group
            if group <= marked:
                found.append(np.array(sorted(group)) + start)
        start += len(obj.data.vertices)
    return found


def _in_chair(points, chair):
    """How many of the points (world) are in the seat or behind the backrest's face."""
    height, ahead, out = points[:, 2], -points[:, 1], np.abs(points[:, 0])
    seat = (height < gp_seat.SEAT_TOP + 0.004) & (out < gp_seat.SEAT_HALF + 0.01) & (ahead > chair + gp_seat.SEAT_BACK - 0.02) & (ahead < chair + gp_seat.SEAT_FRONT)
    back = (ahead < chair - gp_seat.BACKREST_FACE + 0.006) & (height < gp_seat.BACK_TOP + 0.02) & (out < gp_seat.SEAT_HALF + 0.03)
    return int((seat | back).sum())


def turned(rig, body, world, chair, move):
    """Set `move` (world metres a vertex; world: the seated places) for every strip, and return which vertices are a strip's."""
    mine = np.zeros(len(world), dtype=bool)
    found = strips(rig)
    for group in found:
        mine[group] = True
    trunk = world[body.faces[~mine[body.faces].any(axis=1) & body.face_of("pelvis", "spine")]]
    others = world[~mine]
    angles = []
    for yaw in YAWS:
        for pitch in PITCHES:
            angles.append((yaw, pitch))
    for group in found:
        points = world[group]
        away = np.array([np.sqrt(((others - p) ** 2).sum(axis=1).min()) for p in points])
        pivot = points[np.argsort(away)[:4]].mean(axis=0)
        side = 1.0 if points[:, 0].mean() >= 0 else -1.0
        move[group] = 0.0
        faces = body.faces[np.isin(body.faces, group).all(axis=1)]
        spread = _spread(faces, world)
        if not _in_chair(spread, chair):
            continue
        turns = []
        for yaw, pitch in angles:
            turn = Matrix.Rotation(math.radians(-side * yaw), 3, "Z") @ Matrix.Rotation(math.radians(pitch), 3, "X")
            turns.append((0.6 * yaw + abs(pitch), yaw, pitch, np.array(turn)))     # out to the side sooner than standing up
        best = None
        for _cost, _yaw, _pitch, turn in sorted(turns, key=lambda t: t[:3]):
            there = (points - pivot) @ turn.T + pivot
            over = (spread - pivot) @ turn.T + pivot
            bad = _in_chair(over, chair)
            if not bad:
                free = over[np.sqrt(((over - pivot) ** 2).sum(axis=1)) > ROOT_IN]
                bad = int(gp_seat.buried(free, trunk) > IN_BODY)
            if best is None or bad < best[0]:
                best = bad, there
            if not bad:
                break
        move[group] = best[1] - points
    return mine
