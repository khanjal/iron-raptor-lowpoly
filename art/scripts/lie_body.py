"""A person's body as plain numbers, for solving where it touches a bed (lie_sleep.py, lie_moves.py): bones, skin and what of it is where in a pose, without
Blender's scene, so that a pose costs a few milliseconds and thousands of them can be tried. (The hands' shapes come from kit_hands.py, whose vectors are
Blender's `mathutils`: it runs in Blender's Python.)

Everything is in the world's metres, Blender's axes: +x the person's left, -y ahead, z up. A pose is a turn per bone, from rest, carried by its parent
(`turns`, 3x3 about the axes as at rest), where the hips are, and how far a few bones slide. `Posed` has it worked out: how each bone is turned (`turned`)
and where it starts (`heads`)."""

import math

import numpy as np

import kit_hands

DIGITS = kit_hands.DIGITS
SIDES = (("l", 1), ("r", -1))
RAY_CHUNK = 3000
TWO_WALLS = .25                 # the part of a piece of clothing that faces inward from which it has an inner wall
LYING = "Lying"                 # the shape key of a skirt as it lies on a sleeper (lie_skirt.py), and among the slides of a pose its share
DRAWN = "Drawn"                 # the same for hanging cloth while the knees are drawn up (lie_cloth.py)


def rot(axis, degrees):
    """The turn about an axis (a name or a direction)."""
    if isinstance(axis, str):
        axis = np.eye(3)["xyz".index(axis)]
    x, y, z = np.asarray(axis, float) / np.linalg.norm(axis)
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    k = np.array(((0, -z, y), (z, 0, -x), (-y, x, 0)))
    return np.eye(3) * c + s * k + (1 - c) * np.outer((x, y, z), (x, y, z))


def unit(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def across(v, line):
    """The part of v square to a line, as a direction."""
    return unit(v - line * (v * line).sum(axis=-1, keepdims=True))


def frame(along, side):
    """Turns with their first column along, the second as near `side` as that allows (each may be a stack)."""
    along = unit(along)
    side = across(side, along)
    return np.stack((along, side, np.cross(along, side)), axis=-1)


def quat(m):
    """(w, x, y, z) of a turn."""
    m = np.asarray(m)
    q = np.array((1 + m[0, 0] + m[1, 1] + m[2, 2], 1 + m[0, 0] - m[1, 1] - m[2, 2], 1 - m[0, 0] + m[1, 1] - m[2, 2], 1 - m[0, 0] - m[1, 1] + m[2, 2]))
    k = int(q.argmax())
    big = math.sqrt(max(q[k], 1e-12)) / 2
    out = np.array(((m[2, 1] - m[1, 2]), (m[0, 2] - m[2, 0]), (m[1, 0] - m[0, 1])))
    if k == 0:
        return np.array((big, *(out / (4 * big))))
    i, j, n = ((1, 2, 3), (2, 3, 1), (3, 1, 2))[k - 1]
    found = np.zeros(4)
    found[0], found[i] = out[k - 1] / (4 * big), big
    found[j] = (m[j - 1, i - 1] + m[i - 1, j - 1]) / (4 * big)
    found[n] = (m[n - 1, i - 1] + m[i - 1, n - 1]) / (4 * big)
    return found


def matrix(q):
    w, x, y, z = np.asarray(q, float) / np.linalg.norm(q)
    return np.array(((1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)), (2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)),
                     (2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y))))


def mix(a, b, share):
    """The turn `share` of the way from a to b, the short way."""
    p, q = quat(a), quat(b)
    if p @ q < 0:
        q = -q
    angle = math.acos(min(1.0, p @ q))
    if angle < 1e-6:
        return np.array(b if share >= 1 else a)
    return matrix((math.sin((1 - share) * angle) * p + math.sin(share * angle) * q) / math.sin(angle))


def between(a, b):
    """The shortest turn from one direction to another."""
    axis = np.cross(a, b)
    size = np.linalg.norm(axis)
    return np.eye(3) if size < 1e-9 else rot(axis, math.degrees(math.atan2(size, a @ b)))


