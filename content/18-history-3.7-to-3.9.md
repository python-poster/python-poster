---
num: 3
title: Python 3.7 to 3.9
sub: Dataclasses, the walrus, cleaner generics, and a yearly release
color: #4c5a17
---
# 3.7 | June 2018 | Dataclasses, context variables and guaranteed dict order | 2
## Dataclasses
```py
from dataclasses import dataclass, field

@dataclass(order=True)
class Card:
    rank: int
    suit: str = "hearts"
    notes: list = field(default_factory=list)

Card(7)                      # → Card(rank=7, suit='hearts', notes=[])
Card(2) < Card(3)            # → True
```
The decorator writes `__init__`, `__repr__` and `__eq__` (PEP 557).
## Dict order is official
Insertion order is part of the language, not an accident of CPython.
```py
list({"z": 1, "a": 2})       # → ['z', 'a']
```
## breakpoint()
Drops into the debugger. `PYTHONBREAKPOINT` selects another one, or `0` for none (PEP 553).
## async and await are keywords
They became reserved words. Libraries with a parameter called `async` had to rename it.
## asyncio.run
```py
import asyncio
async def main():
    t = asyncio.create_task(
        asyncio.sleep(0, "hi"))
    return await t
asyncio.run(main())          # → 'hi'
```
## Context variables
`contextvars` keeps state per task, where thread-local storage would leak between coroutines (PEP 567).
## Module-level __getattr__
```text
# mylib.py
def __getattr__(name):
    if name == "old_name":
        warnings.warn("use new_name",
                      DeprecationWarning)
        return new_name
    raise AttributeError(name)
```
## Postponed annotations
`from __future__ import annotations` keeps annotations as strings (PEP 563). Python 3.14 later chose a different design.
## Library
| time.time_ns() :: integer nanoseconds, no rounding
| datetime.fromisoformat() :: parse ISO dates
| importlib.resources :: data files inside packages
| subprocess.run(capture_output=, text=) :: shorter calls
| contextlib.nullcontext :: an optional `with`
| str.isascii() :: fast check
| namedtuple(defaults=) :: default values
## Defaults for named tuples
```py
from collections import namedtuple
P = namedtuple("P", "x y", defaults=[0])
P(5)                         # → P(x=5, y=0)
```
## Speed and tools
- Method calls up to 20% faster.
- `typing` up to 7 times faster, with core support for generics (PEP 560).
- `-X dev` development mode and `-X importtime`.
- UTF-8 mode, `-X utf8`, and better handling of the C locale.
- Calls may have more than 255 arguments.
- `.pyc` files can be checked by hash, for repeatable builds.
# 3.8 | October 2019 | The walrus and positional-only parameters | 2
## Assignment expressions
```py
import re
if (m := re.search(r"\d+", "room 101")):
    print(m[0])              # → 101

data = [1, 5, 8]
[y for x in data if (y := x * 2) > 5]  # → [10, 16]
```
`:=` was the most disputed change in years (PEP 572). After it, Guido van Rossum stepped down and an elected Steering Council took over.
## Positional-only parameters
```py
def pow2(x, /, *, mod=None):
    y = x * x
    return y if mod is None else y % mod

pow2(5, mod=7)               # → 4
pow2(x=5)                    # ! TypeError
```
Names before `/` can be changed later without breaking callers (PEP 570).
## f-strings that explain themselves
```py
user, n = "ada", 41
f"{user=} {n + 1=}"          # → "user='ada' n + 1=42"
```
## Typing grows up
```py
from typing import (Final, Literal, Protocol,
                    TypedDict)

Mode = Literal["r", "w"]
MAX: Final = 10
class Movie(TypedDict):
    title: str
class HasLen(Protocol):
    def __len__(self) -> int: ...
```
## Library
| functools.cached_property :: compute once per instance
| functools.singledispatchmethod :: dispatch in classes
| importlib.metadata :: versions of installed packages
| multiprocessing.shared_memory :: share arrays directly
| math.prod, dist, comb, perm, isqrt :: new functions
| statistics.fmean, NormalDist :: fast mean, distributions
| unittest.mock.AsyncMock :: mock coroutines
| unittest.IsolatedAsyncioTestCase :: async tests
| shlex.join :: the opposite of `split`
| python -m asyncio :: REPL with `await`
```py
import math
math.prod([2, 3, 4]), math.comb(5, 2)  # → (24, 10)
math.dist((0, 0), (3, 4))    # → 5.0
pow(38, -1, 137)             # → 119  (modular inverse)
```
## cached_property
```py
from functools import cached_property
class Data:
    runs = 0
    @cached_property
    def total(self):
        Data.runs += 1
        return 42
d = Data()
d.total + d.total, Data.runs  # → (84, 1)
```
## Syntax touches
- `continue` is allowed in `finally`.
- `reversed()` works on dicts.
- `return 1, *rest` needs no parentheses.
- `x is "text"` gives a `SyntaxWarning`.
## Interpreter
- **Vectorcall**, a faster calling protocol for C code (PEP 590).
- Audit hooks for security monitoring (PEP 578).
- Pickle protocol 5 moves big buffers without copying.
- `PYTHONPYCACHEPREFIX` keeps `.pyc` files elsewhere.
## Changed defaults
- `asyncio.CancelledError` derives from `BaseException`.
- On macOS, `multiprocessing` uses `spawn`.
- On Windows, asyncio uses the proactor loop.
# 3.9 | October 2020 | Dict union, plain generics and a new parser | 2
## Merge dicts with |
```py
a, b = {"x": 1, "y": 2}, {"y": 9}
a | b                        # → {'x': 1, 'y': 9}
a |= b
a                            # → {'x': 1, 'y': 9}
```
## Generics without typing
Standard collections accept type arguments (PEP 585).
```py
def sizes(ws: list[str]) -> dict[str, int]:
    return {w: len(w) for w in ws}
sizes(["a", "bc"])           # → {'a': 1, 'bc': 2}
list[int]                    # → list[int]
```
`typing.List`, `Dict` and similar names became deprecated aliases.
## Drop a prefix or suffix
```py
"test_login".removeprefix("test_")  # → 'login'
"app.py".removesuffix(".py")  # → 'app'
"app.py".strip(".py")        # → 'a'  (the old trap)
```
## Time zones
```py
from datetime import datetime
from zoneinfo import ZoneInfo
t = datetime(2020, 10, 5, 12,
             tzinfo=ZoneInfo("Europe/Paris"))
t.utcoffset().seconds // 3600  # → 2
```
`zoneinfo` reads the system's IANA database (PEP 615).
## Topological sort
```py
from graphlib import TopologicalSorter
deps = {"app": {"lib"}, "lib": {"core"}}
list(TopologicalSorter(deps).static_order())  # → ['core', 'lib', 'app']
```
## A new parser
A PEG parser replaced the LL(1) parser used since the beginning (PEP 617). It made `match` and better error messages possible in 3.10.
## Any expression as a decorator
```py nx
@buttons[0].clicked.connect
def on_click(): ...
```
## Library
| functools.cache :: unlimited `lru_cache`
| asyncio.to_thread :: run blocking code
| typing.Annotated :: metadata on a type
| math.lcm, nextafter, ulp :: more number tools
| random.randbytes :: random bytes
| ast.unparse :: syntax tree back to source
| Path.with_stem, is_relative_to :: path helpers
| concurrent.futures :: `cancel_futures=` at shutdown
```py
import ast, math
ast.unparse(ast.parse("x=( 1+2 )"))  # → 'x = 1 + 2'
math.lcm(4, 6, 10)           # → 60
```
## Yearly releases
From 3.9 a new version arrives every October (PEP 602).
## Under the hood
- More built-ins use vectorcall: `range`, `tuple`, `set`, `list`, `dict`.
- The collector skips a full pass at exit for speed.
- `__file__` of the main script is an absolute path.
- Many modules moved to multi-phase initialisation, a step towards isolated interpreters.
## Last chance for old names
It was the last version to allow `collections.Mapping`. Since 3.10 only `collections.abc.Mapping` works.
