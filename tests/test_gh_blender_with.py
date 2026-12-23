"""tools/gh_blender.py --with: what it refuses to publish, and the commit it pushes, with a real git repository and remote and a fake gh."""

import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import gh_blender
import publish_check

QUIET = {**os.environ, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_AUTHOR_NAME": "t", "GIT_COMMITTER_NAME": "t",
         "GIT_AUTHOR_EMAIL": "t", "GIT_COMMITTER_EMAIL": "t"}
# put together here, so that this file holds nothing that reads as private
PRIVATE = {
    "a drive path": "D" + ":/work/x.glb",
    "a network folder": "\\\\" + "server\\share",
    "a private network address": "host = '192." + "168.7.9'",
    "a Users folder": "/c/" + "Users/someone/x",
    "a home folder": "open('~" + "/x')",
    "a home folder variable": "%USER" + "PROFILE%",
    "an email address": "someone" + "@" + "example.com",
    "a GitHub token": "ghp" + "_" + "a1" * 18,
    "an API key": "sk" + "-" + "a1" * 12,
    "a private key": "-----BEGIN " + "RSA PRIVATE KEY-----",
    "a signed token": "eyJ" + "a" * 12 + "." + "b" * 12 + ".c",
    "a bearer token": "Bear" + "er " + "a1" * 12,
    "a password or secret": "api_" + "key = '" + "a1" * 6 + "'",
}


class Scan(unittest.TestCase):
    def test_each_kind_is_found_on_its_line(self):
        for what, line in PRIVATE.items():
            self.assertIn((2, what), publish_check.findings(f"import bpy\n{line}\n", user=""), line)

    def test_a_password_without_quotes(self):
        self.assertIn((1, "a password or secret"), publish_check.findings("login?pass" + "word=hunter22x", user=""))

    def test_ordinary_scripts_pass(self):
        text = ('ROOT = Path(__file__).resolve().parents[1]\nurl = "https://github.com/khanjal/x"\nprint(f"{name}: {value:.2f}\\n")\n'
                "@dataclass\nm = a @ b.T\nhalf = n // 2\nversion = '10.2.1'\ncheck(password=ask())\nbones = ['upperarm_l', 'token']\nfor i in verts[1:]: pass\n")
        self.assertEqual(publish_check.findings(text, user="sam"), [])

    def test_the_user_name_as_a_word(self):
        self.assertEqual(publish_check.findings("# for Sam_", user="sam"), [(1, "this computer's user name")])
        self.assertEqual(publish_check.findings("sample", user="sam"), [])


