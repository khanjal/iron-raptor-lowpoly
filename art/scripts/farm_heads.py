"""The heads of the cow, the horse, the pig and the goat, drawn on feature lines; species.py and species_farm.py put them on their animals.

The other heads are rings swept from the nape to the nose, so whatever a head does, it does all the way round at one place along it. A horse's jowl, a goat's brow and a
pig's cheek do not work like that: each belongs to a line that runs down the head. Here a head is a net of seven such lines on each side,

    the middle of the face, the edge of its flat front, the brow, the line under the eye, the cheek, the jaw's edge, the middle of the underside,

each with its own point at every station from the nape to the lips, so a station may lean, bulge at one line only, or stop short. Points are (x, along, out) in cm on the
head's own frame (`Frame`): along the face from the poll to the nose, and out through the front of the face. The frame is then tipped and set on the neck, so a head can be
carried higher or lower without being drawn again.
"""

import math

import pet_shapes as ps


class Frame:
    """A head's own axes: the poll at (y, z) in cm, the face running down at `tip` degrees below the level; sizes: how much the drawing is stretched (x, along, out)."""

    def __init__(self, y, z, tip, sizes=(1.0, 1.0, 1.0)):
        a = math.radians(tip)
        self.y, self.z, self.sizes = y, z, sizes
        self.along, self.out = (-math.cos(a), -math.sin(a)), (-math.sin(a), math.cos(a))

    def __call__(self, x, t, u):
        sx, st, su = self.sizes
        t, u = t * st, u * su
        return (x * sx, self.y + self.along[0] * t + self.out[0] * u, self.z + self.along[1] * t + self.out[1] * u)

    def turn(self, x, t, u):
        """A direction, from the head's axes to the animal's."""
        return (x, self.along[0] * t + self.out[0] * u, self.along[1] * t + self.out[1] * u)


class Net:
    """A head's skin: stations of seven points (x, along, out), the first and the last in the middle; joint: (along, out, half height) of the poll's joint with the neck;
    nose: (along, out, half width, half height) of the end of a snout that is a part of its own."""

    def __init__(self, frame, stations, joint, nose=None):
        self.frame, self.stations, self.nose = frame, stations, nose
        _, y, z = frame(0, joint[0], joint[1])
        self.joint = (y, z, joint[2])

    def rings(self):
        """The head as the upright rings the skeleton and the measurements read: the nape, the joint, then one for each station."""
        out = []
        for station in self.stations:
            pts = [self.frame(*q) for q in station]
            out.append(ps.ring((pts[0][1] + pts[-1][1]) / 2, max(q[2] for q in pts), min(q[2] for q in pts), max(q[0] for q in pts)))
        if self.nose:
            t, u, w, h = self.nose
            _, y, z = self.frame(0, t, u)
            out.append(ps.ring(y, z + h, z - h, w))
        y, z, half = self.joint
        return [out[0], ps.ring(y, z + half, z - half, out[1].w), *out[2:]]

    def loops(self):
        from mathutils import Vector
        out = []
        for station in self.stations:
            half = [Vector(self.frame(*q)) for q in station]
            out.append([q * ps.CM for q in half + [Vector((-q.x, q.y, q.z)) for q in reversed(half[1:-1])]])
        return out

    def tree(self):
        from mathutils.bvhtree import BVHTree
        loops = self.loops()
        n, verts = len(loops[0]), [q for loop in loops for q in loop]
        quads = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(loops) - 1) for j in range(n)]
        return BVHTree.FromPolygons(verts, [*quads, tuple(range(n)), tuple(range(len(verts) - n, len(verts)))])

    def skin(self, p, coat, caps):
        """coat: six letters a stretch, from the middle of the face to the middle of the underside."""
        def build(bm):
            p.begin()
            p.loft(bm, self.loops(), [row + row[::-1] for row in coat], caps)
        return build


# ---- features laid on a net -----------------------------------------------------------------------------------------------------------------------------------
def _part(name, letters, draw, bones=("Head",)):
    """A part from draw(p, bm, tree)."""
    def make(ctx, p, tree):
        def build(bm):
            p.begin()
            draw(p, bm, tree, *letters)
        ctx.make(name, build, p.next, list(bones), sub=0, smooth=False)
    return make


def _seat(tree, frame, aim, look, s=1):
    """The point of the head's surface that `aim` (on the frame) has under it seen from `look`, and the surface's normal there; s = -1: on the right."""
    from mathutils import Vector
    x, y, z = frame(*aim)
    dx, dy, dz = frame.turn(*look)
    at, facet = ps.on_surface(tree, (s * x, y, z), (s * dx, dy, dz))
    return at, (facet * 0.5 + Vector((s * dx, dy, dz)).normalized() * 0.5).normalized()


