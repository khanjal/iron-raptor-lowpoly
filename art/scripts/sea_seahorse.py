"""The seahorse: an upright body lofted along a curve (horse head, tube snout, ringed trunk, pouch and curled tail). Sizes and recognisable details are
in docs/assets/briefs/sea-life.md."""

from math import cos, pi, radians, sin

import sea_rig
import sea_shapes as S

HORSE_L = 0.162                      # the unit of its table: about 0.15 m tall
N = 10
# the middle line from the mouth to the tail tip, in shares of the height: (y forward negative, z, half depth, half width)
SPINE = ((-.345, .835, .022, .022), (-.31, .835, .019, .019), (-.23, .84, .024, .022), (-.17, .852, .044, .040), (-.10, .875, .074, .060),
         (-.030, .870, .070, .058), (.022, .822, .052, .046), (.025, .745, .054, .046), (.000, .670, .082, .060), (-.022, .590, .108, .068),
         (-.012, .510, .100, .064), (.022, .430, .072, .050), (.050, .350, .048, .040), (.062, .270, .038, .032), (.046, .185, .032, .027),
         (-.004, .118, .027, .023), (-.076, .095, .024, .020), (-.135, .135, .020, .017), (-.138, .200, .017, .014), (-.092, .232, .013, .011),
         (-.046, .205, .010, .009), (-.052, .165, .006, .006), (-.075, .162, .0015, .0015))
HEAD_BEND = 20                       # degrees the head is bent down, chin to chest
NECK = (.022, .822)                  # (y, z) the head turns about
RINGS_FROM = 6                       # the first point of SPINE with ridges
STEPS = 2                            # samples between two points of SPINE: every other one is a ridge
TAIL_FROM = 12                       # the point of SPINE where the tail starts
TAIL_BONES = 6
RIDGE = 1.13
SKIN, RINGS, BELLY, FIN = "paint_yellow", "golden", "cream", "horn_cream"


def _bent(y, z, share=1.0):
    """(y, z) of a point of the head, turned `share` of HEAD_BEND about the neck."""
    a = radians(HEAD_BEND * share)
    dy, dz = y - NECK[0], z - NECK[1]
    return NECK[0] + dy * cos(a) - dz * sin(a), NECK[1] + dy * sin(a) + dz * cos(a)


def _head_bent(line):
    """SPINE with its first five points (the head) turned, and the sixth half way."""
    shares = (1.0, 1.0, 1.0, 1.0, .85, .35)
    return tuple((*_bent(row[0], row[1], shares[i]), *row[2:]) if i < len(shares) else row for i, row in enumerate(line))


def _curve(a, b, c, d, t):
    return tuple(S._catmull(p, q, r, s, t) for p, q, r, s in zip(a, b, c, d))


def _samples():
    """The fine middle line as [(y, z, a, w, ridge, point index + share)]."""
    line = _head_bent(SPINE)
    out, last = [], len(line) - 1
    for i in range(last):
        four = [line[max(0, min(last, i + k))] for k in (-1, 0, 1, 2)]
        for k in range(STEPS):
            y, z, a, w = _curve(*four, k / STEPS)
            ridge = i >= RINGS_FROM and k == 0 and a > .008
            out.append((y, z, a * (RIDGE if ridge else 1), w * (RIDGE if ridge else 1), ridge, i + k / STEPS))
    out.append((*line[-1], False, float(last)))
    return out


def _sections(sea, samples):
    sections = []
    for i, (y, z, a, w, _, _) in enumerate(samples):
        before, after = samples[max(i - 1, 0)], samples[min(i + 1, len(samples) - 1)]
        along = S.V((0, after[0] - before[0], after[1] - before[1])).normalized()
        out = along.cross(S.X).normalized()
        if out.y < 0 and i and abs(out.y) > .7 and z > .3:
            out = -out
        if sections:
            prev = sections[-1][1]
            out = out if out.dot(prev) >= 0 else -out
        ring = [sea.pt(w * sin(2 * pi * (j + .5) / N), y + .5, z) + out * (a * cos(2 * pi * (j + .5) / N) * sea.length) for j in range(N)]
        sections.append((ring, out))
    return [ring for ring, _ in sections]


def _body(sea, samples, where):
    """The loft; `where` gets the place along the middle line of every vertex, for the tail's skin."""
    rings = _sections(sea, samples)
    for ring, sample in zip(rings, samples):
        for p in ring:
            where[tuple(round(c, 5) for c in p)] = sample[5]

    def coat(i, j):
        if i < 0 or i >= len(samples) - 1:
            return SKIN
        if 7 <= samples[i][5] < 11 and S.band_of(j, N) <= 1:
            return BELLY
        return RINGS if samples[i][4] else SKIN

    return S.loft(S.BODY, rings, coat, on="")


def _tail_skin(sea, where):
    """A chain of bones down the tail; a vertex follows the two nearest by its place along the middle line."""
    last = len(SPINE) - 1
    starts = [TAIL_FROM + (last - TAIL_FROM) * k / TAIL_BONES for k in range(TAIL_BONES)]
    names = [f"Tail{k}" for k in range(TAIL_BONES)]
    parent = sea_rig.BODY_BONE
    for name, start in zip(names, starts):
        i = int(start)
        a, b = SPINE[i], SPINE[min(i + 1, last)]
        t = start - i
        sea.bones.append((name, sea.pt(0, a[0] + (b[0] - a[0]) * t + .5, a[1] + (b[1] - a[1]) * t), parent))
        parent = name
    centres = [x + (last - TAIL_FROM) / TAIL_BONES / 2 for x in starts]
    order = [sea_rig.BODY_BONE] + names

    def skin(co):
        place = where.get(tuple(round(c, 5) for c in co), 0.0)
        return sea_rig.between([TAIL_FROM - 1.0] + centres, order, place)

    return skin


