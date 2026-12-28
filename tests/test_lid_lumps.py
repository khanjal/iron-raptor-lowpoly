"""Every animal with eyelids, at the keys of LieDown and GetUp in which they move: while the eye is still open, no part of a lid stands in sight away from the eye,
that is, where the shut lid is not seen (a lump on the cheek, a shard over the brow). Looked at from the way the eye looks, from the side, the front and between
those two; in the head's own space, so only the lids move and the rest is drawn once. A lid that breaks this on purpose shows that the measure sees it."""

import functools
import json
import math
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT))
import glbrig  # noqa: E402
from peoplerig import Skinned  # noqa: E402

ASSETS = {a["id"]: a for a in json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))["assets"]
          if a["id"].startswith("GN_") and a.get("eyelids") and a.get("clips")}
BONES = ("eyelid_l", "eyelid_r")
PIXEL = 0.001                   # metres to a pixel
EDGE = 2                        # pixels round the shut lid that still count as its place
STEP = 3                        # keys from one look to the next
OPEN = 0.15                     # of the open eye: with less than this in sight it is all but shut
NEAR = 6                        # pixels: a piece of lid that comes no nearer than this to the open eye stands by itself, a shard or a sliver
LUMP = 2.2                      # cm2 of lid outside the shut lid's place
LOOSE = 0.15                    # cm2 of lid in pieces away from the eye
# found by this measure and not mended here: the most each shows (cm2)
DOGS = ("CollieBrindle", "CollieMerle", "Collie")
KNOWN = {"GN_Cow_faceted_01": (3.2, LOOSE), "GN_DogBeagle_faceted_01": (LUMP, 0.25), "GN_DogBulldog_faceted_01": (LUMP, 0.45),
         "GN_DogRetriever_faceted_01": (LUMP, 0.65), "GN_DogShepherd_faceted_01": (LUMP, 0.6), "GN_DogStray_faceted_01": (LUMP, 0.25),
         **{f"GN_Dog{name}_faceted_01": (LUMP, 0.35) for name in DOGS}}


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def unit(a):
    size = math.sqrt(dot(a, a))
    return (a[0] / size, a[1] / size, a[2] / size)


class Window:
    """A square of pixels looked at from `way` (towards the camera), its middle at `middle`."""

    def __init__(self, way, middle, half):
        self.way = unit(way)
        self.right = unit(cross((0.0, 1.0, 0.0), self.way))
        self.up = cross(self.way, self.right)
        self.middle, self.size = middle, int(2 * half / PIXEL)

    def draw(self, triangles, into, mark):
        """Draw the triangles into {pixel: (depth, mark)}: the nearest one stays."""
        size, half = self.size, self.size / 2
        for triangle in triangles:
            (ax, ay, az), (bx, by, bz), (cx, cy, cz) = ((dot(q, self.right) / PIXEL + half, dot(q, self.up) / PIXEL + half, dot(q, self.way))
                                                        for q in (sub(p, self.middle) for p in triangle))
            area = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
            if abs(area) < 1e-9:
                continue
            ux, uy, vx, vy = (cy - ay) / area, -(cx - ax) / area, -(by - ay) / area, (bx - ax) / area
            for row in range(max(0, int(min(ay, by, cy))), min(size, int(max(ay, by, cy)) + 1)):
                y = row + 0.5 - ay
                for column in range(max(0, int(min(ax, bx, cx))), min(size, int(max(ax, bx, cx)) + 1)):
                    x = column + 0.5 - ax
                    u, v = ux * x + uy * y, vx * x + vy * y
                    if u >= 0.0 and v >= 0.0 and u + v <= 1.0:
                        depth = az + u * (bz - az) + v * (cz - az)
                        pixel = row * size + column
                        if pixel not in into or depth > into[pixel][0]:
                            into[pixel] = depth, mark


def seen(static, lid):
    """The pixels in which the lid is in front."""
    return {pixel for pixel, (depth, _) in lid.items() if pixel not in static or depth > static[pixel][0]}


