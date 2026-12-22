"""A rebuild leaves the files published under an old name as they were, and still lands under the new id."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import catalog  # noqa: E402
import rename_glb  # noqa: E402
import stamp_glb  # noqa: E402


class RebuildKeepsOldFiles(unittest.TestCase):
    def test_every_kept_file_is_in_the_repository(self):
        for model in catalog.KEPT_OLD:
            self.assertTrue((ROOT / "site" / "models" / f"{model}.glb").is_file(), model)

    def test_a_build_over_a_kept_name_moves_only_the_new_model(self):
        with tempfile.TemporaryDirectory() as folder:
            site = Path(folder) / "site"
            (site / "models").mkdir(parents=True)
            (site / "thumbs").mkdir()
            old, picture = site / "models" / "GV_Old_01.glb", site / "thumbs" / "GV_Old_01.png"
            old.write_bytes(b"published")
            picture.write_bytes(b"old picture")
            built = stamp_glb.rewrite_json((ROOT / "site" / "models" / "GV_Sedan_01.glb").read_bytes(), lambda doc: True)
            with rename_glb.keeping(("GV_Old_01",), folder):
                old.write_bytes(built)
                rename_glb.rename_group(["GV_Old_01"], {"GV_Old_01": "GV_New_01"}, folder, kept_ids=("GV_Old_01",))
            self.assertEqual(old.read_bytes(), b"published")
            self.assertEqual(picture.read_bytes(), b"old picture")
            self.assertTrue((site / "models" / "GV_New_01.glb").is_file())
            self.assertFalse((site / "thumbs" / "GV_New_01.png").exists())


if __name__ == "__main__":
    unittest.main()
