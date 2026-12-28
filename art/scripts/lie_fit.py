"""The hanging cloth and long hair of a sleeper through LieDown, Sleep and GetUp, fitted to the whole of the three clips at once.

One shape for lying cannot serve every key: what lies well asleep has a knee through it half way down, and what clears the knee is in the way of the hand.
So each clip has a few shapes more ("Bed1", "Bed2", ...), each on for a stretch of a move and off again along a smooth curve (`curves`), and "Lying" itself
is corrected with them. What they hold is found here together, by least squares: for every few keys, how far each place of the cloth has to go to be outside
the limbs, the trunk and the bed (`_contacts`), against the cloth keeping the lengths of its edges, its layers their order, and neighbours moving alike.
What is asked for is worked out anew from where the cloth has come to, some rounds over.

Works on lie_body's plain numbers, in metres."""

import numpy as np

import lie_body
from lie_body import DRAWN, LYING

FPS = 60
# seconds in a move at which each of its shapes is all the way on; before the first and after the last it goes from and to nothing
TIMES = {"LieDown": (0.0, .27, .60, .90, 1.20, 1.50, 1.90, 2.35, 2.90), "GetUp": (.05, .35, .75, 1.10, 1.40, 1.68, 2.02, 2.32, 2.90)}
STEP, CLOSER = 3, 2             # every so many keys are fitted, and of someone whose layers are tied (`layered`)
ROUNDS, MORE = 22, 27           # so many times over
HOLDS, LATER = 15, 24           # rounds after which it is made to come to rest
LOOKED = 6                      # rounds after which what is still through is looked for one by one
SPACING = .04                   # metres between the places looked at on cloth
SKIN = .03                      # and on the body
BEHIND = .035                   # how far aside of a place of skin cloth may be and still have to be outside it
DEEP = .18                      # how far through a limb cloth is still brought back
SUNK = .020                     # how deep in the cloth under it hair still counts as lying on that
CALM = 1.0                      # how much more each round holds on to what the one before it found
BELOW = .10                     # metres under the neck's joint from which hair lies on the cloth behind it and not on a shoulder
UPPER = .03                     # metres of cloth that lies on another layer at rest
ASKED, MOST_ASKED = (20.0, 40.0), 800.0        # what a place found still through counts for at first (and in the closer fit), and at the most
LAID = {"LieDown": lambda key: key >= 70, "Sleep": lambda key: True, "GetUp": lambda key: key <= 100}         # when a gown without long hair on it has its two walls held firmly together
GOWN_ASKED = 120.0              # and at the most for a gown to come out of the bed, or it is pressed flat
TOP = .10                       # metres from its top down that a cape stays on the shoulders
IN_HAIR = .005                  # metres hair is in the body at the most by a way out that is believed: further, the way may go through an arm
HELD = .006                     # cloth no further than this outside what is asked for is kept from sinking back
GROUPS = {"legs": ("thigh", "calf", "foot", "ball"), "trunk": ("pelvis", "spine", "clavicle"), "neck": ("neck",), "arm_l": ("lowerarm_l",), "arm_r": ("lowerarm_r",)}


LENGTH = {"LieDown": 3.0, "GetUp": 3.0}                         # seconds


def ease(u):
    u = np.clip(u, 0.0, 1.0)
    return u * u * u * (u * (6 * u - 15) + 10)


PLACE = "pc,pcd->pd"            # shares of corners, the corners -> places
SLIT = .03                      # metres between the two halves of a cape that is open down the back
HOP = .036                      # metres ENDS may move the cloth
COMES, GOES = .21, {"LieDown": .25, "GetUp": .70}          # seconds from a move's sitting end in which it comes, and then goes
ON_BED = .0055                  # metres over the bed that cloth lies which the body does not hide
UNDER = .012                    # and how far a cape may be in it under the body, that is in it too
IN_BED = .006                   # and how far a gown, that has its under side in the bed as the body has, may be in it
HIDES = .15                     # metres over a place of cloth that the body hides it from
ENDS = "Bed0"                   # on just after a move begins and just before it ends sitting: for a coat with a leg through it as it is sat on


def names():
    return [f"Bed{n + 1}" for n in range(sum(len(t) - 2 for t in TIMES.values()))]


def sitting(clip, seconds):
    """How much of ENDS is on: nothing at the very end, where the pose is Sit's."""
    if clip not in LENGTH:
        return 0.0
    since = seconds if clip == "LieDown" else LENGTH[clip] - seconds
    return float(ease(since / COMES) * (1.0 - ease((since - COMES) / GOES[clip])))


def curves(clip, seconds):
    """{shape: how much of it there is} at some time of a clip."""
    n = 0
    out = {ENDS: sitting(clip, seconds)}
    for name, times in TIMES.items():
        for a, b, c in zip(times, times[1:], times[2:]):
            n += 1
            on = 0.0
            if name == clip:
                on = float(ease((seconds - a) / (b - a)) if seconds < b else 1.0 - ease((seconds - b) / (c - b)))
            out[f"Bed{n}"] = on
    return out


def _grid(size):
    n = int(np.clip(np.ceil(size), 1, 9))
    return np.array([(i, j, n - i - j) for i in range(n + 1) for j in range(n + 1 - i)]) / n


def _places(points, faces, spacing):
    """(corners, shares) of places all over some faces, no two that look the same way as near each other as half of the spacing."""
    corners, shares, ways = [], [], []
    normal = lie_body.unit(np.cross(points[faces[:, 1]] - points[faces[:, 0]], points[faces[:, 2]] - points[faces[:, 0]]))
    long = np.linalg.norm(points[faces] - points[np.roll(faces, 1, axis=1)], axis=2).max(axis=1)
    for face, size, way in zip(faces, long, normal):
        grid = _grid(size / spacing)
        ways.append(np.tile(way, (len(grid), 1)))
        corners.append(np.tile(face, (len(grid), 1)))
        shares.append(grid)
    corners, shares = np.concatenate(corners), np.concatenate(shares)
    at = np.einsum(PLACE, shares, points[corners])
    _, first = np.unique(np.c_[(at / (.5 * spacing)).round(), np.concatenate(ways).round()], axis=0, return_index=True)
    return corners[first], shares[first]


def around(points, triangles):
    """How much of the way round each point the triangles are: near 1 in what they close in, near 0 outside it, even where that is open somewhere."""
    a, b, c = (triangles[None, :, n] - points[:, None] for n in range(3))
    x, y, z = (np.linalg.norm(v, axis=2) for v in (a, b, c))
    dot = lambda u, v: (u * v).sum(axis=2)
    return np.arctan2(dot(a, np.cross(b, c)), x * y * z + dot(a, b) * z + dot(b, c) * x + dot(c, a) * y).sum(axis=1) / (2 * np.pi)


def hidden(points, triangles):
    """Which points are in the body, or have it close over them, as seen from straight above."""
    a, b, c = triangles[:, 0], triangles[:, 1], triangles[:, 2]
    det = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1])
    keep = np.abs(det) > 1e-10
    a, b, c, det = a[keep], b[keep], c[keep], det[keep]
    px, py = points[:, 0, None] - c[:, 0], points[:, 1, None] - c[:, 1]
    u = ((b[:, 1] - c[:, 1]) * px + (c[:, 0] - b[:, 0]) * py) / det
    v = ((c[:, 1] - a[:, 1]) * px + (a[:, 0] - c[:, 0]) * py) / det
    over = np.where((u >= 0) & (v >= 0) & (u + v <= 1), u * a[:, 2] + v * b[:, 2] + (1 - u - v) * c[:, 2], -np.inf) - points[:, 2, None]
    return ((over > 0) & (over < HIDES)).any(axis=1) | ((over > 0).sum(axis=1) % 2 == 1)


