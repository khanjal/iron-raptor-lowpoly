"""Small shapes shared by the alien ship's inside pieces (docs/assets/briefs/ship-interior.md): trophies, trophy case and helm consoles."""
from math import cos, sin, radians

import bmesh
from mathutils import Vector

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
