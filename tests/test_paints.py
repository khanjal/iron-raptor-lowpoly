"""Colour variants as a palette swap: the declared paints resolve, a different shape is refused, and the manifest and checker accept the result."""
import contextlib
import io
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import catalog  # noqa: E402
import check_site  # noqa: E402
import make_manifest as mm  # noqa: E402
import paints  # noqa: E402
from tests import test_nature  # noqa: E402

MODELS = ROOT / "site" / "models"
ENTRIES = paints.palette_entries()


class Paints(unittest.TestCase):
    def test_every_declared_paint_resolves(self):
        for base, spec in catalog.PAINTS.items():
            self.assertIn(base, catalog.ASSETS)
            _, ps = paints.resolve(spec, ENTRIES)
            self.assertGreaterEqual(len(ps), 2, base)
            self.assertEqual(ps[0]["swap"], {})
            self.assertEqual(len({p["name"] for p in ps}), len(ps), base)

    def test_folded_models_are_not_models_any_more(self):
        for base, spec in catalog.PAINTS.items():
            for name, p in spec["presets"].items():
                if p.get("was"):
                    self.assertNotIn(p["was"], catalog.ASSETS, f"{base} {name}")
                    self.assertFalse((MODELS / f"{p['was']}.glb").exists(), p["was"])

    def test_declared_swaps_equal_what_the_glbs_say_while_they_exist(self):
        self.assertEqual(paints.check(), 0)

    def test_a_model_differs_from_a_wreck_by_shape_not_paint(self):
        sedan, wreck, palette = MODELS / "GV_Sedan_01.glb", MODELS / "GV_Sedan_Damaged_01.glb", paints.palette()
        with self.assertRaises(ValueError):
            paints.derive(sedan, wreck, palette)

    def test_unknown_swatch_part_or_colour_is_an_error(self):
        with self.assertRaises(ValueError):
            paints.resolve({"base": "A", "parts": {"Body": "no_such_swatch"}, "presets": {}}, ENTRIES)
        with self.assertRaises(ValueError):
            paints.resolve({"base": "A", "parts": {"Body": "cloth_red"}, "presets": {"B": {"set": {"Roof": "#000000"}}}}, ENTRIES)
        with self.assertRaises(ValueError):
            paints.resolve({"base": "A", "parts": {"Body": "cloth_red"}, "presets": {"B": {"set": {"Body": "purple-ish"}}}}, ENTRIES)

    def test_a_preset_may_recolour_a_swatch_without_a_box(self):
        spec = {"base": "A", "parts": {"Body": "cloth_red"}, "presets": {"B": {"set": {"Body": "black"}, "also": {"grass": "tan"}}}}
        _, ps = paints.resolve(spec, ENTRIES)
        names = [n for n, _ in ENTRIES]
        self.assertEqual(ps[1]["also"], [names.index("grass")])
        self.assertEqual(ps[1]["swap"][str(names.index("grass"))], dict(ENTRIES)["tan"])
        errs = []
        parts, ps = paints.resolve(spec, ENTRIES)
        check_site.check_paints({"paintable": parts, "paints": ps}, errs.append)
        self.assertEqual(errs, [])

    def test_a_part_of_several_swatches_paints_them_all_unless_also_says_otherwise(self):
        spec = {"base": "A", "parts": {"Coat": ("black", "black_b")}, "presets": {"B": {"set": {"Coat": "tan"}}, "C": {"set": {"Coat": "tan"}, "also": {"black_b": "cream"}}}}
        parts, ps = paints.resolve(spec, ENTRIES)
        names = [n for n, _ in ENTRIES]
        first, other = str(names.index("black")), str(names.index("black_b"))
        self.assertEqual(parts[0]["with"], [names.index("black_b")])
        self.assertEqual(ps[1]["swap"], {first: dict(ENTRIES)["tan"], other: dict(ENTRIES)["tan"]})
        self.assertEqual(ps[2]["swap"][other], dict(ENTRIES)["cream"])
        errs = []
        check_site.check_paints({"paintable": parts, "paints": ps}, errs.append)
        self.assertEqual(errs, [])

    def test_also_refuses_an_unknown_swatch_or_a_part(self):
        for swatch in ("no_such_swatch", "cloth_red"):
            spec = {"base": "A", "parts": {"Body": "cloth_red"}, "presets": {"B": {"set": {}, "also": {swatch: "tan"}}}}
            with self.assertRaises(ValueError, msg=swatch):
                paints.resolve(spec, ENTRIES)

    def test_a_part_swatch_is_not_shared_with_another_part(self):
        for base, spec in catalog.PAINTS.items():
            sw = [s for v in spec["parts"].values() for s in ((v,) if isinstance(v, str) else v)]
            self.assertEqual(len(set(sw)), len(sw), base)

    def test_themes_come_from_home_styles_and_only_name_real_swatches(self):
        th = paints.themes(ENTRIES)
        self.assertEqual(set(th), {"Modern", "Retro", "Damaged"})
        for theme, swap in th.items():
            self.assertTrue(swap, theme)
            for k, v in swap.items():
                self.assertLess(int(k), len(ENTRIES))
                self.assertRegex(v, r"^#[0-9A-F]{6}$")

    def test_a_themed_model_and_its_folded_styles(self):
        for base, styles in catalog.THEMED.items():
            self.assertIn(base, catalog.ASSETS)
            self.assertNotIn("Damaged", styles, "Damaged also drops parts and tilts: it stays a model")
            for theme, was in styles.items():
                self.assertIn(theme, paints.themes(ENTRIES))
                self.assertNotIn(was, catalog.ASSETS)
                self.assertFalse((MODELS / f"{was}.glb").exists(), was)

    def test_apply_themes_lists_the_styles_on_the_model_and_defines_them_once(self):
        from unittest import mock
        assets = [{"id": "A", "variants": ["A_Modern", "B"], "tags": ["x"]}, {"id": "B", "variants": ["A"], "tags": []}]
        doc = {}
        with mock.patch.object(catalog, "THEMED", {"A": {"Modern": "A_Modern"}}):
            mm.apply_themes(doc, assets, ENTRIES)
        self.assertEqual(set(doc["themes"]), {"Modern"})
        self.assertEqual(assets[0]["themes"], [{"name": "Modern", "was": "A_Modern"}])
        self.assertEqual(assets[0]["variants"], ["B"])
        self.assertEqual(assets[0]["tags"], ["modern", "x"])
        self.assertNotIn("themes", assets[1])

    def test_fridges_that_differ_in_design_have_their_own_builders(self):
        """The Modern and Retro fridges are different designs (French doors over a pull-out freezer; one rounded door), so they are @variant builders in
        interactive.py and not themes. The script needs Blender to run, so this reads it."""
        import ast
        tree = ast.parse((ROOT / "art" / "scripts" / "interactive.py").read_text(encoding="utf-8"))
        found = set()
        for fn in ast.walk(tree):
            if isinstance(fn, ast.FunctionDef):
                for dec in fn.decorator_list:
                    if isinstance(dec, ast.Call) and getattr(dec.func, "id", "") == "variant":
                        found.add(tuple(ast.literal_eval(x) for x in dec.args))
        self.assertLessEqual({("Fridge", "Modern"), ("Fridge", "Retro")}, found)
        self.assertNotIn("GI_Fridge_01", catalog.THEMED)

    def test_manifest_lists_the_paints_on_the_base(self):
        doc = json.loads((ROOT / "site" / "manifest.json").read_text())
        apple = next(a for a in doc["assets"] if a["id"] == "FD_Apple_01")
        self.assertEqual([p["name"] for p in apple["paints"]], ["Red", "Green", "Yellow"])
        self.assertEqual([p["part"] for p in apple["paintable"]], ["Skin", "Blush", "Leaf", "Stalk"])
        self.assertIn("rotten", apple["tags"])
        self.assertFalse(any(a["id"] == "FD_Apple_Green_01" for a in doc["assets"]))

    def test_apply_paints_drops_variant_links_to_folded_models_and_adds_tags(self):
        assets = [{"id": "A", "variants": ["B", "GONE"], "tags": ["x"]}, {"id": "B", "variants": ["A"], "tags": []}]
        spec = {"base": "One", "parts": {"Body": "cloth_red"}, "presets": {"Two Tone": {"set": {"Body": "#112233"}}}}
        mm.apply_paints(assets, {"A": spec}, ENTRIES)
        self.assertEqual(assets[0]["variants"], ["B"])
        self.assertEqual([p["name"] for p in assets[0]["paints"]], ["One", "Two Tone"])
        self.assertEqual(assets[0]["tags"], ["one", "two-tone", "x"])
        self.assertNotIn("paints", assets[1])

    def test_checker_rejects_bad_paints(self):
        errs = []
        part = {"part": "Body", "swatch": 3, "hex": "#000000"}
        check_site.check_paints({"paintable": [part], "paints": [{"name": "A", "hex": "#000000", "swap": {}}, {"name": "B", "hex": "#111111", "swap": {"9": "#FFFFFF"}}]}, errs.append)
        self.assertTrue(errs)          # swatch 9 is not a paintable part
        errs.clear()
        check_site.check_paints({"paintable": [part], "paints": [{"name": "A", "hex": "#000000", "swap": {}}, {"name": "B", "hex": "#111111", "swap": {"3": "#FFFFFF"}}]}, errs.append)
        self.assertEqual(errs, [])


