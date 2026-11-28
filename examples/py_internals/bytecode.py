"""CPython does not run your source. It compiles it to BYTECODE, then a loop executes that."""
import dis


def add_one(x):
    return x + 1


code = add_one.__code__
print("co_varnames:", code.co_varnames)
print("co_consts  :", code.co_consts)
print("raw bytes  :", code.co_code.hex(" "))
print()
dis.dis(add_one)  # human-readable view of the same bytes

ops = [i.opname for i in dis.get_instructions(add_one)]
assert "BINARY_OP" in ops and "RETURN_VALUE" in ops or "RETURN_CONST" in ops

# Why `counter += 1` is not thread-safe: it is several instructions, and a thread switch can happen between them.
def incr(counter):
    counter += 1
    return counter


names = [i.opname for i in dis.get_instructions(incr)]
assert "BINARY_OP" in names and len(names) > 3
print("\nbytecode OK")
