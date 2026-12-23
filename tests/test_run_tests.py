"""tools/run_tests.py: it runs every module and never calls a failure, a broken import or an empty module a pass."""
import argparse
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
    def run_with(self, files, timeout=60, part=(1, 1)):
        with tempfile.TemporaryDirectory() as root:
            os.mkdir(os.path.join(root, "tests"))
            for name, text in {"__init__.py": "", **files}.items():
                with open(os.path.join(root, "tests", name), "w", encoding="utf-8") as handle:
                    handle.write(text)
            printed = io.StringIO()
            with contextlib.redirect_stdout(printed):
                code = run_tests.run_all(2, timeout, root, part)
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
        self.assertLessEqual(set(run_tests.SECONDS), set(run_tests.modules(folder)))

    def test_the_parts_cover_every_module_once(self):
        names = run_tests.modules(os.path.join(run_tests.ROOT, "tests"))
        for count in range(1, 7):
            parts = [run_tests.share(names, index, count) for index in range(1, count + 1)]
            self.assertEqual(sorted(name for part in parts for name in part), sorted(names), count)
            self.assertEqual(parts, [run_tests.share(names[::-1], index, count) for index in range(1, count + 1)])
            loads = [sum(map(run_tests.seconds_for, part)) for part in parts]
            self.assertLessEqual(max(loads) - min(loads), max(map(run_tests.seconds_for, names)), loads)

    def test_a_part_runs_only_its_share(self):
        files = {"test_one.py": PASSES, "test_two.py": FAILS}
        first, printed = self.run_with(files, part=(1, 2))
        self.assertEqual(first, 0, printed)
        self.assertIn("1 of 1 modules ok", printed)
        self.assertEqual(self.run_with(files, part=(2, 2))[0], 1)

    def test_the_part_argument(self):
        self.assertEqual(run_tests.part_of("2/4"), (2, 4))
        for wrong in ("0/4", "5/4", "2", "a/b", "1/0"):
            with self.assertRaises(argparse.ArgumentTypeError, msg=wrong):
                run_tests.part_of(wrong)

    def test_a_persons_computer_is_not_filled_up(self):
        """GitHub gives every core; elsewhere a few processes must do, unless somebody asks for more."""
        with mock.patch("os.cpu_count", return_value=32):
            self.assertEqual((run_tests.at_a_time({}), inworkers.workers({})), (3, 4))
            self.assertEqual((run_tests.at_a_time({"GITHUB_ACTIONS": "true"}), inworkers.workers({"GITHUB_ACTIONS": "true"})), (32, 16))
            self.assertEqual(inworkers.workers({"LOWPOLY_WORKERS": "7"}), 7)
            self.assertEqual(inworkers.workers({"LOWPOLY_WORKERS": "0"}), 4)
        with mock.patch("os.cpu_count", return_value=2):
            self.assertEqual((run_tests.at_a_time({}), inworkers.workers({})), (2, 2))


if __name__ == "__main__":
    unittest.main()
