"""The sea animals (site/models, art/scripts/sea_*.py): their clips, floor, shells that stay joined and face out, mirrored colours, size and budget."""
import copy
import itertools
import json
import math
import unittest
from pathlib import Path

from tests import glbrig, glbskin
from tests.glbflicker import flicker
from tests.test_clean_mesh import FLAT, SHARE, THIN, shape
from tests.test_flush_marks import triangles
from tools import paints

# strings used three times or more
K_TYPE = "type"
K_GLB = "glb"

SITE = Path(__file__).resolve().parents[1] / "site"
SWATCH = {name: i for i, (name, _) in enumerate(paints.palette_entries())}
TYPES = ("animals/fish/", "animals/sea/")
MOVE = {"Swim", "Walk"}
STARFISH = "animals/sea/starfish"
ANEMONE = "animals/sea/anemone"
IDLE_ONLY = {STARFISH, ANEMONE}     # an anemone is fixed to its rock
OCTOPUS_TYPE = "animals/sea/octopus"
JELLY_TYPE = "animals/sea/jellyfish"
CRAB_TYPE = "animals/sea/crab"
SEAHORSE = "animals/fish/seahorse"
LENGTH = {"animals/fish/perch": 0.25, "animals/fish/trout": 0.40, "animals/fish/clownfish": 0.10, "animals/fish/blue-tang": 0.25,   # metres, nose to tail
          "animals/fish/great-white": 4.5, "animals/fish/hammerhead": 3.0, "animals/fish/manta": 2.85, "animals/sea/dolphin": 2.6,
          "animals/sea/orca": 7.0, "animals/sea/whale": 14.0, "animals/sea/seal": 1.75, "animals/sea/turtle": 1.33,
          OCTOPUS_TYPE: 0.89, JELLY_TYPE: 0.307, CRAB_TYPE: 0.18, STARFISH: 0.20}
# these are measured across (the larger horizontal span: curled arms, bell, legs), the others nose to tail
ACROSS = {OCTOPUS_TYPE, JELLY_TYPE, CRAB_TYPE, STARFISH, ANEMONE}
# group 4, the fish
LENGTH.update({"animals/fish/tuna": 2.0, "animals/fish/swordfish": 3.0, "animals/fish/whale-shark": 10.0, "animals/fish/goldfish": 0.15,
               "animals/fish/pufferfish": 0.25, "animals/fish/flounder": 0.40, "animals/fish/moray-eel": 1.2, SEAHORSE: 0.15})
# group 5, the large mammals; the sea lion sits up, so it spans less than it is long
LENGTH.update({"animals/sea/blue-whale": 25.0, "animals/sea/sea-lion": 1.7, "animals/sea/walrus": 3.2, "animals/sea/manatee": 3.0})
# group 8a: moving invertebrates. A type can hold animals of very different sizes (three crabs, three jellyfish, four stars), so those go by id
LENGTH.update({"animals/sea/squid": 0.65, "animals/sea/lobster": 0.52, "animals/sea/prawn": 0.15, ANEMONE: 0.18})
LENGTH_BY_ID = {"GN_EdibleCrab_01": 0.35, "GN_FiddlerCrab_01": 0.07, "GN_CompassJellyfish_01": 0.31, "GN_BarrelJellyfish_01": 0.39,
                "GN_CushionStar_01": 0.19, "GN_BrittleStar_01": 0.20, "GN_SunStar_01": 0.26,
                "GN_Anemone_Closed_01": 0.06}
TALL = {SEAHORSE}     # these are measured from the floor up
# ids whose colours do not mirror left to right, and why
OCTOPUS, CRAB = "GN_Octopus_01", "GN_ShoreCrab_01"
ONE_SIDED = {OCTOPUS,                    # the funnel is on one side, as in life
             CRAB,                       # one claw is larger than the other
             "GN_Lobster_01",            # a crusher and a cutter claw, never the same size in life
             "GN_FiddlerCrab_01",        # the male's one huge claw
             "GN_Flounder_01",           # both eyes and the twisted mouth are on the upper side, not mirrored, as in life
             "GN_Shell_Whelk_01", "GN_Shell_Conch_01",                        # spiral shells
             "GN_Shell_Moon_01", "GN_Shell_Top_01", "GN_Shell_Auger_01", "GN_Shell_Nautilus_01",     # spirals too
             "GN_Shell_Oyster_01",       # an oyster grows to fit its rock, no two sides alike
             "GN_Coral_Branch_01", "GN_Coral_Brain_01", "GN_Coral_Fan_01",   # corals grow irregularly
             "GN_Coral_Table_01", "GN_Coral_Tube_01", "GN_Coral_Cabbage_01", "GN_Coral_Elkhorn_01", "GN_Coral_Branch_02",
             "GN_Coral_Fan_02"}
