"""Build the road vehicles for the asset browser: run by tools/build_site_assets.py, which sets where the GLBs go (catalog.BUILD "cars_fresh")."""

import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

sys.path.insert(0, str(_HERE.parents[1] / "tools"))

import catalog  # noqa: E402
import common  # noqa: E402
import fresh_build  # noqa: E402
import props_lib  # noqa: E402

for _name in fresh_build.MODELS:
    _built = catalog.ALIASES.get(_name, _name)      # the generator's name; tools/rename_glb.py gives it the browser's id afterwards
    _, _coll = fresh_build.build(_name, _built)
    common.export_glb(_coll, _built)
props_lib.write_interactions()
