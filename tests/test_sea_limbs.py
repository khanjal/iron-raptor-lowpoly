"""No limb of a sea animal goes through another limb past the first tenth of its length, in any pose of its clips.

A limb is one chain of bones (art/scripts/sea_*.py): an arm, a leg, a claw, a tentacle, a feeler, a fin. The chain starts at the first bone below the
trunk (the body, spine, neck, head, tail and a jellyfish's rim). A shell that follows one chain is that limb, however many shells the limb has (its own
joints may overlap); a skin that follows several, as a starfish's, is split face by face by the chain each corner follows most."""
import itertools
import math
import re
import unittest

from tests import glbrig, glbskin
from tests.test_sea_life import K_GLB, SITE, poses, rows

STILL = [[[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]]]     # the pose of a model without bones

TRUNK = re.compile(r"(Root|Body|Spine\d*|Neck|Head|Mantle|Tail\d*|Rear\d*|Rim\d*|Pump\w)")
OUTER = .10         # of a limb's reach from where its chain starts: nearer than that limbs spring from the same place
# first sea group, not changed here: arms that do cross; a model leaves this list when it is fixed (the test says so)
CROSSING = {"GN_Octopus_01", "GN_Jellyfish_01"}
MEMBRANE = 8        # one shell that follows this many limbs is skin stretched between them (the octopus's web): they go into it as they close


def chain_of(model, bone):
    """The name of the limb a bone belongs to (its chain's first bone), or None for the trunk."""
    joint = model.joints[bone]
    name = model.names[bone]
    if TRUNK.fullmatch(name):
        return None
    nodes = model.doc["nodes"]
    while joint in model.parent and not TRUNK.fullmatch(nodes[model.parent[joint]]["name"]):
        joint = model.parent[joint]
        name = nodes[joint]["name"]
    return name


def head_of(model, name):
    """Where the bone `name` starts at rest, from its inverse bind matrix (a turn and a shift: the shift turned back)."""
    m = model.inverse[model.names.index(name)]
    return tuple(-sum(m[row][col] * m[row][3] for row in range(3)) for col in range(3))


def follows(chains, pairs):
    """The limb a corner follows most, None for the trunk."""
    totals = {}
    for bone, weight in pairs:
        totals[chains[bone]] = totals.get(chains[bone], 0.0) + weight
    return max(totals, key=totals.get)


def limbs_of(model):
    """{limb: ([(shell, face)], [(shell, edge)])} of what lies past the limb's first tenth."""
    chains = [chain_of(model, bone) for bone in range(len(model.names))]
    owns = [[follows(chains, pairs) for pairs in part.weights] for part in model.parts]
    shells = {}
    for i, own in enumerate(owns):
        names = set(own) - {None}
        if len(names) == 1 or len(names) < MEMBRANE or len(model.parts) == 1:
            for name in names:
                shells.setdefault(name, []).append((i, len(names) == 1))
    return {name: _outer(model, name, owns, shells[name]) for name in sorted(shells)}


def _outer(model, name, owns, shells):
    """The faces and edges of a limb that are past its first tenth and are not wholly skin of the trunk (where it grows out of the body)."""
    start = head_of(model, name)
    mine = {(i, v) for i, all_of_it in shells for v, own in enumerate(owns[i]) if all_of_it or own == name}
    reach = max(math.dist(start, model.parts[i].points[v]) for i, v in mine)
    far = {(i, v) for i, v in mine if math.dist(start, model.parts[i].points[v]) > OUTER * reach}

    def kept(i, row):
        return all((i, v) in far for v in row) and any(owns[i][v] == name for v in row)

    faces = [(i, f) for i, _ in shells for f in model.parts[i].faces if kept(i, f)]
    edges = [(i, e) for i, _ in shells for e in model.parts[i].edges if kept(i, e)]
    return faces, edges


def _box(points):
    return [(min(c), max(c)) for c in zip(*points)]


def _meet(a, b):
    return all(p[0] <= q[1] and q[0] <= p[1] for p, q in zip(a, b))


def _placed(points, rows_):
    """(box, corners) of each face or edge in these points."""
    out = []
    for i, row in rows_:
        corners = [points[i][v] for v in row]
        out.append((_box(corners), corners))
    return out


def _pierces(edge, triangle):
    a, b = edge
    at = glbrig.hit(a, glbrig.sub(b, a), triangle)
    return at is not None and 0.0 <= at <= 1.0


def crossings(limbs, points):
    """[(limb, limb)] wherever an edge of the first goes through a face of the second."""
    faces = {name: _placed(points, f) for name, (f, _) in limbs.items()}
    edges = {name: _placed(points, e) for name, (_, e) in limbs.items()}
    around = {name: _box([c for _, corners in faces[name] + edges[name] for c in corners]) for name in limbs if faces[name]}
    bad = []
    for a, b in itertools.permutations(around, 2):
        if not _meet(around[a], around[b]):
            continue
        near = [(box, tri) for box, tri in faces[b] if _meet(box, around[a])]
        if any(_meet(box, other) and _pierces(edge, tri) for box, edge in edges[a] if _meet(box, around[b]) for other, tri in near):
            bad.append((a, b))
    return bad


def crossed(model):
    """{(limb, limb): (clip, key) where first seen} over the rest pose and the poses of every clip."""
    limbs, found = limbs_of(model), {}
    for clip, key in [(None, 0), *poses(model)]:
        points = model.skinned(model.pose(clip, key) if clip else model.pose())
        for pair in crossings(limbs, points):
            found.setdefault(pair, (clip, key))
    return found


class SeaLimbs(unittest.TestCase):
    def test_no_limb_goes_through_another(self):
        animals = rows()
        self.assertTrue(animals)
        for a in animals:
            found = crossed(glbskin.Model(SITE / a[K_GLB]))
            with self.subTest(a["id"]):
                if a["id"] in CROSSING:
                    self.assertTrue(found, "no longer crosses: take it off CROSSING")
                else:
                    self.assertEqual(sorted(found.items(), key=str)[:6], [])

    def test_a_limb_moved_into_another_is_seen(self):
        model = glbskin.Model(SITE / next(a for a in rows() if a["id"] == "GN_Squid_01")[K_GLB])
        limbs = limbs_of(model)
        points = model.skinned(model.pose())
        one = {i for i, _ in limbs["ArmL0a"][0]}
        other = {i for i, _ in limbs["ArmL2a"][0]}
        there, here = (tuple(sum(c) / len(c) for c in zip(*[p for i in shells for p in points[i]])) for shells in (other, one))
        for i in one:
            points[i] = [tuple(p[k] + there[k] - here[k] for k in range(3)) for p in points[i]]
        self.assertIn(("ArmL0a", "ArmL2a"), crossings(limbs, points))


def apart(path):
    """The shells of a still model that do not hang together with its largest one."""
    model = glbskin.Static(path)
    for part in model.parts:
        part.weights = [((0, 1.0),)] * len(part.points)
    return glbrig.loose(glbskin.Posed(model, STILL), {})


class StillParts(unittest.TestCase):
    """The shells, corals and shore things stand still, and every one of their shells touches the rest."""

    def test_no_shell_floats(self):
        still = rows(False)
        self.assertTrue(still)
        for a in still:
            with self.subTest(a["id"]):
                self.assertEqual(apart(SITE / a[K_GLB]), [])


if __name__ == "__main__":
    unittest.main()
