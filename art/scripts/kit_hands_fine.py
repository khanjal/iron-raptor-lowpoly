"""The detailed hand of the people kit: one closed skin with knuckles, webs between the fingers, a ball of the thumb that grows out of the palm, fingers that are
thicker at their joints, and nails. For bodies that are seen close by (the wardrobe bodies, which a game also shows to their own player); the cast keeps the
plain hand of kit_hands.py, whose joints, droop and poses this one shares.

Parts (left hand, palm down, x out along the arm, -y the thumb's side, z up; the right hand is its mirror):
  wrist     a closed end that comes out of the arm just before the arm's skin ends
  palm      rings of ten points: the thumb's edge, four over the back, the little finger's edge, four underneath
  knuckles  a peak over each finger's joint; each finger starts in a ring of six whose side points are the webs it shares with its neighbours
  fingers   rings of six with a flat back and pad; the last flat of the back is the nail
  thumb     rings of six from the gap left open in the palm, its nail turned away from the palm"""

from mathutils import Vector

from kit_hands import CURL, FINGER_SHORT, FINGERS, SPREAD, joints

NAIL = "skin_pale"
# A finger's rings past the webs: (joint it lies after, share of the way to the next, half width, half thickness at the back, at the pad), in mm
FINGER = ((2, .00, 12.4, 10.8, 10.8), (2, .48, 11.2, 9.6, 10.8), (3, .00, 11.3, 9.2, 9.4), (3, .22, 10.8, 8.4, 9.8), (3, .84, 9.6, 6.2, 8.6), (3, 1.0, 6.0, 2.8, 5.2))
SIZE = {"index": 1.0, "middle": 1.04, "ring": .98, "pinky": .86}
NAIL_BAND = 3                               # the nail lies between this ring and the next
# The thumb's: (joint, share, half width, nail side, pad side)
THUMB = ((1, .78, 17.0, 15.0, 17.5), (2, .00, 14.8, 13.6, 14.4), (2, .50, 12.8, 11.6, 13.4), (3, .00, 13.6, 11.6, 12.8), (3, .16, 13.2, 10.6, 13.6),
         (3, .58, 11.4, 7.2, 11.4), (3, .70, 7.0, 3.0, 6.6))
THUMB_TUCK = (0.0, .004, .010, .014)        # how much nearer the hand the thumb's mesh lies than its joints
PAD = Vector((0, .72, -.69))                # where the thumb's pad looks
# The palm's rings: x, then (y, z) of the thumb's edge, the back (index to little finger), the little finger's edge and underneath (back to the index), in mm
# from the middle of the hand (y .066, z 1.440)
PALM = (
    (.768, ((-37, -4), (-27, 14), (-9, 20.5), (10, 20.5), (26, 14), (35, -3), (28, -20), (11, -21.5), (-8, -21.5), (-26, -19))),
    (.812, ((-44, -3), (-32, 11), (-10, 16), (13, 15), (33, 10), (45, -4), (36, -19), (14, -14), (-9, -12), (-30, -15))),
    (.848, ((-46, -2), (-32, 13), (-5, 16), (18, 14.5), (41, 10), (51, -4), (40, -17), (18, -15), (-5, -15), (-31, -15))))
MIDDLE = Vector((0, .066, 1.440))
# The hand's first two rings: (x from the end of the arm's skin, size beside it, the bone that moves it). The first goes with the arm, so that the skin between
# them closes the wrist however the hand is bent or turned over.
WRIST = ((-.004, .995, "lowerarm"), (.0005, 1.035, "hand"))
THUMB_BAND, THUMB_SIDES = 0, (8, 9)         # the gap the thumb grows from: between these two rings, on these sides
THUMB_HOLD = (.10, .30)                     # how much of the thumb's first joint moves the near and the far side of that gap
PEAK = .5                                   # a knuckle moves half with its finger
SIDE, BOTTOM = .56, .62                     # how wide the flats of a finger's back and pad are, as a share of the whole


def _hex(at, across, up, half, back, pad):
    """A ring of six: the back's two points from the thumb's side on, the far side, the pad's two, the near side."""
    return [at + across * (half * a) + up * u for a, u in ((-SIDE, back), (SIDE, back), (1, 0), (BOTTOM, -pad), (-BOTTOM, -pad), (-1, 0))]