def _drop(tree, point, nrm, lift):
    """The point of the skin straight under `point` (metres) along nrm, `lift` cm above it; the point itself where there is no skin under it."""
    hit = tree.ray_cast(point + nrm, -nrm)[0]
    return (hit if hit is not None and (hit - point).length < 0.05 else point) + nrm * lift * ps.CM


def nostrils(frame, aim, look, outline, letter="K"):
    """Two openings that follow the skin; outline: points (towards the back of the head, up) in cm round the place aimed at."""
    def draw(p, bm, tree, hole):
        import bmesh
        from mathutils import Vector
        for s in (1, -1):
            at, nrm = _seat(tree, frame, aim, look, s)
            side = Vector((0, 0, 1)).cross(nrm).normalized() * s
            up = (Vector((0, 0, 1)) - nrm * nrm.z).normalized()
            flat = [at + (side * a + up * b) * ps.CM for a, b in outline]
            rim, foot = ([bm.verts.new(_drop(tree, q, nrm, lift)) for q in flat] for lift in (0.08, -0.6))
            middle = bm.verts.new(_drop(tree, at, nrm, 0.02))
            first, n = len(bm.faces), len(flat)
            for i in range(n):
                j = (i + 1) % n
                p.face(bm, (rim[i], rim[j], middle), hole)
                p.face(bm, (rim[j], rim[i], foot[i], foot[j]), hole)
            p.face(bm, foot[::-1], hole)
            bm.faces.ensure_lookup_table()
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces[first:])
    return _part("nostrils", letter, draw)


# the front of a fixed upper lid: the six corners of its outline from the front one round over its lower edge, then two on the ridge over the eye
RIDGE = 0.72                   # of the way from the lower edge to the top
LID_FACES = ((0, 1, 6), (0, 6, 5), (1, 2, 7), (1, 7, 6), (6, 7, 4), (6, 4, 5), (2, 3, 7), (3, 4, 7))
LID_STEPS = 12                 # places looked at along a face
EYE_PARTS = ("_eye_rims", "_eyes", "_pupils", "_glints")          # make_eyes' parts
OVER_EYE = 0.04                # cm: how far a fixed lid stays off the eye under it


def _mixed(shares, values):
    return sum(share * value for share, value in zip(shares, values))


def _needs_room(flat, eye):
    """The places on a fixed lid that have the eye under them: (face, the share of each of its corners, the least height there)."""
    steps = [(i / LID_STEPS, j / LID_STEPS, (LID_STEPS - i - j) / LID_STEPS) for i in range(LID_STEPS + 1) for j in range(LID_STEPS + 1 - i)]
    held = []
    for face in LID_FACES:
        for shares in steps:
            out = eye(*(_mixed(shares, [flat[c][k] for c in face]) for k in range(2)))
            if out is not None:
                held.append((face, shares, out + OVER_EYE))
    return held


def _lift(raised, face, shares, least):
    """Raise a face's corners until it is `least` high at one place: not the lower edge or the top, which the shut lid goes over, unless the place is all but on them."""
    short = least - _mixed(shares, [raised[c] for c in face])
    if short <= 0.0:
        return
    pull = [0.0 if c in (1, 2, 4, 5) else share for share, c in zip(shares, face)]
    if max(pull) <= 0.15:
        pull = shares
    for part, c in zip(pull, face):
        raised[c] += short * part / _mixed(pull, shares)


def _over_the_eye(flat, highs, eye):
    """Raise the corners of a fixed lid (`flat` as (x, z), `highs` how far out, all in cm) until none of its faces lets the eye through; eye: how far out it stands
    at (x, z), or None."""
    held, raised = _needs_room(flat, eye), list(highs)
    for _ in range(200):
        for place in held:
            _lift(raised, *place)
    for c in (5, 4, 0, 3, 1, 2, 6, 7):                     # then let each down again as far as it can go
        slack = [(_mixed(shares, [raised[k] for k in face]) - least) / shares[face.index(c)] for face, shares, least in held if c in face and shares[face.index(c)] > 0.0]
        raised[c] -= max(0.0, min([raised[c] - highs[c], *slack]))
    return raised


def _eye_trees(parts):
    """A tree of the triangles of each of the eyes' parts."""
    from mathutils.bvhtree import BVHTree
    trees = []
    for part in parts:
        if part.name.endswith(EYE_PARTS):
            part.data.calc_loop_triangles()
            trees.append(BVHTree.FromPolygons([v.co for v in part.data.vertices], [t.vertices[:] for t in part.data.loop_triangles]))
    return trees


