"""A shut lid or door touches its rim all round (standard library only).

A table gives each lid its rim, {model: {role: points}}: points where the lid meets what it shuts on, in Blender axes, metres, made with
`box_rim` or `ring_rim`. With the part posed at the shut end of its travel, the part and the body must both come within NEAR of every
point, and the points must reach round the lid, so that no short stretch of the seam can stand for all of it.
"""
from math import cos, pi, sin

from tests.test_attached import distance
from tests.test_camping import posed

NEAR = 0.001        # m
REACH = 0.6         # the points span at least this share of the lid, along every axis they span
FEWEST = 8


def box_rim(low, high):
    """Twelve points round a flat rectangle, at a quarter, a half and three quarters of each side; `low` and `high` share one value,
    that of the rectangle's plane."""
    flat = next(k for k in range(3) if low[k] == high[k])
    u, v = [k for k in range(3) if k != flat]
    points = []
    for along, across in ((u, v), (v, u)):
        for end in (low[across], high[across]):
            for share in (0.25, 0.5, 0.75):
                point = list(low)
                point[along], point[across] = low[along] + (high[along] - low[along]) * share, end
                points.append(tuple(point))
    return points


def ring_rim(centre, radius, n=12):
    """`n` points of a level circle."""
    x, y, z = centre
    return [(x + radius * cos(2 * pi * k / n), y + radius * sin(2 * pi * k / n), z) for k in range(n)]


def _spread(points, axis):
    values = [p[axis] for p in points]
    return max(values) - min(values)


def rim_faults(shut, body, rim):
    """What is wrong with one lid: `shut` its triangles posed shut, `body` what stays, `rim` its points."""
    if len(rim) < FEWEST:
        return [f"{len(rim)} points are no rim"]
    corners = [p for t in shut for p in t]
    out = [f"the rim's points reach over too little of the part along {'xyz'[k]}"
           for k in range(3) if _spread(rim, k) and _spread(rim, k) < REACH * _spread(corners, k)]
    for point in rim:
        for name, tris in (("the part", shut), ("its rim", body)):
            gap = min(distance(point, t) for t in tris)
            if gap > NEAR:
                out.append(f"{name} is {gap * 1000:.1f} mm from {tuple(round(v, 4) for v in point)}")
    return out


def shut_faults(parts, body, spec, rims):
    """The lids of one model: (parts, body, spec) as tests.test_outdoor_doors.load gives them, `rims` its row of the table."""
    out = [f"{role} is no moving part" for role in rims if role not in parts]
    for role, rim in rims.items():
        if role in parts:
            out += [f"{role}: {fault}" for fault in rim_faults(posed(parts[role], spec[role], 0.0), body, rim)]
    return out