def about(line, turn):
    """What of a turn is about a line."""
    q, along = quat(turn), unit(line)
    part = np.array((q[0], *(along * (q[1:] @ along))))
    size = np.linalg.norm(part)
    return np.eye(3) if size < 1e-6 else matrix(part / size)


class Posed:
    """A body in one pose; lying: how much of its lying shape a skirt has."""

    def __init__(self, turned, heads, lying=0.0, drawn=0.0):
        self.turned, self.heads, self.lying, self.drawn = turned, heads, lying, drawn


class Body:
    """names, parents (numbers, -1 for none), heads: the bones in an order where a parent comes first; points, index, weight: the skin; faces with the
    number of the mesh (outfit) each is of; worn: the bones that move a hat or a tail of hair; skirt: the rings of a skirt, whose lying shape (`settled`) lie_skirt.py works out."""

    def __init__(self, names, parents, heads, points, index, weight, faces, mesh_faces, worn=(), skirt=None):
        self.names, self.parents, self.heads = list(names), list(parents), np.asarray(heads, float)
        self.number = {name: i for i, name in enumerate(self.names)}
        self.points, self.index, self.weight, self.faces, self.mesh_faces = points, index, weight, faces, mesh_faces
        lead = [self.names[i] if i < len(self.names) else "" for i in index[np.arange(len(index)), weight.argmax(axis=1)]]
        self.lead = np.array([{"HeadTuck": "Head", "BrimTuck": "Head", "TailTuck": "spine_03"}.get(name, name) for name in lead])
        self.worn = np.array([name in worn for name in lead])
        self.mesh = np.zeros(len(points), dtype=int)
        self.mesh[faces.ravel()] = mesh_faces.repeat(3)
        self.meshes = range(int(mesh_faces.max()) + 1)
        self.masks = {}
        self.skirt, self.settled, self.drawn = skirt, None, None
        self.cloth = np.isin(np.arange(len(points)), list(skirt["tags"]) if skirt else [])
        self.hair = np.zeros(len(points), dtype=bool)           # hair and cloth that nothing rests on: they give way (mark_loose, lie_cloth.py)
        self.loose = self.hair.copy()
        self.upright = points
        self.keeps_out = False                                  # whether the upper arm, too, is kept out of the ribs (gp_lie.py)

    def mark_loose(self, hair, cloth, upright):
        """Which points are hair and which hanging cloth, and where all of them are when not pressed for sitting."""
        ids = np.arange(len(self.points))
        self.hair = np.isin(ids, list(hair))
        loose_cloth = np.isin(ids, list(cloth))
        self.loose, self.cloth, self.upright = self.hair | loose_cloth, self.cloth | loose_cloth, upright

    def middle_y(self, numbers):
        """The middle, front to back, of the body at rest at the height of each of some points."""
        solid = ~self.loose & self.of("pelvis", "spine", "thigh", "calf")
        z, y = self.upright[solid, 2], self.upright[solid, 1]
        steps = np.arange(z.min(), z.max() + .05, .05)
        middles = [(y[np.abs(z - at) < .06].max() + y[np.abs(z - at) < .06].min()) / 2 if (np.abs(z - at) < .06).any() else float("nan") for at in steps]
        good = ~np.isnan(middles)
        return np.interp(self.upright[numbers, 2], steps[good], np.asarray(middles)[good])

    def of(self, *starts):
        """Which points are led by a bone whose name starts so."""
        if starts not in self.masks:
            self.masks[starts] = np.array([name.startswith(starts) for name in self.lead])
        return self.masks[starts]

    def faces_of(self, mesh, *starts):
        """The faces of one outfit whose corners are all led so, of the body itself: not of hair or hanging cloth."""
        key = (mesh, starts, "faces")
        if key not in self.masks:
            self.masks[key] = self.faces[(self.mesh_faces == mesh) & (self.of(*starts) & ~self.loose)[self.faces].all(axis=1)]
        return self.masks[key]

    def worn_on(self, mesh=0):
        """[faces] of each closed or tube-like piece of trunk, trousers, skirt, apron or coat of an outfit, whatever bones its corners follow: only the outside
        of a piece that has two walls, for what is under a skirt is under its outside."""
        key = (mesh, "pieces")
        if key not in self.masks:
            faces = self.faces[self.mesh_faces == mesh]
            keep = [piece for piece in pieces(self.points, faces) if len(piece) >= 8 and self.of("pelvis", "spine", "thigh")[piece].any()
                    and not self.of("lowerarm", "hand", "Head")[piece].any()]
            self.masks[key] = [outside(self.points, piece) for piece in keep]
        return self.masks[key]

    def pose(self, turns, hips, slides=None):
        """turns: {bone: 3x3}, the rest unturned; hips: where the pelvis starts; slides: {bone: metres, along the axes as at rest}."""
        turned, heads = np.zeros((len(self.names), 3, 3)), np.zeros((len(self.names), 3))
        for i, (name, parent) in enumerate(zip(self.names, self.parents)):
            own = turns.get(name)
            carried = turned[parent] if parent >= 0 else np.eye(3)
            turned[i] = carried if own is None else carried @ own
            if name == "pelvis":
                heads[i] = hips
            elif parent >= 0:
                away = self.heads[i] - self.heads[parent]
                if slides and name in slides:
                    away = away + slides[name]
                heads[i] = heads[parent] + carried @ away
            else:
                heads[i] = self.heads[i]
        lying, drawn = (float(slides[name][0]) if slides and name in slides else 0.0 for name in (LYING, DRAWN))
        return Posed(turned, heads, lying, drawn)

    def skin(self, posed, which=None, away=0.0):
        """Where the points (or some of them) are; away: how far each is moved at rest, on top of its lying shape."""
        index, weight, points = (self.index, self.weight, self.points) if which is None else (self.index[which], self.weight[which], self.points[which])
        if posed.lying and self.settled is not None:
            points = points + posed.lying * (self.settled if which is None else self.settled[which])
        if posed.drawn and self.drawn is not None:
            points = points + posed.drawn * (self.drawn if which is None else self.drawn[which])
        points = points + away
        turned = np.concatenate((posed.turned, np.eye(3)[None]))
        moved = np.concatenate((posed.heads - np.einsum("bij,bj->bi", posed.turned, self.heads), np.zeros((1, 3))))
        return np.einsum("nkij,nj,nk->ni", turned[index], points, weight) + np.einsum("nki,nk->ni", moved[index], weight)

    def head_of(self, posed, name):
        return posed.heads[self.number[name]]

    def turn_of(self, posed, name):
        return posed.turned[self.number[name]]

    def length(self, a, b):
        return float(np.linalg.norm(self.heads[self.number[b]] - self.heads[self.number[a]]))


