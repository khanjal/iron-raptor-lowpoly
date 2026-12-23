"""A hand (with its forearm, for close view) drawn as a cage of few hand-placed quads, for the first-person pair and for the bodies.

Parts (left hand; mirrored() gives the right), all one skin:
  arm       closed end behind the elbow -> wrist, only with look["arm"]; without it the skin is open in a ring at the wrist
  palm      wrist -> knuckles; its thumb-side quad between two rings is left open for the thumb
  fingers   four-sided, from the knuckle ring; two neighbours share the edge that becomes the web between them
  thumb     four-sided, from the open quad: the ball of the thumb is its first stretch, and the web to the index finger its near side
"full" is the cage with one level of Catmull-Clark subdivision; "light" is the cage itself, its points drawn in until it holds the same
volume (a cage shrinks when smoothed, so its silhouette matches the smoothed one). Both come out as triangles. No Blender here.

hand(joints, look, detail): joints are the left side's joint places by the bodies' names (lowerarm_l, hand_l, <digit>_01_l .. _04_leaf_l),
x out along the arm, -y the thumb's side, z up, in metres. look: "shape" (the sizes, as fp_hands_looks.py has them), "fingers" (the digits
with skin, thumb side first; the thumb comes besides), and optionally "size" (scales the sizes), "length" (of the last bone's skin),
"thickness" (of the digits), "arm" (with the closed forearm) and "wrist" (half width, half depth of the open ring, mm). A light open hand
given "wrist" (the half size of the arm or sleeve end at the joint) flares out of that end and reaches back inside it by the "lead" ring.
"""

import math

LEFT, RIGHT = "_l", "_r"


# ------------------------------------------------------------------------------------------------ points
def add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def times(a, s):
    return (a[0] * s, a[1] * s, a[2] * s)


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def unit(a):
    length = math.sqrt(dot(a, a))
    return times(a, 1 / length) if length else a


def lerp(a, b, t):
    return add(a, times(sub(b, a), t))


def across(v, along):
    """The unit part of v square to the unit vector along."""
    return unit(sub(v, times(along, dot(v, along))))


def total(pairs):
    """The sum of (point, share) pairs."""
    out = (0.0, 0.0, 0.0)
    for point, share in pairs:
        out = add(out, times(point, share))
    return out


# ------------------------------------------------------------------------------------------------ the skin
class Skin:
    """Points with their joint weights, faces with a part name and a color role."""

    def __init__(self):
        self.verts, self.weights, self.faces = [], [], []
        self.flat = {}                          # the display areas: {name: point numbers}
        self.wrist = []                         # the open ring at the wrist, in order
        self.rings = []                         # the cage's first three rings of the palm

    def vert(self, point, weight):
        self.verts.append(tuple(point))
        self.weights.append({k: v for k, v in weight.items() if v > 1e-4})
        return len(self.verts) - 1

    def face(self, ids, part, role="skin"):
        self.faces.append((list(ids), part, role))

    def band(self, low, high, part):
        """Quads between two rings of the same count."""
        n = len(low)
        for k in range(n):
            self.face((low[k], low[(k + 1) % n], high[(k + 1) % n], high[k]), part)


def mix(a, b, t):
    return {a: 1.0 - t, b: t}


def blend(parts):
    """The weights of a point mixed from [(weights, share)]: the three strongest joints, summing to one."""
    out = {}
    for weights, share in parts:
        for bone, value in weights.items():
            out[bone] = out.get(bone, 0) + value * share
    kept = sorted(out.items(), key=lambda item: -item[1])[:3]
    whole = sum(value for _bone, value in kept)
    return {bone: value / whole for bone, value in kept}


def edges_of(skin):
    """{edge: the numbers of the faces that have it}."""
    edges = {}
    for f, (ids, _part, _role) in enumerate(skin.faces):
        for a, b in zip(ids, ids[1:] + ids[:1]):
            edges.setdefault(frozenset((a, b)), []).append(f)
    return edges


def open_edges(skin):
    """The edges that one face alone has: none on a closed skin, the wrist ring on an open one."""
    return [edge for edge, faces in edges_of(skin).items() if len(faces) != 2]


# ------------------------------------------------------------------------------------------------ the cage
def resample(points, count):
    """count points spread evenly along the line through points (the tables are drawn for four: three fingers)."""
    out = []
    for k in range(count):
        at = k * (len(points) - 1) / (count - 1)
        low = min(int(at), len(points) - 2)
        out.append(tuple(a + (b - a) * (at - low) for a, b in zip(points[low], points[low + 1])))
    return out


