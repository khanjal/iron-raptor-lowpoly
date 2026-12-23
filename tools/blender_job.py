"""The runner side of the "Blender job" workflow (.github/workflows/blender-job.yml): check what was asked, run one committed script, collect what it wrote.

    python tools/blender_job.py plan     read JOB_SCRIPT, JOB_ARGS, JOB_OUTPUTS, JOB_PARTS and JOB_ID, refuse a bad one, write parts=[1, ..] to GITHUB_OUTPUT
    python tools/blender_job.py run      run the script with PART=i/N (from JOB_PART and JOB_PARTS) and copy the files it wrote into JOB_STAGE

Everything comes in through the environment, never through a shell line. The script is a tracked .py under art/scripts, tools, tests or out (a tests/test_*.py runs
with unittest, so that a module without a __main__ does not pass by doing nothing); JOB_ARGS is split as a shell would split it, without one. JOB_OUTPUTS are
folders inside the repository: the files under them that the run made or wrote again are copied to JOB_STAGE with their paths, with the log. Standard library only.
"""

import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import threading
import time
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
SCRIPT_FOLDERS = ("art/scripts", "tools", "tests", "out")        # out/ is ignored: only a jobs/ branch (gh_blender.py --with) has a tracked file there
MAX_PARTS = 8
LOG = "blender-job.log"
LIMIT_SECONDS = 27 * 60          # the workflow stops a job at 30 minutes and keeps nothing of it: the script is stopped first
STOPPED = 124                    # the exit code of a script stopped for that


class Refused(ValueError):
    """An input the job will not run with."""


def repo_path(value, root=ROOT):
    """`value` as a clean path relative to the repository (forward slashes); Refused when it is absolute, has `..` or a backslash, or leads outside."""
    path = PurePosixPath(value)
    if not value or "\\" in value or ":" in value or path.is_absolute() or ".." in path.parts or not path.parts:
        raise Refused(f"not a path inside the repository: {value!r}")
    if path.parts[0] == ".git" or not (Path(root) / path).resolve().is_relative_to(Path(root).resolve()):
        raise Refused(f"not a path inside the repository: {value!r}")
    return path.as_posix()


def check_script(value, root=ROOT):
    """The script's path; Refused unless it is a .py under one of SCRIPT_FOLDERS that git tracks."""
    path = repo_path(value, root)
    if not path.endswith(".py") or not any(path.startswith(folder + "/") for folder in SCRIPT_FOLDERS):
        raise Refused(f"the script must be a .py under {', '.join(SCRIPT_FOLDERS)}: {value!r}")
    listing = subprocess.run(["git", "ls-files", "-z", "--", *SCRIPT_FOLDERS], cwd=root, capture_output=True, text=True, check=True).stdout   # nothing typed goes to git
    if path not in listing.split("\0") or (Path(root) / path).is_symlink():
        raise Refused(f"not a file git tracks: {value!r}")
    return path


def check_outputs(value, root=ROOT):
    """The output folders named in `value` (spaces, commas or new lines between them)."""
    return [repo_path(item, root) for item in re.split(r"[\s,]+", value.strip()) if item]


def check_parts(value):
    if not re.fullmatch(r"[1-9]", value or "1") or int(value or "1") > MAX_PARTS:
        raise Refused(f"parts must be 1 to {MAX_PARTS}: {value!r}")
    return int(value or "1")


def check_id(value):
    """The id goes into an artifact name."""
    if not re.fullmatch(r"[A-Za-z0-9_-]{0,64}", value):
        raise Refused(f"the id may hold letters, digits, - and _ only: {value!r}")
    return value


def command(script, args):
    """The command line that runs the script with `args` (one string)."""
    path = PurePosixPath(script)
    words = shlex.split(args)
    if path.parts[0] == "tests" and path.name.startswith("test_"):
        return [sys.executable, "-u", "-m", "unittest", "-v", ".".join(path.with_suffix("").parts), *words]
    return [sys.executable, "-u", script, *words]


