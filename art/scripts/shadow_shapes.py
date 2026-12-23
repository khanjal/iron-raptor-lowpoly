"""Shapes the Shadow variations (shadow_variations.py) are drawn with: a skin whose colours are roles, painted by which way each plane faces; cloth with a
torn hem; and curved strands of smoke.

Coordinates are the humanoid rig's (fresh_mesh.py): the figure faces -Y, +X is its left, Z is up."""

import math

from mathutils import Vector

from fresh_mesh import Skin, blend, ellipse
from fresh_people import TORSO_STOPS
from kit_wardrobe_bottoms import PART, skirt_stops

# roles a face can have until paint() gives it a swatch: body and cloth take one of three tones from the way the plane faces
TONED = ("body", "cloth")
FOLD = .1               # how much higher the cloth behind a knee starts to go with the shin


class Dark(Skin):
    """A skin painted by role. Roles: body, cloth (three tones each), void (the darkest), rim (torn edges), tip (their ends), light, light_dim."""

    def vert(self, co, weights):
        """A vertex held by its four strongest bones: a GLB keeps no more."""
        if not isinstance(weights, str) and len(weights) > 4:
            weights = dict(sorted(weights.items(), key=lambda held: -held[1])[:4])
        return super().vert(co, weights)

    def tear(self, first, line, *, back=False):
        """A crack of light down the middle of the body made since face `first`: its seam is parted, so that no edge is cut and nothing opens when the body
        bends. line: (height of a ring of the body, to the side, half width) from the top down, closed at both ends; back: down the back."""
        seam = [self._on_seam(first, z, 1 if back else -1) for z, _aside, _half in line]
        parted = {v: [self._beside(first, v, aside + sgn * half) for sgn in (1, -1)] for v, (_z, aside, half) in zip(seam[1:-1], line[1:-1])}
        for i in range(first, len(self.faces)):
            side = 0 if sum(self.verts[v].x for v in self.faces[i]) > 0 else 1
            self.faces[i] = [parted[v][side] if v in parted else v for v in self.faces[i]]
        now, self.group = self.group, self.groups[first]
        pairs = [parted.get(v, (v, v)) for v in seam]
        for (a, b), (c, d) in zip(pairs, pairs[1:]):
            self.face(dict.fromkeys((a, b, d, c)), "light")
        self.group = now

    def _on_seam(self, first, z, way):
        """The vertex of the front (way -1) or back (1) middle line at a height."""
        near = {v for face in self.faces[first:] for v in face if abs(self.verts[v].x) < 1e-6 and abs(self.verts[v].z - z) < .004}
        return max(near, key=lambda v: self.verts[v].y * way)

    def _beside(self, first, v, x):
        """A new vertex on the ring of v, at x."""
        middle = self.verts[v]
        ring = {i for face in self.faces[first:] if v in face for i in face if abs(self.verts[i].z - middle.z) < 1e-4 and self.verts[i].x * (x or 1) > 0}
        other = self.verts[min(ring, key=lambda i: abs(self.verts[i].x))]
        return self.vert(middle.lerp(other, x / other.x), self.weights[v])

    def fold_alike(self, first, bands, sides):
        """Cut the four-sided faces from number `first` on, so many bands of a loft of mirrored rings, along diagonals that mirror too: cloth that twists then
        folds the same whichever way it turns. For after paint(): both halves of a face keep its colour."""
        for i in range(first, first + bands * sides):
            if len(self.faces[i]) == 4:
                a, b, c, d = self.faces[i]
                near, far = ((a, b, c), (a, c, d)) if (i - first) % sides < sides // 2 else ((a, b, d), (b, c, d))
                self.faces[i] = list(near)
                now, self.group = self.group, self.groups[i]
                self.face(far, self.colours[i])
                self.group = now

    def paint(self, scheme):
        """Turn the roles into swatches: tops light, fronts and backs middle, sides and undersides dark, the same on both halves."""
        turned = self.inward()
        for i, role in enumerate(self.colours):
            if role in TONED:
                normal = self._normal(i).normalized() * (-1 if i in turned else 1)
                self.colours[i] = scheme[role][tone(normal)]
            elif role == "plain":
                self.colours[i] = scheme["body"][1]
            else:
                self.colours[i] = scheme[role]
        self.inlays = [(span, outline, scheme[colour], where, axes) for span, outline, colour, where, axes in self.inlays]


def tone(normal):
    """0 dark (sides and undersides), 1 middle (fronts and backs), 2 light (what lies open to the sky)."""
    if normal.z > .44:
        return 2
    return 1 if abs(normal.y) > .56 and normal.z > -.30 else 0


