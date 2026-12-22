"""Everything the scripts write goes to an absolute path: Blender reads a relative one from the top of the drive (C:\\out)."""
import re
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "art" / "scripts"


class OutputPaths(unittest.TestCase):
    def test_the_output_folders_are_absolute(self):
        source = (SCRIPTS / "common.py").read_text(encoding="utf-8")
        for name in ("out_dir", "glb_dir"):
            body = source.split(f"def {name}():")[1].split("\ndef ")[0]
            self.assertIn("Path(v).absolute()", body, name)

    def test_every_render_path_is_absolute(self):
        for script in SCRIPTS.glob("*.py"):
            for value in re.findall(r"render\.filepath = (.+)", script.read_text(encoding="utf-8")):
                self.assertRegex(value, r'\.absolute\(\)|\.resolve\(\)|^keep\[', f"{script.name}: {value}")


if __name__ == "__main__":
    unittest.main()
