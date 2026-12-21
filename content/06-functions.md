---
num: 6
title: Functions & Scope
sub: Parameters, closures, decorators and the tools that work on functions
color: #9a4a12
hero: def f(a, /, b, *, c):
cols: 4
---
## Defining a function
```py
def greet(name: str, punct: str = "!") -> str:
    """Return a friendly greeting."""
    return f"Hello, {name}{punct}"

greet("Ada")                 # → 'Hello, Ada!'
greet("Bo", punct="?")       # → 'Hello, Bo?'
greet.__doc__                # → 'Return a friendly greeting.'
greet.__defaults__           # → ('!',)
```
- `def` is an executable statement: it creates a function object and binds it to a name.
- Without `return`, a function returns `None`.
- To return several values, return a tuple: `return lo, hi`.
- Annotations are not enforced. Since 3.14 they are evaluated only when something asks for them.
## The five kinds of parameter
@d_params
```py
def f(a, b, /, c, *args, d, e=5, **kw):
    return a, b, c, args, d, e, kw

f(1, 2, 3, d=4)              # → (1, 2, 3, (), 4, 5, {})
f(1, 2, c=3, d=4, z=9)       # → (1, 2, 3, (), 4, 5, {'z': 9})
f(1, 2, 3, 8, 9, d=4)        # → (1, 2, 3, (8, 9), 4, 5, {})
f(1, b=2, c=3, d=4)          # ! TypeError
f(1, 2, 3)                   # ! TypeError
```
| before / :: positional only; names stay private to you
| between / and * :: positional or keyword
| *args :: extra positional arguments, as a tuple
| after * or *args :: keyword only
| **kwargs :: extra keyword arguments, as a dict
Use `/` when names carry no meaning, and `*` to force readable calls such as `sort(reverse=True)`.
## Calling
```py
def area(w, h):
    return w * h

size = (3, 4)
opts = {"w": 2, "h": 5}
area(*size), area(**opts)    # → (12, 10)
area(*[1], **{"h": 7})       # → 7
print(*"abc", sep="-")       # → a-b-c
```
Arguments are evaluated left to right, then bound to parameters. The function receives the **same objects**, not copies:
```py
def change(items, n):
    items.append(1)          # caller sees this
    n += 1                   # rebinds the local name only

xs, n = [], 0
change(xs, n)
xs, n                        # → ([1], 0)
```
## The mutable default trap
Defaults are evaluated once, when `def` runs, then shared by every call.
```py
def bad(x, acc=[]):
    acc.append(x)
    return acc

bad(1), bad(2)               # → ([1, 2], [1, 2])

def good(x, acc=None):
    if acc is None:
        acc = []
    acc.append(x)
    return acc

good(1), good(2)             # → ([1], [2])
```
When `None` is a valid argument, use a sentinel (built in since 3.15):
```py
MISSING = sentinel("MISSING")

def lookup(d, key, default=MISSING):
    if key in d:
        return d[key]
    if default is MISSING:
        raise KeyError(key)
    return default

lookup({}, "a", None) is None  # → True
MISSING                      # → MISSING
```
## Name lookup: LEGB
@d_legb
```py
x = "global"

def outer():
    x = "enclosing"
    def inner():
        return x             # nearest enclosing x
    return inner()

outer()                      # → 'enclosing'
```
Assigning to a name anywhere in a function makes it local throughout:
```py
count = 0
def bump():
    count += 1
bump()                       # ! UnboundLocalError

def bump_ok():
    global count
    count += 1
bump_ok()
count                        # → 1
```
- `if`, `for`, `while` and `with` blocks do **not** create a scope.
- Functions, lambdas, classes, comprehensions and type parameter lists do.
- Methods do not see names in the class body. Use `self.name` or `Class.name`.
- `globals()` is the module's dict. `locals()` in a function returns a fresh snapshot (3.13).
## Closures
An inner function remembers the variables it uses, even after the outer function has returned.
```py
def counter():
    n = 0
    def step():
        nonlocal n           # rebind, not shadow
        n += 1
        return n
    return step

tick = counter()
tick(), tick()               # → (1, 2)
tick.__closure__[0].cell_contents  # → 2
```
Closures capture variables, not values:
```py
fs = [lambda: i for i in range(3)]
[f() for f in fs]            # → [2, 2, 2]
fs = [lambda i=i: i for i in range(3)]
[f() for f in fs]            # → [0, 1, 2]
```
## lambda
A lambda is an anonymous function limited to one expression.
```py
square = lambda x: x * x     # better as def
pairs = [(1, "b"), (2, "a")]
sorted(pairs, key=lambda p: p[1])  # → [(2, 'a'), (1, 'b')]
(lambda a, *r, k=0: (a, r, k))(1, 2, k=3)  # → (1, (2,), 3)
```
## Functions are objects
Store them, pass them, return them, add attributes to them.
```py
ops = {"+": lambda a, b: a + b, "max": max}
ops["+"](2, 3), ops["max"](2, 3)  # → (5, 3)

def apply(fn, *args):
    return fn(*args)

apply(str.upper, "hi")       # → 'HI'
list(map(len, ["a", "bb"]))  # → [1, 2]
list(filter(None, [0, 1, "", "x"]))  # → [1, 'x']
```
## Decorators
`@deco` above `def f` means `f = deco(f)`. A decorator takes a function and returns its replacement.
@d_decorator
```py
import functools

def logged(fn):
    @functools.wraps(fn)     # keep name and docstring
    def wrapper(*args, **kwargs):
        result = fn(*args, **kwargs)
        log.append(f"{fn.__name__}{args} = {result}")
        return result
    return wrapper

log = []

@logged
def add(a, b):
    return a + b

add(2, 3), log               # → (5, ['add(2, 3) = 5'])
```
### With arguments: one more layer
```py
def retry(times, on=Exception):
    def decorate(fn):
        @functools.wraps(fn)
        def wrapper(*a, **k):
            for attempt in range(times):
                try:
                    return fn(*a, **k)
                except on:
                    if attempt == times - 1:
                        raise
        return wrapper
    return decorate

tries = []

@retry(3, on=ValueError)
def flaky():
    tries.append(1)
    if len(tries) < 3:
        raise ValueError
    return "ok"

flaky(), len(tries)          # → ('ok', 3)
```
- Stacked decorators apply from the bottom up.
- Any expression may follow `@` (3.9).
- Classes can be decorated too, as `@dataclass` does.
## Decorators you get for free
| @property :: a method read as an attribute
| @classmethod :: receives the class first
| @staticmethod :: receives nothing extra
| @functools.cache :: remember every result
| @functools.lru_cache(maxsize=128) :: remember recent results
| @functools.cached_property :: compute once per instance
| @functools.singledispatch :: choose by the first argument's type
| @functools.total_ordering :: fill in comparison methods
| @contextlib.contextmanager :: generator to context manager
| @dataclasses.dataclass :: generate `__init__` and friends
| @enum.unique :: forbid duplicate values
| @abc.abstractmethod :: must be overridden
| @typing.overload, @typing.override :: hints for type checkers
| @warnings.deprecated("msg") :: warn callers (3.13)
| @atexit.register :: run at interpreter exit
## functools
```py
import functools as ft

@ft.cache
def fib(n):
    return n if n < 2 else fib(n - 1) + fib(n - 2)

fib(80)                      # → 23416728348467685
fib.cache_info().misses      # → 81

hex_int = ft.partial(int, base=16)
hex_int("ff")                # → 255
minus5 = ft.partial(pow, ft.Placeholder, 2)
minus5(9)                    # → 81  (Placeholder: 3.14)
ft.reduce(lambda a, b: a * b, [1, 2, 3, 4], 1)  # → 24

@ft.singledispatch
def show(x): return f"object {x}"
@show.register
def _(x: int): return f"int {x}"
@show.register
def _(x: list | tuple): return f"{len(x)} items"

show(5), show([1, 2])        # → ('int 5', '2 items')
```
Cached arguments must be hashable. A cache on a method keeps its instances alive.
## Recursion
```py
def flatten(x):
    if isinstance(x, list):
        return [z for y in x for z in flatten(y)]
    return [x]

flatten([1, [2, [3]], 4])    # → [1, 2, 3, 4]

import sys
sys.getrecursionlimit()      # → 1000
def forever(): return forever()
forever()                    # ! RecursionError
```
CPython does not optimise tail calls in your code, so prefer a loop or an explicit stack for deep recursion.
## Introspection
```py
import inspect
def f(a, /, b: int = 2, *, c): ...
sig = inspect.signature(f)
str(sig)                     # → '(a, /, b: int = 2, *, c)'
sig.parameters["a"].kind.name  # → 'POSITIONAL_ONLY'
sig.bind(1, c=3).arguments   # → {'a': 1, 'c': 3}
f.__code__.co_varnames       # → ('a', 'b', 'c')
f.__annotations__            # → {'b': <class 'int'>}
```
## Built-in functions
~ abs aiter all anext any ascii bin bool breakpoint bytearray bytes callable chr classmethod compile complex delattr dict dir divmod enumerate eval exec filter float format frozendict frozenset getattr globals hasattr hash help hex id input int isinstance issubclass iter len list locals map max memoryview min next object oct open ord pow print property range repr reversed round sentinel set setattr slice sorted staticmethod str sum super tuple type vars zip
New in 3.15: `frozendict` and `sentinel`. Never call `eval` or `exec` on untrusted text.
