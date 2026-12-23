"""The Greys' handheld slate: a twelve-sided tablet held in both hands, with a bowed screen an engine draws on. Built by
alien_dev_grey.py; sizes and parts are in docs/assets/briefs/alien-devices.md.

Front is -Y (the holder) and the origin is the middle of the screen's surface. L and R (Lamp_L, Lamp_R, Grip_L, Grip_R) are as the
person holding it sees them: L is -X.

Screen_Main has its own material and UVs, not the palette's: u runs 0 to 1 from left to right as the holder sees it and, in the GLB,
v runs 0 at the top to 1 at the bottom, so a picture put on it in glTF stands upright. The UVs cover the screen's bounding box, so
its cut corners cut the picture's corners off.
"""

from math import cos, pi, sin

import bmesh
import bpy
import common
import props_lib
import scifi_kit as kit
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

NAME = "AD_GreySlate_01"
TOP, UPPER, SIDE, LOWER = "alien_grey", "fabric_green", "roof_green", "alien_dark"
FACE, BACK, NOTCH, LIGHT = "shadow", "roof_green", "shadow", "glow_cyan"

# outlines read off the wanted picture, in its pixels, clockwise from the top left
OUTER = ((260, 48), (1020, 48), (1130, 96), (1196, 330), (1176, 560), (1070, 716), (900, 752), (380, 752), (210, 716), (104, 560),
         (84, 330), (150, 96))
INNER = ((272, 82), (1008, 82), (1104, 122), (1152, 334), (1134, 548), (1048, 682), (890, 712), (390, 712), (232, 682), (146, 548),
         (128, 334), (176, 122))
SIDE_COLOURS = (TOP, UPPER, SIDE, SIDE, LOWER, LOWER, LOWER, LOWER, LOWER, SIDE, SIDE, UPPER)
# the screen's right half, from the middle of its top edge to the middle of its bottom edge
SCREEN_HALF = ((640, 122), (870, 128), (1075, 149), (1096, 245), (1108, 410), (1100, 530), (1075, 608), (1050, 645), (1020, 665),
               (870, 680), (640, 685))
SCREEN_HALF_W, SCREEN_HALF_H = 0.18, 0.11
BOW = 0.01
SHELL_Y = {"inner": 0.004, "front": 0.016, "rear": 0.022, "back": 0.034}


def _outline(pixels):
    """(x, z) of the body outline's picture points: 0.44 x 0.28 m."""
    return [((px - 640) / 556 * 0.22, (400 - py) / 352 * 0.14 + 0.0014) for px, py in pixels]


def screen_outline():
    """(x, z) round the screen, 0.36 x 0.22 m, clockwise from the middle of the top edge."""
    right = [((px - 640) / 468 * SCREEN_HALF_W, (403.5 - py) / 281.5 * SCREEN_HALF_H) for px, py in SCREEN_HALF]
    return right + [(-x, z) for x, z in right[-2:0:-1]]


def _offset(outline, by):
    """A clockwise outline moved `by` outward, mitred at its corners."""
    out = []
    for i, here in enumerate(outline):
        before, after = Vector(outline[i - 1]), Vector(outline[(i + 1) % len(outline)])
        a, b = (Vector(here) - before).normalized(), (after - Vector(here)).normalized()
        na, nb = Vector((-a.y, a.x)), Vector((-b.y, b.x))
        mitre = (na + nb) / (1.0 + na.dot(nb))
        out.append(tuple(Vector(here) + mitre * by))
    return out


def _ring(shell, outline, y):
    return [shell.vert((x, y, z)) for x, z in outline]


def _band(shell, a, b, colour):
    """Faces between two rings of equal length."""
    n = len(a)
    for i in range(n):
        shade = colour if isinstance(colour, str) else colour[i]
        shell.face((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]), shade)


def _zip(shell, a, b, colour):
    """Triangles between two rings of different length that run the same way, each step taking the shorter way across."""
    def apart(i, j):
        return (shell.verts[i].xz - shell.verts[j].xz).length

    start = min(range(len(b)), key=lambda j: apart(a[0], b[j]))
    ring_a = a + a[:1]                                          # both closed, b from its point nearest a's first
    ring_b = b[start:] + b[:start + 1]
    i = j = 0
    while i < len(a) or j < len(b):
        if j >= len(b) or (i < len(a) and apart(ring_a[i + 1], ring_b[j]) <= apart(ring_a[i], ring_b[j + 1])):
            shell.face((ring_a[i], ring_a[i + 1], ring_b[j]), colour)
            i += 1
        else:
            shell.face((ring_a[i], ring_b[j + 1], ring_b[j]), colour)
            j += 1


