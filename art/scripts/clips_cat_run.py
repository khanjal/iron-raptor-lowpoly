"""The cats' Run on the quadruped rig: a rotary gallop on the spot, one stride a loop. cat_run_moves.py works it out from the paws, without Blender; this puts it
on the rig after the other clips, whose keys it leaves alone. The speed over the ground is in art/data/gaits.json, measured in the GLBs by
tests/test_cat_run.py."""

import cat_run_moves as moves
import clip_kit as kit
import clips_cat_rest as rest


def stride(key, rig):
    """The Run of one cat, from its rig."""
    body = rest.body_of(rig)
    rest.standing(rig)
    stand = rest.taken(rig, body)
    kit.reset(rig)
    return moves.Run(body, stand, moves.plan_of(key)).settle()


def add(key, rig):
    """Key Run on a cat (any other animal is left as it was)."""
    if not key.startswith("cat_"):
        return
    made = stride(key, rig)
    kit.key_clip(rig, "Run", lambda r, t: rest.wear(r, made.pose(t)), made.seconds, fps=moves.RATE, loop=True)
    print(f"REPORT {rig.name} Run {moves.plan_of(key)['speed']} m/s, {made.seconds:.4f} s a stride, a hind leg too short by {made.short * 1000:.1f} mm")
