"""Print, paint and labels are colour in the surface, not blocks standing on it: read from the exported GLBs, without Blender.

A mark is one connected patch of a listed colour. Every corner of it, flat or solid, with or without a bottom face, must lie on or within
1 mm of another colour. Every decor model is either in MARKS or in UNMARKED, with why.
"""
import json
import struct
import unittest
from collections import Counter
from math import acos, pi
from pathlib import Path

from tools import paints

MODELS = Path(__file__).resolve().parents[1] / "site" / "models"
LIMIT = 0.00105

# the decor redrawn from scratch: every one is looked at below
DECOR = ("GD_TeddyBear_01 GD_ToyTruck_01 GD_Chandelier_01 GD_TableLamp_Retro_01 GD_Candle_01 GD_TV_CRT_01 GD_Radio_Retro_01 GD_Clock_Wall_Retro_01 "
         "GD_VaseFlowers_01 GD_FishBowl_01 GD_Frame_Landscape_01 GH_Cushion_01 GD_Suitcase_01 GD_TV_Flat_Modern_01 GD_Monitor_01 GD_Laptop_01 GH_Kettle_01 GH_Mug_01 "
         "GH_Plates_01 GH_Pot_01 GH_Blanket_01 GH_Curtains_Closed_01 GH_Curtains_Open_01 GH_Pillow_01 GH_Rug_01 GH_Rug_02 GH_Rug_03 GH_Rug_04 "
         "GD_FloorLamp_01 GD_DeskLamp_01 GD_CeilingShade_01 GD_Fluorescent_01 GD_KeroseneLamp_01 GD_NeonSign_01 GD_Radio_CB_01 GD_Radio_Handheld_01 "
         "GD_MobilePhone_01 GD_RotaryPhone_01 GD_SecurityCamera_01 GD_LightSwitch_01 GD_Keyboard_01 GD_ComputerTower_01 GD_Intercom_01 "
         "GE_LandlinePhone_01 GO_Workstation_01 GO_Phone_01 GD_BookStack_01 GD_OpenBook_01 GD_Newspaper_01 GD_MailPile_01 GD_Frame_Landscape_02 "
         "GD_Frame_Landscape_03 GD_Frame_Portrait_01 GD_Frame_Portrait_02 GD_KidDrawing_01 GD_KidDrawing_02 GD_PhotoFrame_01 GD_Calendar_01 "
         "GD_BulletinBoard_01 GD_NewspaperClippings_01 GD_Poster_01 GD_DeerTrophy_01 GD_Mirror_Wall_01 GD_HandLetteredSign_01 GD_TinfoilPane_01 "
         "GD_PottedPlant_01 GD_Cactus_01 GD_HangingPlant_01 GD_Doll_01 GD_ToyBlocks_01 GD_Backpack_01 GD_BootsPair_01 GD_Broom_01 GD_CoatHooks_01 "
         "GD_Doormat_01 GD_FireExtinguisher_01 GD_FirstAidKit_01 GD_Flashlight_01 GD_IroningBoard_01 GD_LaundryBasket_01 GD_Lunchbox_01 "
         "GD_MopBucket_01 GD_PicnicBasket_01 GD_Thermos_01 GD_TrashCan_01 GD_UmbrellaStand_01").split()

