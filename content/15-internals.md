---
num: 15
title: Inside CPython
sub: Bytecode, memory, the garbage collector, the JIT, and how to make code faster
color: #334155
hero: LOAD_FAST_BORROW  0 (x)
cols: 4
shared: yes
---
## From text to execution
@d_tiers
| ~ Tokenizer :: characters to tokens; see `tokenize`
| ~ PEG parser :: tokens to a syntax tree (3.9)
| ~ Compiler :: tree to symbol tables to bytecode
| ~ Evaluation loop :: a stack machine running the bytecode
| ~ Specialiser :: rewrites hot instructions in place (3.11)
| ~ JIT :: turns hot traces into machine code; experimental (3.13)
```py
import ast
tree = ast.parse("x + 1", mode="eval").body
ast.dump(tree.left), ast.dump(tree.op)  # → ("Name(id='x')", 'Add()')
eval(compile("6 * 7", "<demo>", "eval"))  # → 42
```
## Bytecode
CPython is a stack machine. Instructions push, pop and combine values.
```py
import dis
def f(x):
    return x * 2 + 1

for i in dis.get_instructions(f):
    print(i.opname, i.argrepr)
```
@d_stack
| f.__code__.co_code :: raw bytes
| co_consts, co_names, co_varnames :: tables the bytecode refers to
| co_stacksize, co_flags :: stack depth, kind of function
| co_positions() :: source position of each instruction
| python -m dis -C file.py :: also show inline caches
Examples on this poster share their imports. Bytecode changes in every release, so never depend on it. Compiled files live in `__pycache__/name.cpython-315.pyc`.
## The adaptive interpreter
PEP 659: after a few runs an instruction is replaced by a faster version for the types it has seen. If the guess stops being true, it falls back.
```py
def add(a, b):
    return a + b
for _ in range(1000):
    add(1, 2)
ops = [i.opname for i in
       dis.get_instructions(add, adaptive=True)]
"BINARY_OP_ADD_INT" in ops   # → True
```
Code that always sees the same types therefore runs faster.
## The JIT compiler
A copy-and-patch JIT stitches prebuilt machine-code templates together at run time. LLVM is needed only to build Python, not to run it.
| 3.13 :: first version, off by default
| 3.14 :: included, switched off, in Windows and macOS installers
| 3.15 :: new tracing front end, register allocation, LLVM 21
- Enable it with `PYTHON_JIT=1` on a build that includes it.
- The 3.15 documentation reports 7 to 8% faster on x86-64 Linux, and 11 to 12% on Apple silicon against the tail-calling interpreter (geometric means).
- Results vary by program, from about 15% slower to more than twice as fast.
```py
import sys
type(sys._jit.is_available())  # → <class 'bool'>
```
## What an object looks like
@d_pyobject
```py
sys.getsizeof(1), sys.getsizeof([]), sys.getsizeof("")  # → (28, 56, 41)
sys.getsizeof("a" * 100)     # → 141
sys.getsizeof("é" * 100)     # → 157
sys.getsizeof("€" * 100)     # → 258
```
Sizes are for 64-bit builds. Strings use 1, 2 or 4 bytes per character, whichever the widest character needs (PEP 393).
## Reference counting
Every object counts the references to it. At zero, it is freed at once.
```py
import sys
a = []
before = sys.getrefcount(a)
b = a
sys.getrefcount(a) - before  # → 1
del b
sys.getrefcount(a) - before  # → 0
```
- `None`, `True`, small integers and other shared constants are **immortal**: their counts never change (3.12).
- Free-threaded builds use biased and deferred counting to avoid contention.
## The garbage collector
Counting cannot free objects that refer to each other. A cycle collector finds those groups.
@d_gc
```py
import gc, weakref
class Node: pass
gc.collect()
a, b = Node(), Node()
a.other, b.other = b, a
probe = weakref.ref(a)
del a, b
probe() is None              # → False  (cycle keeps it alive)
gc.collect() > 0
probe() is None              # → True
```
- Three generations: new objects are examined most often.
- Python 3.14.0 to 3.14.4 used an incremental collector. It was withdrawn in 3.14.5 because of memory growth, and 3.15 uses the generational one.
| gc.get_threshold() :: when collections start
| gc.freeze() :: exempt everything that exists now
| gc.disable() :: turn the cycle collector off
| gc.get_referrers(x) :: who keeps `x` alive?
| gc.callbacks :: be told about collections
## Weak references
```py
import weakref
class Img: pass
img = Img()
cache = weakref.WeakValueDictionary(logo=img)
"logo" in cache              # → True
del img
"logo" in cache              # → False
```
`weakref.finalize(obj, fn)` is a more dependable clean-up hook than `__del__`.
## Memory allocation
| ~ Arena :: 1 MiB from the operating system
| ~ Pool :: 16 KiB inside an arena, for one size class
| ~ Block :: 16 to 512 bytes; larger requests go to the raw allocator
| ~ mimalloc :: used by free-threaded builds; raw default in 3.15
```py
import tracemalloc
tracemalloc.start()
xs = [str(i) for i in range(10_000)]
size, peak = tracemalloc.get_traced_memory()
size > 400_000               # → True
tracemalloc.take_snapshot().statistics("lineno")[:1] != []  # → True
tracemalloc.stop()
```
## Interning and identity
```py
a = 256; b = int("256")
a is b                       # → True  (small ints are shared)
x = "".join(["hel", "lo"])
x is "hello", x == "hello"   # → (False, True)
sys.intern(x) is sys.intern("hello")  # → True
```
These are implementation details. Compare with `==`.
## How dict and list grow
- A dict is a sparse index table plus a dense array of entries in insertion order. That is why order is kept.
- Instances of one class share their key table, so many objects with the same attributes stay small (PEP 412).
- A list is an array of pointers that over-allocates by about one eighth, so `append` is O(1) on average.
- `str` hashes are randomised for each process. `int` hashes are not.
```py
hash(-1), hash(2**61 - 1), hash(1.5) == hash(3/2)  # → (-2, 0, True)
sizes = {sys.getsizeof([0] * n) for n in (0, 1, 2)}
sorted(sizes)                # → [56, 64, 72]
```
## Frames
Each call has a frame holding locals, the value stack and the instruction pointer. Frame objects are created only on demand (3.11).
```py
def who():
    return sys._getframe(1).f_code.co_name
def caller():
    return who()
caller()                     # → 'caller'
```
Python-to-Python calls do not use the C stack (3.11).
## Measure first
```sh
python -m timeit -s "d = {1: 2}" "d[1]"
python -m profiling.sampling run app.py
python -m profiling.sampling attach PID
python -m profiling.tracing app.py
python -X importtime app.py
```
### Tachyon, the sampling profiler (3.15)
| attach PID :: profile a running process, unmodified
| dump PID :: print its stacks once
| --mode wall cpu gil exception :: what to measure
| --flamegraph --heatmap :: interactive HTML reports
| --gecko --pstats --collapsed :: for other tools
| --live :: a view like `top`
| --async-aware :: group stacks by task
It can sample up to a million times a second with almost no effect on the target.
Linux `perf` sees Python functions with `-X perf`. Debuggers can attach safely through `sys.remote_exec(pid, script)` (3.14).
## Making code faster
- Choose the right data structure: `set` and `dict` lookups beat scanning a list.
- Let C do the loop: `sum`, `sorted`, `str.join`, comprehensions, `itertools`.
- Cache pure functions with `functools.cache`.
- Read big files lazily, line by line.
- Use local variables in the tightest loops.
- Make start-up quicker with `lazy import`.
- Use NumPy or Polars for arrays and tables.
- Move hot spots to Cython, Rust (PyO3), C or Numba.
```py
from timeit import timeit
slow = timeit("99 in x", "x = list(range(100))", number=20000)
fast = timeit("99 in x", "x = set(range(100))", number=20000)
slow > fast                  # → True
```
## Extending with C
```text
static PyObject *
add(PyObject *self, PyObject *const *args, Py_ssize_t n)
{
    long a = PyLong_AsLong(args[0]);
    long b = PyLong_AsLong(args[1]);
    if (PyErr_Occurred()) return NULL;
    return PyLong_FromLong(a + b);
}
```
|= API tier :: Promise
| Limited, abi3 :: one build works on later versions
| abi3t :: the same for free-threaded builds (3.15)
| Public :: source compatible; rebuild for each version
| PyUnstable_* :: may change in any feature release
| _Py* :: private
### ctypes: call C without compiling
```py
import ctypes
libc = ctypes.CDLL(None)     # Linux and macOS
libc.abs(-5)                 # → 5
```
## Hooks
| sys.monitoring :: cheap events for tools (3.12)
| sys.settrace, sys.setprofile :: older tracing hooks
| sys.addaudithook(f) :: watch sensitive operations (3.8)
| sys.setswitchinterval(s) :: how often threads take turns
| sys.flags, sys.implementation :: how this Python was started
