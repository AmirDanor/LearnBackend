# Strategic DDD

> [!idea] Strategic DDD is about **dividing a big business problem** into parts with their own clear language (bounded contexts), and agreeing on words everyone, including code, uses (ubiquitous language).

> [!analogy] The word "bank" means a river edge to a geographer and a financial institution to an accountant. Rather than one confused dictionary, give each field its own, and agree on how to translate between them.

Domain-Driven Design (Eric Evans, 2003) is an approach for software whose hard part is **the business domain itself**. It has two halves: strategic (how to divide the problem) and [tactical](#/ddd/tactical) (how to model each part in code).

> If your app is mostly forms writing to tables, you don't need DDD. If the rules are intricate and change often (pricing, insurance, logistics, billing), it earns its keep.

## Ubiquitous language

Developers and domain experts use **the same words**, in conversation *and* in code. If the business says “policy lapses”, there's a `Policy.lapse()` method, not `policy.setStatus(3)`.

- Rename code when the language evolves.
- A term with two meanings means two contexts (below), not one overloaded class.

## Subdomains

Split the business into areas, and invest accordingly:

| Type | Meaning | Example | Strategy |
| --- | --- | --- | --- |
| Core | your competitive advantage | pricing engine | best people, full DDD |
| Supporting | needed, not unique | order tracking | simple, maybe custom |
| Generic | solved problem | auth, email, payments | buy or use a library |

## Bounded context

A boundary inside which **a model and its language are consistent**. “Customer” in Sales (credit limit, tier) is not “Customer” in Shipping (address, phone). Don't build one giant `Customer`; build one per context and translate at the border.

@include examples/ddd/contexts.py

The `recipient_from_crm` function is an **anti-corruption layer (ACL)**: it translates a foreign model so its quirks (`addr_1`, `tel`) don't pollute your clean one.

## Context map: how contexts relate

- **Shared kernel**: two contexts share a small model (risky, needs coordination).
- **Customer/supplier**: upstream provides, downstream depends; they negotiate.
- **Conformist**: downstream just accepts upstream's model.
- **Anti-corruption layer**: downstream translates upstream's model (use when upstream is legacy or messy).
- **Open host service / published language**: upstream offers a stable, documented API for all.

## Link to architecture

A bounded context is a natural **module** of a [modular monolith](#/architecture/deployment-styles), and a natural **service** if you ever split. Inside it, use hexagonal/onion/clean to protect the domain model.

## How to start

1. Event storming workshop: sticky notes of domain events (“Order placed”, “Payment failed”) on a timeline with domain experts.
2. Group events into aggregates and contexts.
3. Write down the glossary. Put it in the repo.

```quiz
Q: "Customer" means different things to Sales and Shipping. DDD advice?
- One giant Customer class
+ A model per bounded context, translating at the border
- Rename it to User
? Each context keeps a consistent, focused model.

Q: What is an anti-corruption layer?
+ A translator that stops a foreign or legacy model from leaking into yours
- A security firewall
- A caching layer
? It keeps your model clean when integrating messy systems.

Q: Where should you invest the most modeling effort?
- Generic subdomains like login
+ The core subdomain, your competitive advantage
- Supporting subdomains
? Buy or reuse generic parts; build the core carefully.
```
