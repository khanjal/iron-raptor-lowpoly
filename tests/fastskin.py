"""Skin many vertices in many poses quickly: the vertices that share their bones and weights are moved by one matrix, blended once a pose.
Standard library only."""


class Skinning:
    """The vertices `which` of `points`; shares[i] is vertex i's ((joint number, weight), ...), the weights used as they are."""

    def __init__(self, points, shares, which):
        groups = {}
        for i in which:
            groups.setdefault(shares[i], []).append((i, *points[i]))
        self.groups = list(groups.items())
        self.size = len(points)
        self.joints = sorted({joint for share in groups for joint, _weight in share})

    def state(self, matrices, more=()):
        """All that the placed vertices (and the joints in `more`) depend on: two poses with equal states place them alike."""
        return tuple(value for joint in (*self.joints, *more) for row in matrices[joint] for value in row)

    def place(self, matrices):
        """Where the pose takes each vertex, by vertex number (None for those not asked for)."""
        out = [None] * self.size
        for share, members in self.groups:
            (a, b, c, d), (e, f, g, h), (k, l, m, n) = blend(matrices, share)
            for i, x, y, z in members:
                out[i] = (a * x + b * y + c * z + d, e * x + f * y + g * z + h, k * x + l * y + m * z + n)
        return out

    def lowest(self, matrices):
        """The height of the lowest vertex in the pose."""
        low = []
        for share, members in self.groups:
            a, b, c, d = blend(matrices, share)[1]
            low.append(min([a * x + b * y + c * z + d for _i, x, y, z in members]))
        return min(low)


def blend(matrices, share):
    """The matrices of a vertex's joints, added by their weights."""
    if len(share) == 1 and share[0][1] == 1.0:
        return matrices[share[0][0]]
    rows = [[0.0] * 4 for _ in range(3)]
    for joint, weight in share:
        for row, more in zip(rows, matrices[joint]):
            for column in range(4):
                row[column] += weight * more[column]
    return rows
