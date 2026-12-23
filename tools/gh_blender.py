"""Run one committed script on a GitHub runner with Blender's Python and fetch the files it wrote (the "Blender job" workflow).

    python tools/gh_blender.py tools/build_site_assets.py --outputs site/models out/meta -- --groups bld_shed
    python tools/gh_blender.py tools/clip_check.py -- site/models/GP_Farmer_01.glb
    python tools/gh_blender.py art/scripts/film_strip.py --outputs out/film --graphics -- site/models/GT_Bucket_01.glb out/film

What follows `--` goes to the script. --outputs: folders whose new or rewritten files come back. --parts N (1 to 8) runs it N times side by side with PART=i/N
in its environment. --graphics installs a software OpenGL first (Workbench pictures). The branch must be pushed and the checkout must be what was pushed. It
waits, prints the end of the log when the job failed, and downloads into out/gh/<id>/ (one folder per part when there is more than one). Needs gh, signed in.

--with <files> runs uncommitted files, such as a trial script under out/: a commit of the pushed head plus just those files, made through a temporary index
(the checkout's index and branch are not touched), is pushed to jobs/<id>, run, and the branch deleted afterwards. THOSE FILES ARE PUBLISHED: anyone can read
them, the log and the files that come back. tools/publish_check.py refuses private paths, email addresses and what looks like a token.

    python tools/gh_blender.py out/try.py --with out/try.py out/try_parts.py --outputs out/shots
"""

import argparse
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
import uuid
from pathlib import Path

import blender_job
import publish_check

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = "blender-job.yml"
FIND_SECONDS = 120                  # how long GitHub may take to list a dispatched run
POLL_SECONDS = 15
WAIT_SECONDS = 45 * 60              # the longest a run is waited for (a job may take 30 minutes, and wait for a runner before)
RETRIES, RETRY_SECONDS = 3, 10      # a gh call that fails (a network blip) is tried again this often, after this pause
TAIL_LINES = 40
WITH_FOLDERS = ("art", "out", "tests", "tools")             # what --with may publish: never .github (a workflow), .claude or the root
WITH_TYPES = (".py", ".json", ".txt", ".csv", ".md")        # text that can be read through before it is published
WITH_BYTES = 1_000_000


class Failed(RuntimeError):
    """Something that stops the tool, with a message for the person."""


def call(args, check=True, stdin=None, env=None):
    """Run a command in the repository, with `stdin` (text or bytes, passed on as it is) as its input; returns the finished process."""
    data = stdin.encode("utf-8") if isinstance(stdin, str) else stdin
    done = subprocess.run(args, cwd=ROOT, input=data, capture_output=True, env=env)
    done.stdout, done.stderr = (part.decode("utf-8", errors="replace") for part in (done.stdout, done.stderr))
    if check and done.returncode:
        raise Failed(f"{' '.join(args[:3])} failed: {done.stderr.strip() or done.stdout.strip()}")
    return done


def not_public(label, text):
    """Failed, naming the lines, when `text` holds something that must not be published."""
    found = publish_check.findings(text)
    if found:
        raise Failed("not published, nothing was pushed or started:\n" + "\n".join(f"    {label} line {number}: {what}" for number, what in found))


def read_files(root, names):
    """{path in the repository: bytes with LF line ends} of the files --with names; Failed for one that must not or cannot be published."""
    files = {}
    for name in names:
        path = blender_job.repo_path(name.replace("\\", "/"), root)
        file = Path(root) / path
        if path.split("/")[0] not in WITH_FOLDERS or file.suffix not in WITH_TYPES:
            raise Failed(f"--with takes {', '.join(WITH_TYPES)} files under {', '.join(WITH_FOLDERS)}: {name}")
        if not file.is_file() or file.is_symlink() or file.stat().st_size > WITH_BYTES:
            raise Failed(f"--with needs a plain file of at most {WITH_BYTES // 1000} kB: {name}")
        raw = file.read_bytes().replace(b"\r\n", b"\n")
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            raise Failed(f"--with needs UTF-8 text, which can be checked: {name}")
        not_public("the name of " + path, path)
        not_public(path, text)
        files[path] = raw
    return files