def _notch(shell, front, inner):
    """The top bevel with a small trapezoid sunk into it: corners (x, share of the way from the outer edge to the inner one)."""
    a, b = shell.verts[front[0]], shell.verts[inner[0]]
    corners = ((-0.016, 0.18), (0.016, 0.18), (0.0105, 0.76), (-0.0105, 0.76))
    points = [Vector((x, a.y + (b.y - a.y) * t, a.z + (b.z - a.z) * t)) for x, t in corners]
    mouth = [shell.vert(p) for p in points]
    floor = [shell.vert(p + Vector((0.0, 0.003, 0.0))) for p in points]
    rim = (front[0], front[1], inner[1], inner[0])
    _band(shell, list(rim), mouth, TOP)
    _band(shell, mouth, floor, NOTCH)
    shell.face(floor, NOTCH)


def _body(p):
    """One closed shell: back face, back bevel, edge, broad front bevel, dark face, and the well behind the screen."""
    shell = kit.nat.Shell()
    outer, inner, screen = _outline(OUTER), _outline(INNER), screen_outline()
    back = _ring(shell, inner, SHELL_Y["back"])
    rear = _ring(shell, outer, SHELL_Y["rear"])
    front = _ring(shell, outer, SHELL_Y["front"])
    lip = _ring(shell, inner, SHELL_Y["inner"])
    shell.face(back, BACK)
    _band(shell, back, rear, SIDE_COLOURS)
    _band(shell, rear, front, SIDE_COLOURS)
    for i in range(1, len(front)):
        j = (i + 1) % len(front)
        shell.face((front[i], front[j], lip[j], lip[i]), SIDE_COLOURS[i])
    _notch(shell, front, lip)
    edge = _ring(shell, _offset(screen, 0.0015), 0.0095)
    well = _ring(shell, _offset(screen, -0.004), 0.013)
    _zip(shell, lip, edge, FACE)
    _band(shell, edge, well, FACE)
    shell.face(well, FACE)
    _mirrored(shell)
    shell.commit(p)


def _mirrored(shell):
    """Make the left and right halves the same surface: the left half is cut into triangles, each by its shorter diagonal, and the
    right half is its mirror image. A face across the middle mirrors onto itself and is flat, so it stays as it is."""
    def key(v):
        return (round(v.x, 5), round(v.y, 5), round(v.z, 5))

    at = {key(v): i for i, v in enumerate(shell.verts)}
    other = [at[key(Vector((-v.x, v.y, v.z)))] for v in shell.verts]
    faces = []
    for loop, colour in shell.faces:
        middle = sum(shell.verts[i].x for i in loop) / len(loop)
        if abs(middle) < 1e-5:
            faces.append([loop, colour])
        elif middle < 0:
            parts = [loop]
            if len(loop) == 4:
                a, b, c, d = loop
                short = (shell.verts[a] - shell.verts[c]).length <= (shell.verts[b] - shell.verts[d]).length
                parts = [[a, b, c], [a, c, d]] if short else [[a, b, d], [b, c, d]]
            for part in parts:
                faces.append([part, colour])
                faces.append([[other[i] for i in reversed(part)], colour])
    shell.faces = faces


def _node(coll, parent, name, shell_faces, verts, colour):
    """A mesh of its own under the body."""
    bm = bmesh.new()
    made = [bm.verts.new(v) for v in verts]
    for loop in shell_faces:
        bm.faces.new([made[i] for i in loop])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    obj = common.new_mesh_object(name, bm, coll, colour, flat=True)
    obj.parent = parent
    return obj


def _rim(coll, parent):
    """The glowing edge: a flat band over the screen's edge."""
    screen = screen_outline()
    rows = [(-0.001, 0.0082), (0.0022, 0.0082), (0.0022, 0.0112), (-0.001, 0.0112)]
    n = len(screen)
    verts = [(x, y, z) for by, y in rows for x, z in _offset(screen, by)]
    faces = [(r * n + i, r * n + (i + 1) % n, (r + 1) % 4 * n + (i + 1) % n, (r + 1) % 4 * n + i) for r in range(4) for i in range(n)]
    return _node(coll, parent, "Lamp_Rim", faces, verts, LIGHT)


