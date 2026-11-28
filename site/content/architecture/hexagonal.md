# Hexagonal architecture (ports & adapters)

> [!idea] Put your business logic in the middle (the hexagon). Everything it needs from the outside world is described by a **port** (an interface). The real database, API or UI plugs in through an **adapter**.

> [!analogy] A laptop with USB-C ports. The laptop (core) doesn't care whether you plug in a mouse, a monitor or a charger: each device has its own adapter, and the core only knows the port.

Alistair Cockburn, 2005. Picture your application as a core with **ports** on its edge. Anything outside (HTTP, a database, Stripe, a CLI, a test) connects through an **adapter**.

@diagram hexagon | Adapters on the outside translate; the core only sees ports.

- **Driving (primary) side:** who *uses* the app. Adapters call a use case.
- **Driven (secondary) side:** what the app *needs*. The core defines the interface, adapters implement it.

The hexagon shape means nothing; it just says “there is more than one side”.

## The code

Domain has zero imports from the project:

@include examples/hexagonal/domain.py

Ports are `Protocol`s, nothing but shapes:

@include examples/hexagonal/ports.py

The use case only talks to ports:

@include examples/hexagonal/application.py

Adapters hold every outside-world detail:

@include examples/hexagonal/adapters.py

The composition root wires ports to adapters, and **a test enforces the dependency rule**:

@include examples/hexagonal/main.py

Look at what the test did: it exercised the whole place-order flow, including a declined payment, with **no database and no network**.

## Why it pays off

- Test the core in milliseconds with fakes.
- Replace infrastructure (SQLite → Postgres, REST → gRPC, Stripe → Adyen) by writing one adapter.
- Add a second entry point (CLI, queue consumer, scheduled job) without copying logic.

## Costs

- More files and indirection for simple apps.
- Mapping between domain objects and DB/API objects (DTOs) is boilerplate.
- Needs discipline: the rule only holds if something checks it (see `archcheck.py`).

## C# note

Same structure: ports are `interface`s in the Application project, adapters are classes in an Infrastructure project, wiring happens in `Program.cs` with the built-in DI container (`services.AddScoped<IOrderRepository, SqlOrderRepository>()`). Project references enforce the rule at compile time: Domain references nothing.

```csharp
public interface IPaymentGateway { Task ChargeAsync(string customer, int amountCents); } // port (Application)
public sealed class StripePaymentGateway : IPaymentGateway { /* ... */ }                  // adapter (Infrastructure)
```

```quiz
Q: Which is a driven (secondary) port?
- The HTTP controller
+ PaymentGateway, which the core calls to charge a card
- main.py
? Driven ports are what the core needs from outside. Controllers are driving adapters.

Q: How do you test the place-order use case without a database?
- You can't
+ Inject in-memory/fake adapters for the ports
- Mock the Python interpreter
? That is the main payoff of ports and adapters.

Q: Where do ports get connected to adapters?
+ In the composition root (main)
- Inside the domain
- In every use case
? Keeping wiring in one place keeps the core free of concrete choices.
```