def pushed_head(run, published=()):
    """(branch, commit) of the checkout, when the branch on GitHub is at that commit and no tracked file differs from it (those in `published` may: they
    go along)."""
    branch = run(["git", "rev-parse", "--abbrev-ref", "HEAD"]).stdout.strip()
    if branch == "HEAD":
        raise Failed("not on a branch")
    head = run(["git", "rev-parse", "HEAD"]).stdout.strip()
    status = run(["git", "--no-optional-locks", "status", "--porcelain", "-z", "--no-renames", "--untracked-files=no"]).stdout
    if any(entry[3:] not in published for entry in status.split("\0") if entry):
        raise Failed("there are uncommitted changes: the runner would not see them")
    listed = run(["git", "ls-remote", "origin", f"refs/heads/{branch}"]).stdout.split()
    if not listed:
        raise Failed(f"the branch {branch} is not pushed")
    if listed[0] != head:
        raise Failed(f"the pushed {branch} is at {listed[0][:8]}, this checkout at {head[:8]}: push (or pull) first")
    return branch, head


def tracked_script(run, asked, published=()):
    """The script `asked` names, committed or among the `published` files, as git spells it (the runner checks it again)."""
    wanted = asked.replace("\\", "/")
    listing = run(["git", "ls-files", "-z", "--", *blender_job.SCRIPT_FOLDERS]).stdout.split("\0")
    for path in [*published, *listing]:
        if path == wanted and path.endswith(".py") and path.startswith(tuple(f"{folder}/" for folder in blender_job.SCRIPT_FOLDERS)):
            return path
    raise Failed(f"not a committed .py under art/scripts, tools or tests, nor one given to --with: {asked}")


def trial_commit(run, head, files, job_id):
    """A commit of `head` plus `files`, made through an index of its own: the checkout's index and branch stay as they are."""
    with tempfile.TemporaryDirectory() as temp:
        env = {**os.environ, "GIT_INDEX_FILE": str(Path(temp) / "index")}
        run(["git", "read-tree", head], env=env)
        entries = []
        for path, raw in files.items():
            blob = run(["git", "hash-object", "-w", "--stdin"], stdin=raw).stdout.strip()
            entries.append(f"100644 {blob}\t{path}\0")
        run(["git", "update-index", "-z", "--index-info"], stdin="".join(entries), env=env)          # names go in on stdin, not on a command line
        tree = run(["git", "write-tree"], env=env).stdout.strip()
    return run(["git", "commit-tree", tree, "-p", head, "-m", f"Trial files for Blender job {job_id}"]).stdout.strip()


def delete_branch(run, ref, sleep):
    """Delete the job's branch on GitHub; say how when that fails, unless GitHub answers that it is gone."""
    try:
        retried(run, ["git", "push", "origin", "--delete", ref], sleep)
    except Failed as problem:
        left = run(["git", "ls-remote", "origin", f"refs/heads/{ref}"], check=False)
        if left.returncode or left.stdout.strip():
            print(f"gh_blender: {problem}\nThe published branch may still be there: git push origin --delete {ref}", file=sys.stderr)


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


def made_artifacts(run, number, sleep):
    """The names of the artifacts the run has; None when GitHub would not say."""
    try:
        listed = retried(run, ["gh", "api", f"repos/{{owner}}/{{repo}}/actions/runs/{number}/artifacts?per_page=100", "--jq", ".artifacts[].name"], sleep)
    except Failed as problem:
        print(f"gh_blender: {problem}", file=sys.stderr)
        return None
    return listed.stdout.split()


def download(run, number, job_id, parts, dest, sleep):
    """Fetch each part's artifact; returns (the names the run never made, the names that could not be fetched)."""
    made = made_artifacts(run, number, sleep)
    absent, failed = [], []
    for part in range(1, parts + 1):
        name, folder = artifact(job_id, part, parts, dest)
        if made is not None and name not in made:
            absent.append(name)
            continue
        try:                                                        # gh will not write over the files of a try that broke off
            retried(run, ["gh", "run", "download", str(number), "--name", name, "--dir", str(folder)], sleep,
                    before_retry=lambda folder=folder: shutil.rmtree(folder, ignore_errors=True))
        except Failed as problem:
            print(f"gh_blender: {problem}", file=sys.stderr)
            failed.append(name)
    return absent, failed


