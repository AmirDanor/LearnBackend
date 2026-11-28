# Monolith, modular monolith, microservices

> [!idea] Code structure (layers, hexagonal...) and **deployment units** (one app vs many services) are different choices. A modular monolith gives you clear boundaries today and the option to split tomorrow.

> [!analogy] One big building with separate, locked offices (modular monolith) versus several buildings across the city (microservices). The second only makes sense when teams or traffic really need separate buildings, because you now need roads, phones and security between them.

The earlier pages are about **code structure**. This page is about **deployment units**. They are independent choices: you can have a clean-architecture monolith or a tangled microservice mess.

| | Monolith | Modular monolith | Microservices |
| --- | --- | --- | --- |
| Deployed as | one unit | one unit | many units |
| Internal boundaries | none enforced | strict modules, public APIs only | network APIs / events |
| Data | one shared schema | schema per module (by convention) | database per service |
| Calls | function calls | function calls via module interface | HTTP/gRPC/messages |
| Hard part | big ball of mud | discipline | distributed systems |

## Recommendation

**Start as a modular monolith.** Each module owns its data and exposes a small public interface; other modules may not import its internals.

```text
orders/            ← module
  api.py           ← the ONLY file other modules may import
  _domain.py, _db.py, ...
billing/
  api.py
```

Later, a module with its own team or scaling need can become a service, replacing function calls through `api.py` with a network call. Because the boundary already exists, this is a small change instead of a rewrite.

## Costs of microservices (be honest about them)

- Network failure, latency, retries, timeouts everywhere.
- No transactions across services: you need sagas and idempotency (see [Event-driven](#/distributed/event-driven)).
- Operational load: deployment pipelines, tracing, versioned APIs, service discovery.
- Data joins become API calls.

They are worth it for **independent team scaling** and **independent deployment/scaling of hot spots**. They are not a code-quality strategy.

## Bounded contexts are the cut line

Where do you split modules or services? Along [bounded contexts](#/ddd/strategic), not along technical layers. “Orders”, “Billing”, “Shipping”, never “Controllers” or “Database service”.

```quiz
Q: A new product with a small team. Recommended starting point?
- Twenty microservices
+ A modular monolith
- A single file
? You keep boundaries without distributed-systems costs.

Q: Where should module or service boundaries follow?
- Technical layers
+ Bounded contexts
- Alphabetical order
? Orders, Billing, Shipping, not Controllers or Database service.

Q: Which is a real cost of microservices?
- Simple joins
+ No cross-service transactions: you need sagas and idempotency
- Fewer deployments
? Network and consistency problems appear everywhere.
```