def _lid_faces(p, bm, front, back, letter):
    """A fixed lid's faces: its front, its rim and its back, all facing out."""
    import bmesh
    first = len(bm.faces)
    for face in LID_FACES:
        p.face(bm, [front[i] for i in face], letter)
    for i in range(6):
        p.face(bm, (front[i], front[(i + 1) % 6], back[(i + 1) % 6], back[i]), letter)
    p.face(bm, back[::-1], letter)
    bm.faces.ensure_lookup_table()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[first:])


def lids(frame, aim, look, size, slant, letter, droop=0.45, proud=0.9, corner=(-0.7, 1.35), foot=0.0):
    """The upper eyelids: a visor over each eye, flush with the skin above it but where the eye under it needs room, its lower edge `droop` of the eye's half height above
    the middle; slant: degrees, the front corner down; proud: how far that edge stands out, cm; corner: where the front upper corner lies, foot: how high its two lowest
    corners do, in shares of the eye."""
    def draw(bm, p, tree, eyeballs):
        from mathutils import Vector
        w, h = size
        shape = [(-1.2, foot, None), (-0.62, droop, proud), (0.62, droop, proud), (1.2, foot, None), (0.7, 1.35, None), (*corner, None)]
        a = math.radians(slant)
        for s in (1, -1):
            at, nrm = _seat(tree, frame, aim, look, s)
            side = Vector((0, 0, 1)).cross(nrm).normalized() * s                       # towards the back of the head
            up = (Vector((0, 0, 1)) - nrm * nrm.z).normalized()
            side, up = side * math.cos(a) + up * math.sin(a), up * math.cos(a) - side * math.sin(a)

            def place(q, high=0.0, at=at, nrm=nrm, side=side, up=up):
                return at + (side * q[0] + up * q[1] + nrm * high) * ps.CM

            def eye(x, z, nrm=nrm, at=at, place=place):
                hits = [part.ray_cast(place((x, z), 8.0), -nrm, 0.16)[0] for part in eyeballs]
                return max(((hit - at).dot(nrm) / ps.CM for hit in hits if hit is not None), default=None)

            flat = [(x * w, z * h) for x, z, _ in shape]
            highs = [high or (_drop(tree, place(q), nrm, -0.1) - at).dot(nrm) / ps.CM for q, (*_, high) in zip(flat, shape)]          # its edges lie just under the skin
            for low, top in ((1, 5), (2, 4)):
                flat.append(tuple(m + (n - m) * RIDGE for m, n in zip(flat[low], flat[top])))
                highs.append(highs[low] + (highs[top] - highs[low]) * RIDGE)
            highs = _over_the_eye(flat, highs, eye)
            front = [bm.verts.new(place(q, high)) for q, high in zip(flat, highs)]
            back = [bm.verts.new(_drop(tree, place(q), nrm, -0.8)) for q in flat[:6]]
            _lid_faces(p, bm, front, back, letter)

    def make(ctx, p, tree):
        eyeballs = _eye_trees(ctx._parts)

        def build(bm):
            p.begin()
            draw(bm, p, tree, eyeballs)
        ctx.make("eyelids", build, p.next, ["Head"], sub=0, smooth=False)
    return make


def seam(name, frame, paths, letter):
    """Dark lines on the head (a mouth, a split lip): bars half sunk in its skin. paths: (points (x, along, out), look, width); one that leaves the middle is made on
    both sides."""
    def bar(p, bm, seats, width, colour):
        from mathutils import Vector
        rings = []
        for i, (at, nrm) in enumerate(seats):
            run = (seats[min(i + 1, len(seats) - 1)][0] - seats[max(i - 1, 0)][0]).normalized()
            across, w = run.cross(nrm).normalized(), width * (0.45 if i == len(seats) - 1 else 1.0)
            rings.append([at + Vector(across * a + nrm * b) * ps.CM for a, b in ((w / 2, -0.5), (w / 2, 0.22), (-w / 2, 0.22), (-w / 2, -0.5))])
        p.loft(bm, rings, [colour] * (len(rings) - 1), colour * 2)

    def draw(p, bm, tree, colour):
        for path, look, width in paths:
            for s in ((1, -1) if any(q[0] for q in path) else (1,)):
                fine = [tuple(m + (n - m) * k / 2 for m, n in zip(q, r)) for q, r in zip(path, path[1:]) for k in (0, 1)] + [path[-1]]
                bar(p, bm, [_seat(tree, frame, q, look, s) for q in fine], width, colour)
    return _part(name, letter, draw)


