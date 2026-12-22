"""The joints the clips of clips_crawlers.py need on the insects and arachnids of insect_anim.py, derived from the mesh.

Used by clips_crawlers.py (import crawler_rig); nothing to run. prepare(rig, key) adds, to the freshly built rig:
    legs        Shin_ (at the knee) and Tip_ (at the ankle bend, or at the foot of a leg with none) under every Leg_ bone and every Hind_ bone; the leg's
                shared vertex rings are read along the mesh edges, so the knee and ankle rings are shared half and half and the joints cannot open
    stiff legs  the cricket's and grasshopper's front legs are part of the body mesh: Leg_<L|R><0|1> bones for them, then as above
    appendages  bones for what is otherwise rigid with the body: Tail1..6 (scorpion), Arm_, Wrist_ and Finger_ (claws), Fore_ (mantis forelegs under Arm_),
                Jaw_ (ant, stag beetle, earwig)
The loose pieces are found as connected parts of the mesh and picked by where they are, so a new size or colour of the same model needs nothing here.
"""

import bpy
from mathutils import Vector

BONE = 0.004
RING = 4                                    # sides of a hopper's leg tube
SEGMENTS = ("Leg_", "Shin_", "Tip_")
HIND = ("Hind_", "HindShin_", "HindTip_")
SIDES = (("L", 1), ("R", -1))


def _key(co):
    return tuple(round(c, 7) for c in co)


def _links(mesh, indices):
    """({position: [vertex indices]}, {position: positions joined to it by an edge}) of these vertices."""
    members = {}
    for i in indices:
        members.setdefault(_key(mesh.vertices[i].co), []).append(i)
    of = {i: k for k, ids in members.items() for i in ids}
    links = {k: set() for k in members}
    for edge in mesh.edges:
        a, b = (of.get(v) for v in edge.vertices)
        if a is not None and b is not None and a != b:
            links[a].add(b)
            links[b].add(a)
    return members, links


def _mean(positions):
    return sum((Vector(k) for k in positions), Vector()) / len(positions)


class Piece:
    """One connected part of the mesh."""

    def __init__(self, members, positions):
        self.positions = positions
        self.ids = [i for k in positions for i in members[k]]
        self.centre = _mean(positions)
        self.low = Vector(min(k[n] for k in positions) for n in range(3))
        self.high = Vector(max(k[n] for k in positions) for n in range(3))

    def near(self, point, share=0.25):
        """The mean of the share of its positions nearest to point: where it joins what is there."""
        ordered = sorted(self.positions, key=lambda k: (Vector(k) - point).length)
        return _mean(ordered[:max(3, int(len(ordered) * share))])


def _pieces(mesh, indices):
    members, links = _links(mesh, indices)
    seen, out = set(), []
    for start in sorted(members):
        if start in seen:
            continue
        group, todo = [], [start]
        seen.add(start)
        while todo:
            here = todo.pop()
            group.append(here)
            for other in links[here] - seen:
                seen.add(other)
                todo.append(other)
        out.append(Piece(members, group))
    return out


def vertices_of(obj, name):
    group = obj.vertex_groups[name].index
    return [v.index for v in obj.data.vertices if any(g.group == group and g.weight > 0 for g in v.groups)]


def add_bones(rig, bones):
    """bones: [(name, head, parent name)] in parent-first order."""
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    for name, head, parent in bones:
        bone = rig.data.edit_bones.new(name)
        bone.head = head
        bone.tail = head + Vector((0, 0, BONE))
        bone.parent = rig.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")
    for name, _, _ in bones:
        rig.data.bones[name].use_deform = True


def _give(obj, ids, name, weight=1.0, keep=()):
    """Weigh these vertices to the group `name`, taking them out of every other group but the ones in `keep`."""
    group = obj.vertex_groups.get(name) or obj.vertex_groups.new(name=name)
    for other in obj.vertex_groups:
        if other.name != name and other.name not in keep:
            other.remove(ids)
    group.add(ids, weight, "REPLACE")


def bind(rig, obj, name, head, parent, pieces):
    """A new bone that moves these pieces."""
    add_bones(rig, [(name, head, parent)])
    _give(obj, [i for piece in pieces for i in piece.ids], name)


# ===== legs =======================================================================================================

def _rings(mesh, indices, pivot):
    """The leg's vertices as rings of positions from the hip outwards: [(centre, [vertex indices])], found along the mesh edges."""
    members, links = _links(mesh, indices)
    near = min((Vector(k) - pivot).length for k in members)
    layer = [k for k in members if (Vector(k) - pivot).length < 1.2 * near]
    seen, out = set(layer), []
    while layer:
        out.append((_mean(layer), [i for k in layer for i in members[k]]))
        layer = sorted({n for k in layer for n in links[k]} - seen)
        seen.update(layer)
    return out


