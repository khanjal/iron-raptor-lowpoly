"""Road, sidewalk and track pieces that are meant to join have the same section on both sides of the joint.

Read from the exported GLBs, in Blender space (X right, Y back, Z up), metres. A joint is a vertical plane; the section there is the set of
(position across the joint from its middle, height) of the corners lying in it. Paint lines and joints are colour split into the surface, so
their positions are corners of the section too.
"""
import json
import unittest

from tests.test_containers_street import ROOT, mesh_of, pieces

NEAR = 0.0015       # m: how far two corners may be apart and count as the same
ROADS = ("GR_Road_Straight_01", "GR_Road_Straight_Worn_01", "GR_Road_Crosswalk_01", "GR_Road_Manhole_01", "GR_Road_RailCrossing_01")
WALKS = ("GR_Sidewalk_Ramp_01", "GR_Sidewalk_Driveway_01", "GR_Sidewalk_Drain_01", "GR_Sidewalk_RailCrossing_01")
STRAIGHT, WALK, TRACK = ROADS[0], "GR_Sidewalk_01", "GR_RailTrack_01"
CROSSING = "GR_Road_RailCrossing_01"
WALK_CROSSING = "GR_Sidewalk_RailCrossing_01"
LONG = ("GR_Sidewalk_Driveway_01", WALK_CROSSING)          # 6 m long, the others 3 m
CORNER, TEE, CROSS = "GR_Road_Corner_01", "GR_Road_T_01", "GR_Road_Crossroads_01"
INNER, OUTER = "GR_Sidewalk_Inner_01", "GR_Sidewalk_Outer_01"
TRACK_TOP = 0.425       # fresh_rail.py: the rail heads of the track piece, which the crossing has level with the road
RAIL_REACH = 0.82       # m: beyond the rails' feet
PANEL_REACH = 1.2       # m: the outer edges of the rubber panels

# (piece, axis of the joint's normal, where the joint plane is, the other coordinate of the road's or walk's middle there)
OPENINGS = ((CORNER, 1, -4.5, -1.5), (CORNER, 0, 4.5, 1.5),
            (TEE, 0, -6.0, 1.5), (TEE, 0, 6.0, 1.5), (TEE, 1, -4.5, 0.0),
            (CROSS, 0, -6.0, 0.0), (CROSS, 0, 6.0, 0.0),
            (CROSS, 1, -6.0, 0.0), (CROSS, 1, 6.0, 0.0))
# the sidewalk ends of the corner pieces and rings: (piece, axis, plane, middle of the walk's width, which way the curb faces)
WALK_ENDS = ((TEE, 1, -4.5, -3.75, -1), (TEE, 1, -4.5, 3.75, 1), (TEE, 0, -6.0, -2.25, -1),
             (TEE, 0, 6.0, -2.25, -1),
             (CROSS, 1, -6.0, -3.75, -1), (CROSS, 1, -6.0, 3.75, 1),
             (CROSS, 1, 6.0, -3.75, -1), (CROSS, 1, 6.0, 3.75, 1),
             (CROSS, 0, -6.0, -3.75, -1), (CROSS, 0, -6.0, 3.75, 1),
             (CROSS, 0, 6.0, -3.75, -1), (CROSS, 0, 6.0, 3.75, 1),
             (INNER, 1, -1.5, -0.75, 1), (INNER, 0, 1.5, 0.75, -1),
             (OUTER, 1, -5.25, -4.5, -1), (OUTER, 0, 5.25, 4.5, 1))


def corners(asset):
    found = pieces()[asset]
    return [p for tris in mesh_of(found).values() for t in tris for p in t]


def blender(points):
    return [(x, -z, y) for x, y, z in points]


def points_of(asset):
    return blender(corners(asset))


def section(points, axis, plane, middle=0.0, sign=1, width=None):
    """The (across, height) of the corners in the plane points[axis] = plane, seen so that `sign` mirrors them; only those within `width`
    of the middle."""
    other = 1 - axis
    out = set()
    for p in points:
        across = sign * (p[other] - middle)
        if abs(p[axis] - plane) < NEAR and (width is None or abs(across) <= width + NEAR):
            out.add((round(across, 3), round(p[2], 3)))
    return out


