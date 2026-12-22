"""The alien races of the browser (art/scripts/aliens.py): how they are built, what they are called and which parts can be repainted.
tools/catalog.py takes these in; plain data, no Blender."""

BASE = "As built"
CLAWS, SHELL_PARTS = "horn_cream", ("Shell", "Underside", "Joints", "Claws", "Eyes")
CRAWLER_PARTS = ("Hide", "Joints", "Ridge", "Belly", "Eyes")
WATCHER_PARTS = ("Robe", "Trim", "Under-robe", "Skin", "Eyes")


def _parts(names, *swatches):
    return dict(zip(names, swatches))


def _spec(parts, presets):
    """One PAINTS entry; `presets` is {name: swatches in the order of `parts` (None keeps the part as built)}."""
    return {"base": BASE, "parts": parts, "presets": {name: {"set": {part: sw for part, sw in zip(parts, swatches) if sw}} for name, swatches in presets.items()}}


def _energy():
    parts = _parts(("Body", "Light", "Core", "Wisps", "Eyes"), "clear_cyan", "glow_cyan", "glow_white", "clear_white", "black")
    return _spec(parts, {"Violet": ("clear_violet", "glow_violet"), "Green": ("clear_green", "glow_green"), "Amber": ("clear_brown", "glow_amber")})


def _insectoid(shell, under, joint, presets):
    return _spec(_parts(SHELL_PARTS, shell, under, joint, CLAWS, "paint_yellow"), presets)


def _crawler(hide, joint, ridge, belly):
    parts = _parts(CRAWLER_PARTS, hide, joint, ridge, belly, "glow_red")
    return _spec(parts, {"Bone": ("linen", "dead_wood", "wood_grey", "stucco", "glow_amber"), "Pitch": ("black", "rubber", "shadow", "metal_dark", "glow_green")})


def _synth():
    parts = _parts(("Muscle", "Deep muscle", "Skin", "Bone", "Glow"), "meat_red", "fabric_red", "pink", "horn_cream", "glow_green")
    return _spec(parts, {"Grey flesh": ("fur_grey", "grey_suit", "office_grey", None, "glow_amber"), "Blue flesh": ("truck_blue", "navy", "fabric_blue", None, "glow_cyan")})


def _signal():
    parts = _parts(("Plates", "Struts", "Eye", "Pupil"), "metal_galv", "metal_dark", "glow_amber", "black")
    return _spec(parts, {"Brass": ("alien_gold", "rust_dark", "glow_cyan"), "White": ("enamel_white", "office_grey", "glow_red"), "Black": ("metal_dark", "black", "glow_violet")})


def _watcher(robe, trim, under, presets):
    return _spec(_parts(WATCHER_PARTS, robe, trim, under, "linen", "glow_amber"), presets)


def _phase():
    parts = _parts(("Solid side", "Middle", "Faded side", "Edge light", "Eyes"), "alien_violet", "clear_violet", "clear_white", "glow_violet", "glow_white")
    return _spec(parts, {"Teal": ("trailer_teal", "clear_cyan", None, "glow_cyan"), "Ember": ("rust_dark", "clear_brown", None, "glow_amber")})


INSECT_GREEN = {"Rust": ("rust_dark", "rust", "black"), "Sand": ("crust", "teddy", "dark_brown"), "Black": ("black", "rubber", "metal_dark")}
INSECT_RUST = {"Green": ("tractor_green", "corn_leaf", "leaf_dark"), "Blue": ("truck_blue", "wing_blue", "navy")}
INSECT_SAND = {"Green": ("tractor_green", "corn_leaf", "leaf_dark"), "White": ("enamel_white", "linen", "fabric_grey")}

