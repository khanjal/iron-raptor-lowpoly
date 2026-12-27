"""How the Shadow variations hold together in motion: the hood goes with the face, nothing comes through a collar or a lick of smoke, and the tears of light
stay narrow, and no garment shows the background through its open side."""

import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glbrig  # noqa: E402
from fastskin import Skinning  # noqa: E402
from peoplerig import EYES, IDENTITY, ROOT, Skinned, surfaces  # noqa: E402
from test_people_skirts import samples  # noqa: E402

HAT_MAN, HOODED, SMALL, CROUCHED, HORNED = (f"GP_Shadow_0{n}" for n in range(2, 7))
WIDEST = .050           # metres a tear of light may open to
SLIP = .010             # metres a place on the rim of the hood may be from where the turned head would take it
AROUND = (-15, 0, 15)   # degrees to either side of where the face looks
CELL = .012             # metres: the grid on which a view is looked at
HOLE = 5                # cells of background that count as a hole (7 square centimetres)
# (degrees round the figure from the front, degrees one looks down): from waist height, and from the eyes of someone close by
VIEWS = [(around, 0) for around in range(0, 360, 45)] + [(0, 15), (180, 15)]
ARM = ("upperarm", "lowerarm", "hand", "index", "middle", "ring", "pinky", "thumb")
FOREARM = ARM[1:]
SITTING = ("Sit", "SitDown", "StandUp")
BRUSH = {"SitDown": 1, "StandUp": 1}     # the horned one's finger brushes a tatter in one look each way, as the hand turns to or from the lap


class Parts(Skinned):
    """A Shadow with its connected surfaces: each a list of faces with the bone that leads most of it."""

    def __init__(self, person):
        super().__init__(ROOT / "site" / "models" / f"{person}.glb")
        self.skin = Skinning(self.points, self.held, range(len(self.points)))
        found = surfaces(self, lambda i: tuple(round(c, 5) for c in self.points[i]))
        number = {i: n for n, group in enumerate(found) for i in group}
        self.parts = [[] for _ in found]
        for face in self.faces:
            self.parts[number[face[0]]].append(face)
        self.parts = [part for part in self.parts if part]

    def led(self, *bones):
        """The surfaces most of whose corners are led by a bone whose name starts so."""
        return [part for part in self.parts if sum(self.lead[i].startswith(bones) for face in part for i in face) > 1.5 * len(part)]

    def moments(self):
        """(clip, key, the points there) through every clip."""
        for clip in self.model.clips:
            for key in samples(self.model.keys(clip)):
                yield clip, key, self.skin.place(self.model.pose(clip, key))


def box(points):
    return [min(c) for c in zip(*points)], [max(c) for c in zip(*points)]


class Surface:
    """Some faces of a model, ready to be tried against others in many poses."""

    def __init__(self, faces):
        self.faces = faces
        self.edges = sorted({(min(a, b), max(a, b)) for f in faces for a, b in zip(f, (f[1], f[2], f[0]))})
        self.corners = sorted({i for f in faces for i in f})

    def posed(self, points):
        self.low, self.high = box([points[i] for i in self.corners])
        self.points = points

    def meets(self, other):
        """Whether an edge of either goes through a face of the other, as both are posed."""
        low, high = [max(c) for c in zip(self.low, other.low)], [min(c) for c in zip(self.high, other.high)]
        return all(a <= b for a, b in zip(low, high)) and (self.goes_through(other, low, high) or other.goes_through(self, low, high))

    def goes_through(self, other, low, high):
        """Whether an edge of this goes through a face of the other, inside the box that both share."""
        at = self.points
        edges = [(at[a], at[b]) for a, b in self.edges if glbrig.within((at[a], at[b]), low, high)]
        tris = [tri for tri in ([at[i] for i in face] for face in other.faces) if glbrig.within(tri, low, high)] if edges else []
        for tri in tris:
            least, most = box(tri)
            for a, b in edges:
                if glbrig.within((a, b), least, most) and 0.0 < (glbrig.hit(a, glbrig.sub(b, a), tri) or 0.0) < 1.0:
                    return True
        return False


