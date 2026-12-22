"""Ground clutter: the 32 models of group 8 (docs/assets/briefs/nature-ground.md).

Run:  blender --python art/scripts/nature_clutter.py
Every part is one closed solid. Loose things (leaves, sticks, stones, needles) are dropped onto the ground or onto what was placed
before them (`settle`), so each touches what carries it. Earth, moss and paths are one irregular solid each, their edges below z = 0.
Each model is then sized to its brief by stretching its points (`sized`), which keeps what touches touching.

Parts of each kind (part, size in m, what it rests on or attaches to):
  LeafLitter  maple 0.09, oval 0.08 and willow 0.11 leaves curled along the midrib, 4 mm thick (ground or another leaf, some on edge);
              03: a solid mound 0.6 x 0.14 of leaf-coloured faces (ground) with leaves lying on its surface
  Twigs       forked crooked sticks 0.2-0.5 long, 1-2 cm thick, pale broken ends (ground or another stick)
  Gravel      angular stones 2-8 cm, half sunk in the middle, smaller and sparser outwards (ground, each other)
  PineNeedles thin ragged bed 5 mm (ground); single needles 0.11-0.16 (bed, each other); two egg-shaped cones 0.06 with three
              rings of scales (needles)
  SmallFern   root crown (ground); 5-7 toothed fronds with folded midrib 0.14-0.24 long (crown); one curled young frond (crown)
  Moss        one heightfield of merged domes 3-6 cm (ground, edge 3 cm under it); small round cushions (the domes)
  DirtPatch   thin irregular earth 1-2 cm proud (ground); clods and stones (earth); dry blades (rooted through the earth)
  WornPath    trodden earth 0.6-0.9 wide in tongues, hollow in the middle (ground); stones (earth); grass tufts standing on both
              edges (ground); 03: narrows to one blunt tip under grass
  Ivy         runners (ground, wall or post); five-pointed leaves 0.08-0.11 (runners; on walls large dark leaves under them);
              wall: flat on the plane y = 0; post: square post 0.1 x 1.1 with a winding stem; corner: two walls' inner faces
  Bramble     arching canes rooted at both ends (ground); thorns (canes); three-part toothed leaves (canes and short side shoots); berry clusters (canes)
  LowShrub    01 one flat lumpy cushion (ground), green at the foot, blossom on top, under a close stand of upright flower spikes; 02 hidden root (ground) with ten flat
              feathery boughs; 03 trunk and twigs (ground), shoots on the twig ends with leaf clusters; 04 forking bare twigs
"""

from math import atan2, cos, pi, radians, sin, sqrt
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
# nature_lib imports bpy before mathutils, and reloads common and props_lib
import nature_lib as nat
import scatter_lib as sc
import nature_wood as wood
import fresh_lib as lib
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_point_tri, intersect_ray_tri, tessellate_polygon

GRASS, DEEP, LIGHT, SHOOT = "grass", "leaf_dark", "corn_leaf", "corn_green"
PINE, RUNNER, BARK, DEAD, GREY = "pine", "fabric_brown", "bark", "dead_wood", "wood_grey"
SAGE, WOOD, LEATHER = "fabric_green", "wood_dark", "leather_brown"
GRAPE = "grape_purple"
PALE = "wood_light"
DIRT, DARK, TAN, ROCK, STONE, STRAW = "dirt", "dark_brown", "tan", "rock", "concrete", "straw"
RUST, ORANGE, CANE = "rust", "food_orange", "rust_dark"
RED, BLACK, VIOLET, PINK = "berry_red", "black", "alien_violet", "pink"
UP = Vector((0, 0, 1))
DOWN = Vector((0, 0, -1))
SINK = 0.002                                    # what rests on something goes this far into it

PIECES, piece = lib.registry()


# ---- general --------------------------------------------------------------------------------------------------------------------------

def out(angle, reach, z=0.0):
    return sc.bearing(angle) * reach + Vector((0, 0, z))


def verts_of(shells):
    return [v for shell in shells for v in shell.verts]


def moved(shells, matrix, offset):
    for shell in shells:
        shell.verts = [matrix @ v + offset for v in shell.verts]
    return shells


def sized(shells, width=None, height=None, depth=None):
    """Centre the footprint on the origin and stretch: `width` is the larger of x and y (or (x, y) each), `height` the highest
    point, `depth` how far the lowest goes under the ground. Stretching keeps what touches touching."""
    points = verts_of(shells)
    lo = [min(p[i] for p in points) for i in range(3)]
    hi = [max(p[i] for p in points) for i in range(3)]
    span = [max(hi[i] - lo[i], 1e-6) for i in range(3)]
    if isinstance(width, tuple):
        scale = [width[0] / span[0], width[1] / span[1]]
    else:
        scale = [width / max(span[0], span[1]) if width else 1.0] * 2
    up = height / max(hi[2], 1e-6) if height else 1.0
    down = depth / max(-lo[2], 1e-6) if depth else up
    for p in points:
        p.x = (p.x - (lo[0] + hi[0]) / 2) * scale[0]
        p.y = (p.y - (lo[1] + hi[1]) / 2) * scale[1]
        p.z *= up if p.z > 0 else down
    return shells


def tree_of(shell):
    return BVHTree.FromPolygons(shell.verts, [loop for loop, _ in shell.faces])


def over(tree, points):
    """The most any of the points must rise to sit on top of what is in `tree`."""
    hits = [(tree.ray_cast(Vector((p.x, p.y, 5)), DOWN)[0], p.z) for p in points]
    return max((hit.z - z for hit, z in hits if hit is not None), default=-1.0)


def under(trees, points):
    """The most the shells of `trees` must rise to clear the points of what lies under them."""
    hits = [(tree.ray_cast(Vector((p.x, p.y, -5)), UP)[0], p.z) for p in points for tree in trees]
    return max((z - hit.z for hit, z in hits if hit is not None), default=-1.0)


def gap_to(shell, tree, other, other_tree):
    """(distance, the move that would take `shell` onto `other`) from the nearest vertex of either to the surface of the other."""
    found = [(dist, at - v) for v in shell.verts for at, _, _, dist in [other_tree.find_nearest(v)]]
    found += [(dist, v - at) for v in other.verts for at, _, _, dist in [tree.find_nearest(v)]]
    return min(found, key=lambda pair: pair[0])


GRAZE = 0.0008


def crosses(shell, other):
    """Whether an edge of `shell` goes through a face of `other`; an edge that only ends on a face, or grazes it, does not count."""
    # tessellated, not fanned: a leaf's underside is notched
    faces = [tuple(other.verts[loop[k]] for k in tri)
             for loop, _ in other.faces for tri in tessellate_polygon([[other.verts[i] for i in loop]])]
    edges = {(a, b) if a < b else (b, a) for loop, _ in shell.faces for a, b in zip(loop, loop[1:] + loop[:1])}
    for a, b in edges:
        start, way = shell.verts[a], shell.verts[b] - shell.verts[a]
        for face in faces:
            at = intersect_ray_tri(*face, way, start, True)
            if at is not None and GRAZE < (at - start).dot(way) / way.length < way.length - GRAZE:
                return True
    return False


def meets(shell, tree, other, other_tree):
    return bool(tree.overlap(other_tree)) and (crosses(shell, other) or crosses(other, shell))


def middle_of(shell):
    return sum(shell.verts, Vector()) / len(shell.verts)


def linked(shells, trees, start, others):
    """`start` and every one of `others` joined to it, directly or through one another."""
    group, todo = [start], [start]
    while todo:
        i = todo.pop()
        found = [j for j in others if j not in group and meets(shells[i], trees[i], shells[j], trees[j])]
        group += found
        todo += found
    return group


def drawn_to(shells, trees, group, i, j, bite=0.0015, tries=30):
    """Move the parts of `group` together until the one numbered i crosses the one numbered j: across the gap, then in small steps
    towards its middle. False, and nothing moved, when they do not cross."""
    before = {k: list(shells[k].verts) for k in group}

    def shift(way):
        moved([shells[k] for k in group], Matrix.Identity(3), way)
        trees.update({k: tree_of(shells[k]) for k in group})
    _, way = gap_to(shells[i], trees[i], shells[j], trees[j])
    shift(way + way.normalized() * bite)
    for _ in range(tries):
        if meets(shells[i], trees[i], shells[j], trees[j]):
            return True
        shift((middle_of(shells[j]) - middle_of(shells[i])).normalized() * bite)
    for k, verts in before.items():
        shells[k].verts = verts
        trees[k] = tree_of(shells[k])
    return False


def fetched(shells, trees, loose, held):
    """Draw the loose parts nearest to a held one onto it, trying the next nearest pair when the first cannot be made to cross."""
    pairs = sorted((gap_to(shells[i], trees[i], shells[j], trees[j])[0], i, j) for i in loose for j in held)
    for _, i, j in pairs:
        group = linked(shells, trees, i, loose)
        if drawn_to(shells, trees, group, i, j):
            return group
    raise ValueError(f"parts {loose} cannot be brought onto the rest")


def snug(shells):
    """Move every part that neither goes into the ground nor meets one that is held onto the nearest held part."""
    trees = {i: tree_of(s) for i, s in enumerate(shells)}
    held = {i for i, s in enumerate(shells) if min(v.z for v in s.verts) < 0}
    loose = [i for i in trees if i not in held]
    while loose:
        met = [i for i in loose if any(meets(shells[i], trees[i], shells[j], trees[j]) for j in held)]
        if not met:
            met = fetched(shells, trees, loose, held)
        held.update(met)
        loose = [i for i in loose if i not in held]
    return shells


def facets(shells):
    """(shell number, colour, corners, normal, corner numbers) of every triangle."""
    for n, shell in enumerate(shells):
        for loop, colour in shell.faces:
            for tri in tessellate_polygon([[shell.verts[i] for i in loop]]):
                a, b, c = (shell.verts[loop[k]] for k in tri)
                normal = (b - a).cross(c - a)
                if normal.length > 1e-9:
                    yield n, colour, (a, b, c), normal.normalized(), tuple(loop[k] for k in tri)


def lies_on(first, second, apart):
    """Whether part of triangle `first` lies on triangle `second`: one of a spread of its points is that near its plane and over it."""
    a, b, c = first[2]
    spread = (a * i + b * j + c * (16 - i - j) for i in range(1, 15) for j in range(1, 16 - i))
    corner, normal = second[2][0], second[3]
    return any(abs((at / 16 - corner).dot(normal)) < apart and intersect_point_tri(at / 16, *second[2]) is not None
               and (intersect_point_tri(at / 16, *second[2]) - at / 16).length < apart for at in spread)


