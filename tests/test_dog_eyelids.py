"""The animals' eyelids (art/scripts/pet_lids.py): two bones under the head, a cap for each eye. Open, the lid is turned down and set back inside
the skull and the eye is bare; turned CLOSE degrees about the bone's X axis and slid forward by the bone's length (the manifest's `eyelids`) it
covers the eye, no larger than 1.15 of it. The dogs shut them all through Sleep and at the end of LieDown; every other clip, and every clip of an
animal that has neither, holds them open; no vertex moves in steps on the way down."""

import json
import math
import sys
import unittest
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from aliendepth import _nearest  # noqa: E402
from fastskin import Skinning  # noqa: E402
from peoplerig import ROOT, Skinned, surfaces  # noqa: E402
from tests.test_dog_rest import DOGS  # noqa: E402
from tests.test_planted_feet import depth  # noqa: E402
from tools.paints import palette_entries  # noqa: E402

CLOSE = -160.0                 # degrees, about each lid bone's +X
BONES = ("eyelid_l", "eyelid_r")
# the animals that only carry the lids (they have no clip that shuts them), with the colours their eyes are drawn in
CAT_INKS = ("rubber", "enamel_white")
OTHERS = {
    "GN_Horse_faceted_01": ("shadow", "enamel_white"), "GN_Cow_faceted_01": (*CAT_INKS, "bark"), "GN_Pig_faceted_01": (*CAT_INKS, "fabric_pink"),
    "GN_Goat_faceted_01": (*CAT_INKS, "paint_yellow"), "GN_Sheep_faceted_01": (*CAT_INKS, "paint_yellow"),
    "GN_Fox_faceted_01": (*CAT_INKS, "paint_yellow"), "GN_CatTabby_faceted_01": (*CAT_INKS, "corn_green"),
    "GN_CatCalico_faceted_01": (*CAT_INKS, "corn_green"), "GN_CatTuxedo_faceted_01": (*CAT_INKS, "paint_yellow"),
    "GN_CatSiamese_faceted_01": (*CAT_INKS, "tile_blue"), "GN_CatKitten_faceted_01": (*CAT_INKS, "tile_blue"),
}
PAINTED = tuple(a for a in OTHERS if "_Cat" in a)          # eyes that are colour in the head's own faces
ASSETS = {a["id"]: a for a in json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))["assets"] if a["id"] in (*DOGS, *OTHERS)}
LID_TRIANGLES = 96             # both lids
SHUTTING = 0.7                 # of LieDown: the eyes are still open here
SHELL = 0.001                  # metres: how far off the face a painted eye's shut lid may stand
SKIN = 0.0001                  # metres: a point of a hidden lid may lie this far proud of the skin
BROW = 0.001                   # metres: how far out of the head a lid on its way may stand above where it reaches shut
WIDEST = 1.15                  # the shut cap's radius, as a share of the eye's
TWO_COLOURS = ("GN_DogStray_faceted_01", "GN_CatCalico_faceted_01")        # a dark patch over one eye
OFF = 0.5                      # degrees
EYE = 0.035                    # metres: an eye's parts are this near the line its lid looks along (a dog as drawn, before its scale)
TILTS = (0.0, 20.0, -20.0)     # degrees off that line, across and up: where the eye is looked at from
STEP = 0.01                    # metres: how much further than in both keys beside it a vertex may move in one key of LieDown


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def minus(a, b):
    return tuple(x - y for x, y in zip(a, b))


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def hits(start, way, triangle):
    """Whether the ray from `start` along `way` crosses the triangle."""
    a, b, c = triangle
    e1, e2 = minus(b, a), minus(c, a)
    p = cross(way, e2)
    det = dot(e1, p)
    if abs(det) < 1e-12:
        return False
    s = minus(start, a)
    u = dot(s, p) / det
    q = cross(s, e1)
    v = dot(way, q) / det
    return u >= 0.0 and v >= 0.0 and u + v <= 1.0 and dot(e2, q) / det > 0.0


def joint_frame(model, name):
    """(the joint's place, its axes) at rest, in the mesh's space."""
    n = model.model.names.index(name)
    m = model.model.inverse[n]
    rows = [m[r][:3] for r in range(3)]
    det = dot(rows[0], cross(rows[1], rows[2]))
    inverse = list(zip(*(tuple(v / det for v in cross(rows[(r + 1) % 3], rows[(r + 2) % 3])) for r in range(3))))
    place = tuple(-dot(inverse[r], (m[0][3], m[1][3], m[2][3])) for r in range(3))
    axes = [tuple(inverse[r][c] for r in range(3)) for c in range(3)]
    return place, [tuple(v / math.sqrt(dot(a, a)) for v in a) for a in axes]