def comings_through(model, ones, others):
    """{clip: how many times} one of the surfaces goes through one of the others; two that are joined at rest are left out."""
    ones, others = [Surface(part) for part in ones], [Surface(part) for part in others]
    for surface in (*ones, *others):
        surface.posed(model.points)
    pairs = [(a, b) for a in ones for b in others if a.faces is not b.faces and not a.meets(b)]
    found = {}
    for clip, _key, points in model.moments():
        for surface in {id(s): s for pair in pairs for s in pair}.values():
            surface.posed(points)
        found[clip] = found.get(clip, 0) + sum(a.meets(b) for a, b in pairs)
    return {clip: times for clip, times in found.items() if times}


def tears(model):
    """The pairs of corners on either edge of a tear of light in a body or a cloth: at one height, at the ends of one lit face."""
    lit = [face for face, swatch in zip(model.faces, model.swatches) if swatch.startswith("glow_") and not model.lead[face[0]].startswith(("Eye", "Head"))]
    return {(min(a, b), max(a, b)) for f in lit for a, b in zip(f, (f[1], f[2], f[0])) if abs(model.points[a][1] - model.points[b][1]) < .005}


def hood_of(model):
    """The hood: the widest of the surfaces that go with the head."""
    return max(model.led("Head"), key=lambda part: max(model.points[i][0] for face in part for i in face))


class ShadowFit(unittest.TestCase):
    def test_a_tear_of_light_stays_narrow(self):
        for person in (HOODED, SMALL, CROUCHED, HORNED):
            model = Parts(person)
            across = tears(model)
            self.assertGreater(len(across), 2, person)
            wide = {}
            for clip, _key, points in model.moments():
                wide[clip] = max(wide.get(clip, 0.0), *(math.dist(points[a], points[b]) for a, b in across))
            with self.subTest(person):
                self.assertEqual({clip: round(width, 3) for clip, width in wide.items() if width > WIDEST}, {})

    def test_the_hood_goes_with_the_face(self):
        model = Parts(HOODED)
        hood = hood_of(model)
        rim = sorted({i for face, swatch in zip(model.faces, model.swatches) if face in hood and swatch == "curtain_dark" for i in face})
        head = model.model.names.index("Head")
        self.assertGreater(len(rim), 20)
        slips = {}
        for clip, key, points in model.moments():
            turned = model.model.pose(clip, key)[head]
            slips[clip] = max(slips.get(clip, 0.0), *(math.dist(points[i], glbrig.apply(turned, model.points[i])) for i in rim))
        self.assertEqual({clip: round(slip, 3) for clip, slip in slips.items() if slip > SLIP}, {})

    def test_the_hood_leaves_the_face_and_both_eyes_free(self):
        model = Parts(HOODED)
        hood, head = hood_of(model), model.model.names.index("Head")
        eyes = {i for i, bone in enumerate(model.lead) if bone in EYES}
        # the face is what the head alone holds: the hood and the cloth at the throat are held by the chest too
        face = {i for part in model.led("Head") for f in part for i in f if all(model.lead[j] == "Head" for g in part for j in g)} | eyes
        self.assertGreater(len(face - eyes), 30)
        still = behind(model.points, IDENTITY, hood, face)
        self.assertFalse({i for _aside, i in still} & eyes)
        covered = {}
        for key in samples(model.model.keys("Look")):
            matrices = model.model.pose("Look", key)
            lost = behind(model.skin.place(matrices), matrices[head], hood, face) - still
            if lost:
                covered[key] = len(lost)
        self.assertEqual(covered, {})

    def test_nothing_comes_through_what_the_head_wears(self):
        for person in (HAT_MAN, HOODED, SMALL, CROUCHED, HORNED):
            with self.subTest(person):
                model = Parts(person)
                heads = model.led("Head")
                self.assertEqual(comings_through(model, heads, [p for p in model.parts if p not in model.led("Eye")]), {})

    def test_no_finger_goes_through_the_tatters_of_an_arm(self):
        model = Parts(HORNED)
        blue = {face for face, swatch in zip(model.faces, model.swatches) if swatch == "curtain_dark"}
        tatters = [part for part in model.led("upperarm", "lowerarm") if blue & set(part)]
        self.assertEqual(len(tatters), 6)
        found = comings_through(model, model.led(*FOREARM[1:]), tatters)
        self.assertEqual({clip: times for clip, times in found.items() if times > BRUSH.get(clip, 0)}, {})

    def test_no_garment_shows_the_background_through_it(self):
        for person in (HAT_MAN, HOODED, SMALL, CROUCHED, HORNED):
            model = Parts(person)
            holes = {}
            for clip in model.model.clips:
                keys = model.model.keys(clip) - 1
                for key in {round(keys * part) for part in (0, .35, .7)}:
                    points = model.skin.place(model.model.pose(clip, key))
                    for around, down in VIEWS:
                        cells = seen_through(model, points, around, down)
                        if cells > max(HOLE, holes.get(clip, (0,))[0]):
                            holes[clip] = (cells, key, around, down)
            with self.subTest(person):
                self.assertEqual(holes, {}, "clip: (cells, key, degrees round, degrees down)")

    def test_no_arm_goes_through_the_smoke_on_a_back(self):
        for person in (CROUCHED, HORNED):
            with self.subTest(person):
                model = Parts(person)
                arms, back = model.led(*ARM), model.led("spine", "pelvis")
                bare = [[f for f in part if all(model.lead[i].startswith(("spine", "pelvis")) for i in f)] for part in back]    # not the lap
                lower = [[f for f in arm if all(model.lead[i].startswith(FOREARM) for i in f)] for arm in arms]
                for ones in (arms, [part for part in lower if part]):
                    found, sitting = comings_through(model, ones, back), comings_through(model, ones, bare)
                    found.update({clip: sitting.get(clip, 0) for clip in SITTING})       # sitting, the hands rest on the lap
                    self.assertEqual({clip: times for clip, times in found.items() if times}, {})