def curve(points, count):
    """count points along a smooth line through the given ones (Catmull-Rom)."""
    pts = [Vector(p) for p in points]
    pts = [pts[0] * 2 - pts[1], *pts, pts[-1] * 2 - pts[-2]]
    out = []
    for k in range(count):
        at = k / (count - 1) * (len(pts) - 3)
        i = min(int(at), len(pts) - 4)
        t = at - i
        a, b, c, d = pts[i:i + 4]
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out


def profile(values, count):
    """A list of numbers read at count even places along it."""
    out = []
    for k in range(count):
        at = k / (count - 1) * (len(values) - 1)
        i = min(int(at), len(values) - 2)
        out.append(values[i] + (values[i + 1] - values[i]) * (at - i))
    return out


def strand(skin, path, widths, bone, *, thick=.35, count=7, face=(0, 1, 0), colours=("cloth", "rim", "tip")):
    """A lick of smoke: a blade with a ridge down each side, along a smooth line, drawn to a point. widths: half widths along it; thick: its depth as a part of
    its width; face: the way its broad side looks; colours: the body of it, its outer half and its end."""
    points = curve(path, count)
    rings = []
    for k, (point, width) in enumerate(zip(points, profile([*widths, .0025], count))):
        along = (points[min(k + 1, count - 1)] - points[max(k - 1, 0)]).normalized()
        across = along.cross(Vector(face)).normalized()
        flat = across.cross(along).normalized()
        rings.append(ellipse(point, width, max(width * thick, .002), 4, across, flat, turn=0))
    bands = count - 1

    def colour(band, _side):
        if band >= bands - 1:
            return colours[2]
        return colours[1] if band >= bands * .5 else colours[0]

    skin.loft(rings, colour, bone)


class Cloth:
    """A sheet with two sides: rows of points from the top down (the same count each), closed round or open, and torn tongues along its hem."""

    def __init__(self, skin, rows, weights, *, closed, thick=.010, role="cloth", inside="void", hem="rim", end="tip", edge=None, lit=None):
        self.s, self.weights, self.closed, self.thick = skin, weights, closed, thick
        self.role, self.inside, self.hem, self.end, self.edge = role, inside, hem, end, edge or role
        self.lit = lit or (-1, 0, 0, role)                                 # (column, first row, last row, role) of a tear with light in it, or of an edge
        self.rows = [[Vector(p) for p in row] for row in rows]
        self.n = len(self.rows[0])
        skin.part()
        held = [[self.hold(p, c) for c, p in enumerate(row)] for row in self.rows]
        self.out = [[skin.vert(p, share) for p, share in zip(*both)] for both in zip(self.rows, held)]
        self.inn = [[skin.vert(p - self.normal(r, c) * thick, held[r][c]) for c, p in enumerate(row)] for r, row in enumerate(self.rows)]

    def hold(self, p, c):
        """What holds a point of column c. Both edges of a tear are held alike, as the middle of the cloth is: each going with its own leg, a stride would
        pull the tear wide open."""
        column = self.lit[0]
        return self.weights(Vector((0, p.y, p.z)) if column >= 0 and c in (column, (column + 1) % self.n) else p)

    def normal(self, r, c):
        """The way the sheet faces at a point; rows run down and columns run from the front by +x to the back, so that this looks outwards."""
        row = self.rows[r]
        if self.closed:
            left, right = row[(c - 1) % self.n], row[(c + 1) % self.n]
        else:
            left, right = row[max(c - 1, 0)], row[min(c + 1, self.n - 1)]
        up, down = self.rows[max(r - 1, 0)][c], self.rows[min(r + 1, len(self.rows) - 1)][c]
        normal = (right - left).cross(down - up)
        return -normal.normalized() if normal.length > 1e-9 else Vector((0, 0, 0))

    def spans(self):
        return range(self.n if self.closed else self.n - 1)

    def walls(self, r):
        """The faces between two rows, both walls cut along the same diagonal so that they fold alike."""
        s, n = self.s, self.n
        column, first, last, marked = self.lit
        for c in self.spans():
            d = (c + 1) % n
            role = marked if c == column and first <= r < last else self.role
            s.face((self.out[r][c], self.out[r + 1][d], self.out[r][d]), role)
            s.face((self.out[r][c], self.out[r + 1][c], self.out[r + 1][d]), role)
            s.face((self.inn[r][c], self.inn[r][d], self.inn[r + 1][d]), self.inside)
            s.face((self.inn[r][c], self.inn[r + 1][d], self.inn[r + 1][c]), self.inside)
        if not self.closed:
            for c in (0, n - 1):
                s.face((self.out[r][c], self.inn[r][c], self.inn[r + 1][c], self.out[r + 1][c]), self.edge)

    def sheet(self, tongues=(), edged=True):
        """Make the faces. tongues: (first column, last column, (dx, dy, dz) from the middle of its root to its point, bend); edged: whether the upper
        edge is closed (not needed where other cloth covers it). Every row has an inner wall: engines draw a face from its front only, and one looks into an
        open hem further up than one thinks."""
        s, n = self.s, self.n
        for r in range(len(self.rows) - 1):
            self.walls(r)
        if edged:
            for c in self.spans():
                d = (c + 1) % n
                s.face((self.out[0][c], self.out[0][d], self.inn[0][d], self.inn[0][c]), self.edge)
        torn = set()
        for first, last, reach, bend in tongues:
            self.tongue([c % n for c in range(first, last + 1)], Vector(reach), Vector(bend))
            torn |= {c % n for c in range(first, last)}
        low = len(self.rows) - 1
        for c in self.spans():
            if c not in torn:
                d = (c + 1) % n
                s.face((self.out[low][c], self.inn[low][c], self.inn[low][d], self.out[low][d]), self.hem)

    def tongue(self, columns, reach, bend):
        """One torn strip of the hem: narrowed halfway, then drawn to a point."""
        s, low = self.s, len(self.rows) - 1
        root = [self.rows[low][c] for c in columns]
        middle = sum(root, Vector()) / len(root)
        rows = [([self.out[low][c] for c in columns], [self.inn[low][c] for c in columns])]
        for along, narrow in ((.52, .56),):
            points = [middle + (p - middle) * narrow + reach * along + bend for p in root]
            lift = [self.normal(low, c) * self.thick * .7 for c in columns]
            rows.append(([s.vert(p, self.weights(p)) for p in points], [s.vert(p - v, self.weights(p)) for p, v in zip(points, lift)]))
        end = middle + reach
        tip = s.vert(end, self.weights(end))
        (a, b), (e, f) = rows
        for k in range(len(columns) - 1):
            s.face((a[k], e[k], e[k + 1], a[k + 1]), self.hem)
            s.face((b[k], b[k + 1], f[k + 1], f[k]), self.inside)
            s.face((e[k], tip, e[k + 1]), self.end)
            s.face((f[k], f[k + 1], tip), self.hem)
        for k, flip in ((0, False), (-1, True)):
            faces = [(a[k], b[k], f[k], e[k]), (e[k], f[k], tip)]
            for face in faces:
                s.face(face[::-1] if flip else face, self.hem)