def stacked(shells, apart):
    """The facets of two colours that share a plane with another: each the one to move, the later of the pair."""
    faces = list(facets(shells))
    for i, first in enumerate(faces):
        for second in faces[i + 1:]:
            if first[1] != second[1] and first[3].dot(second[3]) > 0.999 and (
                    lies_on(first, second, apart) or lies_on(second, first, apart)):
                yield first[0], second


def unstacked(shells, apart=0.0005, rounds=12):
    """Two colours in one plane would flicker: move the later part in by twice `apart`, or, within one part, the later face."""
    for _ in range(rounds):
        whole, corners = {}, {}
        for other, (n, _, _, normal, loop) in stacked(shells, apart):
            if other == n:
                corners.update({(n, k): normal for k in loop})
            else:
                whole[n] = normal
        if not (whole or corners):
            break
        for n, normal in whole.items():
            moved([shells[n]], Matrix.Identity(3), -normal * apart * 2)
        for (n, k), normal in corners.items():
            shells[n].verts[k] = shells[n].verts[k] - normal * apart * 2
    return shells


class Ground:
    """What has been laid so far, so that the next thing can be let down onto it."""

    def __init__(self):
        self.trees = []                                  # (tree, vertices, low corner, high corner)

    def add(self, shells):
        for shell in shells:
            pts = [v.copy() for v in shell.verts]
            tree = BVHTree.FromPolygons(pts, [loop for loop, _ in shell.faces])
            lo = Vector((min(p.x for p in pts), min(p.y for p in pts), 0))
            hi = Vector((max(p.x for p in pts), max(p.y for p in pts), 0))
            self.trees.append((tree, pts, lo, hi))
        return shells

    def lift(self, shells):
        """How far the shells must go up (or down) to rest on the ground or on what has been laid."""
        points = verts_of(shells)
        middles = [sum((s.verts[i] for i in loop), Vector()) / len(loop) for s in shells for loop, _ in s.faces]
        need = -min(p.z for p in points)
        lo = Vector((min(p.x for p in points), min(p.y for p in points), 0))
        hi = Vector((max(p.x for p in points), max(p.y for p in points), 0))
        own = [tree_of(s) for s in shells]
        for tree, pts, low, high in self.trees:
            if low.x > hi.x or high.x < lo.x or low.y > hi.y or high.y < lo.y:
                continue
            need = max(need, over(tree, points + middles), under(own, pts))
        return need

    def settle(self, shells, sink=SINK):
        moved(shells, Matrix.Identity(3), Vector((0, 0, self.lift(shells) - sink)))
        return self.bedded(shells)

    def touching(self, shells):
        """Whether the shells reach the ground or cross anything laid."""
        if min(p.z for p in verts_of(shells)) <= 0:
            return True
        return any(tree_of(s).overlap(tree) for s in shells for tree, _, _, _ in self.trees)

    def bedded(self, shells):
        """Lower what still hangs a hair above its support (an edge over an edge that no ray found), then lay it."""
        while not self.touching(shells):
            moved(shells, Matrix.Identity(3), Vector((0, 0, -0.0015)))
        return self.add(shells)


def settle_flattest(ground, make, angles, sink=SINK):
    """Of `make(pitch)` for each pitch, the one that comes to rest lowest: a stick or a needle tips over until both ends bear."""
    best = None
    for pitch in angles:
        shells = make(pitch)
        lift = ground.lift(shells)
        middle = sum(p.z for p in verts_of(shells)) / len(verts_of(shells)) + lift
        if best is None or middle < best[0]:
            best = (middle, lift, shells)
    moved(best[2], Matrix.Identity(3), Vector((0, 0, best[1] - sink)))
    return ground.bedded(best[2])


def scatter(count, radius, rng, centre_heavy=0.55):
    """`count` places in an irregular round, denser in the middle, in a random order: by the golden angle with jitter."""
    first, second = rng.uniform(0, 2 * pi), rng.uniform(0, 2 * pi)
    spots = []
    for k in range(count):
        angle = k * sc.GOLDEN + rng.uniform(-0.5, 0.5)
        reach = ((k + rng.uniform(0.2, 0.8)) / count) ** centre_heavy
        ragged = 1 + 0.16 * sin(2 * angle + first) + 0.12 * sin(5 * angle + second)
        spots.append((out(angle, radius * reach * ragged * rng.uniform(0.85, 1.1)), reach))
    rng.shuffle(spots)
    return spots


# ---- irregular solid sheets: earth, moss, mounds ------------------------------------------------------------------------------------

def ragged(radius, rng, depth=0.16):
    """The outline of a patch: its radius at an angle."""
    phases = [rng.uniform(0, 2 * pi) for _ in range(3)]

    def at(angle):
        wave = sin(2 * angle + phases[0]) * 0.6 + sin(5 * angle + phases[1]) * 0.5 + sin(11 * angle + phases[2]) * 0.3
        return radius * (1 + depth * wave)
    return at


