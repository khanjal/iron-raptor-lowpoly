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
import shutil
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
WAIT_SECONDS = 45 * 60              # the longest a run is waited for (a job may take 30 minutes, and wait for a runner before)
RETRIES, RETRY_SECONDS = 3, 10      # a gh call that fails (a network blip) is tried again this often, after this pause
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


def retried(run, args, sleep, before_retry=None):
    """The finished process of `args`, tried again RETRIES times while it fails; Failed when it still does."""
    for attempt in range(RETRIES + 1):
        done = run(args, check=False)
        if not done.returncode:
            return done
        if attempt < RETRIES:
            sleep(RETRY_SECONDS)
            if before_retry:
                before_retry()
    raise Failed(f"{' '.join(args[:3])} failed {RETRIES + 1} times: {done.stderr.strip() or done.stdout.strip()}")


def artifact(job_id, part, parts, dest):
    """(artifact name, folder it goes into) of one part."""
    return f"blender-job-{job_id}-part-{part}", dest if parts == 1 else dest / f"part-{part}"


def by_hand(number, job_id, parts, only=None):
    """The commands that fetch the files of run `number`, for when this tool could not; `only` limits them to some artifact names."""
    dest = Path("out") / "gh" / job_id
    lines = [artifact(job_id, part, parts, dest) for part in range(1, parts + 1)]
    return "\n".join(f"    gh run download {number} --name {name} --dir {folder.as_posix()}" for name, folder in lines if only is None or name in only)


def find_run(run, branch, job_id, sleep, clock):
    """The number of the run whose name carries job_id."""
    end = clock() + FIND_SECONDS
    while True:
        listed = json.loads(retried(run, ["gh", "run", "list", "--workflow", WORKFLOW, "--branch", branch, "--event", "workflow_dispatch",
                                          "--limit", "30", "--json", "databaseId,displayTitle,url"], sleep).stdout)
        for item in listed:
            if item["displayTitle"] == f"Blender job {job_id}":
                return item["databaseId"], item["url"]
        if clock() >= end:
            raise Failed(f"the run with id {job_id} did not show up in {FIND_SECONDS} s")
        sleep(3)


def wait(run, number, sleep, clock):
    """The conclusion of the run, once it has one."""
    end = clock() + WAIT_SECONDS
    while True:
        state = json.loads(retried(run, ["gh", "run", "view", str(number), "--json", "status,conclusion"], sleep).stdout)
        if state["status"] == "completed":
            return state["conclusion"]
        if clock() >= end:
            raise Failed(f"run {number} has not finished after {WAIT_SECONDS // 60} minutes")
        sleep(POLL_SECONDS)


def download(run, number, job_id, parts, dest, sleep):
    """Fetch each part's artifact; returns the names that could not be had."""
    missing = []
    for part in range(1, parts + 1):
        name, folder = artifact(job_id, part, parts, dest)
        try:                                                        # gh will not write over the files of a try that broke off
            retried(run, ["gh", "run", "download", str(number), "--name", name, "--dir", str(folder)], sleep,
                    before_retry=lambda folder=folder: shutil.rmtree(folder, ignore_errors=True))
        except Failed as problem:
            print(f"gh_blender: {problem}", file=sys.stderr)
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
        try:
            number, url = find_run(run, branch, job_id, sleep, clock)
        except Failed as problem:
            raise Failed(f"{problem}\nIt was started: find \"Blender job {job_id}\" with `gh run list --workflow {WORKFLOW} --branch {branch}`, then\n"
                         + by_hand("<run number>", job_id, parts))
        print(f"run {number} on {branch} at {head[:8]}: {url}", flush=True)
        try:
            conclusion = wait(run, number, sleep, clock)
        except Failed as problem:
            raise Failed(f"{problem}\nThe run: {url}\nIts files, once it has finished:\n" + by_hand(number, job_id, parts))
        if conclusion != "success":
            log = run(["gh", "run", "view", str(number), "--log-failed"], check=False).stdout
            print("\n".join(log.splitlines()[-TAIL_LINES:]))
        dest = Path(root) / "out" / "gh" / job_id
        missing = download(run, number, job_id, parts, dest, sleep)
        if missing:
            print(f"The run: {url}\nTo fetch what is missing:\n" + by_hand(number, job_id, parts, only=missing))
        print(f"{conclusion}: files in {dest}" + (f" (not to be had: {', '.join(missing)})" if missing else ""))
        return 0 if conclusion == "success" and not missing else 1
    except (Failed, blender_job.Refused) as problem:
        print(f"gh_blender: {problem}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
