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
import sea_claws
import sea_lobster
import sea_crab2
import sea_squid
import sea_jellies
import sea_stars
import sea_forms
import sea_urchins
import sea_anemone
import sea_corals
import sea_bivalves
import sea_whorl
import sea_snails
import sea_gear
import sea_shore
import sea_net

for _m in (common, sea_shapes, sea_tidy, sea_rig, sea_fish, sea_sharks, sea_mammals, sea_rays, sea_whales,
           sea_seal, sea_turtle, sea_soft, sea_crab, sea_star, sea_shells, sea_fish2, sea_round_fish,
           sea_odd_fish, sea_seahorse, sea_curve, sea_pinnipeds, sea_manatee,
           sea_walrus, sea_claws, sea_lobster, sea_crab2, sea_squid, sea_jellies, sea_stars,
           sea_forms, sea_urchins, sea_anemone, sea_corals, sea_bivalves, sea_whorl, sea_snails, sea_gear, sea_shore, sea_net):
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
    "squid": (sea_squid.squid, "GN_Squid_01"),
    "lobster": (sea_lobster.lobster, "GN_Lobster_01"),
    "prawn": (sea_lobster.prawn, "GN_Prawn_01"),
    "edible_crab": (sea_crab2.edible_crab, "GN_EdibleCrab_01"),
    "fiddler_crab": (sea_crab2.fiddler_crab, "GN_FiddlerCrab_01"),
    "compass_jellyfish": (sea_jellies.compass, "GN_CompassJellyfish_01"),
    "barrel_jellyfish": (sea_jellies.barrel, "GN_BarrelJellyfish_01"),
    "cushion_star": (sea_stars.cushion_star, "GN_CushionStar_01"),
    "brittle_star": (sea_stars.brittle_star, "GN_BrittleStar_01"),
    "sun_star": (sea_stars.sun_star, "GN_SunStar_01"),
    "urchin": (sea_urchins.urchin, "GN_SeaUrchin_01"),
    "pencil_urchin": (sea_urchins.pencil_urchin, "GN_SeaUrchin_Pencil_01"),
    "urchin_test": (sea_urchins.bare_test, "GN_SeaUrchin_Test_01"),
    "anemone": (sea_anemone.anemone, "GN_Anemone_01"),
    "closed_anemone": (sea_anemone.closed_anemone, "GN_Anemone_Closed_01"),
    "table_coral": (sea_corals.table_coral, "GN_Coral_Table_01"),
    "tube_coral": (sea_corals.tube_coral, "GN_Coral_Tube_01"),
    "mushroom_coral": (sea_corals.mushroom_coral, "GN_Coral_Mushroom_01"),
    "cabbage_coral": (sea_corals.cabbage_coral, "GN_Coral_Cabbage_01"),
    "elkhorn_coral": (sea_corals.elkhorn_coral, "GN_Coral_Elkhorn_01"),
    "antler_coral": (sea_corals.antler_coral, "GN_Coral_Branch_02"),
    "feather_fan": (sea_corals.feather_fan, "GN_Coral_Fan_02"),
    "razor_clam": (sea_bivalves.razor_clam, "GN_Shell_Razor_01"),
    "mussel": (sea_bivalves.mussel, "GN_Shell_Mussel_01"),
    "oyster": (sea_bivalves.oyster, "GN_Shell_Oyster_01"),
    "giant_clam": (sea_bivalves.giant_clam, "GN_Shell_GiantClam_01"),
    "scallop_pair": (sea_bivalves.scallop_pair, "GN_Shell_ScallopPair_01"),
    "moon_snail": (sea_snails.moon_snail, "GN_Shell_Moon_01"),
    "top_shell": (sea_snails.top_shell, "GN_Shell_Top_01"),
    "auger": (sea_snails.auger, "GN_Shell_Auger_01"),
    "nautilus": (sea_snails.nautilus, "GN_Shell_Nautilus_01"),
    "cowrie": (sea_snails.cowrie, "GN_Shell_Cowrie_01"),
    "cowrie_back": (sea_snails.cowrie_back, "GN_Shell_Cowrie_02"),
    "limpet": (sea_snails.limpet, "GN_Shell_Limpet_01"),
    "sand_dollar": (sea_snails.sand_dollar, "GN_Shell_SandDollar_01"),
    "pearl": (sea_shore.pearl, "GN_Pearl_01"),
    "glass_float": (sea_gear.glass_float, "GN_Float_Glass_01"),
    "cork_float": (sea_gear.cork_float, "GN_Float_Cork_01"),
    "plastic_float": (sea_gear.plastic_float, "GN_Float_Plastic_01"),
    "net_heap": (sea_net.net_heap, "GN_NetHeap_01"),
    "lobster_pot": (sea_gear.lobster_pot, "GN_LobsterPot_01"),
    "crab_trap": (sea_gear.crab_trap, "GN_CrabTrap_01"),
    "message_bottle": (sea_shore.message_bottle, "GN_MessageBottle_01"),
    "egg_case": (sea_shore.egg_case, "GN_EggCase_01"),
    "dried_seaweed": (sea_shore.dried_seaweed, "GN_Seaweed_Dried_01"),
    "kelp": (sea_shore.kelp, "GN_Kelp_01"),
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
