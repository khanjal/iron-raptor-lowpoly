"""Legs stay inside long clothes: at every second key of every clip, no corner or edge of a leg (trousers, stocking or skin) shows through a skirt, a robe
or a coat. A place shows through when the cloth lies between it and the bone it turns on and there is no more cloth beyond it."""

import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glbrig  # noqa: E402
import shapekeys  # noqa: E402
from fastskin import Skinning  # noqa: E402
from test_people_capes import cape_of  # noqa: E402
from peoplerig import ROOT, SHADOWS_ROBED, SKIRTED, Skinned, surfaces  # noqa: E402

LEG_BONES = ("thigh", "calf", "foot", "ball")
CUBES = 10.0          # cubes to a metre: 10 cm ones
CAPE = "cape"        # for a cape whose color the boots wear too: found by its shape, not by a swatch
# the long garments, by "id#mesh" (the outfit) and the swatch of their cloth. The eighth Nordic of the variants, the Pilot, wears none: see NO_GARMENT
LONG = {"GP_Waitress_01#0": "cloth_red", "GP_FarmerSpouse_01#0": "cream", "GP_FbiAgent_01#0": "navy",
        "GP_FbiAgentF_01#0": "navy", "GP_Mib_01#0": "black", "GP_Grandparent_01#0": "grey_suit", "GP_Worker_01#0": "hi_vis",
        "GP_Grey_04#0": "fabric_red",
        "GP_Nordic_03#0": "alien_violet", "GP_Nordic_04#0": "book_green", "GP_Nordic_05#0": "trailer_teal", "GP_Nordic_06#0": "office_grey",
        "GP_Nordic_07#0": "paper", "GP_Nordic_08#0": CAPE, "GP_Nordic_09#0": "enamel_white",
        **{f"{person}#0": "shadow" for person in SHADOWS_ROBED}}
PAINTED_SEATS = ("GP_Nordic_03", "GP_Nordic_04", "GP_Nordic_06", "GP_Nordic_07", "GP_Nordic_09")
# a one-piece flight suit: nothing hangs over the legs, so nothing can be shown through
NO_GARMENT = "GP_Nordic_02"
# the most places through at one key, for long cloth that hangs behind nearly to the floor: the crouch walk lifts a heel into its end
ALLOWED = {"GP_Nordic_03": {"CrouchWalk": 6}, "GP_Nordic_08": {"CrouchWalk": 6},
           "GP_Worker_01": {"LieDown": 1, "GetUp": 1}}          # the hem of the vest on a folded thigh, at the bed's edge

# a coat whose two knee points are through it in Sit itself: at the keys of a move this near to sitting they may be, no deeper than there
SAT_THROUGH, NEAR_SIT = ("GP_Nordic_09",), 18


def hugs(model, found):
    """Whether a surface's corners at the legs lie on them, as trousers do and a skirt does not."""
    rest = bones(model, model.model.pose())
    at_legs = [i for i in found if model.lead[i].startswith(LEG_BONES)]
    return bool(at_legs) and sum(close(model, rest, i) for i in at_legs) >= .9 * len(at_legs)


def garment(model, swatch, painted_seat=False):
    """(the faces of the cloth, the faces of the legs): the cloth is every surface of that swatch that reaches up the back or down past the thighs.
    painted_seat: the person's trousers wear the cloth's color at the seat, see trousers_under."""
    place = [tuple(round(c, 5) for c in p) for p in model.points]
    coloured = {i for face, colour in zip(model.faces, model.swatches) if colour == swatch for i in face}
    worn, under = ({i for face in cape_of(model) for i in face}, set()) if swatch == CAPE else (set(), set())
    for found in surfaces(model, place.__getitem__):
        tall = model.at("Head")[1]
        if found & coloured and (any(model.lead[i] == "spine_03" for i in found) or min(model.points[i][1] for i in found) < .5 * tall):
            worn |= found
            if painted_seat and hugs(model, found):
                under.update(trousers_under(model, found, swatch))
    cloth = [f for n, f in enumerate(model.faces) if all(i in worn for i in f) and n not in under]
    rest = bones(model, model.model.pose())
    legs = [f for n, f in enumerate(model.faces) if (n in under or not any(i in worn for i in f))
            and all(model.lead[i].startswith(LEG_BONES) and close(model, rest, i) for i in f)]
    return cloth, legs