# model -> the colours of what is printed, painted, woven or stuck on it
MARKS = {model: colours for model, *colours in (line.split() for line in """
GD_Doll_01 black pink
GD_PicnicBasket_01 paint_white
GD_BookStack_01 paint_yellow
GD_BulletinBoard_01 paper paint_yellow fabric_pink
GD_NewspaperClippings_01 black fabric_grey
GD_FireExtinguisher_01 horn_cream
GD_Lunchbox_01 horn_cream
GH_Mug_01 horn_cream
GD_Suitcase_01 label_red lamp_shade
GD_ToyBlocks_01 paint_white
GD_FirstAidKit_01 cloth_red
GD_Doormat_01 fabric_mustard
GD_HandLetteredSign_01 black cloth_red
GD_TinfoilPane_01 fabric_grey
GO_Workstation_01 office_grey glow_green
GD_PhotoFrame_01 tile_blue grass skin cloth_red navy
GD_Clock_Wall_Retro_01 black
GD_IroningBoard_01 fabric_blue
GD_Frame_Landscape_01 grass paint_yellow pine
GD_Frame_Landscape_02 paint_white pine rock tile_blue
GD_Frame_Landscape_03 paint_yellow rust_dark tile_blue
GD_Frame_Portrait_01 paint_white black skin cloth_red dark_brown fabric_brown
GD_Frame_Portrait_02 paint_white black skin cloth_red hair_black
GD_KidDrawing_01 black cloth_red paint_yellow alien_grey wallpaper tile_blue
GD_KidDrawing_02 wood_dark barn_red grass paint_yellow wallpaper
GD_Calendar_01 cloth_red tile_blue fabric_grey
GD_Poster_01 black truck_blue paint_yellow alien_grey tile_blue lamp_shade
GD_Newspaper_01 black fabric_grey
GD_MailPile_01 metal_dark cloth_red wallpaper
GD_OpenBook_01 metal_dark grass tile_blue
GD_Mirror_Wall_01 paint_white
GD_TV_CRT_01 paint_white
GD_Radio_Retro_01 cloth_red
GH_Blanket_01 fabric_red
GH_Rug_01 wallpaper
GH_Rug_02 cream fabric_mustard
GH_Rug_03 cream terracotta
GH_Rug_04 fabric_mustard
GH_Plates_01 tile_blue
""".strip().splitlines())}

# models with no marks, and why
UNMARKED = {}
for _model in ("GD_Chandelier_01 GD_TableLamp_Retro_01 GD_Candle_01 GD_FloorLamp_01 GD_DeskLamp_01 GD_CeilingShade_01 GD_Fluorescent_01 GD_KeroseneLamp_01 "
               "GD_NeonSign_01").split():
    UNMARKED[_model] = "lamps and lights: glass, flames and shades are shapes"
for _model in ("GD_TV_Flat_Modern_01 GD_Monitor_01 GD_Laptop_01 GD_Radio_CB_01 GD_Radio_Handheld_01 GD_MobilePhone_01 GD_RotaryPhone_01 GD_SecurityCamera_01 "
               "GD_LightSwitch_01 GD_Keyboard_01 GD_ComputerTower_01 GD_Intercom_01 GE_LandlinePhone_01 GO_Phone_01").split():
    UNMARKED[_model] = "screens, keys, dials and indicator lamps are parts of the case; no print at this scale"
for _model in ("GD_TeddyBear_01 GD_ToyTruck_01 GD_VaseFlowers_01 GD_FishBowl_01 GH_Cushion_01 GH_Pillow_01 GH_Curtains_Closed_01 GH_Curtains_Open_01 GD_PottedPlant_01 "
               "GD_Cactus_01 GD_HangingPlant_01 GD_DeerTrophy_01").split():
    UNMARKED[_model] = "soft things, toys and plants: the colours are volumes"
for _model in ("GH_Kettle_01 GH_Pot_01 GD_Backpack_01 GD_BootsPair_01 GD_Broom_01 GD_CoatHooks_01 GD_Flashlight_01 GD_LaundryBasket_01 GD_MopBucket_01 "
               "GD_Thermos_01 GD_TrashCan_01 GD_UmbrellaStand_01").split():
    UNMARKED[_model] = "every colour on it is a part with a shape of its own (handles, knobs, seams, trim); nothing is printed or painted"

# (model, colour) -> which of its patches are real parts standing clear, not marks
PARTS = {
    ("GD_Clock_Wall_Retro_01", "black"): lambda patch: length(patch) > 0.040,          # the hands, above the face on their pin
    ("GD_Calendar_01", "fabric_grey"): lambda patch: patch[0][0][1] > 0.18,            # the loops it hangs by
    ("GO_Workstation_01", "office_grey"): lambda patch: deep(patch) > 0.008,           # the keyboard and the mouse
}


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _along(a, edge, t):
    return (a[0] + edge[0] * t, a[1] + edge[1] * t, a[2] + edge[2] * t)


def _to_segment(p, a, b):
    ab = _sub(b, a)
    t = max(0.0, min(1.0, _dot(_sub(p, a), ab) / (_dot(ab, ab) or 1.0)))
    d = _sub(p, _along(a, ab, t))
    return _dot(d, d) ** 0.5


