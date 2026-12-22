"""Every piece of the wardrobe as a rigged GLB of its own on the shared skeleton, without any body, so that a game can mix them:

    python art/scripts/kit_export.py [piece,...]

writes out/wardrobe/<base>/GW_<piece>_<base>.glb. A piece is cut for its base body; load it beside a person of the same base and drive both with one skeleton."""

import sys

import kit_people

HEIGHTS = {"man": 1.80, "woman": 1.70, "elder": 1.75, "kid": 1.38}
GROWN_ONLY = {"full_beard", "moustache", "tie", "badge", "police_hat", "campaign_hat"}


def recipe(piece, base):
    """A figure to cut the piece on; only the piece is exported."""
    return {"height": HEIGHTS[base], "role": "Kid" if base == "kid" else "Farmer", "base": base, "pieces": [kit_people.WEAR[piece]()],
            "look": {"skin": "skin", "brow": "dark_brown", "mouth": "meat_red"}}


def export_piece(piece):
    for base in HEIGHTS:
        if base != "kid" or piece not in GROWN_ONLY:
            kit_people.export(recipe(piece, base), kit_people.ROOT / "out" / "wardrobe" / base, f"GW_{piece}_{base}", clips=(), body=False)


if __name__ == "__main__":
    for wanted in (sys.argv[1].split(",") if len(sys.argv) > 1 else kit_people.WEAR):
        export_piece(wanted)