def seen_through(model, points, around, down):
    """How many cells of a view show the background through a garment: a face is met there, but only from its back, and engines do not draw that."""
    a, b = math.radians(around), math.radians(down)
    right, up = (math.cos(a), 0.0, -math.sin(a)), (-math.sin(a) * math.sin(b), math.cos(b), -math.cos(a) * math.sin(b))
    flat = [(glbrig.dot(p, right) / CELL + 500.0, glbrig.dot(p, up) / CELL + 500.0) for p in points]
    drawn, turned = {}, {}
    for face in model.faces:
        (ax, ay), (bx, by), (cx, cy) = corners = [flat[i] for i in face]
        fill(drawn if (bx - ax) * (cy - ay) > (by - ay) * (cx - ax) else turned, corners)
    return sum((cells & ~drawn.get(row, 0)).bit_count() for row, cells in turned.items())


def fill(rows, corners):
    """Mark the cells whose middles lie in a triangle; a row of the grid is one whole number, a bit for each cell."""
    ends = list(zip(corners, corners[1:] + corners[:1]))
    for row in range(math.ceil(min(c[1] for c in corners)), math.floor(max(c[1] for c in corners)) + 1):
        across = [ax + (bx - ax) * (row - ay) / (by - ay) for (ax, ay), (bx, by) in ends if (ay <= row) != (by <= row)]
        if across:
            first, last = math.ceil(min(across)), math.floor(max(across))
            if first <= last:
                rows[row] = rows.get(row, 0) | ((1 << (last - first + 1)) - 1) << first


def behind(points, matrix, hood, corners):
    """Which corners are behind the hood for one who stands before the face or a little to its side, as (degrees to the side, corner)."""
    found = set()
    for aside in AROUND:
        a = math.radians(aside)
        way = glbrig.sub(glbrig.apply(matrix, (math.sin(a), 0.0, math.cos(a))), glbrig.apply(matrix, (0.0, 0.0, 0.0)))
        found |= {(aside, i) for i in corners if any((glbrig.hit(points[i], way, [points[j] for j in face]) or 0.0) > 1e-6 for face in hood)}
    return found


if __name__ == "__main__":
    unittest.main()
