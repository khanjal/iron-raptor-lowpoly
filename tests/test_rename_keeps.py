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

OLD, NEW = "GV_Old_01", "GV_New_01"
PUBLISHED, PICTURE = b"published", b"old picture"


class RebuildKeepsOldFiles(unittest.TestCase):
    def test_every_kept_file_is_in_the_repository(self):
        for model in catalog.KEPT_OLD:
            self.assertTrue((ROOT / "site" / "models" / f"{model}.glb").is_file(), model)

    def test_a_build_over_a_kept_name_moves_only_the_new_model(self):
        with tempfile.TemporaryDirectory() as folder:
            site = Path(folder) / "site"
            (site / "models").mkdir(parents=True)
            (site / "thumbs").mkdir()
            old, picture = site / "models" / f"{OLD}.glb", site / "thumbs" / f"{OLD}.png"
            old.write_bytes(PUBLISHED)
            picture.write_bytes(PICTURE)
            built = stamp_glb.rewrite_json((ROOT / "site" / "models" / "GV_Sedan_01.glb").read_bytes(), lambda doc: True)
            with rename_glb.keeping((OLD,), folder):
                old.write_bytes(built)
                rename_glb.rename_group([OLD], {OLD: NEW}, folder, kept_ids=(OLD,))
            self.assertEqual(old.read_bytes(), PUBLISHED)
            self.assertEqual(picture.read_bytes(), PICTURE)
            self.assertTrue((site / "models" / f"{NEW}.glb").is_file())
            self.assertFalse((site / "thumbs" / f"{NEW}.png").exists())


if __name__ == "__main__":
    unittest.main()
