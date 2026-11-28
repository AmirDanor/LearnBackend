# Layered architecture (N-tier)

> [!idea] Layered architecture stacks code by **technical job**: presentation on top, business rules in the middle, data access at the bottom. Each layer only calls the one below.

> [!analogy] A company hierarchy: customer service takes requests, operations does the work, the warehouse stores things. Customers never walk into the warehouse.

Split the app into horizontal layers. Each layer only calls the one **directly below** it.

```text
Presentation  (controllers, request parsing, HTTP status codes)
     ↓
Business      (rules, validation, workflows)
     ↓
Data          (repositories, SQL, ORM)
```

## The code

Four small files, one per layer, plus `models.py`:

@include examples/layered/models.py

@include examples/layered/data.py

@include examples/layered/business.py

@include examples/layered/presentation.py

@include examples/layered/main.py

## Strengths

- Everyone already knows it; trivial onboarding.
- Fits CRUD-heavy apps perfectly.
- Easy to find “where does X live”.

## Where it hurts

- **Business depends on data.** `business.py` imports `OrderRepository` directly. Switching storage or testing the rules without a database means touching business code.
- **Anemic services.** Logic drifts into giant `*Service` classes full of if-statements while models are just bags of fields.
- **Layer-by-layer changes.** A single feature edit touches 3-4 folders.
- **Pass-through layers.** For simple CRUD, the business layer just forwards calls.

## Make it better without leaving layered

1. Have `business.py` depend on a `Protocol`, not the concrete repository. (That is the first step toward hexagonal.)
2. Keep controllers thin; no rules in them.
3. Put behavior on the model (`order.mark_paid()`), not only in services.

> **Use it when** the domain is simple and the team wants speed. **Move on when** you can't test rules without the DB, or services start calling each other in tangles.

```quiz
Q: What is the classic weakness of layered architecture?
- It cannot handle HTTP
+ The business layer depends on the data layer, which couples rules to storage
- It needs too few files
? Hexagonal and onion invert that arrow.

Q: Which belongs in the presentation layer?
+ Turning a request body into a call and mapping errors to status codes
- Applying discount rules
- Writing SQL
? Rules belong in business, SQL in data.

Q: A single feature change touches controller, service and repository folders. This is a sign of...
+ Layer-by-layer organization (consider vertical slices)
- A bug
- Good design
? Grouping by feature localizes changes.
```