def lofted(name, frame, sections, letters, bones=("Head",), both=False):
    """A part skinned over sections of points on the frame, one letter a stretch; both: and its mirror image."""
    def draw(p, bm, _tree, *colours):
        from mathutils import Vector
        for s in ((1, -1) if both else (1,)):
            rings = [[Vector((s * x, y, z)) * ps.CM for x, y, z in (frame(*q) for q in section)] for section in sections]
            p.loft(bm, rings, list(colours), colours[0] + colours[-1])
    return _part(name, letters, draw, bones)


def lip(rows, square=0.8):
    """Sections of a lower jaw from (along, half width, top, bottom): flat on top, narrower below."""
    return [[(w, t, a), (w, t, a + (b - a) * 0.45), (w * square * 0.8, t, b), (-w * square * 0.8, t, b), (-w, t, a + (b - a) * 0.45), (-w, t, a)] for t, w, a, b in rows]


def ears(stations, rows):
    """A pair of cupped ears. stations: (centre, half width vector, cup vector) in cm for the left one, from the root to the tip; the cup vector points from the hollow to
    the back of the ear. rows: two letters a stretch, the back's and the hollow's."""
    def make(ctx, p, _tree):
        from mathutils import Vector

        def build(bm):
            p.begin()
            for s in (1, -1):
                rings = []
                for c, w, d in stations:
                    c, w, d = Vector(c), Vector(w), Vector(d)
                    pts = [c + w, c + w * 0.55 + d, c - w * 0.55 + d, c - w, c - w * 0.72 - d * 0.10, c + d * 0.45, c + w * 0.72 - d * 0.10]
                    rings.append([Vector((s * q.x, q.y, q.z)) * ps.CM for q in pts])
                p.loft(bm, rings, [back * 4 + hollow * 2 + back for back, hollow in rows], rows[0][0] + rows[-1][0])
        ctx.make("ears", build, p.next, ["Ear_L", "Ear_R"], sub=0, smooth=False)
    return make


def eyes(frame, aim, look, size, **more):
    """An eye spec for pet_shapes.make_eyes from a place and a direction on the frame."""
    x, y, z = frame(*aim)
    dx, dy, dz = frame.turn(*look)
    return {"x": x, "y": y, "z": z, "out": math.degrees(math.atan2(dx, -dy)), "up": math.degrees(math.atan2(dz, math.hypot(dx, dy))), "w": size[0], "h": size[1], **more}


