"""Measurements of the resting clips (Sit, LieDown, Sleep, GetUp) of the cats and the fox on the exported GLBs, for tests/test_cat_rest.py,
test_cat_rest_rest.py and test_fox_rest.py. One pass over every key of a cat: where each point of its skin is, which paws stand, what carries the body, and how much of a leg is in the trunk.
glTF axes: +y up, +z the cat's front. Standard library only."""

import functools
import json
import math

import glbrig
from fastskin import Skinning
from peoplerig import ROOT, Skinned, surfaces

CATS = tuple(f"GN_Cat{coat}_faceted_01" for coat in ("Black", "Calico", "Grey", "Kitten", "Orange", "Siamese", "Tabby", "Tuxedo"))
FOX = "GN_Fox_faceted_01"
SECONDS = {"Sit": 5.0, "LieDown": 4.8, "Sleep": 7.0, "GetUp": 5.4}
FOX_SECONDS = {"Sit": 5.0, "LieDown": 5.5, "Sleep": 7.0, "GetUp": 6.2}
ONCE = ("LieDown", "GetUp")
TAIL = ("Tail1", "Tail2", "Tail3")
ROOT_OF_TAIL = 0.07              # metres along its first bone: what is nearer the rump than this is the root of the fox's brush, which is in the body
LEGS = {foot: tuple(f"{end}{piece}_{foot[0]}" for piece in ("Upper", "Lower", "Foot"))
        for foot, end in (("LF", "Front"), ("RF", "Front"), ("LH", "Hind"), ("RH", "Hind"))}
FRONT, HIND = ("LF", "RF"), ("LH", "RH")
TRUNK = ("Hips", "Spine", "Chest")
BREAST = ("Chest", "Neck1")               # what a lying cat's front end rests on; what is under its hips or its belly does not carry it
HAUNCH = ("Hips", "HindUpper_L", "HindUpper_R", "HindLower_L", "HindLower_R")  # and its hind end: the hips, or a hind leg folded flat under them
GROWN = 0.2                     # metres: the height of a grown cat's shoulder joint; a smaller cat's limits are smaller by as much
SOLE = 0.0015                   # metres: the points of a paw this near the floor at rest are its sole
TIPPED = 0.015                  # metres (grown): no point of a planted sole is higher: flat to about 12 degrees
TOUCH = 0.001                   # metres: a point of a sole this near the floor presses on it
LIES = 0.005                    # metres: a breast or a hip this near the floor lies on it (asleep the paws and folded legs carry: NOTES.md has the heights)
ENDS = {"front": (FRONT, BREAST), "hind": (HIND, HAUNCH)}
SHOULDER_END = 0.72             # of a leg's height: what is above it is the end that belongs in the body
APART = 0.01                    # metres (grown): a paw set down this far from where it stood has taken a step
LOOPS = 6                       # every so many keys of Sit and Sleep the insides are looked at (in the two moves: at every key)

GLB = ROOT / "site" / "models"
ASSETS = {a["id"]: a for a in json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))["assets"] if a["id"] in (*CATS, FOX)}