def trousers_under(model, found, swatch):
    """The faces of a surface from the waist down, when it is trousers painted only at the seat in the cloth's color (what would press through a coat,
    sitting): one that reaches down both legs with most of its leg faces in another color. They are legs or the body, not the garment."""
    if not {"pelvis", "thigh_l", "thigh_r"} <= {model.lead[i] for i in found} or min(model.points[i][1] for i in found) > .3 * model.at("Head")[1]:
        return []
    faces = [(n, face, colour) for n, (face, colour) in enumerate(zip(model.faces, model.swatches)) if face[0] in found]
    legs = [colour for _n, face, colour in faces if all(model.lead[i].startswith(LEG_BONES) for i in face)]
    if sum(colour != swatch for colour in legs) <= .5 * len(legs):
        return []
    return [n for n, face, _colour in faces if all(model.lead[i].startswith((*LEG_BONES, "pelvis")) for i in face)]


def close(model, rest, i):
    """Whether a corner is as near its bone as flesh and trousers are (an apron or a tail of cloth hangs further off)."""
    p = model.points[i]
    return min(math.dist(p, along(p, *segment)) for segment in rest[model.lead[i].rsplit("_", 1)[1]]) < .12


def places(legs):
    """The corners and the middles of the edges of the legs, as pairs of vertex numbers."""
    out = set()
    for f in legs:
        for a, b in zip(f, (f[1], f[2], f[0])):
            out |= {(a, a), (min(a, b), max(a, b))}
    return sorted(out)


def along(p, start, end):
    """The point of the segment start-end nearest to p."""
    way = glbrig.sub(end, start)
    t = max(0.0, min(1.0, glbrig.dot(glbrig.sub(p, start), way) / glbrig.dot(way, way)))
    return tuple(s + t * w for s, w in zip(start, way))


def bones(model, matrices):
    """The segments of each leg, posed: thigh, shin and foot."""
    out = {}
    for side in "lr":
        joints = [glbrig.apply(matrices[model.model.names.index(f"{n}_{side}")], model.at(f"{n}_{side}")) for n in LEG_BONES]
        out[side] = list(zip(joints, joints[1:]))
    return out


class Cloth:
    """The cloth's triangles in one pose, sorted into cubes so that only those near a place are tried."""

    def __init__(self, triangles):
        self.all, self.cubes = [], {}
        for index, tri in enumerate(triangles):
            (ax, ay, az), (bx, by, bz), (cx, cy, cz) = tri          # written out: this is done for every face of every pose
            low, high = (min(ax, bx, cx), min(ay, by, cy), min(az, bz, cz)), (max(ax, bx, cx), max(ay, by, cy), max(az, bz, cz))
            entry = (*low, *high, tri)
            for cube in cubes(low, high):
                self.cubes.setdefault(cube, []).append(index)
            self.all.append(entry)
        self.floor = min(entry[1] for entry in self.all)

    def near(self, low, high):
        """The entries filed in the cubes of a box: every face that meets the box is among them."""
        found = set()
        for cube in cubes(low, high):
            found.update(self.cubes.get(cube, ()))
        return [self.all[i] for i in found]

    def met(self, start, way, end, short):
        """How far along the line (in lengths of way) each face near the stretch start-end crosses it."""
        lx, ly, lz, hx, hy, hz = box = bounds(start, end)
        some = self.near(box[:3], box[3:]) if short else self.all
        near = (tri for ax, ay, az, bx, by, bz, tri in some if ax <= hx and bx >= lx and ay <= hy and by >= ly and az <= hz and bz >= lz)
        return [t for t in (glbrig.hit(start, way, tri) for tri in near) if t is not None]

    def shows(self, axis, p):
        """Whether the cloth lies between the bone and the place and nowhere beyond it."""
        way = glbrig.sub(p, axis)
        if not any(.02 < t < 1.0 for t in self.met(axis, way, p, True)):
            return False
        far = tuple(a + 12.0 * w for a, w in zip(axis, way))
        return not any(meets(entry, axis, far) and self.beyond(axis, way, entry[6]) for entry in self.all)

    def beyond(self, axis, way, tri):
        """Whether the face crosses the line past the place."""
        t = glbrig.hit(axis, way, tri)
        return t is not None and t >= 1.0


