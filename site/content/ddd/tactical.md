# Tactical DDD

> [!idea] Tactical DDD gives you building blocks for the model **inside** one context: **value objects** (equal by value), **entities** (have identity), **aggregates** (a consistency boundary with a single door, the root), and **domain events** (facts that happened).

> [!analogy] An aggregate is like a shopping basket at a checkout: you hand the whole basket to the cashier (root). Nobody reaches into it from the side and removes an item mid-scan, which keeps the total trustworthy.

The building blocks for modeling **inside one bounded context**.

| Block | Identity? | Mutable? | One-line meaning |
| --- | --- | --- | --- |
| Value object | no (equal by value) | no | A measurement or description: `Money`, `Email`, `DateRange` |
| Entity | yes | yes | Something tracked over time: `Customer`, `OrderLine` |
| Aggregate | root has identity | via root only | A cluster of objects changed as one unit, protecting invariants |
| Domain event | no | no | A fact that happened: `OrderPlaced` |
| Domain service | no | stateless | A rule spanning several aggregates |
| Repository | | | Collection-like access to aggregates (one per aggregate root) |
| Factory | | | Complex creation logic |

## Value object

Immutable, validates itself on creation, compared by value. Fixes “primitive obsession” (passing raw `int` cents and `str` currencies everywhere).

@include examples/ddd/money.py

## Aggregate and domain events

The aggregate root is the **only door in**. Outside code can't add a line to a placed order, because the root refuses. The rules (“invariants”) are enforced in one place.

@include examples/ddd/order.py

@include examples/ddd/main.py

### Aggregate design rules of thumb

1. **Protect true invariants**, nothing more. Small aggregates beat big ones.
2. **One transaction = one aggregate.** Across aggregates, use eventual consistency via domain events.
3. **Reference other aggregates by ID**, not by object (`customer_id: str`, not `customer: Customer`).
4. **Load and save the whole aggregate** through its repository.

## Behavior, not setters

`order.place()` expresses intent in the ubiquitous language and enforces rules. `order.status = "PLACED"` doesn't. A model whose objects are only data bags with logic in `*Service` classes is called an **anemic domain model**, and is the pattern DDD argues against.

## Where does it live?

In the innermost ring of [hexagonal, onion or clean](#/architecture/overview): pure Python, no framework imports. Domain events are published by the application layer after saving, ideally via the [outbox pattern](#/distributed/event-driven).

## Python tips

- `@dataclass(frozen=True)` is a nearly free value object.
- Use `Protocol` or `ABC` for repository interfaces.
- Pydantic is great at the edge (API input) but keep the domain on plain classes so validation rules aren't tied to a library.

```quiz
Q: Which should be a value object?
- Customer
+ Money(1500, "USD")
- Order
? Money has no identity and is compared by value.

Q: Outside code wants to add a line to a placed order. What happens in a good aggregate?
- It works silently
+ The root rejects it, protecting its invariants
- The database refuses
? All changes go through the root's methods.

Q: How should an aggregate reference another aggregate?
- By holding the full object
+ By its ID
- By a global variable
? That keeps aggregates small and independently consistent.
```
