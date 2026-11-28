"""The five asyncio patterns you will actually use (Python 3.11+)."""
import asyncio
import time


async def fetch(i: int, delay: float = 0.05) -> int:
    await asyncio.sleep(delay)
    return i


async def main() -> None:
    # 1. TaskGroup: structured concurrency. If one task fails, the siblings are cancelled.
    async with asyncio.TaskGroup() as tg:
        tasks = [tg.create_task(fetch(i)) for i in range(5)]
    assert [t.result() for t in tasks] == [0, 1, 2, 3, 4]

    # 2. Semaphore: cap concurrency (e.g. max 3 requests in flight to a rate-limited API).
    sem, in_flight, peak = asyncio.Semaphore(3), 0, 0

    async def limited(i: int) -> int:
        nonlocal in_flight, peak
        async with sem:
            in_flight += 1
            peak = max(peak, in_flight)
            await asyncio.sleep(0.02)
            in_flight -= 1
            return i

    await asyncio.gather(*(limited(i) for i in range(10)))
    assert peak == 3

    # 3. Timeout: never wait forever on the network.
    try:
        async with asyncio.timeout(0.05):
            await fetch(1, delay=1)
    except TimeoutError:
        pass
    else:
        raise AssertionError("should have timed out")

    # 4. to_thread: call BLOCKING code without freezing the event loop.
    start = time.perf_counter()
    await asyncio.gather(*(asyncio.to_thread(time.sleep, 0.1) for _ in range(5)))
    assert time.perf_counter() - start < 0.4

    # 5. Producer/consumer with a bounded Queue (back-pressure for free).
    q: asyncio.Queue[int | None] = asyncio.Queue(maxsize=2)
    seen: list[int] = []

    async def producer() -> None:
        for i in range(5):
            await q.put(i)  # blocks when the queue is full
        await q.put(None)

    async def consumer() -> None:
        while (item := await q.get()) is not None:
            seen.append(item)

    await asyncio.gather(producer(), consumer())
    assert seen == [0, 1, 2, 3, 4]
    print("asyncio_patterns OK")


asyncio.run(main())