# ----------------------------------------------------------------------------------------------------------------- limbs

class Limb:
    """An arm or a leg: two bones and an end, its middle joint a hinge that bends to the side `hinge` at rest."""

    def __init__(self, body, upper, lower, end, hinge):
        self.names = (upper, lower, end)
        self.top, self.mid, self.end = (body.heads[body.number[n]] for n in self.names)
        self.parent = body.names[body.parents[body.number[upper]]]
        self.a, self.b = np.linalg.norm(self.mid - self.top), np.linalg.norm(self.end - self.mid)
        self.rest = [frame(v, np.asarray(hinge, float)) for v in (self.mid - self.top, self.end - self.mid)]

    def solve(self, top, goal, side):
        """(turn of the upper bone, of the lower, where the middle joint and the end come) for an end at `goal` and the middle joint bent toward `side`;
        each may be a stack."""
        reach = goal - top
        far = np.linalg.norm(reach, axis=-1, keepdims=True)
        line = reach / np.maximum(far, 1e-9)
        far = np.clip(far, abs(self.a - self.b) * 1.02 + 1e-4, (self.a + self.b) * .9985)
        side = across(side, line)
        cos = np.clip((self.a ** 2 + far ** 2 - self.b ** 2) / (2 * self.a * far), -1, 1)
        mid = top + (line * cos + side * np.sqrt(1 - cos ** 2)) * self.a
        end = top + line * far
        upper, lower = frame(mid - top, side), frame(end - mid, side)
        return upper @ self.rest[0].T, lower @ self.rest[1].T, mid, end

    def side_of(self, top, mid, end):
        """The way the middle joint of a posed limb points off the line from top to end."""
        return across(mid - top, unit(end - top))


