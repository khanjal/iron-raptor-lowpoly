"""The shapes the cats and dogs are made of: a small kit of authored planes, used by species_pets.py and species_farm_dog.py on quadruped_builder.

The other animals' bodies and heads are rounded tubes swept from the neck to the nose, coloured by where a face happens to be. A pet is judged by its face, so
these are built differently:

    * every cross-section is an octagon with a flat top, flat sides and a flat underside (`Ring`): the facets are a few planes that follow the form, not a tube's
    * the **skull and muzzle** are one part and the **neck** another, swept along its own slope from the chest into the back of the skull. The step from the wide
      brow ring to the narrow muzzle ring makes a broad plane that looks forward and out, and the eyes lie on it: they show from the front and from the side
    * **colour belongs to a facet**, not to a place: a coat is a table with one row per stretch between two rings and one letter per plane, so a marking always
      ends on an edge of the model (`Painter`)

A row of a coat table has five letters, "TUSLB": the top, the upper bevel, the side, the lower bevel and the bottom (both sides alike), or eight for a coat that
differs left and right: upper bevel, side, lower bevel (left), bottom, lower bevel, side, upper bevel (right), top. The letters are looked up in the coat's own
colours. Sizes are in centimetres, as a species is drawn; `CM` turns them into metres. The animal faces -Y, +X is its left.
"""

import math
import os
from types import SimpleNamespace

import leg_weld
import pet_lids

CM = 0.01
FINE = os.environ.get("LOWPOLY_FINE", "1") == "1"       # the finer version of every pet (about 2,000 triangles); LOWPOLY_FINE=0 builds the plain one (about 1,000)
COLUMNS = (1, 2, 3, 4, 3, 2, 1, 0)       # the letter of a five-letter row that each of the octagon's eight planes takes


def ring(y, top, bottom, w, tw=0.52, bw=0.55, up=0.70, lo=0.34):
    """An octagonal section across Y: w its half width, tw and bw the half widths of the flat top and bottom as shares of w, up and lo the heights (shares of the
    section's height) between which the sides are upright."""
    return SimpleNamespace(y=y, top=top, bottom=bottom, w=w, tw=tw, bw=bw, up=up, lo=lo)


def as_section(r):
    """The ring as quadruped_builder's (y, centre height, half width, half height)."""
    return (r.y * CM, (r.top + r.bottom) / 2 * CM, r.w * CM, (r.top - r.bottom) / 2 * CM)


def between(a, b, y):
    """The section at y between two rings."""
    t = (y - a.y) / (b.y - a.y)
    return SimpleNamespace(**{key: v + (getattr(b, key) - v) * t for key, v in vars(a).items()})


def ring_at(rings, y):
    for a, b in zip(rings, rings[1:]):
        if min(a.y, b.y) <= y <= max(a.y, b.y):
            return between(a, b, y)
    return rings[0] if abs(y - rings[0].y) < abs(y - rings[-1].y) else rings[-1]


def octagon(r):
    """The ring's eight points (x, z), from the left end of the flat top down the left side and up the right."""
    h = r.top - r.bottom
    up, lo = r.bottom + r.up * h, r.bottom + r.lo * h
    half = [(r.w * r.tw, r.top), (r.w, up), (r.w, lo), (r.w * r.bw, r.bottom)]
    return half + [(-x, z) for x, z in reversed(half)]


def points(r):
    from mathutils import Vector
    return [Vector((x, r.y, z)) * CM for x, z in octagon(r)]


def sloped(y, z, w, d, angle, tw=0.55, bw=0.55):
    """A section of a neck: centred at (y, z), half width w, half depth d, swept forward and up at `angle` degrees from the level (its top is the nape)."""
    from mathutils import Vector
    a = math.radians(angle)
    r = ring(0, d, -d, w, tw, bw, 0.68, 0.32)
    return [Vector((x, y + h * math.sin(a), z + h * math.cos(a))) * CM for x, h in octagon(r)]


def round_path(path, n=6, flat=1.0):
    """Rings of n points square to a path of (y, z, radius) in the middle plane: a tail. flat scales its width."""
    from mathutils import Vector
    out = []
    for i, (y, z, r) in enumerate(path):
        (y0, z0, _), (y1, z1, _) = path[max(0, i - 1)], path[min(len(path) - 1, i + 1)]
        ln = math.hypot(y1 - y0, z1 - z0)
        ny, nz = -(z1 - z0) / ln, (y1 - y0) / ln
        out.append([Vector((r * flat * math.cos(t), y + ny * r * math.sin(t), z + nz * r * math.sin(t))) * CM for t in (math.tau * (j + 0.5) / n for j in range(n))])
    return out


def row_letters(row, n):
    """A coat row as one letter for each of the section's n planes: a single letter covers them all, five are the same on both sides (COLUMNS)."""
    if len(row) == 1:
        return row * n
    return "".join(row[c] for c in COLUMNS) if len(row) == 5 else row


class Painter:
    """Builds faces and remembers the colour each was given; paint_faces asks for them back in the same order (a mesh keeps the order its faces were made in)."""

    def __init__(self, colours):
        self.colours, self.queue = colours, []

    def begin(self):
        self.queue = []

    def next(self, _centre=None, _normal=None):
        return self.colours[self.queue.pop(0)]

    def face(self, bm, verts, letter):
        bm.faces.new(verts)
        self.queue.append(letter)

    def _split(self, bm, quad, above, below, way):
        """A facet in two colours, parted along its diagonal so that a marking's edge can slant. way: "up" rises from the first ring to the second, "down" falls."""
        al, au = sorted(quad[:2], key=lambda v: v.co.z)
        bl, bu = sorted(quad[2:], key=lambda v: v.co.z)
        upper, lower = ((au, al, bu), (al, bl, bu)) if way == "up" else ((au, bl, bu), (au, al, bl))
        self.face(bm, upper, above)
        self.face(bm, lower, below)

    def loft(self, bm, rings, rows, caps, gaps=()):
        """Skin the rings; rows: a string per stretch (one letter: all of it; five or eight: see the module's text; else one per plane); caps: the two ends' letters
        (a space: that end stays open); gaps: (stretch, plane) pairs left open."""
        import bmesh
        first = len(bm.faces)
        vr = [[bm.verts.new(p) for p in r] for r in rings]
        n = len(vr[0])
        if len(rows) != len(rings) - 1:
            raise ValueError(f"{len(rows)} coat rows for {len(rings) - 1} stretches")
        planes = [(i, j, letter) for i, row in enumerate(rows) for j, letter in enumerate(row_letters(row, n)) if (i, j) not in gaps]
        for i, j, letter in planes:
            a, b = vr[i], vr[i + 1]
            quad = (a[j], a[(j + 1) % n], b[(j + 1) % n], b[j])
            if isinstance(letter, tuple):
                self._split(bm, quad, *letter)
            else:
                self.face(bm, quad, letter)
        for end, letter in ((vr[0], caps[0]), (vr[-1][::-1], caps[1])):
            if letter != " ":
                self.face(bm, end, letter)
        bm.faces.ensure_lookup_table()
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[first:])


# ---- the finer version: rounder planes, muscle, a mouth and toes --------------------------------------------------------------------------------------------
SPLIT = (0, 0, 1, 1, 2, 3, 4, 5, 5, 6, 6, 7)       # the octagon's plane each of the fine section's twelve planes comes from


def curve(a, b, c, d):
    """The Catmull-Rom point half way between b and c."""
    return (9 * (b + c) - a - d) / 16


def more_rings(rings, stretches=None):
    """The rings with one more on the curve through them in each stretch (or only in `stretches`), and the stretch each new one belongs to."""
    out, source = [rings[0]], []
    for i, (b, c) in enumerate(zip(rings, rings[1:])):
        a, d = rings[max(0, i - 1)], rings[min(len(rings) - 1, i + 2)]
        if stretches is None or i in stretches:
            if isinstance(b, tuple):
                n = max(len(q) for q in (a, b, c, d))
                out.append(tuple(curve(*(q[j] if j < len(q) else 0.0 for q in (a, b, c, d))) for j in range(n)))
            else:
                out.append(SimpleNamespace(**{key: curve(*(getattr(q, key) for q in (a, b, c, d))) for key in vars(b)}))
            source.append(i)
        out.append(c)
        source.append(i)
    return out, source


