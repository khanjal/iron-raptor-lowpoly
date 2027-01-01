"""Check that site/ is consistent: the manifest, the models, the thumbnails and the page itself. Plain Python (standard library only), no Blender, no browser.

    python tools/check_site.py            # prints every problem, exits 1 if there is one

What it checks:
  manifest   parses; ids are unique; every field is there with the right type; type is a lowercase category path; tags are lowercase words; size is positive
  files      every entry's glb exists and is a valid GLB (header, JSON chunk), its thumbnail is a 256 x 256 PNG
  against the GLB   the credit line is in asset.copyright (tools/stamp_glb.py); the triangle count equals the manifest's; `rigged` matches the GLB having a skin; the clip names equal the GLB's animation names;
             every `parts` entry names a node that exists in the GLB, and the node sits at the part's pivot (the axis conversion
             Blender -> glTF, counting the translations of the nodes above it) plus `rest` along the axis for a slide
  storeys    a building's storey nodes have their own names and are in the GLB
  interactions  an entry's `interactions` file exists, is the model's own and agrees with `parts` and `lights`
  materials  only GlobalPaletteGlass and GlobalPaletteSmoke are blended (see-through), and anything blended is called one of them
  variants   name existing ids, and are symmetric
  pages      index.html, stress.html and watch.html: every script, stylesheet and import-map target exists; every id the page's own script (app.js, stress.js, watch.js) looks up
             exists in the page; the scripts import files that exist
"""

import json
import re
import struct
import sys
from pathlib import Path

HEX_COLOUR_RE = r"^#[0-9A-F]{6}$"
HEX_RE = re.compile(HEX_COLOUR_RE)


sys.path.insert(0, str(Path(__file__).resolve().parent))
import paints  # noqa: E402
import stamp_glb  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
TYPE_RE = re.compile(r"^[a-z0-9-]+(/[a-z0-9-]+)+$")
TAG_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
FIELDS = {"id": str, "name": str, "type": str, "tags": list, "rigged": bool, "interactive": bool, "triangles": int, "size": list, "glb": str, "thumb": str, "parts": dict, "clips": list, "variants": list}
GLASS_MATERIAL = "GlobalPaletteGlass"   # art/scripts/common.py GLASS_MATERIAL_NAME
SMOKE_MATERIAL = "GlobalPaletteSmoke"   # art/scripts/common.py SMOKE_MATERIAL_NAME
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def read_glb(path):
    """(json document, error) of a binary glTF."""
    raw = Path(path).read_bytes()
    if len(raw) < 20 or raw[:4] != b"glTF":
        return None, "not a GLB (bad magic)"
    version, length = struct.unpack_from("<II", raw, 4)
    if version != 2 or length != len(raw):
        return None, f"bad GLB header (version {version}, length {length} vs {len(raw)} bytes)"
    jlen, jtype = struct.unpack_from("<II", raw, 12)
    if jtype != 0x4E4F534A:
        return None, "first chunk is not JSON"
    try:
        return json.loads(raw[20:20 + jlen].decode("utf-8")), None
    except ValueError as e:
        return None, f"bad JSON chunk: {e}"


def mesh_triangles(doc, mesh):
    acc = doc.get("accessors", [])
    n = 0
    for prim in mesh["primitives"]:
        if prim.get("mode", 4) != 4:
            continue
        idx = prim.get("indices")
        n += (acc[idx]["count"] if idx is not None else acc[prim["attributes"]["POSITION"]]["count"]) // 3
    return n


def triangles(doc):
    """The triangles drawn: a mesh counts once for every node that shows it (a building's alike storeys and doors share theirs)."""
    per = [mesh_triangles(doc, m) for m in doc.get("meshes", [])]
    used = [n["mesh"] for n in doc.get("nodes", []) if "mesh" in n]
    return sum(per[i] for i in used) if used else sum(per)


