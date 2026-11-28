# The GIL (Global Interpreter Lock)

> [!idea] The GIL is a mutex inside CPython: **only one thread can execute Python bytecode at a time**, even on a 16-core CPU. Threads still help when they *wait*, because waiting releases the lock.

> [!analogy] A kitchen with many cooks but a single stove. Cooks can all chop vegetables or wait for deliveries at the same time (I/O), but only one can use the stove (run Python) at any moment.

@diagram gil-timeline | Top: CPU-bound threads alternate. Bottom: I/O waits overlap, so threads help.

## Why does it exist?

CPython manages memory with [reference counting](#/python/memory-gc). Every object has a counter updated on every assignment. If two threads changed one counter simultaneously the count could be corrupted, causing leaks or crashes. A single global lock makes that safe **cheaply** and made C extensions easy to write. The trade-off: no CPU parallelism across threads.

## What it does and doesn't affect

| Situation | Effect |
| --- | --- |
| Threads doing network/disk I/O | Fine. The GIL is released while waiting |
| Threads doing pure-Python math | No speed-up |
| NumPy, Pandas, `hashlib`, `zlib`, many C extensions | Often release the GIL, so threads can scale |
| `multiprocessing` | Unaffected: each process has its own GIL |
| `asyncio` | Unaffected: single thread anyway |

You saw it in the [CPU-bound demo](#/python/concurrency-overview): threaded time ≈ sequential time.

## Does the GIL make my code thread-safe?

> [!warn] **No.** The GIL protects the interpreter's internals, not your logic. A thread switch can happen *between* bytecode instructions, and `counter += 1` is several of them. Use locks for shared state.

See that in bytecode:

@include examples/py_internals/bytecode.py

## Switching

The interpreter asks the running thread to release the GIL every **5 ms** (`sys.getswitchinterval()`), or when it does blocking I/O, so threads take turns.

## The future: free-threaded Python

- **Python 3.13** introduced an experimental *free-threaded* build (PEP 703, `python3.13t`) with the GIL disabled.
- **3.14** made it officially supported (no longer experimental), though still opt-in and with some single-thread slowdown and extension-compatibility work remaining.
- Check which you're on: `sys._is_gil_enabled()`.

For most backend work today, the GIL is a non-issue: web servers are I/O-bound and scale with processes (`gunicorn -w 4`) plus async.

## Practical advice

1. I/O-bound? `asyncio` or threads.
2. CPU-bound? `ProcessPoolExecutor`, or move the hot loop into NumPy/Cython/Rust (PyO3).
3. Need parallelism *and* shared memory? Look at `multiprocessing.shared_memory`, or experiment with free-threaded builds.

```quiz
Q: What does the GIL guarantee?
- Your own code is thread-safe
+ Only one thread executes Python bytecode at a time
- Threads never run concurrently, even for I/O
? It protects interpreter internals. Race conditions in your logic are still possible, and I/O waits overlap fine.

Q: Why does multiprocessing bypass the GIL limit?
- It disables the GIL
+ Each process has its own interpreter and its own GIL
- It uses green threads
? Separate processes mean separate GILs, so CPU work truly runs in parallel.

Q: Why does the GIL exist in CPython?
+ It makes reference counting safe and simple without per-object locks
- Python is single-threaded by design
- To prevent deadlocks
? Refcount updates happen constantly; one global lock is a cheap way to keep them consistent.
```
