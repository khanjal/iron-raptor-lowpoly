"""The naked forms of the Grey's variations (grey_cast.py): a head from a table of slanted rings with a mouth that is a real slit, eyes set in lids,
a neck, the trunk, limbs, long hands and bare feet, all on the shared person skeleton (humanoid_rig.py) and drawn with fresh_people.Body and
fresh_mesh.Skin. A form is a dict of tables (grey_cast.FORMS); nothing here knows who it draws.

Coordinates are the rig's: faces -Y, +X its left, Z up, metres before the rig's scale."""

import math

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import fresh_people
import kit_hands
from fresh_mesh import blend, ellipse
from fresh_people import HEAD, SIDES, X, Y, Z

FRONT = (0, 14, 32, 52, 71, 90)                  # the columns of a head from the middle of the face to the side, in degrees
BACK = (118, 148, 180)                           # and on to the back
COLUMNS = (*FRONT, *BACK)
NECK_STOPS = [(1.46, "spine_03"), (1.53, "neck_01"), (1.60, HEAD)]
EYE_POINTS = 12


def table_at(rows, value):
    """The row of a table (sorted by its first number) at `value`, between its rows; held at the ends."""
    rows = sorted(rows)
    if value <= rows[0][0]:
        return rows[0][1:]
    for a, b in zip(rows, rows[1:]):
        if value <= b[0]:
            t = (value - a[0]) / (b[0] - a[0])
            return tuple(p + (q - p) * t for p, q in zip(a[1:], b[1:]))
    return rows[-1][1:]


def power(value, e):
    return math.copysign(abs(value) ** e, value)


# ------------------------------------------------------------------------------------------------ the head
def head_half(row, place):
    """The nine points of one ring of a head, front to back, on the +x side. row: (z at the front, z at the back, front y, back y, half width, y of the
    widest place, squareness, how far a nose stands out here, its half width); place: (y, z, size) of the chin."""
    zf, zb, front, back, w, wide, square, nose, nose_w = row
    y0, z0, size = place
    e = 2.0 / square
    out = []
    for k, angle in enumerate(COLUMNS):
        a = math.radians(angle)
        x = w * power(math.sin(a), e) if angle < 180 else 0.0
        y = wide + ((front if angle <= 90 else back) - wide) * abs(math.cos(a)) ** e
        z = zf + (zb - zf) * (y - front) / (back - front)
        if nose and k < 2:
            y -= nose * (1.0, .42)[k]
            x = nose_w if k == 1 else x
        out.append(Vector((x * size, y * size + y0, z * size + z0)))
    return out


def mouth_rows(half, wide, gap, depth, curve):
    """Three rings in place of the one at the mouth: lower lip, the slit's bottom, upper lip. They part over the columns before number `wide` and are one
    point from there on, so the lower lip can be drawn down to open the mouth. curve: how far the corners rise."""
    low, mid, high = [], [], []
    for k, p in enumerate(half):
        lift = curve * min(1.0, k / wide) ** 2 if k <= wide else curve * max(0.0, 1.0 - (k - wide) / 3)
        at = p + Vector((0, 0, lift))
        open_here = k < wide
        low.append(at - Vector((0, 0, gap)) if open_here else at)
        mid.append(at + Vector((0, depth, 0)) if open_here else at)
        high.append(at + Vector((0, 0, gap)) if open_here else at)
    return [low, mid, high]


def both(half):
    """A closed ring from its +x half."""
    return [Vector(p) for p in half] + [Vector((-p.x, p.y, p.z)) for p in half[-2:0:-1]]


