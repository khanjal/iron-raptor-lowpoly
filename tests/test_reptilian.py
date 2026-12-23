"""The Reptilian holds together as it moves (docs/assets/briefs/reptilian.md): its skin stays closed, no limb passes through another, the slit stays in
the iris and the scales of the neck stay out of the skin."""

import functools
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glbrig  # noqa: E402
from peoplerig import PEOPLE, ROOT, Skinned, surfaces  # noqa: E402

REPTILIANS = [a for a in PEOPLE if a["id"].startswith("GP_Reptilian_")]
DEEP = .004                                      # metres one part may sink into another at most, as at a fold of skin
PROUD = .025                                     # metres a scale of the spine stands out at the least
TAIL_PLACES, NECK_PLACES, RING = 72, 60, 10      # the tail's and the neck's surfaces, and the corners of one of the neck's rings
RAYS = ((0.4371, 0.5313, 0.7253), (-0.6311, 0.2113, 0.5353), (0.1217, -0.8313, 0.3453))     # two of three agree: one can slip through an edge
CLAWS = ("index", "middle", "ring", "pinky")


def place(model):
    """Vertex number -> the place it is at, as one number: vertices of one place are one, whatever they are painted."""
    spots = {}
    return [spots.setdefault(tuple(round(c, 5) for c in p), i) for i, p in enumerate(model.points)]


@functools.lru_cache(maxsize=None)
def parts(model):
    """The separate surfaces: [(set of vertices, its faces)]."""
    at = place(model)
    found = []
    for ids in surfaces(model, at.__getitem__):
        found.append((frozenset(ids), [f for f in model.faces if f[0] in ids]))
    return found


def junctions(model):
    """[(vertex, end, end)]: a vertex lying on the edge a face has no partner for, which closes at rest and opens as the two bend apart."""
    at = place(model)
    sides = {(at[f[k]], at[f[(k + 1) % 3]]) for f in model.faces for k in range(3)}
    lone = [(a, b) for a, b in sides if (b, a) not in sides]
    corners = sorted({i for edge in lone for i in edge} | set(at))
    out = []
    for a, b in lone:
        along = glbrig.sub(model.points[b], model.points[a])
        length = glbrig.dot(along, along)
        for v in corners:
            way = glbrig.sub(model.points[v], model.points[a])
            t = glbrig.dot(way, along) / length
            if .001 < t < .999 and sum((w - d * t) ** 2 for w, d in zip(way, along)) < (2e-5) ** 2:
                out.append((v, a, b))
    return out


def gap(point, a, b):
    """How far point is from the line between a and b."""
    along, way = glbrig.sub(b, a), glbrig.sub(point, a)
    t = max(0.0, min(1.0, glbrig.dot(way, along) / glbrig.dot(along, along)))
    return sum((w - d * t) ** 2 for w, d in zip(way, along)) ** .5


def widest(model, found):
    """The furthest any junction opens over every clip, in metres."""
    worst = 0.0
    for clip in model.model.clips:
        for key in range(0, model.model.keys(clip), 3):
            pose = model.pose(clip, key)
            worst = max([worst, *(gap(*(model.moved(pose, i) for i in found_)) for found_ in found)])
    return worst


def off(point, tri):
    """The distance from a point to a triangle."""
    a, b, c = tri
    normal = glbrig.cross(glbrig.sub(b, a), glbrig.sub(c, a))
    size = glbrig.dot(normal, normal)
    if size:
        height = glbrig.dot(glbrig.sub(point, a), normal) / size
        foot = tuple(p - n * height for p, n in zip(point, normal))
        if all(glbrig.dot(glbrig.cross(glbrig.sub(q, p), glbrig.sub(foot, p)), normal) >= 0 for p, q in ((a, b), (b, c), (c, a))):
            return abs(height) * size ** .5
    return min(gap(point, p, q) for p, q in ((a, b), (b, c), (c, a)))


def depth(point, triangles, box):
    """How far a point is inside the closed surface made of the triangles (0 outside it)."""
    lo, hi = box
    if any(point[k] < lo[k] or point[k] > hi[k] for k in range(3)):
        return 0.0
    odd = sum(sum(1 for tri in triangles if (t := glbrig.hit(point, way, tri)) is not None and t > 0) % 2 for way in RAYS)
    return min(off(point, tri) for tri in triangles) if odd >= 2 else 0.0


def where(model, pose, spot):
    """A vertex, posed, or the middle of the corners of a face (a tuple of vertex numbers)."""
    if isinstance(spot, int):
        return model.moved(pose, spot)
    return tuple(sum(c) / 3 for c in zip(*(model.moved(pose, i) for i in spot)))


