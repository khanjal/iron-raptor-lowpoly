"""A Shadow's loose strips, sitting. Each is a surface of its own, held at one end: pressed flat like a cape it shrank to a stub or thinned to a line,
so where it would go through the chair it is turned whole about its root instead, the least way that clears the seat, the backrest and the body,
and keeps its length and width. One that hangs from the trunk standing hangs sitting too: out from its root, past the side of the chair, and down.
"""

import functools
import itertools
import math

import numpy as np
from mathutils import Matrix, Vector

import clip_kit
import gp_seat

YAWS = range(0, 131, 10)              # degrees a strip may turn from the back toward the side
PITCHES = range(-40, 121, 10)         # degrees its end may rise (or, below none, drop)
ROOT_IN = 0.07                        # metres of its root that may be in the body
IN_BODY = 0.015                       # metres the rest of it may be
BACKREST_LOW = 0.585                  # metres the backrest's lower edge is over the floor, or a little less: under it is open
HANG = "seat_hang"                    # a mesh's list of strips that are no trailing cloth or hem but hang too: from the arms
RING = 4                              # vertices a ring of a strip has (fresh_people.strip)
HANGING, HANGING_SEATED = 46.0, 40.0  # degrees from straight down: what counts as hanging at rest, and the most such a strip is from it sitting
HANGING_FREE = 30.0                   # ... of one with nothing under it
SWUNG = 28.0                          # degrees from straight down (ring to ring) past which a strip that should hang is hung again
CHORD = 0.93                          # of its length from end to end that a bent strip keeps
WIDE = {"GP_Shadow_06": 0.06}         # metres past the seat's side its sleeve strips keep, sitting: nearer, one catches the front corner on the way down
KEPT = 0.93                           # ... and of its length and area half-way there: the shape comes in evenly, so a strip turned far shrinks on the way


def _spread(faces, world, steps=5):
    """Points all over triangles, not at their corners alone: a long strip can pass through a backrest between two of them."""
    a, b, c = (world[faces[:, k]] for k in range(3))
    return np.concatenate([a + (b - a) * i / steps + (c - a) * j / steps for i in range(steps + 1) for j in range(steps + 1 - i)])


def _loose(obj):
    """The vertex numbers of each surface of a mesh that is loose cloth from end to end."""
    marked = set(obj.get(gp_seat.TRAILS, ())) | set(obj.get(gp_seat.HEMS, ())) | set(obj.get(HANG, ()))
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
            yield np.array(sorted(group))


def strips(rig):
    """The vertex numbers (over all the rig's meshes in turn) of each loose surface that hangs or trails from end to end."""
    found, start = [], 0
    for obj in clip_kit._meshes(rig):
        found += [group + start for group in _loose(obj)]
        start += len(obj.data.vertices)
    return found


def _in_chair(points, chair, wide=0.01):
    """How many of the points (world) are in the seat or behind the backrest's face."""
    height, ahead, out = points[:, 2], -points[:, 1], np.abs(points[:, 0])
    seat = (height < gp_seat.SEAT_TOP + 0.004) & (out < gp_seat.SEAT_HALF + wide) & (ahead > chair + gp_seat.SEAT_BACK - 0.02) & (ahead < chair + gp_seat.SEAT_FRONT)
    back = (ahead < chair - gp_seat.BACKREST_FACE + 0.006) & (height > BACKREST_LOW) & (height < gp_seat.BACK_TOP + 0.02) & (out < gp_seat.SEAT_HALF + 0.03)
    return int((seat | back).sum())


def _keeper(rig, body, group, faces, points):
    """Whether a strip keeps its length and area half-way from as modelled to `there` (its vertices' seated places, now at `points`; faces: its own
    numbers). The shape key moves each point straight, in rest space."""
    skin = body.skin
    mats = np.array([*[np.array(rig.pose.bones[n].matrix @ inv) for n, inv in zip(skin.names, skin.rest_inv)], np.eye(4)])
    back = np.linalg.inv(np.einsum("nkij,nk->nij", mats[skin.index[group]], skin.weight[group])[:, :3, :3])
    own = np.linalg.inv(np.array(rig.matrix_world)[:3, :3]).T
    rest = body.rest[group, :3]
    apart = ((rest[:, None] - rest[None]) ** 2).sum(axis=2)
    a, b = np.unravel_index(apart.argmax(), apart.shape)

    def size(at):
        i, j, k = (at[faces[:, n]] for n in range(3))
        return np.linalg.norm(at[a] - at[b]), np.linalg.norm(np.cross(j - i, k - i), axis=1).sum()

    whole = size(rest)

    def keeps(there):
        half = rest + 0.5 * np.einsum("nij,nj->ni", back, (there - points) @ own)
        return all(now >= KEPT * was for now, was in zip(size(half), whole))

    return keeps


