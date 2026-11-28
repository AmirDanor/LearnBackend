# Vertical slice architecture

> [!idea] Organize code by **feature** instead of by technical layer. Everything one request needs (input, validation, logic, data access) lives together, so a change touches one place.

> [!analogy] A food court versus a cafeteria line. In the food court each stall (feature) handles its own cooking and payment end to end. Closing one stall doesn't disturb the others.

Layered architectures group code by **technical role** (all controllers together, all services together). Vertical slices group by **feature**: everything one request needs lives together.

```text
Layered                       Vertical slice
controllers/                  features/
  order_controller.py           place_order.py    ← request + validation + logic + data
  user_controller.py            cancel_order.py
services/                       register_user.py
  order_service.py
repositories/
  order_repository.py
```

## The code

@include examples/vertical_slice/features/place_order.py

@include examples/vertical_slice/features/cancel_order.py

@include examples/vertical_slice/main.py

Adding a feature = adding one file and registering it. Removing it = deleting one file. No other feature can break, because slices share almost nothing.

## Trade-offs

- **Great:** low coupling between features, fewer merge conflicts, easy deletion, each slice can pick its own approach (a simple read can skip the domain model; a complex write can use rich aggregates).
- **Watch for:** duplicated logic across slices. Extract shared domain rules into a small shared module *when the third copy appears*; don't pre-build a shared “common” layer.
- It combines well with CQRS (every command and query is naturally a slice) and with hexagonal ideas *inside* complex slices.

> Vertical slices are the strongest fit for the goal of “easy for a future developer or AI agent to modify”: the blast radius of a change is one file.

## C# note

The same idea in .NET: folder per feature with a MediatR request, handler and validator, or Minimal API endpoints grouped per feature (“FastEndpoints”, “Carter”).

```quiz
Q: What is the main advantage of vertical slices for a team (or an AI agent)?
- Fewer features
+ A change's blast radius is one feature, so fewer conflicts and regressions
- It removes the need for a database
? Features share little, so they can't easily break each other.

Q: What should you do if two slices duplicate a rule?
- Merge all slices
+ Extract it to a small shared domain module once the duplication is real
- Ignore it forever
? Rule of three, then extract.

Q: How do you remove a feature?
+ Delete its file and its registration line
- Refactor four layers
- You can't
? Slices are self-contained.
```