# ----------------------------------------------------------------------------------------------------------------- fingers

def digit_bones(side):
    return [f"{digit}_0{k}_{side}" for digit in DIGITS for k in (1, 2, 3)]


def _segment(sgn, curl, spread):
    way = kit_hands.aim(curl, spread)
    return np.array((sgn * way.x, way.y, way.z))


SPREADS = {"index": -4.0, "middle": -1.5, "ring": 3.0, "pinky": 8.0}


def digit_turns(digit, sgn, ways):
    """{bone: turn} of one digit whose three segments point `ways` (directions with the hand as at rest)."""
    points, bones = kit_hands.joints(digit, sgn)
    points = [np.array(p) for p in points]
    out, reached = {}, np.eye(3)
    for start, end, way, bone in zip(points, points[1:], ways, bones):
        turned = between(unit(end - start), unit(way))
        out[bone] = reached.T @ turned
        reached = turned
    return out


def finger_turns(digit, sgn, curls):
    """{bone: turn} of a finger curled so many degrees down from straight at each segment."""
    return digit_turns(digit, sgn, [_segment(sgn, c, SPREADS[digit]) for c in curls])


def thumb_turns(sgn, root, end):
    """{bone: turn} of a thumb lying beside the hand, its root and the rest of it so many degrees below the palm's plane."""
    ways = [np.array((sgn * .80 * math.cos(math.radians(low)), -.60 * math.cos(math.radians(low)), -math.sin(math.radians(low)))) for low in (root, end, end * 1.1)]
    return digit_turns("thumb", sgn, ways)


CURLS = np.arange(75.0, -31.0, -3.0)          # how far a finger's segment may point down, the most first
ROOTS, LOWS = np.arange(18.0, -43.0, -3.0), np.arange(42.0, -43.0, -3.0)      # and a thumb's root and end


class _Fingers:
    """The digits of one hand (turned `hand`, its joint at `wrist`) over what is under it: height(points) is how high that is."""

    def __init__(self, body, side, hand, wrist, height):
        self.body, self.hand, self.wrist, self.height = body, hand, wrist, height
        self.base = body.number[f"hand_{side}"]
        self.turned, self.heads = np.zeros((len(body.names), 3, 3)), np.zeros((len(body.names), 3))
        self.turned[:], self.heads[:] = hand, wrist
        self.own = {digit: [body.number[f"{digit}_0{k}_{side}"] for k in (1, 2, 3)] for digit in DIGITS}
        self.whole = {}
        for digit in DIGITS:
            root = (body.index == self.own[digit][0]) * body.weight
            self.whole[digit] = body.of(*[f"{digit}_0{k}_{side}" for k in (1, 2, 3)]) & (body.mesh == 0) & (root.sum(axis=1) < .95)

    def lowest(self, turns, digit, mine=None):
        """How far over what is under it the lowest of a digit is (its root, inside the palm, does not count)."""
        body, turned, heads = self.body, self.turned, self.heads
        parent, reached = self.base, self.hand
        for i in self.own[digit]:
            heads[i] = (self.wrist if parent == self.base else heads[parent]) + reached @ (body.heads[i] - body.heads[parent])
            reached = reached @ turns[body.names[i]]
            turned[i], parent = reached, i
        points = body.skin(Posed(turned, heads), self.whole[digit] if mine is None else mine)
        return float((points[:, 2] - self.height(points)).min())

    def curled(self, digit, sgn, into, most):
        """The curl of each joint of a finger let down until each segment lies on something."""
        curls = [0.0, 0.0, 0.0]
        for k in range(3):
            before = curls[k - 1] if k else 0.0
            for curl in (c for c in CURLS if before - 12.0 <= c <= before + most[k]):
                if self.lowest(finger_turns(digit, sgn, curls[:k] + [curl] * (3 - k)), digit) >= -into:
                    break
            curls[k:] = [curl] * (3 - k)
        return curls


