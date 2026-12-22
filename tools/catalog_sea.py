"""Sea life (art/scripts/sea_*.py): how the models are built, how the browser describes them and their paints.

Plain data like catalog.py, which merges BUILD_SEA, ASSETS_SEA and PAINTS_SEA at its end. The group "sea" builds one model at a time with its clips
(Swim and Idle), so tools/build_site_assets.py takes ONLY=["perch"] as for the animals.
"""

SEA = {"perch": "GN_Perch_01", "trout": "GN_Trout_01", "clownfish": "GN_Clownfish_01", "blue_tang": "GN_BlueTang_01",
       "great_white": "GN_GreatWhiteShark_01", "hammerhead": "GN_Hammerhead_01", "manta": "GN_MantaRay_01", "dolphin": "GN_Dolphin_01",
       "orca": "GN_Orca_01", "humpback": "GN_HumpbackWhale_01", "seal": "GN_Seal_01", "turtle": "GN_SeaTurtle_01"}

BUILD_SEA = {"sea": {"kind": "sea", "sea": SEA, "ids": list(SEA.values())}}

ASSETS_SEA = {
    "GN_Perch_01": {"name": "Yellow perch", "type": "animals/fish/perch", "tags": "animal fish sea water freshwater lake river wild yellow", "group": None},
    "GN_Trout_01": {"name": "Brown trout", "type": "animals/fish/trout", "tags": "animal fish water freshwater river lake stream wild brown spotted", "group": None},
    "GN_Clownfish_01": {"name": "Clownfish", "type": "animals/fish/clownfish", "tags": "animal fish sea ocean water reef tropical wild orange striped", "group": None},
    "GN_BlueTang_01": {"name": "Blue tang", "type": "animals/fish/blue-tang", "tags": "animal fish sea ocean water reef tropical wild blue surgeonfish", "group": None},
    "GN_GreatWhiteShark_01": {"name": "Great white shark", "type": "animals/fish/great-white", "tags": "animal fish shark sea ocean water wild grey big", "group": None},
    "GN_Hammerhead_01": {"name": "Hammerhead shark", "type": "animals/fish/hammerhead", "tags": "animal fish shark sea ocean water wild grey big", "group": None},
    "GN_MantaRay_01": {"name": "Manta ray", "type": "animals/fish/manta", "tags": "animal fish ray sea ocean water reef wild big", "group": None},
    "GN_Dolphin_01": {"name": "Bottlenose dolphin", "type": "animals/sea/dolphin", "tags": "animal dolphin mammal sea ocean water wild grey", "group": None},
    "GN_Orca_01": {"name": "Orca", "type": "animals/sea/orca", "tags": "animal whale killer mammal sea ocean water wild black white big", "group": None},
    "GN_HumpbackWhale_01": {"name": "Humpback whale", "type": "animals/sea/whale", "tags": "animal whale mammal sea ocean water wild big", "group": None},
    "GN_Seal_01": {"name": "Harbour seal", "type": "animals/sea/seal", "tags": "animal seal mammal sea ocean water coast shore wild grey spotted", "group": None},
    "GN_SeaTurtle_01": {"name": "Green sea turtle", "type": "animals/sea/turtle", "tags": "animal turtle reptile sea ocean water wild green", "group": None},
}

