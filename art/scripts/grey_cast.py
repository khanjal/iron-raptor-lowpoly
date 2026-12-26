"""Five Greys beside GP_Grey_01, each with a body of its own: worker, leader, elder, scout and medic (GP_Grey_02 to GP_Grey_06). Each is a naked form
(grey_forms.py) and the clothes it wears (grey_clothes.py), joined to one mesh on the shared person skeleton. The brief is docs/assets/briefs/grey.md.

tools/build_site_assets.py builds them (group "greys"); python art/scripts/grey_sheets.py draws them for looking at (out/grey/).
"""

import math

import bmesh
import bpy

import common
import fresh_people
import grey_clothes
import grey_forms
import humanoid_rig
import quadruped_rig


def rows(*table):
    """Head rings, each filled up with a round section and no nose."""
    return [(*r, *(2.1, 0.0, 0.0)[len(r) - 6:]) for r in table]


# a head's rings: (z at the front, z at the back, front y, back y, half width, y of the widest place[, squareness, nose, its half width]) above the chin
FORMS = {
    "worker": {
        "id": "GP_Grey_02", "height": 1.15,
        "head": {"place": (-.016, 1.500, 1.27), "axis": .02, "mouth": {"row": 2, "wide": 3, "curve": .007},
                 "rows": rows((0, .055, -.060, .030, .034, -.02), (.030, .075, -.098, .055, .068, -.02), (.060, .100, -.120, .080, .098, -.01),
                              (.095, .130, -.132, .115, .132, 0, 2.1, .006, .016), (.140, .170, -.146, .155, .174, 0), (.200, .225, -.166, .190, .214, .01),
                              (.270, .285, -.180, .214, .240, .015), (.340, .345, -.176, .220, .244, .02), (.410, .400, -.150, .200, .220, .025),
                              (.465, .450, -.104, .155, .170, .028), (.497, .487, -.050, .096, .102, .025)),
                 "lines": ({"points": ((.007, .120), (.015, .130)), "thick": .0058, "colour": "black"},)},
        "eyes": {"yaw": 36, "z": .212, "size": (.106, .086), "tilt": 18, "drop": .20, "full": .032, "heavy": .008},
        "neck": [(1.44, .012, .050, .046), (1.50, .002, .042, .042), (1.60, -.012, .044, .046)],
        "torso": [(.93, .122, -.066, .082), (1.02, .138, -.122, .076), (1.10, .136, -.144, .066), (1.19, .122, -.120, .066), (1.30, .118, -.086, .086),
                  (1.412, .144, -.062, .094), (1.470, .112, -.044, .086), (1.507, .044, -.030, .046)],
        "leg": [(.82, .004, .052, .058), (.66, .000, .042, .044), (.56, -.006, .038, .040), (.50, .002, .040, .042), (.36, .026, .042, .046), (.09, .036, .030, .032)],
        "arm": [(.0, .037, .038), (.30, .029, .029), (.44, .025, .025), (.50, .028, .027), (.62, .033, .030), (.735, .023, .021)],
        "foot": {"size": 1.12, "toes": ((-.028, .050, .026), (.024, .044, .024))},
        "belly": ((0, .975), (.050, .995), (.074, 1.06), (.078, 1.16), (.066, 1.29), (.040, 1.38), (0, 1.41), (-.040, 1.38), (-.066, 1.29), (-.078, 1.16), (-.074, 1.06), (-.050, .995)),
    },
    "leader": {
        "id": "GP_Grey_03", "height": 1.75,
        "head": {"place": (-.018, 1.665, 1.0), "axis": .0, "mouth": {"row": 2, "wide": 3, "curve": -.003},
                 "rows": rows((0, .050, -.085, -.005, .022, -.04), (.030, .075, -.112, .020, .042, -.04), (.062, .100, -.121, .045, .057, -.03),
                              (.100, .130, -.123, .070, .074, -.02, 2.1, .005, .012), (.150, .175, -.126, .100, .098, 0), (.205, .230, -.130, .135, .120, .01),
                              (.265, .300, -.128, .172, .133, .03), (.325, .375, -.112, .205, .133, .05), (.385, .445, -.078, .222, .118, .075),
                              (.435, .500, -.030, .218, .092, .10), (.470, .530, .035, .190, .054, .115)),
                 "lines": ({"points": ((.0045, .098), (.010, .108)), "thick": .0040, "colour": "black"},)},
        "eyes": {"yaw": 40, "z": .190, "size": (.074, .033), "tilt": 36, "drop": .25, "lid": .70, "full": .014, "heavy": .009},
        "neck": [(1.44, .014, .052, .046), (1.52, .004, .034, .034), (1.62, -.012, .028, .030), (1.70, -.032, .029, .032), (1.755, -.044, .032, .034)],
        "torso": [(.93, .108, -.052, .072), (1.03, .070, -.044, .054), (1.12, .060, -.046, .048), (1.22, .080, -.068, .058), (1.34, .122, -.084, .086),
                  (1.412, .166, -.062, .096), (1.470, .128, -.044, .088), (1.507, .044, -.030, .046)],
        "leg": [(.82, .004, .046, .052), (.56, -.006, .029, .032), (.50, .002, .030, .033), (.36, .028, .032, .038), (.09, .036, .021, .024)],
        "arm": [(.0, .034, .034), (.30, .025, .025), (.44, .020, .020), (.49, .024, .023), (.61, .025, .023), (.735, .017, .015)],
        "foot": {"size": .92, "toes": ((-.028, .070, .019), (.018, .064, .018))},
    },
    "elder": {
        "id": "GP_Grey_04", "height": 1.34,
        "head": {"place": (-.105, 1.470, 1.08), "axis": .02, "mouth": {"row": 2, "wide": 3, "curve": -.007},
                 "rows": rows((0, .040, -.075, .000, .038, -.035, 2.2), (.028, .060, -.104, .030, .066, -.03, 2.2), (.055, .080, -.112, .055, .082, -.02),
                              (.090, .100, -.110, .090, .090, -.01, 2.1, .008, .018), (.135, .125, -.120, .140, .114, 0), (.185, .160, -.142, .200, .160, .02),
                              (.235, .205, -.158, .245, .200, .04), (.290, .260, -.156, .262, .212, .05), (.345, .325, -.128, .250, .194, .055),
                              (.390, .380, -.078, .205, .146, .06), (.415, .410, -.025, .140, .084, .055)),
                 "lines": ({"points": ((.007, .086), (.014, .095)), "thick": .0050, "colour": "black"},
                           {"points": ((-.070, .238), (0, .224), (.070, .238)), "thick": .0075, "side": False},
                           {"points": ((-.092, .272), (0, .255), (.092, .272)), "thick": .0075, "side": False}),
                 "spots": ({"centre": (.030, .305), "radii": (.040, .024), "colour": "shade", "turn": 12},)},
        "eyes": {"yaw": 37, "z": .150, "size": (.060, .040), "tilt": 12, "drop": .10, "lid": .42, "full": .018, "heavy": .017, "travel": .59, "gleam": (.50, .74), "proud": .0045},
        "neck": [(1.42, .020, .066, .060), (1.47, -.020, .050, .048), (1.52, -.058, .047, .046), (1.60, -.085, .046, .050)],
        "torso": [(.93, .118, -.060, .082), (1.03, .094, -.072, .070), (1.13, .092, -.084, .076), (1.23, .102, -.090, .108), (1.34, .122, -.086, .158),
                  (1.412, .140, -.074, .164), (1.470, .108, -.056, .148), (1.507, .050, -.054, .070)],
        "leg": [(.82, .004, .044, .050), (.66, .000, .034, .036), (.56, -.008, .036, .039), (.50, .000, .033, .036), (.36, .028, .032, .038), (.09, .036, .023, .026)],
        "arm": [(.0, .034, .034), (.30, .024, .024), (.44, .022, .022), (.49, .029, .028), (.61, .025, .023), (.735, .019, .016)],
        "foot": {"size": 1.0, "toes": ((-.028, .056, .021), (.020, .050, .020))},
    },
    "scout": {
        "id": "GP_Grey_05", "height": 1.45,
        "head": {"place": (-.022, 1.535, 1.05), "axis": .01, "mouth": {"row": 2, "wide": 3, "curve": .003},
                 "rows": rows((0, .045, -.082, .000, .022, -.035), (.026, .066, -.110, .032, .052, -.03), (.052, .086, -.124, .060, .080, -.02),
                              (.084, .112, -.130, .092, .112, -.01, 2.1, .005, .014), (.125, .145, -.134, .126, .152, .005), (.170, .186, -.134, .150, .182, .015),
                              (.220, .234, -.128, .162, .190, .02), (.268, .278, -.108, .158, .168, .025), (.304, .312, -.074, .132, .124, .03), (.324, .332, -.030, .090, .066, .03)),
                 "lines": ({"points": ((.005, .083), (.011, .092)), "thick": .0045, "colour": "black"},)},
        "eyes": {"yaw": 42, "z": .150, "size": (.092, .042), "tilt": 24, "drop": .30, "full": .018, "heavy": .008},
        "neck": [(1.44, .012, .056, .050), (1.50, .002, .040, .040), (1.565, -.014, .038, .038), (1.625, -.030, .038, .040)],
        "torso": [(.93, .140, -.066, .088), (1.04, .108, -.064, .068), (1.13, .110, -.078, .062), (1.23, .144, -.102, .074), (1.34, .188, -.112, .104),
                  (1.412, .220, -.074, .112), (1.470, .168, -.052, .100), (1.507, .052, -.032, .050)],
        "leg": [(.82, .004, .072, .078), (.68, .000, .058, .062), (.56, -.006, .046, .050), (.50, .002, .046, .050), (.36, .032, .053, .062), (.09, .036, .033, .036)],
        "arm": [(.0, .056, .056), (.30, .045, .045), (.44, .034, .034), (.50, .041, .039), (.61, .043, .038), (.735, .025, .023)],
        "foot": {"size": 1.0, "toes": ((-.028, .056, .022), (.020, .050, .021))},
    },
    "medic": {
        "id": "GP_Grey_06", "height": 1.58,
        "head": {"place": (-.022, 1.580, 1.06), "axis": .01, "mouth": {"row": 2, "wide": 3, "curve": .004},
                 "rows": rows((0, .055, -.082, -.005, .034, -.04), (.035, .080, -.108, .020, .054, -.035), (.064, .105, -.112, .045, .064, -.03),
                              (.092, .130, -.112, .066, .071, -.02, 2.1, .020, .014), (.106, .140, -.113, .070, .074, -.02, 2.1, .060, .021),
                              (.150, .170, -.118, .095, .086, -.01, 2.1, .034, .014), (.200, .208, -.125, .125, .108, 0, 2.1, .008, .012), (.255, .262, -.133, .155, .131, .01),
                              (.320, .320, -.133, .178, .146, .02), (.385, .380, -.112, .180, .141, .03), (.435, .432, -.072, .150, .110, .035), (.462, .462, -.020, .100, .060, .035))},
        "eyes": {"yaw": 46, "z": .208, "size": (.060, .040), "tilt": 14, "drop": .05, "full": .020, "heavy": .010},
        "neck": [(1.44, .012, .054, .048), (1.51, .002, .037, .037), (1.60, -.013, .035, .043), (1.670, -.028, .037, .048)],
        "torso": [(.93, .160, -.078, .108), (1.03, .132, -.076, .084), (1.12, .092, -.066, .060), (1.22, .088, -.072, .058), (1.34, .102, -.076, .082),
                  (1.412, .132, -.058, .094), (1.470, .102, -.042, .086), (1.507, .042, -.030, .046)],
        "leg": [(.82, .004, .052, .058), (.68, .000, .040, .043), (.56, -.006, .032, .035), (.50, .002, .033, .036), (.36, .028, .035, .041), (.09, .036, .023, .026)],
        "arm": [(.0, .036, .036), (.30, .027, .027), (.44, .022, .022), (.49, .026, .025), (.61, .027, .025), (.735, .018, .016)],
        "foot": {"size": .96, "toes": ((-.028, .062, .020), (.019, .056, .019))},
    },
}

