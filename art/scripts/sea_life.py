"""Build the sea animals as skinned, animated models (Swim or Walk, and Idle) and the static shells and corals. Run in Blender:
import runpy; runpy.run_path(r"<repo>/art/scripts/sea_life.py", run_name="__main__")
Optional global SEA_LIST (keys of CREATURES). Sizes and details are in docs/assets/briefs/sea-life.md.
"""

import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import sea_shapes
import sea_tidy
import sea_rig
import sea_fish
import sea_sharks
import sea_mammals
import sea_rays
import sea_whales
import sea_seal
import sea_turtle
import sea_soft
import sea_crab
import sea_star
import sea_shells
import sea_fish2
import sea_round_fish
import sea_odd_fish
import sea_seahorse
import sea_curve
import sea_pinnipeds
import sea_manatee
import sea_walrus

for _m in (common, sea_shapes, sea_tidy, sea_rig, sea_fish, sea_sharks, sea_mammals, sea_rays, sea_whales,
           sea_seal, sea_turtle, sea_soft, sea_crab, sea_star, sea_shells, sea_fish2, sea_round_fish,
           sea_odd_fish, sea_seahorse, sea_curve, sea_pinnipeds, sea_manatee,
           sea_walrus):
    importlib.reload(_m)

key_clips = sea_rig.key_clips
CREATURES = {                        # key -> (builder(id) -> Sea, id)
    "perch": (sea_fish.perch, "GN_Perch_01"),
    "trout": (sea_fish.trout, "GN_Trout_01"),
    "clownfish": (sea_fish.clownfish, "GN_Clownfish_01"),
    "blue_tang": (sea_fish.blue_tang, "GN_BlueTang_01"),
    "great_white": (sea_sharks.great_white, "GN_GreatWhiteShark_01"),
    "hammerhead": (sea_sharks.hammerhead, "GN_Hammerhead_01"),
    "manta": (sea_rays.manta, "GN_MantaRay_01"),
    "dolphin": (sea_mammals.dolphin, "GN_Dolphin_01"),
    "orca": (sea_whales.orca, "GN_Orca_01"),
    "humpback": (sea_whales.humpback, "GN_HumpbackWhale_01"),
    "seal": (sea_seal.seal, "GN_Seal_01"),
    "turtle": (sea_turtle.green_turtle, "GN_SeaTurtle_01"),
    "octopus": (sea_soft.octopus, "GN_Octopus_01"),
    "jellyfish": (sea_soft.jellyfish, "GN_Jellyfish_01"),
    "crab": (sea_crab.crab, "GN_ShoreCrab_01"),
    "starfish": (sea_star.starfish, "GN_Starfish_01"),
    "scallop": (sea_shells.scallop, "GN_Shell_Scallop_01"),
    "whelk": (sea_shells.whelk, "GN_Shell_Whelk_01"),
    "cockle": (sea_shells.cockle, "GN_Shell_Cockle_01"),
    "conch": (sea_shells.conch, "GN_Shell_Conch_01"),
    "branch_coral": (sea_shells.branch_coral, "GN_Coral_Branch_01"),
    "brain_coral": (sea_shells.brain_coral, "GN_Coral_Brain_01"),
    "fan_coral": (sea_shells.fan_coral, "GN_Coral_Fan_01"),
    "tuna": (sea_fish2.tuna, "GN_Tuna_01"),
    "swordfish": (sea_fish2.swordfish, "GN_Swordfish_01"),
    "whale_shark": (sea_fish2.whale_shark, "GN_WhaleShark_01"),
    "goldfish": (sea_round_fish.goldfish, "GN_Goldfish_01"),
    "pufferfish": (sea_round_fish.pufferfish, "GN_Pufferfish_01"),
    "puffed": (sea_round_fish.puffed, "GN_Pufferfish_Puffed_01"),
    "flounder": (sea_odd_fish.flounder, "GN_Flounder_01"),
    "moray": (sea_odd_fish.moray, "GN_MorayEel_01"),
    "seahorse": (sea_seahorse.seahorse, "GN_Seahorse_01"),
    "sea_lion": (sea_pinnipeds.sea_lion, "GN_SeaLion_01"),
    "walrus": (sea_walrus.walrus, "GN_Walrus_01"),
    "manatee": (sea_manatee.manatee, "GN_Manatee_01"),
    "blue_whale": (sea_whales.bluewhale, "GN_BlueWhale_01"),
}


def build(key):
    """Build sea thing `key` in a collection of its own. Returns (mesh, rig, coll, clips); rig is None and clips empty for the shells and corals."""
    builder, ident = CREATURES[key]
    sea = builder(ident)
    if not sea.clips:
        mesh, coll = sea_rig.static(sea)
        return mesh, None, coll, []
    mesh, rig, coll = sea_rig.finish(sea)
    return mesh, rig, coll, sea.clips


def run(names=None):
    x = 0.0
    for key in [k for k in CREATURES if not names or k in names]:
        mesh, rig, _, clips = build(key)
        if clips:
            key_clips(rig, clips)
        (rig or mesh).location.x = x
        x += 6.0
        print(key, [c[0] for c in clips])


if __name__ == "__main__":
    run(globals().get("SEA_LIST"))