TRIANGLES = 2700
MORE_TRIANGLES = {OCTOPUS: 3000, "GN_Coral_Brain_01": 3000}     # eight separate arms, their web and suckers on the curled tips
MORE_TRIANGLES["GN_Shell_Top_01"] = 3000                        # its flames are cut into the faces, whorl after whorl
# (the brain coral's narrow winding grooves need a fine grid)
FLOOR = 0.0005               # of the length, how far below y = 0 a key may dip
NEAR = 0.004                 # of the length, how close a mirrored face must be to one of its colour
SAMPLES = 6                  # poses of each clip looked at for parts coming apart
POSES = 8                    # poses of each clip looked at for limbs through bodies and eyes
SKIN_DEPTH = 0.005           # of the length, how deep a limb may press into another shell where skin touches skin
SPACING = 0.015             # of the length, how far apart the points along a limb's edges are
OUTER = 0.10                  # the first tenth of a limb, from its root, may sit in whatever it grows from
RIM_GAP = 0.03               # of an eye's width, how far its rim may stand off the skin
CENTRE = 0.05                # of the length, how far the middle of the bounding box may be from the origin, across and along
EYE_SHARE = 0.12             # no eye is wider than this share of the length
BLACK, WHITE, BURIED = "black", "paint_white", "buried"
GLINT = (BLACK, WHITE)                             # the swatches of an eye: a dark pupil and a white glint
EYE_SWATCHES = {OCTOPUS: (BLACK, "golden")}      # a golden eye with a bar (the crab's black bead on a stalk has the usual glint)
MEMBRANE = 8                # a shell joined at rest to this many limbs is a membrane between them
WITHOUT_EYES = {"GN_Jellyfish_01", "GN_Starfish_01", "GN_CompassJellyfish_01", "GN_BarrelJellyfish_01", "GN_CushionStar_01",
                "GN_BrittleStar_01", "GN_SunStar_01",
                "GN_Anemone_01", "GN_Anemone_Closed_01"}
CAP = 0.04                   # of the length, how wide (at its narrowest) a flat end of a body may be
CAP_EDGE = 30                # degrees: a flat end shows as a disc only where the skin turns away from it by more than this
CAP_FACES = 6                # triangles: the capped end of a loft is a polygon of many
FLAT_ONE = 0.999             # the cosine between the normals of triangles in one plane
PUFF = (0.035, 0.85, 0.35)   # a ball: at least this long (of the length), this round (a sphere is 1) and this much of it outside the body
STEP = 0.003                 # of the length, how much the half width may jump within one slice of STEP_SLICE
STEP_SLICE = 0.01            # of the length
STEP_SPAN = (0.15, 0.85)     # of the body; the two ends round off quickly
# bodies that are not one loft along the length: wings, an upright or bent body, legs, arms, a bell, and the puffed-up ball
BALL_FISH = "GN_Pufferfish_Puffed_01"
NOT_LOFTED = {ANEMONE, "animals/fish/manta", SEAHORSE, "animals/sea/sea-lion", CRAB_TYPE, STARFISH, OCTOPUS_TYPE,
              JELLY_TYPE}
# bodies in several pieces, one ending against the next (a shell on its tail, a mantle round a head): these two show the joint as a flat disc
DISC_JOINTED = {"GN_Squid_01", "GN_Lobster_01"}
# these have round hands, eyes, knobs or arm tips that stand out of the body as they do in life
BALL_JOINTED = {"GN_Squid_01", "GN_Prawn_01", "GN_EdibleCrab_01", "GN_FiddlerCrab_01", "GN_BarrelJellyfish_01"}


def rows(rigged=True):
    assets = json.loads((SITE / "manifest.json").read_text(encoding="utf-8"))["assets"]
    return [a for a in assets if a[K_TYPE].startswith(TYPES) and a["rigged"] == rigged]


def rows_of(ids):
    """The manifest's rows for these ids."""
    assets = json.loads((SITE / "manifest.json").read_text(encoding="utf-8"))["assets"]
    return [a for a in assets if a["id"] in ids]


def length_of(model):
    zs = [p[2] for part in model.parts for p in part.points]
    return max(zs) - min(zs)


def real_length(a):
    return LENGTH_BY_ID.get(a["id"], LENGTH[a[K_TYPE]])


def span_of(a, model):
    """The length the table gives: across the model for those in ACROSS, its height for those in TALL, else nose to tail."""
    if a[K_TYPE] in TALL:
        ys = [p[1] for part in model.parts for p in part.points]
        return max(ys) - min(ys)
    if a[K_TYPE] not in ACROSS:
        return length_of(model)
    return max(max(p[k] for part in model.parts for p in part.points) - min(p[k] for part in model.parts for p in part.points) for k in (0, 2))


