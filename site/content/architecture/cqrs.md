# CQRS: Command Query Responsibility Segregation

> [!idea] Use **one model to change data** (commands) and a **different model to read it** (queries). Each can then be shaped and scaled for its own job.

> [!analogy] A library: the librarian's back-office system tracks loans and returns carefully (write side), while the public catalog screen is a fast, simplified view of the same books (read side).

Use **different models** for changing data and for reading it.

| | Command (write) | Query (read) |
| --- | --- | --- |
| Intent | change state | return data |
| Returns | nothing / an id | data (DTO / view) |
| Model | rich domain model with rules | flat, denormalized, shaped like the screen |
| Optimized for | correctness | speed |

## The code

The write side stores orders. The read side is a *projection*, a pre-computed summary that is updated when events are published:

@include examples/cqrs/main.py

## Levels of CQRS

1. **Same database, separate code paths.** Commands use the domain model, queries use plain SQL into DTOs. Cheap, and gives most of the benefit.
2. **Separate read tables/views**, updated synchronously or by projections.
3. **Separate databases** (e.g. Postgres for writes, Elasticsearch or Redis for reads), synced by events. Reads become **eventually consistent**: a user might not see their write for a few milliseconds or seconds.

## Pitfalls

- Eventual consistency leaks into the UX. Plan for “just saved, not yet visible” (return the new state from the command, or read-your-writes).
- It adds moving parts. Don't apply it to simple CRUD.
- **CQRS is not Event Sourcing.** Event sourcing stores state as a sequence of events; CQRS only separates read/write models. They pair well, but neither needs the other.

See also [Event-driven architecture](#/distributed/event-driven).

```quiz
Q: What should a query do?
+ Return data without changing state
- Change data and return an id
- Publish events
? Queries are side-effect free.

Q: What is a consequence of a separate, event-updated read model?
- Reads are always instantly consistent
+ Reads are eventually consistent
- You can't query anymore
? There is a delay between a write and its projection.

Q: Is CQRS the same as Event Sourcing?
- Yes
+ No, they are independent but pair well
- Event sourcing is a type of query
? CQRS separates models; event sourcing stores events as the source of truth.
```
