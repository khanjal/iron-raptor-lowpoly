"""The people's eyelids: two bones, eyelid_l and eyelid_r (children of Head), each with a thin cap in the person's own skin and a dark lash line at
its lower edge. The bone names are the dogs'; the closing values are its own (turn CLOSE, no slide), written on the rig for the manifest.

A cap is drawn as it looks shut, lying low over the eye with its outer and upper edges run into the face, and then turned CLOSE degrees about the bone's X
(across the eye) to where it rests: inside the skull, above and behind the eye. Turned by the same angle it comes back over the eye."""

import math

import bpy
from mathutils import Vector

CLOSE = 160.0                  # degrees about the bone's +X that shut the eye; the same on every person
NAMES = {1: "eyelid_l", -1: "eyelid_r"}            # by side (+X is the person's left)
DEPTH = .016                    # m as built: the hinge behind the eye's plane; small, so that the lid stays low under the brow on its way down
LIFT = .0025                    # how far in front of the eye's plane the shut lid lies: just over the open eye's upper line
LINE = .0018                    # the most that line stands in front of the plane (kit_body.calm_eye, nordic_body.eye)
WIDE = 1.3                     # the cap's half width, in half widths of the eye's white
# (share of the half width, of the reach downwards, of the reach upwards, of LIFT): an almond; the two ends lie on the face and take ENDS instead
COLUMNS = ((-1.0, 0, 0, 0), (-.96, .55, .7, .82), (-.55, 1.0, .96, 1.0), (0.0, 1.0, 1.0, 1.0), (.55, 1.0, .96, 1.0), (.96, .55, .7, .82), (1.0, 0, 0, 0))
LASH = .0022                    # m: the strip along the lower edge that is the lash line
ENDS = (-1.0, -.5, 0.0, .5, 1.0)             # the rows of the two ends, spread evenly so that no point lies in line with its neighbors
SINK = .0002                    # m: how far an edge of the lid goes under the face
BEHIND = .002                   # m: how far behind the face and the eye's plane the wall under the lower edge ends
STEM = .015                    # the bone's length


def mirrored(v):
    return Vector((-v.x, v.y, v.z))


def _back(v, across, way, up):
    """A point from the hinge, shut, from where it rests."""
    along, ahead, above = v.dot(across), v.dot(way), v.dot(up)
    a, r = math.atan2(above, ahead) - math.radians(CLOSE), math.hypot(ahead, above)
    return across * along + (way * math.cos(a) + up * math.sin(a)) * r


def facing(hit, x, z, y):
    """The way the face looks at (x, z), where it lies at about y."""
    d = .001
    return Vector(((hit(x + d, z, y) - hit(x - d, z, y)) / (2 * d), -1.0, (hit(x, z + d, y) - hit(x, z - d, y)) / (2 * d))).normalized()


class _Shut:
    """One lid as it looks shut, over an eye, and where its points lie at rest, turned open about its hinge."""

    def __init__(self, at, way, across, wide, high, hit):
        self.at, self.way, self.across, self.wide, self.high, self.hit = at, way, across, wide, high, hit
        self.up = way.cross(across)
        self.hinge = at - way * DEPTH

    def point(self, share, rise, lift):
        """A point of the shut lid: lift in front of the eye's plane, or on the face if that is none."""
        p = self.at + self.across * (share * self.wide * WIDE) + self.up * rise
        return p + self.way * lift if lift else self.on_face(p)

    def on_face(self, p):
        """p taken back to the face along the way the eye looks, so that it stays where it is across and up: moved straight back instead, the ends
        of a lid on a leaning eye would fold under it and show their backs."""
        q = p
        for _ in range(8):
            q = q + self.way * ((self.hit(q.x, q.z, q.y) + SINK - q.y) / self.way.y)
        return q

    def turn(self, v):
        """A direction as it is at rest, from how it is when the eye is shut."""
        along, ahead, above = v.dot(self.across), v.dot(self.way), v.dot(self.up)
        a, r = math.atan2(above, ahead) + math.radians(CLOSE), math.hypot(ahead, above)
        return self.across * along + (self.way * math.cos(a) + self.up * math.sin(a)) * r

    def opened(self, p):
        return self.hinge + self.turn(p - self.hinge)

    def lit(self, corners):
        """The normal at rest of a face of the shut lid: the face's under its middle, so that shut it is shaded as the skin round it."""
        middle = sum((self.hinge + _back(c - self.hinge, self.across, self.way, self.up) for c in corners), Vector()) / len(corners)
        return self.turn(facing(self.hit, middle.x, middle.z, middle.y))

    def column(self, share, down, upward, lift):
        """The points of one column of the cap, at rest, from the lower edge up."""
        if abs(share) >= 1.0:
            return [self.opened(self.point(share, .35 * self.high * end, 0.0)) for end in ENDS]
        low = -self.high * down
        rows = ((low, lift), (low + LASH, lift), (low * .3, lift), (self.high * upward * .92, lift), (self.high * upward, 0.0))
        return [self.opened(self.point(share, rise, LIFT * part)) for rise, part in rows]

    def under(self, share, down):
        """The foot of the wall under the lower edge, which closes the gap to the face so that no eye shows from below or from the side."""
        rise = -self.high * (.35 if abs(share) >= 1.0 else down)
        p = self.point(share, rise, 0.0)
        return self.opened(p - self.way * (max(0.0, (p - self.at).dot(self.way)) + BEHIND))