def drape(body, side, sgn, hand, wrist, height, into, most=(26.0, 34.0, 38.0)):
    """{bone: turn} of the digits of a hand (turned `hand`, its joint at `wrist`) let down until each segment lies on what is under it. height(points) is
    how high that is under each point; into: how far a segment may sink; most: how far each joint of a finger curls where nothing is under it."""
    fingers = _Fingers(body, side, hand, wrist, height)
    out = {}
    for digit in DIGITS[1:]:
        out.update(finger_turns(digit, sgn, fingers.curled(digit, sgn, into, most)))
    knuckle = fingers.whole["thumb"] & ((body.index == fingers.own["thumb"][0]) * body.weight).sum(axis=1).astype(bool)
    root = next((root for root in ROOTS if fingers.lowest(thumb_turns(sgn, root, root), "thumb", knuckle) >= -into), ROOTS[-1])
    turns = next((turns for turns in (thumb_turns(sgn, root, low) for low in LOWS if abs(low - root) < 32) if fingers.lowest(turns, "thumb") >= -into),
                 thumb_turns(sgn, root, root))
    out.update(turns)
    return out


# ----------------------------------------------------------------------------------------------------------------- what is in or on what

def under(points, triangles):
    """The height of the highest triangle straight over or under each point (-inf where there is none)."""
    out = np.full(len(points), -np.inf)
    if not len(points):
        return out
    low, high = points[:, :2].min(axis=0), points[:, :2].max(axis=0)
    xy = triangles[:, :, :2]
    triangles = triangles[((xy.max(axis=1) >= low) & (xy.min(axis=1) <= high)).all(axis=1)]
    a, b, c = triangles[:, 0], triangles[:, 1], triangles[:, 2]
    det = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1])
    keep = np.abs(det) > 1e-10
    a, b, c, det = a[keep], b[keep], c[keep], det[keep]
    if not len(det):
        return out
    px, py = points[:, 0, None] - c[:, 0], points[:, 1, None] - c[:, 1]
    u = ((b[:, 1] - c[:, 1]) * px + (c[:, 0] - b[:, 0]) * py) / det
    v = ((c[:, 1] - a[:, 1]) * px + (a[:, 0] - c[:, 0]) * py) / det
    return np.where((u >= -1e-9) & (v >= -1e-9) & (u + v <= 1 + 1e-9), u * a[:, 2] + v * b[:, 2] + (1 - u - v) * c[:, 2], -np.inf).max(axis=1)


def _rays(points, triangles, axis):
    """How far each point's surface is, up and down one axis (inf: none that way)."""
    u, v = [k for k in range(3) if k != axis]
    low, high = points.min(axis=0), points.max(axis=0)
    near = ((triangles[:, :, u].max(axis=1) >= low[u]) & (triangles[:, :, u].min(axis=1) <= high[u])
            & (triangles[:, :, v].max(axis=1) >= low[v]) & (triangles[:, :, v].min(axis=1) <= high[v]))
    a, b, c = triangles[near, 0], triangles[near, 1], triangles[near, 2]
    det = (b[:, v] - c[:, v]) * (a[:, u] - c[:, u]) + (c[:, u] - b[:, u]) * (a[:, v] - c[:, v])
    keep = np.abs(det) > 1e-12
    a, b, c, det = a[keep], b[keep], c[keep], det[keep]
    if not len(det):
        return np.full((2, len(points)), np.inf)
    pu, pv = points[:, u, None] - c[:, u], points[:, v, None] - c[:, v]
    s = ((b[:, v] - c[:, v]) * pu + (c[:, u] - b[:, u]) * pv) / det
    t = ((c[:, v] - a[:, v]) * pu + (a[:, u] - c[:, u]) * pv) / det
    along = s * a[:, axis] + t * b[:, axis] + (1 - s - t) * c[:, axis] - points[:, axis, None]
    hit = (s >= 0) & (t >= 0) & (s + t <= 1)
    return np.stack([np.where(hit & (along * way > 0), along * way, np.inf).min(axis=1) for way in (1, -1)])


