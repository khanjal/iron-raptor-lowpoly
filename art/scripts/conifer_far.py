"""The distant versions of the six conifers, for the double-sided palette material.

Firs, spruce and cedars: one open five-cornered pyramid for a ring of the near tree (same height, tilt and centre), none merged, each
turned on from the last. White pine: a low tent on every bough. The near tree is built with the same seed to get its rings and boughs.
"""

from math import cos, hypot, pi, radians, sin
import random

import conifer_trees as ct

TURN = radians(137.5)


def mixed(colours, counts, i):
    """The i-th of a patchwork of the colours, each as often as its count in every run of sum(counts)."""
    bag = [c for c, n in zip(colours, counts) for _ in range(n)]
    return bag[(i * (2 if len(bag) % 2 else 3)) % len(bag)]


def pyramid(apex, rim, colours, counts, start):
    return [(mixed(colours, counts, start + k), [apex, rim[k], rim[(k + 1) % len(rim)]]) for k in range(len(rim))]


def rings(tree, log, how, top=None):
    """A five-cornered pyramid for each near ring; over the budget, the smallest of the upper rings are left out."""
    entries = sorted(log, key=lambda e: e[0].z)
    upper = sorted(entries[len(entries) // 3:-1], key=lambda e: e[0].reach)
    for spare in upper[:max(0, len(entries) - how["most"])]:
        entries.remove(spare)
    faces = []
    for i, (ring, _, tips) in enumerate(entries):
        away = [hypot(t[0] - ring.centre[0], t[1] - ring.centre[1]) for t in tips]
        level = sum(t[2] - ct.lean(ring, ring.turn + (k + 0.5) * ring.arc / ring.points, d)
                    for k, (t, d) in enumerate(zip(tips, away))) / len(tips)
        radius = sum(away) / len(away) * how["wide"]
        rim = []
        for k in range(5):
            a = ring.turn + i * TURN + k * 2 * pi / 5
            rim.append(ct.polar(a, radius, level + ct.lean(ring, a, radius), ring.centre))
        above = entries[i + 1][0].z + 0.2 if i + 1 < len(entries) else top or tree.height
        if how.get("slope"):                    # as flat as the near ring
            above = level
        high = max(level + (ring.z + ring.drop - level) * how.get("peak", 1.0), above) if how.get("slope") else \
            max(ring.z + ring.drop * how.get("peak", 1.0), above)
        if i + 1 == len(entries):
            high = top or tree.height
        faces += pyramid((*ring.centre, high), rim, how["colours"], how["counts"], i * 5)
    return faces


def pads(tree, log, how):
    """The white pine: one low tent of three triangles on every bough of the near tree, widest near the trunk so that neighbours meet
    there and leave notches at the rim; a third of them in the yellowish green; a round cap."""
    faces, rng = [], random.Random(7)
    for i, (tier, root, reach, a) in enumerate(log):
        share = tier / 6

        def lies(at):                                   # the height of the near bough there
            return root + reach * ((-0.02 + 0.3 * share) * at + 0.14 * at ** 3)

        wide = (2.2 - 1.2 * share) * how["wide"] * rng.uniform(0.92, 1.08)
        left = ct.polar(a, reach * 0.2, lies(0.2), across=wide / 2)
        right = ct.polar(a, reach * 0.2, lies(0.2), across=-wide / 2)
        tip = ct.polar(a, reach * how["long"], lies(1.0) + how["up"])
        peak = ct.polar(a, reach * 0.55, lies(0.55) + how["high"] * (1.0 - 0.25 * share))
        colour = how["colours"][2] if i % 3 == 1 else mixed(how["colours"][:2], how["counts"], i)
        faces += [(colour, [peak, left, tip]), (colour, [peak, tip, right]), (colour, [peak, right, left])]
    cap = [ct.polar(k * pi / 3 + 0.5, 0.95 if k % 2 else 0.7, 14.0 + 0.2 * (k % 2)) for k in range(6)]
    return faces + [(how["colours"][k % 2], [(0.0, 0.0, tree.height), cap[k], cap[(k + 1) % 6]]) for k in range(6)]


def two_stems(tree, log, how):
    """The clear-trunked cedar: nine rings on the main stem, five on the second, and the limb that carries it."""
    main = [e for e in log if e[0].centre[0] > ct.leaning(e[0].z)[0] - 0.3]
    second = [e for e in log if e not in main]
    faces = rings(tree, main, dict(how, most=9)) + rings(tree, second, dict(how, most=5), top=8.7)
    return faces + ct.limb(tree.bark[0], (*ct.second_stem(ct.FORK), ct.FORK), (*ct.second_stem(7.2), 7.2), 0.16)


def tinted(faces, how):
    """`how["tint"]` is (colour, share): that share of the crown's faces, the most upward first and spread about, in a lighter green."""
    colour, share = how["tint"]
    rng = random.Random(11)

    def upward(i):
        a, b, c = faces[i][1]
        u, v = [q - p for p, q in zip(a, b)], [q - p for p, q in zip(a, c)]
        x, y, z = u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]
        return abs(z) / (hypot(x, y, z) or 1.0) + rng.uniform(-0.3, 0.3)

    first = set(sorted(range(len(faces)), key=upward, reverse=True)[:round(share * len(faces))])
    return [(colour if i in first else was, pts) for i, (was, pts) in enumerate(faces)]


# id: (the near tree's figures, the construction, where the trunk ends, the trunk's sides, how it is drawn)
TREES = {
    "02": (ct.BALSAM, rings, 2.4, 3, {"most": 14, "wide": 0.92, "colours": ("fabric_green", "book_green"), "counts": (2, 3)}),
    "03": (ct.DOUGLAS, rings, 19.5, 3, {"most": 14, "wide": 0.95, "slope": True, "peak": 0.3, "colours": ("pine", "roof_green"),
                                        "counts": (4, 1), "tint": ("plant_green", 0.3)}),
    "04": (ct.PINE, pads, 13.8, 3, {"wide": 1.0, "long": 1.05, "up": 0.25, "high": 0.7,
                                    "colours": ("pine", "book_green", "fabric_green"), "counts": (1, 1)}),
    "05": (ct.CEDAR, rings, 9.5, 3, {"most": 12, "wide": 1.28, "peak": 1.3, "colours": ("leaf_dark", "roof_green"), "counts": (4, 1)}),
    "06": (ct.SPRUCE, rings, 7.5, 3, {"most": 14, "wide": 0.92, "peak": 0.83, "colours": ("roof_green", "pine"), "counts": (1, 1)}),
    "07": (ct.BARE_CEDAR, two_stems, 8.0, 0, {"wide": 1.5, "peak": 1.28, "colours": ("leaf_dark", "leaf_dark"), "counts": (3, 1),
                                              "tint": ("fabric_green", 0.15)}),
}


def faces_of(number, how=None):
    tree, build, top, sides, own = TREES[number]
    how = how or own
    axis = ct.crooked if number == "06" else (ct.leaning if number == "07" else ct.straight)
    if sides:
        faces = ct.trunk(tree, [(-ct.ROOT, 1.2), (top, 0.1)], lambda side, level: tree.bark[0], axis, sides=sides)
    else:                                               # a pointed trunk of four triangles, to leave the rest to the crown
        faces = ct.limb(tree.bark[0], (0.0, 0.0, -ct.ROOT), (*axis(top), top), tree.trunk * 1.2)
    ct.LOG.clear()
    ct.faces_of(f"NT_Conifer_{number}")
    crown = build(tree, list(ct.LOG), how)
    return faces + (tinted(crown, how) if "tint" in how else crown)
