# asyncio in practice

> [!idea] `asyncio` runs **one thread** that juggles many tasks. A task runs until it hits `await` (a point where it would have to wait), then the **event loop** switches to another task that is ready.

> [!analogy] A single waiter serving many tables. They take your order (`await` the kitchen), and instead of standing there they serve other tables, returning when the food is ready. One waiter, many tables, as long as nobody blocks the waiter.

## The three ideas

1. **Coroutine:** `async def f(): ...` Calling `f()` doesn't run it; it creates a coroutine object.
2. **`await`:** run a coroutine and pause *this* one until it finishes, letting others run meanwhile.
3. **Task:** a coroutine scheduled to run concurrently (`asyncio.create_task`, or `TaskGroup`).

```python
import asyncio

async def main():
    await asyncio.sleep(1)       # "wait without blocking anyone else"
    print("done")

asyncio.run(main())              # creates the loop, runs main, closes the loop
```

## The golden rule

> [!warn] **Never block the event loop.** `time.sleep(5)`, `requests.get(...)`, a heavy loop: everything else freezes while they run. Use `await asyncio.sleep`, an async library (`httpx`, `asyncpg`, `aiohttp`), or `await asyncio.to_thread(blocking_fn)`.

## Five patterns you will use constantly

@include examples/py_concurrency/asyncio_patterns.py

| Pattern | Use it for |
| --- | --- |
| `TaskGroup` | run tasks together; if one fails, siblings are cancelled and errors surface cleanly |
| `Semaphore` | cap concurrency (rate-limited APIs, DB pool size) |
| `asyncio.timeout()` | never wait forever on the network |
| `to_thread` | call blocking code safely |
| bounded `Queue` | producer/consumer with automatic back-pressure |

## `gather` vs `TaskGroup`

`asyncio.gather(*coros)` is the classic. `TaskGroup` (3.11+) is the modern, safer choice: failures cancel the rest and are raised as an `ExceptionGroup`, so you don't leak half-running tasks.

## Common mistakes

- Forgetting `await`: you get a coroutine object and a "never awaited" warning, and the code didn't run.
- Using `await` in a loop when tasks are independent: `for x in xs: await f(x)` is **sequential**. Use `gather`/`TaskGroup`.
- Mixing sync DB drivers inside async handlers (blocks the loop).
- Creating tasks and not keeping a reference: they can be garbage-collected mid-flight. `TaskGroup` handles this.

## Where it appears

FastAPI/Starlette (ASGI servers like `uvicorn`), `httpx`, `asyncpg`, `aiokafka`, `SQLAlchemy 2.0 async`. If you build web APIs in modern Python you'll write `async def` handlers daily.

```quiz
Q: What does this do? `for url in urls: await fetch(url)`
- Fetches all URLs concurrently
+ Fetches them one after another
- Raises an error
? Each await finishes before the next starts. Use gather or a TaskGroup for concurrency.

Q: Inside an async function you call time.sleep(2). What happens?
+ The whole event loop is frozen for 2 seconds
- Only this task pauses
- It is converted to asyncio.sleep automatically
? time.sleep blocks the single thread running every task. Use await asyncio.sleep(2).

Q: You need at most 5 simultaneous requests to a rate-limited API. Use...
- asyncio.timeout
+ asyncio.Semaphore(5)
- asyncio.Queue(5)
? A semaphore caps how many tasks may be inside a section at once.
```