def turned(point, centre, axis, degrees):
    """`point` turned about the line through `centre` along the unit `axis`."""
    v, a = minus(point, centre), math.radians(degrees)
    w, along = cross(axis, v), dot(axis, v)
    return tuple(centre[i] + v[i] * math.cos(a) + w[i] * math.sin(a) + axis[i] * along * (1 - math.cos(a)) for i in range(3))


def angles(model, clip, bone):
    """The degrees the bone is turned about its own X axis from rest, at every key."""
    node = model.model.joints[model.model.names.index(bone)]
    x, y, z, w = model.model.doc["nodes"][node].get("rotation", (0, 0, 0, 1))
    out = []
    for qx, qy, qz, qw in model.model.clips[clip][(node, "rotation")][1]:
        # rest^-1 * q: its x and w
        rx = w * qx - x * qw - y * qz + z * qy
        rw = w * qw + x * qx + y * qy + z * qz
        sign = 1.0 if rw >= 0 else -1.0
        out.append(math.degrees(2.0 * math.atan2(sign * rx, sign * rw)))
    return out


class Eyes:
    """One animal's lids, eyes and head. inks: the colours of an eye that is not a dog's; painted: the eye is colour on the head."""

    def __init__(self, model, scale, shift, inks=None, painted=False):
        self.model, self.shift, self.painted = model, shift, painted
        pieces = surfaces(model, lambda i: i)
        head = [p for p in pieces if model.lead[min(p)] == "Head"]
        self.head = max(head, key=len)
        self.head_faces = [f for f in model.faces if f[0] in self.head]
        self.lids = {}
        for bone in BONES:
            at, axes = joint_frame(model, bone)
            lid = {i for i, lead in enumerate(model.lead) if lead == bone}
            way = axes[1]
            far = max(math.dist(model.points[i], at) for i in lid)
            seat = tuple(a + w * shift for a, w in zip(at, way))
            behind = tuple(a - w * 0.03 for a, w in zip(seat, way))          # the eye reaches back into the head, past a short hinge
            eye = [p for p in head if p is not self.head
                   and all(off_line(model.points[i], behind, way) < EYE * scale and math.dist(model.points[i], seat) < far + 0.01 for i in p)]
            verts = sorted(set().union(*eye)) if eye else []
            if inks:                                                     # by colour, within the shut cap's reach of where the eye sits
                turn = {i: tuple(p + w * shift for p, w in zip(turned(model.points[i], at, axes[0], CLOSE), way)) for i in lid}
                reach = max(math.dist(p, seat) for p in turn.values())
                verts = sorted({i for n, f in enumerate(model.faces) if f[0] not in lid and model.lead[f[0]] == "Head" and model.swatches[n] in inks
                                and all(math.dist(model.points[k], seat) < reach for k in f) for i in f})
            self.lids[bone] = (at, axes, lid, [f for f in model.faces if f[0] in lid], verts)

    def proud(self, lid, points=None):
        """How far the furthest point of the lid (at rest, or as `points` places it) stands outside the head."""
        points = points or self.model.points
        outside = lid - set(depth(points, lid, self.head_faces))
        return max((min(_nearest(points[i], *(points[k] for k in f)) for f in self.head_faces) for i in outside), default=0.0)

    def seat(self, bone):
        """Where the eye sits on the head: the bone's length forward of its hinge."""
        at, (_, way, _), _, _, _ = self.lids[bone]
        return tuple(a + w * self.shift for a, w in zip(at, way))

    def placed(self, bone, share):
        """The lid's points `share` of the way to shut: turned, and in the second half of the turn slid forward."""
        at, (side, way, _), lid, _, _ = self.lids[bone]
        slide = self.shift * min(1.0, max(0.0, 2.0 * share - 1.0))
        return {i: tuple(p + w * slide for p, w in zip(turned(self.model.points[i], at, side, CLOSE * share), way)) for i in lid}

    def bare(self, bone, share):
        """The share of the lines of sight to the eye's outward points that no lid face crosses."""
        at, (side, way, _), lid, faces, eye = self.lids[bone]
        points = self.placed(bone, share)
        triangles = [tuple(points[i] for i in f) for f in faces]
        seen = [i for i in eye if dot(minus(self.model.points[i], at), way) > 0.0]
        front = max(dot(minus(self.model.points[i], at), way) for i in seen)
        if not self.painted:                                          # a disc's face, not its sides or back
            seen = [i for i in seen if dot(minus(self.model.points[i], at), way) > front - 0.006]
        total = open_ = 0
        up = cross(way, side)
        for tilt in TILTS:
            for axis in (side, up):
                look = turned(way, (0, 0, 0), axis, tilt)
                for i in seen:
                    total += 1
                    open_ += not any(hits(self.model.points[i], look, t) for t in triangles)
        return open_ / total