def _distance(p, tri):
    """From a point to a triangle: to its plane where the point is over the face, else to the nearest side."""
    a, b, c = tri
    u, v, w = _sub(b, a), _sub(c, a), _sub(p, a)
    uu, uv, vv, wu, wv = _dot(u, u), _dot(u, v), _dot(v, v), _dot(w, u), _dot(w, v)
    det = uu * vv - uv * uv
    if det > 1e-18:
        s, t = (vv * wu - uv * wv) / det, (uu * wv - uv * wu) / det
        if s >= 0 and t >= 0 and s + t <= 1:
            d = _sub(w, (u[0] * s + v[0] * t, u[1] * s + v[1] * t, u[2] * s + v[2] * t))
            return _dot(d, d) ** 0.5
    return min(_to_segment(p, a, b), _to_segment(p, b, c), _to_segment(p, c, a))


def _turned(q, v):
    """v turned by the quaternion (x, y, z, w)."""
    x, y, z, w = q
    tx, ty, tz = 2 * (y * v[2] - z * v[1]), 2 * (z * v[0] - x * v[2]), 2 * (x * v[1] - y * v[0])
    return (v[0] + w * tx + y * tz - z * ty, v[1] + w * ty + z * tx - x * tz, v[2] + w * tz + x * ty - y * tx)


