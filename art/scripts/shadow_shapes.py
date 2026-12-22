"""Shapes the Shadow variations (shadow_variations.py) are drawn with: a skin whose colours are roles, painted by which way each plane faces; cloth with a
torn hem; and curved strands of smoke.

Coordinates are the humanoid rig's (fresh_mesh.py): the figure faces -Y, +X is its left, Z is up."""

import math

from mathutils import Vector

from fresh_mesh import Skin, blend, ellipse

# roles a face can have until paint() gives it a swatch: body and cloth take one of three tones from the way the plane faces
TONED = ("body", "cloth")
UP = Vector((0, 0, 1))


class Dark(Skin):
    """A skin painted by role. Roles: body, cloth (three tones each), void (the darkest), rim (torn edges), tip (their ends), light, light_dim."""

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


def outer(skin, first):
    """The numbers of the faces made since `first` that show: not the linings."""
    return {i for i in range(first, len(skin.faces)) if skin.colours[i] != "void"}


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

    def __init__(self, skin, rows, weights, *, closed, thick=.010, role="cloth", inside="void", hem="rim", end="tip", edge=None):
        self.s, self.weights, self.closed, self.thick = skin, weights, closed, thick
        self.role, self.inside, self.hem, self.end, self.edge = role, inside, hem, end, edge or role
        self.rows = [[Vector(p) for p in row] for row in rows]
        self.n = len(self.rows[0])
        skin.part()
        self.out = [[skin.vert(p, weights(p)) for p in row] for row in self.rows]
        self.inn = [[skin.vert(p - self.normal(r, c) * thick, weights(p)) for c, p in enumerate(row)] for r, row in enumerate(self.rows)]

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

    def sheet(self, tongues=(), top=True):
        """Make the faces. tongues: (first column, last column, (dx, dy, dz) from the middle of its root to its point, bend); top: close the upper edge."""
        s, n = self.s, self.n
        for r in range(len(self.rows) - 1):
            for c in self.spans():
                d = (c + 1) % n
                s.face((self.out[r][c], self.out[r + 1][c], self.out[r + 1][d], self.out[r][d]), self.role)
                s.face((self.inn[r][c], self.inn[r][d], self.inn[r + 1][d], self.inn[r + 1][c]), self.inside)
            if not self.closed:
                for c in (0, n - 1):
                    s.face((self.out[r][c], self.inn[r][c], self.inn[r + 1][c], self.out[r + 1][c]), self.edge)
        if top:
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


def skirt_weights(p, _i=0):
    """Cloth below the waist goes with the leg on its side, lower down with that shin, like the people's coats."""
    side = max(0.0, min(1.0, .5 + p.x / .16))
    if p.z > 1.02:
        return blend(p.z, [(1.02, "pelvis"), (1.10, "spine_01"), (1.22, "spine_02"), (1.37, "spine_03")])
    leg = max(0.0, min(1.0, (1.02 - p.z) / .22)) * .92
    shin = max(0.0, min(1.0, (.56 - p.z) / .16)) * leg
    out = {"pelvis": 1.0 - leg}
    for tag, share in (("l", side), ("r", 1.0 - side)):
        out[f"thigh_{tag}"] = (leg - shin) * share
        out[f"calf_{tag}"] = shin * share
    return {bone: value for bone, value in out.items() if value > 1e-4}