def same(one, other):
    """Whether every corner of each section has one of the other within NEAR."""
    def covered(a, b):
        return all(any(abs(u - v) <= NEAR and abs(w - z) <= NEAR for v, z in b) for u, w in a)
    return bool(one) and covered(one, other) and covered(other, one)


def fits(found, plain):
    """Whether a sidewalk's end has the plain one's section: all its corners, and any more (a longer piece's own stations) on its flat top
    or bottom."""
    def near(c, pool):
        return any(abs(c[0] - u) <= NEAR and abs(c[1] - z) <= NEAR for u, z in pool)
    inside = (min(u for u, _ in plain) + NEAR, max(u for u, _ in plain) - NEAR)
    flat = {max(z for _, z in plain), min(z for _, z in plain)}
    extra = [c for c in found if not near(c, plain)]
    return all(near(c, found) for c in plain) and all(inside[0] < u < inside[1] and z in flat for u, z in extra)


def above_the_road_face(found):
    """A corner piece's section without the foot of the curb face, which it shares with its own road slab and that slab's corners."""
    return {(u, z) for u, z in found if not (abs(u + 0.75) < NEAR and z <= 0.001)}


def road_end(points, end):
    return section(points, 1, end * 3.0, width=3.0)


class RoadJoints(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        names = {STRAIGHT, WALK, TRACK, CROSSING, *ROADS, *WALKS, *(o[0] for o in OPENINGS), *(w[0] for w in WALK_ENDS)}
        cls.points = {aid: points_of(aid) for aid in names}
        cls.road = road_end(cls.points[STRAIGHT], -1)
        cls.walk = section(cls.points[WALK], 1, -1.5)

    def test_straight_pieces_join_end_to_end_both_ways_round(self):
        mirrored = {(-u, z) for u, z in self.road}
        self.assertTrue(same(self.road, mirrored), "the road's section is not the same turned round")
        for aid in ROADS:
            for end in (-1, 1):
                with self.subTest(model=aid, end=end):
                    self.assertTrue(same(road_end(self.points[aid], end), self.road), sorted(road_end(self.points[aid], end)))

    def test_corner_and_junctions_open_with_the_straights_section(self):
        for aid, axis, plane, middle in OPENINGS:
            with self.subTest(model=aid, axis=axis, plane=plane):
                found = {(u, z) for u, z in section(self.points[aid], axis, plane, middle, width=3.0) if z <= 0.001}
                self.assertTrue(same(found, self.road), sorted(found))

    def test_sidewalks_join_the_plain_one(self):
        for aid, length in [(w, 6.0 if w in LONG else 3.0) for w in (WALK, *WALKS)]:
            for end in (-1, 1):
                with self.subTest(model=aid, end=end):
                    found = section(self.points[aid], 1, end * length / 2)
                    if aid == "GR_Sidewalk_Drain_01":
                        found = {(u, z) for u, z in found if z >= -0.151}
                    self.assertTrue(fits(found, self.walk), sorted(found))

    def test_rings_and_corner_walks_join_the_plain_one(self):
        for aid, axis, plane, middle, sign in WALK_ENDS:
            with self.subTest(model=aid, axis=axis, plane=plane, middle=middle):
                found = section(self.points[aid], axis, plane, middle, sign, width=0.75)
                wanted = self.walk
                if aid.startswith("GR_Road"):
                    found, wanted = above_the_road_face(found), above_the_road_face(wanted)
                self.assertTrue(same(found, wanted), sorted(found))

    def test_sidewalks_meet_the_roads_side(self):
        side = [p for p in self.points[STRAIGHT] if abs(p[0] - 3.0) < NEAR]
        self.assertAlmostEqual(min(p[2] for p in side), -0.15, delta=NEAR)
        self.assertAlmostEqual(max(p[2] for p in side), 0.0, delta=NEAR)
        for aid in (WALK, *WALKS):
            with self.subTest(model=aid):
                face = [p for p in self.points[aid] if abs(p[0] + 0.75) < NEAR and p[2] > -0.151]      # the inlet's pit goes on down
                self.assertAlmostEqual(min(p[0] for p in self.points[aid]), -0.75, delta=NEAR)
                self.assertAlmostEqual(min(p[2] for p in face), -0.15, delta=NEAR)
                self.assertGreaterEqual(max(p[2] for p in face), 0.0)

    def test_ring_curbs_lie_on_the_corner_roads_edges(self):
        road = [(p[0], p[1]) for p in self.points[CORNER]]
        for aid, centre, radius, at in ((INNER, (1.5, -1.5), 3.0, (3.0, -3.0)),
                                        (OUTER, (5.25, -5.25), 9.0, (-0.75, 0.75))):
            curb = {(round(p[0] + at[0], 4), round(p[1] + at[1], 4)) for p in self.points[aid]
                    if abs(((p[0] - centre[0]) ** 2 + (p[1] - centre[1]) ** 2) ** 0.5 - radius) < 0.02 and p[2] < -0.14}
            edge = [q for q in road if abs(((q[0] - 4.5) ** 2 + (q[1] + 4.5) ** 2) ** 0.5 - radius) < NEAR]
            with self.subTest(model=aid):
                missed = [q for q in edge if not any(abs(q[0] - u) < NEAR and abs(q[1] - v) < NEAR for u, v in curb)]
                self.assertTrue(edge)
                self.assertEqual(missed, [], "corners of the road's edge that the curb does not share")

    def test_track_joins_track_and_the_crossings_rails(self):
        track = self.points[TRACK]
        one, other = section(track, 1, -1.5), section(track, 1, 1.5)
        self.assertTrue(same(one, other), "the two ends of the track differ")
        rails = {(u, round(z - TRACK_TOP, 3)) for u, z in one if z >= TRACK_TOP - 0.149 and abs(u) <= RAIL_REACH}
        for end in (-1, 1):
            # the crossing's track runs along X: its own across is Y
            found = {(u, z) for u, z in section(self.points[CROSSING], 0, end * 3.0, width=RAIL_REACH)}
            with self.subTest(end=end):
                self.assertTrue(rails)
                missed = [c for c in rails if not any(abs(c[0] - u) <= NEAR and abs(c[1] - z) <= NEAR for u, z in found)]
                self.assertEqual(missed, [], "corners of the track's rails that the crossing does not have")

    def test_the_track_runs_on_level_through_the_sidewalk(self):
        found = self.points[WALK_CROSSING]
        road = section(self.points[CROSSING], 0, 3.0, width=PANEL_REACH)
        for end in (-1, 1):
            with self.subTest(end=end):
                walk = section(found, 0, end * 0.75, width=PANEL_REACH)
                self.assertTrue(same(walk, road), sorted(walk ^ road))
        self.assertAlmostEqual(max(p[2] for p in found if abs(p[1]) <= PANEL_REACH + NEAR), 0.0, delta=NEAR)
        rise = 0.15 / (3.0 - PANEL_REACH)
        for x, y, z in found:
            if z > NEAR:
                self.assertLessEqual(z, (abs(y) - PANEL_REACH) * rise + NEAR, f"steeper than 1:12 at {x:.2f}, {y:.2f}")

    def test_a_piece_shifted_1_cm_is_caught(self):
        for shift in ((0.01, 0.0, 0.0), (0.0, 0.0, 0.01)):
            moved = [tuple(c + d for c, d in zip(p, shift)) for p in self.points[STRAIGHT]]
            with self.subTest(shift=shift):
                self.assertFalse(same(road_end(moved, 1), self.road))
        walk = [(p[0] + 0.01, p[1], p[2]) for p in self.points[WALK]]
        self.assertFalse(same(section(walk, 1, 1.5), self.walk))

    def test_the_manifest_lists_them(self):
        manifest = json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))
        ids = {a["id"] for a in manifest["assets"]}
        self.assertLessEqual({STRAIGHT, WALK, TRACK, *ROADS, *WALKS}, ids)


if __name__ == "__main__":
    unittest.main()