# race slug -> [(art key, id, name, tags, paints)]; the three of a race are variants of each other
RACES = {
    "energy-being": [("energy_1", "GA_EnergyBeing_01", "Energy being, flame", "light glow see-through floating cyan", _energy()),
                     ("energy_2", "GA_EnergyBeing_02", "Energy being, horned", "light glow see-through floating cyan", _energy()),
                     ("energy_3", "GA_EnergyBeing_03", "Energy being, trailing", "light glow see-through floating cyan", _energy())],
    "insectoid": [("insectoid_1", "GA_Insectoid_01", "Insectoid, mantis", "bug green mandibles claws", _insectoid("tractor_green", "corn_leaf", "leaf_dark", INSECT_GREEN)),
                  ("insectoid_2", "GA_Insectoid_02", "Insectoid, horned", "bug brown mandibles claws", _insectoid("rust_dark", "rust", "black", INSECT_RUST)),
                  ("insectoid_3", "GA_Insectoid_03", "Insectoid, slender", "bug tan mandibles claws", _insectoid("crust", "teddy", "dark_brown", INSECT_SAND))],
    "crawler": [("crawler_1", "GA_Crawler_01", "Crawler, hammer head", "low four-legged grey horror", _crawler("grey_suit", "rubber", "shadow", "fur_grey")),
                ("crawler_2", "GA_Crawler_02", "Crawler, shield head", "low many-legged brown horror", _crawler("dead_wood", "dark_brown", "fabric_brown", "wood_grey")),
                ("crawler_3", "GA_Crawler_03", "Crawler, dragger", "low long-armed grey horror", _crawler("fur_grey", "grey_suit", "metal_dark", "office_grey"))],
    "synthetic-biologic": [("synth_1", "GA_SyntheticBiologic_01", "Synthetic biologic, brute", "grown muscle bone red", _synth()),
                           ("synth_2", "GA_SyntheticBiologic_02", "Synthetic biologic, lancer", "grown muscle bone lance red", _synth()),
                           ("synth_3", "GA_SyntheticBiologic_03", "Synthetic biologic, bulwark", "grown muscle bone shield red", _synth())],
    "signal-intelligence": [("signal_1", "GA_SignalIntelligence_01", "Signal intelligence, array", "machine rings antenna eye floating glow", _signal()),
                            ("signal_2", "GA_SignalIntelligence_02", "Signal intelligence, fan", "machine blades antenna eye floating glow", _signal()),
                            ("signal_3", "GA_SignalIntelligence_03", "Signal intelligence, stack", "machine rings antenna eye floating glow", _signal())],
    "watcher": [("watcher_1", "GA_Watcher_01", "Watcher, one eye", "tall robe eye blue gold", _watcher("navy", "alien_gold", "fabric_blue", {
                    "Crimson": ("fabric_red", None, "black"), "Moss": ("fabric_green", "copper", "leaf_dark")})),
                ("watcher_2", "GA_Watcher_02", "Watcher, many eyes", "tall robe eyes violet", _watcher("alien_violet", "tile_green", "fabric_grey", {
                    "Sea": ("trailer_teal", "alien_gold", "navy"), "Mustard": ("fabric_mustard", "fabric_brown", "dark_brown")})),
                ("watcher_3", "GA_Watcher_03", "Watcher, ancient", "tall robe eye brown bent crest", _watcher("fabric_brown", "copper", "dark_brown", {
                    "Slate": ("fabric_grey", "metal_galv", "shadow"), "Plum": ("alien_violet", "alien_gold", "black")}))],
    "phase-entity": [("phase_1", "GA_PhaseEntity_01", "Phase entity, upright", "slices see-through floating violet glow", _phase()),
                     ("phase_2", "GA_PhaseEntity_02", "Phase entity, ray", "slices see-through floating violet glow eye", _phase()),
                     ("phase_3", "GA_PhaseEntity_03", "Phase entity, hook", "slices see-through floating violet glow", _phase())],
}
ROWS = [(race, row) for race, rows in RACES.items() for row in rows]

BUILD_ALIENS = {"aliens": {"kind": "aliens", "aliens": {row[0]: row[1] for _, row in ROWS}, "ids": [row[1] for _, row in ROWS]}}
ASSETS_ALIENS = {aid: {"name": name, "type": f"people/alien/{race}", "tags": f"sci-fi alien {tags} rigged", "group": f"alien-{race}"}
                 for race, (_, aid, name, tags, _paints) in ROWS}
PAINTS_ALIENS = {row[1]: row[4] for _, row in ROWS}