def bounds(*points):
    """(lowest x, y, z, highest x, y, z) of some points."""
    xs, ys, zs = zip(*points)
    return min(xs), min(ys), min(zs), max(xs), max(ys), max(zs)


def meets(entry, start, end):
    """Whether an entry's box meets the box of the stretch start-end."""
    lx, ly, lz, hx, hy, hz = bounds(start, end)
    return entry[0] <= hx and entry[3] >= lx and entry[1] <= hy and entry[4] >= ly and entry[2] <= hz and entry[5] >= lz


def cubes(low, high):
    """The cubes a box lies in, each by one number."""
    i, j, k = (int(v * CUBES + 1000.0) for v in low)
    a, b, c = (int(v * CUBES + 1000.0) for v in high)
    if i == a and j == b and k == c:
        return (i * 4000000 + j * 2000 + k,)
    return [x * 4000000 + y * 2000 + z for x in range(i, a + 1) for y in range(j, b + 1) for z in range(k, c + 1)]


def ready(segments):
    """Each segment as (start, way, the way's length squared), for nearest()."""
    ways = ((start, glbrig.sub(end, start)) for start, end in segments)
    return [(*start, *way, glbrig.dot(way, way)) for start, way in ways]


def nearest(p, segments):
    """The point of the leg's segments (as ready() gives them) that is nearest to p, the first of equals: along(), written out."""
    px, py, pz = p
    best, found = math.inf, None
    for sx, sy, sz, wx, wy, wz, square in segments:
        t = ((px - sx) * wx + (py - sy) * wy + (pz - sz) * wz) / square
        t = max(0.0, min(1.0, t))
        q = (sx + t * wx, sy + t * wy, sz + t * wz)
        away = math.dist(p, q)
        if away < best:
            best, found = away, q
    return found


def skinning(model, cloth, spots):
    """What moves the cloth and the places."""
    return Skinning(model.points, model.held, vertices(cloth, spots))


def vertices(cloth, spots):
    """The vertices of the cloth and the places."""
    return {i for pair in spots for i in pair} | {i for f in cloth for i in f}


def through(model, cloth, spots, matrices, moving=None):
    """The places of the legs that show through the cloth in one pose."""
    return showing(model, cloth, spots, matrices, (moving or skinning(model, cloth, spots)).place(matrices))


def showing(model, cloth, spots, matrices, points):
    """The same with every vertex where it already is."""
    return [p for _spot, p, _deep in seen_through(model, cloth, spots, matrices, points)]


def seen_through(model, cloth, spots, matrices, points):
    """[(which place, where it is, how far it is past the cloth)] of those that show through."""
    worn = Cloth([[points[i] for i in f] for f in cloth])
    legs = {side: ready(segments) for side, segments in bones(model, matrices).items()}
    out = []
    for a, b in spots:
        (ax, ay, az), (bx, by, bz) = points[a], points[b]
        p = ((ax + bx) / 2, (ay + by) / 2, (az + bz) / 2)
        axis = nearest(p, legs[model.lead[a].rsplit("_", 1)[1]])
        if max(p[1], axis[1]) >= worn.floor and worn.shows(axis, p):          # under the lowest of the cloth nothing can lie between
            way = glbrig.sub(p, axis)
            last = max(t for t in worn.met(axis, way, p, True) if .02 < t < 1.0)
            out.append(((a, b), p, (1.0 - last) * math.dist(p, axis)))
    return out


