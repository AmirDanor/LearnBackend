"""CPU-bound work: the GIL lets only ONE thread run Python bytecode at a time.

threads    -> no speed-up (often slightly slower)
processes  -> real parallelism (each process has its own interpreter and its own GIL)
Run it and look at the numbers; they depend on your core count.
(On the free-threaded 3.13t/3.14t build, threads CAN scale - see the GIL page.)
"""
import os
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

WORKERS = min(4, os.cpu_count() or 1)
JOB = 10_000_000  # big enough that process start-up cost (large on Windows) is noise


def burn(n: int) -> int:  # pure Python arithmetic: holds the GIL the whole time
    total = 0
    for i in range(n):
        total += i * i
    return total


def run(label: str, pool_cls) -> float:
    jobs = [JOB] * WORKERS
    t = time.perf_counter()
    with pool_cls(max_workers=WORKERS) as pool:
        results = list(pool.map(burn, jobs))
    elapsed = time.perf_counter() - t
    assert results == [burn(JOB)] * WORKERS
    print(f"{label:<10} {elapsed:5.2f}s")
    return elapsed


if __name__ == "__main__":  # required for multiprocessing on Windows/macOS (spawn)
    t = time.perf_counter()
    for _ in range(WORKERS):
        burn(JOB)
    print(f"{'sequential':<10} {time.perf_counter() - t:5.2f}s")
    run("threads", ThreadPoolExecutor)
    run("processes", ProcessPoolExecutor)
    print("cpu_bound OK (compare the three timings)")