def fine_points(r, bulge=0.05, muscles=()):
    """The ring's twelve points: the octagon with its upper bevels and its sides broken in two and pushed out by `bulge` of the width. muscles: (y, z, reach along Y,
    reach along Z, cm outwards)."""
    from mathutils import Vector
    o = octagon(r)
    pts = []
    for j, (x, z) in enumerate(o):
        pts.append((x, z))
        if j in (0, 1, 5, 6):
            (x1, z1), up = o[j + 1], bulge * r.w * (0.7 if j in (0, 6) else 0)
            pts.append(((x + x1) / 2 + math.copysign(bulge * r.w, x + x1), (z + z1) / 2 + up))
    out = []
    for x, z in pts:
        push = sum(cm * math.exp(-((r.y - y) / ry) ** 2 - ((z - h) / rz) ** 2) for y, h, ry, rz, cm in muscles)
        # always outwards, whatever the sign: the cats and dogs were drawn and approved with it (hide_points lets a negative muscle tuck in)
        out.append(Vector((x + math.copysign(push, x) * min(1.0, abs(x) / (0.6 * r.w)), r.y, z)) * CM)
    return out


def fine_rows(rows, source):
    eight = [row_letters(row, 8) for row in rows]
    return ["".join(eight[i][j] for j in SPLIT) for i in source]


def pebble(p, bm, centre, radius, letter, n=6):
    """A small rounded lump, long along Y (a lip, a chin, a toe)."""
    from mathutils import Vector
    (cx, cy, cz), (rx, ry, rz) = centre, radius
    rings = [[Vector((cx + rx * f * math.cos(t), cy + ry * y, cz + rz * f * math.sin(t))) * CM for t in (math.tau * (j + 0.5) / n for j in range(n))]
             for y, f in ((1.0, 0.70), (0.1, 1.0), (-0.65, 0.82), (-1.0, 0.40))]
    p.loft(bm, rings, [letter] * 3, letter * 2)


def make_cheeks(ctx, p, d, letter):
    """A point of fur at each cheek, down and back from the widest ring of the face."""
    from mathutils import Vector
    r = d["head"][2]
    h = r.top - r.bottom

    def build(bm):
        p.begin()
        for s in (1, -1):
            foot = [(r.w * 0.93, r.y - 0.02 * h, r.bottom + h * 0.52), (r.w * 0.60, r.y - 0.10 * h, r.bottom + h * 0.06), (r.w * 0.70, r.y + 0.42 * h, r.bottom + h * 0.16),
                    (r.w * 0.93, r.y + 0.36 * h, r.bottom + h * 0.50)]
            vs = [bm.verts.new(Vector((s * x, y, z)) * CM) for x, y, z in foot]
            end = bm.verts.new(Vector((s * r.w * 1.17, r.y + 0.36 * h, r.bottom + h * 0.08)) * CM)
            for a, b in zip(vs, vs[1:] + vs[:1]):
                p.face(bm, (a, b, end), letter)
            p.face(bm, vs[::-1], letter)
        import bmesh
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ctx.make("cheeks", build, p.next, ["Head"], sub=0, smooth=False)


def slab(stations):
    """Four-sided rings of an ear: each station is (centre, half width vector, half thickness vector) in cm; the planes run edge, back/outer, edge, front/inner."""
    from mathutils import Vector
    out = []
    for station in stations:
        if len(station) == 4:                                            # its four corners, placed by hand
            out.append([Vector(q) * CM for q in station])
            continue
        c, w, t = station
        c, w, t = Vector(c), Vector(w), Vector(t)
        out.append([(c + w - t) * CM, (c + w + t) * CM, (c - w + t) * CM, (c - w - t) * CM])
    return out


def mirrored(rings):
    from mathutils import Vector
    return [[Vector((-p.x, p.y, p.z)) for p in r] for r in rings]


def head_tree(rings):
    """A ray target of the head's surface, to lay the eyes and the markings on it."""
    from mathutils.bvhtree import BVHTree
    pts = [points(r) for r in rings]          # the octagons: the fine head's split planes stand a little proud of them, but not the brow's, which carries the eyes
    verts = [p for r in pts for p in r]
    quads = [(i * 8 + j, i * 8 + (j + 1) % 8, i * 8 + 8 + (j + 1) % 8, i * 8 + 8 + j) for i in range(len(rings) - 1) for j in range(8)]
    ends = [tuple(range(8)), tuple(range(len(verts) - 8, len(verts)))]
    return BVHTree.FromPolygons(verts, quads + ends)


def on_surface(tree, aim, look):
    """Where the line towards `aim` (cm) from the direction `look` meets the head, and the unit look."""
    from mathutils import Vector
    d = Vector(look).normalized()
    hit = tree.ray_cast(Vector(aim) * CM + d, -d)
    if hit[0] is None:
        raise ValueError(f"nothing of the head at {aim} seen from {look}")
    return hit[0], hit[1] if hit[1].dot(d) > 0 else -hit[1]


def disc(painter, bm, centre, normal, rx, rz, low, high, letter, n=8, top=0.72, slant=0.0):
    """A faceted button: an n-sided oval (rx, rz, cm) from `low` to `high` cm along the normal, its face `top` of its foot; slant tips its long axis (degrees)."""
    from mathutils import Vector
    side = Vector((0, 0, 1)).cross(normal).normalized()
    up = normal.cross(side)
    s = math.radians(slant)
    rings = []
    for h, f in ((low, 1.0), (low + (high - low) * 0.45, 0.97), (high, top)):
        pts = []
        for j in range(n):
            t = math.tau * (j + 0.5) / n
            a, b = rx * f * math.cos(t), rz * f * math.sin(t)
            pts.append(centre + (side * (a * math.cos(s) - b * math.sin(s)) + up * (a * math.sin(s) + b * math.cos(s)) + normal * h) * CM)
        rings.append(pts)
    painter.loft(bm, rings, [letter, letter], letter * 2)


SNAP = 0.0015                       # m: a patch's corner this near a corner or a crease of the skin sits on it, so no sliver is left between the two


def in_outline(q, outline):
    """Whether the flat point q is inside the outline (even-odd)."""
    inside = False
    for a, b in zip(outline, outline[1:] + outline[:1]):
        if (a.y > q.y) != (b.y > q.y) and q.x < a.x + (q.y - a.y) / (b.y - a.y) * (b.x - a.x):
            inside = not inside
    return inside


def _to_segment(q, a, b):
    """The point of the segment a b nearest q."""
    along = b - a
    t = max(0.0, min(1.0, (q - a).dot(along) / along.length_squared)) if along.length_squared else 0.0
    return a + along * t


def _meet(first, second, apart):
    """Whether two flat outlines overlap or come within `apart` of each other."""
    if any(in_outline(q, second) for q in first) or any(in_outline(q, first) for q in second):
        return True
    for one, other in ((first, second), (second, first)):
        if any((q - _to_segment(q, a, b)).length < apart for q in one for a, b in zip(other, other[1:] + other[:1])):
            return True
    return _crosses(first, second)


def _crosses(first, second):
    from mathutils.geometry import intersect_line_line_2d
    return any(intersect_line_line_2d(a, b, c, d) for a, b in zip(first, first[1:] + first[:1]) for c, d in zip(second, second[1:] + second[:1]))


class _Skin:
    """The faces of a head under a patch, seen flat along the patch's normal."""

    def __init__(self, bm, letters, faces, normal):
        import bmesh
        from mathutils import Vector
        self.letters, self.normal = letters, normal
        self.side = Vector((0, 0, 1)).cross(normal).normalized()
        self.up = normal.cross(self.side)
        made = bmesh.ops.triangulate(bm, faces=faces)["faces"]
        self.faces = list(dict.fromkeys([*faces, *made]))       # a face that was a triangle already is not in `made`
        for face in self.faces:
            face.normal_update()

    def flat(self, co):
        from mathutils import Vector
        return Vector((co.dot(self.side), co.dot(self.up)))

    def outline(self, face):
        return [self.flat(v.co) for v in face.verts]

    def under(self, q):
        """The face that lies under the flat point q (or nearest to it)."""
        def off(face):
            ring = self.outline(face)
            return 0.0 if in_outline(q, ring) else min((q - _to_segment(q, a, b)).length for a, b in zip(ring, ring[1:] + ring[:1]))
        return min(self.faces, key=off)

    def lift(self, q):
        """The point of the surface that is seen at q."""
        face = self.under(q)
        at = self.side * q.x + self.up * q.y
        return at + self.normal * ((face.verts[0].co - at).dot(face.normal) / self.normal.dot(face.normal))

    def edges(self):
        """(the rim of the faces together, the creases inside them: where the surface bends or changes colour)."""
        mine, rim, creases = set(self.faces), [], []
        for edge in dict.fromkeys(e for f in self.faces for e in f.edges):          # in order: two builds give one file
            inside = [f for f in edge.link_faces if f in mine]
            if len(inside) == 1:
                rim.append(edge)
            elif inside[0][self.letters] != inside[1][self.letters] or inside[0].normal.angle(inside[1].normal) > 0.01:
                creases.append(edge)
        return rim, creases

    def snapped(self, q, creases, reach):
        """q on the skin's nearest corner or crease, if one is within `reach` (m)."""
        corners = [self.flat(v.co) for f in self.faces for v in f.verts]
        best = min(corners, key=lambda c: (c - q).length)
        if (best - q).length < reach:
            return best
        near = [_to_segment(q, *(self.flat(v.co) for v in e.verts)) for e in creases]
        best = min(near, key=lambda c: (c - q).length, default=None)
        return best if best is not None and (best - q).length < reach else q


