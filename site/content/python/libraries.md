# Helpful libraries

> [!idea] You rarely need *many* libraries, only the right few. This page is a map by **job to be done**, with a default pick for each. Start with the bold ones.

## Web & APIs

| Job | Default | Alternatives / notes |
| --- | --- | --- |
| Web framework (async APIs) | **FastAPI** | Starlette, Litestar; Django for batteries-included, Flask for minimal sync |
| ASGI server | **uvicorn** | hypercorn, granian; run several workers via gunicorn |
| HTTP client | **httpx** (sync + async) | aiohttp, requests (sync only) |
| Validation / settings | **Pydantic v2** (+ pydantic-settings) | attrs, msgspec (faster), dataclasses |
| Background jobs | **arq** (async) / **Celery** | RQ, Dramatiq, Temporal for workflows |

## Data

| Job | Default |
| --- | --- |
| SQL toolkit/ORM | **SQLAlchemy 2.0** (sync and async) |
| Migrations | **Alembic** |
| Async Postgres driver | **asyncpg** or psycopg 3 |
| Cache / queues | **redis-py** |
| Data frames | **Polars** (fast) or Pandas |

## Concurrency & performance

| Job | Default |
| --- | --- |
| Structured async helpers | **anyio** (works with asyncio and trio) |
| Faster event loop | **uvloop** (Linux/macOS) |
| Retries with backoff | **tenacity** |
| Process/thread pools | stdlib **concurrent.futures** |
| Parallel numerical work | **NumPy**, **Numba**, **Cython**, Rust via **PyO3/maturin** |
| Profiling | **py-spy** (sampling, attach to running process), **cProfile**, **scalene** |

## Quality

| Job | Default |
| --- | --- |
| Tests | **pytest** (+ pytest-asyncio / anyio, hypothesis for property tests) |
| Lint + format | **ruff** |
| Type checking | **mypy** or **pyright** |
| Architecture rules | stdlib `ast` (see `examples/archcheck.py`) or **import-linter** |

## Observability

**structlog** (structured logs), **OpenTelemetry** (traces/metrics), **Sentry** (errors), **prometheus-client**.

## Architecture helpers

- Dependency injection: plain constructors first; **dependency-injector** or **FastAPI Depends** when wiring grows.
- Events/messaging: **faststream**, **aio-pika**, **aiokafka**.
- CQRS/mediator: usually unnecessary as a library, a dict of handlers is enough (see the [vertical slice example](#/architecture/vertical-slice)).

> [!warn] Prefer the **standard library** when it's sufficient (`dataclasses`, `asyncio`, `concurrent.futures`, `sqlite3`, `logging`, `pathlib`, `argparse`). Every dependency is something to upgrade, audit and debug.

## How to pick a library

1. Last release and commit activity within the year?
2. Does it support your Python version and async if you need it?
3. Is the API small and typed?
4. How many transitive dependencies does it drag in?
5. Could you replace it in a day? If not, hide it behind an interface (a [port](#/architecture/hexagonal)).

```quiz
Q: You need to make many concurrent HTTP calls from async code. Pick...
- requests
+ httpx (async client)
- urllib in a for-loop
? requests is blocking and would freeze the event loop.

Q: Where should you validate untrusted API input?
+ At the edge, e.g. with Pydantic models, before it reaches the domain
- Deep inside the database layer
- Nowhere, trust the client
? Validate at boundaries, then work with trusted types inside.

Q: A new dependency would be used in 3 places and could be swapped later. Best practice?
- Import it everywhere directly
+ Wrap it behind a small interface you own
- Copy its source into your repo
? That keeps replacement cheap: one adapter changes instead of the whole codebase.
```