class With(unittest.TestCase):
    """A repository with a pushed branch; `gh` is faked, git is real."""

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root, self.remote = Path(temp.name, "repo"), Path(temp.name, "remote.git")
        self.git("init", "-q", "--bare", str(self.remote), cwd=temp.name)
        self.git("init", "-q", "-b", "work", str(self.root), cwd=temp.name)
        for path, text in ((".gitignore", "/out/\n"), ("tools/a.py", "print('a')\n"), ("out/try.py", "print('try')\n")):
            (self.root / path).parent.mkdir(parents=True, exist_ok=True)
            (self.root / path).write_bytes(text.encode())
        self.git("add", ".gitignore", "tools")
        self.git("commit", "-qm", "one")
        self.git("remote", "add", "origin", str(self.remote))
        self.git("push", "-q", "origin", "work")
        self.seen, self.conclusion, self.break_dispatch = {}, "success", False

    def git(self, *args, cwd=None):
        return subprocess.run(["git", *args], cwd=cwd or self.root, env=QUIET, capture_output=True, check=True).stdout.decode()

    def run_line(self, args, check=True, stdin=None, env=None):
        if args[0] == "gh":
            out, code = "", 0
            if args[1:3] == ["workflow", "run"]:
                ref = args[args.index("--ref") + 1]
                self.seen = {"ref": ref, "files": self.git("ls-tree", "-r", "--name-only", ref, cwd=self.remote).split(), "inputs": json.loads(stdin)}
                if self.break_dispatch:
                    raise gh_blender.Failed("no dispatch")
            elif args[1:3] == ["run", "list"]:
                out = json.dumps([{"databaseId": 1, "displayTitle": "Blender job abc", "url": "u"}])
            elif args[1] == "api":
                out = "blender-job-abc-part-1\n"
            elif args[1:3] == ["run", "view"]:
                out = json.dumps({"status": "completed", "conclusion": self.conclusion})
            return subprocess.CompletedProcess(args, code, out, "")
        data = stdin.encode() if isinstance(stdin, str) else stdin
        done = subprocess.run(args, cwd=self.root, env={**(env or {}), **QUIET}, input=data, capture_output=True)
        if check and done.returncode:
            raise gh_blender.Failed(done.stderr.decode())
        return subprocess.CompletedProcess(args, done.returncode, done.stdout.decode(), done.stderr.decode())

    def go(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = gh_blender.main(list(argv), run=self.run_line, sleep=lambda s: None, job_id="abc", root=self.root)
        return code, out.getvalue(), err.getvalue()

    def state(self):
        return (self.git("rev-parse", "HEAD"), self.git("status", "--porcelain"), (self.root / ".git" / "index").read_bytes(),
                self.git("for-each-ref", "--format=%(refname)", cwd=self.remote).split())

    def test_pushes_the_head_plus_the_files_and_removes_the_branch(self):
        before = self.state()
        code, _, err = self.go("out/try.py", "--with", "out/try.py")
        self.assertEqual(code, 0, err)
        self.assertEqual(self.seen["ref"], "jobs/abc")
        self.assertEqual(self.seen["files"], [".gitignore", "out/try.py", "tools/a.py"])
        self.assertEqual(self.seen["inputs"]["script"], "out/try.py")
        self.assertEqual(self.state(), before)

    def test_an_uncommitted_change_goes_along_when_named(self):
        (self.root / "tools" / "a.py").write_bytes(b"print('changed')\r\n")
        self.assertEqual(self.go("tools/a.py")[0], 2)
        code, _, err = self.go("tools/a.py", "--with", "tools/a.py")
        self.assertEqual(code, 0, err)

    def test_the_branch_goes_after_a_failure_too(self):
        for setup in ({"conclusion": "failure"}, {"break_dispatch": True}):
            self.__dict__.update(setup)
            before = self.state()
            self.assertNotEqual(self.go("out/try.py", "--with", "out/try.py")[0], 0)
            self.assertEqual(self.state(), before)

    def test_says_so_when_the_branch_may_still_be_there(self):
        for answer, warned in ((SimpleNamespace(returncode=128, stdout="", stderr="no network"), True),
                               (SimpleNamespace(returncode=0, stdout="", stderr=""), False)):
            err = io.StringIO()
            with redirect_stderr(err):
                gh_blender.delete_branch(lambda args, check=True, answer=answer: answer if "ls-remote" in args else SimpleNamespace(returncode=1, stdout="", stderr="no"),
                                         "jobs/abc", lambda s: None)
            self.assertEqual("--delete jobs/abc" in err.getvalue(), warned)

    def test_refuses_to_publish(self):
        (self.root / "out" / "bad.py").write_text("x = 1\np = '" + PRIVATE["a drive path"] + "'\n")
        (self.root / "out" / "a.bin").write_bytes(b"\0")
        (self.root / ".github").mkdir()
        (self.root / ".github" / "w.json").write_text("{}")
        for argv, said in ((["out/bad.py", "--with", "out/bad.py"], "out/bad.py line 2: a drive path"),
                           (["tools/a.py", "--with", "out/a.bin"], "--with takes"),
                           (["tools/a.py", "--with", ".github/w.json"], "--with takes"),
                           (["tools/a.py", "--with", "../x.py"], "not a path inside"),
                           (["tools/a.py", "--", PRIVATE["an email address"]], "the arguments line 1")):
            before = self.state()
            code, _, err = self.go(*argv)
            self.assertEqual((code, self.seen), (2, {}), err)
            self.assertIn(said, err)
            self.assertNotIn("work/x.glb", err)
            self.assertEqual(self.state(), before)


class NoPushStartsAWorkflow(unittest.TestCase):
    def test_no_workflow_runs_on_a_jobs_branch(self):
        for path in (ROOT / ".github" / "workflows").glob("*.yml"):
            on = path.read_text(encoding="utf-8").split("\non:\n")[1].split("\npermissions:\n")[0].split("\nconcurrency:\n")[0]
            self.assertNotRegex(on, r"(?m)^  (create|delete):", path.name)
            if "\n  push:\n" in "\n" + on:
                push = ("\n" + on).split("\n  push:\n")[1]
                self.assertRegex(push, r'\A    (branches: \[main\]|tags: \["v\*"\])\n', path.name)


if __name__ == "__main__":
    unittest.main()
