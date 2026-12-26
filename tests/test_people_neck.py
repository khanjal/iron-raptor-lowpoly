"""No background between the collar, the neck and the skull, however the head is turned or the body moves."""

import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glbrig  # noqa: E402
from peoplerig import PALETTE, PEOPLE, people, surfaces  # noqa: E402


HATS = ("GP_Sheriff_01", "GP_Grandparent_01", "GP_Farmer_01", "GP_Worker_01")
HEIGHTS = (-.3, 0.0, .3, .6, .9, 1.2)          # places up the neck, in half widths of it
LYING = ("LieDown", "Sleep", "GetUp")          # looked at with the chest stood up again: the places and the views are those of an upright body
BENT = {"GP_Shadow_05": HEIGHTS[:3]}          # its head hangs in front of the shoulders, so there is open air over the neck


def under_the_hat(model):
    """The places, looking up at a hat from the front round to the sides, where only the backs of faces are met, so that one sees through."""
    head = [f for f in model.faces if model.lead[f[0]] in ("Head", "neck_01")]
    brow = model.at("Head")[1]
    top = max(model.points[i][1] for f in head for i in f)
    found = []
    for around in (-90, -60, -30, 0, 30, 60, 90):
        for up in (25, 40, 55):
            found += [(around, up, spot) for spot in seen_through(model.points, head, around, up, (brow + .45 * (top - brow), top), model.at("Head")[2])]
    return found


def seen_through(points, faces, around, up, heights, depth):
    """Rays of one view, on a grid across the band of the hat, that meet the backs of faces and nothing else."""
    a, e = math.radians(around), math.radians(up)
    way = (-math.sin(a) * math.cos(e), math.sin(e), -math.cos(a) * math.cos(e))
    screen = Screen(points, faces, way)
    out = []
    for column in range(-24, 25):
        for row in range(25):
            aim = (column * .0075 * math.cos(a), heights[0] + (heights[1] - heights[0]) * row / 24, depth - column * .0075 * math.sin(a))
            origin = tuple(t - 2.0 * w for t, w in zip(aim, way))
            met = [face for face in screen.near(origin) if (glbrig.hit(origin, way, [points[i] for i in face]) or 0) > 0]
            if met and all(away([points[i] for i in face], way) for face in met):
                out.append((column, row))
    return out


def away(tri, way):
    """Whether the triangle faces along the ray, so that it is not drawn and one sees past it."""
    return glbrig.dot(glbrig.cross(glbrig.sub(tri[1], tri[0]), glbrig.sub(tri[2], tri[0])), way) > 0


class PeopleNeck(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models = people()

    def test_nothing_is_seen_through_between_hair_and_hat(self):
        for name, model in self.models.items():
            if name.split("#")[0] in HATS:
                self.assertEqual(under_the_hat(model)[:4], [], name)

    def test_no_background_between_collar_neck_and_skull(self):
        for name, model in self.models.items():
            heights = BENT.get(name.split("#")[0], HEIGHTS)
            for yaw, pitch in ((0, 0), (70, 0), (-70, 0), (0, 35), (0, -40)):
                self.assertEqual(background(model, model.turned(yaw, pitch), hair(name), heights)[:4], [], f"{name} head {yaw}, {pitch}")
            for clip in model.model.clips:
                keys = model.model.keys(clip)
                for key in (keys // 4, 3 * keys // 4):
                    posed = model.skinned(model.pose(clip, key))
                    if clip in LYING:
                        posed = upright(posed, model.pose(clip, key)[model.model.names.index("spine_03")])
                    self.assertEqual(background(model, posed, hair(name), heights)[:4], [], f"{name} {clip} key {key}")


def upright(points, chest):
    """Posed points moved as one so that the chest (its skinning matrix) is where it is at rest."""
    size = sum(row[0] ** 2 for row in chest[:3])
    return [tuple(sum(row[k] * (p[i] - row[3]) for i, row in enumerate(chest[:3])) / size for k in range(3)) for p in points]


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


def hair(name):
    """The swatches of the hair of the person named "id#mesh"."""
    asset = next(a for a in PEOPLE if a["id"] == name.split("#")[0])
    return {PALETTE[part["swatch"]] for part in asset.get("paintable", ()) if part["part"] == "Hair"}


def background(model, points, hairs=(), heights=HEIGHTS):
    """The places of the neck that show background: rays from the side, the back, back three-quarter and below, through the neck itself from its
    root up into the skull. Long hair hangs partly with the neck's bone and is no part of the neck: it is left out of where the neck is, and so are
    thin blades."""
    bare = {i for face, swatch in zip(model.faces, model.swatches) if swatch not in hairs for i in face}
    place = [tuple(round(c, 5) for c in p) for p in model.points]
    for surface in surfaces(model, place.__getitem__):
        if max(model.points[i][0] for i in surface) - min(model.points[i][0] for i in surface) < .02:    # nor thin blades (a lizard's crest)
            bare -= surface
    neck = [p for i, (p, lead) in enumerate(zip(model.points, model.lead)) if lead == "neck_01" and i in bare]
    middle = tuple(sum(c) / len(neck) for c in zip(*neck))
    r = (max(p[0] for p in neck) - min(p[0] for p in neck)) / 2
    low, high = middle[1] - 2 * r, middle[1] + 4 * r
    near = [f for f in model.faces if any(low <= model.points[i][1] <= high for i in f)]      # by where they are at rest: a clip moves the whole body
    views = ((1.0, 0.0, 0.0), (0.0, 0.0, 1.0), (.75, -.1, 1.0), (.3, 1.0, .2))
    screens = [Screen(points, near, tuple(-v for v in view)) for view in views]
    found = []
    for up in heights:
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