def sunk(model, pose, spots, faces):
    """The deepest any of the spots (vertex numbers, or faces for their middles) is inside the surface of the faces."""
    moved = {i: model.moved(pose, i) for i in {i for f in faces for i in f}}
    triangles = [[moved[i] for i in f] for f in faces]
    corners = list(moved.values())
    box = [min(c) for c in zip(*corners)], [max(c) for c in zip(*corners)]
    return max((depth(where(model, pose, spot), triangles, box) for spot in spots), default=0.0)


def proud(model, pose, blade, hosts, skin):
    """How far the furthest corner of a blade stands out of the skin, in metres."""
    triangles = [[model.moved(pose, i) for i in f] for f in skin]
    return max(0.0 if any(sunk(model, pose, [i], f) for f in hosts) else min(off(model.moved(pose, i), t) for t in triangles) for i in blade)


def limbs(model):
    """[(what, points, the faces they may not pass into)]: the shins and knees and the forearms, each claw of a hand and its thumb."""
    out = []
    lead = model.lead
    skin = max(parts(model), key=lambda p: sum(1 for i in p[0] if lead[i].startswith("calf")))
    for side in "lr":
        arm = next(p for p in parts(model) if any(lead[i] == f"lowerarm_{side}" for i in p[0]) and any(lead[i] == f"upperarm_{side}" for i in p[0]))
        knees = [i for i in skin[0] if lead[i] in (f"calf_{side}", f"thigh_{side}") or lead[i].startswith(("calf", "thigh"))]
        out.append((f"a leg in the {side} forearm", knees, arm[1]))
        out.append((f"the {side} forearm in the trunk or a leg", [i for i in arm[0] if lead[i] == f"lowerarm_{side}"], skin[1]))
        thumb = [f for p in parts(model) if any(lead[i].startswith("thumb") and lead[i].endswith(side) for i in p[0]) for f in p[1]]
        for finger in CLAWS:
            tips = [spot for p in parts(model) if len(p[0]) <= 6 and all(lead[i] == f"{finger}_03_{side}" for i in p[0]) for spot in (*p[0], *p[1])]
            out.append((f"the {side} {finger} claw in the thumb", tips, thumb))
    return out


def plates(model, count, bones):
    """The small thin solids of `count` places led by one of the bones."""
    at = place(model)
    return [p for p in parts(model) if len({at[i] for i in p[0]}) == count and all(model.lead[i] in bones for i in p[0])]