def _run_on(under, outlines, flat, normal):
    """`under`, with every face an outline runs on into over one of its sides (turned away as it may be): a side cut on one face only leaves the skin open."""
    found = dict.fromkeys(under)
    more = list(found)
    while more:
        for edge in more.pop().edges:
            side = [flat(v.co) for v in edge.verts]
            over = [f for f in edge.link_faces if f not in found and f.normal.dot(normal) > 0.02]
            if over and any(_crosses(side, outline) for outline in outlines):
                found.update(dict.fromkeys(over))
                more += over
    return list(found)


def emboss(bm, letters, patches, normal, reach=SNAP):
    """Colour patches into the surface: the faces under them are made anew, as the fewest triangles that keep the skin's creases and carry the patches' outlines, so
    that nothing stands on the surface, no edge is open and no sliver is left. patches: (corners seen along `normal`, mesh coordinates; letter), a later one over an
    earlier one.
    reach: how far a corner may move to sit on the skin's own; less than a quarter of the narrowest band between two outlines, or it closes up."""
    from mathutils import Vector
    normal = normal.normalized()
    centre = sum(patches[0][0], Vector()) / len(patches[0][0])
    side = Vector((0, 0, 1)).cross(normal).normalized()
    flat = lambda co: Vector((co.dot(side), co.dot(normal.cross(side))))
    outlines = [[flat(c) for c in corners] for corners, _ in patches]
    bm.normal_update()
    under = [f for f in bm.faces if f.normal.dot(normal) >= 0.25 and abs((f.calc_center_median() - centre).dot(normal)) <= 0.02
             and any(_meet([flat(v.co) for v in f.verts], outline, 0.002) for outline in outlines)]
    under = _run_on(under, outlines, flat, normal)
    _remake(bm, _Skin(bm, letters, under, normal), outlines, [ord(letter) for _, letter in patches], reach)


def _inked(skin, found, triangles, rim, outlines, inks):
    """[(triangle, ink)] of those inside the rim: the colour of the last patch a triangle lies in, or of the face it was."""
    border = [[skin.flat(v.co) for v in e.verts] for e in rim]
    faces = []
    for triangle in triangles:
        middle = (found[triangle[0]] + found[triangle[1]] + found[triangle[2]]) / 3
        if sum((a.y > middle.y) != (b.y > middle.y) and middle.x < a.x + (middle.y - a.y) / (b.y - a.y) * (b.x - a.x) for a, b in border) % 2:
            painted = [ink for outline, ink in zip(outlines, inks) if in_outline(middle, outline)]
            faces.append((triangle, painted[-1] if painted else skin.under(middle)[skin.letters]))
    return faces


def _new_face(bm, skin, verts, ink):
    face = bm.faces.new(verts)
    face[skin.letters] = ink
    face.normal_update()
    if face.normal.dot(skin.normal) < 0:
        face.normal_flip()


def _remake(bm, skin, outlines, inks, reach):
    """Replace the faces of `skin` with triangles that follow its rim, its creases and the outlines."""
    import bmesh
    from mathutils.geometry import delaunay_2d_cdt
    rim, creases = skin.edges()
    points, known, edges = [], {}, []

    def point(vert):
        if vert not in known:
            known[vert] = len(points)
            points.append(skin.flat(vert.co))
        return known[vert]

    edges += [(point(e.verts[0]), point(e.verts[1])) for e in (*rim, *creases)]
    for outline in outlines:
        first = len(points)
        points += [skin.snapped(q, creases, reach) for q in outline]
        edges += [(first + i, first + (i + 1) % len(outline)) for i in range(len(outline))]
    found, _, triangles, sources, _, _ = delaunay_2d_cdt(points, edges, [], 0, 0.0004)
    vert_of = {i: v for v, i in known.items()}
    made = [next((vert_of[i] for i in source if i in vert_of), None) for source in sources]
    faces = _inked(skin, found, triangles, rim, outlines, inks)
    for i in {i for triangle, _ in faces for i in triangle}:
        if made[i] is None:
            made[i] = bm.verts.new(skin.lift(found[i]))
    bmesh.ops.delete(bm, geom=skin.faces, context="FACES_ONLY")          # first: a new triangle may have the corners of an old one
    for triangle, ink in faces:
        _new_face(bm, skin, [made[i] for i in triangle], ink)
    bmesh.ops.delete(bm, geom=[e for e in bm.edges if not e.link_faces], context="EDGES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")


def oval(centre, normal, rx, rz, n=10, slant=0.0, almond=0.0):
    """The corners of an oval (rx, rz, cm) facing `normal`; slant as disc(); almond draws its two ends in towards corners."""
    from mathutils import Vector
    side = Vector((0, 0, 1)).cross(normal).normalized()
    up, s = normal.cross(side), math.radians(slant)
    turns = [math.tau * (j + 0.5) / n for j in range(n)]
    flat = [(rx * math.cos(t), rz * math.sin(t) * (1 - almond * math.cos(t) ** 2)) for t in turns]
    return [centre + (side * (a * math.cos(s) - b * math.sin(s)) + up * (a * math.sin(s) + b * math.cos(s))) * CM for a, b in flat]


def paint_face(p, bm, d):
    """A head's eyes (d["eyes"] "inlaid": rim, iris, pupil and highlight, each cut into the one before) and its flat markings (d["face_marks"]: (points (x, y, z),
    look, letter), one that does not cross the middle made on both sides) as colour in the head's own faces."""
    from mathutils import Vector
    e, marks, lips, mask = d["eyes"], d.get("face_marks", ()), d.get("lips"), d.get("mask")
    if not (e.get("inlaid") or marks or lips or mask):
        return
    letters = bm.faces.layers.int.new("letter")
    for face, letter in zip(bm.faces, p.queue):
        face[letters] = ord(letter)
    tree = head_tree(d["head"])
    if mask:
        _cut_mask(bm, letters, *mask)
    for poly, look, letter in marks:
        for side in ((1, -1) if min(q[0] for q in poly) >= 0.0 else (1,)):
            aim = Vector((side * look[0], look[1], look[2]))
            emboss(bm, letters, [([on_surface(tree, (side * x, y, z), aim)[0] for x, y, z in poly], letter)], aim)
    if lips:
        _cut_lips(bm, letters, d["head"][-1], lips)
    if e.get("inlaid"):
        _cut_eyes(bm, letters, tree, e)
    p.queue = [chr(face[letters]) for face in bm.faces]


def _cut_mask(bm, letters, planes, letter):
    """A mask: everything ahead of a plane ((point in cm, normal towards the front), given for the left side and mirrored), cut into the skin, so its edge is one clean line."""
    import bmesh
    from mathutils import Vector

    def cut(at, normal, side):
        faces = [f for f in bm.faces if side * f.calc_center_median().x >= 0 or not side]
        geom = [*faces, *{e for f in faces for e in f.edges}, *{v for f in faces for v in f.verts}]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=at, plane_no=normal, dist=SNAP / 2)

    cut(Vector((0, 0, 0)), Vector((1, 0, 0)), 0)
    for side in (1, -1):
        for at, normal in planes:
            cut(Vector((side * at[0], at[1], at[2])) * CM, Vector((side * normal[0], normal[1], normal[2])).normalized(), side)
    for face in bm.faces:
        c = face.calc_center_median()
        side = 1 if c.x > 0 else -1
        if all((c - Vector((side * at[0], at[1], at[2])) * CM).dot(Vector((side * n[0], n[1], n[2]))) > 0 for at, n in planes):
            face[letters] = ord(letter)
    _merge_close(bm)


