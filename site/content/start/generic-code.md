# What is “generic” code?

> [!idea] "Generic" means: write a pattern **once**, so new needs are met by **adding** code, not **editing** existing code. That is what keeps a codebase easy to change.

> [!analogy] A power strip. You don't rewire the wall for each new gadget: the strip defines one standard socket and anything with the right plug works.

“Make the code generic” means: **write the pattern once, so that new needs are met by adding code, not by editing existing code.** It shows up at three levels.

## 1. Generic types: one class, many entities

```python
class InMemoryRepository(Generic[T]): ...
customers: InMemoryRepository[Customer]
products:  InMemoryRepository[Product]
```

No `CustomerRepository`, `ProductRepository`, `OrderRepository` copy-pastes.

## 2. Generic seams: depend on a shape, not a concrete thing

A `Protocol` (an interface) describes *what you need*. Anything with that shape plugs in: a dict, SQLite, Postgres, a fake for tests. Code that uses the protocol never changes when storage does.

## 3. Generic extension points: add a file, edit nothing

A registry plus a decorator means a new feature is a new function. There is no central `if/elif` chain to modify, which is where merge conflicts and regressions come from.

@include examples/generic/repository.py

@include examples/generic/registry.py

@include examples/generic/main.py

## Don't over-do it

> **Rule of three.** Generalize when you see the *third* copy, not the first. Premature abstraction is as painful as duplication. Prefer small, obvious seams (a Protocol with 2 methods) over frameworks.

## The conventions this site follows (for humans and AI agents)

| Convention | Why it keeps changes small |
| --- | --- |
| Content is data (`manifest.json` + `.md`) | New topic = new file + one line |
| The app shell knows nothing about topics | Shell never needs editing for content |
| One example per folder, with `main.py` + asserts | Examples can't rot silently |
| Each architecture example is self-contained | Change one without touching the others |
| Dependencies point inward, and a test enforces it | Core logic stays free of framework churn |
| No third-party packages, no build step | Nothing to upgrade or break |

```quiz
Q: You need a repository for a new Product entity. In well-factored generic code you...
- Copy-paste OrderRepository and rename it
+ Reuse InMemoryRepository[Product]
- Add an if/elif to the existing repository
? One generic class serves every entity, so nothing existing changes.

Q: What makes a registry/plugin pattern good for future changes?
- It reduces the number of files
+ A new feature is a new file, with no central switch to edit
- It makes code run faster
? Adding without editing means fewer merge conflicts and regressions.

Q: When should you introduce a generic abstraction?
- Before writing any code
+ When you see the third copy of the same pattern
- Never
? Early abstractions guess wrong. Wait until the pattern is real.
```