class AutoColours(unittest.TestCase):
    """A model with no entry in catalog.PAINTS still has colours to change: its biggest swatches, the main one first."""

    def parts(self, model):
        return paints.auto_parts(MODELS / f"{model}.glb", ENTRIES)

    def test_the_main_colour_is_the_body_not_the_trim(self):
        self.assertEqual(self.parts("GV_Taxi_Yellow_01")[0]["hex"], "#E0B83A")          # yellow, though black covers about as much
        self.assertEqual(self.parts("GN_Cow_faceted_01")[0]["hex"], "#E6E2D6")          # white: nothing coloured covers half as much
        self.assertNotEqual(self.parts("GP_Waitress_01")[0]["hex"], "#C58C65")          # her uniform, not her skin

    def test_no_glowing_or_see_through_swatch_is_offered(self):
        """Only for parts worked out from a GLB: an entry in catalog.PAINTS may offer them on purpose (the aliens' lights and see-through bodies)."""
        names = {i: n for i, (n, _) in enumerate(ENTRIES)}
        for a in json.loads((ROOT / "site" / "manifest.json").read_text())["assets"]:
            for p in a.get("paintable", []):
                if a["id"] not in catalog.PAINTS:
                    self.assertFalse(names[p["swatch"]].startswith(("glow_", "clear_")), a["id"])
                self.assertLessEqual(len(a["paintable"]), paints.max_parts(a["id"], bool(a.get("storeys"))), a["id"])

    def test_a_person_has_six_colours_at_most_and_presets(self):
        for a in json.loads((ROOT / "site" / "manifest.json").read_text())["assets"]:
            if a["id"].startswith("GP_"):
                self.assertLessEqual(len(a["paintable"]), 6, a["id"])
                if any(p["part"] == "Hair" for p in a["paintable"]):
                    names = {p["name"] for p in a.get("paints", [])}
                    for kind in ("skin", "hair", "clothes"):
                        self.assertTrue(any(n.endswith(kind) for n in names), f"{a['id']}: no {kind} preset")

    def test_a_model_without_presets_gets_parts_only(self):
        assets = [{"id": "GV_Taxi_Yellow_01", "variants": [], "tags": []}, {"id": "NO_SUCH_MODEL", "variants": [], "tags": []}]
        mm.apply_paints(assets, {}, ENTRIES, MODELS)
        self.assertEqual(assets[0]["paintable"][0]["part"], "Main")
        self.assertNotIn("paints", assets[0])
        self.assertNotIn("paintable", assets[1])

    def test_the_manifest_has_the_common_colours_and_most_models_are_paintable(self):
        doc = json.loads((ROOT / "site" / "manifest.json").read_text())
        self.assertEqual([c["name"] for c in doc["palette"]["common"]], [n for n, _ in paints.COMMON])
        names = {n for n, _ in paints.COMMON}
        self.assertEqual(doc["palette"]["realistic"], paints.REALISTIC)
        for cat, real in paints.REALISTIC.items():
            self.assertTrue(real and set(real) <= names, cat)
        paintable = [a for a in doc["assets"] if a.get("paintable")]
        self.assertGreaterEqual(len(paintable), len(doc["assets"]) - 3)

    def test_the_checker_accepts_parts_without_presets_and_rejects_presets_without_parts(self):
        errs = []
        check_site.check_paints({"paintable": [{"part": "Main", "swatch": 3, "hex": "#000000"}]}, errs.append)
        self.assertEqual(errs, [])
        check_site.check_paints({"paints": [{"name": "A", "hex": "#000000", "swap": {}}, {"name": "B", "hex": "#111111", "swap": {"3": "#FFFFFF"}}]}, errs.append)
        self.assertTrue(errs)


