# Serverless

> [!idea] You write a **function**; the cloud runs it on demand, scales it from 0 to thousands of copies, and bills per execution. There are still servers, you just don't manage them.

> [!analogy] Taxi vs. owning a car. A car (server) costs money when parked and you maintain it. A taxi (function) appears when called, you pay per ride, and ten people can each get one at the same time.

## What it looks like

An **event** (an HTTP request, a queue message, a file upload, a schedule) triggers a **handler**. The platform finds or starts a **container** that runs your code.

| Term | Meaning |
| --- | --- |
| Cold start | No warm container available: platform boots one and imports your code (adds latency, 100 ms to several seconds) |
| Warm start | Reuses an existing container: fast |
| Concurrency | Each simultaneous request gets its own container instance |
| Timeout | Max run time (AWS Lambda: 15 min) |
| Stateless | The container may vanish any time. Never keep important data in memory |

## The code

Three rules are demonstrated: heavy setup **outside** the handler, **pure logic** separated from the thin handler, and **no cloud needed** to test it.

@include examples/serverless/handlers.py

@include examples/serverless/main.py

The handler signature `(event, context) -> dict` is exactly what AWS Lambda expects, so this file could be deployed as is. On Azure/GCP the shape differs slightly, which is why the logic lives in `price_with_tax` and not in the handler: **only the thin adapter is platform-specific** (the hexagonal idea again).

## Good fit

- Spiky or unpredictable traffic, or traffic that's often zero.
- Event glue: resize an image on upload, react to a queue message, nightly job.
- Small APIs and webhooks.

## Poor fit

- Steady high load (always-on servers become cheaper).
- Latency-critical paths that can't tolerate cold starts.
- Long-running or stateful work (use containers, or workflow engines like Step Functions).
- Heavy local-state workloads (big in-memory caches, websockets at scale).

## Practical tips

> [!warn] **Cold starts:** keep dependencies small, import lazily, initialize clients once at module level, consider provisioned concurrency for hot paths.

- **Idempotency:** retries happen. Handlers must tolerate being called twice (see [events](#/distributed/event-driven)).
- **Connections:** thousands of parallel functions can exhaust a database's connection limit. Use a proxy (RDS Proxy) or HTTP-based data APIs.
- **Local testing:** test the pure logic directly; use `sam local` / the Serverless Framework / LocalStack for integration.
- **Python specifics:** frameworks like FastAPI run on Lambda via `Mangum`; `AWS Lambda Powertools` gives logging, tracing and idempotency helpers.

```quiz
Q: Where should an expensive database connection be created in a Lambda?
- Inside the handler, so it is always fresh
+ At module level, so warm invocations reuse it
- In a global file on disk
? Module-level code runs once per cold start; the handler runs every invocation.

Q: Your function stores a user's shopping cart in a global dict. What goes wrong?
- Nothing, globals are fine
+ Another container (or a new one) won't see it, so state is lost or inconsistent
- Python forbids globals in Lambda
? Containers are disposable and parallel. Persist state in a database or cache.

Q: Which workload is the best serverless candidate?
- A 24/7 service handling constant heavy traffic
+ Resizing an image when it's uploaded, a few times an hour
- A 3-hour video transcoding job needing local state
? Spiky, short, event-triggered work is where scale-to-zero shines.
```