class Solid:
    """A closed skin, its triangles sorted into columns along x, so that asking whether a point is in it is quick."""

    CELLS = 14

    def __init__(self, points, faces):
        self.points, self.faces = points, faces
        self.low, self.high = box(points, {i for face in faces for i in face})
        self.size = [(self.high[c] - self.low[c]) / self.CELLS or 1.0 for c in range(3)]

    @functools.cached_property
    def columns(self):
        """The triangles by their places in y and z; sorted when the first point inside the box is asked for."""
        columns = {}
        for a, b, c in ([self.points[i] for i in face] for face in self.faces):
            area = (b[1] - a[1]) * (c[2] - a[2]) - (c[1] - a[1]) * (b[2] - a[2])
            if abs(area) < 1e-13:
                continue
            for row in self._cells(1, a[1], b[1], c[1]):
                for column in self._cells(2, a[2], b[2], c[2]):
                    columns.setdefault((row, column), []).append((a, b, c, area))
        return columns

    def _cell(self, axis, value):
        return min(self.CELLS - 1, max(0, int((value - self.low[axis]) / self.size[axis])))

    def _cells(self, axis, *values):
        return range(self._cell(axis, min(values)), self._cell(axis, max(values)) + 1)

    def holds(self, p):
        """Whether the point is inside: a line from it along x comes out through the skin an odd number of times, both ways."""
        if any(not low < c < high for c, low, high in zip(p, self.low, self.high)):
            return False
        x, y, z = p[0], p[1] + 1.3e-7, p[2] + 1.7e-7                # never exactly along an edge
        left = right = 0
        for a, b, c, area in self.columns.get((self._cell(1, y), self._cell(2, z)), ()):
            u = ((y - a[1]) * (c[2] - a[2]) - (c[1] - a[1]) * (z - a[2])) / area
            v = ((b[1] - a[1]) * (z - a[2]) - (y - a[1]) * (b[2] - a[2])) / area
            if u >= 0.0 and v >= 0.0 and u + v <= 1.0:
                if a[0] + u * (b[0] - a[0]) + v * (c[0] - a[0]) < x:
                    left += 1
                else:
                    right += 1
        return left % 2 == 1 and right % 2 == 1


def _to_edge(p, a, b):
    """How far a point is from the line between two."""
    way, to = [y - x for x, y in zip(a, b)], [y - x for x, y in zip(a, p)]
    along = min(1.0, max(0.0, sum(x * y for x, y in zip(way, to)) / max(1e-18, sum(x * x for x in way))))
    return math.dist(to, [x * along for x in way])


def _to_face(p, face):
    """How far a point is from a triangle."""
    a, b, c = face
    u, v, w = ([y - x for x, y in zip(a, q)] for q in (b, c, p))
    uu, uv, vv, wu, wv = (sum(x * y for x, y in zip(m, n)) for m, n in ((u, u), (u, v), (v, v), (w, u), (w, v)))
    area = uu * vv - uv * uv
    if area > 1e-18:
        s, t = (vv * wu - uv * wv) / area, (uu * wv - uv * wu) / area
        if s >= 0.0 and t >= 0.0 and s + t <= 1.0:
            return math.dist(w, [s * x + t * y for x, y in zip(u, v)])
    return min(_to_edge(p, a, b), _to_edge(p, b, c), _to_edge(p, c, a))


def box(points, which):
    """The lowest and the highest corner round the points numbered `which`."""
    axes = list(zip(*(points[i] for i in which)))
    return tuple(map(min, axes)), tuple(map(max, axes))


def meet(one, other):
    """Whether two boxes have any room in common."""
    return all(a < d and c < b for a, b, c, d in zip(*one, *other))


def deepest(points, inner, faces):
    """How deep (metres) any of the points numbered `inner` is in the closed skin made of `faces`: the way to its nearest place."""
    solid = Solid(points, faces)
    held = [points[i] for i in inner if solid.holds(points[i])]
    skin = [[points[i] for i in face] for face in faces] if held else []
    return max((_to_skin(p, skin) for p in held), default=0.0)


def crossed(points, faces, others):
    """How many edges of one skin go through faces of another."""
    low, high = zip(*(box(points, {i for face in skin for i in face}) for skin in (faces, others)))
    low, high = tuple(map(max, *low)), tuple(map(min, *high))
    if any(a > b for a, b in zip(low, high)):
        return 0
    near, walls = ([face for face in skin if meet(box(points, face), (low, high))] for skin in (faces, others))
    edges = {tuple(sorted(pair)) for a, b, c in near for pair in ((a, b), (b, c), (c, a))}
    found = 0
    for a, b in edges:
        way, around = glbrig.sub(points[b], points[a]), box(points, (a, b))
        hits = (glbrig.hit(points[a], way, [points[i] for i in wall]) for wall in walls if meet(around, box(points, wall)))
        found += sum(along is not None and 0.0 <= along <= 1.0 for along in hits)
    return found


def fold(matrices, names, foot):
    """Degrees between a foreleg and its paw, against how they are at rest (a turn about the leg's own length is no fold)."""
    ways = []
    for name in (LEGS[foot][0], LEGS[foot][2]):
        down = [-row[1] for row in matrices[names.index(name)][:3]]          # where the matrix takes straight down
        size = math.sqrt(sum(c * c for c in down))
        ways.append([c / size for c in down])
    return math.degrees(math.acos(max(-1.0, min(1.0, sum(a * b for a, b in zip(*ways))))))