def option_choices(a):
    """(group, choice) for every well-formed choice of a's options; a damaged entry gives fewer (check_options reports it) instead of an exception."""
    groups = a.get("options")
    for g in groups if isinstance(groups, list) else []:
        choices = g.get("choices") if isinstance(g, dict) else None
        for c in choices if isinstance(choices, list) else []:
            if isinstance(c, dict) and isinstance(c.get("node"), str):
                yield g, c


def choice_nodes(c):
    """The nodes of one choice: its own and those shown with it."""
    more = c.get("with")
    return [c["node"], *(n for n in (more if isinstance(more, list) else []) if isinstance(n, str))]


def hidden_choice_triangles(a, doc):
    """The triangles of the option choices not shown first (every choice of a group but its default): the manifest counts the model as it is shown."""
    first = [c for g, c in option_choices(a) if c.get("name") == g.get("default")]
    hidden = {n for g, c in option_choices(a) if c not in first for n in (*choice_nodes(c), c.get("tucked"))}
    unseen = "node" if any(c.get("covers") for c in first) else "tucked"          # under a jacket a shirt is shown by what is tucked
    hidden |= {c[unseen] for c in first if "tucked" in c}
    return sum(mesh_triangles(doc, doc["meshes"][n["mesh"]]) for n in doc.get("nodes", []) if n.get("name") in hidden and "mesh" in n)


def png_size(path):
    raw = Path(path).read_bytes()[:24]
    if raw[:8] != PNG_MAGIC:
        return None
    return struct.unpack(">II", raw[16:24])


def paintable_entries_ok(parts, err):
    """Every paintable entry is {part, swatch, hex}; reports the first bad one and says False."""
    for i, p in enumerate(parts):
        if not (isinstance(p, dict) and isinstance(p.get("part"), str) and p["part"].strip() and isinstance(p.get("swatch"), int) and 0 <= p["swatch"] < 256 and HEX_RE.match(str(p.get("hex")))):
            err(f"paintable[{i}] should be {{part, swatch, hex '#RRGGBB'}}")
            return False
    return True


def paint_entries_ok(ps, swatches, err):
    """Every paint is {name, hex, swap} and only the first has an empty swap; reports the first malformed one and says False."""
    for i, p in enumerate(ps):
        if not (isinstance(p, dict) and isinstance(p.get("name"), str) and p["name"].strip() and HEX_RE.match(str(p.get("hex"))) and isinstance(p.get("swap"), dict)):
            err(f"paints[{i}] should be {{name, hex '#RRGGBB', swap}}")
            return False
        if bool(p["swap"]) == (i == 0):
            err(f"paints[{i}]: only the first paint (the model as exported) has an empty swap")
        for k, v in p["swap"].items():
            if k not in swatches | {str(i) for i in p.get("also", ())} or not HEX_RE.match(str(v)):
                err(f"paints[{i}]: swap entry {k!r}: {v!r} should be a paintable swatch index and '#RRGGBB'")
    return True


def check_paints(a, err):
    """paintable: [{part, swatch, hex}] (the parts a person can colour); paints: [{name, hex, swap {swatch index: hex}, was?}], the first the model as exported
    (empty swap), the others each swapping only swatches that are paintable parts; names and chip colours all different.
    `paints` may be missing: the model then offers palette.common for its first part."""
    parts, ps = a.get("paintable"), a.get("paints")
    if not (isinstance(parts, list) and parts):
        err("paints needs paintable: at least one part")
        return
    if "paints" not in a:
        ps = None
    elif not (isinstance(ps, list) and len(ps) >= 2):
        err("paints: the model's own paint and at least one more")
        return
    if not paintable_entries_ok(parts, err):
        return
    if len({p["swatch"] for p in parts}) != len(parts) or len({p["part"] for p in parts}) != len(parts):
        err("paintable: parts and swatches should all differ")
    swatches = {str(i) for p in parts for i in (p["swatch"], *p.get("with", ()))}
    if paint_entries_ok(ps or [], swatches, err) and ps and len({p["name"] for p in ps}) != len(ps):
        err("paints: names should all differ")


