"""tools/clip_check.py's measurements that need no numpy: contact spells, footfall order, flights, the planted point's slide, the contact polygon."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import clip_check

TOL = 0.01


def flags(text):
    return [c == "#" for c in text]


def foot(along, height=0.0, side=0.0):
    """A flat sole of two vertices whose heel is at `along`."""
    return [(side, along, height), (side, along + 0.1, height)]


def walk(speed, stumble=0.0, samples=10, down=6):
    """A foot planted for `down` samples going back `speed` a sample (the third one pushed `stumble` further), then swung forward."""
    frames = [foot(-speed * k + (stumble if k == 2 else 0.0)) for k in range(down)]
    frames += [foot(-speed * (down - 1) * (1 - k / (samples - down + 1)), height=0.05) for k in range(1, samples - down + 1)]
    return frames


class Spells(unittest.TestCase):
    def test_runs_wrap_in_a_cycle_only(self):
        self.assertEqual(clip_check.runs(flags("##..#"), True), [(4, 3)])
        self.assertEqual(clip_check.runs(flags("##..#"), False), [(0, 2), (4, 1)])
        self.assertEqual(clip_check.runs(flags("###"), True), [(0, 3)])
        self.assertEqual(clip_check.runs(flags("..."), True), [])

    def test_footfall_order_and_flights(self):
        feet = {"hind": flags("##......"), "front": flags("....##.."), "other": flags("########")}
        self.assertEqual(clip_check.footfalls(feet), [("hind", 0.0), ("front", 0.5)])
        del feet["other"]
        count, share = clip_check.flights(feet, True)
        self.assertEqual(count, 2)
        self.assertAlmostEqual(share, 0.5)


class Tolerance(unittest.TestCase):
    def test_it_scales_with_the_model_and_keeps_the_floor_for_props(self):
        self.assertAlmostEqual(clip_check.contact_tolerance(0.004, 0.014), 0.000056)      # an ant: not its whole swing
        self.assertAlmostEqual(clip_check.contact_tolerance(0.02, 0.2), 0.0003)
        self.assertAlmostEqual(clip_check.contact_tolerance(1.6, 2.4), 0.0048)


class Slide(unittest.TestCase):
    def test_even_steps_give_the_speed_and_no_slide(self):
        paths = clip_check.track(walk(0.02), TOL, True)
        speed = clip_check.speed_of(paths, 0.1)
        self.assertAlmostEqual(speed, 0.2)
        for value in clip_check.slide_of(paths, speed, 0.1):
            self.assertAlmostEqual(value, 0.0)

    def test_a_stumble_is_slide_along(self):
        paths = clip_check.track(walk(0.02, stumble=0.008), TOL, True)
        along, side, up = clip_check.slide_of(paths, clip_check.speed_of(paths, 0.1), 0.1)
        self.assertAlmostEqual(along, 0.004)
        self.assertAlmostEqual(side + up, 0.0)

    def test_a_roll_onto_the_toe_is_not_slide(self):
        flat = [(0.0, 0.0, 0.0), (0.0, 0.1, 0.0)]
        heel_up = [(0.0, 0.01, 0.03), (0.0, 0.1, 0.0)]
        paths = clip_check.track([flat, flat, heel_up, heel_up], TOL, False)
        self.assertAlmostEqual(clip_check.drift_of(paths), 0.0)


class Legs(unittest.TestCase):
    def test_feet_and_leg_tops_by_bone_names(self):
        parents = {"Body": None, "Chest": "Body", "FrontUpper_L": "Chest", "FrontLower_L": "FrontUpper_L", "FrontFoot_L": "FrontLower_L",
                   "FrontUpper_R": "Chest", "FrontLower_R": "FrontUpper_R", "FrontFoot_R": "FrontLower_R", "Leg_L0": "Body", "Shin_L0": "Leg_L0"}
        feet = clip_check.default_feet(list(parents))
        self.assertEqual(feet["Leg_L0"], ["Shin_L0"])
        tops = clip_check.leg_tops(parents, feet)
        self.assertEqual(tops["FrontFoot_L"], "FrontUpper_L")
        self.assertEqual(tops["Leg_L0"], "Leg_L0")

    def test_a_persons_foot_is_one_foot(self):
        self.assertEqual(clip_check.default_feet(["foot_l", "ball_l", "calf_l"]), {"foot_l": ["foot_l", "ball_l"]})


class Polygon(unittest.TestCase):
    def test_hull_and_margin(self):
        square = clip_check.hull([(0, 0), (1, 0), (1, 1), (0, 1), (0.5, 0.5)])
        self.assertEqual(len(square), 4)
        self.assertAlmostEqual(clip_check.margin(square, (0.5, 0.2)), 0.2)
        self.assertAlmostEqual(clip_check.margin(square, (1.3, 0.5)), -0.3)
        self.assertAlmostEqual(clip_check.margin(clip_check.hull([(0, 0), (1, 0)]), (0.5, 0.1)), -0.1)


if __name__ == "__main__":
    unittest.main()