def lowest(model, pose):
    return model.lowest(pose)


def middle_off(model, across_span):
    """(x, z): how far the middle of the bounding box is from the origin, as a share of the length."""
    points = [p for part in model.parts for p in part.points]
    return tuple(abs(max(p[k] for p in points) + min(p[k] for p in points)) / 2 / across_span for k in (0, 2))


def extent(points):
    return max(max(p[k] for p in points) - min(p[k] for p in points) for k in range(3))


def eye_shells(ident, model):
    """The indices of the eyes: small shells that have every one of their swatches."""
    if ident in WITHOUT_EYES:
        return []
    wanted = {SWATCH[name] for name in EYE_SWATCHES.get(ident, GLINT)}
    limit = EYE_SHARE * length_of(model)
    only = ident == CRAB
    return [i for i, part in enumerate(model.parts)
            if extent(part.points) < limit and (set(part.swatches) == wanted if only else wanted <= set(part.swatches))]


def body_of(model):
    return max(range(len(model.parts)), key=lambda i: len(model.parts[i].faces))


class Anatomy:
    """What is joined to what at rest, which shells are eyes and limbs, and the points of each limb past its first tenth."""

    def __init__(self, ident, model, length):
        self.model, self.length, self.body = model, length, body_of(model)
        self.rest = glbskin.Posed(model, model.pose())
        seen, count = {}, len(model.parts)
        self.joined = [set() for _ in range(count)]
        for i, j in itertools.combinations(range(count), 2):
            if self.rest.touch(i, j, seen):
                self.joined[i].add(j)
                self.joined[j].add(i)
        self.eyes = eye_shells(ident, model)
        self.hosts = {e: self._host(e) for e in self.eyes}
        solids = self.solids(self.rest.points)
        self.samples = {i: self._outer(i, solids) for i in range(count) if i != self.body and i not in self.eyes}
        self.webs = {i for i in self.samples if len(self.joined[i] & set(self.samples)) >= MEMBRANE}
        self.sunk = {(i, j, n) for i, rows in self.samples.items() for j in self.joined[i]
                     for n, row in enumerate(rows) if solids[j].inside(_sample(self.rest.points[i], row))}

    def solids(self, points):
        return [glbskin.Solid(shell, part.faces) for shell, part in zip(points, self.model.parts)]

    def _host(self, eye):
        """The shell the eye sits in: of those joined to it, the one that holds most of its corners."""
        solids = {j: glbskin.Solid(self.rest.points[j], self.model.parts[j].faces) for j in self.joined[eye] if j not in self.eyes}
        return max(solids, key=lambda j: sum(solids[j].inside(p) for p in self.rest.points[eye]))

    def _root(self, i, solids):
        """The rest points of shell i inside a shell nearer the body; the point nearest the body's middle where none is."""
        order = self._order()
        hosts = [j for j in self.joined[i] if order[j] < order[i]]
        points = self.rest.points[i]
        root = [p for p in points if any(solids[j].inside(p) for j in hosts)]
        if root:
            return root
        middle = _mean(self.rest.points[self.body], range(len(self.rest.points[self.body])))
        return [min(points, key=lambda p: math.dist(p, middle))]

    def _order(self):
        order = {i: len(self.model.parts) for i in range(len(self.model.parts))}
        order[self.body], todo = 0, [self.body]
        for here in todo:
            for other in self.joined[here]:
                if order[other] > order[here] + 1:
                    order[other] = order[here] + 1
                    todo.append(other)
        return order

    def _outer(self, i, solids):
        """The corners and edge middles of shell i past the first tenth of the way out from its root."""
        root, points = self._root(i, solids), self.rest.points[i]
        away = [min(math.dist(p, q) for q in root) for p in points]
        limit = OUTER * max(away)
        far = [a > limit for a in away]
        rows = [((v, v, 0.0),) for v in range(len(points)) if far[v]]
        for a, b in self.model.parts[i].edges:
            if far[a] and far[b]:
                steps = math.ceil(math.dist(points[a], points[b]) / (SPACING * self.length))
                rows.extend(((a, b, k / steps),) for k in range(1, steps))
        return rows

    def _membrane(self, i, j):
        """Whether i is skin stretched between limbs and j one of them (the octopus's web): it goes into them as they close, out of sight."""
        return i in self.webs and j in self.joined[i] and j != self.body

    def through(self, points):
        """(limb, shell, depth) wherever a limb's outer part is deeper inside another shell than skin contact."""
        built = {}
        boxes = [([min(c) for c in zip(*shell)], [max(c) for c in zip(*shell)]) for shell in points]
        bad = []
        for i, rows in self.samples.items():
            near = _neighbours(boxes, i)
            for n, row in enumerate(rows):
                p = _sample(points[i], row)
                around = [j for j in near if _holds(boxes[j], p)]
                bad += [(i, j, depth) for j, depth in self._inside(i, n, p, around, points, built)]
        return bad

    def _inside(self, i, n, p, around, points, built):
        """(shell, depth) for each shell of `around` that sample n of limb i, at p, is too deep in; `built` keeps the shells already solid."""
        for j in around:
            if (i, j, n) in self.sunk or self._membrane(i, j):
                continue
            if j not in built:
                built[j] = glbskin.Solid(points[j], self.model.parts[j].faces)
            if built[j].inside(p) and built[j].deeper(p, SKIN_DEPTH * self.length):
                yield j, round(built[j].distance(p), 4)

    def crossed_eyes(self, posed):
        """(eye, limb) wherever a limb goes through an eye."""
        return [(e, i) for e in self.eyes for i in self.samples
                if i != self.hosts[e] and (posed.crossing(e, i) or posed.crossing(i, e))]

    def eye_faults(self, eye, points):
        """What is wrong with an eye in these points: "buried" (its pupil inside the host) or "floating" (its rim off the skin)."""
        part, host = self.model.parts[eye], self.hosts[eye]
        solid = glbskin.Solid(points[host], self.model.parts[host].faces)
        mine = points[eye]
        centre = _mean(mine, range(len(mine)))
        dark = [(f, _mean(mine, f)) for f, colour in zip(part.faces, part.swatches) if colour in (SWATCH[BLACK], SWATCH[WHITE])]
        front = [(f, mid) for f, mid in dark if not solid.inside(mid)]
        if not front:
            return [BURIED]
        out = _axis(part, mine, solid, front)
        heights = [glbrig.dot(p, out) for p in mine]
        half = (max(heights) + min(heights)) / 2
        pupil = [mid for f, mid in dark if glbrig.dot(mid, out) > half and _facing(mine, f, out) > 0.7]
        faults = [BURIED] if any(solid.inside(mid) for mid in pupil) else []
        if _off_skin(solid, mine, centre, out):
            faults.append("floating")
        return faults


