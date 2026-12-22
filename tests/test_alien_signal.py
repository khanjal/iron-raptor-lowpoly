from itertools import combinations

from tests import aliencheck, alienlimbs


class SignalIntelligence(aliencheck.Race):
    race = "SignalIntelligence"

    def test_rings_never_touch_each_other(self):
        for name, model in self.models.items():
            rings = [i for i, p in enumerate(model.parts) if model.names[p.bone].startswith("Ring")]
            pairs = [(i, j) for i, j in combinations(rings, 2) if model.parts[i].bone != model.parts[j].bone]
            for clip in model.clips if pairs else ():
                seen = {}
                for key in range(0, model.keys(clip), aliencheck.RINGS):
                    with self.subTest(name, clip=clip, key=key):
                        posed = alienlimbs.Moment(model, model.pose(clip, key))
                        self.assertEqual([(i, j) for i, j in pairs if posed.touch(i, j, seen)], [])