# two color schemes each: the skin (skin, shade: creases and blotches, lid: round the eyes, crown, belly, sheen: the lower gleam of the eye), then the clothes
SCHEMES = {
    "worker": [({"skin": "alien_grey", "shade": "fur_grey", "lid": "fur_grey", "belly": "siding_green"}, {"strap": "leather_brown", "pouch": "tan", "metal": "metal_dark", "lit": "glow_cyan"}),
               ({"skin": "siding_blue", "shade": "fabric_blue", "lid": "fabric_blue", "belly": "egg_blue"}, {"strap": "alien_dark", "pouch": "fabric_mustard", "metal": "metal_galv", "lit": "glow_amber"})],
    "leader": [({"skin": "hair_grey", "shade": "fur_grey", "lid": "fur_grey"}, {"suit": "alien_dark", "panel": "navy", "trim": "alien_gold"}),
               ({"skin": "alien_grey", "shade": "fur_grey", "lid": "fur_grey"}, {"suit": "alien_violet", "panel": "grape_purple", "trim": "office_grey"})],
    "elder": [({"skin": "wood_grey", "shade": "dead_wood", "lid": "dead_wood"}, {"robe": "fabric_red", "fold": "book_red", "shawl": "enamel_cream", "under": "laminate", "trim": "alien_gold"}),
              ({"skin": "siding_grey", "shade": "fabric_grey", "lid": "fabric_grey"}, {"robe": "fabric_blue", "fold": "book_blue", "shawl": "office_grey", "under": "fabric_grey", "trim": "copper"})],
    "scout": [({"skin": "alien_grey", "shade": "fur_grey", "lid": "fur_grey"}, {"suit": "office_dark", "hood": "roof_green", "under": "pine", "boot": "rubber", "trim": "glow_green"}),
              ({"skin": "stucco", "shade": "tan", "lid": "dead_wood"}, {"suit": "fabric_brown", "hood": "rust", "under": "rust_dark", "boot": "dark_brown", "trim": "glow_amber"})],
    "medic": [({"skin": "metal_galv", "shade": "fabric_grey", "lid": "fabric_grey"}, {"coat": "enamel_white", "panel": "trailer_teal", "metal": "metal_dark", "lit": "glow_white"}),
              ({"skin": "siding_green", "shade": "tile_green", "lid": "tile_green"}, {"coat": "trailer_teal", "panel": "enamel_cream", "metal": "copper", "lit": "glow_amber"})],
}
WEARS = {"worker": ("harness",), "leader": ("suit", "mantle"), "elder": ("robe",), "scout": ("suit", "hood"), "medic": ("coat",)}


