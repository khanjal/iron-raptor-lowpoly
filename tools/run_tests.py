"""Run every unit test module, several at a time, each in its own process.

    python tools/run_tests.py             all of tests/test_*.py
    python tools/run_tests.py --jobs 4    at most four at a time (default: one per processor core)

The same tests as `python -m unittest discover -s tests -t .`, which runs them one after another: with several hundred models that takes minutes.
Exit code 1 if a module fails, cannot be imported, or runs no test at all, or if there is no module.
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


def modules(folder):
    """The names of the test modules in the folder, the slow ones first."""
    names = sorted(name[:-3] for name in os.listdir(folder) if name.startswith("test") and name.endswith(".py"))
    return sorted(names, key=lambda name: name not in SLOW)


def counts(output):
    """(tests run, tests skipped) as unittest reports them."""
    ran = re.search(r"^Ran (\d+) tests? in ", output, re.M)
    skipped = re.search(r"^(?:OK|FAILED) \(.*?skipped=(\d+)", output, re.M)
    return int(ran.group(1)) if ran else 0, int(skipped.group(1)) if skipped else 0


def run_module(name, root=ROOT):
    """Run one module; returns (name, passed, tests run, tests skipped, output)."""
    done = subprocess.run([sys.executable, "-m", "unittest", "-v", "tests." + name], cwd=root, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, encoding="utf-8", errors="replace", check=False)
    ran, skipped = counts(done.stdout)
    return name, done.returncode == 0 and ran > 0, ran, skipped, done.stdout


def run_all(jobs, root=ROOT):
    """Run every module; returns the exit code."""
    names = modules(os.path.join(root, "tests"))
    failed, total, skips = [], 0, 0
    with ThreadPoolExecutor(jobs) as pool:
        for future in as_completed([pool.submit(run_module, name, root) for name in names]):
            name, passed, ran, skipped, output = future.result()
            total += ran
            skips += skipped
            print(f"{'ok    ' if passed else 'FAILED'} {name}: {ran} tests, {skipped} skipped", flush=True)
            if not passed:
                failed.append(name)
                print(output, flush=True)
    print(f"{len(names) - len(failed)} of {len(names)} modules ok, {total} tests, {skips} skipped")
    if failed:
        print("Failed: " + ", ".join(sorted(failed)))
    return 1 if failed or not names else 0


def main():
    parser = argparse.ArgumentParser(description="Run every unit test module, several at a time.")
    parser.add_argument("--jobs", type=int, default=os.cpu_count() or 2)
    sys.exit(run_all(max(1, parser.parse_args().jobs)))


if __name__ == "__main__":
    main()