def parse(argv):
    """The options; everything after the first `--` belongs to the script."""
    cut = argv.index("--") if "--" in argv else len(argv)
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("script")
    ap.add_argument("--outputs", nargs="+", default=[])
    ap.add_argument("--parts", type=int, default=1)
    ap.add_argument("--graphics", action="store_true")
    ap.add_argument("--with", dest="files", nargs="+", default=[], metavar="FILE", help="uncommitted files to run with: THEY ARE PUBLISHED")
    options = ap.parse_args(argv[:cut])
    options.args = argv[cut + 1:]
    return options


def run_and_fetch(run, ref, head, fields, root, sleep, clock):
    """Dispatch on `ref`, wait and download; returns the exit code."""
    job_id, parts = fields["id"], int(fields["parts"])
    run(["gh", "workflow", "run", WORKFLOW, "--ref", ref, "--json"], stdin=json.dumps(fields))       # nothing typed goes on a command line
    try:
        number, url = find_run(run, ref, job_id, sleep, clock)
    except Failed as problem:
        raise Failed(f"{problem}\nIt was started: find \"Blender job {job_id}\" with `gh run list --workflow {WORKFLOW} --branch {ref}`, then\n"
                     + by_hand("<run number>", job_id, parts))
    print(f"run {number} on {ref} at {head[:8]}: {url}", flush=True)
    try:
        conclusion = wait(run, number, sleep, clock)
    except Failed as problem:
        raise Failed(f"{problem}\nThe run: {url}\nIts files, once it has finished:\n" + by_hand(number, job_id, parts))
    if conclusion != "success":
        log = run(["gh", "run", "view", str(number), "--log-failed"], check=False).stdout
        print("\n".join(log.splitlines()[-TAIL_LINES:]))
    dest = Path(root) / "out" / "gh" / job_id
    absent, failed = download(run, number, job_id, parts, dest, sleep)
    if absent:
        print(f"The run made no {', '.join(absent)}: {url}")
    if failed:
        print(f"The run: {url}\nTo fetch what is missing:\n" + by_hand(number, job_id, parts, only=failed))
    missing = absent + failed
    print(f"{conclusion}: files in {dest}" + (f" (not to be had: {', '.join(missing)})" if missing else ""))
    return 0 if conclusion == "success" and not missing else 1


def main(argv, run=call, sleep=time.sleep, clock=time.monotonic, job_id=None, root=ROOT):
    options = parse(argv)
    job_id = job_id or uuid.uuid4().hex[:12]
    try:
        files = read_files(root, options.files)
        args = " ".join(map(shlex.quote, options.args))
        not_public("the arguments", args)                                       # a run's inputs show in its public log
        script = tracked_script(run, options.script, files)
        outputs = blender_job.check_outputs(" ".join(options.outputs).replace("\\", "/"), root)
        parts = blender_job.check_parts(str(options.parts))
        branch, head = pushed_head(run, files)
        fields = {"script": script, "args": args, "outputs": " ".join(outputs), "parts": str(parts),
                  "graphics": "true" if options.graphics else "false", "id": job_id}
        if not files:
            return run_and_fetch(run, branch, head, fields, root, sleep, clock)
        commit, ref = trial_commit(run, head, files, job_id), f"jobs/{job_id}"
        print(f"publishing on {ref}: {', '.join(files)}", flush=True)
        try:
            run(["git", "push", "origin", f"{commit}:refs/heads/{ref}"])
            return run_and_fetch(run, ref, commit, fields, root, sleep, clock)
        finally:
            delete_branch(run, ref, sleep)
    except (Failed, blender_job.Refused) as problem:
        print(f"gh_blender: {problem}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