def tidy(mesh):
    """Join again the flat pieces of one color that a cut-in line or patch has left (it changes no shape), so that they cost no triangles."""
    bm = bmesh.new()
    bm.from_mesh(mesh.data)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(.4), verts=bm.verts, edges=bm.edges, delimit={"UV"})
    bm.to_mesh(mesh.data)
    bm.free()


def draw(key, coll, scheme=0, dressed=True):
    """One of the five in the given collection, unposed, body and clothes one mesh: (mesh, rig, scale)."""
    form = FORMS[key]
    skin, wear = SCHEMES[key][scheme]
    skin = {"crown": skin["skin"], "sheen": "screen", **skin}
    pid = form["id"]
    rig = humanoid_rig.build(f"{pid}_Rig", coll)
    body, parts, _head = grey_forms.bare(form, skin)
    humanoid_rig.add_eyes(rig, fresh_people.grown_eyes(body.eyes, 1.0))
    humanoid_rig.add_hand_slots(rig)
    fresh_people.seat_grey(rig, key)
    if key == "elder":
        rig["robe"] = True                                 # its sides would fold inward at the hips, sitting (grey_seat.unfold_robe)
    if key in ("medic", "worker"):
        rig["worn_over"] = True                            # a jacket or belt over what is sat on: the seat does not pull it down (grey_seat.worn_over)
    pieces = [getattr(grey_clothes, f"{key}_{name}")(form, body, wear) for name in WEARS[key]] if dressed else []
    if any(piece.skirted for piece in pieces):
        rig["skirted"] = True                              # crouches less deeply and runs with a shorter stride (gp_clips.py)
    hidden = set().union(*(parts[p] for piece in pieces for p in piece.covers))
    top = max(v.z for v in (*body.s.verts, *(v for piece in pieces for v in piece.skin.verts if piece.tall)))
    meshes = [body.s.make(pid, coll, hidden)] + [piece.skin.make(f"{pid}_{piece.name}", coll) for piece in pieces]
    for mesh in meshes:
        tidy(mesh)
    mesh = joined(meshes)
    quadruped_rig.bind(mesh, rig)
    scale = form["height"] / top
    rig.scale = (scale,) * 3
    return mesh, rig, scale


def joined(meshes):
    """The meshes as one, the first, which keeps its name."""
    bpy.ops.object.select_all(action="DESELECT")
    for mesh in meshes:
        mesh.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1:
        bpy.ops.object.join()
    return meshes[0]


# key: (id, height in metres), as fresh_people.CAST
CAST = {f"grey_{key}": (form["id"], form["height"]) for key, form in FORMS.items()}


def assemble(key, coll):
    """As fresh_people.assemble, for a key of CAST."""
    return draw(key.removeprefix("grey_"), coll)