def _off_skin(solid, points, centre, out):
    """Whether part of an eye's rim (the points furthest from its axis) stands off its host."""
    radial = [math.dist(p, _along(centre, out, glbrig.dot(glbrig.sub(p, centre), out))) for p in points]
    width = 2 * max(radial)
    rim = [p for p, r in zip(points, radial) if r > 0.9 * width / 2]
    return any(not solid.inside(p) and solid.distance(p) > RIM_GAP * width for p in rim)


def _holds(box, p):
    lo, hi = box
    return lo[0] < p[0] < hi[0] and lo[1] < p[1] < hi[1] and lo[2] < p[2] < hi[2]


def _neighbours(boxes, i):
    """The shells whose box overlaps shell i's."""
    return [j for j, box in enumerate(boxes) if j != i and _overlap(box, boxes[i])]


def _overlap(one, other):
    """Whether two boxes (lowest corner, highest corner) overlap."""
    return all(one[0][k] < other[1][k] and other[0][k] < one[1][k] for k in (0, 1, 2))


def _axis(part, points, solid, front):
    """The way an eye looks: out of its glint (the top of its dome), else out of the dark face furthest from the host."""
    glint = [row for row in front if part.swatches[part.faces.index(row[0])] == SWATCH[WHITE]]
    top, _ = glint[0] if glint else max(front, key=lambda row: solid.distance(row[1]))
    return _normal([points[v] for v in top])


def _sample(points, row):
    """The point of a sample: the share k of the way along an edge."""
    (a, b, k), = row
    (ax, ay, az), (bx, by, bz) = points[a], points[b]
    return ax + (bx - ax) * k, ay + (by - ay) * k, az + (bz - az) * k


def _mean(points, row):
    return tuple(sum(points[v][k] for v in row) / len(row) for k in range(3))


def _along(point, direction, far):
    return tuple(point[k] + direction[k] * far for k in range(3))


def _normal(tri):
    n = glbrig.cross(glbrig.sub(tri[1], tri[0]), glbrig.sub(tri[2], tri[0]))
    size = glbrig.dot(n, n) ** 0.5 or 1.0
    return tuple(c / size for c in n)


def _facing(points, face, out):
    return glbrig.dot(_normal([points[v] for v in face]), out)


def _outward(solid, point):
    """The outward normal of the solid's face nearest to the point."""
    return _normal(min(solid.triangles, key=lambda tri: math.dist(point, _mean(tri, (0, 1, 2)))))


_ANATOMY = {}


def anatomy_of(a, model):
    """The Anatomy of a manifest row, worked out once."""
    if a["id"] not in _ANATOMY:
        _ANATOMY[a["id"]] = Anatomy(a["id"], model, real_length(a))
    return _ANATOMY[a["id"]]


