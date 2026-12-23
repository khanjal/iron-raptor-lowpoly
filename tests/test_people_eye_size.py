"""A human's eye is neither a saucer nor a bead: the visible white against the width of the head at eye height (a real adult's is about 1/5),
measured from the GLBs. A Grey's eye is all black and far wider, each with limits of its own; the other aliens are not held to any."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from peoplerig import ALIENS, GREYS, PEOPLE, ROOT, Skinned  # noqa: E402

WHITE = "label_white"                    # the swatch only eyes use (kit_body.WHITE)
NARROWEST, WIDEST = 0.16, 0.23
GREY_EYES = {"GP_Grey_01": (.34, .38), "GP_Grey_02": (.365, .405), "GP_Grey_03": (.425, .465), "GP_Grey_04": (.34, .38), "GP_Grey_05": (.425, .465),
             "GP_Grey_06": (.305, .345)}          # the narrowest and the widest each may be


def on_head(model, face):
    return all(model.lead[i] == "Head" for i in face)


def largest_surface(faces):
    """The connected set with the most faces: the head, not an ear or the nose."""
    root = {}

    def find(a):
        while root.setdefault(a, a) != a:
            root[a] = root[root[a]]
            a = root[a]
        return a

    for a, b, c in faces:
        root[find(b)] = find(a)
        root[find(c)] = find(a)
    found = {}
    for face in faces:
        found.setdefault(find(face[0]), []).append(face)
    return max(found.values(), key=len)


def crossings(points, faces, height):
    """The x of every point where an edge of the faces passes through the height."""
    for face in faces:
        for i, j in zip(face, face[1:] + face[:1]):
            a, b = points[i], points[j]
            if (a[1] - height) * (b[1] - height) <= 0 and abs(a[1] - b[1]) > 1e-9:
                yield a[0] + (b[0] - a[0]) * (height - a[1]) / (b[1] - a[1])


def eye_to_face(model):
    faces = [(tuple(f), s) for f, s in zip(model.faces, model.swatches) if on_head(model, f)]
    left = [model.points[i] for f, name in faces if name == WHITE for i in f if model.points[i][0] > 0]
    height = (min(p[1] for p in left) + max(p[1] for p in left)) / 2
    head = largest_surface([f for f, name in faces if name.startswith("skin")])
    xs = list(crossings(model.points, head, height))
    return (max(p[0] for p in left) - min(p[0] for p in left)) / (max(xs) - min(xs))


def grey_eye_to_face(model):
    """The same of a Grey: its left eye is the largest black surface of the head that lies on that side (the mouth's line crosses the middle)."""
    first = {}
    whole = [first.setdefault(tuple(round(c, 5) for c in p), i) for i, p in enumerate(model.points)]
    faces = [(tuple(whole[i] for i in f), s) for f, s in zip(model.faces, model.swatches) if on_head(model, f)]
    eye = largest_surface([f for f, name in faces if name == "black" and min(model.points[i][0] for i in f) > .002])
    left = [model.points[i] for f in eye for i in f]
    height = (min(p[1] for p in left) + max(p[1] for p in left)) / 2
    xs = list(crossings(model.points, largest_surface([f for f, _name in faces]), height))
    return (max(p[0] for p in left) - min(p[0] for p in left)) / (max(xs) - min(xs))


class PeopleEyeSize(unittest.TestCase):
    def test_every_human_eye_is_in_proportion(self):
        for person in PEOPLE:
            if person["id"] in (*ALIENS, *GREYS):
                continue
            path = ROOT / "site" / person["glb"]
            for mesh in range(len(Skinned(path).model.doc["meshes"])):
                with self.subTest(person=person["id"], mesh=mesh):
                    ratio = eye_to_face(Skinned(path, mesh))
                    self.assertTrue(NARROWEST <= ratio <= WIDEST, f"eye / face width {ratio:.3f}")

    def test_every_grey_has_the_eyes_it_was_drawn_with(self):
        self.assertEqual(set(GREY_EYES), set(GREYS))
        for pid, (narrowest, widest) in GREY_EYES.items():
            with self.subTest(pid):
                ratio = grey_eye_to_face(Skinned(ROOT / "site" / "models" / f"{pid}.glb"))
                self.assertTrue(narrowest <= ratio <= widest, f"eye / face width {ratio:.3f}")


if __name__ == "__main__":
    unittest.main()