def fitted(points, half, onto=None):
    """The (across, up) points of a ring scaled about their middle to the half width and half depth, the middle moved `onto` if given."""
    lows = [min(p[k] for p in points) for k in range(2)]
    highs = [max(p[k] for p in points) for k in range(2)]
    middle = [(a + b) / 2 for a, b in zip(lows, highs)]
    scale = [want / ((b - a) / 2) for want, a, b in zip(half, lows, highs)]
    return [tuple(to + (v - m) * s for v, m, s, to in zip(p, middle, scale, onto or middle)) for p in points]


class Cage:
    """The left side's cage: points in the hand's millimetres (along the arm, toward the thumb, up), placed as they are added."""

    def __init__(self, joints, look):
        self.data, self.skin = look["shape"], Skin()
        self.fingers = tuple(look["fingers"])
        self.size, self.thick = look.get("size", 1.0), look.get("thickness", 1.0)
        self.arm, self.cuff = look.get("arm", False), look.get("wrist")
        self.narrow = min(1.0, 3 / len(self.fingers))
        self.wrist = joints["hand_l"]
        self.lines = {}
        for digit in (*self.fingers, "thumb"):
            line = [self.local(joints[f"{digit}_{n}_l"]) for n in ("01", "02", "03", "04_leaf")]
            line[3] = lerp(line[2], line[3], look.get("length", 1.0))
            self.lines[digit] = line
        self.elbow = self.local(joints["lowerarm_l"])

    def local(self, point):
        x, y, z = times(sub(point, self.wrist), 1000 / self.size)
        return (x, -y, z)

    def add(self, point, weight):
        x, t, u = point
        return self.skin.vert(add(self.wrist, times((x, -t, u), self.size / 1000)), weight)

    def columns(self, points):
        return resample(points, len(self.fingers) + 1)

    def arm_rings(self):
        square, over, below = self.data["arm_square"]
        count = len(self.fingers) + 1
        rings = []
        for x, half, top, under, share in self.data["arm"]:
            sag = self.elbow[2] * min(1.2, x / self.elbow[0])
            spread = self.columns([(half,), (half * square,), (-half * square,), (-half,)])
            points = [(x, t, sag + top * (over if k in (0, count - 1) else 1)) for k, (t,) in enumerate(spread)]
            points += [(x, t, sag - under * (below if k in (0, count - 1) else 1)) for k, (t,) in enumerate(spread[::-1])]
            rings.append([self.add(p, mix("lowerarm_l", "hand_l", share)) for p in points])
        return rings

    def palm_rings(self):
        near, far, _ball = self.data["thumb_hold"]
        start, last = self.data["thumb_from"], 2 * len(self.fingers) + 1
        rings = []
        for n, (x, top, under, share) in enumerate(self.data["palm"]):
            points = [*self.columns(top), *self.columns(under)[::-1]]
            if n == 0 and self.cuff:
                points = fitted(points, self.cuff)
            ring = []
            for k, (t, u) in enumerate(points):
                weight = mix("lowerarm_l", "hand_l", share)
                held = {start: near, start + 1: far}.get(n, 0) if k in (0, last) else 0
                weight = {bone: w * (1 - held) for bone, w in weight.items()} | {"thumb_01_l": held}
                ring.append(self.add((x, t, u), weight))
            rings.append(ring)
        return rings

    def knuckles(self, last):
        """The faces from the last palm ring to the finger roots, neighbours sharing the web's edge; returns each finger's root ring."""
        digits, (before, after) = self.fingers, self.data["bend"]
        led = [{digits[0]: 1}, *({a: .5, b: .5} for a, b in zip(digits, digits[1:])), {digits[-1]: 1}]

        def row(points, share):
            return [self.add(p, {"hand_l": share} | {f"{digit}_01_l": w * (1 - share) for digit, w in lead.items()}) for p, lead in zip(points, led)]

        x, top, under = self.data["knuckle"]
        knuckle = row([(x, *p) for p in self.columns(top)], before) + row([(x, *p) for p in self.columns(under)], before)[::-1]
        rows = [row(self.columns(points), after) for points in self.data["roots"]]
        ring = rows[0] + rows[1][::-1]
        self.skin.band(last, knuckle, "palm")
        self.skin.band(knuckle, ring, "palm")
        return {digit: [rows[0][k], rows[0][k + 1], rows[1][k + 1], rows[1][k]] for k, digit in enumerate(digits)}

    def spot(self, digit, joint, share):
        """(point, direction, weights) on a digit's line; a point on a joint follows both sides of it, and a finger's last ring before a
        joint starts to follow the bone past it, so that the crease folds over three rings."""
        a, b = self.lines[digit][joint - 1], self.lines[digit][joint]
        name = f"{digit}_0{joint}_l"
        at_joint, ahead = self.data["crease"] if digit != "thumb" else (.5, 0)
        if share < .1:
            weight = mix(f"{digit}_0{joint - 1}_l", name, at_joint)
        elif joint < 3 and share < .5:
            weight = mix(name, f"{digit}_0{joint + 1}_l", ahead)
        else:
            weight = {name: 1.0}
        return lerp(a, b, share), unit(sub(b, a)), weight

    def finger(self, digit, ring):
        for joint, share, *sizes in self.data["finger"]:
            half, back, pad = (s * self.thick for s in sizes)
            half *= self.narrow
            at, along, weight = self.spot(digit, joint, share)
            side, up = across((0, 1, 0), along), across((0, 0, 1), along)
            corners = [total([(at, 1), (side, s), (up, u)]) for s, u in ((half, back), (-half, back), (-half, -pad), (half, -pad))]
            ring = self.step(ring, corners, weight, f"{digit}{joint}")
        self.skin.face(ring, f"{digit}3")

    def thumb(self, ring):
        ball = [self.add(p, mix("hand_l", "thumb_01_l", share)) for p, share in zip(self.data["ball"], self.data["thumb_hold"][2])]
        self.skin.band(ring, ball, "palm")
        ring = ball
        for joint, share, *sizes in self.data["thumb"]:
            near, away, nail, pad = (s * self.thick for s in sizes)
            at, along, weight = self.spot("thumb", joint, share)
            down = across(self.data["thumb_pad"], along)
            side = cross(along, down)
            side = side if side[0] > 0 else times(side, -1)
            corners = [total([(at, 1), (side, s), (down, d)]) for s, d in ((-away, -nail), (near, -nail), (near, pad), (-away, pad))]
            ring = self.step(ring, corners, weight, f"thumb{joint if share > .1 else joint - 1}")
        self.skin.face(ring, "thumb3")

    def step(self, ring, corners, weight, part):
        new = [self.add(p, weight) for p in corners]
        self.skin.band(ring, new, part)
        return new

    def forearm(self, arm, first):
        """The arm's faces from its closed end to the palm's first ring."""
        count = len(self.fingers) + 1
        end = arm[0]
        for k in range(count - 1):
            self.skin.face((end[k], end[k + 1], end[2 * count - 2 - k], end[2 * count - 1 - k]), "arm")
        for low, high in zip(arm, arm[1:] + [first]):
            self.skin.band(low, high, "arm")

    def build(self):
        arm = self.arm_rings() if self.arm else []          # the points go from the elbow to the fingertips
        palm = self.palm_rings()
        self.skin.rings = palm[:3]
        if arm:
            self.forearm(arm, palm[0])
        else:
            self.skin.wrist = palm[0]
        start, size = self.data["thumb_from"], 2 * len(self.fingers) + 2
        for n, (low, high) in enumerate(zip(palm, palm[1:])):
            for k in range(size - 1 if n == start else size):
                self.skin.face((low[k], low[(k + 1) % size], high[(k + 1) % size], high[k]), "palm")
        for digit, ring in self.knuckles(palm[-1]).items():
            self.finger(digit, ring)
        near, far = palm[start], palm[start + 1]
        self.thumb([near[0], far[0], far[-1], near[-1]])
        return self.skin


