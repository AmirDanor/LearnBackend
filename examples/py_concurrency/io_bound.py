"""I/O-bound work: waiting dominates. Threads AND asyncio both win, because waiting releases the GIL."""
import asyncio
import time
from concurrent.futures import ThreadPoolExecutor

N, DELAY = 10, 0.2


def fake_request(i: int) -> int:  # stand-in for an HTTP call / DB query
    time.sleep(DELAY)
    return i


async def fake_request_async(i: int) -> int:
    await asyncio.sleep(DELAY)
    return i


def timed(label: str, fn) -> float:
    t = time.perf_counter()
    result = fn()
    elapsed = time.perf_counter() - t
    assert sorted(result) == list(range(N))
    print(f"{label:<12} {elapsed:5.2f}s")
    return elapsed


async def gather_all() -> list[int]:
    return await asyncio.gather(*(fake_request_async(i) for i in range(N)))


if __name__ == "__main__":
    seq = timed("sequential", lambda: [fake_request(i) for i in range(N)])
    with ThreadPoolExecutor(max_workers=N) as pool:
        thr = timed("threads", lambda: list(pool.map(fake_request, range(N))))
    aio = timed("asyncio", lambda: asyncio.run(gather_all()))
    assert thr < seq / 3 and aio < seq / 3
    print("io_bound OK")