def grid(skin, rings, colour, weights):
    """Rings joined like Skin.loft, but points that fall together are one and the faces that vanish are left out. colour(middle, band). Returns the first
    face's number."""
    first = len(skin.faces)
    skin.part()
    seen, rows = {}, []
    for ring in rings:
        ids = []
        for p in ring:
            key = tuple(round(c, 5) for c in p)
            if key not in seen:
                seen[key] = skin.vert(p, weights(p) if callable(weights) else weights)
            ids.append(seen[key])
        rows.append(ids)
    n = len(rows[0])
    for band, (a, b) in enumerate(zip(rows, rows[1:])):
        for s in range(n):
            t = (s + 1) % n
            face = list(dict.fromkeys((a[s], a[t], b[t], b[s])))
            if len(face) > 2:
                middle = sum((skin.verts[i] for i in face), Vector()) / len(face)
                skin.face(face, colour(middle, band))
    for ids in (rows[0], rows[-1][::-1]):
        face = list(dict.fromkeys(ids))
        if len(face) > 2:
            skin.face(face, colour(sum((skin.verts[i] for i in face), Vector()) / len(face), 0 if ids is rows[0] else len(rows)))
    skin.split_mirrored(first)
    return first


class Head:
    """The head of a form: its skin, then the lines painted into it, then the eyes that lie on it."""

    def __init__(self, body, form, colours):
        self.body, self.skin, self.form, self.look, self.colours = body, body.s, form["head"], form["eyes"], colours
        spec = self.form
        place = spec["place"]
        self.place = place
        rings, slit = [], set()
        for row in spec["rows"]:
            half = head_half(row, place)
            if row is spec["rows"][spec["mouth"]["row"]]:
                m = spec["mouth"]
                slit = {len(rings), len(rings) + 1}
                rings += mouth_rows(half, m.get("wide", 3), m.get("gap", .0022), m.get("depth", .008), m.get("curve", 0.0))
            else:
                rings.append(half)
        top = rings[-1]
        middle = sum((both(top)), Vector()) / len(both(top))
        rings.append([Vector((0, middle.y, middle.z + spec.get("crown", .012)))] * len(top))
        crown = spec.get("crown_from", 1e9)

        def colour(c, band):
            if band in slit:
                return "black"
            return colours["crown"] if c.z > crown + place[1] else colours["skin"]
        self.first = grid(self.skin, [both(r) for r in rings], colour, HEAD)
        self.last = len(self.skin.faces)
        self.tree = BVHTree.FromPolygons(self.skin.verts, self.skin.faces[self.first:])

    def at(self, yaw, z):
        """The point of the head `yaw` degrees round from the middle of the face at height z above the chin."""
        a = math.radians(yaw)
        way = Vector((math.sin(a), -math.cos(a), 0))
        centre = Vector((0, self.place[0] + self.form.get("axis", 0.0), self.place[1] + z))
        return self.tree.ray_cast(centre + way, -way)[0]

    def line(self, points, thick, colour="shade", side=True, axes=(0, 2)):
        """A crease painted into the skin: a line through points (x, z above the chin), or (y, z) with axes (1, 2), `thick` at its middle and thin at its
        ends; side mirrors it."""
        z0 = self.place[1]
        pts = [Vector((p[0] + (self.place[0] if axes[0] == 1 else 0.0), p[1] + z0)) for p in points]
        n = len(pts) - 1
        where = (lambda sgn: lambda c: c.y < self.place[0] + self.form.get("axis", 0.0) + .02) if axes[0] == 0 else (lambda sgn: lambda c: c.x * sgn > 0)
        for sgn in (1, -1) if side else (1,):
            for k, (a, b) in enumerate(zip(pts, pts[1:])):
                along = (b - a).normalized()
                off = Vector((-along.y, along.x))
                wa, wb = (thick * max(.12, math.sin(math.pi * q / n)) for q in (k, k + 1))
                quad = [a - off * wa, b - off * wb, b + off * wb, a + off * wa]
                turn = sgn if axes[0] == 0 else 1
                self.skin.inlay(self.first, [(q.x * turn, q.y) for q in quad], self.colours.get(colour, colour), where(sgn), axes)
                self._only_head()

    def spot(self, centre, radii, colour, axes=(1, 2), turn=0.0):
        """A blotch in the skin: a six-cornered patch, on both sides."""
        cy, cz = centre[0] + (self.place[0] if axes[0] == 1 else 0.0), centre[1] + self.place[1]
        for sgn in (1, -1):
            pts = []
            for k in range(6):
                a = math.radians(60 * k + turn)
                r = 1.0 if k % 2 else .78
                pts.append(((cy + radii[0] * r * math.cos(a)) * (sgn if axes[0] == 0 else 1), cz + radii[1] * r * math.sin(a)))
            self.skin.inlay(self.first, pts, self.colours.get(colour, colour), (lambda s: lambda c: c.x * s > 0)(sgn), axes)
            self._only_head()

    def _only_head(self):
        span, *rest = self.skin.inlays[-1]
        self.skin.inlays[-1] = (range(span.start, self.last), *rest)

    # -------------------------------------------------------------------------------------------- the eyes
    def frame(self, spec):
        """The middle of an eye, its outward, upward and forward directions, and the smooth bulge of the head under it as fn(across, up) -> height."""
        w, h = spec["size"]
        middle = self.at(spec["yaw"], spec["z"])
        turn = math.degrees(w / max(.05, (middle - Vector((0, self.place[0], middle.z))).length)) * .6
        rise = h * .7
        across = (self.at(spec["yaw"] + turn, spec["z"]) - self.at(spec["yaw"] - turn, spec["z"])).normalized()
        up = (self.at(spec["yaw"], spec["z"] + rise) - self.at(spec["yaw"], spec["z"] - rise)).normalized()
        out = across.cross(up).normalized()
        out = out if out.y < 0 or out.x > 0 else -out
        up = out.cross(across).normalized()
        up = up if up.z > 0 else -up
        rows, depth = [], []
        for i in range(-4, 5):
            for j in range(-4, 5):
                u, v = i * .3 * w, j * .3 * h
                found = self.tree.ray_cast(middle + across * u + up * v + out * .3, -out)[0]
                if found is not None and abs((found - middle).dot(out)) < .12:
                    rows.append((1, u, v, u * u, v * v, u * v))
                    depth.append((found - middle).dot(out))
        fit = np.linalg.lstsq(np.array(rows), np.array(depth), rcond=None)[0]

        def bulge(u, v):
            return float(np.dot(fit, (1, u, v, u * u, v * v, u * v)))
        return middle, across, up, out, bulge

    def outline(self, spec):
        """The rim of an eye in units of its half size: a drop, fuller at the inner end when `drop` is above 0, its top cut down to `lid`."""
        pts = []
        for k in range(EYE_POINTS):
            a = 2 * math.pi * k / EYE_POINTS                          # (number 3 is the middle of the upper lid)
            u, v = math.cos(a), math.sin(a)
            v = power(v, spec.get("point", 1.25)) * (1.0 if v > 0 else spec.get("under", .85)) * (1.0 - spec.get("drop", .25) * u)
            pts.append((u, min(v, spec.get("lid", 9.0) + spec.get("lid_slope", 0.0) * u)))
        return pts

    def eyes(self):
        spec = self.look
        w, h = spec["size"]
        middle, across, up, out, bulge = self.frame(spec)
        tilt = math.radians(spec["tilt"])
        ct, st = math.cos(tilt), math.sin(tilt)
        rim = self.outline(spec)

        def point(u, v, off):
            a, b = u * w * ct - v * h * st, u * w * st + v * h * ct
            return middle + across * a + up * b + out * (bulge(a, b) + off)
        full = spec.get("full", .020)
        heavy = spec.get("heavy", .010)

        def on_skin(p):                                                # the lid's outer edge runs just under the real facets, so that it meets them in one clean line
            hit = self.tree.ray_cast(p + out * .2, -out)[0]
            return (hit if hit is not None and (hit - p).length < .06 else p) + out * .0008
        layers = [
            [on_skin(point(u * 1.26 + .02, v * 1.34 + (.10 if v > 0 else -.04), 0)) for u, v in rim],
            [point(u * 1.07, v * 1.08, (heavy if v > .05 else heavy * .45)) for u, v in rim],
            [point(u, v, .0015) for u, v in rim],
            [point(u * .64, v * .64, full * .72) for u, v in rim],
        ]
        points = [p for layer in layers for p in layer]
        points.append(point(0, .0, full))
        n = EYE_POINTS
        faces, colours = [], []
        for band in range(3):
            for k in range(n):
                t = (k + 1) % n
                faces.append((band * n + k, band * n + t, (band + 1) * n + t, (band + 1) * n + k))
                low = rim[k][1] + rim[t][1] < -.55
                colours.append((self.colours["skin"], self.colours["lid"], self.colours["sheen"] if low else "black")[band])
        for k in range(n):
            faces.append((3 * n + k, 3 * n + (k + 1) % n, 4 * n))
            colours.append("black")
        ball = BVHTree.FromPolygons(points, faces[2 * n:])
        near, far = spec.get("gleam", (.68, .88))
        glint = []
        for k, slim in ((2, .45), (3, 1.0), (4, .45)):                 # one short gleam under the upper lid, on the eye's own facets, thin at its ends
            for r in ((near + far) / 2 - (far - near) / 2 * slim, (near + far) / 2 + (far - near) / 2 * slim):
                p = point(rim[k][0] * r, rim[k][1] * r, 0)
                hit = ball.ray_cast(p + out * .2, -out)[0]
                glint.append((hit if hit is not None else p + out * full) + out * .0024)
        for sgn in (1, -1):
            flip = (lambda s: lambda p: Vector((p.x * s, p.y, p.z)))(sgn)
            self.skin.part()
            ids = [self.skin.vert(flip(p), HEAD) for p in points]
            start = len(self.skin.faces)
            for f, c in zip(faces, colours):
                self.skin.face([ids[i] for i in f], c)
            self.skin.aim(start, (sgn * out.x, out.y, out.z))
            side = "L" if sgn > 0 else "R"
            self.body.eyes[side] = (flip((glint[2] + glint[3]) / 2), flip(out) * .5)
            self.skin.part()
            ids = [self.skin.vert(flip(p), f"Eye_{side}") for p in glint]
            start = len(self.skin.faces)
            for k in (0, 2):
                self.skin.face([ids[k], ids[k + 1], ids[k + 3], ids[k + 2]], spec.get("gleam_colour", "paint_white"))
            self.skin.aim(start, (sgn * out.x, out.y, out.z))


