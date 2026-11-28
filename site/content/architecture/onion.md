# Onion architecture

> [!idea] Same inversion as hexagonal, pictured as **rings**: domain model in the center, then domain services, application services, and infrastructure on the outside. Dependencies point only inward.

> [!analogy] Layers of an onion or a castle: the treasure (domain) is at the centre and protected, and each ring may look inward but the centre never looks outward.

Jeffrey Palermo, 2008. The same inversion as hexagonal, drawn as **concentric rings**. Dependencies may only point **inward**.

@diagram onion | Dependencies cross ring boundaries in one direction only: inward.

## What makes it distinct from hexagonal

- The **domain is split into rings**: entities at the center, domain services around them.
- The **repository interface lives in the domain model ring**, next to the entity it stores (hexagonal calls these ports and puts them at the application edge).
- Strong flavor of DDD: the center is *the model*.

## The code

@include examples/onion/domain_model.py

@include examples/onion/domain_services.py

@include examples/onion/application_services.py

@include examples/onion/infrastructure.py

@include examples/onion/main.py

Notice `DiscountPolicy` lives in ring 2: it is a business rule spanning order lines, not something an infrastructure or use-case concern.

## Hexagonal vs. onion in one line

> Hexagonal emphasizes **sides** (who drives, who is driven). Onion emphasizes **layers** (what is more stable than what). In practice teams use both words for the same code.

## Costs

Same as hexagonal: more files, DTO mapping, and the need to enforce direction automatically.

```quiz
Q: In onion architecture, where does the repository interface live?
- In infrastructure
+ In the domain model ring, next to the entity
- In the UI
? The core owns the contract; infrastructure implements it.

Q: Where would a rule like "10% off orders over 100" that spans lines belong?
+ Domain services (ring 2)
- Infrastructure
- The controller
? It is a business rule, not a technical detail.

Q: What is the difference from hexagonal?
- None, they are completely different
+ Mostly emphasis: onion stresses stability rings, hexagonal stresses sides and ports
- Onion forbids interfaces
? Teams use both names for nearly the same code.
```
