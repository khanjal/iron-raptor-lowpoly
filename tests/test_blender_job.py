"""The runner side of the Blender job workflow (tools/blender_job.py) and the workflow's own rules."""

import io
import os
import re
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import blender_job


class Inputs(unittest.TestCase):
    def test_tracked_scripts_pass(self):
        for script in ("tools/clip_check.py", "art/scripts/common.py", "tests/test_manifest.py"):
            self.assertEqual(blender_job.check_script(script), script)

    def test_refused_scripts(self):
        for script in ("", "README.md", "art/README.md", "site/thumbs.py", "tools/nothing_here.py", "tools/../tools/clip_check.py", "/etc/passwd.py",
                       "C:/x.py", "tools\\clip_check.py", "tools/*.py", "..", "tools"):
            with self.assertRaises(blender_job.Refused, msg=script):
                blender_job.check_script(script)

    def test_outputs(self):
        self.assertEqual(blender_job.check_outputs("site/models, out/meta\nout/x"), ["site/models", "out/meta", "out/x"])
        self.assertEqual(blender_job.check_outputs(""), [])
        for value in (".", "..", "../x", "/tmp", "out/../..", ".git", ".git/hooks"):
            with self.assertRaises(blender_job.Refused, msg=value):
                blender_job.check_outputs(value)

    def test_parts_and_id(self):
        self.assertEqual(blender_job.check_parts(""), 1)
        self.assertEqual(blender_job.check_parts("8"), 8)
        for value in ("0", "9", "10", "two", "1;x"):
            with self.assertRaises(blender_job.Refused):
                blender_job.check_parts(value)
        with self.assertRaises(blender_job.Refused):
            blender_job.check_id("a b")

    def test_a_test_module_runs_with_unittest(self):
        self.assertEqual(blender_job.command("tests/test_manifest.py", "")[2:], ["-m", "unittest", "-v", "tests.test_manifest"])
        self.assertEqual(blender_job.command("tools/clip_check.py", "a.glb --clips 'Walk'")[2:], ["tools/clip_check.py", "a.glb", "--clips", "Walk"])

    def test_plan_lists_the_parts(self):
        self.assertEqual(blender_job.plan({"JOB_SCRIPT": "tools/clip_check.py", "JOB_PARTS": "3"}), [1, 2, 3])

    def test_bad_input_exits_2(self):
        with redirect_stderr(io.StringIO()):
            self.assertEqual(blender_job.main(["plan"], {"JOB_SCRIPT": "README.md"}), 2)


class Running(unittest.TestCase):
    def job(self, body, outputs="out"):
        """Run `body` as a script of a throwaway repository root; returns (exit code, the stage's files, the log)."""
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp, "repo")
            (root / "tools").mkdir(parents=True)
            (root / "out").mkdir()
            (root / "out" / "old.txt").write_text("old")
            os.utime(root / "out" / "old.txt", (1_000_000_000, 1_000_000_000))       # so that writing it again shows
            (root / "tools" / "job.py").write_text(body)
            stage = Path(temp, "stage")
            env = {"JOB_SCRIPT": "tools/job.py", "JOB_OUTPUTS": outputs, "JOB_STAGE": str(stage), "JOB_PART": "2", "JOB_PARTS": "3",
                   "SYSTEMROOT": "C:\\Windows"}
            out = io.TextIOWrapper(io.BytesIO(), encoding="utf-8")
            with mock.patch.object(blender_job, "check_script", lambda value, root: value), mock.patch.object(sys, "stdout", out):
                code = blender_job.run(env, root)
            files = sorted(p.relative_to(stage).as_posix() for p in stage.rglob("*") if p.is_file())
            return code, files, (stage / blender_job.LOG).read_text()

    def test_keeps_what_the_script_wrote(self):
        code, files, log = self.job("import os\nopen('out/new.txt', 'w').write('x')\nprint('PART', os.environ['PART'])\n")
        self.assertEqual(code, 0)
        self.assertEqual(files, [blender_job.LOG, "out/new.txt"])
        self.assertIn("PART 2/3", log)

    def test_a_file_written_again_is_collected(self):
        code, files, _ = self.job("open('out/old.txt', 'w').write('old')\n")
        self.assertEqual(code, 0)
        self.assertEqual(files, [blender_job.LOG, "out/old.txt"])

    def test_a_script_past_the_limit_is_stopped_and_its_files_kept(self):
        body = "import time\nopen('out/half.txt', 'w').write('x')\nprint('started', flush=True)\ntime.sleep(60)\n"
        with mock.patch.object(blender_job, "LIMIT_SECONDS", 5):
            code, files, log = self.job(body)
        self.assertEqual(code, blender_job.STOPPED)
        self.assertIn("out/half.txt", files)
        self.assertIn("was stopped after", log)

    def test_an_output_folder_is_there_before_the_script(self):
        code, files, _ = self.job("open('made/up/a.txt', 'w').write('x')\n", outputs="made/up")
        self.assertEqual(code, 0)
        self.assertIn("made/up/a.txt", files)

    def test_the_scripts_failure_is_the_jobs(self):
        code, files, log = self.job("raise SystemExit(3)\n")
        self.assertEqual(code, 3)
        self.assertEqual(files, [blender_job.LOG])


class Workflow(unittest.TestCase):
    text = (ROOT / ".github" / "workflows" / "blender-job.yml").read_text(encoding="utf-8")

    def test_dispatch_only_and_read_only(self):
        on = self.text.split("\non:\n")[1].split("\npermissions:\n")[0]
        self.assertEqual(re.findall(r"^  (\w+):", on, re.M), ["workflow_dispatch"])
        self.assertIn("permissions:\n  contents: read\n", self.text)
        self.assertNotIn("${{ secrets", self.text)

    def test_actions_are_pinned(self):
        for use in re.findall(r"uses: (\S+)", self.text):
            self.assertRegex(use, r"@[0-9a-f]{40}$")

    def test_no_input_in_a_shell_line(self):
        for block in re.findall(r"^( +)run: (.*(?:\n\1  .*)*)", self.text, re.M):
            self.assertNotIn("${{", block[1])


if __name__ == "__main__":
    unittest.main()
