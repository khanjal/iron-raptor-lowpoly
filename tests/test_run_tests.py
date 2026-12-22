"""tools/run_tests.py: it runs every module and never calls a failure, a broken import or an empty module a pass."""
import contextlib
import io
import os
import tempfile
import unittest
from unittest import mock

from tests import inworkers
from tools import run_tests

HEAD = "import unittest\n\n\nclass T(unittest.TestCase):\n"
PASSES = HEAD + "    def test_a(self):\n        self.assertTrue(True)\n"
FAILS = HEAD + "    def test_a(self):\n        self.fail('on purpose \u00d7 \u2014')\n"
HANGS = "import time\n" + HEAD + "    def test_a(self):\n        time.sleep(60)\n"
SKIPS = PASSES + "\n    @unittest.skip('no tool')\n    def test_b(self):\n        pass\n"


class RunTests(unittest.TestCase):
    def run_with(self, files, timeout=60):
        with tempfile.TemporaryDirectory() as root:
            os.mkdir(os.path.join(root, "tests"))
            for name, text in {"__init__.py": "", **files}.items():
                with open(os.path.join(root, "tests", name), "w", encoding="utf-8") as handle:
                    handle.write(text)
            printed = io.StringIO()
            with contextlib.redirect_stdout(printed):
                code = run_tests.run_all(2, timeout, root)
            return code, printed.getvalue()

    def test_all_pass_and_skips_are_counted(self):
        code, printed = self.run_with({"test_one.py": PASSES, "test_two.py": SKIPS})
        self.assertEqual(code, 0, printed)
        self.assertIn("2 of 2 modules ok, 3 tests, 1 skipped", printed)
        self.assertIn("no tool", printed)

    def test_one_failure_fails_the_run_and_is_shown(self):
        code, printed = self.run_with({"test_one.py": PASSES, "test_two.py": FAILS})
        self.assertEqual(code, 1)
        self.assertIn("on purpose \u00d7 \u2014", printed)
        self.assertIn("Failed: test_two", printed)

    def test_a_broken_import_fails(self):
        self.assertEqual(self.run_with({"test_one.py": "import no_such_module_here\n"})[0], 1)

    def test_a_module_without_tests_fails(self):
        self.assertEqual(self.run_with({"test_one.py": "x = 1\n"})[0], 1)

    def test_a_module_that_hangs_is_stopped_and_fails(self):
        code, printed = self.run_with({"test_one.py": HANGS}, timeout=2)
        self.assertEqual(code, 1)
        self.assertIn("stopped after 2 seconds", printed)

    def test_no_modules_fails(self):
        self.assertEqual(self.run_with({})[0], 1)

    def test_every_test_file_is_run(self):
        folder = os.path.join(run_tests.ROOT, "tests")
        found = [name[:-3] for _, _, names in os.walk(folder) for name in names if name.startswith("test") and name.endswith(".py")]
        self.assertEqual(sorted(found), sorted(run_tests.modules(folder)))
        self.assertLessEqual(set(run_tests.SLOW), set(run_tests.modules(folder)))

    def test_a_persons_computer_is_not_filled_up(self):
        """GitHub gives every core; elsewhere a few processes must do, unless somebody asks for more."""
        with mock.patch("os.cpu_count", return_value=32):
            self.assertEqual((3, 4), (run_tests.at_a_time({}), inworkers.workers({})))
            self.assertEqual((32, 16), (run_tests.at_a_time({"GITHUB_ACTIONS": "true"}), inworkers.workers({"GITHUB_ACTIONS": "true"})))
            self.assertEqual(7, inworkers.workers({"LOWPOLY_WORKERS": "7"}))
            self.assertEqual(4, inworkers.workers({"LOWPOLY_WORKERS": "0"}))
        with mock.patch("os.cpu_count", return_value=2):
            self.assertEqual((2, 2), (run_tests.at_a_time({}), inworkers.workers({})))


if __name__ == "__main__":
    unittest.main()