def _off_line(p, a, b):
    line = (b - a).normalized()
    return ((p - a) - line * (p - a).dot(line)).length


def _joints(centres):
    """(knee ring, ankle ring): the knee is the highest ring, the ankle the ring furthest off the knee-to-foot line, or the foot ring itself."""
    last = len(centres) - 1
    knee = max(range(1, last), key=lambda i: centres[i].z)
    below = range(knee + 1, last)
    ankle = max(below, key=lambda i: _off_line(centres[i], centres[knee], centres[last])) if below else last
    return knee, ankle


def _weights(i, knee, ankle, foot):
    """[(segment number, weight)] of ring i."""
    if i == knee:
        return [(0, 0.5), (1, 0.5)]
    if i == ankle and ankle != foot:
        return [(1, 0.5), (2, 0.5)]
    if i >= ankle:
        return [(2, 1.0)]
    return [(1, 1.0)] if i > knee else [(0, 1.0)]


def _leg_joints(rig, obj, tag):
    """The bones under one Leg_ hip bone; returns its rest points."""
    mesh = obj.data
    rings = _rings(mesh, vertices_of(obj, "Leg_" + tag), rig.data.bones["Leg_" + tag].head_local)
    centres = [c for c, _ in rings]
    knee, ankle = _joints(centres)
    names = [s + tag for s in SEGMENTS]
    for i, (_, ids) in enumerate(rings):
        for name in names:
            group = obj.vertex_groups.get(name) or obj.vertex_groups.new(name=name)
            group.remove(ids)
        for segment, weight in _weights(i, knee, ankle, len(rings) - 1):
            obj.vertex_groups[names[segment]].add(ids, weight, "REPLACE")
    add_bones(rig, [(names[1], centres[knee], names[0]), (names[2], centres[ankle], names[1])])
    hip = rig.data.bones[names[0]].head_local.copy()
    reach = Vector((centres[-1].x - hip.x, centres[-1].y - hip.y, 0))
    length = (centres[knee] - hip).length + (centres[ankle] - centres[knee]).length + (centres[-1] - centres[ankle]).length
    foot = min(mesh.vertices[i].co.z for i in rings[-1][1])
    return {"side": 1 if tag[0] == "L" else -1, "index": int(tag[1:]), "hip": hip, "tip": centres[-1].copy(), "tipvec": centres[-1] - centres[ankle],
            "out": reach.normalized(), "reach": reach.length, "length": length, "floor": centres[-1].z - foot, "knee": centres[knee].z}


def _hind_joints(rig, obj, tag):
    """The jumping leg (drumstick, shin and foot are three tubes): a bone at the knee and one at the ankle."""
    hip = rig.data.bones["Hind_" + tag].head_local.copy()
    pieces = sorted(_pieces(obj.data, vertices_of(obj, "Hind_" + tag)), key=lambda p: (p.near(hip, 0.1) - hip).length)
    thigh = pieces[0]
    shin, foot = sorted(pieces[1:], key=lambda p: -p.high.z)
    knee = shin.near(thigh.centre, 0.3)
    ankle = foot.near(shin.centre, 0.3)
    add_bones(rig, [("HindShin_" + tag, knee, "Hind_" + tag), ("HindTip_" + tag, ankle, "HindShin_" + tag)])
    _give(obj, shin.ids, "HindShin_" + tag)
    _give(obj, foot.ids, "HindTip_" + tag)


def _stiff_legs(rig, obj):
    """The front legs of a hopper: tubes of the body mesh that stand on the floor, one bone at each hip."""
    pieces = [p for p in _pieces(obj.data, vertices_of(obj, "Body")) if p.low.z < 0.0012 and abs(p.centre.x) > 0.002]
    height = max(v.co.z for v in obj.data.vertices)
    for tag, side in SIDES:
        legs = sorted((p for p in pieces if p.centre.x * side > 0 and p.high.z > 0.1 * height), key=lambda p: p.centre.y)
        for i, piece in enumerate(legs):
            hip = _mean(sorted(piece.positions, key=lambda k: abs(k[0]))[:RING])          # the root ring of the tube: the one nearest the midline
            bind(rig, obj, f"Leg_{tag}{i}", hip, "Body", [piece])


# ===== appendages =================================================================================================

def _body_pieces(obj):
    return _pieces(obj.data, vertices_of(obj, "Body"))


