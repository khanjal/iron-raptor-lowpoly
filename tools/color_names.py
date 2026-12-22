"""The rules a color section's name (paintable[].part) follows, as functions (standard library only; tests/test_color_names.py runs them over the manifest).

    python tools/color_names.py            # list every offender in site/manifest.json

A name is a thing you can point at, in sentence case, of at most 4 words; no hue words; American spelling; at most two things joined; unique in the model
(ignoring case and a plural s); and it colors at least one face of the GLB.
"""
import json
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import paints  # noqa: E402

MAX_WORDS = 4
MAX_THINGS = 2

HUES = frozenset("red orange yellow green blue violet purple pink brown tan buff ochre cream black white gray grey".split())

# British word -> the American one
AMERICAN = {"centre": "center", "centres": "centers", "grey": "gray", "colour": "color", "colours": "colors", "tyre": "tire", "tyres": "tires",
            "vice": "vise", "trousers": "pants", "tap": "faucet", "taps": "faucets", "aerial": "antenna", "aerials": "antennas", "castor": "caster",
            "castors": "casters", "worktop": "countertop", "hob": "stove", "cupboard": "cabinet", "cupboards": "cabinets", "flex": "cord",
            "kerb": "curb", "aluminium": "aluminum", "mould": "mold"}

# Materials and leftovers that say nothing about where they are when they are the whole name
MATERIALS = frozenset("main rubber copper glass shadow rust wood woods metal plastic fabric leather iron steel brass gold silver chrome paint "
                      "concrete stone ceramic".split())
# Names that are palette swatch names and also real things on a model
REAL_THINGS = frozenset("skin bark straw grass crust dough screen hay paper water sand snow mud bone brickwork butter bread cheese cork "
                        "label leaf moss wax foam bulb log".split()) | {"lamp shade"}


def words(name):
    """The words of a name, lower case, split at spaces, hyphens and punctuation."""
    return [w for w in re.split(r"[^a-z]+", name.lower()) if w]


def hue_words(name):
    """The words of `name` that name a hue, "reddish" and "greenish" among them."""
    return [w for w in words(name) if w in HUES or (w.endswith("ish") and any(w.startswith(h) for h in HUES))]


def things(name):
    """How many things a name joins: "Rim, hub and spokes" is 3."""
    return len([x for x in re.split(r",|&|\+|/|\band\b", name) if x.strip()])


def sentence_case(name):
    """True when the first word is capitalized and no later one is (an all-caps word, like a set letter, is fine)."""
    first, *rest = name.split() or [""]
    return first[:1].isupper() and all(w == w.lower() or w == w.upper() for w in rest)


def bare_names():
    """The names that are only a material or a swatch of the palette."""
    swatches = {paints.part_label(n).lower() for n, _ in paints.palette_entries()}
    return (swatches | MATERIALS) - REAL_THINGS


def name_faults(name, bare=None):
    """What is wrong with one section name, as a list of short texts (empty when it passes)."""
    faults = []
    if name.lower() in (bare_names() if bare is None else bare):
        faults.append("says no place")
    if not sentence_case(name):
        faults.append("not sentence case")
    if len(name.split()) > MAX_WORDS:
        faults.append(f"more than {MAX_WORDS} words")
    if hue_words(name):
        faults.append("hue word")
    if any(w in AMERICAN for w in words(name)):
        faults.append("British word")
    if things(name) > MAX_THINGS:
        faults.append(f"joins more than {MAX_THINGS} things")
    return faults


def same_name(name):
    """What two names that read as one have in common: case and a plural s do not tell them apart."""
    return tuple(w.rstrip("s") for w in name.lower().split())


def model_faults(asset, uses, bare=None):
    """{section name: [faults]} of one manifest entry; `uses` is the set of swatch indices some face of its GLB has."""
    bare = bare_names() if bare is None else bare
    out, seen = {}, set()
    for row in asset.get("paintable") or []:
        name = row["part"]
        faults = name_faults(name, bare)
        if same_name(name) in seen:
            faults.append("not unique")
        seen.add(same_name(name))
        if not uses & {row["swatch"], *row.get("with", ())}:
            faults.append("colors no face")
        if faults:
            out.setdefault(name, []).extend(faults)
    return out


def used_by_glb(path):
    """The swatch indices with some surface in the GLB at `path`, whichever option shows it."""
    path = Path(path)
    raw = path.read_bytes()
    jlen = struct.unpack_from("<I", raw, 12)[0]
    doc = json.loads(raw[20:20 + jlen])
    blob = raw[20 + jlen + 8:]
    return {sw for node in doc.get("nodes", []) if "mesh" in node for prim in doc["meshes"][node["mesh"]]["primitives"]
            for sw, area in paints.primitive_areas(doc, blob, path, prim) if area > 0}


def manifest_faults(site=ROOT / "site"):
    """{model id: {section name: [faults]}} of every model in the manifest of `site`."""
    doc = json.loads((site / "manifest.json").read_text(encoding="utf-8"))
    bare = bare_names()
    out = {}
    for asset in doc["assets"]:
        if asset.get("paintable"):
            faults = model_faults(asset, used_by_glb(site / asset["glb"]), bare)
            if faults:
                out[asset["id"]] = faults
    return out


def main():
    faults = manifest_faults()
    for aid, rows in faults.items():
        for name, what in rows.items():
            print(f"{aid}\t{name}\t{', '.join(what)}")
    print(f"{sum(len(r) for r in faults.values())} names in {len(faults)} models")
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main())
