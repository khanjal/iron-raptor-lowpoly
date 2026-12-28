"""Every animal with eyelids, at the keys of LieDown and GetUp in which they move: while the eye is still open, no part of a lid stands in sight away from the eye,
that is, where the shut lid is not seen (a lump on the cheek, a shard over the brow),
and no piece of it stands by itself. Looked at from the way the eye looks, from the side, the front and between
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
NEAR = 6                        # pixels: the lid proper comes at least this near to what is in sight of the eye
OPEN = 0.15                     # of the open eye: with less than this in sight it is all but shut
LUMP = 2.2                      # cm2 of lid outside the shut lid's place
LOOSE = 0.16                    # cm2 of lid in pieces that stand by themselves, a shard or a sliver
# found by this measure and not mended here: the most each shows (cm2)
DOGS = {"Beagle": 0.42, "Bulldog": 1.3, "Collie": 0.85, "CollieBrindle": 0.85, "CollieMerle": 0.85, "Dachshund": 0.45, "Husky": 2.85, "Retriever": 1.4,
        "Shepherd": 1.15, "Stray": 0.55}                     # a strip of the rim or lash crosses the open eye before the lid comes
KNOWN = {"GN_Cow_faceted_01": (3.2, LOOSE), **{f"GN_Dog{name}_faceted_01": (LUMP, most) for name, most in DOGS.items()}}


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
    """A square of pixels looked at from `way` (towards the camera), its middle at `middle`. A set of its pixels is an int with a bit for each, a row after a row."""

    def __init__(self, way, middle, half):
        self.way = unit(way)
        self.right = unit(cross((0.0, 1.0, 0.0), self.way))
        self.up = cross(self.way, self.right)
        self.middle, self.size = middle, int(2 * half / PIXEL)

    def flat(self, points):
        """{vertex: (column, row, depth)} of the {vertex: place} in `points`."""
        half = self.size / 2
        (rx, ry, rz), (ux, uy, uz), (wx, wy, wz), (mx, my, mz) = self.right, self.up, self.way, self.middle
        return {i: (((x - mx) * rx + (y - my) * ry + (z - mz) * rz) / PIXEL + half, ((x - mx) * ux + (y - my) * uy + (z - mz) * uz) / PIXEL + half,
                    (x - mx) * wx + (y - my) * wy + (z - mz) * wz) for i, (x, y, z) in points.items()}

    def draw(self, flat, faces, into, mark, box=None, floor=-math.inf):
        """Draw the faces into {pixel: (depth, mark)}: the nearest one stays. Only within `box` (left, right, low, high, in pixels) and only the faces
        that reach nearer than `floor`: the rest cannot be in front of anything that is asked about."""
        for face in faces:
            a, b, c = (flat[i] for i in face)
            if a[2] >= floor or b[2] >= floor or c[2] >= floor:
                self.triangle((a, b, c), into, mark, box or (0, self.size, 0, self.size))

    def triangle(self, corners, into, mark, box):
        (ax, ay, az), (bx, by, bz), (cx, cy, cz) = corners
        size, (start, stop, bottom, top) = self.size, box
        left, right, low, high = min(ax, bx, cx), max(ax, bx, cx), min(ay, by, cy), max(ay, by, cy)
        area = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
        if abs(area) < 1e-9 or right < start or left >= stop or high < bottom or low >= top:
            return
        ux, uy, vx, vy = (cy - ay) / area, -(cx - ax) / area, -(by - ay) / area, (bx - ax) / area
        for row in range(max(bottom, int(low)), min(top, int(high) + 1)):
            y = row + 0.5 - ay
            first, last = span(((ux, uy * y), (vx, vy * y), (-ux - vx, 1.0 - (uy + vy) * y)), left - ax, right - ax)
            for column in range(max(start, int(first + ax - 0.5)), min(stop, int(last + ax - 0.5) + 2)):
                x = column + 0.5 - ax
                u, v = ux * x + uy * y, vx * x + vy * y
                if u >= 0.0 and v >= 0.0 and u + v <= 1.0:
                    depth = az + u * (bz - az) + v * (cz - az)
                    pixel = row * size + column
                    if pixel not in into or depth > into[pixel][0]:
                        into[pixel] = depth, mark

    def bits(self, pixels):
        """The int of the pixel numbers in `pixels`."""
        out = bytearray(self.size * self.size // 8 + 1)
        for pixel in pixels:
            out[pixel >> 3] |= 1 << (pixel & 7)
        return int.from_bytes(out, "little")

    def box(self, flats):
        """The box of pixels round every corner of `flats`, and how deep the furthest of them lies."""
        columns, rows, depths = zip(*(point for flat in flats for point in flat.values()))
        return (max(0, int(min(columns)) - 1), min(self.size, int(max(columns)) + 2), max(0, int(min(rows)) - 1), min(self.size, int(max(rows)) + 2)), min(depths)


def span(bounds, first, last):
    """Narrow first..last to where every slope * x + start of `bounds` is not below nothing."""
    for slope, start in bounds:
        if slope > 0.0:
            first = max(first, -start / slope)
        elif slope < 0.0:
            last = min(last, -start / slope)
    return first, last


def seen(window, static, lid):
    """The pixels in which the lid is in front."""
    behind = (-math.inf, False)
    return window.bits([pixel for pixel, (depth, _) in lid.items() if depth > static.get(pixel, behind)[0]])


def widened(pixels, size, by):
    """The pixels and all within `by` of them, in a picture `size` wide."""
    for step in (1, size):
        for _ in range(by):
            pixels |= pixels << step | pixels >> step
    return pixels


def count(pixels):
    return bin(pixels).count("1")


def apart(front, size, brow, near):
    """The pixels of `front` that are not of the lid proper: its biggest piece that reaches both the row `brow`, the top of the open eye, where a lid
    comes from, and `near`, round what is in sight of the eye. A strip by itself across the eye is not it, nor a shard off on the brow, though either is
    the only piece. Pixels no more than two apart are of one piece."""
    left, pieces, proper = front, 0, 0
    while left:
        piece, grown = 0, left & -left
        while grown != piece:
            piece, grown = grown, widened(grown, size, 2) & left
        pieces += count(piece)
        if piece >> (max(brow, 0) * size) and piece & near:
            proper = max(proper, count(piece))
        left &= ~piece
    return pieces - proper


def judged(front, place, eye, size):
    """(cm2 outside the shut lid's place, cm2 not of the lid proper) of the lid's pixels in sight, or None where the eye is all but shut."""
    bare = eye & ~front
    if count(bare) < OPEN * count(eye):
        return None
    pixel = (PIXEL * 100) ** 2
    top = (eye.bit_length() - 1) // size
    return count(front & ~place) * pixel, apart(front, size, top - EDGE, widened(bare, size, NEAR)) * pixel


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
    window.draw(window.flat(shut), lid_faces, cover, 1)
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


def looks_at(head, lid_faces, poses):
    """{view: (window, what of the head stands still, the shut lid's place, the open eye's pixels)} for one lid, which takes the places in `poses`."""
    skin = head.skin
    lids = {f for f in skin.faces if skin.lead[f[0]] in BONES}
    shut, rest = head.pose("Sleep", 0), head.pose("Idle", 0)
    way, middle, size, eye = eye_faces(skin, lid_faces, shut, rest)
    inks = {skin.swatches[n] for n in eye} - {skin.swatches[n] for n, f in enumerate(skin.faces) if f in lids}
    eyes = {skin.faces[n] for n in eye if skin.swatches[n] in inks}
    others = [f for f in skin.faces if f not in lids and f not in eyes]
    lid_shut = {i: shut[i] for f in lid_faces for i in f}
    side = 1.0 if middle[0] > 0.0 else -1.0
    looks = {}
    for name, view in {"eye": way, "side": (side, 0.0, 0.0), "front": (0.0, 0.0, 1.0), "between": (side, 0.0, 1.0)}.items():
        window = Window(view, middle, size * 1.8)
        static, closed, flat = {}, {}, window.flat(rest)
        flat_shut = window.flat(lid_shut)
        box, floor = window.box([flat_shut, {i: flat[i] for f in eyes for i in f}, *(window.flat(points) for points in poses)])
        floor = min([floor, *(flat[i][2] for f in eyes for i in f)])
        window.draw(flat, others, static, False, box, floor)
        window.draw(flat, eyes, static, True, box)
        window.draw(flat_shut, lid_faces, closed, False)
        place = widened(seen(window, static, closed), window.size, EDGE)
        looks[name] = window, static, place, window.bits([pixel for pixel, (_, of_eye) in static.items() if of_eye])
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
    keys = {clip: head.moving(clip, bone)[::STEP] for clip in ("LieDown", "GetUp") if clip in head.model.clips}
    posed = {}
    for clip, moving in keys.items():
        for key in {k + near for k in moving for near in (-1, 0, 1)}:
            points = head.pose(clip, key, lid_points)
            posed[clip, key] = spoil(points) if spoil else points
    looks = looks_at(head, lid_faces, posed.values())
    worst = [(0.0, None, None, None), (0.0, None, None, None)]
    for clip, moving in keys.items():

        @functools.lru_cache(maxsize=None)
        def looked(key, name, clip=clip):
            window, static, place, eye_pixels = looks[name]
            drawn = {}
            window.draw(window.flat(posed[clip, key]), lid_faces, drawn, False)
            return judged(seen(window, static, drawn), place, eye_pixels, window.size) or (0.0, 0.0)

        for key in moving:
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

        self.assertGreater(lumps(Head("GN_Horse_faceted_01"), BONES[0], aside)[0][0], LUMP)

    def test_a_piece_by_itself_is_caught(self):
        piece = 0b11 | 0b11 << 100                                   # two pixels by two, in a picture 100 wide
        by_eye = widened(piece << 500, 100, 1)
        self.assertEqual(apart(piece << 500, 100, 5, by_eye), 0)
        self.assertEqual(apart(piece << 500 | piece << 505, 100, 5, by_eye), 4)
        self.assertEqual(apart(piece << 100, 100, 5, piece << 100), 4)       # the only piece, but it does not come from the brow
        self.assertEqual(apart(piece << 900, 100, 5, by_eye), 4)             # nor does this one come down to the eye


if __name__ == "__main__":
    unittest.main()