# ------------------------------------------------------------------------------------------------ neck, limbs, hands, feet
def neck(skin, rows, colour, n=6, folds=None):
    """rows: (z, y, half width, half depth) from inside the chest to inside the skull."""
    skin.loft([ellipse((0, y, z), rx, ry, n, X, Y) for z, y, rx, ry in rows],
              lambda band, _s: folds if folds and band % 2 else colour, lambda p, _i: blend(p.z, NECK_STOPS))


def digit(skin, stations, colour, tip=None, sides=5):
    """A finger or thumb: stations (centre, radius, weights) from inside the palm to the tip."""
    skin.part()
    rows = []
    for k, (centre, r, weight) in enumerate(stations):
        along = (stations[min(k + 1, len(stations) - 1)][0] - stations[max(k - 1, 0)][0]).normalized()
        across = along.cross(Vector(Z)).normalized()
        up = across.cross(along).normalized()
        rows.append([skin.vert(p, weight) for p in ellipse(centre, r, r * .92, sides, across, up)])
    for band, (low, high) in enumerate(zip(rows, rows[1:])):
        for k in range(sides):
            t = (k + 1) % sides
            skin.face((low[k], low[t], high[t], high[k]), tip if tip and band >= len(rows) - 3 else colour)
    skin.face(rows[0], colour)
    skin.face(rows[-1][::-1], tip or colour)