def _side_lamps(coll, parent, tree, x, z):
    """Two small round lights sunk into the side bevels: Lamp_L at (x, z), and Lamp_R its mirror image."""
    hit, normal, _, _ = tree.ray_cast(Vector((x, -1.0, z)), Vector((0.0, 1.0, 0.0)))
    if normal.y > 0:
        normal = -normal
    u = normal.orthogonal().normalized()
    v = normal.cross(u)
    rows = [(-0.003, 0.0055), (0.0012, 0.0055), (0.0024, 0.0036)]
    n = 8
    verts = [hit + normal * lift + (u * cos(2 * pi * k / n) + v * sin(2 * pi * k / n)) * r for lift, r in rows for k in range(n)]
    faces = [(r * n + k, r * n + (k + 1) % n, (r + 1) * n + (k + 1) % n, (r + 1) * n + k) for r in range(2) for k in range(n)]
    faces += [tuple(range(n)), tuple(range(2 * n, 3 * n))]
    _node(coll, parent, "Lamp_L", faces, verts, LIGHT)
    _node(coll, parent, "Lamp_R", faces, [Vector((-q.x, q.y, q.z)) for q in verts], LIGHT)


def _screen(coll, parent):
    """The bowed screen: rings of the outline drawn in toward its middle, with UVs over its whole surface."""
    outline = screen_outline()
    n = len(outline)
    shares = (1.0, 0.67, 0.34)
    verts = [(x * k, BOW * k * k, z * k) for k in shares for x, z in outline] + [(0.0, 0.0, 0.0)]
    faces = [(r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i) for r in range(2) for i in range(n)]
    faces += [(2 * n + i, 2 * n + (i + 1) % n, 3 * n) for i in range(n)]
    name = common.name_prefix() + "Screen_Main"
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    if mesh.polygons[-1].normal.y > 0:                              # toward the holder
        mesh.flip_normals()
    uv = mesh.uv_layers.new(name="UVMap").data
    for loop in mesh.loops:
        at = mesh.vertices[loop.vertex_index].co
        # Blender's v counts from the bottom; the exporter turns it over, as glTF counts from the top
        uv[loop.index].uv = (0.5 + at.x / (2 * SCREEN_HALF_W), 0.5 + at.z / (2 * SCREEN_HALF_H))
    for face in mesh.polygons:
        face.use_smooth = True
    mesh.materials.append(common.screen_material())
    obj = bpy.data.objects.new(name, mesh)
    obj["screen"] = True                                            # not painted from the palette
    obj.parent = parent
    coll.objects.link(obj)
    return obj


def _grip(coll, parent, name, side):
    """An empty on a lower side edge. In glTF axes its +Y is the way the thumb points (up the edge) and its +Z the way the palm faces
    (in, toward the other hand). The thumb lies on the front face. `side` is -1 for L, 1 for R."""
    palm = Vector((-side, 0.0, 0.087)).normalized()
    thumb = Vector((side * 0.087, 0.0, 1.0)).normalized()
    y_axis = -palm                                                  # Blender -Y is glTF +Z
    frame = Matrix((y_axis.cross(thumb), y_axis, thumb)).transposed().to_4x4()
    frame.translation = (side * 0.2132, 0.019, -0.05)
    empty = bpy.data.objects.new(common.name_prefix() + name, None)
    empty.empty_display_type = "ARROWS"
    empty.empty_display_size = 0.04
    empty["marker"] = True                                          # written into the GLB, unlike the light and slot empties
    coll.objects.link(empty)
    empty.parent = parent
    empty.matrix_local = frame


class Slate(kit.Prop):
    """A Prop whose lamps and screen are nodes of their own that do not move."""

    def finish(self, collection_name=None):
        obj, coll = super().finish(collection_name)
        tree = BVHTree.FromPolygons([v.co.copy() for v in obj.data.vertices], [list(f.vertices) for f in obj.data.polygons])
        _screen(coll, obj)
        _rim(coll, obj)
        _side_lamps(coll, obj, tree, -0.2065, 0.0563)
        for name, side in (("Grip_L", -1), ("Grip_R", 1)):
            _grip(coll, obj, name, side)
        props_lib.INTERACTIONS[self.name] = {"parts": {}, "slots": {}, "surfaces": ["Lamp_L", "Lamp_R", "Lamp_Rim", "Screen_Main"]}
        return obj, coll


def _back_lens(p, length, width, high):
    """The one feature of the back: a raised lens in black, pointed at both ends and the same on the left as on the right."""
    xs = [length * (k / 4 - 0.5) for k in range(5)]
    half = [width / 2 * sin(pi * k / 4) for k in range(5)]
    outline = [(x, -w) for x, w in zip(xs, half)] + [(x, w) for x, w in zip(xs[3:0:-1], half[3:0:-1])]
    rings = [[Vector((x * size, SHELL_Y["back"] + lift, z * size)) for x, z in outline]
             for size, lift in ((1.0, -2.5 * high), (1.0, 0.3 * high), (0.66, high))]
    kit.loft(p, rings, "black", caps=("black", "black"))


def build():
    """The slate."""
    p = Slate(NAME)
    _body(p)
    _back_lens(p, 0.14, 0.05, 0.003)
    return p