def inside(points, triangles):
    """How deep each point lies in the surface the triangles make up: 0 outside. As the tests have it: a point is inside when a ray along each of the
    six axis directions meets the surface, and its depth is the nearest of them."""
    depth = np.zeros(len(points))
    if not len(points) or not len(triangles):
        return depth
    low, high = triangles.min(axis=(0, 1)), triangles.max(axis=(0, 1))
    left = np.flatnonzero(((points > low) & (points < high)).all(axis=1))
    for start in range(0, len(left), RAY_CHUNK):
        mine = left[start:start + RAY_CHUNK]
        best = np.full(len(mine), np.inf)
        for axis in (2, 0, 1):
            open_ = np.isfinite(best) | (axis == 2)
            if not open_.any():
                break
            found = _rays(points[mine[open_]], triangles, axis)
            best[open_] = np.where(np.isfinite(found).all(axis=0), np.minimum(best[open_], found.min(axis=0)), np.inf)
            best[~open_] = np.inf
        depth[mine] = np.where(np.isfinite(best), best, 0.0)
    return depth


def pieces(points, faces):
    """The faces, by which hang together (points in one place are one)."""
    _, same = np.unique(points.round(5), axis=0, return_inverse=True)
    corners = same.reshape(-1)[faces]
    label = np.arange(int(corners.max()) + 1)
    while True:
        low = label[corners].min(axis=1)
        after = label.copy()
        np.minimum.at(after, corners.ravel(), low.repeat(3))
        if (after == label).all():
            return [faces[label[corners[:, 0]] == n] for n in np.unique(label[corners[:, 0]])]
        label = after


def outside(points, piece):
    """The faces of a piece standing at rest without those of an inner wall, where it has one."""
    a, b, c = (points[piece[:, i]] for i in range(3))
    way = np.cross(b - a, c - a)
    inner = (way * ((a + b + c) / 3 - points[np.unique(piece)].mean(axis=0)))[:, :2].sum(axis=1) < 0
    area = np.linalg.norm(way, axis=1)
    return piece[~inner] if area[inner].sum() > TWO_WALLS * area.sum() else piece


def wound(points, triangles):
    """How much of the way round each point a surface is: 1 inside a closed one, 0 outside, a little less or more by an open waist or hem."""
    a, b, c = (triangles[None, :, i] - points[:, None] for i in range(3))
    la, lb, lc = (np.linalg.norm(v, axis=2) for v in (a, b, c))
    solid = (a * np.cross(b, c)).sum(axis=2)
    return np.arctan2(solid, la * lb * lc + (a * b).sum(axis=2) * lc + (b * c).sum(axis=2) * la + (c * a).sum(axis=2) * lb).sum(axis=1) / (2 * math.pi)


def sunk(points, triangles):
    """How deep each point is in a piece of clothing that may be open at waist and hem (0 outside): to the nearest of it straight up or level."""
    depth = np.zeros(len(points))
    left = np.flatnonzero(((points > triangles.min(axis=(0, 1))) & (points < triangles.max(axis=(0, 1)))).all(axis=1))
    if len(left):
        left = left[np.isfinite(over_by(points[left], triangles))]
    for start in range(0, len(left), RAY_CHUNK // 4):
        mine = left[start:start + RAY_CHUNK // 4]
        mine = mine[wound(points[mine], triangles) > .5]
        if len(mine):
            depth[mine] = np.minimum(over_by(points[mine], triangles), np.minimum(*(_rays(points[mine], triangles, axis).min(axis=0) for axis in (0, 1))))
    return depth


def over_by(points, triangles):
    """How far straight up from each point the first of a surface is (inf: none)."""
    return _rays(points, triangles, 2)[0] if len(points) else np.zeros(0)


def off_line(carrier, turn, along):
    """(degrees a bone is bent off the line `along` its carrier holds it on, degrees it is turned about its own length), for stacks of turns."""
    own = np.einsum("...ji,...jk->...ik", carrier, turn)
    along = unit(along)
    now = np.einsum("...ij,j->...i", own, along)
    half = np.sqrt(np.clip(1 + np.einsum("...ii->...", own), 0, None)) / 2
    axis = np.stack((own[..., 2, 1] - own[..., 1, 2], own[..., 0, 2] - own[..., 2, 0], own[..., 1, 0] - own[..., 0, 1]), axis=-1) @ along
    return np.degrees(np.arccos(np.clip(now @ along, -1, 1))), np.degrees(2 * np.arctan2(np.abs(axis) / np.maximum(4 * half, 1e-6), half))
