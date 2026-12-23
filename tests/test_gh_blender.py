"""tools/gh_blender.py with a fake git and gh: what it refuses, how it finds its run and what it does with a failed one."""

import io
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import gh_blender


class Fake:
    """Answers the commands the tool runs; keeps them in `lines`."""

    def __init__(self, head="a" * 40, remote="a" * 40, dirty="", conclusion="success", listed_after=0, no_artifact=False, flaky=None, running=0):
        self.head, self.remote, self.dirty, self.conclusion = head, remote, dirty, conclusion
        self.listed_after, self.no_artifact = listed_after, no_artifact
        self.lines, self.inputs = [], None
        self.flaky, self.running = dict(flaky or {}), running          # {"view": 2}: that gh call fails twice first

    def __call__(self, args, check=True, stdin=None, env=None):
        self.inputs = json.loads(stdin) if stdin else self.inputs
        self.lines.append(args)
        out, code = "", 0
        if args[:2] == ["gh", "run"] and self.flaky.get(args[2], 0) > 0 and "--log-failed" not in args:
            self.flaky[args[2]] -= 1
            return subprocess.CompletedProcess(args, 1, "", "connection reset")
        if args[:2] == ["git", "rev-parse"]:
            out = "my/branch\n" if "--abbrev-ref" in args else self.head + "\n"
        elif args[:2] == ["git", "ls-files"]:
            out = "tools/clip_check.py\0tools/thumbs.js\0"
        elif "status" in args[:3]:
            out = self.dirty
        elif args[:2] == ["git", "ls-remote"]:
            out = f"{self.remote}\trefs/heads/my/branch\n" if self.remote else ""
        elif args[1:3] == ["run", "list"]:
            self.listed_after -= 1
            title = "Blender job other" if self.listed_after >= 0 else "Blender job abc"
            out = json.dumps([{"databaseId": 7, "displayTitle": title, "url": "u"}])
        elif args[1:3] == ["run", "view"]:
            out = "a log line\nthe failure\n" if "--log-failed" in args else json.dumps({"status": "in_progress" if self.running else "completed", "conclusion": self.conclusion})
        elif args[1] == "api":
            out = "" if self.no_artifact == "never" else "blender-job-abc-part-1\nblender-job-abc-part-2\n"
        elif args[1:3] == ["run", "download"]:
            code = int(bool(self.no_artifact))
        return subprocess.CompletedProcess(args, code, out, "")

    def gh(self, *words):
        return [line for line in self.lines if line[:3] == ["gh", *words]]


class Tool(unittest.TestCase):
    def go(self, fake, argv=("tools/clip_check.py",), clock=None):
        out, err = io.StringIO(), io.StringIO()
        with tempfile.TemporaryDirectory() as temp, redirect_stdout(out), redirect_stderr(err):
            code = gh_blender.main(list(argv), run=fake, sleep=lambda s: None, clock=clock or (lambda: 0.0), job_id="abc", root=Path(temp))
        return code, out.getvalue(), err.getvalue()

    def test_dispatches_finds_and_downloads(self):
        fake = Fake(listed_after=2)
        code, out, _ = self.go(fake, ["tools/clip_check.py", "--outputs", "out/x", "--", "a b.glb", "--clips", "Walk"])
        self.assertEqual(code, 0)
        dispatch = fake.gh("workflow", "run")[0]
        self.assertIn("--json", dispatch)
        self.assertEqual((fake.inputs["args"], fake.inputs["outputs"], fake.inputs["id"]), ("'a b.glb' --clips Walk", "out/x", "abc"))
        self.assertEqual(dispatch[dispatch.index("--ref") + 1], "my/branch")
        self.assertEqual(len(fake.gh("run", "list")), 3)
        self.assertIn("blender-job-abc-part-1", fake.gh("run", "download")[0])
        self.assertIn("run 7 on my/branch", out)

    def test_refuses_a_script_that_is_not_committed(self):
        for script in ("tools/nothing.py", "tools/thumbs.js", "../x.py"):
            fake = Fake()
            code, _, err = self.go(fake, [script])
            self.assertEqual(code, 2, err)
            self.assertEqual(fake.gh("workflow", "run"), [])

    def test_refuses_what_the_runner_would_not_see(self):
        for fake in (Fake(remote=""), Fake(remote="b" * 40), Fake(dirty=" M tools/clip_check.py\0")):
            code, _, err = self.go(fake)
            self.assertEqual(code, 2, err)
            self.assertEqual(fake.gh("workflow", "run"), [])

    def test_a_failed_run_shows_the_log(self):
        fake = Fake(conclusion="failure")
        code, out, _ = self.go(fake)
        self.assertEqual(code, 1)
        self.assertIn("the failure", out)
        self.assertEqual(len(fake.gh("run", "download")), 1)

    def test_a_blip_is_tried_again(self):
        fake = Fake(flaky={"list": 3, "view": 3, "download": 3})
        code, _, err = self.go(fake)
        self.assertEqual(code, 0, err)
        self.assertEqual(len(fake.gh("run", "download")), 4)

    def test_giving_up_says_how_to_get_the_files(self):
        for call in ("list", "view"):
            code, _, err = self.go(Fake(flaky={call: 4}))
            self.assertEqual(code, 2, call)
            self.assertIn("--name blender-job-abc-part-1 --dir out/gh/abc", err)
        self.assertIn("The run: u", err)

    def test_the_wait_has_an_end(self):
        ticks = iter(range(0, 100_000, 600))
        code, _, err = self.go(Fake(running=1), clock=lambda: next(ticks))
        self.assertEqual(code, 2)
        self.assertIn("has not finished after 45 minutes", err)

    def test_parts_download_apart(self):
        fake = Fake(no_artifact=True)
        code, out, _ = self.go(fake, ["tools/clip_check.py", "--parts", "2"])
        self.assertEqual(code, 1)
        self.assertEqual(len(fake.gh("run", "download")), 8)                    # two parts, four tries each
        self.assertIn("gh run download 7 --name blender-job-abc-part-2 --dir out/gh/abc/part-2", out)

    def test_no_tries_for_an_artifact_the_run_never_made(self):
        fake = Fake(conclusion="failure", no_artifact="never")
        code, out, _ = self.go(fake)
        self.assertEqual(code, 1)
        self.assertEqual(fake.gh("run", "download"), [])
        self.assertIn("The run made no blender-job-abc-part-1", out)

    def test_a_run_that_never_shows(self):
        ticks = iter(range(0, 10_000, 100))
        code, _, err = self.go(Fake(listed_after=99), clock=lambda: next(ticks))
        self.assertEqual(code, 2)
        self.assertIn("did not show up", err)


if __name__ == "__main__":
    unittest.main()