class Reptilian(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models = [(a["id"], Skinned(ROOT / "site" / a["glb"])) for a in REPTILIANS]

    def test_there_is_one(self):
        self.assertIn("GP_Reptilian_01", [aid for aid, _model in self.models])

    def test_the_skin_has_no_point_on_another_faces_edge(self):
        for aid, model in self.models:
            with self.subTest(aid):
                found = junctions(model)
                if found:
                    self.fail(f"{len(found)} points on an edge, opening up to {widest(model, found) * 1000:.1f} mm in motion")

    def test_no_limb_passes_through_another(self):
        for aid, model in self.models:
            checks = limbs(model)
            for clip in ("Crouch", "CrouchWalk", "Run", "Sprint"):
                for key in range(0, model.model.keys(clip), 4 if clip == "Crouch" else 1):
                    pose = model.pose(clip, key)
                    for what, points, faces in checks:
                        with self.subTest(aid, what=what, clip=clip):
                            self.assertLess(sunk(model, pose, points, faces), DEEP, f"key {key}")

    def test_no_foot_goes_into_the_tail(self):
        for aid, model in self.models:
            at = place(model)
            tail = [p for p in parts(model) if len({at[i] for i in p[0]}) == TAIL_PLACES and all(model.lead[i] == "pelvis" for i in p[0])]
            feet = list({at[i]: i for i, bone in enumerate(model.lead) if bone.startswith(("calf", "foot", "ball"))}.values())
            for clip in model.model.clips:
                for key in range(0, model.model.keys(clip), 8 if model.model.keys(clip) > 100 else 1):
                    pose = model.pose(clip, key)
                    for _ids, faces in tail:                        # none on the one without a tail
                        with self.subTest(aid, clip=clip):
                            self.assertLess(sunk(model, pose, feet, faces), DEEP, f"key {key}")

    def test_the_necks_end_stays_in_the_back(self):
        for aid, model in self.models:
            at = place(model)
            neck = next(p for p in parts(model) if len({at[i] for i in p[0]}) == NECK_PLACES
                        and {"neck_01", "spine_03"} <= {model.lead[i] for i in p[0]})
            end = sorted({at[i]: i for i in neck[0]}.values(), key=lambda i: model.points[i][1])[:2 * RING]           # the two rings under the shoulders
            middle = sum(model.points[i][2] for i in end) / len(end)
            back = [i for i in end if model.points[i][2] < middle]
            trunk = max(parts(model), key=lambda p: sum(model.lead[i].startswith("calf") for i in p[0]))[1]
            for clip in model.model.clips:
                for key in range(0, model.model.keys(clip), 8 if model.model.keys(clip) > 100 else 2):
                    pose = model.pose(clip, key)
                    with self.subTest(aid, clip=clip):
                        self.assertEqual([], [i for i in back if not sunk(model, pose, [i], trunk)], f"key {key}: out of the back")

    def test_the_slit_stays_in_the_iris(self):
        for aid, model in self.models:
            for side in "LR":
                slit = [i for i, bone in enumerate(model.lead) if bone == f"Eye_{side}"]
                middle = centre_of(model.points, slit)
                near = sorted(plates(model, 12, ("Head",)), key=lambda p: math.dist(centre_of(model.points, p[0]), middle))
                iris = min(near[:2], key=lambda p: spread(model, p[0]))             # the rim and the iris are there: the iris is the smaller
                for key in range(0, model.model.keys("Look"), 2):
                    pose = model.pose("Look", key)
                    with self.subTest(aid, eye=side):
                        self.assertEqual(0, outside(model, pose, slit, iris), f"Look key {key}")

    def test_the_spine_scales_show(self):
        """Never buried, and standing far enough out of the skin to read as a scale and not a speck."""
        for aid, model in self.models:
            at = place(model)
            # a scale high on the neck moves with the head, one low on the back with the hips: all of them count
            blades = [p for p in plates(model, 6, ("Head", "neck_01", "spine_03", "spine_02", "spine_01", "pelvis"))
                      if max(abs(model.points[i][0]) for i in p[0]) < .012]
            hosts = [p[1] for p in parts(model) if len({at[i] for i in p[0]}) > 40 and any(model.lead[i] in ("Head", "neck_01", "spine_03") for i in p[0])]
            skin = [f for p in parts(model) if len({at[i] for i in p[0]}) > 40 for f in p[1]]
            rest = model.pose("Idle", 0)
            for blade, _faces in blades:
                with self.subTest(aid):
                    self.assertGreaterEqual(proud(model, rest, blade, hosts, skin), PROUD)
            for clip in model.model.clips:
                for key in range(0, model.model.keys(clip), 8 if model.model.keys(clip) > 100 else 2):
                    pose = model.pose(clip, key)
                    for blade, _faces in blades:
                        tip = min(blade, key=lambda i: model.points[i][2])              # the corner furthest back
                        with self.subTest(aid, clip=clip):
                            self.assertEqual(0.0, max(sunk(model, pose, [tip], faces) for faces in hosts), f"key {key}: a scale is buried")


def centre_of(points, ids):
    return tuple(sum(c) / len(ids) for c in zip(*(points[i] for i in ids)))


def spread(model, ids):
    middle = centre_of(model.points, ids)
    return max(math.dist(model.points[i], middle) for i in ids)


def face_normal(points, face):
    a, b, c = (points[i] for i in face)
    return glbrig.cross(glbrig.sub(b, a), glbrig.sub(c, a))


def outside(model, pose, points, plate):
    """How many of the points lie outside the outline of a plate, looking square at its face."""
    moved = {i: model.moved(pose, i) for i in plate[0]}
    front = max(plate[1], key=lambda f: math.hypot(*face_normal(moved, f)))
    normal = face_normal(moved, front)
    normal = tuple(n / math.hypot(*normal) for n in normal)
    height = glbrig.dot(moved[front[0]], normal)
    ring = [p for p in moved.values() if abs(glbrig.dot(p, normal) - height) < 2e-4]
    middle = tuple(sum(c) / len(ring) for c in zip(*ring))
    across = glbrig.sub(ring[0], middle)
    up = glbrig.cross(normal, across)
    flat = sorted(((glbrig.dot(glbrig.sub(p, middle), across), glbrig.dot(glbrig.sub(p, middle), up)) for p in ring),
                  key=lambda p: math.atan2(p[1], p[0]))
    count = 0
    for i in points:
        p = glbrig.sub(model.moved(pose, i), middle)
        x, y = glbrig.dot(p, across), glbrig.dot(p, up)
        inside = all((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0]) >= 0 for a, b in zip(flat, flat[1:] + flat[:1]))
        count += not inside
    return count


if __name__ == "__main__":
    unittest.main()