def torn(rows, column, line):
    """The rows with one column parted in two, so that the sheet has a tear of its own there. line: (to the side, half width) at each row."""
    out = []
    for row, (aside, half) in zip(rows, line):
        middle = row[column] + Vector((aside, 0, 0))
        out.append([*row[:column], middle + Vector((half, 0, 0)), middle - Vector((half, 0, 0)), *row[column + 1:]])
    return out


def around(z, w, front, back, count, *, y=None, power=.9, start=0.0, end=360.0):
    """count points round the body at height z, from the front by +x to the back: half width w, front and back the y of either. start and end in degrees from
    the front; a full round leaves out the last point."""
    mid = (front + back) / 2 if y is None else y
    full = end - start >= 359.9
    out = []
    for k in range(count):
        a = math.radians(start + (end - start) * k / (count if full else count - 1))
        sn, cs = math.sin(a), math.cos(a)
        depth = (mid - front) if cs > 0 else (back - mid)
        out.append(Vector((w * math.copysign(abs(sn) ** power, sn), mid - depth * math.copysign(abs(cs) ** power, cs), z)))
    return out


def skirt_weights(p, _ring=0):
    """Cloth below the waist, weighted as the people's long skirts are (kit_wardrobe_bottoms.py): with the leg on its side by the leg's own stops, so that
    the leg stays inside it; a narrow strip in the middle is shared."""
    left = max(0.0, min(1.0, .5 + p.x / (2 * PART)))
    out = {}
    for tag, share in (("l", left), ("r", 1.0 - left)):
        for bone, part in blend(max(p.z, .2), [(z, name.format(tag)) for z, name in skirt_stops(p, FOLD)]).items():
            if bone != "pelvis":
                out[bone] = out.get(bone, 0.0) + share * part
    held = sum(out.values())
    for bone, part in blend(p.z, TORSO_STOPS).items():                      # what the leg leaves to the hips
        out[bone] = out.get(bone, 0.0) + part * (1.0 - held)
    return {bone: value for bone, value in out.items() if value > 1e-4}