def crossings(points, triangles, way, under=None):
    """(how far each point has to go along `way` to be out of everything the triangles close in, 0 for one that is in nothing), which triangle it comes
    out of), and between them, with `under` (which triangles count for it), how far back against it the first of their fronts is (and then which that is)."""
    across = lie_body.unit(np.cross(way, (1.0, 0.0, 0.0) if abs(way[0]) < .9 else (0.0, 1.0, 0.0)))
    frame = np.stack((across, np.cross(way, across), way))
    p, t = (points @ frame.T).astype(np.float32) + np.float32((1.3e-6, 1.7e-6, 0)), (triangles @ frame.T).astype(np.float32)
    use = np.flatnonzero(((t.max(axis=1) > p.min(axis=0)) & (t.min(axis=1) < p.max(axis=0)))[:, :2].all(axis=1))
    t = t[use]
    a, b, c = t[:, 0], t[:, 1], t[:, 2]
    area = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    good = np.abs(area) > 1e-9
    use, a, b, c, area = use[good], a[good], b[good], c[good], area[good]
    side = lambda u, v: (p[:, :1] * (u[:, 1] - v[:, 1]) + p[:, 1:2] * (v[:, 0] - u[:, 0]) + (u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0])) / area
    wa, wb = side(b, c), side(c, a)
    who, which = np.nonzero((wa >= 0) & (wb >= 0) & (wa + wb <= 1))
    sa, sb = wa[who, which], wb[who, which]
    far = sa * a[which, 2] + sb * b[which, 2] + (1 - sa - sb) * c[which, 2] - p[who, 2]
    leaves = np.sign(area[which])
    out = np.zeros(len(points))
    on = far > 0
    order = np.lexsort((far[on], who[on]))
    w, f, s = who[on][order], far[on][order], leaves[on][order]
    met = np.zeros(len(points), dtype=int)
    if len(w):
        total = np.bincount(w, s, len(points))
        run = np.cumsum(s)
        start = np.r_[0, np.flatnonzero(np.diff(w)) + 1]
        run -= np.repeat(np.r_[0, run[start[1:] - 1]], np.diff(np.r_[start, len(w)]))
        clear_ = np.flatnonzero((total[w] > .5) & (run >= total[w] - .5))
        first, at = np.unique(w[clear_], return_index=True)
        out[first] = f[clear_[at]]
        met[first] = use[which[on][order][clear_[at]]]
    back = np.full(len(points), np.inf)
    if under is None:
        return out, back, met
    on = (far <= 0) & (leaves > 0) & (out[who] == 0) & under[use[which]]
    order = np.lexsort((-far[on], who[on]))
    first, at = np.unique(who[on][order], return_index=True)
    back[first], met[first] = -far[on][order][at], use[which[on][order][at]]
    return out, back, met


def _edges(faces):
    return np.unique(np.sort(np.concatenate((faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]])), axis=1), axis=0)


def across(start, end, triangles):
    """(which lines, through which triangles, how far along, the shares of its corners there) of the lines from start to end that go through one."""
    low, high = np.minimum(start, end), np.maximum(start, end)
    i, j = np.nonzero(((low[:, None] <= triangles.max(axis=1)[None]) & (high[:, None] >= triangles.min(axis=1)[None])).all(axis=2))
    way, a, u, v = (end - start)[i], triangles[j, 0], triangles[j, 1] - triangles[j, 0], triangles[j, 2] - triangles[j, 0]
    h = np.cross(way, v)
    size = (u * h).sum(axis=1)
    size[np.abs(size) < 1e-12] = np.inf
    s = start[i] - a
    q = np.cross(s, u)
    b, c, t = (s * h).sum(axis=1) / size, (way * q).sum(axis=1) / size, (v * q).sum(axis=1) / size
    hit = np.isfinite(size) & (b >= 0) & (c >= 0) & (b + c <= 1) & (t > 0) & (t < 1)
    return i[hit], j[hit], t[hit], np.stack((1 - b - c, b, c), axis=1)[hit]