def check_themes(a, err):
    """themes: [{name, was?}], names of themes the manifest defines at the top level (check_manifest looks them up)."""
    ts = a["themes"]
    if not (isinstance(ts, list) and ts and all(isinstance(t, dict) and isinstance(t.get("name"), str) and t["name"].strip() for t in ts)):
        err("themes should be a list of {name, was?}")
    elif len({t["name"] for t in ts}) != len(ts):
        err("themes: names should all differ")


def check_fields(a, err):
    """Every field is there with the right type; False when one is missing (the other checks need them all)."""
    for k, t in FIELDS.items():
        if k not in a:
            err(f"missing field {k}")
        elif not isinstance(a[k], t) or (t is int and isinstance(a[k], bool)):
            err(f"field {k} should be {t.__name__}")
    return all(k in a for k in FIELDS)


def check_values(a, err):
    """name, type, tags, size, triangles and interactive."""
    if not a["name"].strip():
        err("empty name")
    if not TYPE_RE.match(a["type"]):
        err(f"type {a['type']!r} is not a lowercase category path like vehicles/road/bus")
    if not a["tags"]:
        err("no tags")
    for t in a["tags"]:
        if not isinstance(t, str) or not TAG_RE.match(t):
            err(f"tag {t!r} is not a lowercase word")
    if len(set(a["tags"])) != len(a["tags"]):
        err("duplicate tags")
    if len(a["size"]) != 3 or not all(isinstance(v, (int, float)) and v > 0 for v in a["size"]):
        err(f"size {a['size']} should be three positive numbers")
    if a["triangles"] <= 0:
        err("triangles should be positive")
    if a["interactive"] != bool(a["parts"]):
        err("interactive does not match parts")


def _check_cover(role, under, roles, err):
    """The parts that lie over one are others of the model, and nothing lies over those: a chain or a ring of them would wait on each other
    for ever in the viewer."""
    for over in under:
        if over == role or over not in roles:
            err(f"part {role}: under names a part that is not there")
        elif roles[over].get("under"):
            err(f"part {role}: lies under {over}, which lies under another part itself")


def _check_part(role, p, roles, err):
    """One moving part: a kind, a unit axis, a pivot, a limit and a rest, and only other parts of the model over it."""
    if p.get("kind") not in ("hinge", "slide", "spin", "lift", "lamp"):
        err(f"part {role}: kind {p.get('kind')!r}")
    if not (isinstance(p.get("axis"), list) and len(p["axis"]) == 3 and abs(sum(v * v for v in p["axis"]) - 1) < 1e-6):
        err(f"part {role}: axis should be a unit vector")
    if not (isinstance(p.get("pivot"), list) and len(p["pivot"]) == 3):
        err(f"part {role}: pivot should be three numbers")
    if not p.get("limit") and p.get("kind") != "lamp":        # a lamp is a node to switch on: it goes nowhere
        err(f"part {role}: limit is zero or missing")
    if "rest" not in p:
        err(f"part {role}: rest missing")
    _check_cover(role, p.get("under", []), roles, err)
    _check_follow(role, p.get("follow"), roles, err)


def _check_follow(role, follow, roles, err):
    """A part that another drives names a hinged part of the model, not itself or another follower, and a pin."""
    if follow is None:
        return
    leader = roles.get(follow.get("part"), {})
    if follow.get("part") == role or leader.get("kind") != "hinge" or leader.get("follow"):
        err(f"part {role}: follow should name a hinged part that nothing else drives")
    if len(follow.get("pin", [])) != 3:
        err(f"part {role}: follow pin should be three numbers")


def check_parts(a, err):
    """Every moving part is complete."""
    for role, p in a["parts"].items():
        _check_part(role, p, a["parts"], err)