def _scorpion(rig, obj):
    pieces = _body_pieces(obj)
    body = max(pieces, key=lambda p: (p.high - p.low).length if abs(p.centre.x) < 0.001 and p.centre.y < 0.008 else 0.0)
    tail = [p for p in pieces if abs(p.centre.x) < 0.001 and p is not body and p.centre.y > 0.0 and (p.low.y > body.high.y - 0.006 or p.low.z > body.high.z)]
    chain, here = [], Vector((0, body.high.y, body.centre.z))
    while tail:
        piece = min(tail, key=lambda p: (p.centre - here).length)
        tail.remove(piece)
        chain.append(piece)
        here = piece.centre
    parent, before = "Body", body.centre
    for n, piece in enumerate(chain, 1):
        bind(rig, obj, f"Tail{n}", piece.near(before, 0.22), parent, [piece])
        parent, before = f"Tail{n}", piece.centre
    for tag, side in SIDES:
        _claw(rig, obj, tag, [p for p in pieces if p.centre.x * side > 0.004], body)


def _claw(rig, obj, tag, pieces, body):
    """Arm (to the wrist), the hand, and the inner finger that opens."""
    arm, hand, *fingers = sorted(pieces, key=lambda p: -p.centre.y)
    inner = min(fingers, key=lambda p: abs(p.centre.x))
    rest = [p for p in fingers if p is not inner]
    bind(rig, obj, "Arm_" + tag, arm.near(body.centre), "Body", [arm])
    bind(rig, obj, "Wrist_" + tag, hand.near(arm.centre, 0.2), "Arm_" + tag, [hand] + rest)
    bind(rig, obj, "Finger_" + tag, inner.near(hand.centre, 0.3), "Wrist_" + tag, [inner])


def _mantis(rig, obj):
    pieces = _body_pieces(obj)
    for tag, side in SIDES:
        arm = [p for p in pieces if p.centre.x * side > 0.001 and p.centre.y < -0.008 and p.centre.z < 0.019]
        upper = max(arm, key=lambda p: p.centre.y)
        root = upper.near(Vector((0, upper.high.y + 0.01, upper.high.z)), 0.25)
        bind(rig, obj, "Arm_" + tag, root, "Body", [upper])
        rest = [p for p in arm if p is not upper]
        bind(rig, obj, "Fore_" + tag, upper.near(upper.centre + (upper.centre - root), 0.25), "Arm_" + tag, rest)


def _jaws(rig, obj, pick, hinge):
    """One Jaw_ bone a side for the pieces pick(piece, pieces) says are jaws, hinged at the end nearest `hinge`."""
    pieces = _body_pieces(obj)
    for tag, side in SIDES:
        jaw = [p for p in pieces if p.centre.x * side > 0.0002 and pick(p, pieces)]
        main = max(jaw, key=lambda p: (p.high - p.low).length)
        bind(rig, obj, "Jaw_" + tag, main.near(hinge(main), 0.2), "Body", jaw)


def _ahead(piece):
    return piece.centre + Vector((0, 1, 0))


def _behind(piece):
    return piece.centre - Vector((0, 1, 0))


def _stag(rig, obj):
    _jaws(rig, obj, lambda p, _: p.low.y < -0.0165, _ahead)


def _ant(rig, obj):
    def pick(p, pieces):
        front = min(q.low.y for q in pieces)
        return p.low.y < front + 0.0004 and p.high.z < 0.0035
    _jaws(rig, obj, pick, _ahead)


def _earwig(rig, obj):
    def pick(p, pieces):
        rear = max(q.high.y for q in pieces)
        return p.high.y > rear - 0.0005
    _jaws(rig, obj, pick, _behind)


APPENDAGES = {"Scorpion": _scorpion, "Mantis": _mantis, "StagBeetle": _stag, "Ant": _ant, "Earwig": _earwig}


def prepare(rig, key):
    """Add every joint the clips use; returns {tag: rest points} of the walking legs."""
    obj = next(o for o in rig.children if o.type == "MESH")
    names = [b.name for b in rig.data.bones]
    if any(n.startswith("Hind_") for n in names):
        for tag, _ in SIDES:
            _hind_joints(rig, obj, tag)
        _stiff_legs(rig, obj)
    legs = {}
    for name in [b.name for b in rig.data.bones if b.name.startswith("Leg_")]:
        if "Shin_" + name[4:] not in rig.data.bones:
            legs[name[4:]] = _leg_joints(rig, obj, name[4:])
    if key in APPENDAGES:
        APPENDAGES[key](rig, obj)
    return legs