# At most five parts each (paints.MAX_PARTS): the areas a person would colour apart.
PAINTS_SEA = {
    "GN_Perch_01": {"base": "Yellow", "parts": {"Sides": "paint_yellow", "Back": "mould", "Belly": "cream", "Bars": "dark_brown", "Lower fins": "food_orange"},
                    "presets": {"River green": {"set": {"Sides": "#8FA04A", "Back": "#4F6A32", "Lower fins": "#C8762A"}}}},
    "GN_GreatWhiteShark_01": {"base": "Grey",
                              "parts": {"Back": "grey_cat", "Belly": "porcelain", "Gills and fin tips": "metal_dark", "Mouth": "meat_red", "Teeth": "label_white"},
                              "presets": {"Blue-grey": {"set": {"Back": "#5E7388", "Gills and fin tips": "#35475A"}}}},
    "GN_Dolphin_01": {"base": "Grey",
                      "parts": {"Sides": "fabric_grey", "Back and fins": "office_dark", "Belly": "label_white", "Mouth line and blowhole": "metal_dark",
                                "Eye patches": "concrete"},
                      "presets": {"River pink": {"set": {"Sides": "#E0A9A6", "Back and fins": "#C98C8E", "Belly": "#F2D4CE",
                                                         "Mouth line and blowhole": "#8A5A60", "Eye patches": "#EBC2BC"}},
                                  "Dark": {"set": {"Sides": "#565B62", "Back and fins": "#34383E", "Eye patches": "#6E7276"}}}},
    "GN_SeaTurtle_01": {"base": "Green",
                        "parts": {"Shell plates": "mould", "Alternate plates": "leaf_dark", "Shell rim": "wood_dark", "Skin": "fabric_brown",
                                  "Underside": "cream"},
                        "presets": {"Loggerhead": {"set": {"Shell plates": "#9A5A30", "Alternate plates": "#B0703C", "Shell rim": "#7A4422", "Skin": "#C08A58",
                                                           "Underside": "#E8CF8A"}},
                                    "Leatherback-dark": {"set": {"Shell plates": "#2C2F36", "Alternate plates": "#353941", "Shell rim": "#22252B",
                                                                 "Skin": "#30343C", "Underside": "#C9C6BE"}}}},
    "GN_Trout_01": {"base": "Brown",
                    "parts": {"Sides": "golden", "Back": "fabric_brown", "Lower flanks and fins": "tan", "Belly": "cream", "Red spots": "cloth_red"},
                    "presets": {"Rainbow": {"set": {"Sides": "#B9C2C4", "Back": "#3F6B5A", "Lower flanks and fins": "#D9909A", "Belly": "#E6E4DA",
                                                    "Red spots": "#33383C"}}}},
    "GN_Clownfish_01": {"base": "Orange",
                        "parts": {"Body and fins": "food_orange", "White bands": "label_white", "Edging": "black", "Eye rings": "orange_cat"},
                        "presets": {"Black": {"set": {"Body and fins": "#2B2626", "Eye rings": "#4A3A30"}},
                                    "Maroon": {"set": {"Body and fins": "#7A2838", "Eye rings": "#A05040"}}}},
    "GN_BlueTang_01": {"base": "Blue",
                       "parts": {"Body": "wing_blue", "Dark mark and fin edges": "black", "Tail and fin ends": "banana_yellow", "Eyes": "golden"},
                       "presets": {"Yellow": {"set": {"Body": "#F2D028", "Dark mark and fin edges": "#D9AE14", "Tail and fin ends": "#F7E070",
                                                      "Eyes": "#8A6A20"}}}},
    "GN_MantaRay_01": {"base": "Reef",
                       "parts": {"Back": "alien_dark", "Belly": "porcelain", "Shoulder patches": "label_white", "Gills and belly spots": "metal_dark",
                                 "Mouth and eyes": "black"},
                       "presets": {"Black": {"set": {"Back": "#1E1F23", "Belly": "#3B3D44", "Shoulder patches": "#63666D",
                                                     "Gills and belly spots": "#15171A"}}}},
    "GN_Seal_01": {"base": "Grey",
                   "parts": {"Coat": "fabric_grey", "Belly and muzzle": "hair_grey", "Spots": "metal_dark", "Nose and claws": "rubber",
                             "Eyes": "black"},
                   "presets": {"Silver": {"set": {"Coat": "#B4B9BE", "Belly and muzzle": "#DCDDDC", "Spots": "#6A7077"}},
                               "Dark": {"set": {"Coat": "#4A4E55", "Belly and muzzle": "#73767B", "Spots": "#262A30"}},
                               "White pup": {"set": {"Coat": "#EEEBE0", "Belly and muzzle": "#F7F5EC", "Spots": "#EEEBE0"}}}},
}
