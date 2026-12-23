"""Run every unit test module, several at a time, each in its own process.

    python tools/run_tests.py             all of tests/test_*.py
    python tools/run_tests.py --jobs 4    at most four at a time (default: three; on GitHub, one per processor core)
    python tools/run_tests.py --timeout 240    seconds one module may take (default 600)

The same tests as `python -m unittest discover -s tests -t .`, which runs them one after another: with several hundred models that takes minutes.
Exit code 1 if a module fails, cannot be imported, takes too long or runs no test at all, or if there is no module.
"""
import argparse
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# The longest ones start first, so that none of them is left running alone at the end.
SLOW = ("test_tails_and_hooves", "test_food_glb", "test_vehicle_seams", "test_paw_slide", "test_check_site")


def at_a_time(env=os.environ):
    """How many modules run side by side: every core on GitHub, three on someone's own computer (a module may start workers of its own)."""
    cores = os.cpu_count() or 2
    return cores if env.get("GITHUB_ACTIONS") else min(3, cores)


def modules(folder):
    """The names of the test modules in the folder, the slow ones first."""
    names = sorted(name[:-3] for name in os.listdir(folder) if name.startswith("test") and name.endswith(".py"))
    return sorted(names, key=lambda name: name not in SLOW)


def counts(output):
    """(tests run, tests skipped) as unittest reports them."""
    ran = re.search(r"^Ran (\d+) tests? in ", output, re.M)
    skipped = re.search(r"^(?:OK|FAILED) \(.*?skipped=(\d+)", output, re.M)
    return int(ran.group(1)) if ran else 0, int(skipped.group(1)) if skipped else 0


def run_module(name, timeout, root=ROOT):
    """Run one module; returns (name, passed, tests run, tests skipped, output)."""
    try:
        done = subprocess.run([sys.executable, "-m", "unittest", "-v", "tests." + name], cwd=root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              env={**os.environ, "PYTHONIOENCODING": "utf-8"}, timeout=timeout, check=False)
    except subprocess.TimeoutExpired as late:
        return name, False, 0, 0, (late.stdout or b"").decode("utf-8", "replace") + f"\nstopped after {timeout} seconds"
    output = done.stdout.decode("utf-8", "replace").replace("\r\n", "\n")
    ran, skipped = counts(output)
    return name, done.returncode == 0 and ran > 0, ran, skipped, output


def skip_lines(output):
    """The lines of unittest's -v output that say which test was skipped and why."""
    return [line for line in output.splitlines() if " ... skipped " in line]


def run_all(jobs, timeout=600, root=ROOT):
    """Run every module; returns the exit code."""
    names = modules(os.path.join(root, "tests"))
    failed, total, skips = [], 0, 0
    with ThreadPoolExecutor(jobs) as pool:
        for future in as_completed([pool.submit(run_module, name, timeout, root) for name in names]):
            name, passed, ran, skipped, output = future.result()
            total += ran
            skips += skipped
            print(f"{'ok    ' if passed else 'FAILED'} {name}: {ran} tests, {skipped} skipped", flush=True)
            for line in skip_lines(output):
                print("       " + line, flush=True)
            if not passed:
                failed.append(name)
                print(output, flush=True)
    print(f"{len(names) - len(failed)} of {len(names)} modules ok, {total} tests, {skips} skipped")
    if failed:
        print("Failed: " + ", ".join(sorted(failed)))
    return 1 if failed or not names else 0


def main():
    parser = argparse.ArgumentParser(description="Run every unit test module, several at a time.")
    parser.add_argument("--jobs", type=int, default=at_a_time())
    parser.add_argument("--timeout", type=int, default=600)
    options = parser.parse_args()
    sys.stdout.reconfigure(errors="replace")
    sys.exit(run_all(max(1, options.jobs), options.timeout))


if __name__ == "__main__":
    main()