def finger(skin, name, side, sgn, spec, colour, tip, sides=5):
    """One long finger. spec: (y at the knuckle, reach from the knuckle, half thickness, splay at the tip)."""
    y, reach, r, splay = spec
    points, bones = kit_hands.joints(name, sgn)
    x1, x2, x3 = (abs(p.x) for p in points[:3])
    end = x1 + reach
    droop = lambda x: -.10 * max(0.0, x - x1) - .55 * max(0.0, x - x2) ** 2 / .2
    at = lambda x: Vector((sgn * x, y + splay * max(0.0, x - x1) / reach, 1.441 + droop(x)))
    hand = f"hand_{side}"
    stations = [(at(x1 - .022), r * .62, {hand: 1.0}), (at(x1), r * 1.10, {hand: .5, bones[0]: .5}),
                (at(x2), r * .98, {bones[0]: .5, bones[1]: .5}), (at(x3), r * .84, {bones[1]: .5, bones[2]: .5}),
                (at(end - .024), r * 1.02, {bones[2]: 1.0}), (at(end), r * .52, {bones[2]: 1.0})]
    digit(skin, stations, colour, tip, sides)


def hands(skin, form, colour, tip=None):
    """Both hands: a palm that widens from the wrist to a row of knuckles, three or four long fingers and a thumb that grows out of its ball."""
    spec = form["hand"]
    wrist_y, wrist_z = form["arm"][-1][1:]
    fingers = spec["fingers"]
    names = ("index", "middle", "ring", "pinky") if len(fingers) == 4 else ("index", "middle", "ring")
    lo, hi = fingers[0][0] - fingers[0][2] * 1.15, fingers[-1][0] + fingers[-1][2] * 1.15
    thick = fingers[0][2]
    mid, half = (lo + hi) / 2, (hi - lo) / 2
    for side, sgn in SIDES:
        hand = f"hand_{side}"
        rows = [(.722, .066, wrist_y, wrist_z), (.800, .3 * .065 + .7 * mid, half * .92, thick * 1.55),
                (.846, mid, half, thick * 1.25), (.872, mid, half * .90, thick * .75)]
        skin.loft([ellipse((sgn * x, y, 1.441), ry, rz, 6, Y, Z, power=.75, turn=0) for x, y, ry, rz in rows], colour,
                  lambda p, _i: blend(abs(p.x), [(.725, f"lowerarm_{side}"), (.752, hand)]))
        for name, one in zip(names, fingers):
            finger(skin, name, side, sgn, one, colour, tip, 4)
        points, bones = kit_hands.joints("thumb", sgn)
        reach = spec.get("thumb", 1.0)
        end = points[2] + (points[3] - points[2]) * reach
        root = Vector((sgn * .782, lo + thick * 2.6, 1.438))
        r = thick * 1.05
        ball = Vector((sgn * .806, lo + thick * .35, 1.424))
        stations = [(root, r * 1.15, {hand: 1.0}), (ball, r * 1.42, {hand: .5, bones[0]: .5}), (points[2], r * .98, {bones[1]: 1.0}),
                    (points[2].lerp(end, .72), r * 1.02, {bones[2]: 1.0}), (end, r * .5, {bones[2]: 1.0})]
        digit(skin, stations, colour, tip, 4)