class PartNames(unittest.TestCase):
    """art/data/part_names.json names the secondary colours of a model after the area they colour (Handle, Tyres) instead of the swatch (Metal dark)."""
    NAMES = paints.part_names()

    def test_every_entry_names_a_real_model_and_real_swatches(self):
        swatches = {n for n, _ in ENTRIES}
        for aid, mapping in self.NAMES.items():
            self.assertIn(aid, catalog.ASSETS, aid)
            if not aid.startswith("GP_"):                               # a person's presets are built from these very parts
                self.assertNotIn(aid, catalog.PAINTS, f"{aid}: its parts are named in catalog.PAINTS")
            names = {sw: name for sw, name in mapping.items() if sw != "$parts"}
            for sw in mapping.get("$parts", []):
                self.assertIn(sw, swatches, f"{aid}: {sw}")
            for sw, name in names.items():
                if sw != "$main":                   # "$main" names the first part, the model's main colour
                    self.assertIn(sw, swatches, f"{aid}: {sw}")
                self.assertTrue(name.strip() and name != "Main", f"{aid}: {sw} -> {name!r}")
            self.assertEqual(len(set(names.values())), len(names), f"{aid}: two swatches with the same part name")

    def test_a_lone_main_part_has_a_name_of_its_own(self):
        """The models with a single colour have no secondary part to tell it apart from, so they are named after what the colour covers (Case, Fur, Skin)."""
        doc = json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))
        for a in doc["assets"]:
            if len(a.get("paintable") or []) == 1:
                self.assertNotEqual(a["paintable"][0]["part"], "Main", f"{a['id']}: add \"$main\": \"<what the colour covers>\" for it to art/data/part_names.json")

    def test_the_manifest_uses_them(self):
        doc = json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))
        parts = {a["id"]: {ENTRIES[p["swatch"]][0]: p["part"] for p in a.get("paintable", [])[1:]} for a in doc["assets"]}
        first = {a["id"]: (a.get("paintable") or [{}])[0].get("part") for a in doc["assets"]}
        counts = {a["id"]: a.get("paintable") or [] for a in doc["assets"]}
        for aid, mapping in self.NAMES.items():
            self.assertIn(aid, parts, f"{aid} is not in the manifest")
            names = {sw: name for sw, name in mapping.items() if sw not in ("$main", "$parts")}
            if "$parts" in mapping:
                listed = [ENTRIES[p["swatch"]][0] for p in counts[aid]]
                self.assertEqual(listed, mapping["$parts"], f"{aid}: parts")
            if "$main" in mapping:
                self.assertEqual(first[aid], mapping["$main"], f"{aid}: first part")
            for sw, name in names.items():
                if sw != mapping.get("$parts", [""])[0]:
                    self.assertIn(sw, parts[aid], f"{aid}: {sw} is not one of the model's secondary parts, so the entry does nothing")
                    self.assertEqual(parts[aid][sw], name, f"{aid}: {sw}")

    def test_part_names_do_not_repeat_within_a_model(self):
        doc = json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))
        for a in doc["assets"]:
            labels = [p["part"] for p in a.get("paintable", [])]
            self.assertEqual(len(labels), len(set(labels)), a["id"])

    def test_main_refuses_ids_that_are_not_plain_names(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(paints.main(["../x", "GV_Sedan_01"]), 2)
            self.assertEqual(paints.main(["check", "/"]), 2)
            self.assertEqual(paints.main(["GV_Sedan_01", "../x"]), 2)




class CheckAgainstTheGlbs(unittest.TestCase):
    """paints.check compares nothing on the committed site (the old preset models are gone), so its messages are pinned here with the GLB reading stubbed."""

    def run_quiet(self, fn, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            result = fn(*args)
        return result, out.getvalue()

    def test_a_matching_swap_prints_nothing(self):
        with mock.patch.object(paints, "derive", return_value={"1": "#000000"}):
            result, text = self.run_quiet(paints.compare_with_glbs, Path("m"), "X Red", "X", "Y", ["pal"], {"1": "#000000"}, "declared {}")
        self.assertEqual((result, text), (0, ""))

    def test_a_preset_that_differs_says_what_was_declared_and_what_the_glbs_say(self):
        with mock.patch.object(paints, "derive", return_value={}):
            result, text = self.run_quiet(paints.compare_with_glbs, Path("m"), "X Red", "X", "Y", ["pal"], {"1": "#000000"}, "declared {'1': '#000000'}")
        self.assertEqual((result, text), (1, "X Red: declared {'1': '#000000'}, GLBs say {}\n"))

    def test_an_unreadable_glb_prints_the_reason(self):
        with mock.patch.object(paints, "derive", side_effect=ValueError("boom")):
            result, text = self.run_quiet(paints.compare_with_glbs, Path("m"), "X Red", "X", "Y", ["pal"], {}, "declared {}")
        self.assertEqual((result, text), (1, "X Red: boom\n"))

    def test_a_themed_model_that_differs_says_what_the_theme_gives(self):
        folder = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: [f.unlink() for f in folder.iterdir()] and folder.rmdir())
        for name in ("X", "Y"):
            (folder / f"{name}.glb").write_bytes(b"")
        catalog_stub = SimpleNamespace(THEMED={"X": {"Autumn": "Y"}})
        with mock.patch.object(paints, "themes", return_value={"Autumn": {"1": "#AA0000", "2": "#00AA00"}}),                 mock.patch.object(paints, "used_swatches", return_value={1}), mock.patch.object(paints, "derive", return_value={"1": "#123456"}):
            result, text = self.run_quiet(paints.check_themed, catalog_stub, folder, [], [])
        self.assertEqual(result, (1, 1))
        self.assertEqual(text, "X Autumn: the theme gives {'1': '#AA0000'}, the GLBs say {'1': '#123456'}\n")

    def test_an_accessor_that_claims_more_than_the_buffer_holds_is_refused(self):
        glb = next(MODELS.glob("*.glb"))
        raw = glb.read_bytes()
        jlen = int.from_bytes(raw[12:16], "little")
        doc = json.loads(raw[20:20 + jlen])
        index = doc["meshes"][0]["primitives"][0]["attributes"]["POSITION"]
        doc["accessors"][index]["count"] = 4_000_000_000
        body = json.dumps(doc).encode()
        body += b" " * (-len(body) % 4)
        rest = raw[20 + jlen:]
        damaged = Path(tempfile.mkdtemp()) / "damaged.glb"
        self.addCleanup(lambda: (damaged.unlink(), damaged.parent.rmdir()))
        damaged.write_bytes(b"glTF" + (2).to_bytes(4, "little") + (12 + 8 + len(body) + len(rest)).to_bytes(4, "little") + len(body).to_bytes(4, "little") + b"JSON" + body + rest)
        with self.assertRaises(ValueError) as caught:
            paints.surface_by_swatch(damaged)
        self.assertIn("do not fit the binary chunk", str(caught.exception))


SEASONS = ("Spring", "Autumn", "Dry", "Frost")
# nature models with a colour that has no box and that no season turns: fungi and rock colours and clear ice, which have no seasons
UNPAINTED = {"NT_Stalactite_02", "NT_BracketFungus_01", "NT_BracketFungus_02", "NT_MushroomCluster_01", "NT_IceBlock_01",
             "NT_IceBlock_02", "NT_Icicles_01", "NT_Icicles_02"}


def green(hex_):
    r, g, b = (int(hex_[i:i + 2], 16) for i in (1, 3, 5))
    return g > r + 5 and g > b + 5


def water_model_water(asset, swatch):
    """Is this the see-through water of a water model? It is not offered as a colour."""
    return ENTRIES[swatch][0] == "clear_water" and asset.get("type", "").startswith("nature/water/")


def season_faults(asset, shares):
    """What of a model's colours (`shares`: {swatch: share of the surface}) a season leaves green, and what of 3 % or more has neither
    a colour box nor a change in every season."""
    boxed = {p["swatch"] for p in asset.get("paintable", [])}
    seasons = [p for p in asset.get("paints", []) if p["name"] in SEASONS]

    def turned(k):
        return [p["swap"].get(str(k), ENTRIES[k][1]) != ENTRIES[k][1] for p in seasons]
    out = [f"{ENTRIES[k][0]} stays green in a season" for k in shares if green(ENTRIES[k][1]) and not all(turned(k))]
    return out + [f"{ENTRIES[k][0]} cannot be painted" for k, share in shares.items()
                  if share >= paints.MIN_SHARE and k not in boxed and not water_model_water(asset, k)
                  and not (seasons and all(turned(k)))]


ENOUGH = 0.25          # of a model's visible surface: what a preset changes, unless it is named after the part it changes


def seen_areas(asset):
    """{swatch: visible area} of a model: every face but those lying on the floor."""
    tris, cells = test_nature.coloured(ROOT / "site" / asset["glb"])
    out = {}
    for (a, b, c), (column, row) in zip(tris, cells):
        if all(abs(p[1]) < 1e-3 for p in (a, b, c)):
            continue
        n = test_nature.cross(test_nature.sub(b, a), test_nature.sub(c, a))
        out[row * 16 + column] = out.get(row * 16 + column, 0.0) + test_nature.dot(n, n) ** 0.5 / 2
    return out


def preset_faults(asset, areas):
    """The presets that change too little to be told apart and do not say what they change."""
    parts = {p["swatch"]: p["part"].lower() for p in asset.get("paintable", [])}
    out = []
    for preset in asset.get("paints", [])[1:]:
        changed = {int(k) for k in preset["swap"]}
        share = sum(areas.get(k, 0.0) for k in changed) / sum(areas.values())
        if share < ENOUGH and not any(parts[k] in preset["name"].lower() for k in changed if k in parts):
            out.append(f"{preset['name']} changes {share:.0%}")
    return out


class NatureColours(unittest.TestCase):
    def test_every_preset_shows(self):
        for a in json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))["assets"]:
            if a["type"].startswith("nature/") and a.get("paints"):
                with self.subTest(a["id"]):
                    self.assertEqual(preset_faults(a, seen_areas(a)), [])

    def test_the_preset_check_fails(self):
        asset = {"paintable": [{"swatch": 1, "part": "Stone"}, {"swatch": 2, "part": "Moss"}],
                 "paints": [{"name": "Grey", "swap": {}}, {"name": "Green", "swap": {"2": "#00FF00"}}]}
        self.assertEqual(preset_faults(asset, {1: 0.9, 2: 0.1}), ["Green changes 10%"])
        self.assertEqual(preset_faults(asset, {1: 0.6, 2: 0.4}), [])
        asset["paints"][1]["name"] = "Dry moss"
        self.assertEqual(preset_faults(asset, {1: 0.9, 2: 0.1}), [])

    def test_every_colour_of_a_nature_model_can_be_changed(self):
        outside = set()
        for a in json.loads((ROOT / "site" / "manifest.json").read_text(encoding="utf-8"))["assets"]:
            if a["id"].startswith("NT_"):
                area = paints.surface_by_swatch(MODELS / f"{a['id']}.glb")
                found = season_faults(a, {k: v / sum(area.values()) for k, v in area.items()})
                if a["id"] in UNPAINTED:
                    outside.update([a["id"]] if found else [])
                else:
                    self.assertEqual(found, [], a["id"])
        self.assertEqual(outside, UNPAINTED, "take a model that passes now off the list")

    def test_the_colour_check_fails(self):
        names = [n for n, _ in ENTRIES]
        grass, red, black = (names.index(n) for n in ("grass", "cloth_red", "black"))
        asset = {"paintable": [{"swatch": red}], "paints": [{"name": "Dry", "swap": {str(grass): "#000000"}}]}
        self.assertEqual(season_faults(asset, {grass: 0.5, red: 0.49, black: 0.01}), [])
        self.assertEqual(season_faults(asset, {black: 0.5}), ["black cannot be painted"])
        water = names.index("clear_water")
        self.assertEqual(season_faults(asset, {water: 0.5}), ["clear_water cannot be painted"])
        self.assertEqual(season_faults({**asset, "type": "nature/water/shore"}, {water: 0.5}), [])
        asset["paints"][0]["swap"] = {}
        self.assertEqual(season_faults(asset, {grass: 0.02}), ["grass stays green in a season"])


if __name__ == "__main__":
    unittest.main()