def triangles(path, without=()):
    """[(swatch, three points)] of a GLB, each node in its place; the nodes named in `without` are left out."""
    raw = path.read_bytes()
    length = struct.unpack_from("<I", raw, 12)[0]
    doc, blob = json.loads(raw[20:20 + length]), raw[20 + length + 8:]
    nodes = doc.get("nodes", [])
    out = []

    def walk(i, chain):
        node = nodes[i]
        chain = [node] + chain
        for prim in doc["meshes"][node["mesh"]]["primitives"] if "mesh" in node and node.get("name") not in without else []:
            pos = paints.read_column(doc, blob, path, prim["attributes"]["POSITION"])
            if not paints.palette_painted(doc, prim):       # a screen is not painted from the palette
                continue
            uv = paints.read_column(doc, blob, path, prim["attributes"]["TEXCOORD_0"])
            points = [tuple(pos[k * 3:k * 3 + 3]) for k in range(len(pos) // 3)]
            for step in chain:
                s, q, t = step.get("scale", (1, 1, 1)), step.get("rotation", (0, 0, 0, 1)), step.get("translation", (0, 0, 0))
                points = [tuple(a + b for a, b in zip(_turned(q, [p[0] * s[0], p[1] * s[1], p[2] * s[2]]), t)) for p in points]
            idx = paints.read_column(doc, blob, path, prim["indices"]) if "indices" in prim else range(len(points))
            for k in range(0, len(idx) - 2, 3):
                corner = idx[k]
                swatch = int(uv[corner * 2] * paints.GRID) + paints.GRID * int(uv[corner * 2 + 1] * paints.GRID)
                out.append((swatch, tuple(points[j] for j in idx[k:k + 3])))
        for child in node.get("children", []):
            walk(child, chain)

    for root in doc["scenes"][doc.get("scene", 0)]["nodes"]:
        walk(root, [])
    return out


def _key(p):
    return tuple(round(c, 5) for c in p)


def patches(tris):
    """The triangles grouped into connected patches (shared corners)."""
    parent = {}

    def find(k):
        while parent.setdefault(k, k) != k:
            parent[k] = parent[parent[k]]
            k = parent[k]
        return k

    for tri in tris:
        for p in tri[1:]:
            parent[find(_key(p))] = find(_key(tri[0]))
    out = {}
    for tri in tris:
        out.setdefault(find(_key(tri[0])), []).append(tri)
    return list(out.values())


def _surrounded(p, patch):
    """Whether the patch goes all round a point of it: a corner that only looks like an edge because a neighbour's side passes through it."""
    total = 0.0
    for tri in patch:
        keys = [_key(q) for q in tri]
        if p in keys:
            here = keys.index(p)
            u, v = _sub(tri[here - 1], tri[here]), _sub(tri[here - 2], tri[here])
            total += acos(max(-1.0, min(1.0, _dot(u, v) / ((_dot(u, u) * _dot(v, v)) ** 0.5 or 1.0))))
        elif any(_to_segment(p, tri[i - 1], tri[i]) < 2e-5 for i in range(3)):
            total += pi
    return total > 2 * pi - 0.6          # paint over a curved surface closes to less than a full turn; a box corner to far less


def stands_off(patch, others):
    """How far the patch's corners are from the nearest other colour, at worst (a corner the patch goes all round lies inside a flat mark)."""
    worst = 0.0
    for p in {_key(p) for tri in patch for p in tri}:
        near = [t for t in others if all(min(c[i] for c in t) - LIMIT * 5 <= p[i] <= max(c[i] for c in t) + LIMIT * 5 for i in range(3))]
        off = min((_distance(p, t) for t in near), default=LIMIT * 5)
        if off > worst and not (off > LIMIT and _surrounded(p, patch)):
            worst = off
    return worst


def length(patch):
    """The longest side of the box round a patch."""
    return max(max(p[i] for tri in patch for p in tri) - min(p[i] for tri in patch for p in tri) for i in range(3))


def deep(patch):
    """How far a patch reaches front to back."""
    return max(p[2] for tri in patch for p in tri) - min(p[2] for tri in patch for p in tri)


def worst_mark(tris, swatch, real=None):
    """The farthest any patch of `swatch` stands off the other colours; `real` picks out patches that are parts, not marks."""
    mine = [t for s, t in tris if s == swatch]
    others = [t for s, t in tris if s != swatch]
    found = [stands_off(patch, others) for patch in patches(mine) if not (real and real(patch))]
    return max(found) if found else None


# the appliances' stickers and labels (a thin patch of these colours is a mark; a thick one is a part)
STICKERS = (("GI_FuseBox_01", "cloth_red"), ("GH_Jukebox_01", "paint_yellow"))
SHEET = 0.006


class FlushStickers(unittest.TestCase):
    def test_stickers_and_labels_lie_on_their_surface(self):
        names = [name for name, _ in paints.palette_entries()]
        for model, colour in STICKERS:
            tris = triangles(MODELS / f"{model}.glb")
            with self.subTest(model=model):
                off = worst_mark(tris, names.index(colour), lambda patch: thinnest(patch) > SHEET)
                self.assertLessEqual(off or 0.0, LIMIT, "a sticker floats off the surface")


def thinnest(patch):
    """The shortest side of the box round a patch."""
    return min(max(p[i] for tri in patch for p in tri) - min(p[i] for tri in patch for p in tri) for i in range(3))


class FlushMarks(unittest.TestCase):
    def test_every_decor_model_is_accounted_for(self):
        self.assertEqual(len(DECOR), 86)
        self.assertEqual(sorted(set(MARKS) | set(UNMARKED)), sorted(DECOR))
        self.assertFalse(set(MARKS) & set(UNMARKED))

    def test_marks_lie_on_the_surface_they_mark(self):
        names = [name for name, _ in paints.palette_entries()]
        for model, colours in MARKS.items():
            tris = triangles(MODELS / f"{model}.glb")
            for colour in colours:
                with self.subTest(model=model, colour=colour):
                    off = worst_mark(tris, names.index(colour), PARTS.get((model, colour)))
                    self.assertIsNotNone(off, "no such mark on the model")
                    self.assertLessEqual(off, LIMIT, f"a mark stands {off * 1000:.1f} mm off the surface")

    def test_a_raised_mark_is_caught_with_or_without_a_bottom(self):
        def face(a, b, c, d):
            return [(a, b, c), (a, c, d)]

        def square(half, z):
            return ((-half, -half, z), (half, -half, z), (half, half, z), (-half, half, z))

        floor = [(0, t) for t in face(*square(0.1, 0.0))]
        low, high = square(0.01, 0.0), square(0.01, 0.0015)
        walls = [t for i in range(4) for t in face(low[i - 1], low[i], high[i], high[i - 1])]
        for name, block in (("open underneath", walls + face(*high)), ("closed", walls + face(*high) + face(*low)),
                            ("a floating sheet", face(*high))):
            with self.subTest(name):
                self.assertGreater(worst_mark(floor + [(1, t) for t in block], 1), LIMIT)
        self.assertLessEqual(worst_mark(floor + [(1, t) for t in face(*low)], 1), LIMIT)


if __name__ == "__main__":
    unittest.main()
