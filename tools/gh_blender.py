"""Run one committed script on a GitHub runner with Blender's Python and fetch the files it wrote (the "Blender job" workflow).

    python tools/gh_blender.py tools/build_site_assets.py --outputs site/models out/meta -- --groups bld_shed
    python tools/gh_blender.py tools/clip_check.py -- site/models/GP_Farmer_01.glb
    python tools/gh_blender.py art/scripts/film_strip.py --outputs out/film --graphics -- site/models/GT_Bucket_01.glb out/film

What follows `--` goes to the script. --outputs: folders whose new or rewritten files come back. --parts N (1 to 8) runs it N times side by side with PART=i/N
in its environment. --graphics installs a software OpenGL first (Workbench pictures). The branch must be pushed and the checkout must be what was pushed. It
waits, prints the end of the log when the job failed, and downloads into out/gh/<id>/ (one folder per part when there is more than one). Needs gh, signed in.
"""

import argparse
import json
import shlex
import subprocess
import sys
import time
import uuid
from pathlib import Path

import blender_job

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = "blender-job.yml"
FIND_SECONDS = 120                  # how long GitHub may take to list a dispatched run
POLL_SECONDS = 15
TAIL_LINES = 40


class Failed(RuntimeError):
    """Something that stops the tool, with a message for the person."""


def call(args, check=True, stdin=None):
    """Run a command in the repository, with `stdin` as its input; returns the finished process."""
    done = subprocess.run(args, cwd=ROOT, input=stdin, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and done.returncode:
        raise Failed(f"{' '.join(args[:3])} failed: {done.stderr.strip() or done.stdout.strip()}")
    return done


def pushed_head(run):
    """(branch, commit) of the checkout, when the branch on GitHub is at that commit and no tracked file differs from it."""
    branch = run(["git", "rev-parse", "--abbrev-ref", "HEAD"]).stdout.strip()
    if branch == "HEAD":
        raise Failed("not on a branch")
    head = run(["git", "rev-parse", "HEAD"]).stdout.strip()
    if run(["git", "status", "--porcelain", "--untracked-files=no"]).stdout.strip():
        raise Failed("there are uncommitted changes: the runner would not see them")
    listed = run(["git", "ls-remote", "origin", f"refs/heads/{branch}"]).stdout.split()
    if not listed:
        raise Failed(f"the branch {branch} is not pushed")
    if listed[0] != head:
        raise Failed(f"the pushed {branch} is at {listed[0][:8]}, this checkout at {head[:8]}: push (or pull) first")
    return branch, head


def tracked_script(run, asked):
    """The committed script `asked` names, as git spells it (the runner checks it again)."""
    wanted = asked.replace("\\", "/")
    listing = run(["git", "ls-files", "-z", "--", *blender_job.SCRIPT_FOLDERS]).stdout.split("\0")
    for path in listing:
        if path == wanted and path.endswith(".py"):
            return path
    raise Failed(f"not a committed .py under {', '.join(blender_job.SCRIPT_FOLDERS)}: {asked}")


def find_run(run, branch, job_id, sleep, clock):
    """The number of the run whose name carries job_id."""
    end = clock() + FIND_SECONDS
    while True:
        listed = json.loads(run(["gh", "run", "list", "--workflow", WORKFLOW, "--branch", branch, "--event", "workflow_dispatch",
                                 "--limit", "30", "--json", "databaseId,displayTitle,url"]).stdout)
        for item in listed:
            if item["displayTitle"] == f"Blender job {job_id}":
                return item["databaseId"], item["url"]
        if clock() >= end:
            raise Failed(f"the run with id {job_id} did not show up in {FIND_SECONDS} s (see Actions > Blender job)")
        sleep(3)


def wait(run, number, sleep):
    """The conclusion of the run, once it has one."""
    while True:
        state = json.loads(run(["gh", "run", "view", str(number), "--json", "status,conclusion"]).stdout)
        if state["status"] == "completed":
            return state["conclusion"]
        sleep(POLL_SECONDS)


def download(run, number, job_id, parts, dest):
    """Fetch each part's artifact; returns the names that could not be had."""
    missing = []
    for part in range(1, parts + 1):
        name = f"blender-job-{job_id}-part-{part}"
        folder = dest if parts == 1 else dest / f"part-{part}"
        if run(["gh", "run", "download", str(number), "--name", name, "--dir", str(folder)], check=False).returncode:
            missing.append(name)
    return missing


def parse(argv):
    """The options; everything after the first `--` belongs to the script."""
    cut = argv.index("--") if "--" in argv else len(argv)
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("script")
    ap.add_argument("--outputs", nargs="+", default=[])
    ap.add_argument("--parts", type=int, default=1)
    ap.add_argument("--graphics", action="store_true")
    options = ap.parse_args(argv[:cut])
    options.args = argv[cut + 1:]
    return options


def main(argv, run=call, sleep=time.sleep, clock=time.monotonic, job_id=None, root=ROOT):
    options = parse(argv)
    job_id = job_id or uuid.uuid4().hex[:12]
    try:
        script = tracked_script(run, options.script)
        outputs = blender_job.check_outputs(" ".join(options.outputs).replace("\\", "/"), root)
        parts = blender_job.check_parts(str(options.parts))
        branch, head = pushed_head(run)
        fields = {"script": script, "args": " ".join(map(shlex.quote, options.args)), "outputs": " ".join(outputs), "parts": str(parts),
                  "graphics": "true" if options.graphics else "false", "id": job_id}
        run(["gh", "workflow", "run", WORKFLOW, "--ref", branch, "--json"], stdin=json.dumps(fields))       # nothing typed goes on a command line
        number, url = find_run(run, branch, job_id, sleep, clock)
        print(f"run {number} on {branch} at {head[:8]}: {url}", flush=True)
        conclusion = wait(run, number, sleep)
        if conclusion != "success":
            log = run(["gh", "run", "view", str(number), "--log-failed"], check=False).stdout
            print("\n".join(log.splitlines()[-TAIL_LINES:]))
        dest = Path(root) / "out" / "gh" / job_id
        missing = download(run, number, job_id, parts, dest)
        print(f"{conclusion}: files in {dest}" + (f" (not to be had: {', '.join(missing)})" if missing else ""))
        return 0 if conclusion == "success" and not missing else 1
    except (Failed, blender_job.Refused) as problem:
        print(f"gh_blender: {problem}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
