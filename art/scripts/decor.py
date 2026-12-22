"""Small household objects and decoration (asset list GH-07..GH-12, GE-, GL-, GT-07, GT-08): lamps, electronics, wall decor, plants,
toys, books, clothing and the clutter that makes a room look lived in. Flat faceted models.

Run in Blender:  import runpy; runpy.run_path(r"<repo>/art/scripts/decor.py", run_name="__main__")
Optional global DECOR_LIST (names or group names). Exports Assets/Art/Global/Decor/<name>.fbx.

Real sizes. Wall-mounted pieces (frames, clock, calendar, board, camera, switch...) have their origin at the centre of the mount, facing -Y;
everything else stands on the floor at the centre of its base. Pieces meant to light a room (lamps, screens, neon) use the palette's
`glow_cyan` or `lamp_shade` swatches for the lit parts; the real Light components are added in Unity.
Add a piece with the @piece(group) decorator.
"""

import importlib
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import props_lib
import decor_shapes
import decor_lamps
import decor_electronics
import decor_wall
import decor_things
import decor_clutter
import decor_hinge
for _m in (common, props_lib):
    importlib.reload(_m)
Prop = props_lib.Prop

for _m in (decor_shapes, decor_lamps, decor_electronics, decor_wall, decor_things, decor_clutter, decor_hinge):
    importlib.reload(_m)                        # decor_shapes first: it empties the registry the others fill again
PIECES, piece = decor_shapes.PIECES, decor_shapes.piece


# ===== Lamps (GL-06, GL-07, GL-09) =============================================================================
@piece("lamps", "TableLamp")
def table_lamp():
    p = Prop("GD_TableLamp_01")
    p.cyl("wood_dark", (0, 0, 0.02), 0.09, 0.04, n=8)
    p.cyl("wood_dark", (0, 0, 0.17), 0.025, 0.28, n=6)
    p.cyl("lamp_shade", (0, 0, 0.34), 0.14, 0.2, n=8, top_radius=0.09)
    return p


# ===== Electronics (GE-) =======================================================================================
@piece("electronics", "TV_Flat")
def tv_flat():
    p = Prop("GD_TV_Flat_01")
    p.box("black", (0, 0, 0.5), (0.95, 0.05, 0.57))
    p.box("screen", (0, -0.026, 0.5), (0.9, 0.01, 0.52))
    p.box("black", (0, 0.04, 0.03), (0.35, 0.18, 0.04))
    p.box("black", (0, 0.04, 0.12), (0.06, 0.04, 0.2))
    return p


# ===== Wall decor and story details (GH-08, GD-) ===============================================================
# ===== Plants (GB-02 houseplants) ==============================================================================
# ===== Toys (GT-07) ============================================================================================
@piece("toys", "Football")
def football():
    p = Prop("GD_Football_01")
    p.box("fabric_brown", (0, 0, 0.11), (0.22, 0.22, 0.22), taper=0.9)
    return p


# ===== Household clutter and clothing (GH-, GT-) ===============================================================
@piece("clutter", "Toolbox")
def toolbox():
    p = Prop("GD_Toolbox_01")
    p.box("cloth_red", (0, 0, 0.1), (0.5, 0.22, 0.2))
    p.box("metal_dark", (0, 0, 0.21), (0.5, 0.04, 0.02))
    p.box("metal_dark", (0, 0, 0.27), (0.3, 0.02, 0.1), rot=(0, 0, 0))
    return p


def run():
    names = globals().get("DECOR_LIST")
    chosen = [k for k, (fn, g) in PIECES.items() if not names or k in names or g in names]
    x, row, y = 0.0, None, 0.0
    for key in chosen:
        fn, group = PIECES[key]
        if group != row:
            row, x, y = group, 0.0, y + 2.0 if row is not None else 0.0
        prop = fn()
        obj, coll = prop.finish()
        common.export_fbx(coll, f"Assets/Art/Global/Decor/{prop.name}.fbx")
        obj.location = (x, y, 0)
        x += max(0.4, obj.dimensions.x + 0.25)
    props_lib.write_interactions()
    print("decor done", len(chosen))


if __name__ == "__main__":
    run()