def _check_option_choices(g, nodes, err):
    """A group's choices: distinct names, the default one of them, every node named once across the model (nodes collects them)."""
    choices = [c.get("name") for c in g["choices"] if isinstance(c, dict)]
    if len(choices) != len(g["choices"]) or not all(isinstance(c, str) for c in choices) or len(set(choices)) != len(choices):
        err(f"options {g['name']}: choices need distinct names")
    if g.get("default") not in choices and not (g.get("default") is None and g.get("none")):          # a group may start on its "none"
        err(f"options {g['name']}: default {g.get('default')!r} is not one of its choices")
    for c in g["choices"]:
        _check_choice(g, c, nodes, err)


def _check_choice(g, c, nodes, err):
    """One choice of a group: the nodes it names are its own."""
    more = c.get("with", []) if isinstance(c, dict) else []
    if not isinstance(more, list) or not all(isinstance(n, str) for n in more):
        err(f"options {g['name']}: with should be a list of node names, not {more!r}")
    own = choice_nodes(c) if isinstance(c, dict) and isinstance(c.get("node"), str) else []
    if own and "tucked" in c:
        own.append(str(c["tucked"]))
    if not own or len(set(own)) != len(own) or nodes & set(own):
        err(f"options {g['name']}: choice {c!r} needs a node name of its own")
    nodes.update(own)


def _check_option_group(g, names, nodes, err):
    """One group of options; names and nodes collect what the groups before it used."""
    if not (isinstance(g, dict) and isinstance(g.get("name"), str) and isinstance(g.get("choices"), list) and g["choices"]):
        err("options: each group needs a name and a non-empty list of choices")
        return
    if g["name"] in names:
        err(f"options: group {g['name']!r} twice")
    names.add(g["name"])
    if g.get("none") is not None and not isinstance(g["none"], str):
        err(f"options {g['name']}: none should be a label or null")
    _check_option_choices(g, nodes, err)


def _check_option_without(groups, names, err):
    """What a choice leaves empty: other groups of the model."""
    for g, c in option_choices({"options": groups}):
        empty = c.get("without", [])
        if not isinstance(empty, list) or not all(isinstance(n, str) and n in names and n != g.get("name") for n in empty):
            err(f"options {g.get('name')}: without should be a list of other groups, not {empty!r}")


def check_options(a, err):
    """options: [{name, default, none (a label or null), choices: [{name, node}]}], names unique, the default one of the choices, every node named once."""
    groups = a.get("options")
    if not isinstance(groups, list) or not groups:
        err("options should be a non-empty list")
        return
    names, nodes = set(), set()
    for g in groups:
        _check_option_group(g, names, nodes, err)
    _check_option_without(groups, names, err)


def check_option_nodes(a, doc, err):
    """Every option choice names a mesh node of the GLB."""
    meshes = {n.get("name") for n in doc.get("nodes", []) if "mesh" in n}
    for g, c in option_choices(a):
        for node in (*choice_nodes(c), *([c["tucked"]] if "tucked" in c else [])):
            if node not in meshes:
                err(f"options {g.get('name')}: choice {c.get('name')!r} has no mesh node {node!r} in the GLB")


def check_storeys(a, err):
    """storeys: [{name, node}], bottom first, every name and node its own."""
    s = a["storeys"]
    if not (isinstance(s, list) and s and all(isinstance(x, dict) and isinstance(x.get("name"), str) and isinstance(x.get("node"), str) for x in s)):
        err("storeys should be a list of {name, node}")
    elif len({x["name"] for x in s}) != len(s) or len({x["node"] for x in s}) != len(s):
        err("storeys: names and nodes should all differ")


def check_storey_nodes(a, doc, err):
    """Every storey names a node of the GLB."""
    nodes = {n.get("name") for n in doc.get("nodes", [])}
    for s in a.get("storeys") if isinstance(a.get("storeys"), list) else []:
        if isinstance(s, dict) and s.get("node") not in nodes:
            err(f"storey {s.get('name')!r} has no node {s.get('node')!r} in the GLB")


