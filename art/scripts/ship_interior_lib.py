"""Small shapes shared by the alien ship's inside pieces (docs/assets/briefs/ship-interior.md): trophies, trophy case and helm consoles."""
from contextlib import contextmanager
from math import cos, sin, radians

import bmesh
import props_lib
from mathutils import Matrix, Vector

from ship_kit import ngon, prism, put, ring_solid, solid


def pol(a, r, z=0.0):
    """The point at azimuth `a` (degrees) and radius `r`."""
    return Vector((r * cos(radians(a)), r * sin(radians(a)), z))


def loft(p, color, rings):
    put(p, solid(rings), color)


def disc(p, color, r, z0, z1, n=12, phase=0.0, at=(0.0, 0.0)):
    put(p, prism([(at[0] + x, at[1] + y) for x, y in ngon(r, n, phase)], z0, z1), color)


def hoop(p, color, r_in, r_out, z0, z1, n=12, phase=0.0, at=(0.0, 0.0)):
    put(p, ring_solid([(r_in, z0), (r_out, z0), (r_out, z1), (r_in, z1)], n, at[0], at[1], 0.0, phase), color)


def tube(p, color, rows):
    """An open surface between rows of points that close on themselves (a cone of light, a crinkled shell)."""
    bm = bmesh.new()
    verts = [[bm.verts.new(q) for q in row] for row in rows]
    n = len(verts[0])
    for a, b in zip(verts, verts[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    put(p, bm, color)


def horn(p, color, pts, widths):
    """A tapered square beam through pts."""
    rings = []
    for i, (q, w) in enumerate(zip(pts, widths)):
        q = Vector(q)
        d = (Vector(pts[min(i + 1, len(pts) - 1)]) - Vector(pts[max(i - 1, 0)])).normalized()
        u = d.orthogonal().normalized()
        side = Vector((-q.y, q.x, 0))
        if side.length > 1e-3:
            u = (side - d * side.dot(d)).normalized()
        v = d.cross(u)
        rings.append([q + u * (w / 2), q + v * (w / 2), q - u * (w / 2), q - v * (w / 2)])
    loft(p, color, rings)


def surface(p, role, pivot=(0, 0, 0), on=None):
    """Everything added inside is a mesh of its own called `role` (a lamp, a screen) for the game to light or draw on. It does not move:
    call unlist() after finish() so it is not offered as a moving part."""
    return p.part(role, pivot=pivot, kind="slide", axis="z", limit=0.001, on=on)


@contextmanager
def turned(p, about, degrees):
    """Everything added inside is tipped `degrees` about the line through `about` along X: built upright, it sits square to a slope."""
    parts = p._cur["parts"] if p._cur is not None else p.parts
    before = {colour: len(bm.verts) for colour, bm in parts.items()}
    try:
        yield
    finally:
        tip = Matrix.Translation(about) @ Matrix.Rotation(radians(degrees), 4, "X") @ Matrix.Translation(-about)
        for colour, bm in parts.items():
            bm.verts.ensure_lookup_table()
            for v in bm.verts[before.get(colour, 0):]:
                v.co = tip @ v.co


def is_surface(role):
    return role.startswith(("Lamp_", "Screen_"))


def unlist(name):
    """Move the lamps and screens of the prop called `name` from its moving parts to its `surfaces`."""
    entry = props_lib.INTERACTIONS[name]
    entry["surfaces"] = sorted(r for r in entry["parts"] if is_surface(r))
    for role in entry["surfaces"]:
        del entry["parts"][role]

