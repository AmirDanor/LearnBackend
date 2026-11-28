"""`counter += 1` is NOT atomic: it is load, add, store (3 bytecodes). The GIL can switch between them.

Without a lock the final count MAY be wrong (it depends on Python version and timing, so we
never assert on it - we just print it). With a lock it is always right.
"""
import sys
import threading

sys.setswitchinterval(1e-6)  # switch threads very often, to make races easy to provoke

THREADS, LOOPS = 4, 50_000


def run(use_lock: bool) -> int:
    counter, lock = 0, threading.Lock()

    def work() -> None:
        nonlocal counter
        for _ in range(LOOPS):
            if use_lock:
                with lock:
                    counter += 1
            else:
                counter += 1

    threads = [threading.Thread(target=work) for _ in range(THREADS)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    return counter


expected = THREADS * LOOPS
print(f"no lock : {run(False)} (expected {expected}; may be lower)")
assert run(True) == expected
print("with lock: ok -> thread_safety OK")