# ------------------------------------------------------------------------------------------------ subdivision
class Smoothing:
    """One level of Catmull-Clark, the weights following the points; an open ring stays a smooth ring. The first points are the cage's own."""

    def __init__(self, cage):
        self.cage, self.skin = cage, Skin()
        self.edges = edges_of(cage)
        self.around, self.touching = {}, {}
        for f, (ids, _part, _role) in enumerate(cage.faces):
            for i in ids:
                self.around.setdefault(i, []).append(f)
        for edge in self.edges:
            for i in edge:
                self.touching.setdefault(i, []).append(edge)
        self.centers = [[(i, 1 / len(ids)) for i in ids] for ids, _p, _r in cage.faces]

    def add(self, shares):
        point = total((self.cage.verts[i], s) for i, s in shares)
        return self.skin.vert(point, blend([(self.cage.weights[i], s) for i, s in shares]))

    def point_of(self, i):
        rim = [edge for edge in self.touching[i] if len(self.edges[edge]) == 1]
        if rim:
            return [(i, .75)] + [(j, .125) for edge in rim for j in edge if j != i]
        n = len(self.around[i])
        shares = [(i, (n - 3) / n)]
        for f in self.around[i]:
            shares += [(j, s / n ** 2) for j, s in self.centers[f]]
        for edge in self.touching[i]:
            shares += [(j, 1 / n ** 2) for j in edge]
        return shares

    def of_edge(self, edge):
        faces = self.edges[edge]
        if len(faces) == 1:
            return [(i, .5) for i in edge]
        return [(i, .25) for i in edge] + [(i, s * .25) for f in faces for i, s in self.centers[f]]

    def run(self):
        for i in range(len(self.cage.verts)):
            self.add(self.point_of(i))
        halves = {edge: self.add(self.of_edge(edge)) for edge in self.edges}
        for (ids, part, role), center in zip(self.cage.faces, self.centers):
            c = self.add(center)
            for before, i, after in zip(ids[-1:] + ids[:-1], ids, ids[1:] + ids[:1]):
                self.skin.face((i, halves[frozenset((i, after))], c, halves[frozenset((before, i))]), part, role)
        wrist = self.cage.wrist
        for i, after in zip(wrist, wrist[1:] + wrist[:1]):
            self.skin.wrist += [i, halves[frozenset((i, after))]]
        return self.skin