def off_line(point, at, way):
    v = minus(point, at)
    along = dot(v, way)
    return math.sqrt(max(0.0, dot(v, v) - along * along)) if along > 0.0 else math.inf


LASH_APART = 15.0              # CIE L*: how far the shut eye's line is from its lid in lightness, in every coat


def lightness(colour):
    linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in (int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5))]
    y = dot((0.2126, 0.7152, 0.0722), linear)
    return 116 * y ** (1 / 3) - 16 if y > 0.008856 else 903.3 * y


class Eyelids(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models = {aid: Skinned(ROOT / "site" / ASSETS[aid]["glb"]) for aid in ASSETS}
        cls.eyes = {}
        for aid, model in cls.models.items():
            height = max(p[1] for p in model.points)
            cls.eyes[aid] = Eyes(model, max(1.0, height / 0.759), ASSETS[aid]["eyelids"]["shift"], OTHERS.get(aid), aid in PAINTED)

    def test_in_every_coat_the_lash_line_shows(self):
        entries = palette_entries()
        names = [name for name, _ in entries]
        for aid in OTHERS:
            model = self.models[aid]
            lids = [n for n, f in enumerate(model.faces) if model.lead[f[0]] in BONES]
            lines = set()
            for bone in BONES:
                colours = Counter(model.swatches[n] for n in lids if model.lead[model.faces[n][0]] == bone)
                (lid, _), (lash, _) = colours.most_common()
                lines.add(lash)
                for preset in ASSETS[aid]["paints"]:
                    shown = [lightness(preset["swap"].get(str(names.index(n)), entries[names.index(n)][1])) for n in (lid, lash)]
                    with self.subTest(aid, bone=bone, preset=preset["name"]):
                        self.assertGreaterEqual(abs(shown[0] - shown[1]), LASH_APART)
            with self.subTest(aid):                                       # a swatch of its own, so a preset can recolour it
                self.assertFalse(lines & {model.swatches[n] for n in range(len(model.faces)) if n not in set(lids)})

    def test_each_lid_has_a_bone_under_the_head(self):
        for aid, model in self.models.items():
            with self.subTest(aid):
                nodes, names = model.model.doc["nodes"], model.model.names
                head = model.model.joints[names.index("Head")]
                for bone in BONES:
                    self.assertIn(model.model.joints[names.index(bone)], nodes[head]["children"])
                if aid not in PAINTED:                    # a painted eye's lid is cut along the head's faces
                    self.assertEqual(sum(model.lead[f[0]] in BONES for f in model.faces), LID_TRIANGLES)

    def test_the_left_lid_is_the_right_one_mirrored(self):
        for aid, model in self.models.items():
            left, right = (sorted(tuple(round(c, 4) for c in model.points[i]) for i, lead in enumerate(model.lead) if lead == bone) for bone in BONES)
            with self.subTest(aid):
                self.assertEqual(left, sorted((-x + 0.0, y, z) for x, y, z in right))

    def test_on_its_way_a_lid_stays_under_the_brow(self):
        for aid, eyes in self.eyes.items():
            for bone, (at, (side, way, _), lid, _, _) in eyes.lids.items():
                up = cross(way, side)
                # a slanted, painted eye's lid is turned about a level line, so a corner of it passes a hair above where it shuts
                top = max(dot(minus(p, at), up) for p in eyes.placed(bone, 1.0).values()) + (0.001 if eyes.painted else 0.0001)
                worst = 0.0
                for share in (0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9):
                    points = dict(enumerate(eyes.model.points))
                    points.update(eyes.placed(bone, share))
                    worst = max(worst, eyes.proud({i for i in lid if dot(minus(points[i], at), up) > top}, points))
                with self.subTest(aid, bone=bone):
                    self.assertLessEqual(worst, BROW)

    def test_shut_the_lid_is_little_wider_than_the_eye(self):
        for aid, eyes in self.eyes.items():
            for bone, (_, (side, way, _), _, _, eye) in eyes.lids.items():
                seat, up = eyes.seat(bone), cross(way, side)
                across, high = (max(abs(dot(minus(eyes.model.points[i], seat), axis)) for i in eye) for axis in (side, up))
                def widest(points):
                    return max(math.hypot(dot(minus(p, seat), side) / across, dot(minus(p, seat), up) / high) for p in points)

                with self.subTest(aid, bone=bone):
                    self.assertLessEqual(widest(eyes.placed(bone, 1.0).values()) / widest(eyes.model.points[i] for i in eye), WIDEST)

    def test_a_painted_eye_s_shut_lid_never_cuts_through_the_face(self):
        for aid in PAINTED:
            eyes = self.eyes[aid]
            for bone, (_, (_, way, _), _, faces, _) in eyes.lids.items():
                points = eyes.placed(bone, 1.0)
                samples = [tuple((a * points[i][k] + b * points[j][k] + (4 - a - b) * points[h][k]) / 4 for k in range(3))
                           for i, j, h in faces for a in range(5) for b in range(5 - a)]          # its corners, its rim and between
                every = [*eyes.model.points, *samples]
                under = depth(every, range(len(eyes.model.points), len(every)), eyes.head_faces)
                high = max(min(_nearest(p, *(eyes.model.points[k] for k in f)) for f in eyes.head_faces) for p in samples)
                with self.subTest(aid, bone=bone):
                    self.assertFalse(under, "the lid sinks into the head")
                    self.assertLessEqual(high, SHELL, "the lid stands off the face")

    def test_both_lids_are_one_colour(self):
        for aid, model in self.models.items():
            left, right = ({model.swatches[n] for n, f in enumerate(model.faces) if model.lead[f[0]] == bone} for bone in BONES)
            with self.subTest(aid):
                self.assertEqual(left != right, aid in TWO_COLOURS)

    def test_open_the_eye_is_bare_and_the_lid_out_of_sight(self):
        for aid, eyes in self.eyes.items():
            for bone, (_, _, lid, _, eye) in eyes.lids.items():
                with self.subTest(aid, bone=bone):
                    self.assertGreater(len(eye), 8, "no eye under the lid")
                    self.assertEqual(eyes.bare(bone, 0.0), 1.0)
                    self.assertLessEqual(eyes.proud(lid), SKIN, "a lid shows when open")

    def test_shut_the_lid_covers_the_eye(self):
        for aid, eyes in self.eyes.items():
            for bone in BONES:
                with self.subTest(aid, bone=bone):
                    self.assertEqual(eyes.bare(bone, 1.0), 0.0)

    def test_the_clips_shut_and_open_the_eyes(self):
        for aid, model in self.models.items():
            for bone in BONES:
                for clip in ASSETS[aid]["clips"]:
                    turns = angles(model, clip, bone)
                    with self.subTest(aid, bone=bone, clip=clip):
                        if clip == "Sleep":
                            self.assertLess(max(abs(a - CLOSE) for a in turns), OFF)
                        elif clip == "LieDown":
                            early = turns[:int(SHUTTING * (len(turns) - 1))]
                            self.assertLess(max(abs(a) for a in early), OFF, "shut too soon")
                            self.assertLess(abs(turns[-1] - CLOSE), OFF, "not shut at the end")
                            self.assertLessEqual(max(b - a for a, b in zip(turns, turns[1:])), OFF, "blinks")
                        else:
                            self.assertLess(max(abs(a) for a in turns), OFF)

    def test_shut_the_lid_has_slid_forward_by_the_bone(self):
        for aid in DOGS:
            model = self.models[aid]
            scale = next((n.get("scale", (1.0,))[0] for n in model.model.doc["nodes"] if n.get("name", "").endswith("_Rig")), 1.0)
            for bone in BONES:
                node = model.model.joints[model.model.names.index(bone)]
                rest = model.model.doc["nodes"][node]["translation"]
                moved = [math.dist(key, rest) for key in model.model.clips["Sleep"][(node, "translation")][1]]
                with self.subTest(aid, bone=bone):
                    for distance in moved:
                        self.assertAlmostEqual(distance * scale, ASSETS[aid]["eyelids"]["shift"], delta=0.0002)

    def test_lying_down_no_vertex_moves_in_steps(self):
        for aid in DOGS:
            model = self.models[aid]
            skin = Skinning(model.points, model.held, range(len(model.points)))
            placed = [skin.place(model.model.pose("LieDown", key)) for key in range(model.model.keys("LieDown"))]
            moved = [[math.dist(a, b) for a, b in zip(first, second)] for first, second in zip(placed, placed[1:])]
            worst = max((now - max(before, after), key + 1) for key, rows in enumerate(zip(moved, moved[1:], moved[2:])) for before, now, after in zip(*rows))
            with self.subTest(aid):
                self.assertLessEqual(worst[0], STEP, f"a step at key {worst[1]}")


if __name__ == "__main__":
    unittest.main()