def _cut_lips(bm, letters, end, lips):
    """A cat's mouth: one outline of (x, z) in cm, cut into the muzzle's end and the planes beside it as they are seen from the front."""
    from mathutils import Vector
    outline = [Vector((x, end.y, z)) * CM for x, z in lips["outline"]]
    emboss(bm, letters, [(outline, lips.get("letter", "K"))], Vector((0, -1, 0)), min(SNAP, lips["width"] * CM / 4))


def _seats(tree, e):
    """Where each eye sits on the head and how it faces: (side, point, normal). e["mirrored"]: the left eye's place is the right one's mirrored, not one of its own
    (a twisted plane's triangles do not mirror each other, so the two would differ by a few mm)."""
    from mathutils import Vector
    a, lift = math.radians(e["out"]), math.radians(e.get("up", 6))
    seats = []
    for s in (-1, 1):
        if s < 0 and e.get("mirrored"):
            continue
        look = (s * math.sin(a) * math.cos(lift), -math.cos(a) * math.cos(lift), math.sin(lift))
        at, facet = on_surface(tree, (s * e["x"], e["y"], e["z"]), look)
        lean = e.get("lean", 0.5)                                    # 0: lying flat on the face's plane
        seats.append((s, at, (Vector(look) * lean + facet * (1 - lean)).normalized()))
    if e.get("mirrored"):
        seats.insert(0, (-1, *(Vector((-v.x, v.y, v.z)) for v in seats[0][1:])))
    return seats


def _clear(tree, e, at, n, slant):
    """`at` moved out along the eye's normal until the skin covers no part of the rim: its face stands dome * 0.45 above `at`."""
    rim = e.get("rim", 0.35)
    over = [0.0]
    for q in oval(at, n, e["w"] + rim * 0.6, e["h"] + rim * 0.6, n=24, slant=slant):
        hit = tree.ray_cast(q + n * 0.03, -n, 0.06)[0]
        if hit is not None:
            over.append((hit - at).dot(n) - (e.get("dome", 0.55) * 0.45 - 0.1) * CM)
    return at + n * max(over)


def _glint(e, at, n):
    """Where an eye's highlight goes, and its half width: up and to one side within the flat top of the iris (a bead's is small)."""
    from mathutils import Vector
    pupil = e.get("pupil", (0.6, 0.6))[0]
    side = Vector((0, 0, 1)).cross(n).normalized()
    x, z = (0.30, 0.38) if pupil else (0.15, 0.18)
    return at + (-side * x * e["w"] + n.cross(side) * z * e["h"]) * CM, min(e.get("glint", 0.26), 0.26 if pupil else 0.22) * e["h"]


def _cut_eyes(bm, letters, tree, e):
    rim, slant, (pw, ph) = e.get("rim", 0.35), e.get("slant", 0.0), e["pupil"]
    for s, at, n in _seats(tree, e):
        sides, almond, upright = e.get("sides", 10), e.get("almond", 0.0), e.get("pupil_slant", slant)
        rings = ((e["w"] + rim, e["h"] + rim, e.get("rim_c", "K"), slant), (e["w"], e["h"], e.get("iris", "E"), slant))
        patches = [(oval(at, n, rx, rz, sides, s * turn, almond), letter) for rx, rz, letter, turn in rings]
        patches.append((oval(at, n, e["w"] * pw, e["h"] * ph, slant=s * upright), "K"))
        centre, g = _glint(e, at, n)
        emboss(bm, letters, [*patches, (oval(centre, n, g, g, n=4), "H")], n, min(SNAP, rim * CM / 4))          # a small head has a narrow rim


# ---- the parts ------------------------------------------------------------------------------------------------------------------------------------------------
def make_eyes(ctx, p, tree, e):
    """The eyes: a dark rim lying on the face's plane, the iris in it, the pupil and a highlight. e: x, y, z (cm: the point aimed at), out (how far they look
    outwards, degrees), up, w and h (the iris' half width and height), rim, dome, pupil ((w, h) shares of the iris), slant and the letters."""
    from mathutils import Vector
    if e.get("inlaid"):
        return                                                       # colour in the head's own faces (paint_face)
    dome, rim, slant = e.get("dome", 0.55), e.get("rim", 0.35), e.get("slant", 0.0)
    seats = _seats(tree, e)
    if e.get("clear"):
        seats = [(s, _clear(tree, e, at, n, s * slant), n) for s, at, n in seats]
    if e.get("lids"):
        pet_lids.make(ctx, seats, e)
    pw, ph = e.get("pupil", (0.6, 0.6))

    def part(name, letter, fn):
        def build(bm):
            p.begin()
            for s, at, nrm in seats:
                fn(bm, s, at, nrm, letter)
        ctx.make(name, build, p.next, ["Head"], sub=0, smooth=False)

    if rim:
        part("eye_rims", e.get("rim_c", "K"), lambda bm, s, at, n, c: disc(p, bm, at, n, e["w"] + rim, e["h"] + rim, -0.9, dome * 0.45, c, slant=s * slant, top=0.92))
    part("eyes", e.get("iris", "E"), lambda bm, s, at, n, c: disc(p, bm, at, n, e["w"], e["h"], -0.6, dome, c, slant=s * slant, top=0.80 if pw else 0.45))      # an eye with no iris is a dark bead
    if pw:
        part("pupils", "K", lambda bm, s, at, n, c: disc(p, bm, at, n, e["w"] * pw, e["h"] * ph, dome * 0.5, dome + 0.05, c, slant=s * slant, top=0.92))

    def glint(bm, s, at, n, c):
        centre, g = _glint(e, at, n)                                 # in the eye's surface, not a block on it: 0.3 to 0.8 mm proud
        disc(p, bm, centre, n, g, g, dome - 0.1, dome + (0.08 if pw else 0.03), c, n=4, top=1.0)
    part("glints", "H", glint)


def make_neck(ctx, p, neck, rows):
    """neck: sections (y, z, half width, half depth, angle) from inside the chest to inside the skull."""
    def build(bm):
        p.begin()
        p.loft(bm, [sloped(*s) for s in neck], rows, rows[0][0] + rows[-1][0])
    ctx.make("neck", build, p.next, ["Chest", "Neck1", "Neck2", "Head"], sub=0, smooth=False)


def make_ears(ctx, p, stations, rows, inner=None, right=None, right_rows=None):
    """The pair of ears from the left one's stations (see slab); rows: four letters a stretch (edge, back or outside, edge, front or inside). inner: the letter and size of
    a lining cut into the ear's front faces; right: the right ear's stations (drawn as a left ear's) when it is held differently, right_rows its coat."""
    left = slab(stations)
    pair = (left, mirrored(slab(right) if right else left))

    def build(bm):
        p.begin()
        for rings, table in zip(pair, (rows, right_rows or rows)):
            coat = [table[min(i, len(table) - 1)] for i in range(len(rings) - 1)]            # a shorter table goes on with its last row
            caps = coat[0][1 % len(coat[0])] + coat[-1][1 % len(coat[-1])]
            if inner:
                _lined_ear(p, bm, rings, coat, caps, *inner)
            else:
                p.loft(bm, rings, coat, caps)
    ctx.make("ears", build, p.next, ["Ear_L", "Ear_R"], sub=0, smooth=False)


def _lining_shares(i, foot, apex, inset):
    """How far across the ear's front the lining's sides cross ring i: two points from its foot up, one at its point, none outside it."""
    if foot <= i < apex:
        return inset, 1.0 - inset
    return (0.5,) if i == apex else ()


def _ear_faces(a, b, edge, letter):
    """The front faces between two rings' points across (2: the ring's ends; 3: with the lining's point; 4: with its two sides), each with its colour."""
    if len(a) == 2:                                                      # below the lining
        return [((a[0], b[1], b[0]), edge), ((a[0], a[1], b[2], b[1]), edge), ((a[1], b[3], b[2]), edge)]
    if len(b) == 4:
        return [((a[0], a[1], b[1], b[0]), edge), ((a[1], a[2], b[2], b[1]), letter), ((a[2], a[3], b[3], b[2]), edge)]
    if len(a) == 4:                                                      # the lining's point
        return [((a[0], a[1], b[1], b[0]), edge), ((a[1], a[2], b[1]), letter), ((a[2], a[3], b[2], b[1]), edge)]
    return [((a[0], a[1], b[0]), edge), ((a[1], b[1], b[0]), edge), ((a[1], a[2], b[1]), edge)]          # above it