def _ways():
    """The turns a strip is tried with, the least first: (cost, yaw, pitch), out to the side sooner than standing up."""
    return sorted((0.6 * yaw + abs(pitch), yaw, pitch) for yaw in YAWS for pitch in PITCHES)


def _clearest(points, spread, pivot, side, chair, trunk, keeps, wide):
    """The strip's points turned about its root the first way that clears the chair and the body, or else the way that is least in the chair."""
    best = None
    for _cost, yaw, pitch in _ways():
        turn = np.array(Matrix.Rotation(math.radians(-side * yaw), 3, "Z") @ Matrix.Rotation(math.radians(pitch), 3, "X"))
        there = (points - pivot) @ turn.T + pivot
        if not keeps(there):
            continue
        over = (spread - pivot) @ turn.T + pivot
        bad = _in_chair(over, chair, wide)
        if not bad:
            free = over[np.sqrt(((over - pivot) ** 2).sum(axis=1)) > ROOT_IN]
            bad = int(gp_seat.buried(free, trunk) > IN_BODY)
        if best is None or bad < best[0]:
            best = bad, there
        if not bad:
            break
    return points if best is None else best[1]


def _hangs(body, group):
    """Whether a strip (its vertices in the order it was lofted: ring by ring from its root) hangs as one stands: at rest it points down, or, on an arm
    (straight out at rest), along the arm to the hand."""
    if len(group) % RING:
        return False
    points = body.rest[group, :3]
    way = points[-RING:].mean(axis=0) - points[:RING].mean(axis=0)
    bone = body.skin.names[body.skin.dominant[group[0]]]
    if bone.startswith(("upperarm", "lowerarm")):
        way = np.array((0.0, way[1], -math.copysign(1.0, points[:, 0].mean()) * way[0]))
    return _from_down(way) <= HANGING


def _from_down(way):
    """Degrees a direction is from straight down."""
    return math.degrees(math.acos(float(np.clip(-way[2] / np.linalg.norm(way), -1.0, 1.0))))


