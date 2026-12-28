"""Layers of a coat. The fox's throat is three closed skins, one in the other: the trunk, the ruff on the chest and the ruff on the neck. Bent too far, one slides
out through another, and orange fur shows in the white or white in the orange. Shared by test_fox_rest.py; pure Python."""

import math

from catrest import FRONT, Solid

STEP = 0.012                    # metres between the places looked at
AHEAD = 0.03                    # metres before the body's middle: the coat behind this is one skin
RUFF = ("Neck1", "Neck2")
BESIDE = 0.012                  # metres along the body: a place this little farther back is over or under another


def _area(corners):
    a, b, c = corners
    u, v = [q - p for p, q in zip(a, b)], [q - p for p, q in zip(a, c)]
    return math.hypot(u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]) / 2


def _at(points, face, shares):
    return tuple(sum(s * points[i][c] for s, i in zip(shares, face)) for c in range(3))


def _skins(faces):
    """The closed skins, as lists of (number, face): faces that share an edge are of one skin, those that only touch at a point are not."""
    root = list(range(len(faces)))

    def find(n):
        while root[n] != n:
            root[n] = root[root[n]]
            n = root[n]
        return n

    beside = {}
    for n, face in enumerate(faces):
        for edge in zip(face, (*face[1:], face[0])):
            root[find(n)] = find(beside.setdefault(frozenset(edge), n))
    skins = {}
    for n, face in enumerate(faces):
        skins.setdefault(find(n), []).append((n, face))
    return list(skins.values())


def _between(place, colour, seen):
    """Is there coat of one other colour in sight both over and under this place, on its side of the body?"""
    x, y, z = place
    column = [(q[1], other) for q, other in seen if other != colour and 0 <= z - q[2] < BESIDE and q[0] * x > 0]
    return bool({other for height, other in column if height > y} & {other for height, other in column if height < y})


class Coat:
    """`places`: what nothing sees of the coat as the animal stands, and has another colour than the coat in sight nearest to it. `strip`: what of the trunk, in
    sight or not, has the colour of the back but lies between coat of one other colour over and under it."""

    def __init__(self, animal):
        model, stood = animal.model, animal.idle
        lead, faces = model.lead, model.faces
        skins = [(skin, {lead[i] for _, face in skin for i in face}) for skin in _skins(faces)]
        trunk = max((skin for skin, bones in skins if "Spine" in bones), key=len)
        self.layers = [trunk, *(skin for skin, bones in skins if skin is not trunk and bones & set(RUFF))]
        self.over = [animal.head, *(faces for _, faces in animal.whole.values())]
        solids = self._solids(stood)
        arms = [Solid(stood, animal.whole[foot][1]) for foot in FRONT]
        hidden, seen, shown = [], [], []                            # hidden: (layer, face, its number, shares of its corners, area, place); seen: (place, colour)
        for number, layer in enumerate(self.layers):
            for n, face in layer:
                if min(stood[i][2] for i in face) < AHEAD:
                    continue
                size = _area([stood[i] for i in face])
                rows = max(1, math.ceil(math.sqrt(2 * size) / STEP))
                spots = [((i + 1 / 3) / rows, (j + 1 / 3) / rows) for i in range(rows) for j in range(rows - i)]
                for u, v in spots:
                    shares = (1 - u - v, u, v)
                    p = _at(stood, face, shares)
                    if not any(solid.holds(p) for k, solid in enumerate(solids) if k != number):
                        seen.append((p, model.swatches[n]))
                        shown.append((number, face, n, shares, size / len(spots), p))
                    elif not any(arm.holds(p) for arm in arms):
                        hidden.append((number, face, n, shares, size / len(spots), p))
        self.places = [(number, face, shares, size) for number, face, n, shares, size, p in hidden
                       if min((math.dist(p, q), colour) for q, colour in seen)[1] != model.swatches[n]]                # (layer, face, shares of its corners, area)

        back = max(seen, key=lambda spot: spot[0][1])[1]
        self.strip = [(number, face, shares, size) for number, face, n, shares, size, p in (*shown, *hidden)
                      if number == 0 and model.swatches[n] == back and _between(p, model.swatches[n], seen)]

    def _solids(self, points):
        return [Solid(points, [face for _, face in layer]) for layer in self.layers]

    def showing(self, points, places=None):
        """How much of these places (`places` when none are given) is out of every skin, the head and the legs too (m2)."""
        solids, seen = self._solids(points), 0.0
        over = [Solid(points, faces) for faces in self.over]
        for number, face, shares, size in (self.places if places is None else places):
            p = _at(points, face, shares)
            if not any(solid.holds(p) for k, solid in enumerate(solids) if k != number) and not any(solid.holds(p) for solid in over):
                seen += size
        return seen