def add(figure, left, right, colours):
    """Draw both lids, open, on the figure's Skin and note their bones. left, right: each eye as (middle on its plane, the way that plane looks, the way
    across it towards +X, half width of the white, half height to cover, the face: hit(x, z, fallback)). colours: (skin, lash line).
    The two are exact mirrors of one another, on the mean of the two eyes' ways and whichever plane stands further forward."""
    at, way, across, wide, high, hit = left
    way = (way.normalized() + mirrored(right[1].normalized())).normalized()
    across = (across - way * across.dot(way)).normalized()
    lid = _Shut(Vector((at.x, min(at.y, right[0].y), at.z)), way, across, wide, high, hit)

    drawn = ([lid.column(*c) for c in COLUMNS], [lid.under(share, down) for share, down, _up, _part in COLUMNS], lid.turn(-lid.up), lid.turn(way))
    figure.lids[NAMES[1]] = (lid.hinge, way, across)
    _side(figure.s, NAMES[1], drawn, 1, colours, lid.lit)
    figure.lids[NAMES[-1]] = (mirrored(lid.hinge), mirrored(way), -mirrored(across))       # towards +X on both sides, so that one sense shuts both
    columns, wall, below, ahead = drawn
    other = ([[mirrored(p) for p in c] for c in columns], [mirrored(p) for p in wall], mirrored(below), mirrored(ahead))
    _side(figure.s, NAMES[-1], other, -1, colours, lid.lit)


def _side(s, name, drawn, sgn, colours, lit):
    """One eye's lid: its cap and the wall under it. drawn: (the cap's columns, the wall's foot, the way the wall looks, the way the cap looks)."""
    columns, feet, below, ahead = drawn
    _cap(s, name, columns, ahead, sgn, colours, lit)
    _wall(s, name, (feet, [c[0] for c in columns]), below, sgn, colours[0], lit)


def _cap(s, name, points, ahead, sgn, colours, lit):
    """One lid's faces, columns of points joined. Shut, every one is seen from in front, the steep ones at the two ends too: ahead is that way as the
    lid lies open."""
    s.part()
    grid = [[s.vert(p, name) for p in column] for column in points]
    for left, right in zip(grid, grid[1:]):
        for row in range(len(left) - 1):
            face = (left[row], right[row], right[row + 1], left[row + 1])
            s.face(face if sgn > 0 else face[::-1], colours[1] if row == 0 else colours[0])      # mirrored, so wound the other way round
            s.aims[len(s.faces) - 1] = ahead
            corners = [s.verts[i] for i in face]
            s.normals[len(s.faces) - 1] = lit(corners) if sgn > 0 else mirrored(lit([mirrored(p) for p in corners]))


def _wall(s, name, rows, below, sgn, skin, lit):
    """The wall from a lid's lower edge back into the head: rows (its foot, the edge), both as they lie open."""
    feet, edge = ([s.vert(p, name) for p in row] for row in rows)
    for at in range(len(edge) - 1):
        face = (feet[at], feet[at + 1], edge[at + 1], edge[at])
        s.face(face if sgn > 0 else face[::-1], skin)
        s.aims[len(s.faces) - 1] = below
        corners = [s.verts[i] for i in face]
        s.normals[len(s.faces) - 1] = lit(corners) if sgn > 0 else mirrored(lit([mirrored(p) for p in corners]))


def rim(figure, outline, plane, lift, hit, colour, bone):
    """The skin above or below an open eye, as a plate that runs into the face: outline is (x, z) round it, the two ends first and last of the four
    along the eye, then the two outer corners. The edge along the eye stands lift in front of the eye's plane; the ends and the outer edge lie on the
    face, so there is no rim or side wall round the eye. plane(x): the eye's plane; hit(x, z, fallback): the face."""
    on_face = (0, 3, 4, 5)
    front = [Vector((x, hit(x, z, plane(x)) - .0002 if i in on_face else plane(x) - lift, z)) for i, (x, z) in enumerate(outline)]
    back = [p + Vector((0, .010, 0)) for p in front]
    n = len(front)
    caps = [(0, 1, 5), (1, 2, 4, 5), (2, 3, 4)]
    faces = caps + [tuple(n + i for i in face[::-1]) for face in caps] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    start = len(figure.s.faces)
    figure.s.solid(front + back, faces, colour, bone)
    for at, cap in enumerate(caps):
        middle = sum((front[i] for i in cap), Vector()) / len(cap)
        figure.s.normals[start + at] = facing(hit, middle.x, middle.z, middle.y)


def bones(rig, lids, grow):
    """The lids' bones under the head of the rig, for a head grown by grow about (0, 0, 1.56); a second mesh on the same rig finds them made."""
    pivot = Vector((0.0, 0.0, 1.56))
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    for name, (hinge, way, across) in sorted(lids.items()):
        bone = rig.data.edit_bones.get(name) or rig.data.edit_bones.new(name)
        bone.head = pivot + (hinge - pivot) * grow
        bone.tail = bone.head + way * STEM
        bone.align_roll(across.cross(way))
        bone.parent = rig.data.edit_bones["Head"]
    bpy.ops.object.mode_set(mode="OBJECT")
    rig["eyelid_turn"], rig["eyelid_shift"] = CLOSE, 0.0        # how a person's lids shut (common._eyelids)