def node_positions(doc):
    """name -> where each node is in the model: its translation and its parents' (no parent here is turned or scaled)."""
    nodes = doc.get("nodes", [])
    above = {child: i for i, n in enumerate(nodes) for child in n.get("children", [])}
    out = {}
    for i, n in enumerate(nodes):
        at, k = [0, 0, 0], i
        while k is not None:
            at = [at[j] + nodes[k].get("translation", [0, 0, 0])[j] for j in range(3)]
            k = above.get(k)
        out[n.get("name")] = at
    return out


def check_swatches_used(a, glb, err):
    """Every paintable swatch is one the GLB uses."""
    if a.get("paintable") and isinstance(a["paintable"], list):
        used = paints.used_swatches(glb)
        for p in (p for p in a["paintable"] if isinstance(p, dict)):
            for swatch in (p.get("swatch"), *p.get("with", ())):
                if swatch not in used:
                    err(f"paintable {p.get('part')}: swatch {swatch} is not used by the GLB")
        for swatch in sorted({i for p in a.get("paints", ()) for i in p.get("also", ())} - set(used)):
            err(f"paints: swatch {swatch} of `also` is not used by the GLB")


def check_files(a, site, err):
    """The entry's GLB (valid, and agreeing with the entry) and its thumbnail."""
    glb, thumb = site / a["glb"], site / a["thumb"]
    if not glb.is_file():
        err(f"{a['glb']} does not exist")
    else:
        doc, e = read_glb(glb)
        if e:
            err(f"{a['glb']}: {e}")
        else:
            check_against_glb(a, doc, err)
            check_swatches_used(a, glb, err)
    if not thumb.is_file():
        err(f"{a['thumb']} does not exist")
    elif png_size(thumb) != (256, 256):
        err(f"{a['thumb']} is not a 256 x 256 PNG (got {png_size(thumb)})")


def check_entry(a, site, errors):
    where = a.get("id", "?")
    err = lambda m: errors.append(f"{where}: {m}")
    if not check_fields(a, err):
        return
    check_values(a, err)
    check_parts(a, err)
    if "options" in a:
        check_options(a, err)
    if "storeys" in a:
        check_storeys(a, err)
    if "paints" in a or "paintable" in a:
        check_paints(a, err)
    if "themes" in a:
        check_themes(a, err)
    if "interactions" in a:
        check_interactions(a, site, err)
    check_files(a, site, err)


def check_interactions(a, site, err):
    """The model's own interactions file: it exists, parses, is this model's, and lists the moving parts the manifest lists."""
    rel = a["interactions"]
    if not isinstance(rel, str) or not (site / rel).is_file():
        err(f"{rel} does not exist")
        return
    try:
        doc = json.loads((site / rel).read_text(encoding="utf-8"))
    except ValueError as e:
        err(f"{rel}: bad JSON ({e})")
        return
    if doc.get("id") != a["id"]:
        err(f"{rel}: id is {doc.get('id')!r}")
    if sorted((doc.get("parts") or {})) != sorted(a["parts"]):
        err(f"{rel}: parts {sorted(doc.get('parts') or {})} differ from the manifest's {sorted(a['parts'])}")
    lights = sum(1 for e in (doc.get("emitters") or {}).values() if e.get("kind") == "light" and e.get("working", True))
    if lights != a.get("lights", 0):
        err(f"{rel} has {lights} working lights, the manifest says {a.get('lights', 0)}")


def check_materials(doc, err):
    """Only the glass twin of the palette is see-through."""
    for m in doc.get("materials", []):
        blended = m.get("alphaMode") == "BLEND"
        if blended != (m.get("name") in (GLASS_MATERIAL, SMOKE_MATERIAL)):
            err(f"material {m.get('name')!r} is {'blended' if blended else 'opaque'}; only {GLASS_MATERIAL} and {SMOKE_MATERIAL} should be blended")


