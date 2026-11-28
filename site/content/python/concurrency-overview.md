# Concurrency vs parallelism

> [!idea] **Concurrency** = dealing with many things at once (taking turns). **Parallelism** = doing many things at the same instant (needs multiple CPU cores). Pick your tool by asking: *is my program mostly waiting, or mostly computing?*

> [!analogy] One chef cooking three dishes: chop while the water boils, stir while the oven heats. That is **concurrency**, one person switching tasks whenever something is waiting. Three chefs in three kitchens is **parallelism**.

## The decision

| Your bottleneck | Examples | Use | Why |
| --- | --- | --- | --- |
| Waiting on network/disk (I/O-bound) | HTTP calls, DB queries, files | `asyncio` (or threads) | Waiting costs nothing; overlap the waits |
| Heavy computation (CPU-bound) | image processing, number crunching | `multiprocessing` / `ProcessPoolExecutor` | Separate processes escape the [GIL](#/python/gil) |
| Blocking library you can't change | legacy SDK | threads / `asyncio.to_thread` | Moves the blocking call off the event loop |
| Big numeric arrays | ML, data science | NumPy / Polars / native extensions | They release the GIL and use SIMD/threads internally |

> [!remember] Threads and asyncio give **concurrency** for I/O. Only processes (or free-threaded Python, or native code) give **parallelism** for CPU work.

## See it with your own eyes

### I/O-bound: 10 tasks that each wait 0.2 s

@include examples/py_concurrency/io_bound.py

Sequential takes about 2 s. Threads and asyncio take about 0.2 s, because all ten waits overlap. Measured on this machine: 2.00 s, 0.20 s, 0.22 s.

### CPU-bound: 4 chunks of pure arithmetic

@include examples/py_concurrency/cpu_bound.py

Here threads do **not** help (1.92 s sequential vs 1.73 s threaded) but processes do (0.84 s), because each process has its own interpreter and its own [GIL](#/python/gil).

> [!try] Run both scripts: `python examples/py_concurrency/io_bound.py` and `cpu_bound.py`. Change `JOB` or `WORKERS` and predict the outcome *before* you run it. Predicting, then checking, is how this sticks.

## Tools compared

| | `threading` | `asyncio` | `multiprocessing` |
| --- | --- | --- | --- |
| Unit | OS thread | coroutine (task) | OS process |
| Scheduling | preemptive (OS) | cooperative (`await`) | preemptive (OS) |
| Memory | shared | shared | separate (must pickle data) |
| Cost per unit | ~8 MB stack | ~1 KB | ~10+ MB, slow start |
| Scales to | hundreds | tens of thousands | number of cores |
| Danger | race conditions | one blocking call freezes everything | serialization overhead |

## Shared state is where bugs live

Two threads doing `counter += 1` can lose updates, because that line is several bytecode steps and a switch can occur between them.

@include examples/py_concurrency/thread_safety.py

> [!warn] On recent CPython the unlocked version often *happens* to give the right answer. That is luck, not safety. Always protect shared mutable state with a `Lock`, or better, avoid sharing: pass messages through a `Queue`.

## The easiest API: `concurrent.futures`

```python
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor

with ThreadPoolExecutor(10) as pool:      # I/O-bound
    results = list(pool.map(fetch, urls))

with ProcessPoolExecutor() as pool:       # CPU-bound
    results = list(pool.map(crunch, chunks))
```

Same interface, so switching strategy is a one-word change. Wrap process pools in `if __name__ == "__main__":` on Windows/macOS.

```quiz
Q: You call 50 external APIs and mostly wait for replies. Best first choice?
- multiprocessing with 50 processes
+ asyncio (or a thread pool)
- Rewrite in C
? Waiting dominates, so overlapping waits is enough and far cheaper than processes.

Q: Four threads each run a pure-Python loop of 10 million additions. Compared with running them one after another, the total time is...
- about 4x faster
+ about the same (maybe slightly worse)
- 4x slower, always
? Only one thread can execute Python bytecode at a time because of the GIL.

Q: Which gives true parallelism for CPU-bound Python code?
- asyncio
- threading
+ multiprocessing
? Each process has its own interpreter and GIL, so cores run in parallel.
```