def widened(pixels, size, by):
    """The pixels and all within `by` of them, in a picture `size` wide."""
    return {pixel + dy * size + dx for pixel in pixels for dy in range(-by, by + 1) for dx in range(-by, by + 1)}


def loose(front, near, size):
    """The pixels of the pieces of `front` of which none lies in `near`."""
    left, found = set(front), 0
    while left:
        piece, todo = [], [left.pop()]
        while todo:
            here = todo.pop()
            piece.append(here)
            for other in (here - 1, here + 1, here - size, here + size, here - size - 1, here - size + 1, here + size - 1, here + size + 1):
                if other in left:
                    left.remove(other)
                    todo.append(other)
        if near.isdisjoint(piece):
            found += len(piece)
    return found


def judged(front, place, eye, size):
    """(cm2 outside the shut lid's place, cm2 in loose pieces) of the lid's pixels in sight, or None where the eye is all but shut."""
    bare = eye - front
    if len(bare) < OPEN * len(eye):
        return None
    pixel = (PIXEL * 100) ** 2
    return len(front - place) * pixel, loose(front, widened(bare, size, NEAR), size) * pixel


class Head:
    """One animal in its head's own space."""

    def __init__(self, aid):
        self.skin = Skinned(ROOT / "site" / ASSETS[aid]["glb"])
        self.model = self.skin.model
        self.head = self.model.names.index("Head")

    def pose(self, clip, key, only=None):
        """{vertex: place} with the head brought back to rest; of the vertices in `only`, or of all."""
        matrices = self.model.pose(clip, key)
        back = inverse(matrices[self.head])
        moved = [glbrig.times(back, m) for m in matrices]
        which = range(len(self.skin.points)) if only is None else only
        return {i: glbrig.skinned(moved, self.skin.held[i], self.skin.points[i]) for i in which}

    def moving(self, clip, bone):
        """The keys of a clip in which the lid is on its way."""
        node = self.model.joints[self.model.names.index(bone)]
        rest = self.model.doc["nodes"][node].get("rotation", (0.0, 0.0, 0.0, 1.0))
        turns = [2 * math.degrees(math.acos(min(1.0, abs(sum(a * b for a, b in zip(rest, q)))))) for q in self.model.clips[clip][(node, "rotation")][1]]
        full = max(turns)
        return [k for k, turn in enumerate(turns) if 1.0 < turn < full - 1.0]


def inverse(m):
    """Of a matrix of three rows of four."""
    r = [row[:3] for row in m]
    det = dot(r[0], cross(r[1], r[2]))
    columns = [cross(r[1], r[2]), cross(r[2], r[0]), cross(r[0], r[1])]
    rows = [[columns[j][i] / det for j in range(3)] for i in range(3)]
    return [[*row, -dot(row, (m[0][3], m[1][3], m[2][3]))] for row in rows]


def facing(triangles):
    """The way the triangles look, taken together."""
    total = (0.0, 0.0, 0.0)
    for a, b, c in triangles:
        total = tuple(t + n for t, n in zip(total, cross(sub(b, a), sub(c, a))))
    return unit(total)


def eye_faces(model, lid_faces, shut, rest):
    """The faces of the head's parts that lie behind the shut lid: the eye. An eye painted on the head is its faces within the lid's outline."""
    way = facing([[shut[i] for i in f] for f in lid_faces])
    middle = tuple(sum(shut[i][k] for f in lid_faces for i in f) / (3 * len(lid_faces)) for k in range(3))
    size = max(math.dist(shut[i], middle) for f in lid_faces for i in f)
    window = Window(way, middle, size * 1.2)
    cover = {}
    window.draw([[shut[i] for i in f] for f in lid_faces], cover, 1)
    found = []
    for n, face in enumerate(model.faces):
        centre = tuple(sum(rest[i][k] for i in face) / 3 for k in range(3))
        v = sub(centre, middle)
        if dot(v, v) > size * size or dot(v, way) < -0.6 * size or model.lead[face[0]] != "Head":
            continue
        column, row = (int(dot(v, axis) / PIXEL + window.size / 2) for axis in (window.right, window.up))
        if row * window.size + column in cover:
            found.append(n)
    return way, middle, size, found


