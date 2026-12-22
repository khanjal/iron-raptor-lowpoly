"""Legs that grow out of the trunk: one continuous skin instead of a closed tube pushed into the body (the farm animals; species_farm.py, species.py's cow).

The side of the trunk is left open over the haunch and over the shoulder (two stretches between the trunk's sections, two of its planes high), and the eight points
round that opening are the leg's first ring. So the hip's outline runs down into the thigh with no step or shelf, the thigh's upper edge is the flank itself,
and no two surfaces cross: there is nothing to make a chip, a slit or a fin at rest or in a walk.

A drawing opts in with "weld": {"front": {...}, "hind": {...}}; one without it is built as before. For each pair of legs:

    at      the trunk section the opening starts at (it spans the two stretches after it)
    rings   the rings between the opening and the leg's own profile: (z, dy, half x, half y, dx, slope x, slope y): a profile ring that may lean, `slope x` cm higher
            on its outer side and `slope y` cm higher at its rear (a thigh is cut square to the femur, not level)
    start   the first ring of the leg's profile that is used after them
    pull    how much of the leg's motion each point of the opening takes, in the order of ORDER (the skin of the flank is drawn along by the leg)
    blend   the same for each of `rings` (the rest follow the leg's bones alone)
    swell   how far (cm) the muscle stands out half way between the opening and the first of `rings`: one more ring there, rounded on its outer side

The points of a ring, and of the opening, go round the leg: ORDER.
"""

ORDER = ("outer", "outer rear", "rear", "inner rear", "inner", "inner front", "front", "outer front")
CM = 0.01
SAME = 1e-5                                # metres: two points no further apart are one
SWELL = (1.0, 0.8, 0.3, 0.0, 0.0, 0.0, 0.2, 0.8)              # how much of the swelling each point of ORDER takes
TOP, SIDE, LOW = 3, 4, 5                  # the opening's points on a trunk section (of its twelve; j's twin on the right is 11 - j): the middle of the side, where it turns under, the belly's edge
PLANES = {1: (TOP, SIDE), -1: (11 - LOW, 11 - SIDE)}          # the two planes (of twelve) left open on the left and on the right
RIM = ((1, TOP), (2, TOP), (2, SIDE), (2, LOW), (1, LOW), (0, LOW), (0, SIDE), (0, TOP))        # ORDER as (section after `at`, point)


_PULL = {"front": (0.1, 0.15, 0.35, 0.45, 0.45, 0.4, 0.3, 0.1), "hind": (0.2, 0.45, 0.5, 0.5, 0.5, 0.55, 0.4, 0.15)}


def spec(front, hind, swell=1.0):
    """A drawing's "weld" from, for each pair of legs, (the trunk section the opening starts at, the rings under it, the profile ring used after them)."""
    return {kind: {"at": at, "start": start, "rings": rings, "pull": _PULL[kind], "blend": (0.85, 1.0), "swell": swell}
            for kind, (at, rings, start) in (("front", front), ("hind", hind))}


def openings(weld):
    """The (stretch, plane) pairs of the trunk that are left open."""
    return {(w["at"] + k, plane) for w in weld.values() for k in (0, 1) for side in PLANES.values() for plane in side}


def _lean(leg, ring):
    """A ring of the left leg, eight points in cm that may lean."""
    import common
    from mathutils import Vector
    z, dy, hx, hy, dx, slope_x, slope_y = (*ring, *[0.0] * (7 - len(ring)))
    return [Vector((leg["x"] + dx + hx * u, leg["y"] + dy + hy * v, z + slope_x * u + slope_y * v)) for u, v in (q.xy for q in common.ring_z(0, 0, 0, 1, 1, n=8, p=2.4))]


def _muscle(rim, ring, swell):
    """The ring half way between the opening and the first ring of the leg, swollen away from the leg's middle."""
    from mathutils import Vector
    middle = sum(ring, Vector()) / len(ring)
    out = []
    for a, b, share in zip(rim, ring, SWELL):
        away = b - middle
        away.z = 0.0
        out.append((a + b) / 2 + away.normalized() * swell * share * CM)
    return out


def rings(sections, leg, weld, profile, s):
    """All the rings of a leg in metres, the opening's first. sections: the trunk's; profile: the leg's rings (its last ones may have been drawn in for the claws)."""
    from mathutils import Vector
    rim = [Vector(sections[weld["at"] + k][j]) for k, j in RIM]
    below = [[q * CM for q in _lean(leg, r)] for r in (*weld["rings"], *profile[weld["start"]:])]
    left = [rim, _muscle(rim, below[0], weld["swell"]), *below]
    return left if s > 0 else [[Vector((-q.x, q.y, q.z)) for q in r] for r in left]


def _weights(obj, i):
    names = {g.index: g.name for g in obj.vertex_groups}
    return {names[g.group]: g.weight for g in obj.data.vertices[i].groups}


def _set_weights(obj, i, weights):
    for g in obj.vertex_groups:
        g.remove([i])
    for name, w in weights.items():
        if w > 0.001:
            (obj.vertex_groups.get(name) or obj.vertex_groups.new(name=name)).add([i], w, "REPLACE")


def _mixed(weights, bone, share):
    """The weights with `share` of the whole given to a bone."""
    out = {name: w * (1.0 - share) for name, w in weights.items()}
    out[bone] = out.get(bone, 0.0) + share
    return out


def skin(body, leg, weld, upper):
    """Give the opening the same weights on both sides of the seam, and let the leg's first rings pass from the trunk's bones to the leg's upper bone (`upper`)."""
    for k in range(8):
        co = leg.data.vertices[k].co
        nearest = min(body.data.vertices, key=lambda v, at=co: (v.co - at).length)
        if (nearest.co - co).length > SAME:
            raise ValueError(f"{leg.name}: point {k} of the first ring is {(nearest.co - co).length * 100:.2f} cm from the trunk's opening")
        seam = nearest.index
        trunk = _weights(body, seam)
        shared = _mixed(trunk, upper, weld["pull"][k])
        _set_weights(body, seam, shared)
        _set_weights(leg, k, shared)
        half = (weld["pull"][k] + weld["blend"][0]) / 2
        for r, share in enumerate((half, *weld["blend"]), 1):
            _set_weights(leg, 8 * r + k, _mixed(trunk, upper, share))


def close_seams(mesh, seam):
    """Make the opening's points and the legs' first rings one (seam: the places, in metres, of the legs' first rings) and drop the trunk's points the openings
    left with no face."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(mesh.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    near = [v for v in bm.verts if any((v.co - q).length < SAME for q in seam)]
    before = len(bm.verts)
    bmesh.ops.remove_doubles(bm, verts=near, dist=SAME)
    if before - len(bm.verts) != len(seam):
        merged = before - len(bm.verts)
        bm.free()
        raise ValueError(f"{mesh.name}: {merged} of the {len(seam)} points of the legs' first rings met the trunk's opening")
    bm.to_mesh(mesh.data)
    bm.free()
