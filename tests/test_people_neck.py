"""No background between the collar, the neck and the skull, however the head is turned or the body moves."""

import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glbrig  # noqa: E402
from peoplerig import people  # noqa: E402


class PeopleNeck(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models = people()

    def test_no_background_between_collar_neck_and_skull(self):
        for name, model in self.models.items():
            for yaw, pitch in ((0, 0), (70, 0), (-70, 0), (0, 35), (0, -40)):
                self.assertEqual(background(model, model.turned(yaw, pitch))[:4], [], f"{name} head {yaw}, {pitch}")
            for clip in model.model.clips:
                keys = model.model.keys(clip)
                for key in (keys // 4, 3 * keys // 4):
                    posed = model.skinned(model.pose(clip, key))
                    self.assertEqual(background(model, posed)[:4], [], f"{name} {clip} key {key}")


class Screen:
    """The faces as seen along one way: only those whose outline on a screen across it holds a ray's start can be met by it."""

    def __init__(self, points, faces, way):
        flat = (1.0, 0.0, 0.0) if abs(way[0]) < .9 * math.hypot(*way) else (0.0, 1.0, 0.0)
        self.across = glbrig.cross(way, flat)
        self.up = glbrig.cross(way, self.across)
        self.boxes = []
        for face in faces:
            u, v = zip(*(self.spot(points[i]) for i in face))
            self.boxes.append((min(u) - 1e-9, max(u) + 1e-9, min(v) - 1e-9, max(v) + 1e-9, face))

    def spot(self, p):
        return glbrig.dot(p, self.across), glbrig.dot(p, self.up)

    def near(self, origin):
        u, v = self.spot(origin)
        return [face for left, right, low, high, face in self.boxes if left <= u <= right and low <= v <= high]


def seen(points, faces, origin, way):
    """Whether the ray meets any triangle."""
    for face in faces:
        t = glbrig.hit(origin, way, [points[i] for i in face])
        if t is not None and t > 0.0:
            return True
    return False


def background(model, points):
    """The places of the neck that show background: rays from the side, the back, back three-quarter and below, through the neck itself from its
    root up into the skull."""
    neck = [p for p, lead in zip(model.points, model.lead) if lead == "neck_01"]
    middle = tuple(sum(c) / len(neck) for c in zip(*neck))
    r = (max(p[0] for p in neck) - min(p[0] for p in neck)) / 2
    low, high = middle[1] - 2 * r, middle[1] + 4 * r
    near = [f for f in model.faces if any(low <= model.points[i][1] <= high for i in f)]      # by where they are at rest: a clip moves the whole body
    views = ((1.0, 0.0, 0.0), (0.0, 0.0, 1.0), (.75, -.1, 1.0), (.3, 1.0, .2))
    screens = [Screen(points, near, tuple(-v for v in view)) for view in views]
    found = []
    for up in (-.3, 0.0, .3, .6, .9, 1.2):
        for back in (0.0, -.15, -.3):
            spot = carried(model, points, (middle[0] + .2 * r, middle[1] + up * r, middle[2] + back * r))
            for view, screen in zip(views, screens):
                origin = tuple(s + v * 2.0 for s, v in zip(spot, view))
                if not seen(points, screen.near(origin), origin, tuple(-v for v in view)):
                    found.append((up, back, view))
    return found


def carried(model, points, spot):
    """Where a place in the neck has gone: as the skin round it at rest has, on average."""
    near = sorted(range(len(model.points)), key=lambda i: math.dist(model.points[i], spot))[:10]
    return tuple(s + sum(points[i][k] - model.points[i][k] for i in near) / len(near) for k, s in enumerate(spot))


if __name__ == "__main__":
    unittest.main()