class _Hand:
    """One hand being drawn on a figure: points are given for the left and mirrored for the right."""

    def __init__(self, f, side, sgn, colour, ease):
        k = f.factor["forearm"] * (.90 if f.base == "woman" else 1.0)
        self.figure, self.skin, self.side, self.sgn, self.colour, self.ease = f, f.s, side, sgn, colour, ease
        self.wide, self.deep = .5 + .5 * k, k
        self.nail = None if ease else NAIL

    def vert(self, point, weights):
        return self.skin.vert((self.sgn * point.x, point.y, point.z), {f"{bone}_{self.side}": w for bone, w in weights.items() if w > 0})

    def ring(self, points, weights):
        return [self.vert(p, weights) for p in points]

    def band(self, low, high, skip=()):
        for k in range(len(low)):
            if k not in skip:
                t = (k + 1) % len(low)
                self.skin.face((low[k], low[t], high[t], high[k]), self.colour)

    def line(self, digit):
        """A digit's joints and its tip, as its mesh runs."""
        points = [Vector((abs(p.x), p.y, p.z)) for p in joints(digit, 1)[0]]
        if digit == "thumb":
            return [p + Vector((0, d, 0)) for p, d in zip(points, THUMB_TUCK)]
        points[3] = points[2].lerp(points[3], FINGER_SHORT)
        return [p + Vector((0, SPREAD[digit] * self.wide, d)) for p, d in zip(points, CURL)]

    def grown(self, mm, size=1.0):
        return mm / 1000 * size * self.deep + self.ease

    # ---------------------------------------------------------------- palm
    def palm(self):
        """The rings from the wrist to just behind the knuckles."""
        end = [Vector((abs(p.x), p.y, p.z)) for p in self.figure.arm_ends[self.side]]
        low, front, over, top, behind, rear, back, under = end                     # the arm's eight points, from the front underneath up and round
        end = [front, (front + over) / 2, over, top, behind, rear, back, (back + under) / 2, under, low]
        middle = sum(end, Vector()) / len(end)
        rings = []
        for x, size, bone in WRIST:
            size += self.ease / (front - middle).length
            rings.append(self.ring([Vector((p.x + x, *(middle + (p - middle) * size).yz)) for p in end], {bone: 1.0}))
        for n, (x, row) in enumerate(PALM):
            points = [MIDDLE + Vector((x, self.across(a), self.across(b, self.deep))) for a, b in row]
            held = THUMB_HOLD[n] if n < len(THUMB_HOLD) else 0
            rings.append([self.vert(p, {"hand": 1 - share, "thumb_01": share})
                          for k, p in enumerate(points) for share in (held if k in (0, 8, 9) else 0,)])
        self.skin.face(rings[0], self.colour)
        for n, (low, high) in enumerate(zip(rings, rings[1:])):
            self.band(low, high, THUMB_SIDES if n == THUMB_BAND + len(WRIST) else ())
        return rings

    def across(self, mm, size=None):
        """Millimetres from the palm's middle as metres on this build, a glove's ease included."""
        share = max(-1.0, min(1.0, mm / 12))
        return mm / 1000 * (self.wide if size is None else size) + self.ease * share

    # ---------------------------------------------------------------- fingers
    def knuckles(self, last):
        """From the palm's last ring to the fingers' first: peaks, webs and the fold underneath. Returns each finger's ring of six."""
        lines = {digit: self.line(digit) for digit in FINGERS}
        roots = {}
        half = {digit: self.grown(FINGER[0][2], SIZE[digit]) for digit in FINGERS}
        webs = [self.edge(lines["index"], -half["index"], "index")]
        for a, b in zip(FINGERS, FINGERS[1:]):
            one, two = self.at(lines[a], .42), self.at(lines[b], .42)
            webs.append(self.vert((one + two) / 2 + Vector((0, 0, -.002)), {"hand": .34, f"{a}_01": .33, f"{b}_01": .33}))
        webs.append(self.edge(lines["pinky"], half["pinky"], "pinky"))
        peaks = []
        for n, digit in enumerate(FINGERS):
            line, size = lines[digit], SIZE[digit]
            back, pad = self.grown(11.6, size), self.grown(11.4, size)
            peaks.append(self.vert(line[0] + Vector((-.001, 0, self.grown(13.4, size))), {"hand": 1 - PEAK, f"{digit}_01": PEAK}))
            top, low = self.at(line, .26), self.at(line, .50)
            over = [self.vert(top + Vector((0, s * half[digit] * SIDE, back)), {"hand": .16, f"{digit}_01": .84}) for s in (-1, 1)]
            under = [self.vert(low + Vector((0, s * half[digit] * BOTTOM, -pad)), {"hand": .30, f"{digit}_01": .70}) for s in (1, -1)]
            roots[digit] = [*over, webs[n + 1], *under, webs[n]]
        self.back(last, peaks, roots, webs)
        self.fold(last, roots, webs)
        return lines, roots

    @staticmethod
    def at(line, share):
        return line[0].lerp(line[1], share)

    def edge(self, line, out, digit):
        """The outer side point of the index's or the little finger's first ring."""
        return self.vert(self.at(line, .30) + Vector((0, out, 0)), {"hand": .26, f"{digit}_01": .74})

    def back(self, last, peaks, roots, webs):
        """The back of the hand over the knuckles, and the dips between them down to the webs."""
        face, colour = self.skin.face, self.colour
        for n, digit in enumerate(FINGERS):
            one, two = roots[digit][:2]
            face((peaks[n], one, two), colour)
            if n < 3:
                other = roots[FINGERS[n + 1]][0]
                face((last[n + 1], last[n + 2], peaks[n + 1], peaks[n]), colour)
                face((peaks[n], two, other, peaks[n + 1]), colour)
                face((two, webs[n + 1], other), colour)
        face((last[0], last[1], peaks[0]), colour)
        face((last[0], peaks[0], roots["index"][0], webs[0]), colour)
        face((last[5], peaks[3], last[4]), colour)
        face((last[5], webs[4], roots["pinky"][1], peaks[3]), colour)

    def fold(self, last, roots, webs):
        """The underside: from the palm to the fold where the fingers begin."""
        face, colour = self.skin.face, self.colour
        below = [last[9], last[8], last[7], last[6]]                                # index to little finger
        for n, digit in enumerate(FINGERS):
            far, near = roots[digit][3:5]
            face((below[n], near, far), colour)
            if n < 3:
                other = roots[FINGERS[n + 1]][4]
                face((below[n], far, other, below[n + 1]), colour)
                face((far, webs[n + 1], other), colour)
        face((last[0], webs[0], roots["index"][4], below[0]), colour)
        face((last[5], below[3], roots["pinky"][3], webs[4]), colour)

    def spot(self, line, digit, joint, share):
        """(point, direction, weights) on a digit: on a joint both sides of it move the ring."""
        a, b = line[joint - 1], line[joint]
        name = f"{digit}_0{joint}"
        weights = {f"{digit}_0{joint - 1}": .5, name: .5} if share == 0 else {name: 1.0}
        way = (b - a).normalized()
        if share == 0:
            way = (way + (a - line[joint - 2]).normalized()).normalized()
        return a.lerp(b, share), way, weights

    def digit(self, line, digit, ring, rows, up_of, nail_band):
        """The rings of a digit from the one it starts in to its closed tip."""
        size = SIZE.get(digit, 1.0)
        for n, (joint, share, half, back, pad) in enumerate(rows):
            at, way, weights = self.spot(line, digit, joint, share)
            up = up_of(way)
            new = self.ring(_hex(at, way.cross(up) * -1, up, *(self.grown(v, size) for v in (half, back, pad))), weights)
            if n == nail_band + 1 and self.nail:
                self.band(ring, new, (0,))
                self.skin.face((ring[0], ring[1], new[1], new[0]), self.nail)
            else:
                self.band(ring, new)
            ring = new
        self.skin.face(ring[::-1], self.colour)

    def thumb(self, palm):
        """Out of the gap in the palm: the ball, two bones and the nail."""
        near, far = palm[THUMB_BAND + len(WRIST)], palm[THUMB_BAND + len(WRIST) + 1]
        # round the gap in the order of a ring of six: the nail's side from the fingertips' end, the pad's side
        gap = [near[0], far[0], far[9], far[8], near[8], near[9]]
        line = self.line("thumb")
        rows = list(THUMB)
        _joint, share, half, back, pad = rows.pop(0)
        at, way = line[0].lerp(line[1], share), (line[1] - line[0]).normalized()
        up = self.away(way)
        ball = self.ring(_hex(at, way.cross(up) * -1, up, *(self.grown(v) for v in (half, back, pad))), {"hand": .35, "thumb_01": .65})
        self.band(gap, ball)
        self.digit(line, "thumb", ball, rows, self.away, 3)

    @staticmethod
    def away(way):
        """The side of the thumb's nail."""
        return (-PAD - way * -PAD.dot(way)).normalized()

    @staticmethod
    def over(way):
        """The side of a finger's nail."""
        up = Vector((0, 0, 1))
        return (up - way * up.dot(way)).normalized()

    def draw(self):
        self.skin.part()
        first = len(self.skin.faces)
        palm = self.palm()
        lines, roots = self.knuckles(palm[-1])
        for digit in FINGERS:
            self.digit(lines[digit], digit, roots[digit], FINGER, self.over, NAIL_BAND)
        self.thumb(palm)
        self.skin.split_mirrored(first)


def hand(f, side, sgn, colour, ease=0.0):
    """A whole detailed hand on a figure; ease > 0 makes it a glove, which has no nails."""
    _Hand(f, side, sgn, colour, ease).draw()
