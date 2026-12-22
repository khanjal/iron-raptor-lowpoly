"""The sea anemones (metres): an open one with two rings of swollen-tipped tentacles and a closed beadlet. Both only sway (Idle)."""

from math import cos, pi, radians, sin

import sea_forms as F
import sea_rig
import sea_shapes as S
import sea_shells

# strings used three times or more
K_TOP = "Top"

V, TAU = S.V, 2 * pi
COLUMN, FOOT, DISC, LIPS, PIT = "fabric_brown", "dark_brown", "tan", "straw", "shadow"
TENTACLE, TIP = "horn_cream", "alien_violet"
N = 24
# (radius, height) from the edge of the foot up the column, over the collar and in across the disc to the mouth
BODY_ROWS = ((.050, .0), (.053, .006), (.041, .018), (.036, .046), (.040, .068), (.049, .081), (.045, .088), (.030, .083), (.013, .082),
             (.010, .087), (.006, .083))
SECTORS = 8
# (how many, radius of the roots, lean from upright in degrees, length, the turn of the first)
RINGS = ((22, .037, 62, .060), (18, .025, 30, .050))


def _ridged(j, radius, level, last=4, groove=.90):
    """The radius at corner j: from level 1 to the last ridged one every other corner lies in a groove."""
    if j % 2 or not 1 <= level <= last:
        return radius
    return radius * groove


def _column_colour(band, _j):
    if band <= 1:
        return FOOT
    if band <= 6:
        return COLUMN
    if band <= 8:
        return DISC
    return LIPS if band <= 10 else PIT


def _column(sea):
    rows = [F.around(N, lambda j, a, r=r, i=i: _ridged(j, r, i), z) for i, (r, z) in enumerate(BODY_ROWS)]
    sea.add(F.closed(S.BODY, V((0, 0, .0)), rows, V((0, 0, .072)), _column_colour), sea_rig.rigid(sea_rig.BODY_BONE))


def _sector_weights(a):
    """The two of the eight sectors the angle lies between, and their shares."""
    k = (a % TAU) / (TAU / SECTORS)
    low = int(k) % SECTORS
    return (low, 1 - (k - int(k))), ((low + 1) % SECTORS, k - int(k))


def _tentacle_skin(a, root, tip):
    along = tip - root
    near, far = _sector_weights(a)

    def skin(co):
        s = (co - root).dot(along) / along.length_squared
        out = {sea_rig.BODY_BONE: 1.0}
        if s <= .12:
            return out
        upper = min(1.0, (s - .12) / .3)
        lower = max(0.0, min(1.0, (s - .45) / .35))
        out[sea_rig.BODY_BONE] = 1 - upper
        for sector, share in (near, far):
            out[f"Sway{sector}a"] = out.get(f"Sway{sector}a", 0.0) + (upper - lower) * share
            out[f"Sway{sector}b"] = out.get(f"Sway{sector}b", 0.0) + lower * share
        return out

    return skin


def _tentacle(name, a, radius, lean, length):
    """A tapering arm leaning out from the disc, curving further as it goes, its tip swollen."""
    out = F.heading(a)
    point = out * radius + V((0, 0, .0795))
    path = [point]
    for share, bend in ((.28, .55), (.30, .90), (.30, 1.20), (.12, 1.30)):
        angle = radians(lean * bend)
        point = point + (out * sin(angle) + S.Z * cos(angle)) * (length * share)
        path.append(point)
    radii = (.0044, .0034, .0027, .0047, .0016)
    faces = sea_shells.tube_faces(path, radii, (TENTACLE, TENTACLE, TENTACLE, TIP), 5)
    faces[1] = (TIP, faces[1][1])
    return S.make_shell(name, faces, S.FIN, S.BODY), path


def _tentacles(sea):
    for ring, (count, radius, lean, length) in enumerate(RINGS):
        for i in range(count // 2):
            a = TAU * (i + .5) / count
            shell, path = _tentacle(f"tentacle{ring}_{i}_L", a, radius, lean + (6 if i % 2 else -6), length * (1.0 if i % 3 else .9))
            sea.add(shell, _tentacle_skin(a, path[0], path[-1]))
            mirrored = [V((-p.x, p.y, p.z)) for p in (path[0], path[-1])]
            sea.add(S.mirrored(shell, f"tentacle{ring}_{i}_R"), _tentacle_skin(TAU - a, *mirrored))


def _sway(p, t):
    """A slow wave round the ring, the tips following the roots."""
    for k in range(SECTORS):
        a = TAU * k / SECTORS
        lag = TAU * (t - k / SECTORS)
        axis = F.heading(a).cross(S.Z)
        for level, share, delay in (("a", 7, 0.0), ("b", 11, 1.0)):
            p.turn(f"Sway{k}{level}", axis, share * sin(lag - delay))
            p.turn(f"Sway{k}{level}", S.Z, share * .6 * cos(lag - delay))


def anemone(ident):
    sea = S.Sea(ident, .18)
    sea.centred = True
    for k in range(SECTORS):
        out = F.heading(TAU * k / SECTORS)
        sea.bones.append((f"Sway{k}a", out * .038 + V((0, 0, .085)), sea_rig.BODY_BONE))
        sea.bones.append((f"Sway{k}b", out * .060 + V((0, 0, .100)), f"Sway{k}a"))
    _column(sea)
    _tentacles(sea)
    sea.clips = [("Idle", _sway, 144, sea_rig.FPS)]
    return sea


# ----------------------------------------------------------------------------------------------------------------------
# Closed: a beadlet drawn into a ball
# ----------------------------------------------------------------------------------------------------------------------
BEAD_ROWS = ((.027, .0), (.031, .004), (.030, .011), (.028, .019), (.022, .027), (.014, .0318), (.0085, .0330), (.0052, .0315), (.0030, .0270))
BEAD, BEAD_LIGHT, BEAD_FOOT, BEAD_NECK = "cloth_red", "fabric_red", "tile_blue", "barn_red"


def _bead_colour(band, j):
    if band == 0:
        return BEAD                               # underneath
    if band == 1:
        return BEAD_FOOT
    if band >= 8:
        return PIT
    if band >= 6:
        return BEAD_NECK
    return BEAD if ((j + 1) // 2) % 2 else BEAD_LIGHT


def _breathe(p, t):
    w = TAU * t
    p.move(K_TOP, (.0012 * sin(w), .0008 * sin(2 * w), .0024 * (1 - cos(w)) / 2))


def _bead_skin(co):
    k = min(1.0, max(0.0, (co.z - .006) / .024))
    return {K_TOP: k, sea_rig.BODY_BONE: 1 - k}


def closed_anemone(ident):
    sea = S.Sea(ident, .062)
    sea.centred = True
    rows = [F.around(N, lambda j, a, r=r, i=i: _ridged(j, r, i, 5, .93), z) for i, (r, z) in enumerate(BEAD_ROWS)]
    sea.bones.append((K_TOP, V((0, 0, .018)), sea_rig.BODY_BONE))
    sea.add(F.closed(S.BODY, V((0, 0, .0)), rows, V((0, 0, .025)), _bead_colour), _bead_skin)
    sea.clips = [("Idle", _breathe, 120, sea_rig.FPS)]
    return sea