def _surface(sea, z, way):
    """The point of the body at height z seen along -way from the front or the back (way = +-Y)."""
    return S.hit(sea.shell(S.BODY), sea.pt(0, .5, z) + way * sea.length, -way)[0]


def _dorsal(sea):
    heights = (.585, .545, .505, .465, .425, .385)
    base = [_surface(sea, z, S.Y) - S.Y * (.032 * sea.length) for z in heights]
    reach = ((.050, .020), (.098, .016), (.112, 0), (.108, -.012), (.090, -.020), (.040, -.016))
    edge = [_surface(sea, z, S.Y) + S.V((0, out, up)) * sea.length for z, (out, up) in zip(heights, reach)]
    fin = S.fan("dorsal", base, edge, .009 * sea.length, (FIN, RINGS), S.X, rim=.7)
    names = [f"Dorsal{i}" for i in range(3)]
    centres = [sea.pt(0, 0, z).z for z in (.41, .485, .56)]
    for name, z in zip(names, (.41, .485, .56)):
        sea.bones.append((name, _surface(sea, z, S.Y), sea_rig.BODY_BONE))
    base_y = max(p.y for p in base)

    def skin(co):
        k = max(0.0, min(1.0, (co.y - base_y) / (.07 * sea.length)))
        out = {sea_rig.BODY_BONE: 1 - k}
        for bone, w in sea_rig.between(centres, names, co.z).items():
            out[bone] = out.get(bone, 0.0) + w * k
        return out

    sea.add(fin, skin)


def _cheek_fin(sea):
    """The little fan behind the head, standing out from each side."""
    body = sea.shell(S.BODY)
    base = []
    for y, z in (_bent(*p) for p in ((.000, .845), (.012, .820), (.016, .795))):
        point = S.hit(body, sea.pt(1, y + .5, z), -S.X)[0]
        base.append(point - S.X * (.008 * sea.length))
    edge = [p + S.V(d) * sea.length for p, d in zip(base, ((.045, .045, .025), (.058, .060, 0), (.040, .045, -.028)))]
    fin = S.fan("pectoral", base, edge, .007 * sea.length, (FIN, RINGS), (.4, -1, 0), rim=.65)
    for tag, side in (("L", 1), ("R", -1)):
        sea.bones.append((f"Pectoral_{tag}", S.V((side * base[1].x, base[1].y, base[1].z)), sea_rig.BODY_BONE))
    S.pair(sea, fin, lambda tag: _cheek_skin(sea, tag, abs(base[1].x)))


def _cheek_skin(sea, tag, root):
    def skin(co):
        k = max(0.0, min(1.0, (abs(co.x) - root) / (.03 * sea.length)))
        return {sea_rig.BODY_BONE: 1 - k, f"Pectoral_{tag}": k}

    return skin


def _spike(sea, name, y, z, up, length, radius):
    """A small blunt cone of the coronet (or a brow knob) standing on the head."""
    body = sea.shell(S.BODY)
    aim = S.V(up).normalized()
    found = S.hit(body, sea.pt(0, y + .5, z) + aim * sea.length, -aim)
    point = found[0]
    other = aim.cross(S.X)
    rings = [[point + aim * (h * sea.length) + (S.X * cos(pi * k / 3) + other * sin(pi * k / 3)) * (r * sea.length) for k in range(6)]
             for h, r in ((-.02, radius), (length * .5, radius * .7), (length, radius * .2))]
    return S.loft(name, rings, lambda i, j: RINGS)


def _coronet(sea):
    a = radians(HEAD_BEND)
    for i, (y, up, length) in enumerate(((-.040, (-.25, 1), .050), (-.012, (.15, 1), .058), (.012, (.55, 1), .045))):
        aim = (0, up[0] * cos(a) - up[1] * sin(a), up[0] * sin(a) + up[1] * cos(a))
        sea.add(_spike(sea, f"coronet{i}", *_bent(y, .87), aim, length, .022), sea_rig.rigid(sea_rig.BODY_BONE))


def _drift(amp, curl, ripple):
    """Upright drifting: a slow bob and nod, the back fin rippling fast and the tail curling and uncurling a little."""
    def pose(p, t):
        beat = 2 * pi * t
        p.move(sea_rig.BODY_BONE, (0, 0, amp * HORSE_L * sin(beat)))
        p.turn(sea_rig.BODY_BONE, (1, 0, 0), 2.5 * sin(beat - 1.2))
        for k in range(TAIL_BONES):
            p.turn(f"Tail{k}", (1, 0, 0), curl * sin(beat - .4 * k))
        for i in range(3):
            p.turn(f"Dorsal{i}", (0, 0, 1), ripple * sin(6 * beat - 2.1 * i))
        for side, tag in ((1, "L"), (-1, "R")):
            p.turn(f"Pectoral_{tag}", (0, 0, 1), side * ripple * sin(5 * beat))
    return pose


def seahorse(ident):
    sea = S.Sea(ident, HORSE_L)
    sea.centred = True
    samples = _samples()
    where = {}
    body = _body(sea, samples, where)
    sea.add(body, _tail_skin(sea, where))
    rigid = sea_rig.rigid(sea_rig.BODY_BONE)
    y, z = _bent(-.095, .882)
    S.eyes(sea, S.BODY, y + .5, z, .024, "egg_white", S.BLACK, rigid)
    _coronet(sea)
    _dorsal(sea)
    _cheek_fin(sea)
    sea.clips = [("Swim", _drift(.020, 6, 22), 48, sea_rig.FPS), ("Idle", _drift(.008, 3, 14), 72, sea_rig.FPS)]
    return sea
