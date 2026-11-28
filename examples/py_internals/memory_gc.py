"""CPython memory management = reference counting (main mechanism) + cyclic garbage collector (backup)."""
import gc
import sys
import weakref


class Node:
    def __init__(self, name: str) -> None:
        self.name = name
        self.other = None


# 1. Reference counting: an object is freed the instant its count hits zero.
a = Node("a")
base = sys.getrefcount(a)          # includes the temporary reference made by the call itself
alias = a
assert sys.getrefcount(a) == base + 1
del alias
assert sys.getrefcount(a) == base

ref = weakref.ref(a)               # weak reference: does NOT keep the object alive
del a
assert ref() is None               # freed immediately - no waiting for a GC pass

# 2. Cycles defeat refcounting: x -> y -> x keeps both counts above zero forever.
gc.disable()
x, y = Node("x"), Node("y")
x.other, y.other = y, x
probe = weakref.ref(x)
del x, y
assert probe() is not None         # leaked: only a cycle keeps it alive
found = gc.collect()               # the cyclic GC finds unreachable cycles and frees them
assert probe() is None and found >= 2
gc.enable()

# 3. Objects are bigger than you think; __slots__ removes the per-instance __dict__.
class Plain:
    def __init__(self): self.a, self.b = 1, 2

class Slotted:
    __slots__ = ("a", "b")
    def __init__(self): self.a, self.b = 1, 2

p, s = Plain(), Slotted()
assert not hasattr(s, "__dict__") and hasattr(p, "__dict__")
print("sizeof plain+dict:", sys.getsizeof(p) + sys.getsizeof(p.__dict__), "| slotted:", sys.getsizeof(s))
print("generation thresholds:", gc.get_threshold())
print("memory_gc OK")