def poses(model):
    """(clip, key) for POSES keys of every clip."""
    return [(clip, key) for clip in model.clips for key in range(0, model.keys(clip), max(1, model.keys(clip) // POSES))]


def _flat_patches(part):
    """(patches, normals, beside): the triangles of a shell grouped with their neighbours in the same plane, as (normal, faces), each face's normal,
    and the faces on each edge."""
    normals = [_normal([part.points[v] for v in face]) for face in part.faces]
    beside = {}
    for f, face in enumerate(part.faces):
        for u, v in zip(face, face[1:] + face[:1]):
            beside.setdefault(frozenset((u, v)), []).append(f)
    group = list(range(len(part.faces)))

    def find(f):
        while group[f] != f:
            group[f] = group[group[f]]
            f = group[f]
        return f

    for pair in beside.values():
        if len(pair) == 2 and glbrig.dot(normals[pair[0]], normals[pair[1]]) > FLAT_ONE:
            group[find(pair[0])] = find(pair[1])
    patches = {}
    for f in range(len(part.faces)):
        patches.setdefault(find(f), []).append(f)
    return [(normals[faces[0]], faces) for faces in patches.values()], normals, beside


def _turn_at_rim(normal, faces, normals, beside, part):
    """The mean angle, in degrees, between a flat patch and the faces round its rim."""
    mine, angles = set(faces), []
    for f in faces:
        face = part.faces[f]
        for u, v in zip(face, face[1:] + face[:1]):
            for other in set(beside[frozenset((u, v))]) - mine:
                angles.append(math.degrees(math.acos(max(-1.0, min(1.0, glbrig.dot(normal, normals[other]))))))
    return sum(angles) / len(angles) if angles else 0.0


def _narrowest(points, normal):
    """The smaller of the two widths of flat points: across, and square to that."""
    across = _normal([(0, 0, 0), normal, (0, 1, 0)])
    spans = [[glbrig.dot(p, axis) for p in points] for axis in (across, glbrig.cross(normal, across))]
    return min(max(span) - min(span) for span in spans)


def end_discs(model):
    """The widths (share of the length) of the flat ends of the body that show as discs: planes at the front or the back that nothing passes."""
    part, length = model.parts[body_of(model)], length_of(model)
    patches, normals, beside = _flat_patches(part)
    bad = []
    for normal, faces in patches:
        if len(faces) < CAP_FACES or abs(normal[2]) < 0.8:
            continue
        points = [part.points[v] for f in faces for v in part.faces[f]]
        outermost = max(glbrig.dot(p, normal) for p in part.points) <= max(glbrig.dot(p, normal) for p in points) + 0.002 * length
        wide = _narrowest(points, normal) / length
        if outermost and wide > CAP and _turn_at_rim(normal, faces, normals, beside, part) > CAP_EDGE:
            bad.append(round(wide, 3))
    return bad


def _area(part):
    total = 0.0
    for a, b, c in part.faces:
        n = glbrig.cross(glbrig.sub(part.points[b], part.points[a]), glbrig.sub(part.points[c], part.points[a]))
        total += glbrig.dot(n, n) ** 0.5 / 2
    return total


def proud_balls(ident, model):
    """(shell, roundness) of every shell but the body and the eyes that is a ball standing out of the body: round (6 sqrt(pi) volume / area^1.5,
    1 for a sphere), big, and much of it outside the body."""
    least, round_, outside = PUFF
    body = body_of(model)
    solid = glbskin.Solid(model.parts[body].points, model.parts[body].faces)
    skip = {body, *eye_shells(ident, model)}
    bad = []
    for i, part in enumerate(model.parts):
        if i in skip or extent(part.points) < least * length_of(model):
            continue
        roundness = 6 * math.sqrt(math.pi) * abs(glbskin.volume(part)) / _area(part) ** 1.5
        if roundness > round_ and sum(not solid.inside(p) for p in part.points) > outside * len(part.points):
            bad.append((i, round(roundness, 2)))
    return bad


def _half_width(part, z):
    """How far the shell reaches to the side where the plane across it at z cuts it."""
    xs = []
    for u, v in part.edges:
        a, b = part.points[u], part.points[v]
        if (a[2] - z) * (b[2] - z) <= 0 and a[2] != b[2]:
            xs.append(a[0] + (b[0] - a[0]) * (z - a[2]) / (b[2] - a[2]))
    return max(xs, default=0.0)


def width_steps(model):
    """(where, size) of each sudden change of the body's half width, seen from above: the change over one slice less the mean of the changes two
    slices before and after it."""
    part, length = model.parts[body_of(model)], length_of(model)
    low, high = (end(p[2] for p in part.points) for end in (min, max))
    count = int((high - low) / (STEP_SLICE * length))
    widths = [_half_width(part, low + (i + 0.5) * STEP_SLICE * length) / length for i in range(count)]
    change = [b - a for a, b in zip(widths, widths[1:])]
    jumps = [((i + 1) / count, abs(change[i] - (change[i - 2] + change[i + 2]) / 2)) for i in range(2, len(change) - 2)]
    return [(round(at, 2), round(size, 4)) for at, size in jumps if STEP_SPAN[0] < at < STEP_SPAN[1] and size > STEP]


def inside_out(model):
    return [i for i, part in enumerate(model.parts) if not (part.closed and glbskin.volume(part) > 0)]


def _near(point, tri, tol):
    """Whether point lies within tol of the triangle's plane and inside it (in the plane, with the same slack)."""
    a, b, c = tri
    n = glbrig.cross(glbrig.sub(b, a), glbrig.sub(c, a))
    size = glbrig.dot(n, n) ** 0.5
    if size == 0 or abs(glbrig.dot(n, glbrig.sub(point, a))) / size > tol:
        return False
    for u, v in ((a, b), (b, c), (c, a)):
        edge = glbrig.sub(v, u)
        out = glbrig.cross(edge, n)
        if glbrig.dot(out, glbrig.sub(point, u)) > tol * glbrig.dot(out, out) ** 0.5:
            return False
    return True


def _cells(tri, tol, cell):
    """The cells of a cube grid that a triangle's box, grown by tol, reaches into."""
    spans = [range(int((min(p[k] for p in tri) - tol) // cell), int((max(p[k] for p in tri) + tol) // cell) + 1) for k in range(3)]
    return itertools.product(*spans)


def _grid(model, tol, cell):
    """The faces as (swatch, triangle), and (swatch, cell) -> the triangles of that colour that reach into the cell."""
    faces = [(colour, [part.points[v] for v in face]) for part in model.parts for face, colour in zip(part.faces, part.swatches)]
    grid = {}
    for colour, tri in faces:
        for key in _cells(tri, tol, cell):
            grid.setdefault((colour, key), []).append(tri)
    return grid, faces


def unmirrored(model):
    """Faces whose mirror image (x -> -x) lies on no face of the same colour."""
    tol = NEAR * length_of(model)
    cell = 16 * tol
    grid, faces = _grid(model, tol, cell)
    bad = []
    for colour, tri in faces:
        mid = [sum(p[k] for p in tri) / 3 for k in range(3)]
        mid[0] = -mid[0]
        near = grid.get((colour, tuple(int(c // cell) for c in mid)), ())
        if not any(_near(mid, other, tol) for other in near):
            bad.append((colour, mid))
    return bad


class Group(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = rows()
        cls.models = {a["id"]: glbskin.Model(SITE / a[K_GLB]) for a in cls.rows}

    def test_every_one_has_idle_and_a_way_of_moving(self):
        self.assertTrue(self.rows)
        for a in self.rows:
            with self.subTest(a["id"]):
                clips = set(a["clips"])
                self.assertIn("Idle", clips)
                if a[K_TYPE] not in IDLE_ONLY:
                    self.assertTrue(clips & MOVE, clips)
                self.assertEqual(set(self.models[a["id"]].clips), clips)

    def test_nothing_sinks_below_the_floor_in_any_key(self):
        for name, model in self.models.items():
            floor = -FLOOR * length_of(model)
            for clip in model.clips:
                with self.subTest(name, clip=clip):
                    self.assertGreater(min(lowest(model, model.pose(clip, k)) for k in range(model.keys(clip))), floor)

    def test_no_shell_comes_loose_in_any_clip(self):
        for name, model in self.models.items():
            seen = {}
            for clip in model.clips:
                for key in range(0, model.keys(clip), max(1, model.keys(clip) // SAMPLES)):
                    with self.subTest(name, clip=clip, key=key):
                        self.assertEqual(glbrig.loose(glbskin.Posed(model, model.pose(clip, key)), seen), [])

    def test_every_shell_is_closed_and_faces_out(self):
        for name, model in self.models.items():
            with self.subTest(name):
                self.assertEqual(inside_out(model), [])

    def test_no_body_ends_in_a_flat_disc(self):
        for a in self.rows:
            if a["id"] not in DISC_JOINTED:
                with self.subTest(a["id"]):
                    self.assertEqual(end_discs(self.models[a["id"]]), [])

    def test_no_ball_stands_proud_of_a_body(self):
        for a in self.rows:
            if a["id"] not in BALL_JOINTED:
                with self.subTest(a["id"]):
                    self.assertEqual(proud_balls(a["id"], self.models[a["id"]]), [])

    def test_the_outline_from_above_has_no_step(self):
        for a in self.rows:
            if a[K_TYPE] not in NOT_LOFTED and a["id"] != BALL_FISH:
                with self.subTest(a["id"]):
                    self.assertEqual(width_steps(self.models[a["id"]]), [])

    def test_a_walrus_sculls_with_its_hind_flippers_in_turn(self):
        """The hind flippers swing from side to side further than the fore ones beat, and each opens while the other is folded in."""
        model = self.models["GN_Walrus_01"]
        track = {limb: [] for limb in ("Hind_L", "Hind_R", "Hand_L")}
        groups = {limb: [(i, v) for i, part in enumerate(model.parts) for v, own in enumerate(part.weights)
                         if all(model.names[bone] == limb for bone, _ in own)] for limb in track}
        for key in range(model.keys("Swim")):
            points = model.skinned(model.pose("Swim", key))
            for limb, where in groups.items():
                track[limb].append([sum(points[i][v][c] for i, v in where) / len(where) for c in range(3)])
        spread = {limb: [max(p[c] for p in path) - min(p[c] for p in path) for c in range(3)] for limb, path in track.items()}
        for side in ("Hind_L", "Hind_R"):
            self.assertGreater(spread[side][0], 1.5 * max(spread["Hand_L"]))
        left, right = ([abs(p[0]) for p in track[limb]] for limb in ("Hind_L", "Hind_R"))
        self.assertGreater(abs(left.index(max(left)) - right.index(max(right))), model.keys("Swim") // 3)

    def test_colours_mirror_left_to_right(self):
        for name, model in self.models.items():
            if name not in ONE_SIDED:
                with self.subTest(name):
                    self.assertEqual(unmirrored(model)[:5], [])

    def test_no_limb_goes_through_a_body_and_no_eye_is_crossed(self):
        for a in self.rows:
            model = self.models[a["id"]]
            anatomy = anatomy_of(a, model)
            for clip, key in poses(model):
                with self.subTest(a["id"], clip=clip, key=key):
                    posed = glbskin.Posed(model, model.pose(clip, key))
                    self.assertEqual(anatomy.through(posed.points)[:4], [])
                    self.assertEqual(anatomy.crossed_eyes(posed)[:4], [])

    def test_every_eye_sits_in_the_skin(self):
        for a in self.rows:
            anatomy = anatomy_of(a, self.models[a["id"]])
            with self.subTest(a["id"]):
                self.assertEqual(len(anatomy.eyes), 0 if a["id"] in WITHOUT_EYES else 2)
                for eye in anatomy.eyes:
                    self.assertEqual(anatomy.eye_faults(eye, anatomy.rest.points), [])

    def test_the_origin_is_under_the_middle(self):
        for a in self.rows:
            with self.subTest(a["id"]):
                self.assertLess(max(middle_off(self.models[a["id"]], span_of(a, self.models[a["id"]]))), CENTRE)

    def test_triangles_and_real_length(self):
        for a in self.rows:
            with self.subTest(a["id"]):
                self.assertLessEqual(a["triangles"], MORE_TRIANGLES.get(a["id"], TRIANGLES))
                real = real_length(a)
                self.assertAlmostEqual(span_of(a, self.models[a["id"]]), real, delta=0.05 * real)


class StillLife(unittest.TestCase):
    """The shells and corals: no rig, the same closed and facing-out shells, mirrored where they should be, on the floor and in budget."""

    @classmethod
    def setUpClass(cls):
        cls.rows = rows(False)
        cls.models = {a["id"]: glbskin.Static(SITE / a[K_GLB]) for a in cls.rows}

    def test_every_shell_is_closed_and_faces_out(self):
        self.assertTrue(self.rows)
        for name, model in self.models.items():
            with self.subTest(name):
                self.assertEqual(inside_out(model), [])

    def test_colours_mirror_left_to_right(self):
        for name, model in self.models.items():
            if name not in ONE_SIDED:
                with self.subTest(name):
                    self.assertEqual(unmirrored(model)[:5], [])

    def test_the_origin_is_under_the_middle(self):
        for a in self.rows:
            with self.subTest(a["id"]):
                points = [p for part in self.models[a["id"]].parts for p in part.points]
                span = max(max(p[k] for p in points) - min(p[k] for p in points) for k in (0, 2))
                self.assertLess(max(middle_off(self.models[a["id"]], span)), CENTRE)

    def test_triangles_and_floor(self):
        for a in self.rows:
            with self.subTest(a["id"]):
                self.assertLessEqual(a["triangles"], MORE_TRIANGLES.get(a["id"], TRIANGLES))
                low = min(p[1] for part in self.models[a["id"]].parts for p in part.points)
                self.assertAlmostEqual(low, 0.0, delta=FLOOR * 0.5)


def unit_triangles(path):
    """[(swatch, triangle)] of a GLB scaled to a longest side of 1, the scale at which tests.test_clean_mesh's limits are read for any animal."""
    found = triangles(path)
    points = [p for _, tri in found for p in tri]
    size = max(max(p[k] for p in points) - min(p[k] for p in points) for k in range(3))
    return [(swatch, tuple(tuple(c / size for c in p) for p in tri)) for swatch, tri in found]


def unclean(found):
    """(triangles without area, whether there are more slivers than allowed)."""
    shapes = [shape(*tri) for _, tri in found]
    return sum(area < FLAT for area, _ in shapes), sum(low < THIN for _, low in shapes) > SHARE * len(shapes)


class CleanSkins(unittest.TestCase):
    """Every sea model, moving or still: no flat triangle, hardly a sliver and nothing that flickers."""

    @classmethod
    def setUpClass(cls):
        cls.found = {a["id"]: unit_triangles(SITE / a[K_GLB]) for a in rows() + rows(False)}

    def test_no_flat_triangle_and_hardly_a_sliver(self):
        self.assertTrue(self.found)
        for name, found in self.found.items():
            with self.subTest(name):
                self.assertEqual(unclean(found), (0, False))

    def test_nothing_flickers(self):
        for name, found in self.found.items():
            with self.subTest(name):
                self.assertEqual(flicker(found), [])

    def test_a_flat_triangle_and_slivers_are_seen(self):
        found = next(iter(self.found.values()))
        swatch, (a, b, _) = found[0]
        flat = (swatch, (a, b, tuple((p + q) / 2 for p, q in zip(a, b))))
        self.assertEqual(unclean([flat] * len(found)), (len(found), True))


class TheChecksCanFail(unittest.TestCase):
    """Each check is fed a broken copy of a real model and has to say so."""

    @classmethod
    def setUpClass(cls):
        cls.model = glbskin.Model(SITE / rows()[0][K_GLB])

    def broken(self):
        model = copy.copy(self.model)
        model.parts = [copy.copy(p) for p in self.model.parts]
        return model

    def test_a_flipped_shell_is_inside_out(self):
        model = self.broken()
        model.parts[0].faces = [(a, c, b) for a, b, c in model.parts[0].faces]
        self.assertEqual(inside_out(model), [0])

    def test_a_shell_moved_away_is_loose(self):
        model = self.broken()
        small = min(range(len(model.parts)), key=lambda i: len(model.parts[i].faces))
        model.parts[small].points = [(x, y + length_of(model), z) for x, y, z in model.parts[small].points]
        self.assertIn(small, glbrig.loose(glbskin.Posed(model, model.pose()), {}))

    def test_a_repainted_side_does_not_mirror(self):
        model = self.broken()
        part = max(model.parts, key=lambda p: len(p.faces))
        left = next(i for i, f in enumerate(part.faces) if all(part.points[v][0] > 0.001 for v in f))
        part.swatches = list(part.swatches)
        part.swatches[left] = 255
        self.assertTrue(unmirrored(model))

    def anatomy(self):
        first = rows()[0]
        return Anatomy(first["id"], self.model, real_length(first))

    def test_a_fin_through_the_body_is_seen(self):
        anatomy = self.anatomy()
        limb = max(anatomy.samples, key=lambda i: len(anatomy.samples[i]))
        points = list(anatomy.rest.points)
        middle = _mean(points[anatomy.body], range(len(points[anatomy.body])))
        here = _mean(points[limb], range(len(points[limb])))
        points[limb] = [tuple(p[k] + middle[k] - here[k] for k in range(3)) for p in points[limb]]
        self.assertTrue(anatomy.through(points))

    def test_a_floating_or_buried_eye_is_seen(self):
        anatomy = self.anatomy()
        eye = anatomy.eyes[0]
        mine = anatomy.rest.points[eye]
        host = anatomy.hosts[eye]
        out = _outward(glbskin.Solid(anatomy.rest.points[host], self.model.parts[host].faces), _mean(mine, range(len(mine))))
        for share, fault in ((0.6, "floating"), (-0.6, BURIED)):
            points = list(anatomy.rest.points)
            points[eye] = [_along(p, out, share * extent(mine)) for p in mine]
            self.assertIn(fault, anatomy.eye_faults(eye, points))

    def test_an_origin_off_the_middle_is_seen(self):
        model = self.broken()
        for part in model.parts:
            part.points = [(x + length_of(self.model), y, z) for x, y, z in part.points]
        self.assertGreater(max(middle_off(model, length_of(self.model))), CENTRE)

    def test_a_dip_under_the_floor_is_seen(self):
        model = self.broken()
        model.parts[0].points = [(x, y - length_of(model), z) for x, y, z in model.parts[0].points]
        self.assertLess(lowest(model, model.pose()), -FLOOR * length_of(model))


if __name__ == "__main__":
    unittest.main()