class Paw:
    """What one paw does over a clip: how far it slips while it stands, and how high it is carried from one place to the next."""

    def __init__(self, skin, size):
        self.skin, self.size = skin, size
        self.slip = self.most_slip = self.carried = 0.0
        self.last, self.stood, self.steps, self.trails = None, None, [], {}

    def key(self, points, stands):
        """Take the next key; `stands`: some of it is on the floor."""
        now = [points[i] for i in self.skin]
        if not stands:
            self.slip, self.last, self.trails = 0.0, None, {}
            self.carried = max(self.carried, min(p[1] for p in now))
            return
        middle = [sum(p[c] for p in now) / len(now) for c in (0, 2)]
        if self.last:
            pressed = {i: math.dist(a, b) for i, (a, b) in enumerate(zip(self.last, now)) if a[1] < TOUCH and b[1] < TOUCH}
            self.slip += min(pressed.values(), default=0.0)                                    # the paw as a whole, whichever point presses
            self.trails = {i: self.trails.get(i, 0.0) + step for i, step in pressed.items()}   # each point as long as it presses: one that turns too
            self.most_slip = max(self.most_slip, self.slip, *self.trails.values())
        elif self.stood and math.dist(self.stood, middle) > APART * self.size:
            self.steps.append(self.carried)
        self.last, self.stood, self.carried = now, middle, 0.0


class Worst:
    """The highest value of each measurement and the key it was at."""

    def __init__(self):
        self.found = {}

    def note(self, name, value, key):
        if name not in self.found or value > self.found[name][0]:
            self.found[name] = (value, key)


def _to_skin(p, skin):
    """How far a point is from the nearest of the faces; one whose first corner is too far for the rest of it to be nearer is not looked at."""
    near = math.inf
    for away, face in sorted((math.dist(p, face[0]), face) for face in skin):
        if away - max(math.dist(face[0], corner) for corner in face) < near:
            near = min(near, _to_face(p, face))
    return near