def arm_table(form, ease=0.0, end=None):
    """The rings of an arm, (x, y, z, half depth, half height), with a shoulder that grows out of the chest; `end` cuts it short of the wrist."""
    s, rest = form["arm"][0], form["arm"][1:]
    ry, rz = s[1:]
    table = [(.055, .024, 1.430, ry * 1.00, rz * 1.20), (.130, .046, 1.420, ry * 1.16, rz * 1.75), (.190, .062, 1.434, ry * 1.12, rz * 1.32), (.245, .067, 1.440, ry * .98, rz * .98),
             *((x, .067, 1.441, a, b) for x, a, b in rest if x != .30)]
    if end:
        table = [row for row in table if row[0] < end - .01] + [(end, *table_at(table, end))]
    return [(x, y, z, a + ease, b + ease) for x, y, z, a, b in table]


def arm_weights(side):
    stops = [(.10, "spine_03"), (.235, f"upperarm_{side}"), (.425, f"upperarm_{side}"), (.51, f"lowerarm_{side}")]
    return lambda p, _i=0: blend(abs(p.x), stops)


def arms(skin, table, colour):
    """Both arms from arm_table's rings; colour: a name, or fn(band, side)."""
    for side, sgn in SIDES:
        skin.loft([ellipse((sgn * x, y, z), ry, rz, 7, Y, Z) for x, y, z, ry, rz in table], colour, arm_weights(side))