# ===== Horse: a long wedge with a flat, bony front, a deep round jowl behind it, and a soft muzzle that opens at the nostrils =================================
def horse():
    f = Frame(-112, 202, 52, (1.13, 1.25, 1.18))
    net = Net(f, [
        [(0, -4, -8.6), (3.6, -3.5, -9), (6.4, 0, -11.4), (7.5, 7, -16), (7.9, 14, -20.6), (6.4, 20, -25.6), (0, 21, -26.6)],        # the nape and the back of the jowl
        [(0, 0, -1), (5, 0.5, -1.6), (8.4, 3.5, -6), (9.8, 10, -12.5), (10.6, 17, -19.5), (8, 25, -28), (0, 26, -28.5)],            # the poll
        [(0, 8, 1.0), (6.2, 8.5, 0.6), (10, 10, -3.6), (10.6, 14.5, -11), (11, 22, -18), (8, 30.5, -26), (0, 31, -26)],              # the forehead
        [(0, 16, 1.2), (6.8, 16.5, 0.7), (11.6, 17, -2.8), (11.0, 20, -10), (10.4, 27.5, -16.5), (7.4, 36, -22.5), (0, 36.5, -22.5)],      # the eye
        [(0, 25, 0.5), (5.9, 25, 0), (9.0, 25, -3.8), (9.4, 27.5, -9.6), (8.6, 33.5, -14.8), (6.2, 41, -18.8), (0, 41.5, -18.8)],
        [(0, 36, -0.5), (4.8, 36, -0.9), (6.2, 36, -3.6), (6.8, 38, -8.2), (6.2, 42, -12), (4.8, 47, -14.6), (0, 47.5, -14.6)],         # the bridge
        [(0, 47, -0.5), (4.2, 47, -1.0), (5.4, 47, -4), (6.0, 48, -8), (5.6, 50, -10.6), (4.6, 51.5, -12.6), (0, 52, -12.6)],
        [(0, 54.5, 0.2), (4.6, 54.5, -0.4), (7.6, 54.5, -2.6), (7.3, 54.5, -9.0), (6.2, 55.6, -10.9), (4.8, 56, -12), (0, 56, -12)],        # the nostrils
        [(0, 61, -0.9), (4.4, 61, -1.6), (7.2, 61.6, -3.4), (6.7, 61.6, -9.2), (6.1, 61, -11), (4.6, 60.8, -12.4), (0, 60.8, -12.4)],
        [(0, 65, -3.8), (3.4, 65, -4.4), (5.0, 64.8, -6.4), (5.2, 64.2, -9.2), (5.0, 63.8, -11.2), (3.6, 63.4, -12.4), (0, 63.2, -12.4)]],
        (4, -13, 19))
    look, eye, gaze = (1.0, 0.18, 0.34), (11, 19.0, -6.8), (3.8, 3.2)
    ear = [((6.4, -110, 193), (3.4, 0.9, 0), (0, 2.3, 0)), ((8.2, -110.6, 203), (4.4, 1.5, 0), (0.4, 2.8, 0.2)), ((9.2, -111.6, 213), (3.2, 1.1, 0), (0.3, 2.0, 0.2)), ((8.6, -113, 223), (0.4, 0.1, 0), (0, 0.4, 0))]
    more = [
        ears(ear, ["AD", "AD", "AD"]),
        lids(f, eye, look, gaze, 12, "A", droop=0.62, proud=1.2, foot=0.15, corner=(-0.55, 1.2)),
        nostrils(f, (7, 58.2, -6.1), (1.0, 0.25, 0.15), [(-2.6, 0.2), (-1.9, 1.9), (0.0, 2.8), (1.9, 2.1), (1.6, 0.3), (0.1, -1.9), (-1.7, -1.6)]),
        lofted("jaw", f, lip([(44, 3.4, -11, -14.6), (52, 4.4, -11, -16.4), (58, 4.4, -11.4, -16.6), (62, 2.8, -12, -15)]), "SSS"),
        seam("mouth", f, [([(4.6, 62.8, -11.8), (5.7, 59.5, -11.9), (5.9, 55, -11.6), (5.6, 50.5, -10.8)], (1, 0.0, -0.1), 0.8)], "K"),
        lofted("forelock", f, [[(3.4, -5, 1), (0, -5, 4), (-3.4, -5, 1), (0, -5, -3)], [(4.2, 1, 1), (0.6, 1, 4.4), (-3.6, 1, 1), (0, 1, -3)],
                               [(3.8, 8, 1.4), (0.8, 8, 3.6), (-2.6, 8, 1.6), (0.4, 8, -1)], [(2.2, 19, 1.0), (1.6, 19, 2.0), (1.0, 19, 1.0), (1.6, 19, 0)]], "MMM")]
    return {"net": net, "ears": ear, "more": more, "eyes": eyes(f, eye, look, gaze, rim=0.45, rim_c="K", lids=0.0, roll={"deep": 4.24, "turn": 106.0, "back": 2.73, "out": 2.43, "plain": True}, lash=("tash_black", "teddy"), dome=1.0, flat=0.62, clear=0.26, mirrored=True, iris="K", pupil=(0.0, 0.0), glint=0.32),
            "coat": ["AAAAAA", "AAAAAA", "WAAAAA", "WAAAAA", "WAAAAA", "WAAAAA", "SSSSSS", "SSSSSS", "SSSSSS"], "caps": "AS"}


# ===== Pig: a short dished face between heavy jowls, and a snout like a plate ===================================================================================
def _oval(t, u, rx, ru, lean, n=10, x=0.0):
    """A section of a snout: an oval facing along the head, its top set back by `lean` of its height."""
    return [(x + rx * math.cos(a), t - lean * ru * math.sin(a), u + ru * math.sin(a)) for a in (math.tau * (j + 0.5) / n for j in range(n))]