def as_sitting(person, model, clip, key):
    """Whether a key is one at which a leg may be through this person's coat as it is in Sit."""
    last = model.model.keys(clip) - 1
    return person in SAT_THROUGH and (clip, True) in (("LieDown", key < NEAR_SIT), ("GetUp", key > last - NEAR_SIT))


def faults(model, swatch, painted_seat=False, person=None):
    """{clip: (keys with a leg through the cloth, the most places at one key)}."""
    cloth, legs = garment(model, swatch, painted_seat)
    if not cloth or not legs:
        raise AssertionError(f"no cloth or no legs found for {swatch}")
    spots, found = places(legs), {}
    moving, known = skinning(model, cloth, spots), {}
    feet = [model.model.names.index(f"{n}_{side}") for n in LEG_BONES for side in "lr"]

    def count(matrices):
        """The number of places through, worked out once for all the keys that hold the cloth and the legs alike."""
        state = moving.state(matrices, feet)
        if state not in known:
            known[state] = len(through(model, cloth, spots, matrices, moving))
        return known[state]

    shaped = shapekeys.Shaped(model, vertices(cloth, spots)) if "Lying" in shapekeys.names(model) else None          # a skirt has a shape of its own on a bed
    for clip in model.model.clips:
        keys = range(0, model.model.keys(clip), 2)
        if shaped and clip in ("LieDown", "Sleep", "GetUp"):
            counts = []
            for key in keys[::20 if clip == "Sleep" else 1]:
                seen = seen_through(model, cloth, spots, model.pose(clip, key), shaped.place(clip, key))
                if seen and as_sitting(person, model, clip, key):
                    sat = {spot: deep for spot, _p, deep in seen_through(model, cloth, spots, model.pose("Sit", 0), shaped.place("Sit", 0))}
                    seen = [one for one in seen if one[2] > sat.get(one[0], 0.0) + 1e-5]
                counts.append(len(seen))
        else:
            counts = [count(model.pose(clip, key)) for key in keys]
        if any(counts):
            found[clip] = (sum(1 for n in counts if n), max(counts))
    return found


class PeopleCloth(unittest.TestCase):
    NAMES = tuple(LONG)[:2]          # the skirts: test_people_cloth_coats.py walks the others, and the runner runs the two side by side

    def test_no_leg_shows_through_a_long_garment(self):
        for name, swatch in ((n, LONG[n]) for n in self.NAMES):
            person, mesh = name.split("#")
            with self.subTest(name):
                model = Skinned(ROOT / "site" / "models" / f"{person}.glb", int(mesh))
                model.mesh_number = int(mesh)
                found = faults(model, swatch, person in PAINTED_SEATS, person)
                # in a squat a shin lies against the back of a skirt below its hem (PeopleSkirts holds what is above it), and a thigh folds up into the
                # belly, through a vest or a cardigan that stops at the hips
                if person in (*SKIRTED, "GP_Grandparent_01", "GP_Worker_01"):
                    found = {clip: seen for clip, seen in found.items() if not clip.startswith("Crouch")}
                if person == "GP_Worker_01":                  # getting down to the seat folds the thighs up into the hem of the vest, as a crouch does
                    found = {clip: seen for clip, seen in found.items() if clip not in ("SitDown", "StandUp")}
                allowed = ALLOWED.get(person, {})
                self.assertEqual({clip: seen for clip, seen in found.items() if seen[1] > allowed.get(clip, 0)}, {})


if __name__ == "__main__":
    unittest.main()
