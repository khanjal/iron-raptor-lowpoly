"""Share a test's slow looks among worker processes, so that each test module stays quick by itself. A job is a plain tuple and the work a
module-level function, since both are sent to the workers. One set of workers serves a module's tests, so what a worker has read stays read.
Standard library only."""
import os
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache

WORKERS = min(16, os.cpu_count() or 1)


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
