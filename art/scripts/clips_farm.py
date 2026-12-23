"""Extra clips for the farm animals (tools/build_site_assets.py adds them after Idle and Walk): Graze (the pig: Root) and Run, on the deer's grazing
(clips_wild) and the gallop engine (clip_gallop). A species is a row of CLIPS: its feeding and running numbers; the pose functions are shared.

Numbers are as in clips_wild.py and clip_gallop.py: lengths are shares of the leg, angles degrees (positive pitch lowers the front), times shares of
the clip or stride. Ground speed of a run = reach * leg * rate / duty.
"""

import functools
import math

import clip_gallop as gallop
import clip_kit as kit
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


# a goat and a sheep take quick small bites and chew fast. The goat's face hangs past the vertical, so the muzzle and not the beard is lowest and the horns
# ride behind the neck
GOAT_GRAZE = {"pitch": 1.0, "drop": 0.0, "chest": 11.0, "ahead": {"LF": 0.30, "RF": -0.12}, "split": 0.85, "long": 1.20, "gaze": -96.0, "muzzle": 0.02,
              "chews": 14, "chew_nod": 6.0, "grind": 3.0, "aside": -5.0, "ear_back": 8.0}
# the sheep's legs are short: its feet stand less far apart, and the chest dips more
SHEEP_GRAZE = {"pitch": 1.0, "drop": 0.0, "chest": 14.0, "ahead": {"LF": 0.14, "RF": -0.10}, "split": 0.85, "long": 1.20, "gaze": -80.0, "muzzle": 0.02,
               "chews": 14, "chew_nod": 6.0, "grind": 3.0, "aside": -5.0, "ear_back": 6.0}

# a pig roots with its snout disc on the ground: short shoves forward and up (`shoves`: their times in the loop), each lifting the chest `give` degrees,
# the neck `push` and the snout `flip`; a side to side sweep of `sweep` degrees; then it chews (`chews` cycles a loop) while the neck is up `rise`
PIG_ROOT = {"pitch": 2.0, "drop": 0.0, "chest": 3.0, "ahead": {"LF": 0.08, "RF": -0.06}, "split": 0.80, "long": 1.04, "gaze": -48.0, "muzzle": 0.004,
            "shoves": (0.06, 0.20, 0.34, 0.90), "give": 2.5, "push": 6.0, "flip": 9.0, "sweep": 7.0, "rise": 6.0, "chews": 16, "chew_nod": 3.0}


def root(p, rig, t):
    """The pig's rooting: digging shoves with the snout on the ground, then a pause to chew."""
    bend = clips_wild.reach_down(rig, p)
    kit.reset(rig)
    legs = gallop.legs_of(rig)
    shove = sum(clips_wild.pulse(t, at, 0.06) for at in p["shoves"])
    chewing = gallop.smooth((t - 0.45) / 0.07) * gallop.smooth((0.80 - t) / 0.07)
    chew = chewing * (0.5 - 0.5 * math.cos(2 * math.pi * p["chews"] * t))
    clips_wild.lowered_body(rig, legs, dict(p, chest=p["chest"] - p["give"] * shove))
    sweep = p["sweep"] * math.sin(2 * math.pi * 2 * t) * (1.0 - 0.7 * chewing)
    clips_wild.neck_down(rig, p, bend - p["push"] * shove - p["rise"] * chewing, nod=-p["flip"] * shove - p["chew_nod"] * chew, yaw=sweep)
    flop = 9.0 * math.sin(2 * math.pi * 4 * t)                                     # the ears lag the head's sweeps
    clips_wild.ears(rig, (-4.0 + flop - 8.0 * shove, 0.0), (-4.0 - flop - 8.0 * shove, 0.0))
    wag = 26.0 * math.sin(2 * math.pi * 11 * t)
    clips_wild.tail(rig, (8.0, 0.0, 0.0), (wag * 0.5, wag * 0.8, wag))


def _run(keys, duty, reach, drop, fold, lift, **more):
    """A small animal's bounding gallop: the hind hooves land almost together, then the front ones; the head is carried level. A stride is
    `keys` keys at 60 a second and each hoof lands on one of them, so a key never catches a hoof still arriving."""
    feet = {foot: duty for foot in gallop.FEET}
    return dict(COW_RUN, rate=60 / keys, duty=feet, reach={"Front": reach, "Hind": reach}, centre={"Front": 0.02, "Hind": -0.03}, drop=drop,
                touchdown={"LH": 0.0, "RH": 2 / keys, "LF": round(0.40 * keys) / keys, "RF": round(0.50 * keys) / keys},
                neck=(2.0, 2.0, 0.50), head=(-4.0, 1.5, 0.95),
                stiff={"Front": 0.4, "Hind": 0.0}, fold={"Front": fold[0], "Hind": fold[1]}, lift={"Front": lift[0], "Hind": lift[1]},
                slide={"Front": 0.12, "Hind": 0.0}, **more)


GOAT_RUN = _run(23, 0.19, 0.565, 0.115, (75.0, 55.0), (0.19, 0.15), bob=(0.0, 0.035, 0.86), pitch=(0.5, 3.0, 0.50), flex=(0.0, 4.0, 0.88))
SHEEP_RUN = _run(23, 0.19, 0.633, 0.115, (70.0, 50.0), (0.19, 0.17), width={"Front": 0.0, "Hind": 0.08}, gather={"Front": -0.05, "Hind": 0.09},
                 bob=(0.0, 0.035, 0.86), pitch=(0.5, 3.0, 0.50), flex=(0.0, 3.0, 0.88))
PIG_RUN = _run(20, 0.21, 0.54, 0.035, (55.0, 40.0), (0.14, 0.14), bob=(0.0, 0.018, 0.86), pitch=(0.5, 1.5, 0.50), flex=(0.0, 1.0, 0.88),
               ears=0.0)


def _farm(graze_p, run_p):
    """The two clips of one species: {clip: (pose, seconds, keys a second, loop)}."""
    return {
        "Graze": (functools.partial(clips_wild.graze, graze_p), 5.5, 30, True),
        "Run": (functools.partial(clips_wild.bolt, run_p), gallop.seconds(run_p), 60, True),
    }


CLIPS = {
    "cow": _farm(COW_GRAZE, COW_RUN),
    "horse": _farm(HORSE_GRAZE, HORSE_RUN),
    "goat": _farm(GOAT_GRAZE, GOAT_RUN),
    "sheep": _farm(SHEEP_GRAZE, SHEEP_RUN),
    "pig": {"Root": (functools.partial(root, PIG_ROOT), 4.0, 30, True),
            "Run": (functools.partial(clips_wild.bolt, PIG_RUN), gallop.seconds(PIG_RUN), 60, True)},
}


def add(key, rig):
    """Key the farm animal's own clips (one with none is left as it was)."""
    clips_wild.add(key, rig, CLIPS)
