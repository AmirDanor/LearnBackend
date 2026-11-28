# Event-driven architecture

> [!idea] Instead of one service *telling* others what to do, it announces **what happened** (an event). Whoever cares reacts. The announcer does not know, or wait for, the listeners.

> [!analogy] A restaurant kitchen bell. The cook rings it when a dish is ready. Waiters, the runner and the dessert station each react on their own. The cook never walks to anyone and never needs to know how many people are listening.

## Commands vs. events

| | Command | Event |
| --- | --- | --- |
| Tense | imperative: `ChargeCard` | past: `OrderPlaced` |
| Meaning | “please do this” | “this already happened” |
| Receivers | exactly one | zero, one or many |
| Can be rejected? | yes | no, it is a fact |

## Why bother?

- **Loose coupling.** Order service doesn't import Email, Loyalty, Analytics.
- **Extensibility.** A new consumer is added without touching the publisher.
- **Resilience.** If Email is down, orders still work; the message waits in the queue.
- **Scalability.** Consumers scale independently.

@diagram event-flow | Publisher writes the order and the event atomically; a relay forwards it; consumers react independently.

## The three problems every real system must solve

### 1. Lost events: the dual-write problem

Saving the order *and* publishing the event are two systems. If the app crashes between them you either have an order with no event, or an event for an order that was never saved.

**Fix: the outbox pattern.** Write the event into an `outbox` table **in the same DB transaction** as the order. A separate relay reads the outbox and publishes. Now both happen or neither does.

### 2. Duplicate delivery

Brokers promise **at-least-once** delivery. The same event can arrive twice. **Consumers must be idempotent**: processing twice has the same effect as once. The usual trick is remembering processed event IDs.

### 3. Ordering and consistency

Events about different orders may arrive in any order. The system is **eventually consistent**: for a moment the email may not be sent yet. Design the UI and the logic for that (“we're processing your order”).

## The code

A tiny bus (swap for Kafka, RabbitMQ, SNS/SQS by re-implementing two methods):

@include examples/events/event_bus.py

Outbox, relay, and an idempotent consumer, with a deliberately duplicated delivery:

@include examples/events/main.py

> [!try] Delete the `if e.event_id in seen_events` check and run `python examples/events/main.py`. The assertion `emails_sent == [1]` fails because the customer gets two emails. That is the bug idempotency prevents.

## Sagas: transactions across services

No single DB transaction spans services, so a business process becomes a chain of local steps with **compensations**:

```text
PlaceOrder → ReserveStock → ChargeCard → ShipOrder
                                 ↓ fails
                  ReleaseStock ← (compensating action) ← OrderCancelled
```

- **Choreography:** each service reacts to the previous event. Simple, but the flow is scattered.
- **Orchestration:** one coordinator drives the steps. Easier to see and debug.

## Event sourcing (related, optional)

Store the *sequence of events* as the source of truth and rebuild state by replaying. You get a perfect audit log and time travel, at the cost of complexity. Not required for event-driven systems.

## Tools

Kafka (log, replayable, high volume), RabbitMQ (classic queues, routing), AWS SNS+SQS, Redis Streams, NATS. In Python: `aiokafka`, `aio-pika`, `celery` (task queue), `faststream`.

> [!warn] Event-driven makes flows harder to follow (“what happens after `OrderPlaced`?”). Document events like an API, version them, and add tracing with a correlation ID from day one.

```quiz
Q: Why does the outbox pattern exist?
- To make events smaller
+ To make "save the data" and "publish the event" succeed or fail together
- To avoid using a message broker
? Without it, a crash between the DB write and the publish loses the event (or publishes one for data that was never saved).

Q: A broker delivers the same OrderPlaced event twice. What should the consumer do?
- Crash and alert
- Process it twice, customers love extra emails
+ Recognize it already handled that event and do nothing
? At-least-once delivery means duplicates are normal. Idempotent consumers make them harmless.

Q: Which is an event name?
- SendEmail
- CreateOrder
+ OrderPlaced
? Events are facts in the past tense. The others are commands.
```