class Fit:
    """The unknowns and what is asked of them."""

    def __init__(self, body, clips, bed, layered=False):
        """layered: a cape or long hair over a gown or a coat, whose walls are kept together and which may come off what is under it. clips: {name: [(turns, hips, slides)]}, Sleep's its breaths; bed: (surface, pillow, edge, (where the pillow is along the bed, across))."""
        self.body, self.bed, self.layered = body, bed, layered
        self.step = CLOSER if layered else STEP
        self.free = np.flatnonzero(body.loose | body.cloth)
        self.isfree = body.loose | body.cloth
        self.number = np.full(len(body.points), -1)
        self.number[self.free] = np.arange(len(self.free))
        self.shapes = [LYING, *names(), ENDS]
        self._pose(clips)
        self._cloth()
        self._skin()
        self.d = np.zeros((len(self.shapes), len(self.free), 3))

    # ---------------------------------------------------------------------------------------------------------------- the keys

    def _pose(self, clips):
        body, self.keys = self.body, []
        for clip, poses in clips.items():
            for k in (range(len(poses)) if clip == "Sleep" else sorted({*range(0, len(poses), self.step), len(poses) - 1})):
                turns, hips, slides = poses[k]
                on = curves(clip, k / FPS)
                lying = float(slides.get(LYING, (0.0,))[0]) + float(slides.get(DRAWN, (0.0,))[0]) if clip != "Sleep" else 1.0
                self.keys.append((clip, k, body.pose(turns, hips, {b: v for b, v in slides.items() if b not in (LYING, DRAWN)}), [lying, *(on[name] for name in self.shapes[1:])]))
        self.share = np.array([key[3] for key in self.keys])
        self.asleep = np.array([key[0] == "Sleep" for key in self.keys])
        turned = np.concatenate([np.concatenate((key[2].turned, np.eye(3)[None]))[None] for key in self.keys])
        self.blend = np.einsum("knvij,vn->kvij", turned[:, body.index[self.free].T], body.weight[self.free])
        settled = body.settled[self.free] if body.settled is not None else np.zeros((len(self.free), 3))
        pressed = np.array([body.skin(key[2], self.free) for key in self.keys])
        self.base = pressed + np.einsum("kvij,k,vj->kvi", self.blend, self.share[:, 0], settled)
        self.pressed = pressed

    # ---------------------------------------------------------------------------------------------------------------- what the cloth is

    def _cloth(self):
        body, free = self.body, self.free
        up = body.upright
        faces = body.faces[self.isfree[body.faces].all(axis=1)]
        self.faces = self.number[faces]
        rest = up[free]
        self.rest = rest
        self.hair = body.hair[free]
        middle = np.stack((np.zeros(len(free)), body.middle_y(free), rest[:, 2]), axis=1)
        neck = body.heads[body.number["neck_01"]]
        head = body.heads[body.number["Head"]] + (0, 0, .08)
        high = self.hair & (rest[:, 2] > head[2] - .08)
        middle[high] = head
        low = self.hair & ~high & (rest[:, 2] > neck[2] - .03)
        middle[low] = np.c_[np.zeros(low.sum()), np.full(low.sum(), neck[1]), rest[low, 2]]
        out = rest - middle
        out[~high, 2] = 0.0
        self.behind = rest[:, 1] > middle[:, 1]
        # what hangs down the back or the front looks straight back or ahead over the trunk's width
        width = np.where(rest[:, 2] > neck[2] - .12, 1.0, .35)
        out[~high, 0] *= width[~high]
        self.out = lie_body.unit(out)
        edges = np.sort(np.concatenate([self.faces[:, [0, 1]], self.faces[:, [1, 2]], self.faces[:, [2, 0]]]), axis=1)
        self.edges = np.unique(edges, axis=0)
        long = np.linalg.norm(rest[self.edges[:, 0]] - rest[self.edges[:, 1]], axis=1)
        self.edges, self.long = self.edges[long > 1e-4], long[long > 1e-4]
        self.corner, self.part = _places(rest, self.faces, SPACING)
        self.side = lie_body.unit(np.einsum(PLACE, self.part, self.out[self.corner]))
        self.cape = self._capes()
        self.is_hair = self.hair[self.corner[:, 0]]
        self.is_cape = self.cape[self.corner[:, 0]]

    def _capes(self):
        """Which points are of a cape: loose cloth in one piece that hangs down the back from the shoulders."""
        body, out = self.body, np.zeros(len(self.free), dtype=bool)
        tall = body.heads[body.number["Head"], 2]
        for piece in lie_body.pieces(self.rest, self.faces):
            mine = np.unique(piece)
            z = self.rest[mine, 2]
            if not self.hair[mine].any() and z.max() > .8 * tall and z.min() < .55 * tall and self.behind[mine].mean() > .6:
                out[mine] = True
        return out

    def _skin(self):
        """The places of the body that cloth has to stay outside of, a group of bones at a time, posed: (points, normals)."""
        body = self.body
        solid = ~self.isfree & (body.mesh == 0)
        self.solid = {}
        ends = {side: (f"lowerarm_{side}", f"hand_{side}", *lie_body.digit_bones(side)) for side in "lr"}
        for group, bones in {**GROUPS, "arm_l": ends["l"], "arm_r": ends["r"], "upper_l": ("upperarm_l",), "upper_r": ("upperarm_r",)}.items():
            faces = body.faces[(solid & body.of(*bones))[body.faces].all(axis=1)]
            if not len(faces):
                continue
            corner, part = _places(body.points, faces, SKIN)
            face_of = {}
            for f in faces:
                face_of.setdefault(tuple(sorted(f)), f)
            own = np.array([face_of[tuple(sorted(c))] for c in corner])
            self.solid[group] = corner, part, own
        self.posed = []
        fronts = self._fronts() if "legs" in self.solid else ()
        for key in self.keys:
            skin = body.skin(key[2])
            here = {}
            for group, (corner, part, own) in self.solid.items():
                at = np.einsum(PLACE, part, skin[corner])
                here[group] = at, lie_body.unit(np.cross(skin[own[:, 1]] - skin[own[:, 0]], skin[own[:, 2]] - skin[own[:, 0]]))
            here["round"] = self._round(here)
            knees = max(key[2].heads[body.number[f"calf_{side}"]][2] - key[2].heads[body.number[f"thigh_{side}"]][2] for side in "lr")
            if "legs" in here:
                here["bare"] = here["legs"]
            if "legs" in here and (key[3][0] < .5 or knees > .08):          # with the legs down the cloth lies on them as it does asleep
                here["legs"] = self._bridged(here["legs"], fronts)
            self.posed.append(here)
        self._layers()

    def _fronts(self):
        """Pairs of the places of the legs, the left's and the right's, that are the most to the front at each height, and the most to the back: cloth
        goes straight from one to the other and does not hang down between them."""
        body = self.body
        corner, part, own = self.solid["legs"]
        at = np.einsum(PLACE, part, body.upright[corner])
        way = lie_body.unit(np.cross(body.upright[own[:, 1]] - body.upright[own[:, 0]], body.upright[own[:, 2]] - body.upright[own[:, 0]]))
        low, high = body.heads[body.number["foot_l"], 2], body.heads[body.number["thigh_l"], 2]
        out = []
        for z in np.linspace(low + .05, high - .06, 14):
            for ahead in (-1, 1):
                pair = []
                for sgn in (1, -1):
                    mine = np.flatnonzero((at[:, 0] * sgn > 0) & (np.abs(at[:, 2] - z) < .035) & (way[:, 1] * ahead > .5))
                    if len(mine):
                        pair.append(mine[(at[mine, 1] * ahead).argmax()])
                if len(pair) == 2:
                    out.append(pair)
        return np.array(out)

    @staticmethod
    def _bridged(legs, fronts):
        """The places of the legs and those of a straight way from each leg's front to the other's."""
        at, normal = legs
        if not len(fronts):
            return legs
        a, b = fronts.T
        steps = [.15, .3, .5, .7, .85]
        return (np.concatenate([at] + [at[a] * (1 - t) + at[b] * t for t in steps]),
                np.concatenate([normal] + [lie_body.unit(normal[a] * (1 - t) + normal[b] * t) for t in steps]))

    @staticmethod
    def _round(here):
        """Trunk and neck as one body: without the places of each that are inside the other."""
        parts = [here[g] for g in ("trunk", "neck") if g in here]
        out = []
        for n, (at, normal) in enumerate(parts):
            open_ = np.ones(len(at), dtype=bool)
            for m, (other, way) in enumerate(parts):
                if m != n:
                    away = np.linalg.norm(at[:, None] - other[None], axis=2)
                    j = away.argmin(axis=1)
                    into = ((at - other[j]) * way[j]).sum(axis=1)
                    open_ &= (into > -.004) | (away[np.arange(len(at)), j] > .07)
            out.append((at[open_], normal[open_]))
        return tuple(np.concatenate(part) for part in zip(*out))

    def _layers(self):
        """What lies on what at rest: [(place's corners and shares, those of the layer under it, the way out, how far apart)]: hair on cloth or on the
        body, a cape on a gown, and the two walls of each."""
        rest, body = self.rest, self.body
        self.ties = []
        first = ~self.isfree & (body.mesh == 0) & body.of("spine", "clavicle", "neck", "pelvis")
        bodyfaces = body.faces[first[body.faces].all(axis=1)]
        at = rest
        label = np.zeros(len(rest), dtype=int)
        for n, piece in enumerate(lie_body.pieces(rest, self.faces)):
            label[np.unique(piece)] = n
        cc, cp = _places(rest, self.faces, .02)
        cat = np.einsum(PLACE, cp, rest[cc])
        bc, bp = _places(body.upright, bodyfaces, .02)
        bat = np.einsum(PLACE, bp, body.upright[bc])
        head = body.heads[body.number["Head"], 2]
        for i, p in enumerate(at):
            if self.hair[i] and p[2] > head + .02:
                continue
            away = np.linalg.norm(cat - p, axis=1)
            away[(label[cc[:, 0]] == label[i]) & (np.abs((cat - p) @ self.out[i]) < .004)] = 9.0
            away[(cc == i).any(axis=1)] = 9.0
            j = int(away.argmin())
            if away[j] < UPPER:
                self.ties.append((i, cc[j], cp[j], None, None))
            if self.hair[i] or self.behind[i]:
                away = np.linalg.norm(bat - p, axis=1)
                j = int(away.argmin())
                if away[j] < UPPER:
                    self.ties.append((i, None, None, bc[j], bp[j]))

    # ---------------------------------------------------------------------------------------------------------------- where it is

    def points(self, d=None):
        d = self.d if d is None else d
        return self.base + np.einsum("kvij,kvj->kvi", self.blend, np.tensordot(self.share, d, axes=(1, 0)))

    # ---------------------------------------------------------------------------------------------------------------- what is asked of it

    def capes(self):
        """The faces of a cape, by the body's numbers."""
        return self.free[self.faces[self.cape[self.faces].all(axis=1)]]

    def shown(self, clip, k, pose):
        """Where all points of the body are at any key of a move, with the shapes as fitted."""
        body, posed = self.body, self.body.pose(*pose)
        on = curves(clip, k / FPS)
        lying = posed.lying + posed.drawn
        away = np.zeros_like(body.points) if body.settled is None else lying * body.settled
        away[self.free] += np.tensordot([lying, *(on[name] for name in self.shapes[1:])], self.d, axes=(0, 0))
        return body.skin(lie_body.Posed(posed.turned, posed.heads), away=away)

    def _rows(self, k, corner, part, way, target, weight, out):
        """Ask that places of the cloth be `target` metres along `way` at a key."""
        own = ~self.carried[corner].all(axis=1)
        corner, part, way, target, weight = corner[own], part[own], way[own], target[own], np.broadcast_to(weight, target.shape)[own]
        if len(corner):
            pull = np.einsum("pcij,pi->pcj", self.blend[k][corner], way) * part[..., None]
            start = np.einsum("pc,pcd,pd->p", part, self.base[k][corner], way)
            out.append((k * len(self.free) + corner, pull, target - start, np.broadcast_to(weight, target.shape)))

    def _touch(self, k, at, side, which, group, facing, margin, deep=DEEP, aside=BEHIND):
        """The places `which` that are nearer than margin to the skin of a group that faces along `side` (facing 1), against it (-1) or anywhere (0), or through it:
        (which, the skin's normals, how far along them they have to be)."""
        skin, normal = self.posed[k][group]
        low, high = skin.min(axis=0) - .06, skin.max(axis=0) + .06
        near = which[((at[which] > low) & (at[which] < high)).all(axis=1)]
        if not len(near):
            return near, np.zeros((0, 3)), np.zeros(0), np.zeros(0, dtype=bool)
        p, s = at[near].astype(np.float32), (side[near] * facing).astype(np.float32)
        far = (p ** 2).sum(axis=1)[:, None] + (skin ** 2).sum(axis=1)[None].astype(np.float32) - 2 * p @ skin.T.astype(np.float32)
        if facing:
            far[s @ normal.T.astype(np.float32) < .2] = 9.0
        j = far.argmin(axis=1)
        gap = at[near] - skin[j]
        along = (gap * normal[j]).sum(axis=1)
        beside = np.sqrt(np.maximum((gap ** 2).sum(axis=1) - along ** 2, 0.0))
        hit = (far[np.arange(len(near)), j] < 8) & (along < margin + HELD) & (along > -deep) & (beside < aside)
        return near[hit], normal[j[hit]], (normal[j[hit]] * skin[j[hit]]).sum(axis=1) + np.maximum(margin, along[hit]), along[hit] < margin

    def _asked(self, x):
        out = []
        cloth = np.flatnonzero(~self.is_hair)
        # over the hips cloth lies on a thigh that is drawn up to it with either side
        waist = np.einsum("pc,pc->p", self.part[cloth], self.rest[self.corner[cloth], 2]) > self.body.heads[self.body.number["thigh_l"], 2] + .06
        below, above = cloth[~waist], cloth[waist]
        capes, gowns = np.flatnonzero(self.is_cape), np.flatnonzero(~self.is_hair & ~self.is_cape)
        hair = np.flatnonzero(self.is_hair)
        for k in range(len(self.keys)):
            first = len(out)
            at = np.einsum(PLACE, self.part, x[k][self.corner])
            side = lie_body.unit(np.einsum("pc,pcij,pj->pi", self.part, self.blend[k][self.corner], self.side))

            def touch(which, group, facing, margin, weight, way=side, k=k, at=at, **more):
                if group in self.posed[k] and len(which):
                    mine, normal, target, pushed = self._touch(k, at, way, which, group, facing, margin, **more)
                    self._rows(k, self.corner[mine], self.part[mine], normal, target, np.where(pushed, weight, .3 * weight), out)

            through = 14.0 if self.share[k, -1] > .01 else 8.0          # a leg that is through the coat as it is sat on has to come out
            touch(below, "legs", 1, .003 if self.asleep[k] else .015, through)
            touch(above, "legs", 0, .003 if self.asleep[k] else .010, through, deep=.10)
            touch(cloth, "trunk", 1, .003, 6.0)
            touch(hair, "round", 1, .002, 14.0, deep=.15)
            self._round_arms(k, at, side, gowns, capes, touch, out)
            self._on_bed(k, at, out)
            self._seen_through(k, x[k], out)
            # near a move's ends little of the shapes is on: what is not right there is as Sit has it, and not worth tearing the cloth for
            here = min(1.0, self.share[k, :None if self.ends else -1].sum()) ** 2
            often = 8.0 if self.asleep[k] else 1.0
            out[first:] = [(*row[:3], row[3] * often * np.where(row[2] > 0, here, 1.0)) for row in out[first:]]
            self._kept(k, x[k], out)
        return [np.concatenate(part) for part in zip(*out)]

    def _round_arms(self, k, at, side, gowns, capes, touch, out):
        """Gowns outside the arms, capes on the back's side of them."""
        inward = self._inward(k, at) if len(capes) else side
        for s in "lr":
            if s == "l" or not self.asleep[k]:                        # the right one lies well on the belly
                touch(gowns, f"arm_{s}", -1, .008, 40.0 if self.layered else 14.0, deep=.08)
            if len(capes) and (k, s) in self.sided:                   # it is known which side of this arm it goes by
                by = np.tile(self._ways(k)[self.sided[k, s]], (len(at), 1))
                touch(capes, f"arm_{s}", 1, .016, 16.0, way=by, deep=.30, aside=.05)
            elif len(capes):
                touch(np.setdiff1d(capes, self._under_hand(k, at, capes, s, out)), f"arm_{s}", 1, .016, 16.0, way=inward, deep=.30, aside=.05)
                touch(capes, f"upper_{s}", 1, .003, 5.0, way=inward, deep=.10, aside=.04)
        if self.asleep[k] and len(gowns):
            self._beside_hand(k, at, gowns, out)

    def _beside_hand(self, k, at, gowns, out):
        """A sleeper's left hand lies beside the skirt and not under it."""
        body = self.body
        hand = self.skins[k][body.of("hand_l", *lie_body.digit_bones("l")) & (body.mesh == 0)]
        side = np.sign(hand[:, 1].mean() - self.keys[k][2].heads[body.number["pelvis"]][1])
        inner = (hand[:, 1] * side).min()
        low, high = hand[:, 0].min() - .02, hand[:, 0].max() + .02
        mine = gowns[(at[gowns, 0] > low) & (at[gowns, 0] < high) & (at[gowns, 1] * side > inner - .004)]
        self._rows(k, self.corner[mine], self.part[mine], np.tile((0.0, -side, 0.0), (len(mine), 1)), np.full(len(mine), .004 - inner), 8.0, out)

    def _look(self, x):
        """What is still through the cloth of a fit that has nearly come to rest: a leg's skin past it, an arm's edge across a cape. Each is remembered
        with how far that place of the cloth has to be along which way, and counts for more every time it is found again."""
        cloth, capes = self.faces[~self.hair[self.faces[:, 0]]], self.faces[self.cape[self.faces].all(axis=1)]
        found = [self._legs_seen(k, self.skins[k], x[k], cloth) if len(cloth) and len(self.legs) else [] for k in range(len(self.keys))]
        if len(capes):
            for side in "lr":
                met = {k: here for k in range(len(self.keys)) if (here := self._arm_across(k, self.skins[k], x[k], capes, side)) is not None}
                self._take_sides(side, met)
                for k, (corner, part, at, reach) in met.items():
                    best = self.sided[k, side]
                    way = self._ways(k)[best]
                    found[k] += [((side, tuple(c), tuple((p * 3).round().astype(int))), c, p, way, float(here @ way) + far + .006)
                                 for c, p, here, far in zip(corner, part, at, reach[best])]
        for k, here in enumerate(found):
            self._sunk(k, x[k])
            here += self._hair_in(k, x[k])
            for name, corner, part, way, target in here:
                old = self.held[k].get(name)
                self.held[k][name] = (corner, part, way, target, min(MOST_ASKED, old[4] * 1.8) if old else ASKED[self.layered])

    def _hair_in(self, k, x):
        """Places of the hair behind, but for what goes with the cloth, that are in the body: out of it the nearest way."""
        behind = np.flatnonzero(self.is_hair & self.behind[self.corner].all(axis=1) & ~self.carried[self.corner].all(axis=1))
        if not len(behind) or self.asleep[k]:
            return []
        at = np.einsum(PLACE, self.part[behind], x[self.corner[behind]])
        inside, _back, _met = crossings(at, self.skins[k][self.whole], self._ahead(k, 1))
        behind, at = behind[inside > .0005], at[inside > .0005]
        real = around(at, self.skins[k][self.whole]) > .5                 # a way that goes in by an open elbow comes out of the body too
        behind, at = behind[real], at[real]
        skin, normal = (np.concatenate(both) for both in zip(*(self.posed[k][group] for group in ("round", "upper_l", "upper_r"))))
        out = []
        for n, p in zip(behind, at):
            j = int(np.linalg.norm(skin - p, axis=1).argmin())
            here, edge = float(p @ normal[j]), float(skin[j] @ normal[j])
            if here > edge - .001:                          # past the plane of the nearest place of the skin and in the body all the same
                deep, _back, _met = crossings(p[None], self.skins[k][self.whole], normal[j])
                edge = here + deep[0] if deep[0] < IN_HAIR else edge
            out.append((("in", int(n)), self.corner[n], self.part[n], normal[j], edge + .002))
        return out

    def _ways(self, k):
        """The six ways cloth may go round an arm at a key: to the wearer's left, back, up and the other three."""
        frame = self.keys[k][2].turned[self.body.number["spine_03"]]
        return [*frame.T, *-frame.T]

    def _take_sides(self, side, met):
        """One side of an arm for as long as it is at the cape, the one that is nearest over all those keys; another only where that is much nearer."""
        run = []
        for k in [*sorted(met), None]:
            if run and (k is None or k - run[-1] > 6 or self.keys[k][0] != self.keys[run[-1]][0]):
                self._take_side(side, met, run)
                run = []
            run.append(k)

    def _take_side(self, side, met, run):
        """The side of an arm for a run of keys."""
        far = np.max([met[j][3].max(axis=1) for j in run], axis=0)
        had = [self.sided[j, side] for j in run if (j, side) in self.sided]
        best = max(set(had), key=had.count) if had else int(far.argmin())
        if far.min() < .5 * far[best]:
            best = int(far.argmin())
        for j in range(max(run[0] - 2, 0), min(run[-1] + 3, len(self.keys))):
            if self.keys[j][0] == self.keys[run[0]][0] and self.sided.get((j, side)) != best:
                self.sided[j, side] = best
                self.held[j] = {name: ask for name, ask in self.held[j].items() if name[0] != side}

    def _legs_seen(self, k, skin, x, cloth):
        """Places halfway along the edges of a leg with cloth between them and the bone and none beyond."""
        heads, number, out = self.keys[k][2].heads, self.body.number, []
        for side, edges in self.legs.items():
            place = skin[edges].mean(axis=1)
            axis, best = np.zeros_like(place), np.full(len(place), np.inf)
            joints = [heads[number[f"{name}_{side}"]] for name in ("thigh", "calf", "foot", "ball")]
            for start, end in zip(joints, joints[1:]):
                way = end - start
                on = start + np.clip((place - start) @ way / (way @ way), 0, 1)[:, None] * way
                away = np.linalg.norm(place - on, axis=1)
                axis[away < best], best = on[away < best], np.minimum(best, away)
            i, f, t, part = across(axis, place, x[cloth])
            i, f, part = (v[t > .02] for v in (i, f, part))
            if not len(i):
                continue
            seen = np.unique(i)
            beyond = np.unique(across(place[seen], axis[seen] + 12 * (place[seen] - axis[seen]), x[cloth])[0])
            hidden = np.isin(i, seen[beyond])
            for n in np.flatnonzero(~hidden):
                way = (place[i[n]] - axis[i[n]]) / best[i[n]]
                out.append((("leg", side, int(edges[i[n], 0]), int(edges[i[n], 1]), int(f[n])), cloth[f[n]], part[n], way, float(place[i[n]] @ way) + .012))
        return out

    def _arm_across(self, k, skin, x, capes, side):
        """Where the edges of a forearm or a hand go through a cape: (corners and shares of those places, where they are, how far each has to go each way
        to be clear of the arm), or None."""
        edges = self.arms[side]
        i, f, _far, part = across(skin[edges[:, 0]], skin[edges[:, 1]], x[capes])
        if not len(i):
            return None
        at = np.einsum(PLACE, part, x[capes[f]])
        points = skin[np.unique(edges)]
        points = points[((points > at.min(axis=0) - .1) & (points < at.max(axis=0) + .1)).all(axis=1)]
        reach = []
        for way in self._ways(k):
            gap = points[None] - at[:, None]
            along = gap @ way
            along[np.linalg.norm(gap - along[..., None] * way, axis=2) > .025] = 0.0
            reach.append(along.max(axis=1))
        return capes[f], part, at, np.array(reach)

    def _seen_through(self, k, x, out):
        """Ask for what _look found."""
        if self.held[k]:
            corner, part, way, target, weight = (np.array(v) for v in zip(*self.held[k].values()))
            now = (np.einsum(PLACE, part, x[corner]) * way).sum(axis=1)
            near = now < target + .008
            self._rows(k, corner[near], part[near], way[near], np.maximum(target, now)[near], np.where(now < target, weight, .3 * weight)[near], out)

    def _under_hand(self, k, at, capes, side, out):
        """A cape on the bed where a hand is between it and the back: flat under the hand. Returns the places that is asked of."""
        skin, trunk = self.posed[k][f"arm_{side}"][0], self.posed[k]["trunk"][0]
        surface, edge = self.bed[0], self.bed[2]
        skin = skin[(skin[:, 2] < surface + .05) & (skin[:, 1] > edge)]
        mine = capes[(at[capes, 2] < surface + .05) & (at[capes, 1] > edge)]
        if not len(skin) or not len(mine):
            return mine[:0]
        level = lambda points: np.linalg.norm(at[mine][:, None, :2] - points[None, :, :2], axis=2)
        roof = ((level(trunk) < .025) & (trunk[None, :, 2] > at[mine][:, None, 2])).any(axis=1)
        low = np.where(level(skin) < .03, skin[None, :, 2], np.inf).min(axis=1) - .008
        on = roof & np.isfinite(low)
        mine, low = mine[on], low[on]
        self._rows(k, self.corner[mine], self.part[mine], np.tile((0.0, 0.0, -1.0), (len(mine), 1)), np.maximum(-low, -at[mine, 2]), np.where(at[mine, 2] > low, 16.0, 5.0), out)
        return mine

    def _inward(self, k, at):
        """The way from each place to the line of the back: a cape goes round an arm on that side of it."""
        heads, number = self.keys[k][2].heads, self.body.number
        low, high = heads[number["pelvis"]], heads[number["neck_01"]]
        line = lie_body.unit(high - low)
        way = low - at
        return lie_body.unit(way - (way @ line)[:, None] * line)

    def _on_bed(self, k, at, out):
        surface, pillow, edge, (px, _py) = self.bed
        may = np.where(self.behind_place, .017 if self.asleep[k] else np.where(self.is_cape, UNDER, .050), .009)
        top = np.full(len(at), surface)
        on = self.head_place & (np.abs(at[:, 0] - px) < .28)
        top[on] += pillow
        may = np.where(self.head_place, .022, may)
        into = (at[:, 1] > edge - .004) & (at[:, 2] < top - may)
        side = into & (top - may - at[:, 2] > at[:, 1] - edge + .02)               # in its side, not its top
        flat = np.flatnonzero(side)
        self._rows(k, self.corner[flat], self.part[flat], np.tile((0.0, -1.0, 0.0), (len(flat), 1)), np.full(len(flat), .008 - edge), 40.0, out)
        low = np.flatnonzero((at[:, 1] > edge - .004) & (at[:, 2] < top - may + HELD) & ~side)
        pushed = at[low, 2] < (top - may)[low]
        self._rows(k, self.corner[low], self.part[low], np.tile((0.0, 0.0, 1.0), (len(low), 1)), np.maximum(top - may, at[:, 2])[low], np.where(pushed, 14.0, 3.0), out)
        # what lies on the bed by itself stays down on it
        was = np.einsum(PLACE, self.part, self.base[k][self.corner])
        up = np.flatnonzero(self.behind_place & ~self.is_hair & (was[:, 1] > edge + .02) & (was[:, 2] < surface + .009) & (at[:, 2] > surface + .004))
        self._rows(k, self.corner[up], self.part[up], np.tile((0.0, 0.0, 1.0), (len(up), 1)), np.full(len(up), surface + .002), 15.0, out)

        self._shown_on_bed(k, out)

    def _lowest(self):
        """How high each point of the cloth is to be over the bed where nothing hides it: a cape on it, a gown a little in it as the body is."""
        return self.bed[0] + np.where(self.cape, ON_BED, -IN_BED)

    def _sunk(self, k, x):
        """Which points of the cloth behind are in the bed with nothing of the body over them: they count for more every time they are found again."""
        low = self.behind & ~self.hair & (x[:, 1] > self.bed[2] - .004) & (x[:, 2] < self._lowest() - .001)
        if not low.any():
            return
        near = low.copy()                                             # and the points next to those: what goes down under the body does so where that hides it
        for n in (0, 1):
            near[self.edges[low[self.edges[:, n]], 1 - n]] = True
        near = np.flatnonzero(near)
        bare = np.zeros(len(x), dtype=bool)
        bare[near[~hidden(x[near], self.skins[k][self.whole])]] = True
        shown = bare.copy()
        for n in (0, 1):
            shown[self.edges[bare[self.edges[:, n]], 1 - n]] = True
        mine = np.flatnonzero(low & shown)
        most = np.where(self.cape[mine], MOST_ASKED, GOWN_ASKED)
        self.bare[k, mine] = np.minimum(np.maximum(self.bare[k, mine] * 1.8, ASKED[1]), most)

    def _shown_on_bed(self, k, out):
        """Hold what _sunk found on the bed."""
        mine = np.flatnonzero(self.bare[k])
        z, want = self.x[k][mine, 2], self._lowest()[mine]
        near = z < want + HELD
        mine, z, want = mine[near], z[near], want[near]
        weight = self.bare[k, mine] * np.where(z < want, 1.0, .3)
        self._rows(k, np.repeat(mine[:, None], 3, axis=1), np.tile((1.0, 0.0, 0.0), (len(mine), 1)), np.tile((0.0, 0.0, 1.0), (len(mine), 1)), np.maximum(want, z), weight, out)

    def _ahead(self, k, sign, angle=0.0):
        """Straight back from the trunk at a key (sign 1) or ahead of it (-1), or so many radians aside of that."""
        return self.keys[k][2].turned[self.body.number["spine_03"]] @ np.array((np.sin(angle), sign * np.cos(angle), 0.0))

    def _down_to(self, k, x, mine, sign):
        """How far some points of hair are from what is under them: inf where there is nothing."""
        triangles = np.concatenate((self.skins[k][self.whole], x[self.worn]))
        way = self._ahead(k, sign)
        _inside, far, _met = crossings(x[mine] + SUNK * way, triangles, way, under=self.lain_on)     # it may lie a little in what is worn under it
        far = np.maximum(far - SUNK, 0.0)
        inside, _back, _met = crossings(x[mine], triangles, way)
        far[inside > 0] = 0.0
        return far

    def _lies(self, k, x, out):
        """The under side of long hair comes down onto what is under it: the back, what is worn there, or an arm that is behind it."""
        for sign, mine, most in ((1, self.under_back, .008), (-1, self.under_front, .007)):
            if len(mine):
                far = self._down_to(k, x, mine, sign)
                off = (far > most) & (far < .12)
                way = np.tile(self._ahead(k, sign), (int(off.sum()), 1))
                at = np.repeat(mine[off][:, None], 3, axis=1)
                self._rows(k, at, np.tile((1.0, 0.0, 0.0), (len(at), 1)), way, (x[mine[off]] * way).sum(axis=1) - far[off] + most, np.full(len(at), 12.0), out)

    def _kept(self, k, x, out):
        """The edges as long as they are, the layers as they lie."""
        gap = x[self.edges[:, 1]] - x[self.edges[:, 0]]
        now = np.linalg.norm(gap, axis=1)
        way = gap / np.maximum(now, 1e-6)[:, None]
        two = np.tile((-1.0, 1.0, 0.0), (len(gap), 1))
        corner = np.c_[self.edges, self.edges[:, :1]]
        drawn = now - self.long
        torn = np.where(self.cape[self.edges[:, 0]], 40.0, 0.0) * np.clip((drawn - .044) / .006, 0.0, 1.0)
        if self.layered or not self.asleep[k]:               # a gown over a bent knee is not squeezed together
            torn = torn + np.where(self.hair[self.edges[:, 0]] | self.cape[self.edges[:, 0]], 0.0, 12.0 if self.layered else 1.0) * np.clip((.90 - now / np.maximum(self.long, 1e-6)) / .15, 0.0, 1.0)
        self._rows(k, corner, two, way, self.wanted[k], self.stiff * (1.0 + 6.0 * np.clip((drawn - .025) / .02, 0.0, 1.0) + torn), out)
        turned = np.einsum("vij,vj->vi", self.blend[k], self.out)
        self._lies(k, x, out)
        self._layers_kept(k, x, turned)
        self._slit_kept(k)
        i, corner, part, apart = self.on_body
        if len(i):
            way = turned[i]
            under = (np.einsum(PLACE, part, self.skins[k][corner]) * way).sum(axis=1)
            now = (x[i] * way).sum(axis=1) - under
            most = np.where(self.hair[i], np.minimum(apart, .006) + .002, 9.0)
            want = np.clip(now, np.minimum(apart, .012) - .001, most)
            self._rows(k, np.c_[i, i, i], np.tile((1.0, 0.0, 0.0), (len(i), 1)), way, want + under, np.where(self.hair[i], 5.0, 1.0), out)

    def _layers_kept(self, k, x, turned):
        """What lies on cloth stays as far over it as it is at rest, and the two walls of one cloth stay together."""
        own = ~self.carried[self.on_cloth[0]] if len(self.on_cloth[0]) else slice(0)
        i, corner, part, apart = (v[own] for v in self.on_cloth)
        if not len(i):
            return
        way = turned[i]
        now = ((x[i] - np.einsum(PLACE, part, x[corner])) * way).sum(axis=1)
        front = self.hair[i] & ~self.behind[i]
        hair = self.hair[i]
        walls = ~hair & (self.cape[i] == self.cape[corner[:, 0]]) & (np.abs(apart) < .016) & (not self.layered)       # the two walls of one cloth
        most = np.where(walls, .001, np.where(self.layered & ~hair, .06, np.where(front, .001, .006)))              # a cape may come away from the gown under it for a while
        want = np.clip(now, apart - .002, apart + most)
        four = np.c_[i, corner]
        shares = np.c_[np.ones(len(i)), -part]
        pull = np.einsum("pcij,pi->pcj", self.blend[k][four], way) * shares[..., None]
        start = np.einsum("pc,pcd,pd->p", shares, self.base[k][four], way)
        laid = not self.layered and not len(self.under_back) and LAID[self.keys[k][0]](self.keys[k][1])
        if self.layered or laid:                                           # the two walls of a cape or of hair go together, or it turns inside out
            on = (hair == self.hair[corner[:, 0]]) & (self.cape[i] == self.cape[corner[:, 0]]) & (np.abs(apart) < .03) & (hair | self.cape[i] | self.ends | laid)
            for axis in np.eye(3):
                self.fours.append((k * len(self.free) + four[on], shares[on][..., None] * axis, np.zeros(on.sum()), np.where((hair | self.cape[i])[on], 10.0, 8.0 if laid else 1.0)))
        self.fours.append((k * len(self.free) + four, pull, want - start, np.where(walls, 6.0, np.where(front, 4.0, 2.0))))

    def _slit_kept(self, k):
        """A slit stays as wide as the bones have it."""
        if not len(self.slit):
            return
        shares = np.tile((-1.0, 1.0), (len(self.slit), 1))
        for axis in np.eye(3):
            pull = np.einsum("pcij,i->pcj", self.blend[k][self.slit], axis) * shares[..., None]
            self.fours.append((k * len(self.free) + np.c_[self.slit, self.slit], np.concatenate((pull, np.zeros_like(pull)), axis=1),
                               np.zeros(len(shares)), np.full(len(shares), 10.0)))

    # ---------------------------------------------------------------------------------------------------------------- the fitting

    def ready(self):
        self.held, self.sided, self.bare = [{} for _ in self.keys], {}, np.zeros((len(self.keys), len(self.free)))
        edges_of = lambda *bones: _edges(self.body.faces[(~self.isfree & (self.body.mesh == 0) & self.body.of(*bones))[self.body.faces].all(axis=1)])
        self.legs = {side: edges_of(*(f"{bone}_{side}" for bone in ("thigh", "calf", "foot", "ball"))) for side in "lr"}
        self.arms = {side: edges_of(f"lowerarm_{side}", f"hand_{side}", *lie_body.digit_bones(side)) for side in "lr"}
        solid = ~self.isfree & (self.body.mesh == 0)
        self.whole = self.body.faces[solid[self.body.faces].all(axis=1)]        # all of the body: a part of it is open where the next begins
        cloth = ~self.hair & self.body.of("spine", "clavicle", "pelvis")[self.free]
        self.worn = self.faces[cloth[self.faces].all(axis=1)]
        self.lain_on = np.r_[self.body.of("spine", "clavicle", "neck", "pelvis", "upperarm")[self.whole].all(axis=1), np.ones(len(self.worn), dtype=bool)]
        faces, neck = self.faces[self.hair[self.faces].all(axis=1)], self.body.heads[self.body.number["neck_01"], 2]
        a, b, c = (self.rest[faces[:, n]] for n in range(3))
        facing, middle, top = lie_body.unit(np.cross(b - a, c - a)), (a + b + c) / 3, np.maximum(np.maximum(a, b), c)[:, 2]
        self.under_back = np.unique(faces[(top < neck - .07) & (middle[:, 1] > .03) & (facing[:, 1] < -.5)])
        self.under_front = np.unique(faces[(middle[:, 2] < neck - .02) & (middle[:, 1] < -.05) & (facing[:, 1] - facing[:, 2] > .7)])
        self.behind_place = self.behind[self.corner[:, 0]] & (np.einsum("pc,pc->p", self.part, self.behind[self.corner].astype(float)) > .99)
        head = self.body.of("Head", "neck")[self.free]
        self.head_place = head[self.corner].any(axis=1)
        self.skins = [self.body.skin(key[2]) for key in self.keys]
        base = np.linalg.norm(self.base[:, self.edges[:, 1]] - self.base[:, self.edges[:, 0]], axis=2)
        hair = self.hair[self.edges[:, 0]]
        self.wanted = np.clip(base, np.where(hair, .7, .85) * self.long, np.where(hair, 1.05, 1.12) * self.long)
        self.stiff = np.where(hair, 3.0, .8)
        cloth = [t for t in self.ties if t[1] is not None]
        body = [t for t in self.ties if t[1] is None and (self.hair[t[0]] or self.cape[t[0]])]
        self.on_cloth = self._tied(cloth, 1, self.rest)
        self._carried()
        self.on_body = self._tied(body, 3, self.body.upright)
        self.slit = self._slit()
        head = self.body.heads[self.body.number["Head"], 2]
        pin = np.full(len(self.free), .03)
        for piece in lie_body.pieces(self.rest, self.faces):
            mine = np.unique(piece)
            z = self.rest[mine, 2]
            if self.hair[mine].any():
                pin[mine] += .3                                     # it is carried well, but for where something is in its way
                pin[mine[~self.behind[mine]]] += .3                 # a braid or a strand on the chest lies there well
                pin[mine] += 3.0 * np.clip((z - head - .04) / .06, 0, 1)
            elif self.cape[mine].all():
                pin[mine] += np.where(z > z.max() - TOP / 2, 400.0, np.where(z > z.max() - TOP, 30.0, 0.0))
            else:
                pin[mine] += 1.5 * np.clip((z - z.max() + .07) / .05, 0, 1)
        self.pin = np.tile(pin, (len(self.shapes), 1))
        self.pin[0] += np.where(self.hair, 30.0 if self.layered else 100.0, 600.0)          # asleep it lies well as it is; long hair on a cape nearly so
        self.pin[0, ~self.hair & self._legged(int(np.flatnonzero(self.asleep)[0]))] = 8.0               # but where a leg is through
        cloth = np.flatnonzero(~self.hair)
        if len(cloth):
            hem = cloth[self.rest[cloth, 2] < self.rest[cloth, 2].min() + .03]
            self.pin[0, hem] = np.maximum(self.pin[0, hem], 60.0)       # and the hem, that lies on the legs or the bed all the way round
        sat = self._legged(0, .004) & ~self.hair
        self.ends = len(self.rest) > 0 and any(self._legs_seen(k, self.skins[k], self.base[k], self.faces[~self.hair[self.faces[:, 0]]]) for k in (0, len(self.keys) - 1))
        if not self.ends:
            self.share[:, -1] = 0.0                                   # nothing for it to do
        self.pin[0, np.unique(self.slit)] = 8.0
        self.pin[-1] = np.where(sat, .5, 600.0)

    def _slit(self):
        """Pairs of the points of a cape's two halves that are side by side at rest."""
        capes = [np.unique(piece) for piece in lie_body.pieces(self.rest, self.faces) if self.cape[piece].all()]
        pairs = []
        for one, other in ((a, b) for n, a in enumerate(capes) for b in capes[n + 1:]):
            away = np.linalg.norm(self.rest[one][:, None] - self.rest[other][None], axis=2)
            pairs += [(one[i], other[away[i].argmin()]) for i in np.flatnonzero(away.min(axis=1) < SLIT)]
        return np.array(pairs, dtype=int).reshape(-1, 2)

    def _legged(self, k, least=.001):
        """Which points of the cloth are near a place that has a leg through it at a key, by so much."""
        at = np.einsum(PLACE, self.part, self.base[k][self.corner])
        side = lie_body.unit(np.einsum("pc,pcij,pj->pi", self.part, self.blend[k][self.corner], self.side))
        out = np.zeros(len(self.free), dtype=bool)
        if "legs" in self.posed[k]:
            mine, *_, pushed = self._touch(k, at, side, np.flatnonzero(~self.is_hair), "bare", 1, -least)
            out[self.corner[mine[pushed]]] = True
        hand = self.posed[k]["arm_r"][0]                             # nor where the right hand lies on it
        near = np.linalg.norm(at[:, None] - hand[None], axis=2).min(axis=1) < .06
        out[self.corner[near]] = False
        return out

    def _tied(self, ties, n, under):
        if not ties:
            return (np.zeros(0, int),) * 4
        i = np.array([t[0] for t in ties])
        corner, part = np.array([t[n] for t in ties]), np.array([t[n + 1] for t in ties])
        apart = ((self.rest[i] - np.einsum(PLACE, part, under[corner])) * self.out[i]).sum(axis=1)
        return i, corner, part, apart

    def solve(self, rounds=None):
        self.ready()
        holds = LATER if self.layered else HOLDS
        for turn in range(rounds or (MORE if self.layered else ROUNDS)):
            x = self.x = self.points()
            if turn >= LOOKED and (turn - LOOKED) % 2 == 0:
                self._look(x)
            self.fours = []
            sets = [self._asked(x)]
            if self.fours:
                sets.append([np.concatenate(part) for part in zip(*self.fours)])
            before = self.d
            self.d = before + .7 * (self._least(sets, CALM * turn * max(1.0, 1.35 ** (turn - holds))) - before)
            self.d[-1] *= np.minimum(1.0, HOP / np.maximum(np.linalg.norm(self.d[-1], axis=1), 1e-9))[:, None]
            self.carry()
            if np.linalg.norm(self.d - before, axis=2).max() < .0008:
                break
        if not self.ends:
            self.d[-1] = 0.0
        return self.d

    def carry(self):
        """The long hair behind goes exactly as the cloth it lies on: the shapes of the cloth under it are its shapes, a little evened out."""
        known = self.carried
        if not known.any():
            return
        i, corner, part, _apart = self.on_cloth
        moves = self.d[1:]
        for n in self.lies_so:
            moves[:, i[n]] = np.einsum("c,jcd->jd", part[n], moves[:, corner[n]])
        both = np.r_[self.edges, self.edges[:, ::-1]]
        both = both[known[both].all(axis=1)]
        count = np.maximum(np.bincount(both[:, 0], minlength=len(known)), 1)
        total = np.zeros_like(moves)
        np.add.at(total, (slice(None), both[:, 0]), moves[:, both[:, 1]])
        self.d[1:] = np.where(known[None, :, None], .75 * moves + .25 * total / count[None, :, None], moves)       # a cape is drawn out over an arm: the hair less so

    def _carried(self):
        """Which hair goes as the cloth it lies on (`carried`), and by which ties, first what lies on cloth, then what lies on that."""
        i, corner, *_ = self.on_cloth
        self.carried, self.lies_so = np.zeros(len(self.free), dtype=bool), []
        for on_hair in (False, True):
            for n in np.flatnonzero(self.hair[i] & self.behind[i] & (self.rest[i, 2] < self.body.heads[self.body.number["neck_01"], 2] - BELOW)) if len(i) else ():
                if not self.carried[i[n]] and self.hair[corner[n, 0]] == on_hair and (not on_hair or self.carried[corner[n]].all()):
                    self.carried[i[n]] = True
                    self.lies_so.append(n)

    LIKE, TIME = .15, .01

    @staticmethod
    def _squares(sets, size):
        """How much each place at each key is asked in all, per axis."""
        total = np.zeros((size, 3))
        for at, pull, _r, w in sets:
            push = (pull ** 2 * w[:, None, None]).reshape(-1, 3)
            for axis in range(3):
                total[:, axis] += np.bincount(at.ravel(), push[:, axis], size)
        return total

    def _least(self, sets, calm=0.0):
        """The unknowns that come nearest to all that is asked (conjugate gradients)."""
        n, v = len(self.shapes), len(self.free)
        shape = (len(self.keys), v, 3)
        size = shape[0] * v
        a, b = self.edges[:, 0], self.edges[:, 1]
        inline = self.step / STEP

        def smooth(d):
            gap = (d[:, b] - d[:, a]) * self.LIKE * len(self.keys) / n
            out = np.zeros_like(d)
            for axis in range(3):
                for j in range(n):
                    out[j, :, axis] = np.bincount(b, gap[j, :, axis], v) - np.bincount(a, gap[j, :, axis], v)
            out += d * (self.pin[:, :, None] * len(self.keys) / n * .3 + calm)
            step = (d[2:-1] - d[1:-2]) * self.TIME * len(self.keys) / n
            out[2:-1] += step
            out[1:-2] -= step
            return out

        def back(values):
            total = np.zeros((size, 3))
            for (at, pull, _r, _w), value in zip(sets, values):
                push = (pull * value[:, None, None]).reshape(-1, 3)
                flat = at.ravel()
                for axis in range(3):
                    total[:, axis] += np.bincount(flat, push[:, axis], size)
            return np.tensordot(self.share, total.reshape(shape), axes=(0, 0)) * inline

        def forward(d):
            x = np.tensordot(self.share, d, axes=(1, 0)).reshape(-1, 3)
            return [(pull * x[at]).sum(axis=(1, 2)) for at, pull, _r, _w in sets]

        def times(d):
            return back([w * r for (_a, _p, _r, w), r in zip(sets, forward(d))]) + smooth(d)

        diagonal = self._squares(sets, size)
        diagonal = np.tensordot(self.share ** 2, diagonal.reshape(shape), axes=(0, 0)) + (self.LIKE * 6 + self.pin[:, :, None] * .3) * len(self.keys) / n + calm
        d = self.d.copy()
        r = back([w * t for _a, _p, t, w in sets]) + calm * d - times(d)
        z = r / diagonal
        p, rz = z.copy(), (r * z).sum()
        first = rz
        for _ in range(150):
            q = times(p)
            step = rz / (p * q).sum()
            d += step * p
            r -= step * q
            z = r / diagonal
            new = (r * z).sum()
            if new < 1e-7 * first or new < 1e-16:
                break
            p = z + new / rz * p
            rz = new
        return d


def needed(body):
    """Whether a person wears what a lying shape alone does not do for: hanging cloth, or hair that comes down past the neck."""
    hair = body.hair & (body.upright[:, 2] < body.heads[body.number["neck_01"], 2])
    return bool((body.cloth & ~body.hair).any() or hair.any())