# ------------------------------------------------------------------------------------------------ the finished surface
def volume(skin, points=None):
    """The volume inside an outward skin, an open wrist ring closed flat."""
    points = points or skin.verts
    rim = {frozenset(e) for e in zip(skin.wrist, skin.wrist[1:] + skin.wrist[:1])}
    whole, cap = 0.0, []
    for ids, _p, _r in skin.faces:
        for b, c in zip(ids[1:], ids[2:]):
            whole += dot(points[ids[0]], cross(points[b], points[c]))
        cap += [(b, a) for a, b in zip(ids, ids[1:] + ids[:1]) if frozenset((a, b)) in rim]
    if cap:
        middle = total((points[i], 1 / len(skin.wrist)) for i in skin.wrist)
        whole += sum(dot(middle, cross(points[a], points[b])) for a, b in cap)
    return whole / 6


def outward(skin):
    """Wind all faces alike, their normals out."""
    edges = edges_of(skin)
    done, todo = {0}, [0]
    while todo:
        ids = skin.faces[todo.pop()][0]
        for a, b in zip(ids, ids[1:] + ids[:1]):
            for g in edges[frozenset((a, b))]:
                if g in done:
                    continue
                other, part, role = skin.faces[g]
                if (a, b) in zip(other, other[1:] + other[:1]):
                    skin.faces[g] = (other[::-1], part, role)
                done.add(g)
                todo.append(g)
    if volume(skin) < 0:
        skin.faces = [(ids[::-1], part, role) for ids, part, role in skin.faces]


def drawn_in(cage, smooth):
    """The cage, each point moved toward its smoothed place by the one share that keeps the smoothed volume; the wrist ring stays."""
    fixed = set(cage.wrist)

    def moved(share):
        return [p if i in fixed else lerp(p, smooth.verts[i], share) for i, p in enumerate(cage.verts)]

    want, low, high = volume(smooth), 0.0, 1.0
    for _ in range(30):
        middle = (low + high) / 2
        low, high = (middle, high) if volume(cage, moved(middle)) > want else (low, middle)
    cage.verts = moved(low)


def held_by_hand(weight):
    """A wrist point's weight turned over to the hand joint; what the thumb holds stays."""
    held = weight.get("thumb_01_l", 0)
    return {"hand_l": 1 - held, "thumb_01_l": held} if held else {"hand_l": 1.0}


def extent(points):
    """The half width and half depth of a ring's (across, up) points."""
    return [(max(p[k] for p in points) - min(p[k] for p in points)) / 2 for k in range(2)]


def lead_in(skin, joints, shape, half, size):
    """The open hand flared out of an arm or sleeve end of half size `half` (mm): the wrist takes that size, the palm's next ring the size
    on the straight line to the one after it, and one more ring reaches back inside the arm. A builder may move the wrist's points
    (skin.rings[0]) onto the points of its arm's last ring, so that no step shows. All of it turns with the hand (the hand is
    a shell of its own, turning inside the sleeve), so the wrist does not pinch when it twists."""
    along, inside = shape["lead"]
    wrist, back = joints["hand_l"], sub(joints["lowerarm_l"], joints["hand_l"])
    start, near, far = skin.rings
    asked = [value * size / 1000 for value in half]
    reach = (skin.verts[near[0]][0] - wrist[0]) / (skin.verts[far[0]][0] - wrist[0])
    eased = [a + (b - a) * reach for a, b in zip(asked, extent([skin.verts[i][1:] for i in far]))]
    for ring, want, middle in ((start, asked, wrist[1:]), (near, eased, None)):
        for i, point in zip(ring, fitted([skin.verts[i][1:] for i in ring], want, middle)):
            skin.verts[i] = (skin.verts[i][0], *point)
            skin.weights[i] = held_by_hand(skin.weights[i])
    axis = times(back, along * size / 1000 / back[0])              # the point of the arm's line that far back
    points = fitted([skin.verts[i][1:] for i in start], [v * inside for v in asked], wrist[1:])
    new = [skin.vert((wrist[0] + axis[0], y + axis[1], z + axis[2]), {"hand_l": 1.0}) for y, z in points]
    skin.band(new, start, "wrist")
    skin.wrist = new


