"""The animals' eyelids (art/scripts/pet_lids.py): two bones under the head, a cap for each eye. Open, the lid is turned down and set back inside
the skull and the eye is bare; turned CLOSE degrees about the bone's X axis and slid forward by the bone's length (the manifest's `eyelids`) it
covers the eye, no larger than 1.15 of it. The dogs, the cats and the farm animals shut them all through Sleep and at the
end of LieDown (GetUp opens them); every other clip, and every clip of an
animal that has neither, holds them open; no vertex moves in steps on the way down."""

import json
import math
import sys
import unittest
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from aliendepth import boxed, nearest  # noqa: E402
from fastskin import Skinning  # noqa: E402
import glbrig  # noqa: E402
from peoplerig import ROOT, Skinned, surfaces  # noqa: E402
from tests.test_dog_rest import DOGS  # noqa: E402
from tests.test_planted_feet import depth  # noqa: E402
from tools.paints import palette_entries  # noqa: E402

BONES = ("eyelid_l", "eyelid_r")
# the other animals with lids, with the colours their eyes are drawn in
CAT_INKS = ("rubber", "enamel_white")
OTHERS = {
    "GN_Horse_faceted_01": ("shadow", "enamel_white"), "GN_Cow_faceted_01": (*CAT_INKS, "bark"), "GN_Pig_faceted_01": (*CAT_INKS, "fabric_pink"),
    "GN_Goat_faceted_01": (*CAT_INKS, "paint_yellow"), "GN_Sheep_faceted_01": (*CAT_INKS, "paint_yellow"),
    "GN_Fox_faceted_01": (*CAT_INKS, "paint_yellow"), "GN_CatTabby_faceted_01": (*CAT_INKS, "corn_green"),
    "GN_CatCalico_faceted_01": (*CAT_INKS, "corn_green"), "GN_CatTuxedo_faceted_01": (*CAT_INKS, "paint_yellow"),
    "GN_CatSiamese_faceted_01": (*CAT_INKS, "tile_blue"), "GN_CatKitten_faceted_01": (*CAT_INKS, "tile_blue"),
    "GN_CatOrange_faceted_01": (*CAT_INKS, "corn_green"), "GN_CatBlack_faceted_01": (*CAT_INKS, "paint_yellow"), "GN_CatGrey_faceted_01": (*CAT_INKS, "corn_green"),
}
PAINTED = tuple(a for a in OTHERS if "_Cat" in a)          # eyes that are colour in the head's own faces
ROLLED = tuple(a for a in OTHERS if a not in PAINTED)      # eyes that stand out of the head: their lids are rolled up into it (art/scripts/rolled_lids.py)
ASSETS = {a["id"]: a for a in json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))["assets"] if a["id"] in (*DOGS, *OTHERS)}
LID_TRIANGLES = 96             # both lids
ROLLED_TRIANGLES = 320         # the most both lids of a farm animal or the fox may have
PAINTED_TRIANGLES = 190        # and those of a cat
THIN = 0.0001                  # m: no triangle of a cat's or a rolled lid is lower than this
SHUTTING = 0.7                 # of LieDown: the eyes are still open here
SHELL = 0.001                  # metres: how far off the face a painted eye's shut lid may stand
SKIN = 0.0001                  # metres: a point of a hidden lid may lie this far proud of the skin
BROW = 0.001                   # metres: how far out of the head a lid on its way may stand above where it reaches shut
WIDEST = 1.15                  # the shut cap's radius, as a share of the eye's
CROSSING = 0.0025              # metres: how far a lid on its way may stand out over another part, above where it stands shut
POKING = 0.0045                # metres: how far an eyeball may stand out through a lid on its way
ON_THE_WAY = (0.25, 0.5, 0.7, 0.8, 0.9, 0.95)
BEHIND = 0.15                  # of the eye: how far the covered share of a painted eye may lag behind the closing
AT_NINE_TENTHS = 0.85          # of a painted eye, covered nine tenths of the way
BESIDE = 60.0                  # degrees to one side of the way a lid faces
SHOWING = 20e-6                # m2 of a shut eye that may show from there
TWO_COLOURS = ("GN_DogStray_faceted_01", "GN_CatCalico_faceted_01")        # a dark patch over one eye
OFF = 0.5                      # degrees
EDGEWISE = 0.0003              # m: how far inside a lid's top edge a sight line is taken, so that it does not slip past the edge
ABOVE = 45.0                   # degrees above and below the eye's own line that a shut rolled lid still covers it from
# mm: how far the open eye with its fixed upper lid stood off the head before it had a lid that shuts, on the side where it stood further, and how much more a shut rolled lid may
STOOD = {"GN_Horse_faceted_01": 23.0, "GN_Cow_faceted_01": 19.2, "GN_Pig_faceted_01": 20.2, "GN_Goat_faceted_01": 18.7, "GN_Sheep_faceted_01": 10.7, "GN_Fox_faceted_01": 7.4}
MORE = 3.0
MORE_FOR = {"GN_Horse_faceted_01": 4.8}          # its lid comes from further out of its head: 27.7 mm shut
PASSING = 0.006                # m: how much further than shut it may stand off the head on its way
PASSING_FOR = {f"GN_{name}_faceted_01": 0.009 for name in ("Horse", "Goat", "Pig")}         # their lids come down over the eye from inside the head
BEYOND = {"beside": 0.23, "below": 0.13}          # how far it may reach past the eye with its rim, as a share of the eye's half width
NEAR = 0.3                     # m round an eye: the faces of the head its lid may be lit as
LIT = 1.0                      # degrees between the normals of a shut rolled lid and those of the head
ROLLED_COVERS = {0.5: (0.4, 0.8), 0.9: (0.85, 1.0)}          # the share of the eye behind a rolled lid on its way
MOST_COVERED = {("GN_Goat_faceted_01", 0.5): 0.85}             # its lid turns from further out, and is over more of the eye half way
FROM_BELOW = (0.0, -math.sqrt(0.5), math.sqrt(0.5))          # the way to an eye 45 degrees below the front of the head
SLIVER = 2e-6                  # m2 of a shut eye that may show from there
# mm2 of the open eye seen along its own line, all of it and its iris (or a dark eye's coloured rim), as it was before it had a lid that shuts: on the side where
# the skin hid less of the rim, for both sides
OPEN_EYE = {"GN_Horse_faceted_01": (3497, None, 0), "GN_Cow_faceted_01": (3446, "bark", 1285), "GN_Pig_faceted_01": (1531, "fabric_pink", 672),
            "GN_Goat_faceted_01": (1365, "paint_yellow", 635), "GN_Sheep_faceted_01": (978, "paint_yellow", 390), "GN_Fox_faceted_01": (689, "paint_yellow", 257)}
