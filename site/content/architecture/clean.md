# Clean Architecture

> [!idea] Clean Architecture adds one thing to hexagonal/onion: each **use case** is a first-class unit, and results leave the core through an **output boundary** (a presenter) rather than being returned as web-shaped data.

> [!analogy] A restaurant order: the waiter (controller) brings a ticket in a standard format, the kitchen (use case) cooks, and a plating station (presenter) decides how the dish is presented. The kitchen doesn't care if it goes on a plate or in a box.

Robert C. Martin (“Uncle Bob”), 2012. A synthesis of hexagonal, onion and others, adding a very explicit **use case** layer and a rule for how data crosses boundaries.

```text
 4  Frameworks & drivers   web framework, DB driver, UI
 3  Interface adapters     controllers, presenters, gateways
 2  Use cases              application-specific rules (interactors)
 1  Entities               enterprise-wide business rules
         dependencies point  4 → 3 → 2 → 1
```

## The additions worth knowing

1. **Use cases are first-class.** One class per use case (`PlaceOrderInteractor`). The folder listing reads like a feature list of the system.
2. **Input and output boundaries.** The use case takes a plain request DTO and sends a plain response DTO to an **output boundary** (a presenter). It doesn't *return* HTTP-shaped data, so the core doesn't know whether the answer becomes JSON, HTML or a CLI line.
3. **Data crossing a boundary is simple DTOs**, never ORM rows or framework objects.

## The code

@include examples/clean/entities.py

@include examples/clean/use_cases.py

@include examples/clean/interface_adapters.py

@include examples/clean/main.py

Trace one request: `controller.post` → builds `PlaceOrderInput` → interactor runs rules → calls `presenter.present(PlaceOrderOutput)` → presenter formats a status code and JSON. Swap `JsonPresenter` for an HTML presenter and the core is untouched.

## When it is worth it

- Long-lived systems where frameworks will change.
- Many delivery mechanisms (REST + CLI + jobs).
- Teams that benefit from a “screaming” structure where use cases are visible.

## When it is overkill

A CRUD admin app does not need presenters and DTO triplication. Many teams use a **lighter clean**: use-case functions that return DTOs, skipping the output boundary. That is perfectly reasonable.

## C# note

Typical solution: `Domain`, `Application` (use cases, interfaces), `Infrastructure`, `WebApi`. MediatR handlers are the usual “interactor” and MediatR requests the input DTOs.

```quiz
Q: What does a presenter do in Clean Architecture?
- Talks to the database
+ Converts the use case's output DTO into a view model (JSON, HTML, CLI text)
- Validates passwords
? It keeps the response format outside the core.

Q: What may cross the boundary between circles?
- ORM rows and framework objects
+ Plain DTOs/simple data structures
- Open database connections
? That keeps inner circles independent of outer technology.

Q: Is full Clean Architecture always worth it?
- Yes
+ No, a lighter version (use-case functions returning DTOs) often suffices
- Only for microservices
? Choose the weight that fits the project.
```
