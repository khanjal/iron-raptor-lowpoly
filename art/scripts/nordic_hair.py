"""Hair of the other Nordics (nordic_people.py). Each style is one fn(figure, head), built from three things: hair combed from the brow over the skull
in long planes, a sheet down the back and locks (both of nordic_body.py, which pass from head to chest gradually). See docs/assets/briefs/nordic.md."""

import math

from mathutils import Vector
from mathutils.bvhtree import BVHTree

from fresh_mesh import ellipse
from fresh_people import HEAD, X
from nordic_body import cap, hair_weights, lock, mane

MIDDLE = (0, -1.0, 12.0)                       # cm: the middle of the skull, (x, forward, up from the chin)
SIDES = (0, 15, 30, 45, 58, 70)                # the lines the hair is combed along, front to back, out to above the ear
LINES = tuple(-a for a in SIDES[:0:-1]) + SIDES
STEPS = (0, .12, .32, .54, .77, 1)
FLARE = ((40, .90), (90, 1.0), (150, 1.12), (225, .95))


class Skull:
    """The head as hair is combed on it: places in centimetres from the chin, and the skin found by two angles."""

    def __init__(self, f, head):
        self.f, self.chin, self.y0, self.k = f, head["chin"], head["y"], .01
        self.first, self.last = head["first"], head["skull"]
        self.tree = BVHTree.FromPolygons(f.s.verts, f.s.faces[self.first:self.last])

    def place(self, x, forward, z):
        return Vector((x * self.k, self.y0 - forward * self.k, self.chin + z * self.k))

    def skin(self, over, side):
        """over: the way from the brow (0 straight ahead) over the top (90) to the nape (180 and more); side: out to the left or right; both in
        degrees. Returns the point of the skin there and the way out."""
        o, s_ = math.radians(over), math.radians(side)
        way = Vector((math.sin(s_), -math.cos(s_) * math.cos(o), math.cos(s_) * math.sin(o)))
        middle = self.place(*MIDDLE)
        hit = self.tree.ray_cast(middle + way * .4, -way)[0]
        return (hit if hit is not None else middle + way * .08), way


def along(points, at):
    """A value read off points [(place, value), ...]."""
    if at <= points[0][0]:
        return points[0][1]
    for (a, u), (b, v) in zip(points, points[1:]):
        if at <= b:
            return u + (v - u) * (at - a) / (b - a)
    return points[-1][1]


def ridged(low, high):
    """Alternate lines stand higher, so that the hair falls in long planes."""
    return lambda number: high if number % 2 else low


def _turned_in(skull, row, side, span, colour):
    """The lower edge of combed hair over the ear, turned in to the skin."""
    s, inner = skull.f.s, []
    for step in STEPS:
        over = span[0] + (span[1] - span[0]) * step
        point, way = skull.skin(over, side * along(FLARE, over))
        inner.append(s.vert(point - way * .35 * skull.k, HEAD))
    for i in range(len(STEPS) - 1):
        s.face((row[i], row[i + 1], inner[i + 1], inner[i]), colour)


def _parted(streak, pair, colour):
    """The swatch between two lines of combed hair: the streak's near the middle, where there is one."""
    if streak and max(map(abs, pair)) <= streak[0]:
        return streak[1]
    return colour


def combed(skull, colour, ends, thick, other=None, lines=LINES, streak=None):
    """Hair combed from the brow over the head to the nape. ends: (front, back), each [(side, over), ...], where it starts and ends along each line
    (other: the front of the right side); thick(side, over, line's number) -> cm. lines: the lines' places; streak: (how far out, swatch) painted along
    the middle, as a parting is. The skin wholly under it is left out."""
    s, (front, back) = skull.f.s, ends
    s.part()
    rows, edges, spans = [], [], {}
    for number, side in enumerate(lines):
        start, end = along(other if side < 0 and other else front, abs(side)), along(back, abs(side))
        spans[side] = (start, end)
        ids = []
        for step in STEPS:
            over = start + (end - start) * step
            point, way = skull.skin(over, side * along(FLARE, over))
            ids.append(s.vert(point + way * thick(abs(side), over, number) * skull.k, HEAD))
            if step in (0, 1):
                edges.append(s.vert(point - way * .35 * skull.k, HEAD))
        rows.append(ids)
    n = len(STEPS)
    for k in range(len(rows) - 1):
        one, two = rows[k], rows[k + 1]
        paint = _parted(streak, lines[k:k + 2], colour)
        for i in range(n - 1):
            s.face((one[i], one[i + 1], two[i + 1], two[i]), paint)
        s.face((edges[2 * k], one[0], two[0], edges[2 * k + 2]), colour)
        s.face((one[-1], edges[2 * k + 1], edges[2 * k + 3], two[-1]), colour)
    for k in (0, len(rows) - 1):
        _turned_in(skull, rows[k], lines[k], spans[lines[k]], colour)
    bare(skull, front, other or front, back)