def check_part_nodes(a, doc, err):
    """Every part names a node of the GLB, and the node sits at the part's pivot."""
    where = node_positions(doc)
    for role, p in a["parts"].items():
        if role not in where:
            err(f"part {role} has no node of that name in the GLB")
            continue
        pos = where[role]
        if p.get("kind") == "slide":
            pos = [pos[i] - p["axis"][i] * p.get("rest", 0) for i in range(3)]   # the node is already `rest` along its axis
        if any(abs(pos[i] - p["pivot"][i]) > 1e-3 for i in range(3)):
            err(f"part {role}: pivot {p['pivot']} is not where the GLB node is ({pos})")


def check_part_names(a, doc, err):
    """three.js (GLTFLoader) calls the pieces of a mesh with more than one primitive <name>_1, <name>_2..., so a part of that name is never found."""
    split = {m.get("name") for m in doc.get("meshes", []) if len(m.get("primitives", [])) > 1}
    for role in a.get("parts") or {}:
        stem, _, number = role.rpartition("_")
        if number.isdigit() and stem in split:
            err(f"part {role} has the name the viewer gives a piece of the mesh {stem}: it cannot be opened (name the parts {stem}, {stem}B...)")


def check_against_glb(a, doc, err):
    if doc.get("asset", {}).get("copyright") != stamp_glb.COPYRIGHT:
        err("the GLB has no credit line in asset.copyright (run tools/stamp_glb.py)")
    check_materials(doc, err)
    t = triangles(doc) - hidden_choice_triangles(a, doc)
    if t != a["triangles"]:
        err(f"manifest says {a['triangles']} triangles, the GLB has {t}{' as first shown' if a.get('options') else ''}")
    if bool(doc.get("skins")) != a["rigged"]:
        err(f"rigged is {a['rigged']} but the GLB has {len(doc.get('skins', []))} skins")
    names = [x.get("name") for x in doc.get("animations", [])]
    if sorted(names) != sorted(a["clips"]):
        err(f"clips {a['clips']} differ from the GLB's animations {names}")
    check_part_nodes(a, doc, err)
    check_part_names(a, doc, err)
    check_option_nodes(a, doc, err)
    check_storey_nodes(a, doc, err)


# page -> (its own script, whose element lookups must all be in the page; every script of the page, whose imports must exist)
PAGES = {"index.html": ("app.js", ("app.js", "viewer.js")), "stress.html": ("stress.js", ("stress.js",)), "watch.html": ("watch.js", ("watch.js",))}


def page_refs(html):
    """Every src and href of a page and every target of its import map."""
    refs = re.findall(r'(?:src|href)="([^"#?:]+)"', html)
    importmap = re.search(r'<script type="importmap">(.*?)</script>', html, re.S)
    if importmap:
        refs += list(json.loads(importmap.group(1))["imports"].values())
    return refs


def check_script(site, js, page, ids, errors):
    """One script exists, the page's own script only looks up ids the page has (`ids` is None for the others), and what it imports exists."""
    path = site / js
    if not path.is_file():
        errors.append(f"{js} does not exist")
        return
    text = path.read_text(encoding="utf-8")
    if ids is not None:
        for m in re.findall(r"\$\('([^']+)'\)", text) + re.findall(r"getElementById\('([^']+)'\)", text):
            if m not in ids:
                errors.append(f"{js} looks up #{m}, which {page} does not have")
    for imp in re.findall(r"from '(\.[^']+)'", text):
        if not (site / imp).exists():
            errors.append(f"{js} imports {imp}, which does not exist")


def check_page(site, page, errors):
    html_path = site / page
    if not html_path.is_file():
        errors.append(f"{page} does not exist")
        return
    html = html_path.read_text(encoding="utf-8")
    for r in page_refs(html):
        if not (site / r).exists():
            errors.append(f"{page} refers to {r}, which does not exist")
    ids = set(re.findall(r'id="([^"]+)"', html))
    own, scripts = PAGES[page]
    for js in scripts:
        check_script(site, js, page, ids if js == own else None, errors)


