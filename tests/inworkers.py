"""Share a test's slow looks among worker processes, so that each test module stays quick by itself. A job is a plain tuple and the work a
module-level function, since both are sent to the workers. One set of workers serves a module's tests, so what a worker has read stays read.
GitHub's machine has nothing else to do and gives every core; on anyone's own computer a few must do, because each worker holds the models it has
read (about 0.4 GB) and other work runs beside the tests. LOWPOLY_WORKERS sets another number. Standard library only."""
import os
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache

AT_HOME = 4


def workers(env=os.environ):
    """How many worker processes a module's tests may start."""
    asked = env.get("LOWPOLY_WORKERS", "")
    if asked.isdecimal() and int(asked):
        return int(asked)
    return min(16 if env.get("GITHUB_ACTIONS") else AT_HOME, os.cpu_count() or 1)


WORKERS = workers()


@lru_cache(maxsize=None)
def _pool():
    return ProcessPoolExecutor(WORKERS)


def spans(last, step, count):
    """(first, one past the last) key of runs of `count` keys, `step` apart, up to `last`."""
    size = step * count
    return [(first, min(first + size, last)) for first in range(0, last, size)]


def each(work, jobs):
    """work(job) of every job, in the jobs' order."""
    return list(_pool().map(work, jobs))