def stitched(shell, inner, outer, colour):
    """Triangles between two closed rings of (angle, vertex), both starting near angle 0; `colour(a, b, c)` paints each."""
    a, b = max(1, len(inner)), max(1, len(outer))
    i = j = 0

    def turn(ring, k):
        size = max(1, len(ring))
        return ring[k % size][0] + 2 * pi * (k // size)
    while i < a or j < b:
        if j < b and (i >= a or turn(outer, j + 1) <= turn(inner, i + 1)):
            corners = (inner[i % a][1], outer[j % b][1], outer[(j + 1) % b][1])
            j += 1
        else:
            corners = (inner[i % a][1], outer[j % b][1], inner[(i + 1) % a][1])
            i += 1
        shell.face(corners, colour(*[shell.verts[v] for v in corners]))


def closed_under(shell, rim, depth, colour):
    """A fan under the rim, to a point at `depth` under the middle."""
    bottom = shell.vert((0, 0, depth))
    for n, v in enumerate(rim):
        shell.face((bottom, rim[(n + 1) % len(rim)], v), colour)


def sheet(outline, rings, spoke, height, colour, rng, edge=-0.03):
    """One solid of earth or moss: `rings` uneven rings from the middle to the `outline`, their points about `spoke` apart,
    `height(x, y, f)` above the ground (f = 0 in the middle, 1 at the rim), the rim at `edge` below it, closed underneath."""
    shell = sc.ThinShell()
    mean = outline(0.0)

    def place(angle, f, z):
        r = outline(angle) * f
        return Vector((cos(angle) * r, sin(angle) * r, z))
    def ring(k):
        f = k / rings
        count = max(5, round(2 * pi * mean * f / spoke))
        made = []
        for n in range(count):
            angle = 2 * pi * (n + (rng.uniform(-0.3, 0.3) if n else 0.0) + 0.5 * (k % 2)) / count
            inset = f * (1 if k == rings else rng.uniform(0.9, 1.08))
            at = place(angle, inset, 0.0)
            at.z = edge if k == rings else height(at.x, at.y, inset)
            made.append((angle, shell.vert(at)))
        return made
    loops = [ring(k) for k in range(1, rings + 1)]

    def paint(*corners):
        middle = sum(corners, Vector()) / 3
        return colour(middle.x, middle.y, middle.z)
    top = shell.vert((0, 0, height(0, 0, 0)))
    first = loops[0]
    for n in range(len(first)):
        a, b = first[n][1], first[(n + 1) % len(first)][1]
        shell.face((top, a, b), paint(shell.verts[top], shell.verts[a], shell.verts[b]))
    for inner, outer in zip(loops, loops[1:]):
        stitched(shell, inner, outer, paint)
    closed_under(shell, [v for _, v in loops[-1]], edge - 0.005, colour(0.0, 0.0, -1.0))
    return shell


def stone(centre, size, colour, rng, flat=0.6, points=7):
    """An angular stone: the hull of a few uneven points."""
    spin = Matrix.Rotation(rng.uniform(0, 2 * pi), 3, "Z")
    cloud = []
    for k in range(points):
        z = 1 - 2 * (k + 0.5) / points
        side = sqrt(1 - z * z)
        way = Vector((cos(k * sc.GOLDEN) * side, sin(k * sc.GOLDEN) * side * 0.75, z * flat))
        cloud.append(centre + spin @ way * size / 2 * rng.uniform(0.7, 1.3))
    return nat.shell_of(cloud, colour, flatten=1.0)


# ---- leaves lying on the ground ------------------------------------------------------------------------------------------------------

# one side of a leaf, (share along the midrib, half width as a share of the length), from just past the stalk to just short of the tip
MAPLE = ((0.02, 0.2), (0.22, 0.17), (0.4, 0.48), (0.5, 0.2), (0.68, 0.27))
OVAL = ((0.2, 0.25), (0.48, 0.33), (0.78, 0.22))
WILLOW = ((0.25, 0.11), (0.65, 0.11))
LITTER = ((MAPLE, 0.09), (OVAL, 0.085), (WILLOW, 0.11), (OVAL, 0.075))
LITTER_COLOURS = (RUST, ORANGE, RUNNER)


def dry_leaf(shape, length, colour, rng, curl=0.2):
    """A fallen leaf about its own middle, flat on z = 0: curled up at the sides and the tip, 4 mm thick at the midrib."""
    shell = sc.ThinShell()
    bend = rng.uniform(-0.05, 0.05)
    lift = curl * rng.uniform(0.5, 1.4)

    def point(share, side):
        x = (share - 0.5) * length
        y = side * length + bend * length * sin(pi * share)
        z = lift * (abs(side) * length + length * (share - 0.45) ** 2 * 0.7)
        return Vector((x, y, z))
    edge = [shell.vert(point(0.0, 0.0))]
    edge += [shell.vert(point(s, -w)) for s, w in shape]
    edge.append(shell.vert(point(1.0, 0.0)))
    edge += [shell.vert(point(s, w)) for s, w in reversed(shape)]
    middle = point(0.45, 0.0)
    top, under = shell.vert(middle), shell.vert(middle - Vector((0, 0, 0.004 + lift * length * 0.1)))
    for k, a in enumerate(edge):
        b = edge[(k + 1) % len(edge)]
        shell.face((top, a, b), colour)
        shell.face((under, b, a), colour)
    return shell


def litter_leaf(k, spot, rng, on_edge=False, scale=1.0, lean=None):
    shape, length = LITTER[k % len(LITTER)]
    colour = LITTER_COLOURS[(k * 2 + k // 3) % 3]
    shell = dry_leaf(shape, length * scale * rng.uniform(0.85, 1.15), colour, rng)
    roll = radians(rng.uniform(55, 75)) if on_edge else radians(rng.uniform(-10, 10))
    pitch = radians(rng.uniform(-12, 12))
    turn = Matrix.Rotation(rng.uniform(0, 2 * pi), 3, "Z") @ Matrix.Rotation(pitch, 3, "Y") @ Matrix.Rotation(roll, 3, "X")
    if lean is not None:
        turn = lean @ turn
    return moved([shell], turn, spot)


def leaf_litter(count, radius, size, scale, seed):
    rng = Random(seed)
    ground = Ground()
    shells = []
    for k, (spot, _) in enumerate(scatter(count, radius, rng)):
        shells += ground.settle(litter_leaf(k, spot, rng, on_edge=k % 8 == 3, scale=scale))
    return sized(shells, width=size)


def leaf_heap(seed):
    rng = Random(seed)
    outline = ragged(0.26, rng, 0.1)
    bumps = sc.noise(seed, 0.12)

    def height(x, y, f):
        return max(0.004, 0.13 * (1 - f ** 2) ** 0.8 * (1 + 0.25 * bumps(x, y)) + rng.uniform(-0.008, 0.008))
    tones = sc.noise(seed + 1, 0.09)

    def colour(x, y, _z):
        return RUST if tones(x, y) > 0.25 else RUNNER
    mound = sheet(outline, 5, 0.085, height, colour, rng, edge=-0.008)
    ground = Ground()
    ground.add([mound])
    shells = [mound]
    for k, (spot, reach) in enumerate(scatter(36, 0.29, rng, centre_heavy=0.55)):
        steep = radians(34) * min(1.0, reach)
        axis = Vector((-spot.y, spot.x, 0))
        lean = Matrix.Rotation(steep, 3, axis.normalized() if axis.length > 1e-6 else Vector((1, 0, 0)))
        shells += ground.settle(litter_leaf(k, spot, rng, on_edge=k % 11 == 5, scale=1.35, lean=lean), sink=0.005)
    return sized(shells, width=0.6)


# ---- twigs ----------------------------------------------------------------------------------------------------------------------------

def stick_path(length, crook, rng, steps=3):
    path = []
    for i in range(steps + 1):
        x = (i / steps - 0.5) * length
        side = rng.uniform(-crook, crook) if 0 < i < steps else 0.0
        path.append(Vector((x, side * length, rng.uniform(-0.004, 0.004))))
    return path


def stick(path, radius, colour, seed, taper=0.6):
    """A crooked stick of four sides with both broken ends pale."""
    radii = [radius * (1 - (1 - taper) * i / (len(path) - 1)) for i in range(len(path))]
    rings = wood.wood_rings(path, radii, 4, seed, rough=0.14)
    return nat.Shell().loft(rings, colour, caps=(PALE, PALE))


def forked_stick(length, radius, colour, seed):
    rng = Random(seed)
    path = stick_path(length, 0.07, rng)
    shells = [stick(path, radius, colour, seed)]
    forks = [(2, 1.0, 0.36)] + ([(1, -1.0, 0.24)] if length > 0.28 else [])
    for node, side, share in forks:
        angle = side * radians(rng.uniform(32, 55))
        way = Vector((cos(angle), sin(angle), 0))
        start = path[node]
        middle = start + way * length * share * 0.55 + Vector((0, 0, 0.002))
        end = middle + (way + Vector((0.5, 0, 0))).normalized() * length * share * 0.45
        shells.append(stick([start, middle, end], radius * 0.62, colour, seed + node))
    return shells


def twigs(count, spread, size, lengths, radius, seed):
    rng = Random(seed)
    ground = Ground()
    shells = []
    for k, (spot, _) in enumerate(scatter(count, spread, rng)):
        base = forked_stick(rng.uniform(*lengths), radius * rng.uniform(0.75, 1.15), (BARK, DEAD, BARK, GREY)[k % 4], seed + 7 * k)
        yaw = Matrix.Rotation(k * 2.1 + rng.uniform(-0.6, 0.6), 3, "Z")
        flip = Matrix.Rotation(rng.choice((0.0, pi)), 3, "X")

        def tipped(pitch, made=base, turn=yaw, over=flip, at=spot):
            copies = [copy_of(s) for s in made]
            return moved(copies, turn @ Matrix.Rotation(pitch, 3, "Y") @ over, at)
        shells += settle_flattest(ground, tipped, [radians(a) for a in (-12, -8, -4, 0, 4, 8, 12)], sink=0.003)
    return sized(shells, width=size)


def copy_of(shell):
    new = type(shell)()
    new.verts = [v.copy() for v in shell.verts]
    new.faces = [[list(loop), colour] for loop, colour in shell.faces]
    return new


# ---- gravel ---------------------------------------------------------------------------------------------------------------------------

def gravel(count, radius, size, biggest, seed):
    rng = Random(seed)
    shells = []
    colours = (ROCK, STONE, DEAD, ROCK, STONE, TAN)
    for k, (spot, reach) in enumerate(scatter(count, radius, rng, centre_heavy=0.72)):
        big = biggest * (1.0 - 0.55 * reach) * rng.uniform(0.55, 1.0) if k % 9 else biggest * (1.1 - 0.4 * reach)
        rock = stone(spot + Vector((0, 0, big * 0.1)), big, colours[(k * 5) % len(colours)], rng, flat=0.75, points=6 + k % 2)
        shells.append(rock)
    return sized(shells, width=size)


# ---- pine needles ----------------------------------------------------------------------------------------------------------------------

def cone(length):
    """An egg-shaped pine cone lying along x, its tip towards +x: a core and three rings of pointed scales that overlap."""
    fat = length * 0.3
    base = Vector((-length / 2, 0, 0))
    shells = [sc.spindle(base, -base, fat, DARK, sides=5, waists=(0.3, 0.68))]
    for ring, (share, wide) in enumerate(((0.14, 1.0), (0.36, 0.95), (0.58, 0.68))):
        for k in range(5):
            angle = (k + 0.5 * (ring % 2)) * 2 * pi / 5
            way = Vector((0, cos(angle), sin(angle)))
            side = Vector((1, 0, 0)).cross(way) * fat * wide * 0.62
            root = base + Vector((length * share, 0, 0)) + way * fat * wide * 0.55
            tip = root + Vector((length * 0.42, 0, 0)) + way * fat * wide * 0.95
            shell = nat.Shell()
            left, right = shell.vert(root - side), shell.vert(root + side)
            low, point = shell.vert(root - way * fat * 0.3), shell.vert(tip)
            shell.face((left, point, right), TAN if ring % 2 else WOOD)
            for loop in ((left, right, low), (right, point, low), (point, left, low)):
                shell.face(loop, DARK)
            shells.append(shell)
    return shells


def bed_outline(radius, rng, smooth):
    """The bed under the needles: with points for the small patch, unevenly round (`smooth`) for the large one."""
    if not smooth:
        return jagged_round(22, radius * 0.55, radius * 0.5, rng)
    edge = ragged(radius * 0.52, rng, 0.14)
    angles = [2 * pi * (k + rng.uniform(-0.2, 0.2)) / 22 for k in range(22)]
    return [(cos(a) * edge(a), sin(a) * edge(a)) for a in angles]


def pine_needles(count, radius, size, length, seed, over_bed=0):
    """A mat of single needles lying every way on a thin ragged bed of their own colour, with two cones."""
    rng = Random(seed)
    bed = jagged_sheet(bed_outline(radius, rng, over_bed), 0.005, lambda u, v, lift: Vector((u, v, lift - 0.001)), RUNNER)
    ground = Ground()
    ground.add([bed])
    shells = [bed]
    cones = ((Vector((-radius * 0.3, -radius * 0.15, 0)), 0.5), (Vector((radius * 0.32, radius * 0.22, 0)), 2.4))
    spots = scatter(count - over_bed, radius * 0.9, rng, centre_heavy=0.6)
    spots += scatter(over_bed, radius * 0.45, rng, centre_heavy=0.5) if over_bed else []
    for k, (spot, _) in enumerate(spots):
        turn = Matrix.Rotation(rng.uniform(0, 2 * pi), 3, "Z") @ Matrix.Rotation(radians(rng.uniform(-3, 3)), 3, "Y")
        half = turn @ Vector((length * rng.uniform(0.4, 0.58), 0, 0))
        colour = (RUST, LEATHER, RUNNER, RUST, LEATHER)[k % 5]
        shells += ground.settle([sc.needle(spot - half, spot + half, 0.012, colour)], sink=0.003)
    for spot, turn in cones:
        shells += ground.settle(moved(cone(0.062), Matrix.Rotation(turn, 3, "Z"), spot), sink=0.006)
    return sized(shells, width=size)


# ---- small ferns -------------------------------------------------------------------------------------------------------------------------

# teeth pointing forward: (share, half width as a share of the half width)
FROND = ((0.18, 0.2), (0.34, 0.86), (0.37, 0.4), (0.52, 1.0), (0.55, 0.45), (0.71, 0.74), (0.73, 0.3), (0.84, 0.36))


def frond(angle, length, rise, fall, width, greens):
    """An arching frond from the crown, its sides folded up from the midrib."""
    start = out(angle, 0.004, 0.012)
    points = [start]
    step = length / 4
    for k in range(4):
        lean = radians(rise + (fall - rise) * (k / 3) ** 1.2)
        points.append(points[-1] + out(angle, step * cos(lean), step * sin(lean)))
    for p in points:
        p.z = max(p.z, 0.008)
    return sc.leaf(points, FROND, width, (greens[0], greens[1], greens[1], greens[0]), mids=(0.25, 0.52, 0.76), fold=0.42)


def crozier(angle, height):
    """A young frond still rolled at the tip."""
    points = [out(angle, 0.006, -0.02), out(angle, 0.016, height * 0.45), out(angle, 0.022, height * 0.8)]
    centre = out(angle, 0.045, height * 0.8)
    for k in range(1, 7):
        turn = pi - k * pi / 3.2
        reach = 0.026 * (1 - k / 9)
        points.append(centre + out(angle, reach * cos(turn), reach * sin(turn)))
    return sc.stalk(points, 0.007, SHOOT, taper=0.55)


def small_fern(fronds, seed):
    rng = Random(seed)
    shells = [sc.spindle(Vector((0, 0, -0.05)), Vector((0, 0, 0.018)), 0.015, RUNNER, sides=4, waists=(0.8,))]
    turn = rng.uniform(0, 2 * pi)
    greens = ((GRASS, DEEP), (LIGHT, GRASS), (GRASS, DEEP), (DEEP, GRASS))
    for k in range(fronds):
        angle = turn + k * 2 * pi / fronds + rng.uniform(-0.3, 0.3)
        long = rng.uniform(0.15, 0.23)
        shells.append(frond(angle, long, rng.uniform(42, 68), rng.uniform(-42, -12), long * 0.33, greens[k % 4]))
    shells.append(crozier(turn + pi / fronds, 0.12 + 0.01 * (seed % 3)))
    return sized(shells, width=0.35, depth=0.05)


# ---- moss --------------------------------------------------------------------------------------------------------------------------------

def moss(radius, rings, spoke, domes, bumps, seed):
    """Merged low domes, two greens in drifts, small round cushions on them."""
    rng = Random(seed)
    outline = ragged(radius, rng, 0.17)
    places = []
    for spot, reach in scatter(domes, radius * 0.72, rng, centre_heavy=0.5):
        places.append((spot.x, spot.y, radius * rng.uniform(0.2, 0.34),
                       (1 - 0.35 * reach) * rng.uniform(0.6, 1.25)))
    tall = min(0.07, 0.03 + radius * 0.13)

    def height(x, y, f):
        best = max(h * sqrt(max(0.0, 1 - ((x - px) ** 2 + (y - py) ** 2) / (r * r * 1.4))) for px, py, r, h in places)
        return max(0.004, tall * best * (1 - f ** 4) + 0.008 * (1 - f) + rng.uniform(-0.002, 0.002))
    drift = sc.noise(seed + 3, radius * 0.7)
    fine = sc.noise(seed + 4, radius * 0.25)

    def colour(x, y, _z):
        value = drift(x, y) + 0.35 * fine(x, y)
        if value > 0.22:
            return SHOOT
        return GRASS if value > -0.05 else DEEP
    body = sheet(outline, rings, spoke, height, colour, rng, edge=-0.03)
    ground = Ground()
    ground.add([body])
    shells = [body]
    for k, (spot, _) in enumerate(scatter(bumps, radius * 0.75, rng, centre_heavy=0.5)):
        at = spot * min(1.0, 0.68 * outline(atan2(spot.y, spot.x)) / max(spot.length, 1e-6))
        big = rng.uniform(0.011, 0.02)
        cushion = stone(at, big * 2, (SHOOT, GRASS, LIGHT, DEEP)[k % 4], rng, flat=0.7, points=7)
        shells += ground.settle([cushion], sink=big * 0.5)
    return shells


def moss_patch(size, rings, spoke, domes, bumps, seed):
    return sized(moss(size / 2, rings, spoke, domes, bumps, seed), width=size, depth=0.035)


def flat_underside(body):
    """Close a sheet's underside with one face instead of the fan round its last point."""
    bottom = len(body.verts) - 1
    fan = [(loop, colour) for loop, colour in body.faces if bottom in loop]
    body.faces = [(loop, colour) for loop, colour in body.faces if bottom not in loop]
    body.faces.append(([loop[2] for loop, _ in fan][::-1], fan[0][1]))
    body.verts.pop()


def span(shell):
    return max((a - b).length for a in shell.verts for b in shell.verts)


def moss_strip(seed):
    """A run of small cushions of moss that grow into one another, as along the foot of a wall."""
    shells, cushions = [], []
    rng = Random(seed)
    for k in range(8):
        part = moss(rng.uniform(0.085, 0.11) * (1.0 - 0.25 * (k in (0, 7))), 4, 0.042, 3, 4, seed + 11 * k)
        flat_underside(part[0])
        cushions += part[1:]
        shells += moved(part, Matrix.Rotation(rng.uniform(0, 2 * pi), 3, "Z"), Vector((-0.42 + 0.12 * k, rng.uniform(-0.02, 0.02), 0)))
    least = sorted(cushions, key=span)[:10]           # the smallest cushions are left out: they hardly show
    kept = [s for s in shells if s not in least]
    return unstacked(sized(kept, width=(1.0, 0.17), depth=0.035))


# ---- earth ---------------------------------------------------------------------------------------------------------------------------------

def dry_tuft(spot, blades, rng):
    """A few short dry blades through the earth."""
    shells = []
    for _ in range(blades):
        foot = spot + out(rng.uniform(0, 2 * pi), rng.uniform(0.004, 0.02))
        lean = out(rng.uniform(0, 2 * pi), rng.uniform(0.2, 0.55), 1.0).normalized()
        shells.append(sc.blade([foot, foot + lean * rng.uniform(0.05, 0.1)], 0.01, 0.04, STRAW))
    return shells


def dirt_patch(size, rings, clods, pebbles, tufts, seed):
    rng = Random(seed)
    radius = size / 2
    outline = ragged(radius, rng, 0.17)
    swell = sc.noise(seed, size * 0.3)
    fine = sc.noise(seed + 1, size * 0.13)

    def height(x, y, f):
        rise = 0.013 + 0.005 * swell(x, y) + 0.003 * fine(x, y) + rng.uniform(-0.0015, 0.0015)
        return rise * min(1.0, (1 - f) * 3.2) - 0.002 * (f > 0.85)
    tone = sc.noise(seed + 2, size * 0.28)
    tone2 = sc.noise(seed + 5, size * 0.11)

    def colour(x, y, _z):
        value = tone(x, y) + 0.5 * tone2(x, y)
        if value > 0.6:
            return RUNNER
        return WOOD if value < -0.55 else DIRT
    earth = sheet(outline, rings, size / (rings * 1.7), height, colour, rng, edge=-0.02)
    ground = Ground()
    ground.add([earth])
    shells = [earth]
    for k, (spot, _) in enumerate(scatter(clods, radius * 0.6, rng)):
        clod = stone(spot, rng.uniform(0.03, 0.05 + size * 0.015), (DIRT, WOOD, DIRT)[k % 3], rng, flat=0.6)
        shells += ground.settle([clod], sink=0.008)
    for k, (spot, _) in enumerate(scatter(pebbles, radius * 0.64, rng, centre_heavy=0.5)):
        pebble = stone(spot, rng.uniform(0.02, 0.045), ROCK, rng, flat=0.55, points=6)
        shells += ground.settle([pebble], sink=0.006)
    for spot, _ in scatter(tufts, radius * 0.72, rng, centre_heavy=0.4):
        shells += dry_tuft(spot, rng.randint(4, 6), rng)
    return unstacked(sized(shells, width=size))


# ---- worn path -----------------------------------------------------------------------------------------------------------------------------

# the cross section where two pieces meet: (across, height), the same on both sides of the middle
JOINT = ((-0.36, -0.03), (-0.27, 0.016), (-0.13, 0.012), (0.0, 0.006), (0.13, 0.012), (0.27, 0.016), (0.36, -0.03))
PATH_FLOOR = -0.05
def straight_way(s):
    return Vector((2 * s - 1.0, 0, 0)), Vector((0, 1, 0))


def bend_way(s):
    """A quarter circle of radius 1 m about (-1, 1): in at (-1, 0), out at (0, 1)."""
    angle = -pi / 2 + s * pi / 2
    out_way = Vector((cos(angle), sin(angle), 0))
    return Vector((-1, 1, 0)) + out_way, -out_way


def edge_of(length, closed, seed):
    """The half width of the path at `s` on side -1 or 1: long shallow tongues that die away at the joints."""
    rng = Random(seed)
    phases = {side: (rng.uniform(0, 2 * pi), rng.uniform(0, 2 * pi)) for side in (-1, 1)}

    def half(side, s):
        along = s * length
        near = min(along, (length - along) if closed else 1.0)
        wave = 0.13 * sin(2 * pi * along / 0.8 + phases[side][0]) + 0.07 * sin(2 * pi * along / 0.37 + phases[side][1])
        return -JOINT[0][0] * (1 + wave * min(1.0, near / 0.15))
    return half


def trodden_section(half, s, inner, rng):
    """(across, height, along) of a cross section between the joints: JOINT, uneven, its edges at `half(side, s)`."""
    section = []
    for v, z in JOINT:
        wide = half(1 if v > 0 else -1, s) / -JOINT[0][0]
        across = v * wide if abs(v) > 0.2 else v * wide + rng.uniform(-0.025, 0.025)
        high = z + rng.uniform(-0.003, 0.003) if z > 0 else z
        section.append((across, high, rng.uniform(-0.02, 0.02) if inner else 0.0))
    return section


def cross_row(shell, centre, left, section):
    """The vertices of one cross section and the two on the floor under its edges."""
    tangent = Vector((left.y, -left.x, 0))
    row = [shell.vert(centre + left * across + tangent * along + Vector((0, 0, high))) for across, high, along in section]
    for k in (6, 0):
        under = shell.verts[row[k]].copy()
        under.z = PATH_FLOOR
        row.append(shell.vert(under))
    return row


def path_earth(way, half, stations, closed, seed):
    """The trodden strip along `way(s)`, s 0 to 1, all of one earth. Its joint ends (both if `closed`) are exactly JOINT."""
    rng = Random(seed)
    shell = sc.ThinShell()
    rows = []
    last = stations - 1
    for i in range(stations):
        s = i / last
        centre, left = way(s)
        if i == 0 or (closed and i == last):
            section = [(v, z, 0.0) for v, z in JOINT]
        else:
            section = trodden_section(half, s, i < last, rng)
        rows.append(cross_row(shell, centre, left, section))
    for a, b in zip(rows, rows[1:]):
        for k in range(len(a)):
            j = (k + 1) % len(a)
            shell.face((a[k], a[j], b[j]), DIRT)
            shell.face((a[k], b[j], b[k]), DIRT)
    shell.face(rows[0], DIRT)
    shell.face(rows[-1][::-1], DIRT)
    return shell


def clump(foot, tangent, left, blades, tall, rng, wide=0.018):
    """A tuft of grass about `foot`, drawn out along the path's edge."""
    shells = []
    for k in range(blades):
        at = foot + tangent * rng.uniform(-0.055, 0.055) + left * rng.uniform(-0.035, 0.035)
        at.z = 0.0
        lean = out(rng.uniform(0, 2 * pi), rng.uniform(0.15, 0.9), 1.0).normalized()
        colour = (GRASS, GRASS, DEEP, GRASS)[k % 4]
        shells.append(sc.blade([at, at + lean * tall * rng.uniform(0.65, 1.15)], wide, 0.05, colour))
    return shells


def rim_clumps(way, half, length, side, count, rng, inset=0.085):
    """`count` tufts standing on one edge of the path, half of each inside it; none stands in a joint."""
    shells = []
    first = inset / length
    for i in range(count):
        s = first + (1 - 2 * first) * (i + rng.uniform(0.25, 0.75)) / count
        if i in (0, count - 1):
            s = first if i == 0 else 1 - first
        centre, left = way(s)
        tangent = Vector((left.y, -left.x, 0))
        foot = centre + left * side * (half(side, s) - 0.05)
        shells += clump(foot, tangent, left, 8, (0.05, 0.1, 0.07, 0.13, 0.04)[(i * 2 + side) % 5], rng)
    return shells


def path_stones(ground, way, count, seed):
    rng = Random(seed)
    shells = []
    for k in range(count):
        centre, left = way((k + rng.uniform(0.2, 0.8)) / count)
        at = centre + left * rng.uniform(-0.2, 0.2)
        shells += ground.settle([stone(at, rng.uniform(0.022, 0.045), ROCK, rng, flat=0.5, points=6)], sink=0.008)
    return shells


END_LENGTH = 1.6                                # m: the end piece's earth, from its joint to the tip
NARROWS_OVER = 1.2                              # m: how far before the tip it starts to narrow
TIP_HALF = 0.1                                  # m: half the width where the rounded tip begins


def end_way(s):
    return straight_way(s * END_LENGTH / 2)


def end_half(wave):
    """The half width of the end piece at `along` metres from its joint, side -1 or 1: smoothly, unevenly narrower, a round tip."""
    def half(side, along):
        full = -JOINT[0][0]
        share = min(1.0, max(0.0, (along - (END_LENGTH - NARROWS_OVER)) / (NARROWS_OVER - TIP_HALF)))
        ease = share * share * (3 - 2 * share)
        uneven = 1 + (wave(side, along / END_LENGTH) / full - 1) * (1 - 0.6 * ease)
        wide = (full + (TIP_HALF - full) * ease) * uneven
        round_off = max(0.0, (along - (END_LENGTH - TIP_HALF)) / TIP_HALF)
        return wide * max(0.3, sqrt(max(0.0, 1 - round_off * round_off)))
    return half


def end_section(half, along, last, rng):
    """The end piece's cross section at `along` metres from its joint: (across, height, 0) points."""
    sink = min(1.0, max(0.0, (along - 0.4) / 1.1))
    section = []
    for v, z in JOINT:
        wide = half(1 if v > 0 else -1, along) / -JOINT[0][0]
        high = z * (1 - 0.69 * sink) if z > 0 else z * (1 - 0.85 * sink)
        if last:
            high = min(high, -0.002)
        jitter = rng.uniform(-0.015, 0.015) * min(1.0, wide) if 0 < along and abs(v) < 0.2 else 0.0
        section.append((v * wide + jitter, high, 0.0))
    return section


def end_earth(half, seed):
    """The earth of the end piece: JOINT at its joint, its sides sinking to the ground towards one blunt tip."""
    rng = Random(seed)
    shell = sc.ThinShell()
    alongs = (0.0, 0.14, 0.28, 0.42, 0.56, 0.7, 0.84, 0.98, 1.12, 1.26, 1.39, 1.5, 1.555, 1.59)
    rows = []
    for i, along in enumerate(alongs):
        centre, left = end_way(along / END_LENGTH)
        rows.append(cross_row(shell, centre, left, end_section(half, along, i == len(alongs) - 1, rng)))
    for a, b in zip(rows, rows[1:]):
        for k in range(len(a)):
            j = (k + 1) % len(a)
            shell.face((a[k], a[j], b[j]), DIRT)
            shell.face((a[k], b[j], b[k]), DIRT)
    shell.face(rows[0], DIRT)
    shell.face(rows[-1][::-1], DIRT)
    return shell


def end_grass(half, rng):
    """Clumps on both edges, closer together and further in towards the tip, and some over it."""
    shells = []
    alongs = (0.09, 0.27, 0.45, 0.62, 0.78, 0.92, 1.05, 1.16, 1.26, 1.35, 1.43, 1.5)
    for side in (-1, 1):
        for i, along in enumerate(alongs):
            centre, left = end_way(along / END_LENGTH)
            near = max(0.0, (along - 0.6) / 0.9)
            foot = centre + left * side * (half(side, along) - 0.05 - 0.02 * near)
            foot.x += rng.uniform(-0.02, 0.02) if i else 0.0
            shells += clump(foot, Vector((1, 0, 0)), left, 6, (0.05, 0.1, 0.07, 0.12, 0.06)[(i * 2 + side) % 5], rng)
    for k, (along, y) in enumerate(((1.22, 0.05), (1.31, -0.05), (1.4, 0.03), (1.47, -0.025), (1.54, 0.035), (1.58, -0.06),
                                    (1.63, 0.01), (1.6, 0.09),
                                    (1.36, 0.05), (1.44, 0.06), (1.51, -0.07), (1.55, -0.01), (1.26, -0.06))):
        foot = end_way(along / END_LENGTH)[0] + Vector((0, y, 0))
        shells += clump(foot, Vector((1, 0, 0)), Vector((0, 1, 0)), 6, (0.05, 0.08, 0.06)[k % 3], rng, wide=0.036)
    return shells


def path_end(seed):
    """The end piece: the path narrows to one blunt tip and the grass closes over it."""
    half = end_half(edge_of(END_LENGTH, False, seed))
    rng = Random(seed + 3)
    earth = end_earth(half, seed)
    ground = Ground()
    ground.add([earth])

    def stones_way(s):
        return end_way(s * 0.55)
    return [earth] + path_stones(ground, stones_way, 3, seed + 2) + end_grass(half, rng)


def worn_path(kind, seed):
    if kind == "end":
        return path_end(seed)
    way, length, counts = {"straight": (straight_way, 2.0, {-1: 11, 1: 11}), "bend": (bend_way, 1.57, {-1: 12, 1: 7})}[kind]
    half = edge_of(length, True, seed)
    rng = Random(seed + 3)
    earth = path_earth(way, half, 17, True, seed)
    ground = Ground()
    ground.add([earth])
    shells = [earth] + path_stones(ground, way, 4, seed + 2)
    for side, count in counts.items():
        shells += rim_clumps(way, half, length, side, count, rng)
    return shells


# ---- ivy -----------------------------------------------------------------------------------------------------------------------------------

# five points: (angle from the tip in degrees, reach as a share of half the width)
IVY = ((180, 0.4), (132, 0.86), (102, 0.7), (70, 1.02), (36, 0.7), (0, 1.25), (-36, 0.7), (-70, 1.02), (-102, 0.7), (-132, 0.86))


# the plainer outline of the dark leaves underneath: fewer corners, broader
SHADE = ((180, 0.4), (118, 0.88), (68, 1.0), (34, 0.76), (0, 1.2), (-34, 0.76), (-68, 1.0), (-118, 0.88))


def ivy_leaf(width, colour, rng, cup=0.22, shape=IVY):
    """A five-pointed leaf in the x-y plane, its tip towards -y, raised in the middle (+z), flat underneath, its foot at the origin."""
    half = width / 2
    shell = sc.ThinShell()
    centre = Vector((0, -half * 0.4, 0))
    edge = []
    for degrees, reach in shape:
        a = radians(degrees)
        r = half * reach * rng.uniform(0.9, 1.1)
        edge.append(shell.vert(centre + Vector((sin(a) * r, -cos(a) * r, 0))))
    top = shell.vert(centre + Vector((0, 0, half * cup)))
    for k, a in enumerate(edge):
        shell.face((top, a, edge[(k + 1) % len(edge)]), colour)
    shell.face(edge[::-1], colour)
    return shell


def ivy_colour(k, rng):
    return SHOOT if k % 9 == 4 else (GRASS, DEEP, GRASS, DEEP)[rng.randrange(4)]


def jagged_sheet(points, thick, place, colour):
    """A thin solid of shaded leaves under the leaves: a jagged outline of (u, v), laid into the world by `place(u, v, lift)`."""
    shell = sc.ThinShell()
    middle = [sum(p[i] for p in points) / len(points) for i in range(2)]
    edge = [shell.vert(place(u, v, thick * 0.4)) for u, v in points]
    inner = [shell.vert(place(middle[0] + (u - middle[0]) * 0.55, middle[1] + (v - middle[1]) * 0.55, thick)) for u, v in points]
    top = shell.vert(place(middle[0], middle[1], thick))
    under = shell.vert(place(middle[0], middle[1], 0.0))
    n = len(points)
    for k in range(n):
        j = (k + 1) % n
        shell.face((edge[k], edge[j], inner[j], inner[k]), colour)
        shell.face((inner[k], inner[j], top), colour)
        shell.face((edge[j], edge[k], under), colour)
    return shell


def jagged_round(count, rx, ry, rng):
    """Points of a round outline with a leaf tip at every other one."""
    points = []
    for k in range(count):
        angle = 2 * pi * (k + rng.uniform(-0.2, 0.2)) / count
        r = (1.0 if k % 2 == 0 else 0.76) * rng.uniform(0.85, 1.12)
        points.append((cos(angle) * rx * r, sin(angle) * ry * r))
    return points


def runner(points, radius=0.006):
    return sc.stalk(points, radius, RUNNER, taper=0.6)


def ivy_mat(seed):
    rng = Random(seed)
    ground = Ground()
    under = jagged_sheet(jagged_round(28, 0.27, 0.25, rng), 0.012, lambda u, v, lift: Vector((u, v, lift - 0.004)), PINE)
    ground.add([under])
    shells = [under]
    for k in range(5):
        angle = k * 2 * pi / 5 + rng.uniform(-0.3, 0.3)
        points = [out(0, 0.0, 0.012)]
        for step in (0.14, 0.28, 0.41):
            points.append(out(angle + rng.uniform(-0.25, 0.25), step, 0.008))
        points[-1].z = -0.04
        shells += ground.add([runner(points)])
    for k, (spot, reach) in enumerate(scatter(31, 0.33, rng, centre_heavy=0.5)):
        leaf = ivy_leaf(rng.uniform(0.11, 0.15) * (1.0 - 0.22 * reach), ivy_colour(k, rng), rng)
        turn = Matrix.Rotation(atan2(spot.y, spot.x) + pi / 2 + rng.uniform(-0.9, 0.9), 3, "Z")
        tip = Matrix.Rotation(radians(rng.uniform(-14, 14)), 3, "X")
        shells += ground.settle(moved([leaf], turn @ tip, spot + turn @ Vector((0, 0.04, 0))), sink=0.006)
    return sized(shells, width=0.8, depth=0.05)


def on_wall(origin, right, facing):
    """The place function of a wall: u along it, v up it, lift out from it."""
    return lambda u, v, lift: origin + right * u + UP * v + facing * lift


def held(leaf, start, radius=0.004):
    """A stalk from `start` into the middle of a leaf (between its top point and its flat underside)."""
    under = sum(leaf.verts[:-1], Vector()) / (len(leaf.verts) - 1)
    return sc.stalk([start, (leaf.verts[-1] + under) / 2], radius, RUNNER)


def hung_leaf(place, right, facing, spot, leaf, lift, rng, stand=(6, 24)):
    """Hang a leaf against a wall: its foot at `spot`, `lift` out, the tip down and standing `stand` degrees out."""
    basis = Matrix((right, UP, facing)).transposed()
    swing = Matrix.Rotation(rng.uniform(-0.8, 0.8), 3, "Z")
    tip = Matrix.Rotation(radians(rng.uniform(*stand)), 3, "X")
    at = place(spot[0], spot[1], lift)
    moved([leaf], basis @ swing @ tip, at)
    deepest = min((v - place(0, 0, 0)).dot(facing) for v in leaf.verts)
    moved([leaf], Matrix.Identity(3), facing * (lift - deepest))
    return leaf


def wall_ivy_outline(rng):
    """A ragged climbing shape, broad low and reaching up in two tongues: (u, v), v = 0 the ground."""
    corners = ((-0.38, -0.02), (-0.44, 0.2), (-0.34, 0.36), (-0.47, 0.55), (-0.3, 0.72), (-0.34, 0.95), (-0.21, 1.12), (-0.13, 0.86),
               (-0.02, 0.78), (0.07, 0.94), (0.18, 0.99), (0.22, 0.76), (0.34, 0.68), (0.42, 0.45), (0.3, 0.34), (0.45, 0.18),
               (0.36, -0.02), (0.1, 0.0))
    points = []
    for (u, v), (s, t) in zip(corners, corners[1:] + corners[:1]):
        points.append((u + rng.uniform(-0.02, 0.02), v))
        points.append(((u + s) / 2 * rng.uniform(0.8, 0.9), (v + t) / 2 + rng.uniform(-0.03, 0.03) * (v > 0.05)))
    return points


def inside_outline(point, outline):
    hits = False
    for (u0, v0), (u1, v1) in zip(outline, outline[1:] + outline[:1]):
        if (v0 > point[1]) != (v1 > point[1]) and point[0] < u0 + (u1 - u0) * (point[1] - v0) / (v1 - v0):
            hits = not hits
    return hits


def filled(outline, count, rng):
    """`count` places spread inside an outline: each the farthest from the others of some random tries."""
    lo = [min(p[i] for p in outline) for i in range(2)]
    hi = [max(p[i] for p in outline) for i in range(2)]
    spots = []
    while len(spots) < count:
        tries = []
        while len(tries) < 14:
            point = (rng.uniform(lo[0], hi[0]), rng.uniform(lo[1], hi[1]))
            if inside_outline(point, outline):
                tries.append(point)
        spots.append(max(tries, key=lambda t, have=tuple(spots): min([(t[0] - s[0]) ** 2 + (t[1] - s[1]) ** 2 for s in have] or [1])))
    return spots


def wall_runners(place, tops, rng):
    shells = []
    for k, (u, v) in enumerate(tops):
        foot = (rng.uniform(-0.1, 0.1), -0.05)
        points = [place(foot[0], foot[1], 0.0125)]
        for share in (0.3, 0.62, 1.0):
            points.append(place(foot[0] + (u - foot[0]) * share + rng.uniform(-0.06, 0.06) * (share < 1),
                                foot[1] + (v - foot[1]) * share, 0.0125))
        shells.append(runner(points, 0.008 if k < 2 else 0.006))
    return shells


def shade_leaves(place, right, facing, outline, count, rng, width):
    """Large dark leaves flat against the wall, well inside the outline: what shows in the gaps between the others."""
    middle = [sum(p[i] for p in outline) / max(1, len(outline)) for i in range(2)]
    inner = [(middle[0] + (u - middle[0]) * 0.74, v * 0.78) for u, v in outline]
    shells = []
    for u, v in filled(inner, count, rng):
        big = width * rng.uniform(0.9, 1.12)
        leaf = ivy_leaf(big, PINE, rng, cup=0.1, shape=SHADE)
        shells.append(hung_leaf(place, right, facing, (u, max(big * 0.9, v + big * 0.35)), leaf, 0.001, rng, stand=(1, 6)))
    return shells


def wall_of_leaves(place, right, facing, outline, count, under, tops, rng, width):
    """Runners, `under` dark leaves and `count` leaves hanging like tiles over one wall's outline."""
    shells = wall_runners(place, tops, rng) + shade_leaves(place, right, facing, outline, under, rng, width * 1.3)
    spots = sorted(filled(outline, count, rng), key=lambda s: s[1])
    for k, (u, v) in enumerate(spots):
        big = width * rng.uniform(0.82, 1.15)
        foot = (u, max(big * 0.95, v + big * 0.3))
        leaf = hung_leaf(place, right, facing, foot, ivy_leaf(big, ivy_colour(k, rng), rng), 0.004 + 0.0009 * (k % 9), rng)
        shells.append(leaf)
    return shells


def pressed(shells, plane_axis, limit):
    """Keep every point on the room side of a wall."""
    for n, shell in enumerate(shells):
        for p in shell.verts:
            p[plane_axis] = min(p[plane_axis], limit - 0.00045 * (n % 7))
    return shells


def ivy_wall(seed):
    rng = Random(seed)
    right, facing = Vector((1, 0, 0)), Vector((0, -1, 0))
    place = on_wall(Vector(), right, facing)
    tops = ((-0.2, 1.05), (0.14, 0.92), (-0.36, 0.52), (0.33, 0.45), (0.32, 0.15), (-0.33, 0.18))
    shells = wall_of_leaves(place, right, facing, wall_ivy_outline(rng), 42, 20, tops, rng, 0.165)
    points = verts_of(shells)
    lo_x, hi_x = min(p.x for p in points), max(p.x for p in points)
    top = max(p.z for p in points)
    for p in points:
        p.x = (p.x - (lo_x + hi_x) / 2) * 1.0 / (hi_x - lo_x)
        p.z *= 1.2 / top if p.z > 0 else 1.0
    return unstacked(snug(pressed(shells, 1, -0.0005)))


def post_leaf(angle, high, width, colour, rng, post_tree):
    """A leaf lying on the post's side at `angle`, tip down and out, on a short stalk if it does not reach the post."""
    facing = out(angle, 1.0)
    right = UP.cross(facing).normalized()
    at = facing * 0.064 + UP * high
    leaf = ivy_leaf(width, colour, rng)
    basis = Matrix((right, UP, facing)).transposed()
    turn = Matrix.Rotation(rng.uniform(-0.6, 0.6), 3, "Z") @ Matrix.Rotation(radians(rng.uniform(10, 30)), 3, "X")
    moved([leaf], basis @ turn, at + UP * width * 0.3)
    if tree_of(leaf).overlap(post_tree):
        return [leaf]
    return [held(leaf, facing * 0.035 + UP * (high + width * 0.1)), leaf]


def ivy_post(seed):
    rng = Random(seed)
    post = nat.Shell()
    rings = [[Vector((x * w, y * w, z)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
             for z, w in ((-0.08, 0.05), (1.06, 0.05), (1.1, 0.03))]
    post.loft(rings, lambda segment, _k: GREY if segment == 0 else PALE, caps=(GREY, PALE))
    shells = [post]
    post_tree = tree_of(post)
    helix = [out(k * pi / 3 - 0.5, 0.068, -0.05 + k * 0.052) for k in range(19)]
    shells.append(runner(helix, 0.011))
    for k in range(40):
        share = (k + 0.3) / 40
        angle = share * 6 * pi - 0.5 + rng.uniform(-1.2, 1.2)
        high = 0.01 + share * 0.86 + rng.uniform(-0.03, 0.03)
        shells += post_leaf(angle, high, rng.uniform(0.11, 0.15) * (1.08 - 0.3 * share), ivy_colour(k, rng), rng, post_tree)
    for k in range(5):
        angle = k * 1.3 + 0.4
        start = out(angle, 0.03, 0.02)
        tip = out(angle, 0.17 + 0.03 * (k % 2), -0.02)
        knee = start.lerp(tip, 0.55) + Vector((0, 0, 0.02))
        shells.append(runner([start, knee, tip], 0.006))
        leaf = ivy_leaf(0.085, ivy_colour(k, rng), rng)
        moved([leaf], Matrix.Rotation(angle + pi / 2, 3, "Z"), out(angle, 0.09, 0.02))
        shells += [leaf, held(leaf, knee - Vector((0, 0, 0.004)))]
    return shells


# the two walls of the corner piece: (outline, where the main runners go, the runners that reach out past the leaves)
CORNER_BACK = (((-0.62, -0.02), (-0.54, 0.24), (-0.68, 0.4), (-0.58, 0.64), (-0.66, 0.88), (-0.5, 1.06), (-0.42, 0.72),
                (-0.3, 0.84), (-0.2, 0.48), (-0.1, 0.62), (-0.005, 0.4), (-0.005, -0.02)),
               ((-0.5, 0.96), (-0.56, 0.42)),
               (((-0.5, 0.7), (-0.8, 0.86)), ((-0.22, 0.42), (-0.12, 0.86))))
CORNER_SIDE = (((0.005, -0.02), (0.005, 0.48), (0.12, 0.34), (0.2, 0.62), (0.3, 0.36), (0.42, 0.44), (0.4, 0.22), (0.56, 0.16),
                (0.52, -0.02)),
               ((0.19, 0.52), (0.46, 0.22)),
               (((0.34, 0.3), (0.66, 0.5)), ((0.08, 0.4), (0.06, 0.76))))


def reaching(place, right, facing, start, end, colour, rng):
    """A young runner that goes out past the rest, a small leaf at its end."""
    middle = ((start[0] + end[0]) / 2 + rng.uniform(-0.04, 0.04), (start[1] + end[1]) / 2 + 0.03)
    stem = runner([place(start[0], start[1], 0.008), place(middle[0], middle[1], 0.012), place(end[0], end[1], 0.01)], 0.006)
    leaf = hung_leaf(place, right, facing, (end[0], end[1] + 0.03), ivy_leaf(0.095, colour, rng), 0.004, rng)
    return [stem, leaf, held(leaf, place(end[0], end[1], 0.01))]


def ivy_corner(seed):
    """Two walls meet at the origin: one in the plane y = 0 (x below 0), one in x = 0 (y below 0)."""
    rng = Random(seed)
    walls = ((Vector((1, 0, 0)), Vector((0, -1, 0)), CORNER_BACK), (Vector((0, -1, 0)), Vector((-1, 0, 0)), CORNER_SIDE))
    shells = []
    for right, facing, (outline, tops, reaches) in walls:
        jag = []
        for (u, v), (s, t) in zip(outline, outline[1:] + outline[:1]):
            wall_edge = abs(u) < 0.01 and abs(s) < 0.01
            jag += [(u, v), ((u + s) / 2 * (1.0 if wall_edge else 0.82), (v + t) / 2)]
        place = on_wall(Vector(), right, facing)
        count, under = (31, 11) if outline is CORNER_BACK[0] else (17, 6)
        shells += wall_of_leaves(place, right, facing, jag, count, under, tops, rng, 0.16)
        for n, (start, end) in enumerate(reaches):
            shells += reaching(place, right, facing, start, end, (SHOOT, GRASS)[n % 2], rng)
    pressed(shells, 1, -0.0008)
    return snug(pressed(shells, 0, -0.0009))


# ---- bramble -------------------------------------------------------------------------------------------------------------------------------

# one three-part toothed leaf as one outline, (forward, side) as shares of its size, its foot on the cane
LOBES = ((-0.08, 0.0), (0.3, -0.72), (0.52, -0.2), (0.92, -0.34), (1.25, 0.0), (0.92, 0.34), (0.52, 0.2), (0.3, 0.72))


def bramble_leaf(node, angle, size, rng, colour):
    """A three-part leaf as one thin solid of 14 triangles, growing from `node`, tipped to any side."""
    way, side = out(angle, 1.0), out(angle + pi / 2, 1.0)
    roll, rise = rng.uniform(-0.6, 0.6), rng.uniform(-0.25, 0.55)
    shell = sc.ThinShell()

    def point(forward, across, lift):
        return node + (way * forward + side * across + UP * (across * roll + forward * rise + lift)) * size
    edge = [shell.vert(point(f, a, 0.08 if a else 0.0)) for f, a in LOBES]
    top = shell.vert(point(0.45, 0.0, -0.03))
    for k, a in enumerate(edge):
        shell.face((top, a, edge[(k + 1) % len(edge)]), colour)
    shell.face(edge[::-1], colour)
    return shell


def berries(node, colour, rng):
    """A small cluster of round fruit on a short stalk."""
    top = node + out(rng.uniform(0, 2 * pi), 0.025, 0.045)
    shells = [sc.needle(node, top, 0.008, CANE)]
    for k in range(3):
        at = top + out(k * 2.1, 0.012, 0.0)
        shells.append(sc.ball(at, 0.017, (colour,), long=1.1))
    return shells


def cane_points(start, end, height, rng, steps=6):
    """An arch from one place on the ground to another, rooted at both."""
    side = (end - start).cross(UP).normalized()
    sway = rng.uniform(-0.12, 0.12) * (end - start).length
    points = []
    for i in range(steps + 1):
        t = i / steps
        rise = height * (1 - (2 * t - 1) ** 2) ** 0.6 if 0 < i < steps else -0.05
        points.append(start.lerp(end, t) + side * sway * sin(pi * t) + Vector((0, 0, rise)))
    return points


def cane(points, radius, rng, thorns):
    shells = [sc.stalk(points, radius, CANE, taper=0.7)]
    line = sc.Line(points)
    for k in range(thorns):
        share = 0.1 + 0.8 * (k + 0.5) / thorns
        at = line.at(share)
        way = (line.at(min(1.0, share + 0.05)) - line.at(share - 0.05)).normalized()
        off = way.orthogonal().normalized()
        off = Matrix.Rotation(rng.uniform(0, 2 * pi), 3, way) @ off
        shells.append(sc.needle(at + off * radius * 0.3, at + off * (radius + 0.022) - way * 0.008, 0.009, CANE))
    return shells


def side_shoot(node, angle, size, rng, colour):
    """A short shoot off a cane with a leaf at its end and one half way."""
    tip = node + out(angle, size * rng.uniform(0.3, 0.7), size * rng.uniform(0.45, 0.85))
    return [sc.needle(node, tip, 0.011, CANE), bramble_leaf(tip.lerp(node, 0.08), angle + rng.uniform(-0.6, 0.6), size, rng, colour),
            bramble_leaf(node.lerp(tip, 0.5), angle + pi / 2 + rng.uniform(-0.5, 0.5), size * 0.85, rng, colour)]


def dressed(points, leaves, fruit, size, rng, shift):
    """Leaves from end to end of a cane, out to both sides and across it, side shoots, and berry clusters."""
    line = sc.Line(points)
    way = points[-1] - points[0]
    heading = atan2(way.y, way.x)
    shells = []
    for k in range(leaves):
        share = 0.04 + 0.92 * (k + rng.uniform(0.3, 0.7)) / leaves
        angle = heading + (pi / 2 if (k + shift) % 2 else -pi / 2) + rng.uniform(-1.3, 1.3)
        node, colour = line.at(share), (DEEP, GRASS, GRASS)[(k + shift) % 3]
        shells.append(bramble_leaf(node, angle, size * rng.uniform(0.8, 1.15), rng, colour))
        if k % 3 == 1:
            shells += side_shoot(node, angle + pi + rng.uniform(-0.6, 0.6), size, rng, colour)
    for k in range(fruit):
        shells += berries(line.at(rng.uniform(0.3, 0.75)), (RED, BLACK)[(k + shift // 2) % 2], rng)
    return shells


def clear_of_ground(shells):
    """A leaf that would reach under the ground lies on it instead."""
    for p in verts_of(shells):
        p.z = max(p.z, 0.004)
    return shells


def bramble_bush(radius, canes, leaves, fruit, high, size, seed, thorns):
    rng = Random(seed)
    shells = []
    for k in range(canes):
        angle = k * pi / canes + rng.uniform(-0.25, 0.25) + (pi if k % 2 else 0)
        start = out(angle, radius * rng.uniform(0.55, 0.95))
        end = out(angle + pi + rng.uniform(-0.7, 0.7), radius * rng.uniform(0.5, 0.95))
        points = cane_points(start, end, high * (1.0, 0.45, 0.75)[k % 3], rng, steps=5)
        shells += cane(points, 0.006 + radius * 0.005, rng, thorns)
        shells += clear_of_ground(dressed(points, leaves, fruit if k % 2 == 0 else 0, size, rng, k))
    for k in range(3):
        node = out(k * 2.2 + rng.uniform(-0.4, 0.4), radius * 0.45, 0.03)
        shells.append(sc.needle(Vector((node.x * 0.9, node.y * 0.9, -0.05)), node + Vector((0, 0, 0.012)), 0.014, CANE))
        shells += clear_of_ground([bramble_leaf(node, k * 2.2 + turn, size, rng, DEEP) for turn in (0.0, 2.1, 4.2)])
    return shells


def bramble(size, canes, leaves, fruit, high, leaf_size, thorns, seed):
    shells = bramble_bush(size * 0.42, canes, leaves, fruit, high, leaf_size, seed, thorns)
    return unstacked(snug(sized(shells, width=size, depth=0.07)))


def bramble_strip(seed):
    """A tangle along x: canes of differing reach and height that cross one another."""
    rng = Random(seed)
    shells = []
    for k in range(12):
        x0 = -1.0 + k * 0.125 + (rng.uniform(-0.04, 0.04) if k else 0.0)
        x1 = 1.0 if k == 11 else min(1.0, x0 + rng.uniform(0.4, 0.85))
        start = Vector((x0, rng.uniform(-0.24, 0.24), 0))
        end = Vector((x1, rng.uniform(-0.24, 0.24), 0))
        if k % 2:
            start, end = end, start
        high = (0.36, 0.14, 0.27, 0.1, 0.43)[k % 5] * rng.uniform(0.85, 1.15)
        points = cane_points(start, end, high, rng, steps=4)
        if k % 2 == 0:
            points[-1].z = high * rng.uniform(0.7, 1.2)
        shells += cane(points, 0.011, rng, 1)
        shells += clear_of_ground(dressed(points, 4, 1 if k % 3 == 0 else 0, 0.19, rng, k))
        low = sc.Line(points).at(rng.uniform(0.12, 0.3))
        shells += clear_of_ground([bramble_leaf(low, rng.uniform(0, 2 * pi), 0.19, rng, DEEP)])
    return unstacked(snug(sized(shells, width=(2.0, 0.65), depth=0.1)))


# ---- low shrubs ----------------------------------------------------------------------------------------------------------------------------

HUMPS = ((-0.13, -0.06, 0.16, 1.0), (0.14, -0.08, 0.14, 0.78), (0.06, 0.14, 0.15, 0.9))
HEATHER_TOP = 0.22


def hump_height(x, y):
    """The height of the heather cushion's merging humps, as a share of the highest."""
    return max(h * max(0.0, 1 - ((x - px) ** 2 + (y - py) ** 2) / (r * r * 1.7)) ** 0.55 for px, py, r, h in HUMPS)


def spread_on(dome, count, lowest, rng):
    """`count` places on the dome from `lowest` up, each the farthest from the others of some random tries."""
    spots = []
    while len(spots) < count:
        tries = []
        while len(tries) < 24:
            angle, reach = rng.uniform(0, 2 * pi), 0.31 * sqrt(rng.random())
            hit = dome.ray_cast(Vector((cos(angle) * reach, sin(angle) * reach, 1.0)), DOWN)[0]
            if hit is not None and hit.z >= lowest:
                tries.append(hit)
        spots.append(max(tries, key=lambda t, have=tuple(spots): min([(t - s).length_squared for s in have] or [1])))
    return spots


def heather_spikes(dome, count, clumps, rng):
    """Upright flower spikes rooted 1 cm inside the cushion; their colours in loose clumps: 60 % violet, 20 % each purple and pink."""
    spots = spread_on(dome, count, 0.22 * HEATHER_TOP, rng)
    order = sorted(range(count), key=lambda i: clumps(spots[i].x, spots[i].y) + rng.uniform(-0.08, 0.08))
    colours = dict.fromkeys(order, VIOLET)
    fifth = count // 5
    colours.update(dict.fromkeys(order[:fifth], PINK))
    colours.update(dict.fromkeys(order[count - fifth:], GRAPE))
    shells = []
    for i, hit in enumerate(spots):
        lean = radians(rng.uniform(5, 32))         # so that each shows its side from above too
        way = out(rng.uniform(0, 2 * pi), sin(lean), cos(lean))
        base = hit - Vector((0, 0, 0.01))
        shells.append(sc.needle(base, base + way * rng.uniform(0.065, 0.09), 0.034, colours[i]))
    return shells


def heather(seed):
    """A flat lumpy cushion, green at the foot and in flower on top, with a close stand of upright flower spikes over it."""
    rng = Random(seed)

    def height(x, y, f):
        return HEATHER_TOP * max(0.3, hump_height(x, y)) * max(0.0, 1 - f ** 3) ** 0.7 + rng.uniform(-0.006, 0.006)

    def colour(_x, _y, z):
        if z < 0.42 * HEATHER_TOP:
            return DEEP
        return rng.choice((GRAPE, VIOLET, VIOLET, SHOOT))       # blossom deep between the spikes
    cushion = sheet(ragged(0.29, rng, 0.17), 5, 0.13, height, colour, rng, edge=-0.025)
    return [cushion] + heather_spikes(tree_of(cushion), 195, sc.noise(seed, 0.11), rng)


# a feathery spray: side twigs that point forward, both sides
SPRAY = ((0.1, 0.1), (0.3, 0.85), (0.24, 0.14), (0.48, 1.0), (0.42, 0.16), (0.66, 0.85), (0.6, 0.16), (0.82, 0.62), (0.78, 0.14),
         (0.94, 0.34))


def bough(angle, low, length, colour, rng):
    """A flat bough from the middle: it rises a little from `low` and its tip droops."""
    points = [Vector((0, 0, low))]
    for share, rise in ((0.34, 0.04), (0.7, 0.035), (1.0, -0.012)):
        at = out(angle + rng.uniform(-0.12, 0.12), length * share, low + rise)
        points.append(at)
    return sc.leaf(points, SPRAY, length * 0.58, (colour, colour, PINE, colour), mids=(0.4, 0.75), fold=0.16)


def juniper(seed):
    rng = Random(seed)
    shells = [sc.spindle(Vector((0, 0, -0.05)), Vector((0, 0, 0.13)), 0.018, RUNNER, sides=4, waists=(0.7,))]
    turn = rng.uniform(0, 2 * pi)
    tiers = ((5, 0.012, 0.47, 0.0), (3, 0.06, 0.36, 0.7), (2, 0.12, 0.25, 0.2))
    n = 0
    for count, low, length, off in tiers:
        for k in range(count):
            angle = turn + off + k * 2 * pi / count + rng.uniform(-0.25, 0.25)
            shells.append(bough(angle, low + 0.008 * k, length * rng.uniform(0.78, 1.15), (PINE, SAGE)[n % 2], rng))
            n += 1
    return sized(clear_of_ground(shells[1:]) + shells[:1], width=0.9, height=0.25, depth=0.05)


def twig_leaf(at, angle, rise, length, colour, rng):
    way = out(angle, cos(rise), sin(rise))
    points = [at - way * 0.008, at + way * length]
    return sc.leaf(points, ((0.5, 1.0),), length * 0.66, (colour, colour, DEEP, colour), mids=(0.5,),
                   fold=rng.uniform(0.25, 0.45))


def leaf_cluster(centre, turn, colours, rng):
    """Three short shoots from the end of a twig and ten small leaves on them."""
    shells = []
    spots = [centre] * 4
    for k in range(3):
        tip = centre + out(turn + k * 2 * pi / 3, 0.11, rng.uniform(-0.04, 0.06))
        shells.append(sc.needle(centre, tip, 0.012, BARK))
        spots += [tip, centre.lerp(tip, 0.55)]
    for n, at in enumerate(spots):
        angle = turn + n * sc.GOLDEN + rng.uniform(-0.3, 0.3)
        shells.append(twig_leaf(at, angle, radians(rng.uniform(-22, 55)), rng.uniform(0.1, 0.125), colours[n % 2], rng))
    return shells


def leafy_shrub(seed):
    """A rounded crown of leaf clusters, wider than high, the twigs only glimpsed under it."""
    rng = Random(seed)
    fork = Vector((0.01, -0.01, 0.04))
    shells = [sc.stalk([Vector((0, 0, -0.05)), fork], 0.028, BARK, sides=5, taper=0.8)]
    places = [(0.0, 0.0, 0.38)]
    places += [(cos(a) * 0.14, sin(a) * 0.14, 0.3) for a in (0.3, 2.4, 4.5)]
    places += [(cos(a) * 0.22, sin(a) * 0.22, 0.17) for a in (1.3, 2.9, 4.4, 6.0)]
    for k, place in enumerate(places):
        centre = Vector(place) + Vector((rng.uniform(-0.02, 0.02), rng.uniform(-0.02, 0.02), 0))
        middle = fork.lerp(centre, 0.5) + out(k * 2.0, 0.02)
        shells.append(sc.stalk([fork, middle, centre], 0.011, BARK, taper=0.45))
        colours = ((GRASS, SHOOT), (GRASS, DEEP), (LIGHT, GRASS))[k % 3]
        shells += leaf_cluster(centre, k * 1.7, colours, rng)
    return sized(clear_of_ground(shells[1:]) + shells[:1], width=0.75, height=0.5, depth=0.05)


def bare_shrub(seed):
    """Dense forking twigs from a few stems, no leaves."""
    rng = Random(seed)
    shells = []

    def grow(start, way, length, radius, colour, depth):
        end = start + way * length
        end.z = max(end.z, 0.03)
        shells.append(sc.stalk([start - way * radius, end], radius, colour, taper=0.65))
        if depth == 0:
            return
        turn = rng.uniform(0, 2 * pi)
        for k, share in enumerate((1.0, 0.55 if depth % 2 else 0.75)):
            off = way.orthogonal().normalized()
            off = Matrix.Rotation(turn + k * 2.6, 3, way) @ off
            new = (way * 0.8 + off * rng.uniform(0.5, 0.8) + Vector((0, 0, 0.22))).normalized()
            grow(start.lerp(end, share), new, length * rng.uniform(0.68, 0.85), radius * 0.66, colour, depth - 1)
    for k in range(5):
        angle = k * 2 * pi / 5 + rng.uniform(-0.3, 0.3)
        way = out(angle, rng.uniform(0.35, 0.8), 1.0).normalized()
        grow(out(angle, 0.03, -0.03), way, 0.2, 0.016, (BARK, DEAD, BARK)[k % 3], 3)
    return sized(shells, width=0.6, height=0.5, depth=0.05)


# ---- the models -----------------------------------------------------------------------------------------------------------------------------

MODELS = (
    ("LeafLitter01", "LeafLitter_01", leaf_litter, (32, 0.22, 0.5, 1.05, 11)),
    ("LeafLitter02", "LeafLitter_02", leaf_litter, (44, 0.46, 1.0, 1.45, 23)),
    ("LeafLitter03", "LeafLitter_03", leaf_heap, (31,)),
    ("Twigs01", "Twigs_01", twigs, (5, 0.13, 0.5, (0.22, 0.34), 0.011, 41)),
    ("Twigs02", "Twigs_02", twigs, (10, 0.27, 0.9, (0.3, 0.55), 0.015, 53)),
    ("Gravel01", "Gravel_01", gravel, (68, 0.25, 0.5, 0.075, 61)),
    ("Gravel02", "Gravel_02", gravel, (74, 0.5, 1.0, 0.12, 73)),
    ("PineNeedles01", "PineNeedles_01", pine_needles, (137, 0.23, 0.5, 0.11, 83)),
    ("PineNeedles02", "PineNeedles_02", pine_needles, (187, 0.46, 1.0, 0.16, 97, 62)),
    ("SmallFern01", "SmallFern_01", small_fern, (6, 101)),
    ("SmallFern02", "SmallFern_02", small_fern, (5, 113)),
    ("SmallFern03", "SmallFern_03", small_fern, (6, 128)),
    ("Moss01", "Moss_01", moss_patch, (0.3, 7, 0.036, 9, 14, 131)),
    ("Moss02", "Moss_02", moss_patch, (0.6, 8, 0.062, 18, 22, 149)),
    ("Moss03", "Moss_03", moss_strip, (151,)),
    ("Ivy01", "Ivy_01", ivy_mat, (163,)),
    ("Ivy02", "Ivy_02", ivy_wall, (179,)),
    ("Ivy03", "Ivy_03", ivy_post, (181,)),
    ("Ivy04", "Ivy_04", ivy_corner, (193,)),
    ("Bramble01", "Bramble_01", bramble, (0.6, 4, 7, 1, 0.27, 0.11, 0, 211)),
    ("Bramble02", "Bramble_02", bramble, (1.2, 5, 8, 1, 0.45, 0.18, 2, 223)),
    ("Bramble03", "Bramble_03", bramble_strip, (227,)),
    ("LowShrub01", "LowShrub_01", heather, (229,)),
    ("LowShrub02", "LowShrub_02", juniper, (233,)),
    ("LowShrub03", "LowShrub_03", leafy_shrub, (239,)),
    ("LowShrub04", "LowShrub_04", bare_shrub, (241,)),
    ("DirtPatch01", "DirtPatch_01", dirt_patch, (0.6, 6, 9, 8, 5, 251)),
    ("DirtPatch02", "DirtPatch_02", dirt_patch, (1.2, 8, 12, 10, 8, 257)),
    ("DirtPatch03", "DirtPatch_03", dirt_patch, (2.0, 10, 20, 16, 14, 263)),
    ("WornPath01", "WornPath_01", worn_path, ("straight", 271)),
    ("WornPath02", "WornPath_02", worn_path, ("bend", 277)),
    ("WornPath03", "WornPath_03", worn_path, ("end", 281)),
)


def built(name, make, args):
    p = lib.Prop(name)
    for shell in make(*args):
        shell.commit(p)
    return p


for _key, _id, _make, _args in MODELS:
    piece(_key)(lambda n=f"NT_{_id}", m=_make, a=_args: built(n, m, a))


if __name__ == "__main__":
    lib.run(PIECES, "Nature")