def pig():
    f = Frame(-66, 0, 0)                                                 # level: along is forward from the neck, out is the height
    net = Net(f, [
        [(0, 0, 77.4), (7.5, 0, 77), (13.6, 0, 71.6), (17.5, 0, 64.2), (18.1, 0, 53), (13, 0, 39), (0, 0, 35)],
        [(0, 6, 79), (7, 6, 78.5), (12.5, 6, 73), (15, 6.5, 64), (15.7, 7, 50), (11.5, 7, 35.5), (0, 7, 32)],                        # the ears
        [(0, 13.5, 75), (6.2, 13.5, 74.5), (11, 14.5, 68.5), (13.8, 15, 59), (15.6, 14.5, 46), (11.3, 14, 33.5), (0, 14, 30)],         # the forehead
        [(0, 20.5, 65), (5.6, 20.5, 64.5), (9.4, 21.5, 60), (12, 22, 53), (13.8, 21.5, 43.5), (10.4, 21.5, 33), (0, 21.5, 29.8)],     # the dish, under the eyes
        [(0, 27, 57.5), (4.8, 27, 57), (7.6, 27.5, 54), (9.2, 28, 48.5), (10.2, 27.5, 42), (8.2, 28, 35), (0, 28.5, 31.5)],
        [(0, 33.5, 55.5), (4.8, 33.5, 55), (7.4, 33.5, 52), (8, 33.5, 47.5), (7.6, 34, 42), (5.8, 36, 36), (0, 37, 33.6)],          # the chin
        [(0, 39.5, 55), (4.8, 39.5, 54.5), (7.4, 39.5, 51.5), (8, 39.5, 47), (7, 39.5, 41.8), (4.8, 39.5, 39.5), (0, 39.5, 39)]],
        (2, 56, 23), nose=(44, 47, 8.2, 7.0))
    look, eye, gaze = (0.80, 0.75, 0.12), (11, 18, 61.5), (2.5, 2.2)
    ear = [((9.5, -71.5, 75), (4.4, -1.0, -3.2), (0.4, 1.8, 1.4)), ((14.5, -73.5, 83), (6.6, -1.6, -3.6), (0.6, 2.4, 1.0)), ((20, -78, 88), (4.8, -1.4, -3.0), (0.6, 1.6, 1.4)), ((24.5, -85, 85), (0.6, -0.2, -0.4), (0, 0.4, 0.4))]
    more = [
        ears(ear, ["AE", "AE", "AE"]),
        lids(f, eye, look, gaze, 0, "A", droop=0.6, proud=1.15, foot=0.06),
        lofted("snout", f, [_oval(39, 47, 6.4, 6.4, 0.12), _oval(40.2, 47, 9.8, 8.4, 0.12), _oval(43.2, 47, 9.8, 8.4, 0.12), _oval(44, 47, 8.4, 7.1, 0.12)], "NNN"),
        lofted("nostrils", f, [_oval(42, 47.4, 1.8, 2.6, 0.12, 7, 3.6), _oval(44.2, 47.4, 1.7, 2.5, 0.12, 7, 3.6)], "K", both=True),
        seam("mouth", f, [([(5.8, 38, 40), (7.8, 33, 40), (10, 27.5, 40.5), (12.6, 22.5, 44)], (1, 0.45, 0), 1.0)], "D")]
    return {"net": net, "ears": ear, "more": more, "eyes": eyes(f, eye, look, gaze, rim=0.35, rim_c="N", lids=0.0, roll={"deep": 2.56, "turn": 114.0, "back": 2.74, "out": 2.34, "plain": True, "gap": 0.03}, lash=("tash_black", "teddy"), dome=0.9, flat=0.55, clear=0.38, mirrored=True, iris="K", pupil=(0.0, 0.0), glint=0.34),
            "coat": ["AAAAAA"] * 6, "caps": "AA"}


# ===== Goat: a narrow triangle of a face under heavy brows, striped from the horns to the muzzle ==============================================================
def horns(path):
    """A pair of horns along a path of (x, y, z, radius) in cm, the left one's."""
    def make(ctx, _p, _tree):
        from species import tube

        def build(bm):
            for s in (-1, 1):
                tube(bm, [(s * x * ps.CM, y * ps.CM, z * ps.CM) for x, y, z, _ in path], [r * ps.CM for *_, r in path], n=6)
        ctx.make("horns", build, lambda _c, _n: "horn_cream", ["Head"], sub=0, smooth=False)
    return make