def _lined_ear(p, bm, rings, coat, caps, letter, share):
    """An ear whose front faces are split so that one patch, inset evenly from both edges and ending in a point short of the tip, is its lining: nothing lies over it."""
    import bmesh
    first, start, inset = len(bm.faces), len(bm.verts), (1.0 - share) / 2 + 0.02
    last = len(rings) - 2

    def between_rings(i, t):
        return [a.lerp(b, t) for a, b in zip(rings[i], rings[i + 1])]

    cut = [(rings[i], coat[i]) for i in range(last + 1)]                # (a ring, the coat row of the stretch above it)
    cut.insert(last + 1, (between_rings(last, 0.66 if last else 0.72), coat[last]))
    cut.insert(1, (between_rings(0, 0.45 if last else 0.30), coat[0]))
    all_rings = [ring for ring, _ in cut] + [rings[-1]]
    n = len(all_rings)
    foot, apex = 1, n - 2
    p.loft(bm, all_rings, [row for _, row in cut], caps, gaps={(i, 3) for i in range(n - 1)})            # the fourth plane is the front
    bm.verts.ensure_lookup_table()
    fronts = [[bm.verts[start + 4 * i + j] for j in (3, 0)] for i in range(n)]
    across = []                                                          # each ring's front edge, with the points where the lining crosses it
    for i, ring in enumerate(all_rings):
        ends = fronts[i]
        across.append([ends[0], *(bm.verts.new(ring[3].lerp(ring[0], u)) for u in _lining_shares(i, foot, apex, inset)), ends[1]])
    for i, (a, b) in enumerate(zip(across, across[1:])):
        faces = _ear_faces(a, b, row_letters(cut[i][1], 4)[3], letter)
        for verts, colour in faces:
            p.face(bm, verts, colour)
    bm.faces.ensure_lookup_table()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[first:])


NOSE_FACE = ((1, 0), (0.95, -0.45), (0.35, -1), (-0.35, -1), (-0.95, -0.45), (-1, 0))          # shares of the pad's w and h


def make_nose(ctx, p, tip, w, h, d, letter, drop=0.0, out=0.4, shape=NOSE_FACE, flat=None):
    """The nose pad: a wedge on the top of the muzzle's end, wide above and narrow below; its front stands `out` of d in front of the muzzle. flat: (lean, rise, proud)
    lays it, with a blunt front only `proud` cm forward, on a muzzle's end that leans back by `lean`, its top running on from a bridge that climbs by `rise`."""
    from mathutils import Vector
    top = tip.top + 0.25 - drop

    def build(bm):
        p.begin()
        face = [(w * x, h * z) for x, z in shape]
        # rounded from the side: each section further forward is smaller about the pad's middle
        rings = [[Vector((x * f, y, top - h * 0.4 + (z + h * 0.4) * f)) * CM for x, z in face]
                 for y, f in ((tip.y + d, 1.0), (tip.y, 1.0), (tip.y - d * out * 0.65, 0.86), (tip.y - d * out, 0.55))]
        if flat:
            lean, rise, proud = flat
            rings = [[Vector((x * f, y + lean * (h * 0.4 - (z + h * 0.4) * f - 0.04),
                              tip.top + 0.04 - h * 0.4 + (z + h * 0.4) * f + rise * max(0.0, y - tip.y))) * CM for x, z in face]
                     for y, f in ((tip.y + d, 1.0), (tip.y - proud * 0.6, 0.9), (tip.y - proud, 0.55))]
        p.loft(bm, rings, [letter] * (len(rings) - 1), letter * 2)
    ctx.make("nose", build, p.next, ["Head"], sub=0, smooth=False)


def _mean_height(way):
    return sum(v.co.z for v in way) / len(way)


def _way(loop, a, b, least):
    """A face's outline from a to b, whichever way round scores least."""
    i, j, size = loop.index(a), loop.index(b), len(loop)
    return min(([loop[(i + step * k) % size] for k in range((step * (j - i)) % size + 1)] for step in (1, -1)), key=least)


def draw_mouth(p, bm, lip):
    """A dog's shut mouth, cut into a lofted head: a line along both sides of the muzzle that meets, across the muzzle's end, one smiling line with a short stem up to
    the nose. lip: {"letter", "front": (y, z) of the corner at the muzzle's end, "back": (y, z), "width", "low": z of the smile's middle, "stem": z under the nose}."""
    import bmesh
    from mathutils import Vector
    from mathutils.geometry import tessellate_polygon
    letters = bm.faces.layers.int.new("letter")
    for face, letter in zip(bm.faces, p.queue):
        face[letters] = ord(letter)
    ink, (y0, z0), (y1, z1), width = ord(lip["letter"]), lip["front"], lip["back"], lip["width"]
    normal = Vector((0, z0 - z1, y1 - y0)).normalized()
    low, high = Vector((0, y0, z0 - width / 2)) * CM, Vector((0, y0, z0 + width / 2)) * CM
    for at in (low, high):                                                  # the cap's edges are split too
        near = [f for f in bm.faces if min(v.co.y for v in f.verts) < y1 * CM and abs(f.normal.y) < 0.9]
        geom = [*near, *{e for f in near for e in f.edges}, *{v for f in near for v in f.verts}]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=at, plane_no=normal)
    for face in bm.faces:
        middle = face.calc_center_median()
        if (low - middle).dot(normal) < 0 < (high - middle).dot(normal) and middle.y < y1 * CM and abs(face.normal.y) < 0.9 and abs(face.normal.x) > 0.3:
            face[letters] = ink
    bm.faces.ensure_lookup_table()
    end = next(f for f in bm.faces if all(abs(v.co.y - y0 * CM) < 1e-6 for v in f.verts))
    loop, colour = list(end.verts), end[letters]
    bm.faces.remove(end)

    def corner(side, z):
        return min((v for v in loop if v.co.x * side > 0), key=lambda v: abs(v.co.z - z * CM))

    lt, lb, rt, rb = (corner(s, z) for s in (-1, 1) for z in (z0 + width / 2, z0 - width / 2))
    reach, half = min(abs(v.co.x) for v in (lt, lb, rt, rb)), width / 2 * CM

    def smile(k, over):
        x = reach * k / 4
        return bm.verts.new((x, y0 * CM, (lip["low"] + (z0 - lip["low"]) * (k / 4) ** 2) * CM + over))

    left, right, middle = [smile(k, half) for k in (-3, -2, -1)], [smile(k, half) for k in (1, 2, 3)], lip["low"] * CM
    stem = [bm.verts.new((x, y0 * CM, z)) for x, z in ((-half, middle + half), (-half, lip["stem"] * CM), (half, lip["stem"] * CM), (half, middle + half))]
    upper = [lt, *left, *stem, *right, rt]
    lower = [lb, *(smile(k, -half) for k in range(-3, 4)), rb]

    mouth = lower + _way(loop, rb, rt, len)[1:-1] + upper[::-1] + _way(loop, lt, lb, len)[1:-1]     # the line's ends keep the cap's points
    over, under = _way(loop, rt, lt, lambda way: -_mean_height(way)), _way(loop, lb, rb, _mean_height)
    for verts, letter in ((over + upper[1:-1], colour), (under + lower[-2:0:-1], colour), (mouth, ink)):
        for triangle in tessellate_polygon([[v.co for v in verts]]):
            face = bm.faces.new([verts[i] for i in triangle])
            face[letters] = letter
            face.normal_update()
            if face.normal.y > 0:
                face.normal_flip()
    _turn_flat(bm, letters)
    p.queue = [chr(face[letters]) for face in bm.faces]


def _turn_flat(bm, letters):
    """A triangle with its three corners in a line has its long side turned across the neighbour, which gives its colour to both: nothing moves."""
    import bmesh
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], ngon_method="BEAUTY")          # as the exporter would, to see them
    for _ in range(4):
        for face in [f for f in bm.faces if len(f.verts) == 3 and f.calc_area() < 1e-10]:
            if face.is_valid:
                _turn(bm, face, letters)


def _turn(bm, face, letters):
    import bmesh
    long_side = max(face.edges, key=lambda e: e.calc_length())
    other = next((f for f in long_side.link_faces if f != face), None)
    if other is None:
        return
    letter = other[letters]
    for turned in [f for e in bmesh.ops.rotate_edges(bm, edges=[long_side])["edges"] for f in e.link_faces]:
        turned[letters] = letter


