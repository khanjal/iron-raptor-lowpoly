"""The forest animals of the campground map (docs/assets/briefs/forest-animals.md): the coyote, drawn as the dogs and the fox are.

    FOREST  ->  {species key: species dict} (see species.py for the format)

Each zone of the coyote's coat has a swatch of its own, so a preset recolours a whole zone.
"""

import species_farm_dog

# the tail hangs low and nearly straight down, a little back (species_farm_dog.TAILS' format)
species_farm_dog.TAILS["low"] = ((-2.0, 0, 3.0), (2.5, -4.0, 3.8), (5.5, -11.5, 4.8), (7.5, -20.0, 5.0), (9.0, -28.0, 3.8), (10.5, -35.0, 1.0))

# A saddle  D grizzle  S tan sides  L legs  C cream belly, chest and throat  M muzzle and brow  R ears' backs  F ears' fronts  T tail  U its underside  I its tip
# (E, K, H and Q are the eyes', the nose's and the mouth line's)
_COLOURS = {"A": "fur_grey", "D": "hair_grey", "S": "tan", "L": "tan_b", "C": "cream", "M": "tan_c", "R": "tan_d", "F": "cream", "T": "wood_grey", "U": "tan_d", "I": "black",
            "E": "paint_yellow"}
_TABLE = species_farm_dog._coat(
    _COLOURS,
    ["DDSCC", "ADSCC", "AASCC", "AASCC", "AASCC", "AASCC", "AASCC"], ["ADSCC", "ADSCC"], ["D", "DDSSC", "MMSSC", "MMCCC"],
    ["S", "S", "L", "L", "L", "L"], ["S", "S", "L", "L", "L", "L", "L"],
    ["TTTTTT", "TTTUUT", "TTTUUT", "TTTUUT", "I"], ["RRRR", "RRRR", "RRRR"], body_caps="CS", head_caps="DC")

COYOTE = species_farm_dog._dog("Coyote", species_farm_dog._dog_drawing(
    leg=28.0, length=1.15, width=0.86, neck=(11.0, 14.0), neck_w=0.95, ruff=1.06, skull=(8.0, 13.0), muzzle=(10.4, 3.6, 6.4), stop=2.6, depth=(0.60, 0.32), cheek=1.04,
    ears="up", ear_k=1.10, ear_inner=("F", 0.60), tail="low", tail_k=0.95, thick=0.86, eye=0.92, nose=0.78, iris=True, mane=(1.04, 5.0)), 1.02, _TABLE["colours"], _TABLE["table"])

FOREST = {"coyote": COYOTE}