def goat():
    f, level = Frame(-60.5, 95.5, 48, (1.08, 1.1, 1.08)), Frame(0, 0, 0)
    net = Net(f, [
        [(0, -1, -4.2), (2.6, -1, -4.4), (4.3, 3, -6.2), (5.3, 7, -9), (5.6, 12, -12.4), (4.2, 16.5, -16.2), (0, 17, -16.7)],
        [(0, 0, 0), (3.2, 0.5, -0.2), (5.8, 3, -2.8), (6.4, 7.5, -7), (6.6, 12.5, -11), (5, 18, -15.6), (0, 18.5, -16)],                 # the crown
        [(0, 6, 1.7), (3.2, 6, 1.3), (6.6, 7, -1.2), (6.7, 10, -5.6), (6.5, 15, -10), (4.6, 21, -14), (0, 21.5, -14.3)],                  # the forehead
        [(0, 11.5, 1.2), (3.0, 11.7, 0.8), (7.2, 11.2, -1.8), (6.4, 13.4, -6), (5.6, 18, -9.4), (4, 24, -12), (0, 24.5, -12.2)],              # the eye
        [(0, 16.5, -0.2), (2.4, 16.5, -0.5), (4.8, 16.5, -2.6), (5.0, 17.5, -6), (4.5, 21, -8.8), (3.3, 26, -10.4), (0, 26.5, -10.6)],
        [(0, 22, -0.7), (2.0, 22, -1.0), (3.5, 22, -2.7), (3.9, 22.5, -5.5), (3.7, 24.5, -7.6), (2.8, 27, -8.8), (0, 27, -9)],
        [(0, 27, -0.4), (2.6, 27, -0.9), (4.1, 27, -3), (4.2, 27.3, -5.6), (3.8, 27.5, -7.4), (2.8, 27.6, -8.4), (0, 27.6, -8.4)],            # the nostrils
        [(0, 30.6, -1.8), (2, 30.6, -2.4), (3, 30.6, -4.2), (3.1, 30.4, -6), (2.8, 30, -7.4), (2, 29.6, -8.2), (0, 29.6, -8.2)]],
        (3, -8, 10.5))
    look, eye, gaze = (1.0, 0.30, 0.34), (6.4, 11.8, -4.2), (2.4, 2.0)
    ear = [((4.4, -57, 87.0), (0, -0.6, 1.6), (-0.2, 1.4, 0)), ((10.5, -57, 88), (0.6, -1.0, 3.4), (0, 1.7, 0.2)), ((15.0, -57, 85.5), (0.9, -0.8, 2.7), (0, 1.2, 0.2)), ((18.6, -57, 81.5), (0.3, -0.1, 0.3), (0, 0.3, 0))]
    _, y, z = f(0, 25, -11)
    beard = [[(w, -y0, h), (0, -y0 + d, h), (-w, -y0, h), (0, -y0 - d, h)] for w, d, y0, h in ((2.4, 2.4, y, z + 2), (2.7, 2.6, y + 0.4, z - 3), (1.8, 2.0, y + 1.6, z - 9), (0.3, 0.3, y + 3.6, z - 16))]
    more = [
        horns([(2.6, -58.8, 89, 2.1), (3.7, -60.6, 98, 2.9), (4.6, -59.5, 104, 2.6), (5.8, -56.5, 110, 2.4), (7.6, -52, 115, 2.1), (10, -46, 118.5, 1.8),
               (12.8, -39.5, 120, 1.4), (15.6, -33, 119, 0.5)]),
        ears(ear, ["AP", "AP", "AP"]),
        lids(f, eye, look, gaze, 12, "A", droop=0.55, proud=0.85, foot=0.1, corner=(-0.5, 1.1)),
        nostrils(f, (2.8, 29.0, -2.4), (0.8, 0.8, 0.6), [(-1.5, -0.9), (-0.9, 0.2), (0.4, 0.9), (1.5, 0.9), (1.2, 0.1), (0.0, -0.5)]),
        lofted("jaw", f, lip([(20, 2.6, -8, -11), (25.5, 3.0, -7.8, -11.8), (28.6, 2.2, -8, -11)]), "BB"),
        lofted("beard", level, beard, "BBB"),
        seam("mouth", f, [([(2.4, 29.8, -7.9), (3.6, 27.2, -7.9), (3.9, 23, -7.6)], (1, 0.2, -0.1), 0.5), ([(0, 30.6, -3.4), (0, 30.2, -5.6), (0, 29.7, -8)], (0, 1, 0.1), 0.6)], "K")]
    return {"net": net, "ears": ear, "more": more, "eyes": eyes(f, eye, look, gaze, rim=0.35, rim_c="K", lids=0.0, roll={"deep": 3.77, "turn": 103.0, "back": 2.22, "sunk": 0.25, "out": 2.85, "plain": True}, lash=("tash_black", "teddy"), dome=0.8, flat=0.56, clear=0.04, iris="E", pupil=(0.78, 0.32), glint=0.22),
            "coat": ["AAAAAA", "ABAAAA", "ABAAAA", "ABAAAA", "ABAAAA", "BBBBBB", "BBBBBB"], "caps": "AB"}