class Cat:
    """One cat's GLB and what is measured of it."""

    def __init__(self, aid):
        self.aid = aid
        self.model = Skinned(GLB / f"{aid}.glb")
        lead = self.model.lead
        self.skin = Skinning(self.model.points, self.model.held, range(len(self.model.points)))
        self.idle = self.place("Idle", 0)
        self.size = min(1.0, self.model.at("FrontUpper_L")[1] / GROWN)
        pieces = surfaces(self.model, lambda i: i)
        self.trunk, self.head = self._faces(pieces, TRUNK), self._faces(pieces, ("Head",))
        self.led = {bone: [i for i, name in enumerate(lead) if name == bone] for bone in set(lead)}
        sit = self.place("Sit", 0)                                    # the top of a leg is in the trunk, standing (a hind leg's sitting too): not counted
        stood, sat = (self.idle, Solid(self.idle, self.trunk)), (sit, Solid(sit, self.trunk))
        self.legs = {foot: [i for bone in LEGS[foot] for i in self.led[bone]
                            if not any(solid.holds(points[i]) for points, solid in ((stood,) if foot in FRONT else (stood, sat)))] for foot in LEGS}
        whole = {foot: max((p for p in pieces if self.model.lead[min(p)] in LEGS[foot]), key=len) for foot in LEGS}
        self.whole = {foot: (sorted(p), [face for face in self.model.faces if face[0] in p]) for foot, p in whole.items()}
        self.ends = {foot: [i for i in whole[foot] if self.idle[i][1] > SHOULDER_END * max(self.idle[k][1] for k in whole[foot])] for foot in LEGS}
        self.pieces = {foot: [(sorted(p), [face for face in self.model.faces if face[0] in p]) for p in pieces if lead[min(p)] in LEGS[foot]] for foot in LEGS}
        head = Solid(self.idle, self.head)
        self.neck = [i for bone in ("Neck1", "Neck2") for i in self.led[bone] if not head.holds(self.idle[i])]
        self.limbs = {foot: [face for face in self.model.faces if all(lead[i] in LEGS[foot] for i in face)] for foot in LEGS}
        self.brush = self._brush() if aid == FOX else None
        self.soles = {foot: [i for i in self.led[LEGS[foot][2]] if self.idle[i][1] < SOLE] for foot in LEGS}

    def _faces(self, pieces, bones):
        """The triangles of the largest piece of skin that these bones lead."""
        mine = max((p for p in pieces if self.model.lead[min(p)] in bones), key=len)
        return [face for face in self.model.faces if face[0] in mine]

    def _brush(self):
        """The triangles of the fox's brush, without its root."""
        root, after = self.model.at("Tail1"), self.model.at("Tail2")
        way = [(b - a) / math.dist(root, after) for a, b in zip(root, after)]
        behind = {i for bone in TAIL for i in self.led[bone] if sum(w * (p - r) for w, p, r in zip(way, self.idle[i], root)) > ROOT_OF_TAIL}
        return [face for face in self.model.faces if behind.issuperset(face)]

    def pose(self, clip, key):
        """The joints' matrices at a key."""
        return self.model.model.pose(clip, key)

    def place(self, clip, key):
        return self.skin.place(self.pose(clip, key))

    def low(self, points, bones):
        return min(points[i][1] for bone in bones for i in self.led.get(bone, ()))

    def stands(self, points, foot):
        heights = [points[i][1] for i in self.soles[foot]]
        return min(heights) < TOUCH and max(heights) < TIPPED * self.size

    @functools.lru_cache(maxsize=None)
    def measure(self, clip):
        """{"worst": {what: (value, key)}, "slip": {paw: metres}, "steps": {paw: [how high each was]}, "first", "last": the skin's points,
        "paws moved": metres any point of a paw is from where the clip began}."""
        model, worst = self.model.model, Worst()
        paws = {foot: Paw(self.led[LEGS[foot][2]], self.size) for foot in LEGS}
        before, first = [], None
        feet = [i for bones in LEGS.values() for i in self.led[bones[2]]]
        lids = {i for bone in ("eyelid_l", "eyelid_r") for i in self.led[bone]}
        for key in range(model.keys(clip)):
            matrices = self.pose(clip, key)
            points = self.skin.place(matrices)
            first = first or points
            worst.note("paws moved", max(math.dist(first[i], points[i]) for i in feet), key)
            low = min(p[1] for p in points)
            worst.note("under the floor", -low, key)
            worst.note("over the floor", low, key)
            if len(before) == 2:
                jumps = [math.hypot(p - 2 * q + r, s - 2 * t + u, v - 2 * w + x) for (p, s, v), (q, t, w), (r, u, x) in zip(*before, points)]
                worst.note("lid jump", max(jumps[i] for i in lids), key - 1)
                worst.note("jump", max(jump for i, jump in enumerate(jumps) if i not in lids), key - 1)
            before = [*before[-1:], points]
            self._carried(points, paws, worst, key)
            for foot in FRONT:
                worst.note("wrist", fold(matrices, model.names, foot), key)
            if clip in ONCE or key % LOOPS == 0:
                self._insides(points, matrices, worst, key)
        return {"worst": worst.found, "paws moved": worst.found["paws moved"][0], "slip": {foot: paw.most_slip for foot, paw in paws.items()}, "steps": {foot: paw.steps for foot, paw in paws.items()},
                "first": first, "last": points}

    def shoulder_out(self, points, foot, trunk=None):
        """How far (metres) the end of a leg that belongs in the body stands out of it: a foreleg's shoulder, or the top of a thigh."""
        trunk = trunk or Solid(points, self.trunk)
        out = [points[i] for i in self.ends[foot] if not trunk.holds(points[i])]
        skin = [[points[i] for i in face] for face in self.trunk] if out else []
        return max((_to_skin(p, skin) for p in out), default=0.0)

    def in_use(self, feet):
        """The same for the two forelegs or hind legs at the worst key of Walk and Sit: what this cat's build shows in its ordinary clips."""
        return max(self.shoulder_out(self.place(clip, key), foot)
                   for clip, step in (("Walk", 1), ("Sit", LOOPS)) for key in range(0, self.model.model.keys(clip), step) for foot in feet)

    def _crossed(self, points, boxes, one, other):
        """How deep (metres) two legs are in each other, their toes too."""
        pairs = [(a, b) for a, round_a in zip(self.pieces[one], boxes[one]) for b, round_b in zip(self.pieces[other], boxes[other]) if meet(round_a, round_b)]
        return max((deepest(points, inner[0], outer[1]) for pair in pairs for inner, outer in (pair, pair[::-1])), default=0.0)

    def joint_out(self, points, matrices, foot, trunk):
        """How far (metres) the joint a leg turns about, its shoulder or its hip, is outside the trunk."""
        bone = LEGS[foot][0]
        joint = tuple(sum(m * c for m, c in zip(row, (*self.model.at(bone), 1.0))) for row in matrices[self.model.model.names.index(bone)][:3])
        return 0.0 if trunk.holds(joint) else _to_skin(joint, [[points[i] for i in face] for face in self.trunk])

    def _carried(self, points, paws, worst, key):
        """Who carries each end of the body: a paw or a part of that same end. No paw may move while any of it presses on the floor, not even one that
        carries nothing: a leg that is laid somewhere else is lifted there."""
        for end, (feet, bones) in ENDS.items():
            carried = any(self.stands(points, foot) for foot in feet) or self.low(points, bones) < LIES
            worst.note(f"{end} end in the air", 0 if carried else 1, key)
            for foot in feet:
                paws[foot].key(points, min(points[i][1] for i in self.led[LEGS[foot][2]]) < TOUCH)

    def _insides(self, points, matrices, worst, key):
        """How much of the legs, in percent of their points, is in the trunk, in the head or in each other."""
        def share(which, solid):
            return 100.0 * sum(solid.holds(points[i]) for i in which) / len(which)

        trunk, head = Solid(points, self.trunk), Solid(points, self.head)
        for foot in FRONT:
            worst.note("shoulder out of the chest", self.shoulder_out(points, foot, trunk), key)
        for foot in HIND:
            worst.note("top of a thigh out of the body", self.shoulder_out(points, foot, trunk), key)
            worst.note("hip joint out of the body", self.joint_out(points, matrices, foot, trunk), key)
        for foot in LEGS:
            worst.note("front leg in the trunk" if foot in FRONT else "hind leg in the trunk", share(self.legs[foot], trunk), key)
            worst.note("paw in the head", share(self.led[LEGS[foot][2]], head), key)
            worst.note("leg in the head", share(self.legs[foot], head), key)
        for feet, name in ((FRONT, "forelegs through each other"), (HIND, "hind legs through each other")):
            for one, other in (feet, feet[::-1]):
                worst.note(name, deepest(points, self.whole[one][0], self.whole[other][1]), key)
        boxes = {foot: [box(points, mine) for mine, _ in self.pieces[foot]] for foot in LEGS}
        for fore, hind in ((fore, hind) for fore in FRONT for hind in HIND):
            worst.note("a foreleg and a hind leg through each other", self._crossed(points, boxes, fore, hind), key)
        worst.note("neck in the head", share(self.neck, head), key)
        if self.brush:
            self._brushed(points, worst, key)
        for one, other in (HIND, HIND[::-1]):
            worst.note("hind legs in each other", share(self.legs[one], Solid(points, self.limbs[other])), key)


    def _brushed(self, points, worst, key):
        """What the fox's brush goes through: how many edges of either cross the other, and whether it has swallowed anything whole."""
        for name, skin in (("body", self.trunk), ("head", self.head), *(("a leg", faces) for leg in self.pieces.values() for _, faces in leg)):
            worst.note(f"brush through {name}", crossed(points, self.brush, skin) + crossed(points, skin, self.brush), key)
            solid = Solid(points, skin)
            worst.note(f"brush inside {name}", sum(solid.holds(points[i]) for i in {i for face in self.brush for i in face}), key)


@functools.lru_cache(maxsize=1)
def cat(aid):
    """One cat at a time: every key of eight of them does not fit in a small computer's memory."""
    return Cat(aid)
