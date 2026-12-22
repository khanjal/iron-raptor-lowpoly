"""The shape of a distant tree, in plain Python: the build (forest_far.py) and the fit against the near model both read it.

A distant tree is ten tetrahedra (twenty for the two with sky between their tiers), four triangles each: one is the trunk, the others are boughs that the trunk passes through.
"""

NEEDLES, TIPS, STEM = 0, 1, 2
FACES = ((0, 1, 2), (0, 3, 1), (1, 3, 2), (2, 3, 0))


def _sub(a, b):
    return [x - y for x, y in zip(a, b)]


def _cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def volume(points):
    """Six times the signed volume; negative when FACES, taken as they are, look outward."""
    a, b, c, d = points
    return sum(x * y for x, y in zip(_cross(_sub(b, a), _sub(c, a)), _sub(d, a)))


def faces(points):
    """The four faces of a tetrahedron, each wound to look outward."""
    return FACES if volume(points) < 0 else tuple(face[::-1] for face in FACES)


def solid(points, lit=(), trunk=False):
    """(points, [(corner indices, part)]); `lit` is the set of faces that take the lighter color."""
    plain = STEM if trunk else NEEDLES
    return points, [(face, TIPS if k in lit else plain) for k, face in enumerate(faces(points))]
