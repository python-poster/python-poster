---
num: 4
title: Python 3.10 to 3.12
sub: Pattern matching, a much faster interpreter, and new syntax for generics
color: #86305a
---
# 3.10 | October 2021 | Structural pattern matching and clearer errors | 2
## match
```py
def where(p):
    match p:
        case (0, 0):
            return "origin"
        case (x, 0):
            return f"on x at {x}"
        case {"x": x, "y": y}:
            return f"mapping {x},{y}"
        case [_, _, *_]:
            return "longer"
        case _:
            return "no idea"

where((0, 0)), where((5, 0))  # → ('origin', 'on x at 5')
where({"x": 1, "y": 2})      # → 'mapping 1,2'
```
It takes data apart by shape, not just by value (PEP 634 to 636).
## X | Y for unions
```py
def f(x: int | str | None = None): ...
isinstance(3, int | str)     # → True
int | None                   # → int | None
```
## Error messages that help
```text
  expected = {9: 1, 18: 2, 19: 2
             ^
SyntaxError: '{' was never closed

  if x = 3:
     ^^^^^
SyntaxError: invalid syntax. Maybe you
meant '==' or ':=' instead of '='?

NameError: name 'pritn' is not defined.
Did you mean: 'print'?
```
## Parentheses in with
```py nx
with (
    open("in.txt") as src,
    open("out.txt", "w") as dst,
):
    dst.write(src.read())
```
## Dataclass slots
```py
from dataclasses import dataclass
@dataclass(slots=True, kw_only=True)
class Point:
    x: int
    y: int = 0
Point(x=1)                   # → Point(x=1, y=0)
Point(1)                     # ! TypeError
```
## Strict zip
```py
list(zip([1, 2], [3], strict=True))  # ! ValueError
```
## Typing
| ParamSpec, Concatenate :: type decorators precisely
| TypeGuard :: write your own narrowing function
| TypeAlias :: mark an alias explicitly
## Library
| itertools.pairwise :: neighbouring pairs
| int.bit_count() :: count the 1 bits
| dataclass(slots=, kw_only=) :: smaller, safer classes
| aiter(), anext() :: asynchronous built-ins
| bisect(key=) :: search by key
| statistics.linear_regression :: and `correlation`
| contextlib.aclosing :: close async generators
| sys.stdlib_module_names :: list of the library
## Also
- `python -m module` starts 1.4 times faster.
- Precise line numbers for debuggers and coverage (PEP 626).
- `EncodingWarning` finds missing `encoding=` (opt-in).
- `distutils` deprecated.
- OpenSSL 1.1.1 or newer required.
# 3.11 | October 2022 | Faster CPython, exception groups and better tracebacks | 2
## 1.25 times faster
Between 10 and 60% faster than 3.10 on the standard benchmarks, 25% on average.
- The **specialising adaptive interpreter** rewrites hot bytecode for the types it sees (PEP 659).
- Python-to-Python calls no longer use the C stack.
- Frames are cheap and created lazily.
- `try` costs almost nothing when no exception occurs.
- Start-up is 10 to 15% faster.
## Exact error locations
```text
  File "calc.py", line 3, in area
    return box["w"]["cm"] * box["h"]["cm"]
           ~~~~~~~~^^^^^^
TypeError: 'NoneType' object is not
subscriptable
```
Carets show which part of the line failed (PEP 657).
## Exception groups
```py
caught = []
try:
    raise ExceptionGroup(
        "two", [ValueError(1), KeyError("k")])
except* ValueError:
    caught.append("value")
except* KeyError:
    caught.append("key")
caught                       # → ['value', 'key']
```
## Notes on exceptions
```py
e = ValueError("bad row")
e.add_note("in file data.csv")
e.__notes__                  # → ['in file data.csv']
```
## TaskGroup and timeout
```py
import asyncio
async def job(n):
    await asyncio.sleep(0)
    return n * 2
async def main():
    async with asyncio.timeout(5):
        async with asyncio.TaskGroup() as tg:
            a = tg.create_task(job(1))
            b = tg.create_task(job(2))
    return [a.result(), b.result()]
asyncio.run(main())          # → [2, 4]
```
## tomllib
```py
import tomllib
tomllib.loads('[tool]\nname = "x"')  # → {'tool': {'name': 'x'}}
```
## StrEnum
```py
from enum import StrEnum, auto
class Mode(StrEnum):
    READ = auto()
f"{Mode.READ}", Mode.READ == "read"  # → ('read', True)
```
## Typing
| Self :: "an instance of this class"
| Required, NotRequired :: keys of a `TypedDict`
| LiteralString :: guard against injection
| TypeVarTuple, Unpack :: variadic generics
| dataclass_transform :: describe similar decorators
| assert_never, reveal_type :: talk to the checker
## Library
| enum.StrEnum, verify, member :: richer enums
| datetime.UTC :: short name for UTC
| datetime.fromisoformat :: most ISO 8601 forms
| re :: atomic groups, possessive quantifiers
| contextlib.chdir :: temporary directory change
| hashlib.file_digest :: hash a file
| math.cbrt, math.exp2 :: new functions
| asyncio.Runner, Barrier :: more control
## Also
- `-P` and `PYTHONSAFEPATH` keep the script folder off `sys.path`.
- Very long `int` to `str` conversions are limited.
- 19 old modules marked for removal in 3.13 (PEP 594).
- `@asyncio.coroutine` and `inspect.getargspec` removed.
# 3.12 | October 2023 | Type parameter syntax, free f-strings and no distutils | 2
## Generics without TypeVar
```py
def first[T](xs: list[T]) -> T:
    return xs[0]

class Box[T]:
    def __init__(self, item: T):
        self.item = item

type Pair[T] = tuple[T, T]
first([3, 4]), Box("a").item  # → (3, 'a')
Pair[int].__args__           # → (<class 'int'>,)
```
Aliases made with `type` are lazy and may refer to themselves (PEP 695).
## f-strings without limits
```py
songs = ["Hey", "Help"]
f"{", ".join(songs)}"        # → 'Hey, Help'
f"{"\n".join(songs)}"        # → 'Hey\nHelp'
f"{f"{f"{1 + 1}"}"}"         # → '2'
```
Same quotes, backslashes, comments and any nesting work, because f-strings are now part of the grammar (PEP 701).
## batched
```py
from itertools import batched
list(batched("abcde", 2))    # → [('a', 'b'), ('c', 'd'), ('e',)]
```
## @override
```py
from typing import override
class Base:
    def load(self): ...
class Child(Base):
    @override                # checker: does Base.load exist?
    def load(self): ...
```
## Typed keyword arguments
```py
from typing import TypedDict, Unpack
class Opts(TypedDict, total=False):
    width: int
    title: str
def draw(**kw: Unpack[Opts]) -> None: ...
```
## A GIL for each interpreter
Subinterpreters can run in parallel, at first only through the C API (PEP 684).
## Better suggestions
```text
NameError: name 'sys' is not defined.
Did you forget to import 'sys'?

NameError: name 'blech' is not defined.
Did you mean: 'self.blech'?
```
## Monitoring and profiling
- `sys.monitoring` gives debuggers events at almost no cost (PEP 669).
- Linux `perf` can show Python function names.
## Faster
- Comprehensions are inlined, up to twice as fast (PEP 709).
- `None` and other constants are **immortal** (PEP 683).
- Some asyncio benchmarks run 75% faster.
## Typing and data model
| @override :: catches misspelt overrides
| **kw: Unpack[TD] :: typed keyword arguments
| __buffer__ :: buffer protocol in Python (PEP 688)
## Library
| Path.walk() :: like `os.walk`, with paths
| pathlib.Path :: can be subclassed
| math.sumprod :: exact dot products
| sum() :: more accurate for floats
| python -m sqlite3 :: an SQL shell
| tarfile filters :: safer extraction
| calendar.Month, Day :: enumerations
## Removed and deprecated
- `distutils`, `asynchat`, `asyncore` and `imp` are gone.
- `venv` no longer installs setuptools.
- Old `unittest` names such as `assertEquals` are gone.
- `"\d"` in a normal string gives a `SyntaxWarning`.
- `datetime.utcnow()` is deprecated: use `now(UTC)`.