class Cuts:
    """Each quad cut along the diagonal that folds the surface least against its neighbors, going round until the cuts settle."""

    def __init__(self, skin):
        self.skin = skin
        self.quads = [ids for ids, _p, _r in skin.faces]
        self.options = [[[(t, self.normal(t)) for t in self.cut(ids, way)] for way in (0, 1)] for ids in self.quads]
        self.chosen = [0 if self.length(q[0], q[2]) <= self.length(q[1], q[3]) else 1 for q in self.quads]
        self.edges = edges_of(skin)

    def length(self, a, b):
        d = sub(self.skin.verts[a], self.skin.verts[b])
        return dot(d, d)

    def normal(self, ids):
        a, b, c = (self.skin.verts[i] for i in ids)
        return unit(cross(sub(b, a), sub(c, a)))

    @staticmethod
    def cut(ids, way):
        a, b, c, d = ids
        return ((a, b, c), (a, c, d)) if way == 0 else ((b, c, d), (b, d, a))

    def facing(self, f, way, edge):
        return next(n for t, n in self.options[f][way] if edge <= set(t))

    def fold(self, f, way):
        ids = self.quads[f]
        out = 1 - dot(self.options[f][way][0][1], self.options[f][way][1][1])
        for a, b in zip(ids, ids[1:] + ids[:1]):
            edge = frozenset((a, b))
            for other in self.edges[edge]:
                if other != f:
                    out += 1 - dot(self.facing(f, way, edge), self.facing(other, self.chosen[other], edge))
        return out

    def run(self, rounds=5):
        for _ in range(rounds):
            for f in range(len(self.quads)):
                self.chosen[f] = min((0, 1), key=lambda way, f=f: self.fold(f, way))
        self.skin.faces = [(list(t), part, role) for f, (_i, part, role) in enumerate(self.skin.faces)
                           for t, _n in self.options[f][self.chosen[f]]]


def display_areas(skin, wrist, areas, size):
    """The points of each flat area on top of the arm and hand: areas = {name: ((from, to), width, middle toward the thumb)} in mm."""
    for name, ((low, high), width, middle) in areas.items():
        skin.flat[name] = [i for i, v in enumerate(skin.verts)
                           if low - 8 <= (v[0] - wrist[0]) * 1000 / size <= high + 8
                           and abs((wrist[1] - v[1]) * 1000 / size - middle) <= width / 2 and v[2] > wrist[2]]


def hand(joints, look, detail="full"):
    """The left hand as a Skin of triangles; see the module's text."""
    led = detail == "light" and not look.get("arm") and look.get("wrist")
    cage = Cage(joints, dict(look, wrist=None) if led else look).build()
    smooth = Smoothing(cage).run()                  # smoothed as built, both turned outward after
    outward(cage)
    outward(smooth)
    if detail == "full":
        cage = smooth
    else:
        drawn_in(cage, smooth)
        if led:
            lead_in(cage, joints, look["shape"], look["wrist"], look.get("size", 1.0))
            outward(cage)
    Cuts(cage).run()
    if look.get("arm"):
        display_areas(cage, joints["hand_l"], look["shape"]["display"], look.get("size", 1.0))
    return cage


def other_side(name):
    return name[:-2] + RIGHT if name.endswith(LEFT) else name


def mirrored(left):
    """The right hand: an exact mirror of the left."""
    right = Skin()
    right.verts = [(-x, y, z) for x, y, z in left.verts]
    right.weights = [{other_side(k): w for k, w in weight.items()} for weight in left.weights]
    right.faces = [(ids[::-1], part, role) for ids, part, role in left.faces]
    right.flat = {name: list(ids) for name, ids in left.flat.items()}
    right.wrist = left.wrist[::-1]
    right.rings = [list(ring) for ring in left.rings]
    return right