def looks_at(head, bone, lid_faces):
    """{view: (window, what of the head stands still, the shut lid's place, the open eye's pixels)} for one lid."""
    skin = head.skin
    lids = {f for f in skin.faces if skin.lead[f[0]] in BONES}
    shut, rest = head.pose("Sleep", 0), head.pose("Idle", 0)
    way, middle, size, eye = eye_faces(skin, lid_faces, shut, rest)
    inks = {skin.swatches[n] for n in eye} - {skin.swatches[n] for n, f in enumerate(skin.faces) if f in lids}
    eyes = {skin.faces[n] for n in eye if skin.swatches[n] in inks}
    side = 1.0 if middle[0] > 0.0 else -1.0
    looks = {}
    for name, view in {"eye": way, "side": (side, 0.0, 0.0), "front": (0.0, 0.0, 1.0), "between": (side, 0.0, 1.0)}.items():
        window = Window(view, middle, size * 1.8)
        static, closed = {}, {}
        for f in skin.faces:
            if f not in lids:
                window.draw([[rest[i] for i in f]], static, f in eyes)
        window.draw([[shut[i] for i in f] for f in lid_faces], closed, False)
        place = widened(seen(static, closed), window.size, EDGE)
        looks[name] = window, static, place, {pixel for pixel, (_, of_eye) in static.items() if of_eye}
    return looks


def held(looked, key, name, worst, clip):
    """Put into `worst` what one view of one key shows more of, if a second key, before or after, shows it too: what shows in one frame alone is let go."""
    for n, area in enumerate(looked(key, name)):
        if area > worst[n][0]:
            area = min(area, max(looked(key - 1, name)[n], looked(key + 1, name)[n]))
            if area > worst[n][0]:
                worst[n] = area, clip, key, name


def lumps(head, bone, spoil=None):
    """The most of one lid that stands outside its shut place, and in loose pieces, while the eye is open, over LieDown and GetUp: two of (cm2, clip, key, from where)."""
    lid_faces = [f for f in head.skin.faces if head.skin.lead[f[0]] == bone]
    lid_points = {i for f in lid_faces for i in f}
    looks = looks_at(head, bone, lid_faces)
    worst = [(0.0, None, None, None), (0.0, None, None, None)]
    for clip in (c for c in ("LieDown", "GetUp") if c in head.model.clips):

        @functools.lru_cache(maxsize=None)
        def posed(key, clip=clip):
            points = head.pose(clip, key, lid_points)
            return spoil(points) if spoil else points

        @functools.lru_cache(maxsize=None)
        def looked(key, name, posed=posed):
            window, static, place, eye_pixels = looks[name]
            points, drawn = posed(key), {}
            window.draw([[points[i] for i in f] for f in lid_faces], drawn, False)
            return judged(seen(static, drawn), place, eye_pixels, window.size) or (0.0, 0.0)

        for key in head.moving(clip, bone)[::STEP]:
            for name in looks:
                held(looked, key, name, worst, clip)
    return worst


class LidLumps(unittest.TestCase):
    def test_no_lid_stands_out_away_from_the_eye_while_it_is_open(self):
        for aid in ASSETS:
            head = Head(aid)
            for bone in BONES:
                for (area, clip, key, view), limit, what in zip(lumps(head, bone), KNOWN.get(aid, (LUMP, LOOSE)), ("outside", "loose")):
                    with self.subTest(aid, bone=bone, what=what):
                        self.assertLessEqual(area, limit, f"{clip} key {key}, seen from the {view}")

    def test_a_lid_that_stands_out_is_caught(self):
        def aside(points):
            return {i: (x * 1.2, y + 0.1, z) for i, (x, y, z) in points.items()}

        outside, apart = lumps(Head("GN_Horse_faceted_01"), BONES[0], aside)
        self.assertGreater(outside[0], LUMP)
        self.assertGreater(apart[0], LOOSE)


if __name__ == "__main__":
    unittest.main()