def bare(skull, front, other, back):
    f, middle = skull.f, skull.place(*MIDDLE)

    def covered(v):
        way = (v - middle).normalized()
        side, over = math.degrees(math.asin(max(-1, min(1, way.x)))), math.degrees(math.atan2(way.z, -way.y)) % 360
        if over > 300 or abs(side) > 64:
            return False
        return along(other if side < 0 else front, abs(side)) + 3.5 < over < along(back, abs(side)) - 3.5

    f.hidden.update(i for i in range(skull.first, skull.last) if all(covered(f.s.verts[v]) for v in f.s.faces[i]))


# ==================================================================================================== the styles
def long_straight(colour):
    """Parted off the middle, behind the ears, one smooth sheet to the small of the back and a lock drawn forward over the left shoulder."""
    def style(f, head):
        skull, ridge = Skull(f, head), ridged(1.0, 1.35)

        def thick(side, over, number):
            if LINES[number] == -15 and over < 120:
                return .5                                                # the parting
            return ridge(number) + (.5 if over > 120 else 0) + (.35 if side in (15, 30) and over < 100 else 0)

        ends = ([(0, 46), (15, 42), (30, 36), (45, 32), (58, 26), (70, 21)], [(0, 200), (45, 200), (58, 196), (70, 186)])
        combed(skull, colour, ends, thick, other=[(0, 46), (15, 49), (30, 43), (45, 37), (58, 28), (70, 21)])
        c, back = head["chin"], f.out
        mane(f, [(c + .150, .080, .074, .040), (c + .060, .082, .082, .032), (c - .040, .088, .100 + back, .020)],
             [(1.46, .094, .024), (1.43, .096, .024), (1.40, .096, .022), (1.34, .095, .020), (1.28, .094, .018), (1.22, .086, .016), (1.15, .052, .007)], colour)
        front = f.torso_at(1.33)[1] - back
        lock(f, 1, [(.074, .012, c + .165, .016, .012), (.092, .026, c + .090, .026, .014), (.100, .026, c + .030, .028, .015),
                    (.110, .004, c - .020, .028, .015), (.118, -.034, 1.540, .026, .015), (.120, -.074, 1.500, .024, .014),
                    (.110, -.108 - back, 1.450, .026, .014), (.092, front - .012, 1.370, .028, .013), (.080, front - .016, 1.290, .022, .012),
                    (.076, front - .006, 1.215, .008, .006)], colour, rest=True)
    return style


def swept_back(colour):
    """Combed off a high forehead in one wave that stands up at the front and lifts off the nape in points."""
    def style(f, head):
        ridge = ridged(-.8, .8)

        def thick(side, over, number):
            wave = along(((40, 1.6), (62, 3.6), (100, 2.4), (150, 1.7), (185, 2.2), (215, 4.2)), over)
            return max(.5, wave * along(((0, 1), (30, .95), (45, .7), (58, .45), (70, .3)), side) + ridge(number) * min(1.0, wave / 2))

        ends = ([(0, 50), (15, 44), (30, 44), (45, 33), (58, 27), (70, 22)], [(0, 226), (15, 217), (30, 224), (45, 214), (58, 206), (70, 186)])
        combed(Skull(f, head), colour, ends, thick)
    return style


def cropped(colour):
    """Clipped close at the sides and behind, the top left high and cut off level, as if with a rule."""
    def style(f, head):
        def thick(side, over, number):
            high = along(((40, 1.6), (58, 4.3), (90, 2.7), (118, 3.6), (150, 1.6), (190, .4)), over)
            return max(.35, high * along(((0, 1), (30, 1.15), (45, .75), (58, .12), (70, .1)), side))

        ends = ([(0, 42), (15, 42), (30, 41), (45, 40), (58, 28), (70, 22)], [(0, 214), (30, 212), (45, 206), (58, 196), (70, 184)])
        combed(Skull(f, head), colour, ends, thick)
    return style


def smooth_up(skull, colour, lift):
    """Drawn up smooth and close from a high forehead; lift(side, over) -> cm over the close coat."""
    ridge = ridged(.6, 1.05)
    ends = ([(0, 50), (15, 45), (30, 40), (45, 34), (58, 27), (70, 21)], [(0, 214), (30, 212), (45, 206), (58, 196), (70, 184)])
    combed(skull, colour, ends, lambda side, over, number: ridge(number) + lift(side, over))