def snapshot(folders, root=ROOT):
    """{path relative to the repository: (modified, size)} of the files under the folders."""
    found = {}
    for folder in folders:
        for path in (Path(root) / folder).rglob("*"):
            if path.is_file() and not path.is_symlink() and "__pycache__" not in path.parts:
                stat = path.stat()
                found[path.relative_to(root).as_posix()] = (stat.st_mtime_ns, stat.st_size)
    return found


def collect(before, folders, stage, root=ROOT):
    """Copy the files under the folders that are new or written again since `before` into `stage`; returns their paths."""
    made = sorted(path for path, state in snapshot(folders, root).items() if before.get(path) != state)
    for path in made:
        target = Path(stage) / path
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(Path(root) / path, target)
    return made


def plan(env, root=ROOT):
    """Refuse bad inputs; returns the list of part numbers."""
    check_script(env.get("JOB_SCRIPT", ""), root)
    check_outputs(env.get("JOB_OUTPUTS", ""), root)
    shlex.split(env.get("JOB_ARGS", ""))
    check_id(env.get("JOB_ID", ""))
    return list(range(1, check_parts(env.get("JOB_PARTS", "")) + 1))


def stop(job):
    """Stop the script, and on the runner whatever it started (they hold its output open)."""
    if hasattr(os, "killpg"):
        os.killpg(job.pid, signal.SIGKILL)
    else:
        job.kill()


def run(env, root=ROOT):
    """Run the script, print its output as it comes and keep it in the stage folder's log, collect its files; returns its exit code."""
    script = check_script(env.get("JOB_SCRIPT", ""), root)
    folders = check_outputs(env.get("JOB_OUTPUTS", ""), root)
    part = f"{check_parts(env.get('JOB_PART', ''))}/{check_parts(env.get('JOB_PARTS', ''))}"
    line = command(script, env.get("JOB_ARGS", ""))
    stage = Path(env["JOB_STAGE"])
    stage.mkdir(parents=True, exist_ok=True)
    for folder in folders:
        (Path(root) / folder).mkdir(parents=True, exist_ok=True)         # a script may write into one without making it
    before = snapshot(folders, root)
    start = time.monotonic()
    child = {**env, "PART": part, "PYTHONUNBUFFERED": "1"}
    late = threading.Event()
    with open(stage / LOG, "wb") as log, subprocess.Popen(line, cwd=root, env=child, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                                          start_new_session=True) as job:          # a group of its own, to be stopped whole
        timer = threading.Timer(LIMIT_SECONDS, lambda: (late.set(), stop(job)))
        timer.start()
        try:
            for chunk in job.stdout:
                sys.stdout.buffer.write(chunk)
                sys.stdout.flush()
                log.write(chunk)
            code = job.wait()
        finally:
            timer.cancel()
        if late.is_set():
            code = STOPPED
            said = f"error: the script was stopped after {LIMIT_SECONDS // 60} minutes; the files it had written are collected, some may be unfinished\n"
            sys.stdout.buffer.write(said.encode())
            log.write(said.encode())
    seconds = time.monotonic() - start
    made = collect(before, folders, stage, root)
    size = sum((stage / path).stat().st_size for path in made)
    summary = f"{script} (part {part}): exit code {code} after {seconds:.0f} s, {len(made)} files collected ({size / 1024:.0f} KiB)"
    print(summary)
    if env.get("GITHUB_STEP_SUMMARY"):
        with open(env["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as out:
            out.write(summary + "\n")
    return code


def main(argv, env=os.environ):
    try:
        if argv == ["plan"]:
            parts = plan(env)
            with open(env["GITHUB_OUTPUT"], "a", encoding="utf-8") as out:
                out.write(f"parts={json.dumps(parts)}\n")
            return 0
        if argv == ["run"]:
            return run(dict(env))
    except ValueError as problem:                      # Refused, or a quote left open in JOB_ARGS
        print(f"refused: {problem}", file=sys.stderr)
        return 2
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
