"""The wardrobe bodies (art/scripts/kit_closet.py): four people who each carry every garment as a mesh of their own, for a game that lets people dress.

Plain data like catalog.py, which merges BUILD_WARDROBE, ASSETS_WARDROBE and the paints of parts() at its end. What there is to wear is listed in
art/scripts/kit_closet_list.py and, for a game, in site/wardrobe.json. Not people/: they have the clips and the plain clothes of a dressing room, not those of a cast."""

import json
from pathlib import Path

GROUP, TYPE = "wardrobe-body", "clothing/wardrobe/body"
BODIES = {"man": "GP_Wardrobe_Man_01", "woman": "GP_Wardrobe_Woman_01", "man_broad": "GP_Wardrobe_ManBroad_01", "woman_broad": "GP_Wardrobe_WomanBroad_01"}
TAGS = "adult human office clothes outfit dress-up customize wardrobe hair beard shirt jacket pants skirt shoes suit new "
LIST = Path(__file__).resolve().parents[1] / "site" / "wardrobe.json"

BUILD_WARDROBE = {"wardrobe": {"kind": "closet", "clips": ["Idle", "Walk", "Sit"], "closet": BODIES, "ids": list(BODIES.values())}}


def _row(name, tags):
    return {"name": name, "type": TYPE, "tags": TAGS + tags, "group": GROUP}


ASSETS_WARDROBE = {
    BODIES["man"]: _row("Wardrobe, man", "man"),
    BODIES["woman"]: _row("Wardrobe, woman", "woman"),
    BODIES["man_broad"]: _row("Wardrobe, broad man", "man broad plus-size"),
    BODIES["woman_broad"]: _row("Wardrobe, broad woman", "woman broad plus-size"),
}


def parts(swatch_names, body):
    """{part: its swatches} of a body's colour boxes: the main colour of every garment of a slot together, so that a box paints whichever is worn. The
    garment the body starts in comes first: its colour is the one the box shows. The nails and the stubble go with the skin, in that order."""
    listing = json.loads(LIST.read_text(encoding="utf-8"))
    named = {row["part"]: swatch_names[row["swatch"]] for row in listing["body"]["colors"]}

    starts = next(row["starts"] for row in listing["bodies"] if row["id"] == body)
    worn = next(row["wears"] for row in listing["outfits"] if row["label"] == starts).values()

    def mains(slot):
        garments = sorted((g for g in listing["garments"] if g["slot"] == slot), key=lambda g: g["mesh"] not in worn)
        return tuple(dict.fromkeys(swatch_names[g["colors"][0]["swatch"]] for g in garments))

    stubble = next(swatch_names[g["colors"][0]["swatch"]] for g in listing["garments"] if g["label"] == "Stubble")
    return {"Top": mains("Top"), "Jacket": mains("Outer"), "Pants": mains("Bottom"), "Shoes": mains("Shoes"), "Skin": (named["Skin"], named["Nails"], stubble), "Hair": named["Hair"]}