def _braid(skull, colour, shade):
    """A flat rope round the head that turns as it goes, like the turns of a braid."""
    s, k, n, sides = skull.f.s, skull.k, 14, 4
    s.part()
    rings = []
    for i in range(n):                                               # a flat rope that turns as it goes round, like the turns of a braid
        angle = 2 * math.pi * i / n
        aim = Vector((math.sin(angle), -math.cos(angle), 0))
        way_in = (aim + Vector((0, 0, .98 - .76 * (1 - math.cos(angle)) / 2))).normalized()       # high over the brow, low behind
        point, way = skull.skin(math.degrees(math.atan2(way_in.z, -way_in.y)) % 360, math.degrees(math.asin(way_in.x)))
        run = Vector((math.cos(angle), math.sin(angle), 0))
        up = way.cross(run).normalized()
        up = up if up.z > 0 else -up
        twist, thick = math.pi / 2 * i, 1.75 if i % 2 else 1.05
        middle = point + way * 1.25 * k
        rings.append([s.vert(middle + (up * math.cos(twist + math.pi * (q + .5) / 2) * thick * 1.15
                                       + way * math.sin(twist + math.pi * (q + .5) / 2) * thick) * k, HEAD) for q in range(sides)])
    for i in range(n):
        one, two = rings[i], rings[(i + 1) % n]
        for q in range(sides):
            r = (q + 1) % sides
            for face in ((one[q], one[r], two[q]), (one[r], two[r], two[q])):
                s.face(face, shade if i % 2 else colour)


def braided_crown(colour, shade):
    """One thick braid laid round the head like a crown; its end hangs forward over the right shoulder."""
    def style(f, head):
        skull = Skull(f, head)
        ends = ([(0, 46), (15, 43), (30, 40), (45, 34), (58, 27), (70, 21)], [(0, 214), (30, 212), (45, 206), (58, 196), (70, 184)])
        lines = tuple(sorted((*LINES, -4, 4)))                           # two more beside the middle: the parting is narrow

        def thick(side, _over, number):
            if lines[number] == 0:
                return .12                                               # the parting
            return .95 if abs(side) <= 15 else .6 + .35 * (number % 2)

        combed(skull, colour, ends, thick, lines=lines, streak=(4, shade))
        _braid(skull, colour, shade)
        c, front = head["chin"], f.torso_at(1.33)[1] - f.out
        widths = (.017, .026, .019, .027, .019, .023, .019, .024, .013, .019)
        path = [(.072, .050, c + .140), (.086, .048, c + .070), (.100, .030, c + .010), (.116, -.010, c - .030), (.122, -.068, 1.515),
                (.116, -.092 - f.out, 1.480), (.107, -.109 - f.out, 1.445), (.098, front - .020, 1.398), (.094, front - .014, 1.350),
                (.090, front - .014, 1.270)]
        lock(f, -1, [(x, y, z, w, w * .8) for (x, y, z), w in zip(path, widths)], colour, rest=True)
    return style


def high_coil(colour, tie):
    """An elder's hair: drawn up from a high forehead into a tall coil that leans back, held by one ring."""
    def style(f, head):
        skull = Skull(f, head)
        smooth_up(skull, colour, lambda _side, over: along(((50, .2), (105, .9), (150, .2)), over))
        lean, base = Vector((0, .5, .87)), skull.place(0, -5.0, 22.4)
        rings, paints = [], []
        for up, r, paint in ((-.6, 3.9, tie), (2.4, 3.8, tie), (2.8, 5.0, colour), (6.0, 5.6, colour), (9.0, 4.4, colour), (13.0, 2.4, colour)):
            rings.append(ellipse(base + lean * up * skull.k, r * skull.k, r * skull.k, 8, X, (0, .87, -.5)))
            paints.append(paint)
        f.s.loft(rings, lambda band, _s: paints[band + 1] if band else tie, HEAD, caps=(False, True))
    return style


