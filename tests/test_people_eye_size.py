"""A human's eye is neither a saucer nor a bead: the visible white against the width of the head at eye height (a real adult's is about 1/5),
measured from the GLBs. The aliens with bodies of their own have eyes of their own and are not held to it."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from peoplerig import ALIENS, PEOPLE, ROOT, Skinned  # noqa: E402

WHITE = "label_white"                    # the swatch only eyes use (kit_body.WHITE)
NARROWEST, WIDEST = 0.16, 0.23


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


class PeopleEyeSize(unittest.TestCase):
    def test_every_human_eye_is_in_proportion(self):
        for person in PEOPLE:
            if person["id"] in ALIENS:
                continue
            path = ROOT / "site" / person["glb"]
            for mesh in range(len(Skinned(path).model.doc["meshes"])):
                with self.subTest(person=person["id"], mesh=mesh):
                    ratio = eye_to_face(Skinned(path, mesh))
                    self.assertTrue(NARROWEST <= ratio <= WIDEST, f"eye / face width {ratio:.3f}")


if __name__ == "__main__":
    unittest.main()