# ===== Cow (Holstein): a broad flat forehead under the poll, the eyes on planes that look out and forward, a deep round cheek and a wide soft muzzle ===========
# measured on photographs of Holsteins, then drawn a quarter broader so it reads small: head to body 0.32 of the trunk's length; forehead 0.45-0.5 of the head's length;
# muzzle 0.7 of the forehead; the eye 0.4 of the way from the poll to the nose; ear 0.75 of the forehead's width, held level under the horns; cheek 0.5 and muzzle 0.33
# of the length deep; horns 0.3 of it; the face 45-50 degrees below the level.
def cow():
    f = Frame(-108, 139.5, 45, (0.90, 1.16, 1.0))
    net = Net(f, [
        [(0, -5, -7), (6, -4.5, -7.5), (11, -2, -10), (12.5, 4, -14.5), (13, 9, -19), (10.5, 14, -25), (0, 15, -26)],
        [(0, -1.5, 1.5), (8, -1, 1.2), (15.5, 1.5, -3), (16.5, 6, -10), (16.5, 11, -18), (13, 17, -28), (0, 18, -29.5)],                  # the poll
        [(0, 5.5, 3), (8, 5.5, 2.6), (18, 7.5, -1.6), (18, 10, -10), (17.5, 15, -19), (13, 22, -29), (0, 23, -30)],                       # the forehead
        [(0, 13, 2.4), (8, 13, 2), (14.6, 13, 0), (18.2, 15, -8.6), (16.6, 20.5, -18), (12, 27.5, -27.5), (0, 28.5, -28)],                # the eyes, below here
        [(0, 24, 0.8), (7.4, 24, 0.3), (11.6, 24, -2), (14.6, 26, -10), (13.8, 29.5, -16.5), (10, 34.5, -23.5), (0, 35, -24)],
        [(0, 33, 0), (7.4, 33, -0.5), (12.2, 33, -3.8), (13.6, 35, -10.5), (13, 37, -16.5), (9.5, 39.5, -21), (0, 40, -21.5)],            # the bridge
        [(0, 40, 1), (8.4, 39.6, 0.5), (14.6, 39.2, -3), (15.6, 40.8, -10.5), (14.2, 42.5, -17), (10.5, 43.5, -20.5), (0, 44, -20.5)],
        [(0, 46, 0.4), (8, 45, -0.2), (14.4, 44.4, -4), (14.9, 46.4, -11), (13.2, 46.6, -16.4), (9.6, 46, -19.4), (0, 46, -19.4)],        # the nostrils, below here
        [(0, 50.4, -3.6), (7.2, 50.4, -4.1), (11.4, 50.2, -6.8), (12, 49.8, -11.6), (10.8, 49.4, -15.6), (7.6, 48.8, -18), (0, 48.8, -18)]],
        (4, -13, 18))
    look, eye, gaze = (1.0, 0.1, 0.62), (15.6, 18.6, -5), (3.5, 3.5)
    ear = [((9.5, -104.5, 129), (0, 0, 2.8), (0, 1.7, 0)), ((19.5, -103.5, 130.5), (0, -1.4, 6.0), (0, 2.8, 0.6)), ((27, -103, 129.5), (0.6, -1.4, 7.0), (0, 2.6, 0.6)),
           ((34.5, -102.5, 126.5), (1.2, -1.0, 6.0), (0, 1.9, 0.3)), ((39.5, -102, 123.5), (0.6, -0.2, 2.4), (0, 0.8, 0))]
    more = [
        horns([(10, -104, 138, 4.0), (17, -104, 141, 3.8), (22.5, -106, 146, 2.9), (23.5, -108, 151.5, 1.7), (22.6, -109, 154.5, 0.5)]),
        ears(ear, ["BE", "BE", "BE", "BB"]),
        lids(f, eye, look, gaze, -4, "B", droop=0.6, proud=0.85),
        nostrils(f, (10.5, 47.4, -3.6), (0.5, 0.58, 0.68), [(-2.9, -1.9), (-3.0, 0.3), (-1.5, 1.9), (0.9, 2.1), (2.5, 1.1), (2.2, -0.3), (-0.3, -1.2)]),
        lofted("jaw", f, lip([(31, 8.5, -15, -23), (38.5, 11, -16.5, -24.6), (45, 10.6, -17.5, -24), (48.6, 7.6, -18, -22)]), "AAA"),
        seam("mouth", f, [([(6, 48.2, -17.8), (11, 46.4, -18.2), (12.2, 42.5, -18), (12.2, 37, -18)], (1, 0.1, -0.2), 1.0)], "K"),
        lofted("poll", f, [[(w, t, u), (0, t1, u + d), (-w, t, u), (0, t, low)] for w, t, t1, u, d, low in
                           ((7, -6, -6, -1, 3.4, -5), (9.5, -2, -2, 1, 4.4, -4), (8.8, 2.4, 2.8, 2.6, 2.8, -2), (8.3, 5.2, 7.4, 3.3, 0.5, 0.5))], "BBB")]
    return {"net": net, "ears": ear, "more": more, "eyes": eyes(f, eye, look, gaze, rim=0.5, rim_c="R", lids=0.0, roll={"deep": 6.4, "turn": 58.0, "back": 2.8}, lash=("tash_black", "fur_grey"), any_fur=True, dome=1.4, flat=0.54, clear=0.05, mirrored=True, iris="K", pupil=(0.0, 0.0), glint=0.36),
            "coat": ["BBBBBB", "BBBBBB", "ABBBBB", "AAABBB", "AAAAAB", "AAAAAA", "PPPAAA", "PPPPAA"], "caps": "BP"}