def waved_with_band(colour, band):
    """Long and waved from a centre parting, with two locks to the chest and a thin band round the brow."""
    def style(f, head):
        c, back = head["chin"], f.out
        cap(f, head, colour)
        mane(f, [(c + .165, .090, .066, .048), (c + .070, .122, .074, .052), (c - .030, .108, .103, .034)],
             [(1.46, .139, .030), (1.43, .142, .030), (1.40, .134, .028), (1.37, .130, .028), (1.34, .126, .028), (1.28, .134, .026), (1.23, .120, .016), (1.19, .086, .006)], colour, curl=.004, off=.0048)
        for sgn in (1, -1):
            lock(f, sgn, [(.078, -.020, c + .180, .020, .009), (.096, .022, c + .110, .030, .015), (.096, .030, c + .050, .026, .013),
                          (.108, .022, c + .010, .034, .017), (.108, .004, c - .025, .026, .015), (.118, -.030, 1.553, .030, .015),
                          (.122, -.068 - back, 1.508, .020, .013), (.118, -.098 - back, 1.458, .024, .014), (.108, -.116 - back, 1.420, .010, .008)], colour, rest=True)
        skull, s = Skull(f, head), f.s
        s.part()
        rows = []
        for over, side in [(60, 0), (57, 28), (44, 58), (20, 76), (10, 110), (10, 150), (10, 180), (10, -150), (10, -110), (20, -76), (44, -58), (57, -28)]:
            way_over, way_side = math.radians(over), math.radians(side)
            way = Vector((math.sin(way_side) * math.cos(way_over), -math.cos(way_side) * math.cos(way_over), math.sin(way_over)))
            middle = skull.place(*MIDDLE)
            hit = skull.tree.ray_cast(middle + way * .4, -way)[0]
            point = hit if hit is not None else middle + way * .085
            rows.append([s.vert(point + way * out + Vector((0, 0, up)), HEAD) for out, up in ((.016, -.005), (.024, 0.0), (.016, .007))])
        for one, two in zip(rows, rows[1:] + rows[:1]):
            for k in range(2):
                s.face((one[k], two[k], two[k + 1], one[k + 1]), band)
    return style


def swept_to_shoulders(colour):
    """Swept up and back from the brow, falling in one thick roll to the shoulders; the ears show."""
    def style(f, head):
        ridge = ridged(-.5, .7)

        def thick(side, over, number):
            wave = along(((40, 1.0), (60, 2.6), (100, 2.2), (150, 2.4), (190, 3.0), (220, 1.4)), over)
            return max(.4, wave * along(((0, 1), (30, 1.0), (45, .8), (58, .5), (70, .35)), side) + ridge(number) * min(1.0, wave / 2))

        ends = ([(0, 48), (15, 46), (30, 40), (45, 32), (58, 27), (70, 22)], [(0, 214), (30, 212), (45, 208), (58, 200), (70, 186)])
        combed(Skull(f, head), colour, ends, thick)
        c = head["chin"]
        mane(f, [(c + .110, .074, .082, .032), (c + .040, .084, .094, .034), (c - .030, .100, .108 + f.out, .030), (1.470, .086, .130 + f.out, .018),
                 (1.440, .050, .130 + f.out, .008)], colour=colour)
    return style


def tied_back(colour, tie):
    """Drawn back close from the brow and tied at the nape, the tail down between the shoulders."""
    def style(f, head):
        smooth_up(Skull(f, head), colour, lambda _side, over: along(((45, 0.0), (80, .5), (190, .2)), over))
        c, back = head["chin"], f.out
        rows = [(c + .060, .030, .092, .024), (c + .020, .022, .100, .020), (c - .010, .034, .100 + back * .5, .026), (c - .070, .046, .108 + back, .030),
                (1.420, .044, .136 + back, .022), (1.340, .032, .140 + back, .016), (1.260, .010, .122 + back, .007)]
        rings = [ellipse((0, y, z), w, t, 6, (1, 0, 0), (0, 1, 0)) for z, w, y, t in rows]
        f.s.loft(rings, lambda band, _s: tie if band == 0 else colour, hair_weights, caps=(False, True))
    return style


def bob(colour):
    """Short and smooth from a side parting, cut to the line of the jaw."""
    def style(f, head):
        ridge = ridged(.9, 1.3)

        def thick(side, over, number):
            if LINES[number] == 30 and over < 110:
                return .2                                                # the parting
            return ridge(number) + (.45 if LINES[number] in (-15, 0, 15) and over < 100 else 0) + (.3 if over > 140 else 0)

        ends = ([(0, 46), (15, 42), (30, 36), (45, 30), (58, 24), (70, 18)], [(0, 205), (45, 205), (58, 200), (70, 190)])
        combed(Skull(f, head), colour, ends, thick)
        c = head["chin"]
        mane(f, [(c + .150, .086, .058, .046), (c + .080, .102, .068, .040), (c + .020, .104, .082, .022), (c - .012, .094, .084, .016)], colour=colour)
        for sgn in (1, -1):
            lock(f, sgn, [(.078, -.030, c + .178, .018, .009), (.092, -.008, c + .110, .030, .014), (.096, -.008, c + .050, .034, .016),
                          (.090, -.026, c + .004, .026, .012), (.074, -.050, c - .018, .008, .006)], colour)
    return style
