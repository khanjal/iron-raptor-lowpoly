"""Terrain pieces: cliffs, rock arches, cave mouths, dunes, snow drifts, craters, hill pieces and mud.

Run:  blender --python art/scripts/nature_terrain.py
Sizes, budgets and parts are in docs/assets/briefs/nature-terrain.md (group 9). Front is -Y, everything stands on z = 0.
A piece that butts against another ends flat on the grid with the shared outline; a piece that lies on open ground thins to a rim
of at most 2 cm.

Parts (w x d x h in m; every row is one closed solid unless it says otherwise):

| Model | Part, size | Sits on / attaches to |
|---|---|---|
| Cliff_01, _02 | face with joints, ledges, two greys and turf tongues, 3.0 x 1.2 x 3.0 (one loft) + 4 fallen blocks | floor, blocks sunk in the face; ends on x = +-1.5 |
| Cliff_Corner_01 | the same profile turned through 90 degrees, 1.2 x 1.2 x 3.0, + 4 fallen blocks | floor; ends on x = -0.6 and y = 0.6 |
| RockArch_01 | two unequal legs and a thin span, 5.0 x 1.6 x 3.6 (one sweep) | floor |
| RockArch_02 | tower, buttress and pointed opening, 3.6 x 1.8 x 4.2 (one sweep) | floor |
| CaveMouth_01 | mound, pointed mouth and 2 m passage, 4.4 x 3.0 x 3.3 (one shell) + 3 slabs | slabs sunk in the mound |
| CaveMouth_02 | roof slab over a wide low mouth, 4.0 x 2.2 x 2.2 (one shell) + 3 fallen blocks | floor |
| Dune_01, _02 | height section swept along the crest, 6.0 x 4.5 x 1.1 and 6.0 x 2.6 x 0.8 | floor |
| SnowDrift_01 | swell with a curled crest, 3.0 x 1.8 x 0.6 | floor |
| SnowDrift_02 | rounded mound + 6 flat clods, 1.8 x 1.4 x 0.9 | clods sink into the core |
| Crater_01, _02 | rim and bowl height field, 5.0 x 5.0 x 0.5 and 2.2 x 2.0 x 0.3 + stones | stones sink into the apron |
| Hill_Slope_01, _Corner_01 | ramp 3.0 x 3.0 x 1.0, and the same profile turned round a corner | floor; ends on the grid |
| Hill_Mound_01 | knoll 4.5 x 3.6 x 1.0 + one stone | stone sinks into the knoll |
| MudPatch_01 | mud sheet with puddle and two boot dents, 2.0 x 1.5 x 0.05 | floor |
| MudPatch_02 | rutted strip with tyre tread, 2.4 x 1.0 x 0.07 | floor |
"""

import sys
from math import cos, pi, radians, sin
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fresh_lib as lib
import nature_lib as nat
from fresh_lib import Prop
import bmesh
from mathutils import Euler, Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt, normal

STONE, WORN, FOOT = "rock", "hair_grey", "shingle"
TURF, LEAF = "grass", "leaf_dark"
SAND, BAND, RED = "tan", "tan_uniform", "terracotta"
DRY, RIPPLE = "stucco", "laminate"
SECOND = "concrete"
SNOW, SNOW_SHADE = "label_white", "siding_grey"
MUD, EARTH = "dark_brown", "dirt"
DARK = "rubber"

PIECES, piece = lib.registry()


def lerp(a, b, t):
    return a + (b - a) * t


# ---- cliffs ------------------------------------------------------------------------------------------------------------------------

# the shared end outline of the straight and corner pieces: (height, y of the face), foot to turf top
PROFILE = ((0.0, -0.52), (0.55, -0.47), (1.05, -0.44), (1.1, -0.25), (1.95, -0.19), (2.0, -0.01), (2.76, 0.04), (2.8, -0.09),
           (3.0, -0.03))
BACK = 0.6


def cliff_colour(band):
    """The colour of the face between two rows of PROFILE: steep rock, or the turf at the top."""
    return TURF if band >= 6 else STONE


def straight_colour(_segment, k):
    """The colour round a section of a straight cliff: the face's bands, the turf of the top, then the back and the bottom in rock."""
    top = len(PROFILE) - 1
    if k == top:
        return TURF
    return cliff_colour(k) if k < top else STONE


def column(z1, z2, d, hang=0.0):
    """The nine (height, y) rows of one block of cliff: ledge heights z1 and z2, the face's y below, between and above them (`d`),
    and how far the turf hangs down over it. Two equal depths make no ledge."""
    low, middle, high = d
    edge = 2.76 - hang
    return [(0.0, low), (0.5, low + 0.02), (z1, low + 0.05), (z1 + 0.05, middle), (z2, middle + 0.05), (z2 + 0.05, high),
            (edge, high + 0.03), (edge + 0.04, high - 0.11), (3.0, high - 0.05)]