def _merge_close(bm):
    """After cuts: corners closer than 0.5 mm are one, and what is left without any area goes."""
    import bmesh
    found = bmesh.ops.find_doubles(bm, verts=list(bm.verts), dist=0.0005)["targetmap"]
    together = {}
    for vert, target in found.items():
        together.setdefault(target, [target]).append(vert)
    for target, verts in together.items():                                   # to their middle: whichever is kept, both sides stay alike
        target.co = sum((v.co for v in verts), target.co * 0.0) / len(verts)
    bmesh.ops.weld_verts(bm, targetmap=found)
    bmesh.ops.dissolve_degenerate(bm, edges=list(bm.edges), dist=0.0005)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], ngon_method="BEAUTY")          # left to the exporter, a corner in a straight side makes a flat triangle


def paint_spots(p, bm, d):
    """Cut d["spots"] ((y, degrees from the top of the back) places for the left side, mirrored for the right; radius; letter; the height of the trunk's middle, all cm) into the skin:
    six-sided spots that are colour in the trunk's own faces."""
    if not d.get("spots"):
        return
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    places, radius, letter, middle = d["spots"]
    letters = bm.faces.layers.int.new("letter")
    for face, ink in zip(bm.faces, p.queue):
        face[letters] = ord(ink)
    for y, angle in places:
        for side in (1, -1):
            bm.normal_update()
            look = Vector((side * math.sin(math.radians(angle)), 0.0, math.cos(math.radians(angle))))
            at, normal = BVHTree.FromBMesh(bm).ray_cast(Vector((0.0, y * CM, middle * CM)) + look, -look)[:2]
            normal = normal if normal.dot(look) > 0 else -normal
            emboss(bm, letters, [(oval(at, normal, radius, radius, n=6), letter)], normal)
    p.queue = [chr(face[letters]) for face in bm.faces]


def paint_stripes(p, bm, d):
    """Cut d["stripes"] (each (y front, y rear, reach)) into the faces of a part and colour them "C": whole wedges, widest on the back and tapering to a point down
    each side (reach 0-1: how far down), the same on both sides. The body and the legs are cut by the same planes, so a stripe runs on over a shoulder or a haunch."""
    if not d.get("stripes"):
        return
    letters = bm.faces.layers.int.new("letter")
    for face, letter in zip(bm.faces, p.queue):
        face[letters] = ord(letter)
    for band in d["stripes"]:
        _cut_stripe(bm, d["body"], band, letters)
    _merge_close(bm)
    p.queue = [chr(face[letters]) for face in bm.faces]


def _cut_stripe(bm, body, band, letters):
    import bmesh
    from mathutils import Vector
    y0, y1, reach = band
    mid, half = (y0 + y1) / 2 * CM, (y1 - y0) / 2 * CM
    r = ring_at(body, (y0 + y1) / 2)
    top, foot = r.top * CM, ((r.top + r.bottom) / 2 + (r.top - r.bottom) / 2 * math.cos(0.9 + reach * 1.1)) * CM
    point, slope = half * 0.15, half * 0.85 / (top - foot)                 # half width at the foot, and what it gains per metre up
    planes = [(Vector((0, mid, foot)), Vector((0, 0, 1)))] + [(Vector((0, mid + side * point, foot)), Vector((0, 1, -side * slope)).normalized()) for side in (1, -1)]
    for at, normal in planes:
        faces = [f for f in bm.faces if min(v.co.y for v in f.verts) < mid + half * 1.3 and max(v.co.y for v in f.verts) > mid - half * 1.3 and max(v.co.z for v in f.verts) > foot]
        geom = [*faces, *{e for f in faces for e in f.edges}, *{v for f in faces for v in f.verts}]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=at, plane_no=normal, dist=SNAP)
    for face in bm.faces:
        c = face.calc_center_median()
        if c.z > foot and abs(c.y - mid) < point + slope * (c.z - foot):
            face[letters] = ord("C")


def _half_band(p, bm, body, band, letter, s):
    """One side (s: 1 left, -1 right) of a stripe; gives back its two vertices on the back, where the other side joins it."""
    from mathutils import Vector
    y0, y1, reach = band
    mid, squeeze, lift = (y0 + y1) / 2, (y1 - y0) * 0.12, 0.15
    a, b, m = (octagon(ring_at(body, y)) for y in (y0, y1, mid))
    aa, bb = octagon(ring_at(body, y0 + squeeze)), octagon(ring_at(body, y1 - squeeze))
    v = [bm.verts.new(q * CM) for q in (
        Vector((s * a[0][0], y0, a[0][1] + lift)), Vector((s * b[0][0], y1, b[0][1] + lift)),
        Vector((s * (aa[1][0] + lift), y0 + squeeze, aa[1][1])), Vector((s * (bb[1][0] + lift), y1 - squeeze, bb[1][1])),
        Vector((s * (m[1][0] + lift), mid, m[1][1] + (m[2][1] - m[1][1]) * reach)))]
    for q in ((v[0], v[1], v[3], v[2]), (v[2], v[3], v[4])):
        out = (q[1].co - q[0].co).cross(q[2].co - q[0].co)
        p.face(bm, q if out.x * s > 0 else q[::-1], letter)
    return v[:2]


def make_bands(ctx, p, body, bands, letter):
    """Stripes over the back: each (y front, y rear, reach) lies 1.5 mm over the body and tapers to a point down each side; reach: how far down the side plane, 0-1."""
    def build(bm):
        p.begin()
        for band in bands:
            left, right = (_half_band(p, bm, body, band, letter, s) for s in (1, -1))
            p.face(bm, (left[0], right[0], right[1], left[1]), letter)
        for f in bm.faces:
            f.normal_update()
            if abs(f.normal.x) < 0.2 and f.normal.z < 0:
                f.normal_flip()
    ctx.make("stripes", build, p.next, ["Hips", "Spine", "Chest"], sub=0, smooth=False)


def make_mane(ctx, p, neck, flare, reach, row):
    """A collar of fur: a sleeve on the neck, from its middle section to its root, that flares out (`flare` times the root) and ends in a point of fur over each
    plane, `reach` cm long. row: a five-letter coat row."""
    from mathutils import Vector
    (y0, z0, w0, d0, a0), (y1, z1, w1, d1, a1) = neck[0], neck[1]

    def build(bm):
        p.begin()
        top = sloped(y1, z1, w1 * 0.97, d1 * 0.97, a1)                  # starts inside the neck: a rim or cap standing proud of it showed as a line in the back's colour
        rim, inner = sloped(y0, z0, w0 * flare, d0 * flare, a0), sloped(y0, z0, w0 * flare * 0.86, d0 * flare * 0.86, a0)
        back = Vector((0, math.cos(math.radians(a0)), -math.sin(math.radians(a0)))) * CM
        mid = Vector((0, y0, z0)) * CM
        va, vb, vc = ([bm.verts.new(q) for q in ring_] for ring_ in (top, rim, inner))
        n = len(va)
        for j in range(n):
            m, letter = (j + 1) % n, row[COLUMNS[j]]
            between_ = (rim[j] + rim[m]) / 2
            tip = bm.verts.new(mid + (between_ - mid) * 1.10 + back * reach)
            p.face(bm, (va[j], va[m], vb[m], vb[j]), letter)
            for tri in ((vb[j], vb[m], tip), (vb[m], vc[m], tip), (vc[m], vc[j], tip), (vc[j], vb[j], tip)):
                p.face(bm, tri, letter)
        p.face(bm, va, row[0])
        p.face(bm, vc[::-1], row[0])
        import bmesh
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ctx.make("mane", build, p.next, ["Chest", "Neck1", "Neck2"], sub=0, smooth=False)


def scaled(d, k):
    """The drawing at k times its size (a kitten): every length in it."""
    d = dict(d)
    for key in ("body", "head"):
        d[key] = [SimpleNamespace(**{**vars(r), "y": r.y * k, "top": r.top * k, "bottom": r.bottom * k, "w": r.w * k}) for r in d[key]]
    d["neck"] = [(*(v * k for v in s[:4]), s[4]) for s in d["neck"]]
    d["ears"] = [tuple(tuple(v * k for v in vec) for vec in st) for st in d["ears"]]
    for kind in ("front", "hind"):
        g = d[kind]
        d[kind] = {**g, "x": g["x"] * k, "y": g["y"] * k, "profile": [tuple(v * k for v in r) for r in g["profile"]]}
    d["tail"] = [tuple(v * k for v in q) for q in d["tail"]]
    d["eyes"] = {key: v * k if key in ("x", "y", "z", "w", "h", "rim", "dome") else v for key, v in d["eyes"].items()}
    d["nose"] = tuple(v * k if isinstance(v, float) else v for v in d["nose"])
    if "bones_head" in d:
        d["bones_head"] = [SimpleNamespace(**{**vars(r), "y": r.y * k, "top": r.top * k, "bottom": r.bottom * k, "w": r.w * k}) for r in d["bones_head"]]
        d["bones_ear"] = tuple(tuple(v * k for v in vec) for vec in d["bones_ear"])
    if "nose_flat" in d:
        d["nose_flat"] = (*d["nose_flat"][:2], d["nose_flat"][2] * k)
    if "lips" in d:
        d["lips"] = {**d["lips"], "outline": [(x * k, z * k) for x, z in d["lips"]["outline"]], "width": d["lips"]["width"] * k}
    d["gait_leg"] = d["gait_leg"] * k
    return d