def _bent(points, ways):
    """The strip with each third of its length pointing its way, each ring turned with it: as long and as wide as it was."""
    rings = points.reshape(-1, RING, 3)
    old = rings.mean(axis=1)
    new = [old[0]]
    lengths = np.linalg.norm(np.diff(old, axis=0), axis=1)
    for k, length in enumerate(lengths):
        new.append(new[-1] + length * ways[min(2, 3 * k // len(lengths))])
    new = np.array(new)
    out = []
    for k, ring in enumerate(rings):
        a, b = max(k - 1, 0), min(k + 1, len(rings) - 1)
        turn = np.array(Vector(old[b] - old[a]).rotation_difference(Vector(new[b] - new[a])).to_matrix())
        out.append((ring - old[k]) @ turn.T + new[k])
    return np.concatenate(out)


@functools.lru_cache(maxsize=None)
def _drapes(side):
    """The ways a hanging strip is tried in, the plainest first, each three directions: out from the root, then down. The first may lean further back
    than the rest, to take a strip low on the back past the rear of the seat, under the backrest."""
    found = []
    for out, then, end, first, back in itertools.product(range(0, 71, 10), range(0, 61, 10), range(0, 31, 10), range(-20, 71, 10), range(-20, 31, 10)):
        ways = []
        for tilt, lean in ((out, first), (then, back), (end, back)):
            a, b = math.radians(tilt), math.radians(lean)
            ways.append(np.array((side * math.sin(a), math.cos(a) * math.sin(b), -math.cos(a) * math.cos(b))))
        found.append((out + 2 * (then + end) + abs(first) + 2 * abs(back), (out, then, end, first, back), ways))
    return [ways for _cost, _key, ways in sorted(found, key=lambda f: f[:2])]


def _draped(points, faces, side, chair, body_faces, most, keeps, wide):
    """A strip that hangs standing, hanging beside or behind the sitter: over the side from its root and down, clear of the chair, the body and the
    arms, or else the way that is least in them. faces: its triangles, by its own vertex numbers."""
    long = np.linalg.norm(points[-RING:].mean(axis=0) - points[:RING].mean(axis=0))
    best = None
    for ways in _drapes(side):
        there = _bent(points, ways)
        way = there[-RING:].mean(axis=0) - there[:RING].mean(axis=0)
        if _from_down(way) > most or np.linalg.norm(way) < CHORD * long or not keeps(there):
            continue
        spread = _spread(faces, there)
        bad = _in_chair(spread, chair, wide) + int((spread[:, 2] < 0.005).sum())        # nor through the floor
        if not bad:
            free = spread[np.linalg.norm(spread - there[:RING].mean(axis=0), axis=1) > ROOT_IN]
            bad = int(gp_seat.buried(free, body_faces) > IN_BODY)
        if best is None or bad < best[0]:
            best = bad, there
        if not bad:
            break
    return None if best is None else best[1]


def _side(points):
    """Which side of the sitter (1 or -1) a strip goes out to: its own, or for two down the middle of the back one each way."""
    middle = points[:, 0].mean()
    if abs(middle) > 0.01:
        return math.copysign(1.0, middle)
    return 1.0 if np.linalg.norm(points[-RING:].mean(axis=0) - points[:RING].mean(axis=0)) > 0.4 else -1.0


def _sitting(rig, body, world, group, chair, around):
    """Where one strip's vertices go, sitting. world: every vertex's seated place; around: the triangles of the body."""
    points = world[group]
    faces = body.faces[np.isin(body.faces, group).all(axis=1)]
    spread = _spread(faces, world)
    keeps = _keeper(rig, body, group, np.searchsorted(group, faces), points)
    if not body.skin.names[body.skin.dominant[group[0]]].startswith(("upperarm", "lowerarm")):
        keeps = lambda _there: True     # the trunk's and legs' must get past the seat and the backrest, however far that turns them (NOTES.md)
    wide = 0.01
    if body.skin.names[body.skin.dominant[group[0]]].startswith(("upperarm", "lowerarm")):
        wide = next((w for pid, w in WIDE.items() if rig.name.startswith(pid)), wide)
    on_leg = body.skin.names[body.skin.dominant[group[0]]].startswith("thigh")   # a flame on a thigh has the seat right under it
    if _hangs(body, group) and not on_leg:
        way = points[-RING:].mean(axis=0) - points[:RING].mean(axis=0)
        if _in_chair(spread, chair, wide) or _from_down(way) > SWUNG:
            waist = body.skin.names[body.skin.dominant[group[0]]] == "pelvis"       # the seat is under it
            hung = _draped(points, np.searchsorted(group, faces), _side(points), chair, around, HANGING_SEATED if waist else HANGING_FREE, keeps, wide)
            if hung is not None:
                return hung
        else:
            return points
    if not _in_chair(spread, chair, wide):
        return points
    others = world[~np.isin(np.arange(len(world)), group)]
    away = np.array([np.sqrt(((others - p) ** 2).sum(axis=1).min()) for p in points])
    pivot = points[np.argsort(away)[:4]].mean(axis=0)                  # its root: what is nearest the rest of the model
    trunk = world[body.faces[~np.isin(body.faces, group).any(axis=1) & body.face_of("pelvis", "spine")]]
    return _clearest(points, spread, pivot, _side(points), chair, trunk, keeps, wide)


def turned(rig, body, world, chair, move, arms=False):
    """Set `move` (world metres a vertex; world: the seated places) for the strips of the trunk and legs, or (arms) of the arms, and return which
    vertices are any strip's. The arms' are done last, when they rest where they will."""
    mine = np.zeros(len(world), dtype=bool)
    found = strips(rig)
    for group in found:
        mine[group] = True
    around = world[body.faces[~mine[body.faces].any(axis=1) & body.face_of("pelvis", "spine", "thigh", "calf", "upperarm", "lowerarm")]]
    for group in found:
        if body.skin.names[body.skin.dominant[group[0]]].startswith(("upperarm", "lowerarm")) == arms:
            move[group] = _sitting(rig, body, world, group, chair, around) - world[group]
    return mine
