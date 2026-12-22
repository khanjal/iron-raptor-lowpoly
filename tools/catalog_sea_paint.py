"""The one way a sea catalogue file (catalog_sea*.py) writes a model's paints."""


def paint(base, parts, presets, also=None):
    """A catalog.PAINTS entry: `presets` {name: {part: colour}}. A part may be a tuple of swatches, which its box paints alike; `also` {name: {swatch:
    colour}} gives one of the extra swatches a tone of its own in a preset."""
    out = {"base": base, "parts": parts, "presets": {name: {"set": colours} for name, colours in presets.items()}}
    for name, tones in (also or {}).items():
        out["presets"][name]["also"] = tones
    return out