def _muscles(d):
    """Where the trunk swells and where it is tucked in: the shoulder blade, the haunch and the flank between the ribs and the thigh, sized by the trunk."""
    w = max(r.w for r in d["body"])
    top, low = max(r.top for r in d["body"]), min(r.bottom for r in d["body"])
    h, span = top - low, d["hind"]["y"] - d["front"]["y"]
    return ((d["front"]["y"] + 0.04 * span, low + 0.62 * h, 0.20 * span, 0.34 * h, 0.11 * w), (d["hind"]["y"] - 0.02 * span, low + 0.62 * h, 0.22 * span, 0.36 * h, 0.16 * w),
            (d["hind"]["y"] - 0.36 * span, low + 0.45 * h, 0.14 * span, 0.40 * h, -0.09 * w))


# ---- the species dict -----------------------------------------------------------------------------------------------------------------------------------------
def _caps(coat, key):
    """The colours of a part's two ends: its own, or those of its first and last stretch."""
    return coat.get(key + "_caps") or coat[key][0][0] + coat[key][-1][0]


def _lofted(p, coat, key, rings, ridges=()):
    def build(bm):
        p.begin()
        p.loft(bm, rings(), coat[key], _caps(coat, key))
        paint_ridges(p, bm, ridges)
    return build


def _woolly(sections, amount):
    """A fleece: every other point of the trunk pushed out and the ones between drawn in (`amount`: a share of the half width), the same on both sides."""
    n, out = len(sections[0]), [sections[0]]
    for i, section in enumerate(sections[1:-1]):
        mid = sum(section[1:], section[0]) / n
        out.append([mid + (q - mid) * (1 + (amount if (i + min(j, n - 1 - j)) % 2 else -amount * 0.35)) for j, q in enumerate(section)])
    return [*out, sections[-1]]


def _fine_sections(d):
    """The points of a finer trunk's sections, and the stretch of the drawing each stretch between them belongs to."""
    rings, source = more_rings(d["body"])
    muscles = d.get("muscles") or _muscles(d)
    sections = [fine_points(q, 0.045, muscles) for q in rings]
    return _woolly(sections, d["wool"]) if d.get("wool") else sections, source


def _weld(d):
    """How the legs grow out of the trunk (leg_weld.py), for the animals drawn that way; the plain version has the older legs."""
    return d.get("weld", {}) if FINE else {}


def _trunk_sections(d):
    """The points of the trunk's sections, whichever way it is drawn."""
    return [hide_points(q, d.get("muscles", ())) for q in d["hide"]] if "hide" in d else _fine_sections(d)[0]


def _fine_body(p, d, coat):
    def build(bm):
        sections, source = _fine_sections(d)
        p.begin()
        p.loft(bm, sections, d.get("body_planes") or fine_rows(coat["body"], source), _caps(coat, "body"), leg_weld.openings(_weld(d)))
        paint_stripes(p, bm, d)
        paint_spots(p, bm, d)
        paint_ridges(p, bm, d.get("body_ridges", ()))
    return build


def paint_ridges(p, bm, ridges):
    """Narrow marks along the top of a part, cut into its faces: (y0, y1, half width in cm, the way its faces look (x, y, z), letter)."""
    if not ridges:
        return
    import bmesh
    from mathutils import Vector
    letters = bm.faces.layers.int.new("letter")
    for face, letter in zip(bm.faces, p.queue):
        face[letters] = ord(letter)
    for y0, y1, half, way, letter in ridges:
        way = Vector(way).normalized()

        def on_top():
            bm.normal_update()
            return [f for f in bm.faces if f.normal.dot(way) > 0.6 and y0 * CM < f.calc_center_median().y < y1 * CM]

        for side in (half, -half):
            faces = on_top()
            geom = [*faces, *dict.fromkeys(e for f in faces for e in f.edges), *dict.fromkeys(v for f in faces for v in f.verts)]
            bmesh.ops.bisect_plane(bm, geom=geom, plane_co=Vector((side * CM, 0, 0)), plane_no=Vector((1, 0, 0)))
        for face in on_top():
            if abs(face.calc_center_median().x) < half * CM:
                face[letters] = ord(letter)
    p.queue = [chr(face[letters]) for face in bm.faces]


def hide_points(section, muscles=()):
    """A section of a trunk and neck in one skin: (top (y, z), bottom (y, z), half width, share of the flat top, heights where the side starts and ends). It may
    lean, so the same skin runs from the rump over the withers and up the neck. Twelve points, as fine_points; muscles push where they are, on the real (y, z)."""
    from mathutils import Vector
    (yt, zt), (yb, zb), w, tw, up, lo = section
    half = [(w * tw, 1.0), (w * (tw + 1.0) / 2 + w * 0.05, (1.0 + up) / 2 + 0.02), (w, up), (w * 1.045, (up + lo) / 2), (w, lo), (w * 0.44, 0.0)]
    out = []
    for x, t in [*half, *((-x, t) for x, t in reversed(half))]:
        y, z = yb + (yt - yb) * t, zb + (zt - zb) * t
        push = sum(cm * math.exp(-((y - my) / ry) ** 2 - ((z - mz) / rz) ** 2) for my, mz, ry, rz, cm in muscles)
        out.append(Vector((x + push * math.copysign(1.0, x) * min(1.0, abs(x) / (0.6 * w)), y, z)) * CM)
    return out


def _hide(p, d, coat):
    """The trunk and the neck as one skin, its sections placed by hand: few, large planes, and no seam where the neck begins."""
    def build(bm):
        p.begin()
        p.loft(bm, _trunk_sections(d), fine_rows(coat["hide"], range(len(coat["hide"]))),
               coat["hide"][0][0] + coat["hide"][-1][0], leg_weld.openings(_weld(d)))
        paint_spots(p, bm, d)
    return build


def _fine_head(p, d, coat):
    if "net" in d:
        return d["net"].skin(p, coat["head"], coat["head_caps"])

    def build(bm):
        rings, source = more_rings(d["head"], d.get("head_fine", (0, 3)))
        sections = [fine_points(q, 0.03) for q in rings]
        for q in sections[-1]:                                       # the muzzle's end leans back under the nose, down to a chin (still flat)
            q.y += d.get("chin", 0.0) * (rings[-1].top * CM - q.z)
        p.begin()
        p.loft(bm, sections, fine_rows(coat["head"], source), _caps(coat, "head"))
        paint_face(p, bm, d)
        if d.get("marks_on_nose"):
            mark_muzzle(p, bm, d["marks_on_nose"])
        if d.get("lip"):
            draw_mouth(p, bm, d["lip"])
    return build


def mark_muzzle(p, bm, marks):
    """Colour drawn into a lofted head's end, which is its last face and faces -Y: faces are split, so nothing stands proud of the surface. marks: {"letter",
    "cap": outlines of (x, z) on the end face in cm, "lip": ((y, z) at the front, (y, z) at the back, width) of a line along both sides of the muzzle}."""
    import bmesh
    from mathutils import Vector
    from mathutils.geometry import tessellate_polygon
    letters = bm.faces.layers.int.new("letter")
    for face, letter in zip(bm.faces, p.queue):
        face[letters] = ord(letter)
    end = list(bm.faces)[-1]
    y, colour = end.verts[0].co.y, end[letters]
    edge = list(end.verts)
    outlines = [[Vector((x * CM, y, z * CM)) for x, z in outline] for outline in marks["cap"]]
    bm.faces.remove(end)
    holes = [[bm.verts.new(q) for q in outline] for outline in outlines]

    def fill(loops, letter):
        verts = [v for loop in loops for v in loop]
        for triangle in tessellate_polygon([[v.co for v in loop] for loop in loops]):
            face = bm.faces.new([verts[i] for i in triangle])
            face[letters] = letter
            face.normal_update()
            if face.normal.y > 0:
                face.normal_flip()

    fill([edge, *holes], colour)
    for hole in holes:
        fill([hole], ord(marks["letter"]))
    (y0, z0), (y1, z1), width = marks["lip"]
    normal = Vector((0, z0 - z1, y1 - y0)).normalized()
    low, high = Vector((0, y0, z0 - width / 2)) * CM, Vector((0, y0, z0 + width / 2)) * CM
    for at in (low, high):
        near = [f for f in bm.faces if min(v.co.y for v in f.verts) < y1 * CM and abs(f.normal.y) < 0.9]
        geom = [*near, *{e for f in near for e in f.edges}, *{v for f in near for v in f.verts}]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=at, plane_no=normal, dist=SNAP)
    for face in bm.faces:
        middle = face.calc_center_median()
        if (low - middle).dot(normal) < 0 < (high - middle).dot(normal) and middle.y < y1 * CM and abs(face.normal.y) < 0.9 and abs(face.normal.x) > 0.3:
            face[letters] = ord(marks["letter"])
    _merge_close(bm)
    p.queue = [chr(face[letters]) for face in bm.faces]


