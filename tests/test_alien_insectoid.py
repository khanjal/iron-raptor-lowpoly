from tests import aliencheck

OLD_BONES = {"Root", "Hips", "Spine", "Head", "Abdomen"} | {f"{n}_{s}" for n in ("UpperArm", "Fore", "Arm2", "Thigh", "Shin", "Foot") for s in "LR"}


class Insectoid(aliencheck.Race):
    race = "Insectoid"
    feet = "Foot_"
    test_no_limb_passes_through_another = None          # in test_alien_insectoid_limbs.py

    def test_the_insectoid_keeps_the_first_ones_bones_and_clips(self):
        self.assertLessEqual(OLD_BONES, set(self.models["GA_Insectoid_01"].names))
        self.assertLessEqual({"Idle", "Walk", "Run", "Carry"}, set(self.models["GA_Insectoid_01"].clips))