FIXED_LIDS = ("GN_Horse_faceted_01", "GN_Cow_faceted_01", "GN_Pig_faceted_01", "GN_Goat_faceted_01")
COMES_OUT = {"GN_Cow_faceted_01": 4e-5}  # m2 of the lid beside the fixed one a quarter of the way: its head changes colour there (test_lid_lumps holds the others)
COMES_THROUGH = 1e-6           # m2 of the eye that may stand out of a fixed upper lid: a few lines of sight on its very edge
OPEN_WITHIN = 0.03             # of that
THROUGH = 0.0005               # m: the most a fixed part may stand through a shut rolled lid
EYE = 0.035                    # metres: an eye's parts are this near the line its lid looks along (a dog as drawn, before its scale)
TILTS = (0.0, 20.0, -20.0)     # degrees off that line, across and up: where the eye is looked at from
LEAP = {"GN_Fox_faceted_01": (0.22, 0.36), "GN_Horse_faceted_01": (0.14, 0.29), "GN_Goat_faceted_01": (0.17, 0.34), "GN_Pig_faceted_01": (0.19, 0.32)}          # shares shut at which a piece of the lid stands clear of the eye: no key of a clip has them
STEP = 0.01                    # metres: how much further than in both keys beside it a vertex may move in one key of LieDown


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def minus(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def prepared(triangle, way):
    """(a corner, its two edges, way x the second edge, the determinant): all of a ray test that every ray along `way` shares; None if they run along it."""
    a, b, c = triangle
    e1, e2 = minus(b, a), minus(c, a)
    p = cross(way, e2)
    det = dot(e1, p)
    return None if abs(det) < 1e-12 else (*a, *e1, *e2, *p, det)


class Sight:
    """Triangles looked at along one way: only those a line of sight passes near are tried."""

    def __init__(self, triangles, way):
        self.way = way
        least = min(range(3), key=lambda k: abs(way[k]))
        self.u = cross(way, tuple(float(k == least) for k in range(3)))
        self.v = cross(way, self.u)
        self.boxes = []
        for n, t in enumerate(triangles):
            us, vs = [dot(p, self.u) for p in t], [dot(p, self.v) for p in t]
            self.boxes.append((min(us) - 1e-9, max(us) + 1e-9, min(vs) - 1e-9, max(vs) + 1e-9, prepared(t, way), n))

    def column(self, u):
        """The boxes a line of sight at `u` across may pass, with room for the rounding of its start."""
        return [box for box in self.boxes if box[0] - 1e-9 <= u <= box[1] + 1e-9]

    def crossed(self, start, boxes=None, beyond=1e-6):
        """[(how far along the way from `start`, which triangle)] of those it crosses further off than `beyond`; boxes: a column() already picked."""
        u, v = dot(start, self.u), dot(start, self.v)
        x, y, z = start
        wx, wy, wz = self.way
        found = []
        for low, high, down, up, ready, n in self.boxes if boxes is None else boxes:
            if not (ready and low <= u <= high and down <= v <= up):
                continue
            ax, ay, az, bx, by, bz, cx, cy, cz, px, py, pz, det = ready
            sx, sy, sz = x - ax, y - ay, z - az
            along_b = (sx * px + sy * py + sz * pz) / det
            if along_b < 0.0 or along_b > 1.0:
                continue
            qx, qy, qz = sy * bz - sz * by, sz * bx - sx * bz, sx * by - sy * bx
            along_c = (wx * qx + wy * qy + wz * qz) / det
            if along_c < 0.0 or along_b + along_c > 1.0:
                continue
            far = (cx * qx + cy * qy + cz * qz) / det
            if far > beyond:
                found.append((far, n))
        return found

    def along(self, start):
        """How far along the way from `start` each triangle is that it crosses."""
        return [d for d, _ in self.crossed(start)]


def spread(triangle, n):
    """Points all over a triangle, n steps to a side."""
    a, b, c = triangle
    return [tuple((i * a[k] + j * b[k] + (n - i - j) * c[k]) / n for k in range(3)) for i in range(n + 1) for j in range(n + 1 - i)]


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


def area(a, b, c):
    n = cross(minus(b, a), minus(c, a))
    return math.sqrt(dot(n, n)) / 2


def normals(model):
    """The normal each triangle is lit by, in the order of model.faces, for a mesh whose triangles are lit flat."""
    doc, binary, out = model.model.doc, model.model.binary, []
    for prim in doc["meshes"][0]["primitives"]:
        lit = glbrig.accessor(doc, binary, prim["attributes"]["NORMAL"])
        index = [i[0] for i in glbrig.accessor(doc, binary, prim["indices"])]
        out += [lit[i] for i in index[::3]]
    return out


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
    """One animal's lids, eyes and head. lids: its manifest's `eyelids`. inks: the colours of an eye that is not a dog's; painted: the eye is colour on the head."""

    def __init__(self, model, scale, lids, inks=None, painted=False, rolled=False):
        self.model, self.painted = model, painted
        self.shift, self.turn, self.law = lids["shift"], lids["turn"], lids.get("slide")
        self.rolled = rolled
        pieces = surfaces(model, lambda i: i)
        head = [p for p in pieces if model.lead[min(p)] == "Head"]
        self.head = max(head, key=len)
        self.head_faces = [f for f in model.faces if f[0] in self.head]
        self.lids, self.seats = {}, {}
        for bone in BONES:
            at, axes = joint_frame(model, bone)
            lid = {i for i, lead in enumerate(model.lead) if lead == bone}
            way = axes[1]
            far = max(math.dist(model.points[i], at) for i in lid)
            seat = tuple(a + w * self.shift for a, w in zip(at, way))          # a dog's or a cat's bone is as long as its slide
            self.lids[bone] = (at, axes, lid, [], [])
            shut = self.placed(bone, 1.0) if rolled else None
            if shut:                                                     # the middle of the shut lid
                seat = tuple((min(p[c] for p in shut.values()) + max(p[c] for p in shut.values())) / 2 for c in range(3))
            self.seats[bone] = seat
            behind = tuple(a - w * 0.03 for a, w in zip(seat, way))          # the eye reaches back into the head, past a short hinge
            eye = [p for p in head if p is not self.head
                   and all(off_line(model.points[i], behind, way) < EYE * scale and math.dist(model.points[i], seat) < far + 0.01 for i in p)]
            verts = sorted(set().union(*eye)) if eye else []
            if inks:                                                     # by colour, within the shut cap's reach of where the eye sits
                turn = shut or {i: tuple(p + w * self.shift for p, w in zip(turned(model.points[i], at, axes[0], self.turn), way)) for i in lid}
                reach = max(math.dist(p, seat) for p in turn.values())
                verts = sorted({i for n, f in enumerate(model.faces) if f[0] not in lid and model.lead[f[0]] == "Head" and model.swatches[n] in inks
                                and all(math.dist(model.points[k], seat) < reach for k in f) for i in f})
            self.lids[bone] = (at, axes, lid, [f for f in model.faces if f[0] in lid], verts)

    def proud(self, lid, points=None):
        """How far the furthest point of the lid (at rest, or as `points` places it) stands outside the head."""
        points = points or self.model.points
        outside = lid - set(depth(points, lid, self.head_faces))
        head = boxed([tuple(points[k] for k in f) for f in self.head_faces]) if outside else []
        return max((nearest(points[i], head) for i in outside), default=0.0)

    def seat(self, bone):
        """Where the eye sits on the head."""
        return self.seats[bone]

    def placed(self, bone, share):
        """The lid's points `share` of the way to shut: turned, and slid forward as the manifest's `slide` says (none: in the second half of the turn)."""
        at, (side, way, _), lid, _, _ = self.lids[bone]
        done = {"ahead": share * (3.0 - 2.0 * share), None: min(1.0, max(0.0, 2.0 * share - 1.0))}[self.law]
        return {i: tuple(p + w * self.shift * done for p, w in zip(turned(self.model.points[i], at, side, self.turn * share), way)) for i in lid}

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
                sight = Sight(triangles, look)
                for i in seen:
                    total += 1
                    open_ += not sight.crossed(self.model.points[i], beyond=0.0)
        return open_ / total


def crossing_of(eyes, bone, share, others):
    """How far the lid, `share` of the way shut, stands out over the triangles of `others` (the other parts) where it does not when shut."""
    if not others:
        return 0.0
    _, (_, way, down), _, faces, _ = eyes.lids[bone]
    back = tuple(-w for w in way)
    now, full = eyes.placed(bone, share), eyes.placed(bone, 1.0)
    shut = [tuple(full[i] for i in f) for f in faces]
    samples = [p for f in faces for p in spread([now[i] for i in f], 3)]
    every = [*eyes.model.points, *samples]
    first = len(eyes.model.points)
    hidden = set(depth(every, range(first, len(every)), eyes.head_faces)) | set(depth(every, range(first, len(every)), others))
    solid, covered, ahead = Sight([tuple(eyes.model.points[i] for i in f) for f in others], back), Sight(shut, back), Sight(shut, way)
    worst = 0.0
    for k, p in enumerate(samples):
        near = tuple(a - CROSSING * w + EDGEWISE * d for a, w, d in zip(p, way, down))    # on the shut lid or its rim counts as behind it
        if first + k in hidden or ahead.along(near):
            continue
        over = [d for d in solid.along(p) if d < 0.015]
        if over:
            worst = max(worst, min([*over, *covered.along(p)]))
    return worst


def poking_of(eyes, bone, share):
    """How far the eyeball stands out through the lid that is `share` of the way shut, where the lid is out of the head to be seen."""
    _, (_, way, _), _, faces, eye = eyes.lids[bone]
    back = tuple(-w for w in way)
    now = eyes.placed(bone, share)
    lid = [tuple(now[i] for i in f) for f in faces]
    if eyes.rolled:                       # its sides run into the eyeball on the way, unseen: only its front can be pierced
        full = eyes.placed(bone, 1.0)
        lid = [t for f, t in zip(faces, lid) if faces_way(full, f, way)]
    lid, seen, behind = Sight(lid, back), [], []
    for f in eyes.model.faces:
        if set(f) <= set(eye):
            for p in spread([eyes.model.points[i] for i in f], 2):
                for d in lid.along(p):
                    if d < 0.03:
                        seen.append(tuple(a + b * d for a, b in zip(p, back)))
                        behind.append(d)
    every = [*eyes.model.points, *seen]
    hidden = depth(every, range(len(eyes.model.points), len(every)), eyes.head_faces)
    return max((d for k, d in enumerate(behind) if len(eyes.model.points) + k not in hidden), default=0.0)


def faces_way(points, face, way):
    """Whether the face looks mostly the way the eye does."""
    a, b, c = (points[i] for i in face[:3])
    n = cross(minus(b, a), minus(c, a))
    return abs(dot(n, way)) > 0.75 * math.sqrt(dot(n, n))


def bare_from_around(eyes, bone):
    """The largest area of the eye's front faces left in sight by the shut lid and the parts round it, from straight ahead of the eye, to either side and from
    above and below. Faces count as an engine draws them: from their front only."""
    at, (side, way, down), _, _, eye = eyes.lids[bone]
    m, seat = eyes.model, eyes.seat(bone)
    points = dict(enumerate(m.points))
    points.update(eyes.placed(bone, 1.0))

    def normal(f, where):
        a, b, c = (where[i] for i in f)
        return cross(minus(b, a), minus(c, a))

    near = [f for f in m.faces if not set(f) <= set(eye) and min(math.dist(points[i], seat) for i in f) < 0.15]
    worst = 0.0
    for axis, degrees in ((down, 0.0), (down, BESIDE), (down, -BESIDE), (side, ABOVE), (side, -ABOVE)):
        look = turned(way, (0.0, 0.0, 0.0), axis, degrees)
        cover = Sight([[points[i] for i in f] for f in near if dot(normal(f, points), look) > 0.0], look)
        shown = 0.0
        for f in m.faces:
            n = normal(f, m.points) if set(f) <= set(eye) else None
            if n is None or dot(n, way) <= 0.0 or dot(n, look) <= 0.0:          # not the eyeball's front, or turned away
                continue
            samples = spread([m.points[i] for i in f], 3)
            open_ = sum(not cover.along(p) for p in samples)
            shown += math.sqrt(dot(n, n)) / 2 * open_ / len(samples)
        worst = max(worst, shown)
    return worst


def lines_to(model, places, eye, look, step=0.0005):
    """(face, point) of what is seen of the eye (a set of points) from where `look` points, along lines `step` apart; places: the model's points. Faces show from
    their front only."""
    back = tuple(-c for c in look)
    seat = tuple(sum(places[i][k] for i in eye) / len(eye) for k in range(3))
    front, mine = [], []
    for n, f in enumerate(model.faces):
        a, b, c = (places[i] for i in f)
        if min(math.dist(p, seat) for p in (a, b, c)) < 0.15 and dot(cross(minus(b, a), minus(c, a)), look) > 0.0:
            mine.append(set(f) <= eye)
            front.append((n, (a, b, c)))
    of_eye = Sight([corners for own, (_, corners) in zip(mine, front) if own], back)
    if not of_eye.boxes:
        return
    low, high, down, up = (pick(box[k] for box in of_eye.boxes) for k, pick in enumerate((min, max, min, max)))
    sight = Sight([corners for _, corners in front], back)
    sight.boxes = [box for box in sight.boxes if box[0] <= high and box[1] >= low and box[2] <= up and box[3] >= down]          # what may hide it
    long, tall = (math.sqrt(dot(axis, axis)) for axis in (sight.u, sight.v))
    for i in range(int((high - low) / long / step) + 1):
        across = (low / long + (i + 0.31) * step) / long
        mine_here, all_here = of_eye.column(across * long * long), sight.column(across * long * long)
        for j in range(int((up - down) / tall / step) + 1):
            u, v = across, (down / tall + (j + 0.17) * step) / tall
            start = tuple(u * sight.u[k] + v * sight.v[k] + (dot(seat, look) + 0.3) * look[k] for k in range(3))
            first = min(sight.crossed(start, all_here), default=None) if of_eye.crossed(start, mine_here) else None
            if first and mine[first[1]]:
                yield front[first[1]][0], tuple(p + first[0] * b for p, b in zip(start, back))


def in_sight(model, places, eye, look, step=0.0005):
    """{colour: m2} of what is seen of the eye along the lines of lines_to."""
    seen = {}
    for face, _ in lines_to(model, places, eye, look, step):
        colour = model.swatches[face]
        seen[colour] = seen.get(colour, 0.0) + step * step
    return seen


def eye_in_sight(eyes, bone, share, look):
    """{colour: m2} of the eye that is seen from where `look` points with its lid `share` of the way to shut."""
    points = dict(enumerate(eyes.model.points))
    points.update(eyes.placed(bone, share))
    return in_sight(eyes.model, points, set(eyes.lids[bone][4]), look)


def through_the_fixed_lid(eyes, bone, look, step=0.0005):
    """The area (m2) of the open eye that is seen from where `look` points and stands out of its fixed upper lid: with a face of that lid right behind it, the
    way the eye looks."""
    _, (_, way, _), _, _, eye = eyes.lids[bone]
    apart, model = {id(f) for f in beyond_the_lid(eyes, bone)}, eyes.model
    fixed = [[model.points[i] for i in f] for f in other_parts(eyes, bone) if id(f) not in apart]
    behind = Sight([(a, b, c) for a, b, c in fixed if dot(cross(minus(b, a), minus(c, a)), way) > 0.0], tuple(-c for c in way))
    points = dict(enumerate(model.points))
    return step * step * sum(any(d < 0.03 for d in behind.along(p)) for _, p in lines_to(model, points, set(eye), look, step))


def out_beside_the_fixed_lid(eyes, bone, share, step=0.0005):
    """The area (m2) of the lid that stands out of the head `share` of the way to shut, seen along the eye's line, but for where it comes through its fixed lid."""
    _, (_, way, _), lid, _, _ = eyes.lids[bone]
    points = dict(enumerate(eyes.model.points))
    points.update(eyes.placed(bone, share))
    apart, back = {id(f) for f in beyond_the_lid(eyes, bone)}, tuple(-c for c in way)
    fixed = Sight([tuple(points[i] for i in f) for f in other_parts(eyes, bone) if id(f) not in apart], back)
    return step * step * sum(not any(d < 0.03 for d in fixed.along(p)) for _, p in lines_to(eyes.model, points, lid, way, step))


def edges_twice(eyes, bone):
    """The lid's edges that two of its faces run along the same way: they overlap there, or one of them is inside out."""
    place = {i: tuple(round(c, 5) for c in eyes.model.points[i]) for i in eyes.lids[bone][2]}
    runs = [(place[f[k]], place[f[(k + 1) % 3]]) for f in eyes.lids[bone][3] for k in range(3)]
    return sorted({run for run in runs if runs.count(run) > 1})


def lowest_triangle(eyes, bone):
    """The height (m) over its longest side of the lid's flattest triangle."""
    corners = [[eyes.model.points[i] for i in f] for f in eyes.lids[bone][3]]
    return min(2 * area(a, b, c) / max(math.dist(a, b), math.dist(b, c), math.dist(c, a)) for a, b, c in corners)


def outward(eyes, bone):
    """The area of the shut lid facing the way the eye looks, less what faces back into the head, as a share of all that faces either way."""
    _, (_, way, _), _, faces, _ = eyes.lids[bone]
    full, facing = eyes.placed(bone, 1.0), []
    for f in faces:
        a, b, c = (full[i] for i in f)
        facing.append(dot(cross(minus(b, a), minus(c, a)), way))
    return sum(facing) / sum(abs(n) for n in facing)


def standing_through(eyes, bone):
    """How far a part beside the eye (a fixed upper lid) stands out through the front of the shut lid."""
    _, (_, way, _), _, faces, _ = eyes.lids[bone]
    full = eyes.placed(bone, 1.0)
    front = Sight([[full[i] for i in f] for f in faces if faces_way(full, f, way)], tuple(-w for w in way))
    worst = 0.0
    for f in other_parts(eyes, bone):
        for p in spread([eyes.model.points[i] for i in f], 6):
            worst = max([worst, *(d for d in front.along(p) if d < 0.02)])
    return worst


def other_parts(eyes, bone):
    """The faces near the eye that are neither lid, eye nor the head's own skin: fixed lids, ears, horns."""
    _, _, _, _, eye = eyes.lids[bone]
    m, seat, mine = eyes.model, eyes.seat(bone), set(eye)
    return [f for f in m.faces if m.lead[f[0]] not in BONES and f[0] not in eyes.head and not set(f) <= mine
            and min(math.dist(m.points[i], seat) for i in f) < 0.12]


def beyond_the_lid(eyes, bone):
    """The other parts near the eye but for a fixed upper lid, which the shut lid covers."""
    shut, seat = eyes.placed(bone, 1.0), eyes.seat(bone)
    reach = max(math.dist(p, seat) for p in shut.values()) * 1.1
    pieces = {i: piece for piece in surfaces(eyes.model, lambda i: i) for i in piece}
    return [f for f in other_parts(eyes, bone) if any(math.dist(eyes.model.points[i], seat) > reach for i in pieces[f[0]])]


def showing_beside(eyes, bone, side_of):
    """The area of the eye that shows past the shut lid to an eye BESIDE degrees to one side (side_of: 1 or -1) of the way the lid faces."""
    at, (side, way, _), _, _, eye = eyes.lids[bone]
    look = turned(way, (0.0, 0.0, 0.0), cross(way, side), BESIDE * side_of)
    m, seat = eyes.model, eyes.seat(bone)
    points = dict(enumerate(m.points))
    points.update(eyes.placed(bone, 1.0))
    near = Sight([t for t in (tuple(points[i] for i in f) for f in m.faces) if min(math.dist(p, seat) for p in t) < 0.4], look)
    shown = 0.0
    for f in m.faces:
        if not set(f) <= set(eye):
            continue
        a, b, c = (m.points[i] for i in f)
        normal = cross(minus(b, a), minus(c, a))
        if dot(normal, look) <= 0.0:
            continue
        middle = tuple((a[k] + b[k] + c[k]) / 3 for k in range(3))
        samples = [tuple(0.97 * p[k] + 0.03 * middle[k] for k in range(3)) for p in spread((a, b, c), 6)]
        open_ = sum(not near.along(p) for p in samples)
        shown += math.sqrt(dot(normal, normal)) / 2 * open_ / len(samples)
    return shown


def off_line(point, at, way):
    v = minus(point, at)
    along = dot(v, way)
    return math.sqrt(max(0.0, dot(v, v) - along * along)) if along > 0.0 else math.inf


LASHES = ("tash_black", "fur_grey", "teddy")          # the lash lines' swatches (tools/catalog.py LASHES)
MUCH = 0.1                     # of a lid's area: a colour with less is a scrap of a marking at its edge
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
            cls.eyes[aid] = Eyes(model, max(1.0, height / 0.759), ASSETS[aid]["eyelids"], OTHERS.get(aid), aid in PAINTED, aid in ROLLED)

    def test_in_every_coat_the_lash_line_shows(self):
        entries = palette_entries()
        names = [name for name, _ in entries]
        for aid in OTHERS:
            model = self.models[aid]
            lids = [n for n, f in enumerate(model.faces) if model.lead[f[0]] in BONES]
            lines = set()
            for bone in BONES:
                areas = Counter()
                for n in lids:
                    if model.lead[model.faces[n][0]] == bone:
                        areas[model.swatches[n]] += area(*(model.points[i] for i in model.faces[n]))
                lash, = (c for c in areas if c in LASHES)
                lines.add(lash)
                for preset in ASSETS[aid]["paints"]:
                    shown = {n: lightness(preset["swap"].get(str(names.index(n)), entries[names.index(n)][1])) for n in areas}
                    for lid in areas:                                # a rolled lid has every colour of the head round the eye
                        if lid != lash and areas[lid] > MUCH * sum(areas.values()):
                            with self.subTest(aid, bone=bone, lid=lid, preset=preset["name"]):
                                self.assertGreaterEqual(abs(shown[lid] - shown[lash]), LASH_APART)
            with self.subTest(aid):                                       # a swatch of its own, so a preset can recolour it
                self.assertFalse(lines & {model.swatches[n] for n in range(len(model.faces)) if n not in set(lids)})

    def test_each_lid_has_a_bone_under_the_head(self):
        for aid, model in self.models.items():
            with self.subTest(aid):
                nodes, names = model.model.doc["nodes"], model.model.names
                head = model.model.joints[names.index("Head")]
                for bone in BONES:
                    self.assertIn(model.model.joints[names.index(bone)], nodes[head]["children"])
                triangles = sum(model.lead[f[0]] in BONES for f in model.faces)
                if aid in DOGS:
                    self.assertEqual(triangles, LID_TRIANGLES)
                else:                                     # cut along the head's faces
                    self.assertLessEqual(triangles, PAINTED_TRIANGLES if aid in PAINTED else ROLLED_TRIANGLES)

    def test_a_lid_shuts_by_a_turn_and_a_slide_alone(self):
        for aid in ASSETS:
            with self.subTest(aid):
                self.assertLessEqual(set(ASSETS[aid]["eyelids"]), {"turn", "shift", "slide"})

    def test_the_left_lid_is_the_right_one_mirrored(self):
        for aid, model in self.models.items():
            left, right = (sorted(tuple(round(c, 4) for c in model.points[i]) for i, lead in enumerate(model.lead) if lead == bone) for bone in BONES)
            with self.subTest(aid):
                self.assertEqual(left, sorted((-x + 0.0, y, z) for x, y, z in right))

    def test_on_its_way_a_lid_stays_under_the_brow(self):
        for aid, eyes in self.eyes.items():
            if eyes.rolled:      # not held to this: it lies rolled up in the head above the eye, so it has to come out there (the next test, and a_low_mound)
                continue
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

    def test_at_first_a_rolled_lid_comes_out_nowhere_but_from_its_fixed_lid(self):
        for aid in COMES_OUT:
            eyes = self.eyes[aid]
            for bone in BONES:
                with self.subTest(aid, bone=bone):
                    self.assertLessEqual(out_beside_the_fixed_lid(eyes, bone, 0.25), COMES_OUT[aid])

    def test_shut_the_lid_is_little_wider_than_the_eye(self):
        for aid, eyes in self.eyes.items():
            if eyes.rolled:                              # it goes over the fixed upper lid too (a_shut_rolled_lid_is_a_low_mound)
                continue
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
                box = [(min(p[k] for p in samples) - 0.005, max(p[k] for p in samples) + 0.005) for k in range(3)]
                near = boxed([t for t in ([eyes.model.points[i] for i in f] for f in eyes.head_faces)
                              if all(min(p[k] for p in t) < most and max(p[k] for p in t) > least for k, (least, most) in enumerate(box))])
                high = max(nearest(p, near) for p in samples)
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

    def test_on_its_way_a_lid_crosses_no_other_part(self):
        for aid in OTHERS:
            if aid in PAINTED:
                continue
            eyes = self.eyes[aid]
            for bone in BONES:
                others = beyond_the_lid(eyes, bone)
                for share in ON_THE_WAY:
                    with self.subTest(aid, bone=bone, share=share):
                        self.assertLessEqual(crossing_of(eyes, bone, share, others), CROSSING, "over an ear, a horn or the fleece")
                        self.assertLessEqual(poking_of(eyes, bone, share), POKING, "the eyeball stands out through the lid")

    def test_a_painted_eye_is_covered_as_the_lid_comes(self):
        for aid in PAINTED:
            for bone in BONES:
                for share in (0.25, 0.5, 0.75, 0.9):
                    covered = 1.0 - self.eyes[aid].bare(bone, share)
                    with self.subTest(aid, bone=bone, share=share):
                        self.assertGreaterEqual(covered, AT_NINE_TENTHS if share == 0.9 else share - BEHIND)

    def test_a_shut_rolled_lid_is_a_low_mound(self):
        for aid in ROLLED:
            eyes = self.eyes[aid]
            for bone in BONES:
                _, (side, way, _), lid, _, eye = eyes.lids[bone]
                shut, still, below = eyes.placed(bone, 1.0), dict(enumerate(eyes.model.points)), tuple(-c for c in cross(way, side))
                rim = [eyes.model.points[i] for i in eye]
                half = (max(dot(p, side) for p in rim) - min(dot(p, side) for p in rim)) / 2
                high = eyes.proud(lid, {**still, **shut})
                with self.subTest(aid, bone=bone):
                    self.assertLessEqual(1000 * high, STOOD[aid] + MORE_FOR.get(aid, MORE), "stands off the head")
                    for axis, most in ((side, "beside"), (tuple(-c for c in side), "beside"), (below, "below")):          # its top runs up into the head
                        past = max(dot(p, axis) for p in shut.values()) - max(dot(p, axis) for p in rim)
                        self.assertLessEqual(past / half, BEYOND[most], f"reaches past the eye {most}")
                    for share in ON_THE_WAY:
                        self.assertLessEqual(eyes.proud(lid, {**still, **eyes.placed(bone, share)}), high + PASSING_FOR.get(aid, PASSING), "stands off the head on its way")

    def test_a_shut_rolled_lid_is_lit_as_the_head(self):
        for aid in ROLLED:
            eyes, lit = self.eyes[aid], normals(self.models[aid])
            for bone in BONES:
                _, (side, _, _), lid, _, _ = eyes.lids[bone]
                near = [lit[n] for n, f in enumerate(eyes.model.faces) if f[0] in eyes.head and min(math.dist(eyes.model.points[i], eyes.seat(bone)) for i in f) < NEAR]
                mine = [turned(lit[n], (0.0, 0.0, 0.0), side, eyes.turn) for n, f in enumerate(eyes.model.faces) if f[0] in lid]
                worst = min(max(dot(n, h) for h in near) for n in mine)
                with self.subTest(aid, bone=bone):
                    self.assertLessEqual(math.degrees(math.acos(min(1.0, worst))), LIT)

    def test_a_rolled_lid_covers_the_eye_evenly_as_it_comes(self):
        for aid, eyes in self.eyes.items():
            if eyes.rolled:
                for bone in BONES:
                    for share, (least, most) in ROLLED_COVERS.items():
                        most = MOST_COVERED.get((aid, share), most)
                        with self.subTest(aid, bone=bone, share=share):
                            covered = 1.0 - eyes.bare(bone, share)
                            self.assertTrue(least <= covered <= most, f"{covered:.2f} of the eye covered")

    def test_shut_the_front_of_the_eyeball_is_covered_from_around(self):
        for aid, eyes in self.eyes.items():
            if eyes.rolled:
                for bone in BONES:
                    with self.subTest(aid, bone=bone):
                        self.assertLessEqual(bare_from_around(eyes, bone), SHOWING)

    def test_open_as_much_of_the_eye_shows_as_before_it_had_a_lid(self):
        for aid, (whole, colour, size) in OPEN_EYE.items():
            eyes = self.eyes[aid]
            for bone in BONES:
                seen = eye_in_sight(eyes, bone, 0.0, eyes.lids[bone][1][1])
                with self.subTest(aid, bone=bone):
                    self.assertAlmostEqual(1e6 * sum(seen.values()) / whole, 1.0, delta=OPEN_WITHIN)
                    if colour:
                        self.assertAlmostEqual(1e6 * seen[colour] / size, 1.0, delta=OPEN_WITHIN)

    def test_open_no_part_of_the_eye_comes_through_its_fixed_lid(self):
        for aid in FIXED_LIDS:
            eyes = self.eyes[aid]
            for bone in BONES:
                way = eyes.lids[bone][1][1]
                beside = math.copysign(math.sqrt(0.5), way[0])
                for name, look in (("along its line", way), ("three quarters", (beside, 0.0, math.sqrt(0.5))), ("above", (beside, math.sqrt(0.5), 0.0))):
                    with self.subTest(aid, bone=bone, seen=name):
                        self.assertLessEqual(through_the_fixed_lid(eyes, bone, look), COMES_THROUGH)

    def test_shut_the_eye_is_covered_from_the_front_below(self):
        for aid in OTHERS:
            for bone in BONES:
                with self.subTest(aid, bone=bone):
                    self.assertLessEqual(sum(eye_in_sight(self.eyes[aid], bone, 1.0, FROM_BELOW).values()), SLIVER)

    def test_no_face_of_a_lid_is_inside_out_doubled_or_a_sliver(self):
        for aid in OTHERS:
            for bone in BONES:
                with self.subTest(aid, bone=bone):
                    self.assertEqual(edges_twice(self.eyes[aid], bone), [])
                    self.assertGreater(outward(self.eyes[aid], bone), 0.99)
                    self.assertGreater(lowest_triangle(self.eyes[aid], bone), THIN)

    def test_shut_no_fixed_part_cuts_through_a_rolled_lid(self):
        for aid, eyes in self.eyes.items():
            if eyes.rolled:
                for bone in BONES:
                    with self.subTest(aid, bone=bone):
                        self.assertLessEqual(standing_through(eyes, bone), THROUGH)

    def test_shut_no_edge_of_the_eye_shows_from_the_side(self):
        for aid in OTHERS:
            if aid in PAINTED:
                continue
            for bone in BONES:
                for side in (1, -1):
                    with self.subTest(aid, bone=bone, side=side):
                        self.assertLessEqual(showing_beside(self.eyes[aid], bone, side), SHOWING)

    def test_the_clips_shut_and_open_the_eyes(self):
        for aid, model in self.models.items():
            close = ASSETS[aid]["eyelids"]["turn"]                           # a farm animal's lids turn the other way
            for bone in BONES:
                for clip in ASSETS[aid]["clips"]:
                    turns = angles(model, clip, bone)
                    with self.subTest(aid, bone=bone, clip=clip):
                        if clip == "Sleep":
                            self.assertLess(max(abs(a - close) for a in turns), OFF)
                        elif clip == "GetUp":                                # tests/test_farm_rest.py: they open early
                            self.assertLess(abs(turns[0] - close), OFF)
                            self.assertLess(abs(turns[-1]), OFF)
                            sign = math.copysign(1.0, close)
                            self.assertLessEqual(max(sign * (b - a) for a, b in zip(turns, turns[1:])), OFF, "blinks")
                        elif clip == "LieDown":
                            early = turns[:int(SHUTTING * (len(turns) - 1))]
                            self.assertLess(max(abs(a) for a in early), OFF, "shut too soon")
                            self.assertLess(abs(turns[-1] - close), OFF, "not shut at the end")
                            sign = math.copysign(1.0, close)
                            self.assertLessEqual(max(sign * (a - b) for a, b in zip(turns, turns[1:])), OFF, "blinks")
                        else:
                            self.assertLess(max(abs(a) for a in turns), OFF)

    def test_no_key_holds_a_lid_where_its_lash_stands_clear_of_the_eye(self):
        for aid, (low, high) in LEAP.items():
            model, close = self.models[aid], ASSETS[aid]["eyelids"]["turn"]
            for bone in BONES:
                for clip in ASSETS[aid]["clips"]:
                    shares = [a / close for a in angles(model, clip, bone)]
                    with self.subTest(aid, bone=bone, clip=clip):
                        self.assertEqual([key for key, share in enumerate(shares) if low <= share <= high], [])
                        across = sum((a < low) != (b < low) for a, b in zip(shares, shares[1:]))
                        self.assertEqual(across, 1 if clip in ("LieDown", "GetUp") else 0)

    def test_wherever_a_lid_is_shut_it_has_slid_as_far_as_the_manifest_says(self):
        """Every animal with lids, every clip: the slide is the manifest's `shift` in metres, which on the farm animals is not the bone's length."""
        everyone = json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))["assets"]
        self.assertEqual({a["id"] for a in everyone if a.get("eyelids") and a["id"].startswith("GN_")}, set(ASSETS))
        for aid, model in self.models.items():
            close, shift = ASSETS[aid]["eyelids"]["turn"], ASSETS[aid]["eyelids"]["shift"]
            scale = next((n.get("scale", (1.0,))[0] for n in model.model.doc["nodes"] if n.get("name", "").endswith("_Rig")), 1.0)
            for clip, channels in model.model.clips.items():
                for bone in BONES:
                    node = model.model.joints[model.model.names.index(bone)]
                    if (node, "translation") not in channels:
                        continue
                    rest = model.model.doc["nodes"][node]["translation"]
                    with self.subTest(aid, clip=clip, bone=bone):
                        for turn, key in zip(angles(model, clip, bone), channels[(node, "translation")][1]):
                            if abs(turn - close) < 0.5:
                                self.assertAlmostEqual(math.dist(key, rest) * scale, shift, delta=0.0003)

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
