# CPython & the interpreter

> [!idea] “Python” is a language; **CPython** is the program (written in C) that runs it. It doesn't interpret your text directly: it **compiles** source into **bytecode**, then a virtual machine executes that bytecode one instruction at a time.

@diagram python-pipeline | What happens when you run `python app.py`.

## Implementations

| Name | Notes |
| --- | --- |
| **CPython** | The reference implementation. What `python` means 99% of the time |
| PyPy | JIT-compiled; often much faster for long-running pure-Python code |
| Jython / IronPython | JVM / .NET; largely stale |
| MicroPython | Microcontrollers |
| GraalPy | On GraalVM |

## The pipeline

1. **Parse** source to an AST (abstract syntax tree).
2. **Compile** the AST to **bytecode**: compact instructions like `LOAD_FAST`, `BINARY_OP`, `RETURN_VALUE`.
3. **Cache** bytecode in `__pycache__/*.pyc` so imports skip steps 1-2 next time.
4. **Execute** in the **eval loop**: a giant C `switch` over opcodes using a value **stack** and **frames** (one per function call).

You can look at the bytecode yourself:

@include examples/py_internals/bytecode.py

> [!try] Run it, then add a loop or an `if` to `add_one` and re-run to see new opcodes (`FOR_ITER`, `POP_JUMP_IF_FALSE`). Reading bytecode demystifies “why is this slow?” and “why isn't this atomic?”.

## Everything is an object

Integers, functions, classes, modules: all are `PyObject*` in C with a type pointer and a refcount. Consequences:

- Even `1 + 2` allocates/looks up objects and dispatches dynamically, which is why pure-Python loops are slow compared with C.
- Names are just dictionary lookups (`globals()`, instance `__dict__`).
- Functions are objects you can pass around, and they carry `__code__`, `__defaults__`, closures.

## Speed-ups in modern CPython

- **3.11:** the *specializing adaptive interpreter* rewrites hot bytecode into type-specific fast paths. Roughly 25% faster on average.
- **3.12-3.14:** better comprehension/inlining, an experimental **JIT** (copy-and-patch) you can opt in to, and the free-threaded build (see [GIL](#/python/gil)).

## Imports

`import x` searches `sys.modules` (cache), then `sys.path` finders; it executes the module's top-level code **once** and stores the result. See [packaging](#/python/packaging).

## Tools to look under the hood

| Tool | Use |
| --- | --- |
| `dis.dis(fn)` | disassemble bytecode |
| `python -X importtime app.py` | what's slow to import |
| `cProfile`, `py-spy` | where time is spent |
| `tracemalloc` | where memory is allocated |
| `sys.getrefcount`, `gc` | memory behavior ([next page](#/python/memory-gc)) |

```quiz
Q: What does CPython actually execute?
- Your source text, line by line
+ Bytecode produced from your source
- Machine code produced ahead of time
? Source is compiled to bytecode (cached in .pyc), then the eval loop runs it.

Q: What is a .pyc file?
- A compiled executable
+ Cached bytecode so the next import can skip parsing and compiling
- A Python config file
? It lives in __pycache__ and is regenerated when the source changes.

Q: Why is `counter += 1` not atomic?
+ It compiles to several bytecode instructions, and a thread switch can occur between them
- Python integers are mutable
- The GIL is disabled for integers
? Load, add, store are separate steps; see it with dis.
```