def foot_bones(side):
    return lambda p, _i=0: blend(-p.y, [(.085, f"foot_{side}"), (.135, f"ball_{side}")])


def bare_feet(skin, form, colour):
    """A long bare foot: heel, instep and two or three round toes with a dark cleft between."""
    spec = form["foot"]
    size, toes = spec.get("size", 1.0), spec["toes"]
    for side, sgn in SIDES:
        cx = sgn * .092
        rows = [(.078, .024, .052), (.040, .036, .100), (-.030, .044, .078), (-.100, .056, .044)]
        rings = [[Vector((cx + x * size, y, z)) for x, z in ((-w, 0), (-w * .96, h * .45), (-w * .55, h * .92), (0, h), (w * .55, h * .92), (w * .96, h * .45), (w, 0))]
                 for y, w, h in rows]
        skin.loft(rings, colour, foot_bones(side))
        for off, reach, r in toes:
            toe = [ellipse((cx + sgn * off * k * size, y, z), q * size, z, 5, X, Z, turn=.25)
                   for y, z, q, k in ((-.070, .022, r * .9, .9), (-.096 - reach, .018, r, 1.35), (-.112 - reach, .010, r * .5, 1.42))]
            skin.loft(toe, colour, foot_bones(side))


def bare(form, colours):
    """The whole naked form; returns (fresh_people.Body, {part of the body: its faces' numbers})."""
    body = fresh_people.Body()
    s, parts = body.s, {}

    def done(name, start):
        parts.setdefault(name, set()).update(range(start, len(s.faces)))
    start = len(s.faces)
    head = Head(body, form, colours)
    for draw in form["head"].get("lines", ()):
        head.line(**draw)
    for draw in form["head"].get("spots", ()):
        head.spot(**draw)
    head.eyes()
    done("head", start)
    start = len(s.faces)
    neck(s, form["neck"], colours["skin"])
    done("neck", start)
    start = len(s.faces)
    body.bare_body([(*row, colours["skin"]) for row in form["torso"]], form["leg"], colours["skin"])
    if "belly" in form:
        s.inlay(start, form["belly"], colours.get("belly", colours["skin"]), lambda c: c.y < -.02)
    for i in range(start, len(s.faces)):
        z = sum(s.verts[v].z for v in s.faces[i]) / len(s.faces[i])
        parts.setdefault("trunk" if z > .93 else "thighs" if z > .52 else "shins", set()).add(i)
    start = len(s.faces)
    arms(s, arm_table(form), colours["skin"])
    for i in range(start, len(s.faces)):
        x = sum(abs(s.verts[v].x) for v in s.faces[i]) / len(s.faces[i])
        parts.setdefault("arms" if x < .52 else "forearms", set()).add(i)
    start = len(s.faces)
    hands(s, form, colours["skin"], colours.get("tips"))
    done("hands", start)
    start = len(s.faces)
    bare_feet(s, form, colours["skin"])
    done("feet", start)
    return body, parts, head
