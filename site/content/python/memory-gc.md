# Memory & garbage collection

> [!idea] CPython frees memory using two cooperating mechanisms: **reference counting** (instant, handles almost everything) and a **cyclic garbage collector** (a backup that finds loops reference counting can't).

> [!analogy] Reference counting is a library book with a sign-out sheet: when the last borrower returns it, it goes back on the shelf immediately. The cyclic GC is a librarian who occasionally walks the building looking for groups of books that only reference *each other* and that nobody outside is reading.

@diagram refcount-cycle | Left: the normal case. Right: a cycle keeps both objects alive.

## 1. Reference counting

Every object tracks how many references point to it. Assigning increments; `del`, reassigning, or leaving scope decrements. At **zero** the memory is released **immediately** and deterministically, which is why `with open(...)` and destructors behave predictably.

## 2. The cycle problem and the GC

If `x.other = y` and `y.other = x`, deleting both names leaves each with a count of 1, so neither is freed. The **cyclic GC** (the `gc` module) periodically traverses container objects, finds unreachable cycles, and frees them. It is **generational**: new objects are checked often (gen 0), survivors less so (gen 1, 2), because most objects die young.

Run this and read each assertion:

@include examples/py_internals/memory_gc.py

## 3. Weak references

`weakref.ref(obj)` points to an object **without** keeping it alive. Perfect for caches and observer lists that shouldn't prevent cleanup (`WeakValueDictionary`).

## 4. Object size and `__slots__`

Each normal instance carries a `__dict__`. For millions of small objects, `__slots__` removes it and saves a lot of memory (the script prints the sizes). Dataclasses support `@dataclass(slots=True)`.

## 5. Allocation: pymalloc

Small objects (≤ 512 bytes) come from **pymalloc** arenas and pools, avoiding slow `malloc` calls. Freed memory often stays with the Python process rather than returning to the OS, which is why a process's RSS may not shrink after you free data.

## Finding leaks

> [!warn] Most Python “leaks” are really **objects you still reference**: a global list or cache that grows forever, unclosed resources, or long-lived closures. Look for what holds references first.

| Tool | Use |
| --- | --- |
| `tracemalloc` | snapshot and diff allocations by line |
| `gc.get_objects()`, `objgraph` | who is still alive and why |
| `memray`, `scalene` | modern memory profilers |
| `sys.getsizeof` | shallow size only (doesn't include referenced objects) |

```quiz
Q: When is an object normally freed in CPython?
- At the next garbage collection pass
+ Immediately when its reference count hits zero
- When the program exits
? Refcounting is the main mechanism and it is immediate. The cyclic GC is the backup.

Q: Why can't reference counting alone free two objects that point to each other?
+ Each keeps the other's count above zero even when nothing else uses them
- Python forbids cycles
- Cycles are stored on disk
? That's why the generational cyclic GC exists.

Q: What does __slots__ do?
- Speeds up the GC
+ Removes the per-instance __dict__, saving memory for many small objects
- Makes attributes private
? You trade dynamic attributes for a smaller footprint.
```