def check_aliases(assets, byid, errors):
    """aliases are lists of ids that are nobody else's id and are claimed by one model only."""
    seen_alias = {}
    for a in assets:
        al = a.get("aliases", [])
        if not (isinstance(al, list) and all(isinstance(x, str) and x for x in al)):
            errors.append(f"{a.get('id')}: aliases should be a list of ids")
            continue
        for x in al:
            if x in byid:
                errors.append(f"{a.get('id')}: alias {x} is the id of another model")
            if seen_alias.setdefault(x, a.get("id")) != a.get("id"):
                errors.append(f"alias {x} is claimed by {seen_alias[x]} and {a.get('id')}")


def check_variants(a, byid, errors):
    """The variants of an entry exist and list it back."""
    for v in a.get("variants", []):
        if v not in byid:
            errors.append(f"{a.get('id')}: variant {v} is not in the manifest")
        elif a.get("id") not in byid[v].get("variants", []):
            errors.append(f"{a.get('id')}: variant {v} does not list it back")


def check_manifest_themes(doc, assets, errors):
    """The manifest's themes are {name: {swatch index: '#RRGGBB'}} and every theme an entry names is one of them."""
    themes = doc.get("themes", {})
    if not isinstance(themes, dict) or not all(isinstance(t, dict) and t and all(k.isdigit() and int(k) < 256 and HEX_RE.match(str(v)) for k, v in t.items()) for t in themes.values()):
        errors.append("themes should be {name: {swatch index: '#RRGGBB'}}")
        themes = {}
    for a in assets:
        for t in a.get("themes", []) if isinstance(a.get("themes"), list) else []:
            if isinstance(t, dict) and t.get("name") not in themes:
                errors.append(f"{a.get('id')}: theme {t.get('name')!r} is not defined in the manifest's themes")


def check_palette(doc, assets, errors):
    """palette.glow and palette.common have '#RRGGBB' colours, and common is not empty when a model needs it."""
    for g in doc.get("palette", {}).get("glow", []):
        if not re.match(HEX_COLOUR_RE, g.get("hex", "")):
            errors.append(f"palette glow {g.get('name')}: bad hex")
    common = doc.get("palette", {}).get("common", [])
    if not (isinstance(common, list) and all(isinstance(c, dict) and isinstance(c.get("name"), str) and re.match(HEX_COLOUR_RE, str(c.get("hex"))) for c in common)):
        errors.append("palette.common should be a list of {name, hex '#RRGGBB'}")
    elif any(a.get("paintable") and "paints" not in a for a in assets) and not common:
        errors.append("models offer common colours but palette.common is empty")


def check(site=None):
    """All the problems found in a site folder (a list of strings; empty when it is fine)."""
    site = Path(site or ROOT / "site")
    errors = []
    try:
        doc = json.loads((site / "manifest.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        return [f"manifest.json: {e}"]
    assets = doc.get("assets")
    if not isinstance(assets, list) or not assets:
        return ["manifest.json has no assets"]
    ids = [a.get("id") for a in assets]
    for i in {x for x in ids if ids.count(x) > 1}:
        errors.append(f"duplicate id {i}")
    byid = {a.get("id"): a for a in assets}
    check_aliases(assets, byid, errors)
    for a in assets:
        check_entry(a, site, errors)
        check_variants(a, byid, errors)
    check_manifest_themes(doc, assets, errors)
    check_palette(doc, assets, errors)
    for page in PAGES:
        check_page(site, page, errors)
    return errors


if __name__ == "__main__":
    problems = check(sys.argv[1] if len(sys.argv) > 1 else None)
    for p in problems:
        print("FAIL", p)
    print(f"{len(problems)} problem(s)" if problems else "site ok")
    sys.exit(1 if problems else 0)