def cliff_station(x, spec, shift=(0.0, 0.0, 0.0)):
    """One upright section of a straight cliff: the face rows, then the back. `shift` moves it sideways below, between and above
    the ledges, so that a joint breaks at every one."""
    face = [Vector((x + shift[min(max(row - 1, 0) // 2, 2)], max(y, -0.6), z)) for row, (z, y) in enumerate(spec)]
    return face + [Vector((x, BACK, 3.0)), Vector((x, BACK, 0.0))]


def shared_column():
    return [(z, y) for z, y in PROFILE]


def joint(x, shift, before, after, open_tiers=(True, True, True)):
    """An upright joint as three sections: the edge of the block before it, the groove's bottom, the edge of the block after it.
    In a tier that is not open the groove closes up and the joint ends at the ledge."""
    edges, bottom = [], []
    for row, ((z_a, y_a), (z_b, y_b)) in enumerate(zip(before, after)):
        open_here = open_tiers[min(max(row - 1, 0) // 2, 2)] and row < 7
        bottom.append(((z_a + z_b) / 2, (y_a + y_b) / 2 + (0.17 if open_here else 0.0)))
        edges.append(0.06 if open_here else 0.012)
    stations = []
    for side, spec in ((-1, before), (0, bottom), (1, after)):
        station = cliff_station(x, spec, shift)
        for row in range(len(PROFILE)):
            station[row].x += side * edges[row]
        stations.append(station)
    return stations


def ledge_tops(shell):
    """Rock faces that look up are worn pale."""
    for face in shell.faces:
        if face[1] == STONE and abs(normal([shell.verts[i] for i in face[0]]).z) > 0.7:
            face[1] = WORN


def second_grey(shell, seed):
    """A fifth of the rock facets, whole ones, take a second grey. The back and the flat ends (more than four corners) stay."""
    facets = [face for face in shell.faces
              if face[1] == STONE and len(face[0]) <= 4 and any(shell.verts[i].y < BACK - 1e-6 for i in face[0])]
    for face in Random(seed).sample(facets, len(facets) // 5):
        face[1] = SECOND


def scree(p, stones):
    """Fallen blocks leaning on the face: (x, front y, size, turn, lean, seed)."""
    for x, front, size, turn, lean, seed in stones:
        points = block((0, 0, 0), size, turn, seed)
        tip = Matrix.Rotation(radians(-lean), 3, "X")
        points = nat.foot([tip @ pt for pt in points])
        low = min(pt.y for pt in points)
        nat.add_stone(p, [pt + Vector((x, front - low, 0.0)) for pt in points], STONE, top=WORN, flatten=2.0)


def cliff(name, stations, seed, stones):
    p = Prop(name)
    shell = nat.Shell().loft(stations, straight_colour, caps=(STONE, STONE))
    ledge_tops(shell)
    second_grey(shell, seed)
    shell.commit(p)
    scree(p, stones)
    return p


def plain(x, spec):
    """A section in the middle of a block, for a tongue of turf."""
    return cliff_station(x, spec)


@piece("Cliff01")
def cliff_first():
    """Four blocks, 0.45 to 1.15 m wide, their ledges at different heights, scree at the foot and turf hanging over."""
    end = shared_column()
    a = column(0.75, 1.85, (-0.3, -0.19, 0.0), 0.12)
    b = column(1.35, 2.2, (-0.34, -0.05, 0.08), 0.3)
    c = column(1.0, 1.65, (-0.18, -0.16, 0.04), 0.06)
    d = column(0.65, 2.1, (-0.36, -0.22, -0.1), 0.2)
    stations = [cliff_station(-1.5, end)]
    stations += joint(-0.98, (0.12, -0.08, 0.1), a, b)
    stations += joint(-0.42, (-0.18, 0.1, -0.1), b, c, (True, True, False))
    stations.append(plain(0.12, column(1.0, 1.65, (-0.22, -0.2, 0.0), 0.34)))
    stations += joint(0.74, (-0.14, 0.16, -0.12), c, d)
    stations.append(plain(1.12, column(0.65, 2.1, (-0.32, -0.2, -0.08), 0.03)))
    stations.append(cliff_station(1.5, end))
    stones = ((-0.92, -0.6, (0.62, 0.5, 0.55), 12, 14, 901), (-0.45, -0.57, (0.38, 0.32, 0.27), -30, 8, 902),
              (0.62, -0.6, (0.7, 0.48, 0.42), -14, 12, 903), (1.08, -0.56, (0.3, 0.3, 0.3), 40, 16, 904))
    return cliff("NT_Cliff_01", stations, 931, stones)


@piece("Cliff02")
def cliff_second():
    """A broken-out block: the middle of one column is cut far back under an overhang."""
    end = shared_column()
    a = column(1.25, 2.15, (-0.3, -0.15, -0.02), 0.08)
    b = column(0.7, 2.0, (-0.34, 0.16, -0.22), 0.28)
    c = column(1.5, 2.25, (-0.24, -0.14, 0.06), 0.14)
    stations = [cliff_station(-1.5, end)]
    stations += joint(-0.82, (-0.14, 0.12, -0.08), a, b)
    stations.append(plain(-0.2, column(0.6, 1.95, (-0.3, 0.26, -0.24), 0.12)))
    stations += joint(0.38, (0.16, -0.1, 0.1), b, c)
    stations.append(plain(0.98, column(1.5, 2.25, (-0.3, -0.18, 0.03), 0.34)))
    stations.append(cliff_station(1.5, end))
    stones = ((-0.9, -0.6, (0.45, 0.44, 0.4), 20, 14, 911), (-0.18, -0.6, (0.68, 0.5, 0.45), -8, 6, 912),
              (0.3, -0.58, (0.3, 0.3, 0.25), 35, 10, 913), (0.9, -0.6, (0.55, 0.46, 0.62), -24, 12, 914))
    return cliff("NT_Cliff_02", stations, 932, stones)


def turned(u, z, depth):
    """A point of the face that looks to +X: `u` along y, the depth as for the front face."""
    return Vector((-depth, u, z))


@piece("CliffCorner01")
def cliff_corner():
    """The same profile round an outer corner: level rings from the inner edge along both faces, scree on both."""
    p = Prop("NT_Cliff_Corner_01")
    left = column(1.3, 1.8, (-0.3, -0.18, -0.02), 0.22)
    corner = column(0.8, 2.15, (-0.42, -0.3, -0.12), 0.1)
    right = column(1.05, 1.7, (-0.28, -0.12, 0.02), 0.28)
    tiers = (0.07, -0.07, 0.04)
    rings = []
    for row, (z, y) in enumerate(PROFILE):
        shift = tiers[min(max(row - 1, 0) // 2, 2)]
        open_here = 0.14 if row < 7 else 0.0
        (za, ya), (zc, yc), (zb, yb) = left[row], corner[row], right[row]
        u = -0.2 + shift
        rings.append([Vector((-0.6, BACK, z)), Vector((-0.6, y, z)), Vector((u - 0.05, ya, za)),
                      Vector((u, (ya + yc) / 2 + open_here, (za + zc) / 2)), Vector((u + 0.05, yc, zc)),
                      Vector((-yc, yc, zc)), turned(-u - 0.05, zc, yc), turned(-u, (zc + zb) / 2, (yc + yb) / 2 + open_here),
                      turned(-u + 0.05, zb, yb), Vector((-y, BACK, z))])
    n = len(rings[0])
    shell = nat.Shell().loft(rings, lambda band, k: STONE if k in (0, n - 1) else cliff_colour(band), caps=(STONE, TURF))
    ledge_tops(shell)
    second_grey(shell, 933)
    shell.commit(p)
    scree(p, ((-0.3, -0.6, (0.42, 0.42, 0.46), 14, 12, 923), (0.14, -0.58, (0.3, 0.3, 0.26), -30, 10, 924)))
    for centre, size, turn, seed in (((0.38, 0.22, 0.0), (0.44, 0.5, 0.4), 16, 925), ((0.42, -0.2, 0.0), (0.34, 0.32, 0.28), -22, 926)):
        points = block(centre, size, turn, seed)
        over = max(pt.x for pt in points) - 0.6
        nat.add_stone(p, [pt - Vector((max(over, 0.0), 0.0, 0.0)) for pt in points], STONE, top=WORN, flatten=2.0)
    return p


# ---- arches ------------------------------------------------------------------------------------------------------------------------

# round a section: (share from the inner face to the outer one, share of the half depth)
SECTION = ((0.0, -0.62), (0.2, -1.0), (0.62, -1.06), (1.0, -0.62), (1.0, 0.6), (0.66, 1.0), (0.24, 1.04), (0.0, 0.62))


def arch_ring(station, rng, shake):
    """A section of an arch between its inner (x, z) and outer (x, z) points, half `depth` to front and back."""
    inner, outer, depth = station
    ring = []
    for t, ky in SECTION:
        x, z = lerp(inner[0], outer[0], t), lerp(inner[1], outer[1], t)
        if t > 0:
            x += rng.uniform(-shake, shake)
            z += rng.uniform(-shake, shake) if z > 0 else 0.0
        ring.append(Vector((x, ky * depth * (1 + rng.uniform(-0.16, 0.16)), z)))
    return ring


def strata(shell, levels, colour_of, soft):
    """Cut a shell along the level planes and colour every face by the height of its middle, so the beds are in the surface."""
    bm = bmesh.new()
    verts = [bm.verts.new(v) for v in shell.verts]
    for loop, _colour in shell.faces:
        bm.faces.new([verts[i] for i in loop])
    for level in levels:
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, dist=0.012, plane_co=(0, 0, level), plane_no=(0, 0, 1))
    for v in bm.verts:
        if any(abs(v.co.z - level) < 0.015 for level in soft):
            v.co.y *= 0.82                                       # a soft bed has weathered back under the harder ones
    bm.verts.index_update()
    out = nat.Shell()
    for v in bm.verts:
        out.vert(v.co)
    for f in bm.faces:
        out.face([v.index for v in f.verts], colour_of(f.calc_center_median().z))
    bm.free()
    return out


def bedded(levels, colours):
    def colour_of(z):
        return colours[sum(1 for level in levels if z > level)]
    return colour_of


def arch(name, stations, size, seed, levels, colours, soft, shake=0.1):
    p = Prop(name)
    rng = Random(seed)
    rings = [arch_ring(s, rng, shake) for s in stations]
    nat.fit([pt for r in rings for pt in r], size)
    shell = nat.Shell().loft(rings, colours[0], caps=(colours[0], colours[0]))
    strata(shell, levels, bedded(levels, colours), soft).commit(p)
    return p


@piece("RockArch01")
def arch_sandstone():
    """Two legs widening to the ground, a nearly flat top with one step and an uneven arch under it, in sandstone with two red beds."""
    stations = (((-0.8, 0.0), (-2.5, 0.0), 0.82), ((-0.92, 1.0), (-2.37, 1.0), 0.74), ((-1.02, 1.85), (-2.27, 2.0), 0.68),
                ((-0.84, 2.45), (-2.18, 3.14), 0.62), ((-0.15, 2.86), (-1.5, 3.6), 0.54), ((0.42, 2.8), (0.45, 3.58), 0.46),
                ((0.6, 2.74), (0.6, 3.26), 0.44), ((1.0, 2.6), (1.6, 3.34), 0.5), ((1.38, 2.18), (2.24, 2.9), 0.54),
                ((1.45, 1.7), (2.31, 1.85), 0.56), ((1.41, 0.95), (2.39, 0.95), 0.62), ((1.3, 0.0), (2.5, 0.0), 0.7))
    return arch("NT_RockArch_01", stations, (5.0, 1.6, 3.6), 201, (0.78, 1.0, 2.22, 2.32), (BAND, RED, SAND, RED, SAND),
                (0.78, 1.0, 2.22, 2.32), shake=0.04)


@piece("RockArch02")
def arch_stack():
    """A sea stack: the tower rises past the pointed opening and a buttress leans into it."""
    stations = (((-0.56, 0.0), (-1.82, 0.0), 0.9), ((-0.62, 1.0), (-1.7, 1.0), 0.8), ((-0.54, 2.05), (-1.52, 2.35), 0.72),
                ((-0.25, 2.5), (-1.66, 3.72), 0.7), ((0.05, 2.85), (-0.95, 4.25), 0.6), ((0.22, 2.95), (-0.1, 4.08), 0.55),
                ((0.45, 2.6), (0.3, 3.05), 0.34), ((0.78, 2.02), (1.22, 2.5), 0.34), ((0.86, 1.0), (1.6, 1.15), 0.46),
                ((0.9, 0.0), (1.82, 0.0), 0.6))
    return arch("NT_RockArch_02", stations, (3.6, 1.8, 4.2), 202, (0.45, 1.5, 1.75, 3.2),
                (FOOT, STONE, STONE, STONE, WORN), (1.5, 1.75))


# ---- cave mouths -------------------------------------------------------------------------------------------------------------------

def mouth_shell(chain, colours, hollow):
    """A rock mound with a blind passage: `chain` is a list of open rows from the back of the outside, over the front and down the
    passage to its end, each running from the floor on the left over to the floor on the right. `colours` has one per gap, and
    `hollow` is the point the middle of the back wall is pushed back to."""
    shell = nat.Shell()
    ids = [[shell.vert(pt) for pt in row] for row in chain]
    for a, b, colour in zip(ids, ids[1:], colours):
        for k in range(len(a) - 1):
            shell.face((a[k], a[k + 1], b[k + 1], b[k]), colour)
    shell.face(ids[0], colours[0])
    end, middle = ids[-1], shell.vert(hollow)
    for k in range(len(end) - 1):
        shell.face((end[k], end[k + 1], middle), "black")
    shell.face([row[0] for row in ids] + [middle] + [row[-1] for row in reversed(ids)], FOOT)
    return shell


def outline_row(points, y, rng, shake):
    """An (x, z) outline set at depth y, shaken; its ends stay on the floor."""
    row = []
    for x, z in points:
        dz = rng.uniform(-shake, shake) if z > 0 else 0.0
        row.append(Vector((x + rng.uniform(-shake, shake), y + rng.uniform(-shake, shake), z + dz)))
    return row


def passage(opening, y, wide, high):
    return [Vector((x * wide, y, z * high)) for x, z in opening]


def leaned(row, lean):
    """Lay a row back: the higher a point, the further in."""
    for pt in row:
        pt.y += lean * pt.z
    return row


def slab(p, centre, size, rot, seed):
    """A big flat slab of rock, tilted (degrees about x, y, z) and sunk into the mound."""
    spin = Euler([radians(a) for a in rot], "XYZ").to_matrix()
    points = block((0.0, 0.0, -size[2] / 2), size, 0, seed)
    stone = [spin @ pt + Vector(centre) for pt in points]
    nat.add_stone(p, stone, STONE, top=WORN, flatten=2.0)


@piece("CaveMouth01")
def cave_mouth():
    """A rock mound running out to the ground, a leaning pointed arch of a mouth and a passage 2 m deep that goes dark."""
    p = Prop("NT_CaveMouth_01")
    rng = Random(301)
    opening = ((-1.1, 0.0), (-1.14, 1.05), (-1.08, 1.96), (-0.8, 2.36), (0.3, 2.48), (0.82, 2.3), (1.07, 1.45), (1.1, 0.0))
    face = ((-2.15, 0.0), (-1.75, 0.85), (-1.5, 1.95), (-0.9, 2.55), (0.2, 2.85), (1.05, 2.45), (1.45, 1.35), (2.1, 0.0))
    middle = ((-2.2, 0.0), (-1.9, 0.9), (-1.35, 1.95), (-0.75, 2.95), (0.15, 3.0), (1.05, 2.5), (1.65, 1.25), (2.2, 0.0))
    rear = ((-1.85, 0.0), (-1.62, 0.9), (-1.38, 1.85), (-0.72, 2.45), (0.15, 2.5), (0.85, 2.2), (1.4, 1.2), (1.75, 0.0))
    foot_line = ((-1.45, 0.85), (-1.15, 1.2), (-0.75, 1.38), (-0.3, 1.5), (0.2, 1.46), (0.65, 1.34), (1.05, 1.1), (1.35, 0.75))
    back = [Vector((x, y, 0.0)) for x, y in foot_line]
    chain = [back, outline_row(rear, 0.8, rng, 0.12), outline_row(middle, -0.1, rng, 0.14),
             leaned(outline_row(face, -1.15, rng, 0.1), 0.2), leaned(passage(opening, -1.4, 1.0, 1.0), 0.2),
             passage(opening, -0.55, 0.99, 0.99), passage(opening, 0.08, 0.96, 0.98), passage(opening, 0.55, 0.9, 0.93)]
    chain[5] = leaned(chain[5], 0.06)
    for row in chain[1:4]:
        for pt in row:
            pt.z *= 1.1                                          # the mound stands high enough to walk into
    colours = [STONE, STONE, STONE, STONE, STONE, FOOT, DARK]
    shell = mouth_shell(chain, colours, (0.18, 0.76, 0.8))
    nat.fit(shell.verts, (4.4, 3.0, 3.3))
    shell.commit(p, top=WORN, up=0.75)
    slab(p, (0.05, -0.82, 2.93), (1.9, 0.75, 0.32), (-12, 7, 4), 321)
    slab(p, (-1.76, -0.7, 1.12), (1.35, 0.75, 0.36), (-18, -55, 14), 322)
    slab(p, (1.73, -0.45, 1.0), (1.4, 0.8, 0.34), (-15, 50, -16), 323)
    return p


def block(centre, size, turn, seed):
    """A fallen block: a box with every corner knocked about, lying on the floor."""
    rng = Random(seed)
    spin = Matrix.Rotation(radians(turn), 3, "Z")
    points = []
    for x in (-0.5, 0.5):
        for y in (-0.5, 0.5):
            for z in (0.0, 1.0):
                k = Vector((rng.uniform(0.7, 1.0), rng.uniform(0.7, 1.0), rng.uniform(0.72, 1.0) if z else 1.0))
                local = Vector((x * size[0] * k.x, y * size[1] * k.y, z * size[2] * k.z))
                points.append(spin @ local + Vector(centre))
    return points


@piece("CaveMouth02")
def cave_shelter():
    """A thick roof slab jutting over a wide low mouth, a shallow back and three fallen blocks."""
    p = Prop("NT_CaveMouth_02")
    rng = Random(302)
    opening = ((-1.4, 0.0), (-1.5, 0.55), (-1.4, 1.05), (-1.05, 1.3), (-0.3, 1.4), (0.5, 1.34), (1.1, 1.22), (1.42, 0.95),
               (1.45, 0.45), (1.35, 0.0))
    under = ((-1.68, 0.0), (-1.82, 0.6), (-1.92, 1.22), (-1.2, 1.36), (-0.35, 1.48), (0.55, 1.42), (1.2, 1.3), (1.88, 1.16),
             (1.72, 0.55), (1.65, 0.0))
    top = ((-1.85, 0.0), (-1.98, 0.7), (-2.0, 1.75), (-1.35, 2.1), (-0.4, 2.2), (0.5, 2.05), (1.25, 2.12), (1.95, 1.7),
           (1.9, 0.7), (1.8, 0.0))
    back = ((-1.65, 0.0), (-1.6, 0.45), (-1.4, 0.95), (-1.0, 1.3), (-0.3, 1.35), (0.45, 1.45), (1.0, 1.25), (1.35, 0.95),
            (1.55, 0.45), (1.6, 0.0))
    jut = outline_row(top, -0.82, rng, 0.05)
    drip = outline_row(under, -0.86, rng, 0.03)
    lip = passage(opening, -0.55, 1.0, 1.0)
    for row in (jut, drip):
        for k in (0, 1, 8, 9):
            row[k].y = -0.6
    jut[2].y = jut[7].y = -0.95
    drip[2].y = drip[7].y = -0.95
    foot_line = ((-1.55, 0.7), (-1.3, 0.95), (-0.95, 1.1), (-0.55, 1.18), (-0.05, 1.12), (0.45, 1.2), (0.9, 1.05), (1.3, 0.92),
                 (1.5, 0.8), (1.6, 0.55))
    ground = [Vector((x, y, 0.0)) for x, y in foot_line]
    chain = [ground, outline_row(back, 0.78, rng, 0.08), outline_row(top, 0.1, rng, 0.12), jut, drip, lip,
             passage(opening, -0.1, 0.95, 0.95), passage(opening, 0.3, 0.86, 0.84), passage(opening, 0.6, 0.7, 0.66)]
    colours = [STONE, STONE, STONE, STONE, FOOT, STONE, FOOT, DARK]
    shell = mouth_shell(chain, colours, (0.05, 0.76, 0.5))
    stones = [block((-1.72, -0.86, 0), (0.62, 0.5, 0.42), 24, 311), block((-1.38, -1.02, 0), (0.36, 0.32, 0.22), -30, 312),
              block((1.66, -0.74, 0), (0.55, 0.48, 0.36), -18, 313)]
    nat.fit(shell.verts + [pt for s in stones for pt in s], (4.0, 2.2, 2.2))
    shell.commit(p, top=WORN, up=0.75)
    for stone in stones:
        nat.add_stone(p, stone, STONE, top=WORN)
    return p


# ---- dunes and the snow drift ------------------------------------------------------------------------------------------------------

def pointed(rings, colour, end_colour):
    """A loft whose first and last rings are each drawn to one tip on the floor, so a thin end has no hair-thin faces."""
    shell = nat.Shell().loft(rings[1:-1], colour, caps=(end_colour, end_colour))
    caps = shell.faces[-2:]
    del shell.faces[-2:]
    for (loop, shade), ring in zip(caps, (rings[0], rings[-1])):
        tip = sum(ring, Vector()) / len(ring)
        at = shell.vert((tip.x, tip.y, 0.0))
        shell.faces.extend([[a, b, at], shade] for a, b in zip(loop, loop[1:] + loop[:1]))
    return shell


def barchan_ring(t):
    """A section across the crescent at t (-1 to 1 from horn to horn): wind from -Y, the slip face turned to +Y. The horn at +X
    reaches 0.6 m further than the other."""
    a = abs(t)
    reach = 2.35 if t > 0 else 1.72
    height = max(1.1 * (1 - a ** 2) ** 1.3, 0.012)
    crest = -0.15 + reach * a ** 2
    front = -2.25 + (reach + 2.1) * a ** 2.4
    back = crest + 1.3 * height + 0.04
    if a >= 0.9:
        back = min(back, -0.15 + reach + 0.1)                  # the two foot lines close in at a horn's tip
    x = 3.0 * t
    return [Vector((x, front, 0.0)), Vector((x, front + 0.05, 0.01)), Vector((x, lerp(front, crest, 0.45), height * 0.5)),
            Vector((x, lerp(front, crest, 0.78), height * 0.87)), Vector((x, crest, height)),
            Vector((x, back - 0.03, 0.012)), Vector((x, back, 0.0))]


@piece("Dune01")
def dune_crescent():
    """A barchan: a long windward slope, a sharp crest and a darker steep slip face between two unequal horns."""
    p = Prop("NT_Dune_01")
    shares = (-1.0, -0.93, -0.83, -0.68, -0.5, -0.3, -0.1, 0.1, 0.3, 0.5, 0.68, 0.83, 0.93, 1.0)
    rings = [barchan_ring(t) for t in shares]
    nat.fit([pt for r in rings for pt in r], (6.0, 4.5, 1.1))
    pointed(rings, lambda _s, k: BAND if k in (4, 5) else DRY, DRY).commit(p)
    return p


def ridge_ring(x):
    """A section of the S-curved ridge at x: the long rippled slope to -Y, the sharp crest, the steep side to +Y. The ripples
    thin out toward 0.8 m from either end."""
    u = x / 3.0
    taper = max(1 - u * u, 0.0) ** 0.55
    height = max(0.8 * taper * (1 + 0.08 * sin(x * 2.3)), 0.012)
    crest = 0.55 * sin(pi * u)
    front = crest - 0.06 - 1.35 * taper
    back = crest + 0.05 + 0.62 * taper
    full = min(max((2.65 - abs(x)) / 1.4, 0.4), 1.0)
    ring = [Vector((x, front, 0.0)), Vector((x, front + 0.03, 0.008))]
    for middle, width in RIPPLES:
        for share in (middle - width * full / 2, middle + width * full / 2):
            ring.append(Vector((x, lerp(front, crest, share), height * share ** 1.3)))
    return ring + [Vector((x, crest, height)), Vector((x, back - 0.02, 0.012)), Vector((x, back, 0.0))]


# (share of the way up the windward slope, width as a share of it) of each ripple
RIPPLES = ((0.15, 0.09), (0.32, 0.04), (0.5, 0.13), (0.68, 0.05), (0.83, 0.08))


@piece("Dune02")
def dune_ridge():
    """A long ridge with one S-curved sharp crest from end to end, its steep side always to the back, five ripples."""
    p = Prop("NT_Dune_02")
    stations = (-3.0, -2.65, -2.2, -1.25, -0.4, 0.45, 1.3, 2.2, 2.65, 3.0)
    rings = [ridge_ring(x) for x in stations]
    nat.fit([pt for r in rings for pt in r], (6.0, 2.6, 0.8))

    def colour(segment, k):
        rippled = k in (2, 4, 6, 8, 10) and max(abs(stations[segment + 1]), abs(stations[segment + 2])) <= 2.2
        return RIPPLE if rippled else DRY
    pointed(rings, colour, DRY).commit(p)
    return p


@piece("SnowDrift01")
def snow_swell():
    """A wind drift: a long smooth front, the crest curling over a hollow lee side."""
    p = Prop("NT_SnowDrift_01")
    # (x, height, size of the section front to back, shift in y)
    spine = ((-1.5, 0.02, 0.25, -0.2), (-1.2, 0.3, 0.66, -0.06), (-0.75, 0.55, 0.9, 0.08), (-0.2, 0.6, 1.0, 0.1),
             (0.35, 0.47, 0.92, -0.04), (0.85, 0.32, 0.8, -0.18), (1.25, 0.16, 0.55, -0.24), (1.5, 0.02, 0.22, -0.25))
    # (y, z) round a section: the back foot, up to the sharp crest, the lip hanging over the front and the hollow under it
    section = ((0.95, 0.0), (0.88, 0.02), (0.55, 0.3), (0.2, 0.68), (-0.14, 1.0), (-0.52, 0.86), (-0.56, 0.68), (-0.16, 0.7),
               (-0.06, 0.34), (-0.34, 0.0))
    rings = []
    for x, h, wide, shift in spine:
        rings.append([Vector((x, y * wide + shift, max(z * h, 0.0))) for y, z in section])
    nat.fit([pt for r in rings for pt in r], (3.0, 1.8, 0.6))
    shade = (6, 7, 8)                                              # under the lip
    pointed(rings, lambda _s, k: SNOW_SHADE if k in shade else SNOW, SNOW).commit(p)
    return p


def clod(tree, at, width, turn, seed):
    """A rounded flattened clod lying on the slope at (x, y) of the heap, two thirds of its height inside it."""
    rng = Random(seed)
    high = width * 0.42
    point, slope, _face, _far = tree.ray_cast(Vector((at[0], at[1], 3.0)), Vector((0.0, 0.0, -1.0)))
    lie = Vector((0.0, 0.0, 1.0)).rotation_difference(slope).to_matrix() @ Matrix.Rotation(radians(turn), 3, "Z")
    middle = point - slope * (high / 6)
    points = []
    for level, radius in ((-0.5, 0.7), (0.0, 1.0), (0.5, 0.66)):
        for u, v in nat.outline(6, rng, 0.1):
            points.append(middle + lie @ Vector((u * radius * width / 2, v * radius * width * 0.46, level * high)))
    return nat.foot(points)


@piece("SnowDrift02")
def snow_heap():
    """A shovelled heap: a rounded mound with six flat clods, mostly sunk in it."""
    p = Prop("NT_SnowDrift_02")
    shape = nat.outline(9, Random(411), 0.16)
    core = [nat.ring(shape, 0.0, 0.9, 0.7), nat.ring(shape, 0.32, 0.76, 0.58), nat.ring(shape, 0.6, 0.55, 0.42, (0.04, 0.02)),
            nat.ring(shape, 0.78, 0.32, 0.25, (0.06, 0.03)), nat.ring(shape, 0.86, 0.12, 0.1, (0.07, 0.03))]
    shell = nat.Shell().loft(core, SNOW, caps=(SNOW, SNOW))
    tree = BVHTree.FromPolygons(shell.verts, [loop for loop, _colour in shell.faces])
    # (x, y, width, turn)
    lumps = ((-0.5, -0.26, 0.54, 20), (0.18, -0.4, 0.5, -35), (0.52, 0.06, 0.48, 70), (0.06, 0.38, 0.54, 10),
             (-0.46, 0.2, 0.46, -60), (-0.06, -0.04, 0.52, 35))
    clods = [clod(tree, (x, y), width, turn, 420 + i) for i, (x, y, width, turn) in enumerate(lumps)]
    nat.fit(shell.verts + [pt for points in clods for pt in points], (1.8, 1.4, 0.9))
    shell.commit(p)
    for points in clods:
        nat.add_stone(p, points, SNOW, flatten=2.0)
    return p


# ---- craters and the knoll ---------------------------------------------------------------------------------------------------------

def polar_rings(n, seed, stations, rough=0.1, reach=None):
    """Closed rings round the middle for a height field: `stations` are (radius, height, unevenness of the height), rim first.
    `reach` stretches the outer rings at single angles (thrown rays)."""
    rng = Random(seed)
    angles = [2 * pi * (k + rng.uniform(-0.2, 0.2)) / n for k in range(n)]
    bumps = [1 + rng.uniform(-rough, rough) for _ in range(n)]
    rings = []
    for i, (radius, z, uneven) in enumerate(stations):
        ring = []
        for k, a in enumerate(angles):
            r = radius * bumps[k] * (1 + rng.uniform(-rough, rough) / 3)
            if reach and i < 3:
                r *= reach.get(k, 1.0)
            ring.append(Vector((r * cos(a), r * sin(a), z * (1 + rng.uniform(-uneven, uneven)))))
        rings.append(ring)
    return rings


def stone_on(p, at, size, seed, colour, top=None):
    """A small stone or clod sunk into the surface at (x, y, z of its foot)."""
    foot = (at[0], at[1], max(at[2], 0.0))
    nat.add_stone(p, block(foot, (size, size * 0.8, size * 0.62), seed * 37 % 180, seed), colour, top=top, flatten=2.0)


def ray_angles(count, seed):
    """Four angles for each of `count` rays: the two sides of its tongue and, between them, the two edges of its streak."""
    rng = Random(seed)
    out = []
    for k in range(count):
        middle = 2 * pi * (k + rng.uniform(-0.12, 0.12)) / count
        out += [middle - 0.2, middle - 0.065, middle + 0.065, middle + 0.2]
    return out


@piece("Crater01")
def crater_impact():
    """A raised uneven rim round a bowl, seven narrow streaks of thrown earth running out into low tongues, and stones."""
    p = Prop("NT_Crater_01")
    rng = Random(501)
    angles = ray_angles(7, 504)
    bumps = [1 + rng.uniform(-0.04, 0.04) for _ in angles]
    lengths = (0.24, 0.08, 0.32, 0.14, 0.2, 0.06, 0.28)
    # (radius, height, unevenness of the height, share of a tongue's length this ring reaches out by)
    stations = ((2.05, 0.0, 0.0, 1.0), (1.84, 0.09, 0.2, 0.45), (1.45, 0.45, 0.2, 0.0), (1.2, 0.32, 0.18, 0.0),
                (0.74, 0.08, 0.2, 0.0), (0.32, 0.025, 0.0, 0.0))
    rings = []
    for radius, z, uneven, reach in stations:
        ring = []
        for k, a in enumerate(angles):
            share = 1.0 if k % 4 in (1, 2) else 0.45                # the sides go part of the way, so the tongue's end is blunt
            r = radius * bumps[k] + lengths[k // 4] * reach * share
            ring.append(Vector((r * cos(a), r * sin(a), z * (1 + rng.uniform(-uneven, uneven)))))
        rings.append(ring)
    nat.fit([pt for r in rings for pt in r], (5.0, 5.0, 0.5))

    def colour(segment, k):
        if segment >= 3 or (segment < 2 and k % 4 == 1):
            return MUD
        return EARTH
    nat.Shell().loft(rings, colour, caps=(MUD, MUD)).commit(p)
    spots = ((0, 0.5, 0.24), (4, 0.2, 0.17), (7, 0.75, 0.3), (12, 0.3, 0.2), (15, 0.55, 0.15), (19, 0.8, 0.26), (24, 0.35, 0.18))
    for i, (k, t, size) in enumerate(spots):
        at = rings[1][k].lerp(rings[2][k], t)
        stone_on(p, (at.x, at.y, at.z - size * 0.2), size, 520 + i, STONE, WORN)
    return p


@piece("Crater02")
def crater_blast():
    """A small blast hole: a scorched middle and clods of earth thrown round its rim."""
    p = Prop("NT_Crater_02")
    n = 15
    stations = ((1.05, 0.0, 0.0), (1.0, 0.012, 0.0), (0.78, 0.2, 0.3), (0.6, 0.15, 0.25), (0.38, 0.04, 0.2), (0.16, 0.02, 0.0))
    rings = polar_rings(n, 502, stations, rough=0.13)
    nat.fit([pt for r in rings for pt in r], (2.2, 2.0, 0.23))

    def colour(segment, k):
        if segment >= 3:
            return "black"
        if segment == 2 or (segment == 1 and k % 4 == 0):
            return MUD
        return EARTH
    nat.Shell().loft(rings, colour, caps=(MUD, "black")).commit(p)
    rng = Random(503)
    for i in range(10):
        k = (i * 4 + 1) % n
        t = rng.uniform(0.0, 0.9)
        at = rings[1][k].lerp(rings[2][k], t) if i % 3 else rings[2][k]
        size = rng.uniform(0.11, 0.23)
        stone_on(p, (at.x, at.y, at.z - size * 0.22), size, 530 + i, MUD if i % 2 else EARTH)
    return p


@piece("HillMound01")
def hill_mound():
    """A free grass knoll, humped off its middle, with a stone breaking through one flank."""
    p = Prop("NT_Hill_Mound_01")
    stations = ((2.1, 0.0, 0.0), (2.04, 0.015, 0.0), (1.68, 0.26, 0.3), (1.18, 0.68, 0.2), (0.62, 0.93, 0.08), (0.24, 1.0, 0.03))
    rings = polar_rings(13, 601, stations, rough=0.15)
    for i, ring in enumerate(rings):
        for pt in ring:
            pt.x += 0.09 * i
            pt.y += 0.045 * i
    nat.fit([pt for r in rings for pt in r], (4.5, 3.6, 1.0))
    dark = ((1, 2), (1, 3), (2, 2), (1, 8), (3, 9))
    nat.Shell().loft(rings, lambda s, k: LEAF if (s, k) in dark else TURF, caps=(TURF, TURF)).commit(p)
    at = rings[2][8].lerp(rings[3][8], 0.45)
    points = nat.rock_points((0.85, 0.7, 0.55), 611, 7, depth=(0.88, 1.05), sink=0.18)
    tip = Matrix.Rotation(radians(14), 3, "X")
    nat.add_stone(p, [tip @ pt + Vector((at.x, at.y, at.z - 0.3)) for pt in points], STONE, top=WORN)
    return p


# ---- modular hill pieces -----------------------------------------------------------------------------------------------------------

# the slope's cross-section, shared by both pieces: (distance out from the high edge, height)
SLOPE = ((0.0, 1.0), (0.7, 0.9), (1.5, 0.52), (2.3, 0.13), (3.0, 0.0))


@piece("HillSlope01")
def hill_slope():
    """A grass ramp from the floor at the front to 1 m at the back, both ends the same outline."""
    p = Prop("NT_Hill_Slope_01")
    stations = []
    for x, swell in ((-1.5, 0.0), (-0.6, 0.06), (0.35, -0.05), (1.5, 0.0)):
        ring = [Vector((x, 1.5 - out, z + (swell if 0 < z < 1 else 0.0))) for out, z in SLOPE]
        stations.append(ring + [Vector((x, 1.5, 0.0))])
    nat.Shell().loft(stations, lambda _s, k: EARTH if k >= 4 else TURF, caps=(EARTH, EARTH)).commit(p)
    return p


@piece("HillCorner01")
def hill_corner():
    """The same slope swung round the high back-left corner, so it falls to the front and to the right."""
    p = Prop("NT_Hill_Corner_01")
    shell = nat.Shell()
    steps = 6
    top = shell.vert((-1.5, 1.5, 1.0))
    base = shell.vert((-1.5, 1.5, 0.0))
    arcs = []
    for k in range(steps + 1):
        a = -pi / 2 + pi / 2 * k / steps
        way = Vector((cos(a), sin(a), 0)) if 0 < k < steps else Vector((k // steps, k // steps - 1, 0))
        arc = [top]
        for i, (out, z) in enumerate(SLOPE[1:], 1):
            swell = 0.04 * sin(k * 2.4 + i) if 0 < k < steps and i > 1 and z > 0 else 0.0
            arc.append(shell.vert((-1.5 + way.x * out, 1.5 + way.y * out, z + swell)))
        arcs.append(arc)
    for a, b in zip(arcs, arcs[1:]):
        shell.face((top, a[1], b[1]), TURF)
        for i in range(1, len(SLOPE) - 1):
            shell.face((a[i], a[i + 1], b[i + 1], b[i]), TURF)
        shell.face((base, b[-1], a[-1]), EARTH)
    for arc in (arcs[0], arcs[-1]):
        shell.face(arc + [base], EARTH)
    shell.commit(p)
    return p


# ---- mud ---------------------------------------------------------------------------------------------------------------------------

def sheet(p, loops, colour_of):
    """A thin ground sheet: the first loop is its outline, the others are lines inside it, every point (x, y, z). It is triangulated
    flat, coloured by where each triangle's middle lies, and closed below at z = 0."""
    points = [Vector(pt) for loop in loops for pt in loop]
    edges, start = [], 0
    for loop in loops:
        edges += [(start + i, start + (i + 1) % len(loop)) for i in range(len(loop))]
        start += len(loop)
    flat = [pt.to_2d() for pt in points]
    outline = list(range(len(loops[0])))
    _co, _e, faces, origin, _oe, _of = delaunay_2d_cdt(flat, edges, [outline], 1, 1e-6)
    shell = nat.Shell()
    top = [shell.vert(pt) for pt in points]
    low = [shell.vert((points[i].x, points[i].y, 0.0)) for i in outline]
    for face in faces:
        ids = [origin[i][0] for i in face]
        middle = sum((points[i] for i in ids), Vector()) / len(ids)
        shell.face([top[i] for i in ids], colour_of(middle))
    for i in outline:
        j = (i + 1) % len(outline)
        shell.face((top[i], top[j], low[j], low[i]), EARTH)
    shell.face(low[::-1], EARTH)
    shell.commit(p)


def inside(point, loop):
    hit = False
    for (ax, ay, _), (bx, by, _) in zip(loop, loop[1:] + loop[:1]):
        if (ay > point.y) != (by > point.y) and point.x < ax + (bx - ax) * (point.y - ay) / (by - ay):
            hit = not hit
    return hit


def boot(centre, turn, scale, z):
    """The print of a boot sole, 0.30 by 0.11: broad toe, waist, heel."""
    shape = ((-0.15, -0.042), (-0.02, -0.036), (0.08, -0.055), (0.15, -0.025), (0.15, 0.03), (0.08, 0.055), (-0.02, 0.036),
             (-0.15, 0.044))
    spin = Matrix.Rotation(radians(turn), 2)
    out = []
    for x, y in shape:
        at = spin @ Vector((x * scale, y * scale))
        out.append((at.x + centre[0], at.y + centre[1], z))
    return out


@piece("MudPatch01")
def mud_patch():
    """Soft mud in three lobes: a raised lip, a dark wet middle, a wide puddle and two boot prints, one ahead of the other."""
    p = Prop("NT_MudPatch_01")
    rng = Random(701)
    edge = []
    for k in range(20):
        a = 2 * pi * k / 20
        r = 1 + 0.2 * cos(3 * a - 0.7) + rng.uniform(-0.05, 0.05)
        edge.append(Vector((r * cos(a), r * sin(a), 0.0)))
    nat.fit(edge + [Vector((0.0, 0.0, 1.0))], (2.0, 1.5, 1.0))   # the extra point gives the flat outline a height to fit
    rim = [(pt.x, pt.y, 0.006) for pt in edge]
    lip = [(x * 0.87, y * 0.86, 0.05 if k % 3 else 0.042) for k, (x, y, _z) in enumerate(rim)]
    wet = [(x * 0.74, y * 0.72, 0.03) for x, y, _z in rim]
    pool = [(-0.26 + u * 0.27, 0.04 + v * 0.21, 0.022) for u, v in nat.outline(10, Random(702), 0.16)]
    prints = [(boot(at, 34, 1.0, 0.03), boot(at, 34, 0.86, 0.015)) for at in ((0.17, -0.14), (0.4, 0.13))]
    loops = [rim, lip, wet, pool] + [loop for pair in prints for loop in pair]

    def colour(middle):
        if inside(middle, pool):
            return FOOT
        if any(inside(middle, outer) for outer, _inner in prints):
            return "black"
        return MUD if inside(middle, wet) else EARTH
    sheet(p, loops, colour)
    return p


def zipper(shell, a, b, colour_of, a_leads):
    """Triangles between two lines of vertex numbers that both run toward +x; `colour_of` gets each triangle's middle x."""
    i = j = 0
    while i < len(a) - 1 or j < len(b) - 1:
        ahead_a = shell.verts[a[i + 1]].x if i < len(a) - 1 else 1e9
        ahead_b = shell.verts[b[j + 1]].x if j < len(b) - 1 else 1e9
        if ahead_a < ahead_b or (ahead_a == ahead_b and a_leads(ahead_a)):
            face = (a[i], a[i + 1], b[j])
            i += 1
        else:
            face = (a[i], b[j + 1], b[j])
            j += 1
        shell.face(face, colour_of(sum(shell.verts[v].x for v in face) / 3))


def tread(bars, water):
    """The colour along a rut floor: dark across each bar, shingle where water stands."""
    def colour(x):
        if water[0] < x < water[1]:
            return FOOT
        return "black" if any(start < x < start + 0.05 for start in bars) else MUD
    return colour


def plain_colour(colour):
    return lambda _x: colour


@piece("MudPatch02")
def mud_ruts():
    """A rutted strip: two curving wheel tracks between raised ridges, a tyre's bars every 0.12 m in them, water in one stretch."""
    p = Prop("NT_MudPatch_02")
    rng = Random(711)
    coarse = [-1.2, -0.62, 0.0, 0.62, 1.2]
    bars_a = [-1.08 + 0.12 * k for k in range(11)]
    bars_b = [-0.5 + 0.12 * k for k in range(11)]
    floor_a = [-1.2] + [x for start in bars_a for x in (start, start + 0.05)] + [0.96, 1.2]
    floor_b = [-1.2] + [x for start in bars_b for x in (start, start + 0.05)] + [1.2]
    shell = nat.Shell()

    def line(xs, y, z, rough):
        out = []
        for x in xs:
            end = abs(x) > 1.19
            wide = y * (0.7 if end else 1.0) * (1 + rng.uniform(-rough, rough))
            bend = 0.13 * sin(x * 2.1)
            out.append(shell.vert((x, wide + bend, 0.0 if end else z * (1 - rng.uniform(0, rough)))))
        return out
    # (samples, y, height, unevenness), from one side to the other; a rut's floor is the pair of its own lines
    across = ((coarse, -0.46, 0.0, 0.12), (coarse, -0.36, 0.064, 0.05), (floor_a, -0.29, 0.012, 0.0), (floor_a, -0.15, 0.012, 0.0),
              (coarse, 0.0, 0.06, 0.06), (floor_b, 0.15, 0.012, 0.0), (floor_b, 0.29, 0.012, 0.0), (coarse, 0.36, 0.07, 0.05),
              (coarse, 0.46, 0.0, 0.12))
    lines = [line(*row) for row in across]
    colours = [plain_colour(c) for c in (EARTH, MUD, MUD, MUD, MUD, MUD, MUD, EARTH)]
    colours[2] = tread(bars_a, (0.3, 0.97))
    colours[5] = tread(bars_b, (2.0, 2.0))
    # at an end the line that stands above the floor is stepped from, so that no face of the surface lies flat on the bottom one
    leads = [lambda x: x > 0] + [lambda _x: True] * (len(colours) - 2) + [lambda x: x < 0]
    for a, b, colour, a_leads in zip(lines, lines[1:], colours, leads):
        zipper(shell, a, b, colour, a_leads)
    around = lines[0] + [ln[-1] for ln in lines[1:-1]] + lines[-1][::-1] + [ln[0] for ln in lines[-2:0:-1]]
    shell.face(around, EARTH)                                    # the rim is on the floor, so one face closes it below
    nat.fit(shell.verts, (2.4, 1.0, 0.07))
    shell.commit(p)
    return p


if __name__ == "__main__":
    lib.run(PIECES, "Nature")