def _leg_rings(leg, profile, s, n, p):
    import common
    return [[q * CM for q in common.ring_z(r[0], s * (leg["x"] + (r[4] if len(r) > 4 else 0.0)), leg["y"] + r[1], r[2], r[3], n=n, p=p)] for r in profile]


def _claws(p, bm, leg, letter, s):
    """A split hoof: two claws side by side."""
    import common
    z = leg["profile"][-2][0]
    _, dy, hx, hd = leg["profile"][-1][:4]
    for t in (-0.52, 0.52):
        p.loft(bm, [[q * CM for q in common.ring_z(h, s * leg["x"] + t * hx, leg["y"] + dy - ahead, hx * f, hd * f1, n=6, p=2.4)]
                    for h, f, f1, ahead in ((z * 1.02, 0.42, 0.80, 0.0), (0.0, 0.47, 1.0, 0.6))], [letter], letter * 2)


def _toes(p, bm, leg, letter, s):
    """Three toes at the front of the paw."""
    z, dy, hx, hd = leg["profile"][-2][:4]
    for t in (-0.60, 0.0, 0.60):
        pebble(p, bm, (s * leg["x"] + t * hx, leg["y"] + dy - hd * (0.80 if t else 0.94), z * 0.55), (hx * 0.34, hd * 0.34, z * 0.54), letter, n=5)


def _right_leg(rows):
    """Leg rows drawn plane by plane for the left leg, as the right leg's: its outer planes are the ones across from the left's."""
    return ["".join(row[(3 - j) % 8] for j in range(8)) if len(row) == 8 else row for row in rows]


def _fine_leg(p, d, coat):
    """The legs; d["feet"]: "cloven" (two claws), "hoof" (one, plain) or, left out, a paw with toes."""
    def build(bm, kind, s):
        leg, letter = d[kind], coat[kind][-1][0]
        rows = _right_leg(coat[kind]) if s < 0 and d.get("one_sided_legs") else coat[kind]
        profile, source = more_rings(leg["profile"], () if "hide" in d or _weld(d) else (0, 1, 2))
        feet = d.get("feet", "paw")
        if feet == "cloven":                                               # the last stretch is drawn in between the claws
            z, dy, hx, hd, *_ = profile[-1]
            profile[-1] = (z, dy, hx * 0.72, hd * 0.80)
        p.begin()
        weld = _weld(d).get(kind)
        if weld:                                                           # one skin with the trunk: the first ring is the opening in its side
            p.loft(bm, leg_weld.rings(_trunk_sections(d), leg, weld, profile, s), rows, " " + letter)
        else:
            p.loft(bm, _leg_rings(leg, profile, s, 8, 2.4), [rows[i] for i in source], rows[0][0] + letter)
        if feet == "cloven":
            _claws(p, bm, leg, letter, s)
        elif feet == "paw":
            _toes(p, bm, leg, letter, s)
        paint_stripes(p, bm, d)
    return build


def _plain_leg(p, d, coat):
    def build(bm, kind, s):
        p.begin()
        profile, rows = d[kind]["profile"], coat[kind]
        if "weld" in d:                                                    # its coat is for the welded leg, which has fewer rings: the first row covers the rest
            rows = [rows[0][0]] * (len(profile) - 1 - len(rows)) + [row[0] for row in rows]
        p.loft(bm, _leg_rings(d[kind], profile, s, 6, 2.6), rows, _caps(coat, kind))
    return build


def _fine_face(ctx, p, d, coat):
    """The cheeks, which only the finer build has."""
    if not FINE:
        return
    if d.get("cheeks"):
        make_cheeks(ctx, p, d, row_letters(coat["head"][2], 8)[2])


def _extras(p, d, coat):
    """The parts beside the body, the head, the legs and the tail."""
    def extras(ctx):
        head, neck = d["head"], d["neck"]
        net = d.get("net")                                                # a head with a skin of its own (farm_heads.py): its ears are among its own parts
        tree = net.tree() if net else head_tree(head)
        if "hide" not in d:
            make_neck(ctx, p, neck, coat["neck"])
        if d.get("mane"):
            make_mane(ctx, p, neck, *d["mane"], coat["neck"][0])
        if not net:
            make_ears(ctx, p, d["ears"], coat["ears"], d.get("ear_inner"), d.get("ears_right"), coat.get("ears_right"))
        make_eyes(ctx, p, tree, d["eyes"])
        if d.get("nose"):
            make_nose(ctx, p, head[-1], *d["nose"], out=d.get("nose_out", 0.4), shape=d.get("nose_face", NOSE_FACE), flat=d.get("nose_flat"))
        for fn in d.get("more", ()):
            fn(ctx, p, tree)
        _fine_face(ctx, p, d, coat)
    return extras


def _shapes(p, d, coat):
    tail = _lofted(p, coat, "tail", lambda: round_path(d["tail"]), d.get("tail_ridges", ()))
    plain = _lofted(p, coat, "head", lambda: [points(r) for r in d["head"]])

    def plain_head(bm):
        plain(bm)
        paint_face(p, bm, d)
    if FINE:
        return {"body": _hide(p, d, coat) if "hide" in d else _fine_body(p, d, coat), "head": _fine_head(p, d, coat), "leg": _fine_leg(p, d, coat), "tail": tail}
    return {"body": _hide(p, d, coat) if "hide" in d else _lofted(p, coat, "body", lambda: [points(r) for r in d["body"]]), "head": _fine_head(p, d, coat) if "net" in d else plain_head,
            "leg": _plain_leg(p, d, coat), "tail": tail}


def _leg_metres(g):
    return {"x": g["x"] * CM, "y": g["y"] * CM, "joints": g["joints"], "root": g.get("root", 0), "profile": [tuple(v * CM for v in r) for r in g["profile"]]}


def pet(name, colours, d, coat):
    """A species dict for quadruped_builder from a drawing `d` (body, neck, head: rings; front, hind: {"x", "y", "joints", "profile"} in cm; tail: a path; ears, eyes,
    nose...) and a coat (tables of letters: body, neck, head, front, hind, tail, ears; each with its caps)."""
    p = Painter(colours)
    neck, head = d["neck"], d.get("bones_head", d["head"])          # a redrawn face leaves the bones where they were
    crown, first = as_section(head[1]), d.get("bones_ear", d["ears"][0])[0]
    # the skeleton and the measurements see the neck's root and middle, then the skull (from the ring the ears stand on) to the nose
    line = [tuple(v * CM for v in section[:4]) for section in neck[:2]]
    return {"name": name, "body": [as_section(r) for r in d["body"]], "head": line + [as_section(r) for r in head[1:]],
            "front": _leg_metres(d["front"]), "hind": _leg_metres(d["hind"]), "tail": [(z * CM, y * CM, r * CM) for y, z, r in d["tail"]],
            "ear_x": first[0] * CM, "ear_y": crown[0], "ear_z": crown[1] + crown[3] * 0.8, "shapes": _shapes(p, d, coat),
            "body_bones": ["Hips", "Spine", "Chest", *(["Neck1", "Neck2"] if "hide" in d else [])], "head_bones": ["Head"], "coat": p.next, "head_coat": p.next, "leg_coat": p.next, "tail_coat": p.next,
            "gait_leg": d["gait_leg"] * CM, "even_walk": "hide" in d, "weld": _weld(d), "extras": _extras(p, d, coat),
            "painted_nose": "marks_on_nose" in d, "painted_eyes": bool(d["eyes"].get("inlaid")), "eye_data": (d["head"], d["eyes"])}
