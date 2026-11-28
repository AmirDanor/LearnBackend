# Architecture overview

> [!idea] Every architecture style answers one question: **what is allowed to depend on what?** The best answer keeps your valuable business rules free of things that change often: frameworks, databases, UI.

> [!analogy] Think of a house. Plumbing, wiring and paint (infrastructure) change often and are replaceable. The floor plan (your business rules) should not have to be redrawn every time you swap a faucet.

“Architecture” here means: **how code is organized, and which parts are allowed to depend on which.** Almost every style below is a different answer to one question:

> What should the business rules depend on? Hopefully **nothing** that changes often (frameworks, databases, UI).

## The map

| Style | Organizes by | Key idea | Best for |
| --- | --- | --- | --- |
| [Layered](#/architecture/layered) | technical role | UI → logic → data, top to bottom | CRUD apps, small teams, quick start |
| [Hexagonal](#/architecture/hexagonal) | inside vs. outside | Core exposes ports; adapters plug in | Logic worth protecting, many integrations |
| [Onion](#/architecture/onion) | concentric rings | Dependencies point to the center | Domain-heavy apps (pairs with DDD) |
| [Clean](#/architecture/clean) | circles + use cases | Hexagonal + onion + explicit use cases/boundaries | Large apps with long lifetimes |
| [Vertical slice](#/architecture/vertical-slice) | feature | Each feature owns its full stack | Fast-moving teams, many independent features |
| [CQRS](#/architecture/cqrs) | read vs. write | Different models for commands and queries | Read-heavy or complex-read systems |
| [Modular monolith / microservices](#/architecture/deployment-styles) | deployment unit | How many things you deploy | Team and scale concerns |

Hexagonal, onion and clean are **the same core idea** (invert dependencies so the domain is at the center) drawn three ways. Learn one well; the others are vocabulary.

## The one idea: the dependency rule

@diagram dependency-direction | Left: business depends on storage. Right: everything depends inward on the domain.

The flip is done with **dependency inversion**: the inner layer defines an interface (a `Protocol`), the outer layer implements it. At runtime the outer object is *injected* in a single place called the **composition root**.

## How to choose

- Prototype, simple CRUD? **Layered.** Don't over-engineer.
- Rules are valuable and will outlive today's framework or DB? **Hexagonal/Clean.**
- Business rules are the hard part? Add **DDD** on top of either.
- Team keeps colliding in the same `services/` folder? Try **vertical slices**.
- Reads and writes want different shapes/scale? **CQRS**, only for that part.
- Start with a **modular monolith**. Split into services when a team or a scaling need forces it, not before.

> Architecture is cheaper to *start* with than to retrofit, but expensive to over-apply. Match the weight of the structure to the weight of the problem.

## Same problem, every style

Each page shows “place an order” in that style, as runnable code in `examples/<style>/`. Compare file layouts first; the business behavior is intentionally the same.

```quiz
Q: What is the core idea shared by hexagonal, onion and clean architecture?
- Use as many layers as possible
+ Dependencies point inward, so the domain depends on nothing
- Put all code in one file
? Outer details (web, DB) depend on inner business rules, never the reverse.

Q: A small internal CRUD tool with simple rules. Best fit?
+ Plain layered, keep it light
- Full clean architecture with presenters
- Microservices
? Match the weight of the structure to the weight of the problem.

Q: How is the inversion achieved in code?
- Global variables
+ The inner layer defines an interface; the outer layer implements it and is injected
- Copying code between layers
? That is dependency inversion plus a composition root.
```
