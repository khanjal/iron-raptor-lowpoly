"""Extra clips for the farm animals (tools/build_site_assets.py adds them after Idle and Walk): Graze and Run, on the deer's grazing (clips_wild) and
the gallop engine (clip_gallop). A species is a row of CLIPS: its grazing and running numbers; the pose functions are shared.

Numbers are as in clips_wild.py and clip_gallop.py: lengths are shares of the leg, angles degrees (positive pitch lowers the front), times shares of
the clip or stride. Ground speed of a run = reach * leg * rate / duty.
"""

import functools

import clip_gallop as gallop
import clips_wild

# a cow grazes with its chest low and one front foot ahead. The bend is mostly at the root of the neck and the face hangs steep, so the horns stay out of
# the nape; `chews` is the chewing cycles in one loop,
# each a nod of `chew_nod` degrees and a `grind` to the side; the head is held `aside` (negative: to the right) and the ears `ear_back`, clear of the left leg
COW_GRAZE = {"pitch": 1.0, "drop": 0.0, "chest": 11.0, "ahead": {"LF": 0.32, "RF": -0.24}, "split": 0.85, "long": 1.20, "gaze": -82.0, "muzzle": 0.02,
             "chews": 7, "chew_nod": 7.0, "grind": 3.0, "aside": -6.0, "ear_back": 12.0}

# a heavy canter on the right lead: the legs swing from shoulder and hip, the back rocks a little, the head is carried level and forward
COW_RUN = {
    "rate": 1.875,                                      # 32 keys a stride at 60 a second
    "touchdown": {"LH": 0.0, "RH": 0.18, "LF": 0.24, "RF": 0.44},
    "duty": {"LH": 0.30, "RH": 0.30, "LF": 0.30, "RF": 0.30},
    "reach": {"Front": 0.68, "Hind": 0.68},
    "centre": {"Front": -0.02, "Hind": -0.05},
    "width": {"Front": 0.0, "Hind": 0.05},              # the hind hooves pass outside the udder and the front ones
    "gather": {"Front": -0.01, "Hind": 0.03},
    "splay": {"Front": 0.0, "Hind": 0.0},
    "lift": {"Front": 0.17, "Hind": 0.13},
    "fold": {"Front": 85.0, "Hind": 55.0},
    "tuck": {"Front": 0.05, "Hind": 0.0},
    "heel": {"Front": 30.0, "Hind": 30.0},
    "slide": {"Front": 0.12, "Hind": 0.0},
    "stiff": {"Front": 0.5, "Hind": 0.0},
    "drop": 0.07,
    "bob": (0.0, 0.022, 0.86),
    "pitch": (0.5, 4.0, 0.50),
    "flex": (0.0, 3.0, 0.88),
    "neck": (10.0, 3.0, 0.50),
    "head": (-8.0, 2.5, 0.95),
    "ears": -14.0,
    "tail": (24.0, 8.0, 4.0),
    "tail_wave": 5.0,
}


# a horse stands taller on longer legs: its neck reaches down, with one front foot well ahead, and it chews faster than the cow
HORSE_GRAZE = {"pitch": 2.0, "drop": 0.0, "chest": 9.0, "ahead": {"LF": 0.30, "RF": -0.15}, "split": 0.70, "long": 1.18, "gaze": -72.0, "muzzle": 0.02,
               "chews": 10, "chew_nod": 6.0, "grind": 3.0, "aside": -5.0, "ear_back": 8.0}
# clip_gallop's defaults are a horse's gallop; here the stance is short and the legs' tops move little, for 9.5 m/s; 28 keys a stride
HORSE_RUN = {
    "rate": 60 / 28,
    "duty": {"LH": 0.21, "RH": 0.21, "LF": 0.21, "RF": 0.21},
    "reach": {"Front": 0.72, "Hind": 0.72},
    "slide": {"Front": 0.12, "Hind": 0.02},
    "stiff": {"Front": 0.4, "Hind": 0.0},
    "shift_limit": 0.09,
    "sink": {"Front": 0.0, "Hind": 0.035},
}


def _farm(graze_p, run_p):
    """The two clips of one species: {clip: (pose, seconds, keys a second, loop)}."""
    return {
        "Graze": (functools.partial(clips_wild.graze, graze_p), 5.5, 30, True),
        "Run": (functools.partial(clips_wild.bolt, run_p), gallop.seconds(run_p), 60, True),
    }


CLIPS = {
    "cow": _farm(COW_GRAZE, COW_RUN),
    "horse": _farm(HORSE_GRAZE, HORSE_RUN),
}


def add(key, rig):
    """Key the farm animal's own clips (one with none is left as it was)."""
    clips_wild.add(key, rig, CLIPS)
