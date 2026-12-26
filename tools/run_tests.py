"""Run every unit test module, several at a time, each in its own process.

    python tools/run_tests.py             all of tests/test_*.py
    python tools/run_tests.py --jobs 4    at most four at a time (default: three; on GitHub, one per processor core)
    python tools/run_tests.py --timeout 240    seconds one module may take (default 600)
    python tools/run_tests.py --part 2/4    one of four fixed shares of the modules (GitHub runs the four side by side on four runners)

The same tests as `python -m unittest discover -s tests -t .`, which runs them one after another: with several hundred models that takes minutes.
Exit code 1 if a module fails, cannot be imported, takes too long or runs no test at all, or if there is no module.
"""
import argparse
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Seconds each slower module took on a GitHub runner with four side by side (2026-12-25). Used to start the longest first and to share the modules
# out evenly between the --part runs, so it only needs to be roughly right; every run prints each module's seconds. A module not listed counts as DEFAULT_SECONDS.
SECONDS = {
    "test_roadside": 220, "test_planted_feet": 110, "test_planted_feet_rest": 110, "test_vehicle_seams": 180, "test_people_hair": 100, "test_people_hair_rest": 80, "test_people_cloth_coats": 130, "test_people_cloth_coats_rest": 110, "test_people_hanging": 70,
    "test_people_transitions_rest": 130, "test_farm_clips": 110, "test_food_glb": 100, "test_reptilian": 100, "test_ship_interior": 89,
    "test_people_lie": 160, "test_people_lie_rest": 80, "test_people_transitions": 70, "test_check_site": 60,
    "test_alien_signal": 59, "test_alien_watcher": 44, "test_sea_life": 34, "test_alien_insectoid": 33,
    "test_alien_synthetic": 30, "test_people_feet": 28, "test_people_cloth": 27, "test_school_contact": 27, "test_people_neck": 25,
    "test_alien_crawler": 19, "test_paw_slide": 19, "test_people_feet_rest": 19, "test_vehicle_flat_parts": 18, "test_alien_energy": 17,
    "test_tails_and_hooves": 17, "test_people_moves": 16, "test_ship_shut": 16, "test_big_hospital": 15, "test_house_colonial": 15,
    "test_street_joints": 15, "test_big_hospital_doors": 14, "test_house_cape": 14, "test_people_arms": 14, "test_people_arms_rest": 14,
    "test_house_foursquare": 13, "test_people_skirts": 10, "test_alien_playable": 9, "test_alien_watcher_limbs": 9, "test_big_tower": 9,
    "test_camp_lookout": 9, "test_house_bungalow": 9, "test_scifi_devices": 9, "test_alien_insectoid_limbs": 8, "test_alien_watcher_robe": 8,
    "test_big_cut": 8, "test_big_tower_doors": 8, "test_house_ranch": 8, "test_stamp_glb": 8, "test_wild_clips": 8,
}
DEFAULT_SECONDS = 4


def at_a_time(env=os.environ):
    """How many modules run side by side: every core on GitHub, three on someone's own computer (a module may start workers of its own)."""
    cores = os.cpu_count() or 2
    return cores if env.get("GITHUB_ACTIONS") else min(3, cores)


def modules(folder):
    """The names of the test modules in the folder, the slow ones first."""
    names = [name[:-3] for name in os.listdir(folder) if name.startswith("test") and name.endswith(".py")]
    return sorted(names, key=lambda name: (-seconds_for(name), name))


def seconds_for(name):
    return SECONDS.get(name, DEFAULT_SECONDS)


def share(names, index, count):
    """Part `index` (from 1) of `count`: each module, slowest first, goes to the part with the least time so far. The same names always split the same way."""
    parts = [[] for _ in range(count)]
    load = [0] * count
    for name in sorted(names, key=lambda name: (-seconds_for(name), name)):
        least = load.index(min(load))
        parts[least].append(name)
        load[least] += seconds_for(name)
    return parts[index - 1]


def part_of(text):
    """The --part argument "I/N" as (I, N)."""
    found = re.fullmatch(r"(\d+)/(\d+)", text)
    index, count = (int(number) for number in found.groups()) if found else (0, 0)
    if not 1 <= index <= count:
        raise argparse.ArgumentTypeError("expected I/N with 1 <= I <= N, got " + repr(text))
    return index, count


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


def timed(name, timeout, root):
    """run_module and the seconds it took."""
    began = time.monotonic()
    return run_module(name, timeout, root), time.monotonic() - began


def run_all(jobs, timeout=600, root=ROOT, part=(1, 1)):
    """Run every module, or one part of them; returns the exit code."""
    names = share(modules(os.path.join(root, "tests")), *part)
    failed, total, skips = [], 0, 0
    with ThreadPoolExecutor(jobs) as pool:
        for future in as_completed([pool.submit(timed, name, timeout, root) for name in names]):
            (name, passed, ran, skipped, output), took = future.result()
            total += ran
            skips += skipped
            print(f"{'ok    ' if passed else 'FAILED'} {name}: {ran} tests, {skipped} skipped, {took:.0f} s", flush=True)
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
    parser.add_argument("--part", type=part_of, default=(1, 1), help="I/N: run only share I of N")
    options = parser.parse_args()
    sys.stdout.reconfigure(errors="replace")
    sys.exit(run_all(max(1, options.jobs), options.timeout, part=options.part))


if __name__ == "__main__":
    main()
