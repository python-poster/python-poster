---
num: 5
title: Python 3.13 to 3.15
sub: Life without the GIL, a JIT, template strings, lazy annotations and lazy imports
color: #3a3f8f
---
# 3.13 | October 2024 | A new REPL, and experiments with free threading and a JIT | 2
## A modern interactive shell
- Edit whole blocks, with history that keeps them intact.
- Colour in prompts and tracebacks.
- `exit`, `quit` and `help` work without parentheses.
- F1 for help, F2 for history, F3 to paste.
## Free threading (experimental)
A separate build can run without the global interpreter lock, so threads run in parallel (PEP 703).
```text
$ python3.13t -c "import sys
> print(sys._is_gil_enabled())"
False
```
## A JIT compiler (experimental)
A copy-and-patch JIT can be compiled in (PEP 744). It was off by default and the gains were modest.
## copy.replace
```py
import copy, datetime
d = datetime.date(2024, 10, 7)
copy.replace(d, year=2025)   # → datetime.date(2025, 10, 7)
```
It works with any class that defines `__replace__`.
## Defined behaviour for locals()
In a function, each call returns an independent snapshot. Debuggers can write through `frame.f_locals` (PEP 667).
## Typing
```py
from typing import (TypeIs, ReadOnly,
                    TypedDict)
from warnings import deprecated

class Box[T = int]: ...      # default (PEP 696)

def is_str(x: object) -> TypeIs[str]:
    return isinstance(x, str)

class User(TypedDict):
    id: ReadOnly[int]

@deprecated("use new_api")   # PEP 702
def old_api(): ...
```
## Errors that spot shadowed modules
```text
AttributeError: module 'random' has no
attribute 'randint' (consider renaming
'/home/me/random.py' since it has the same
name as the standard library module named
'random' and prevents importing that
standard library module)
```
## Library
| queue.Queue.shutdown() :: end a queue cleanly
| argparse deprecated= :: mark old options
| dbm.sqlite3 :: the default `dbm` format
| base64.z85encode :: Z85 encoding
| math.fma :: fused multiply-add
| os.process_cpu_count() :: CPUs you may use
| python -m random :: random picks in the shell
| PythonFinalizationError :: work attempted at exit
## The dead batteries leave
19 modules removed (PEP 594):
~ aifc audioop cgi cgitb chunk crypt imghdr mailcap msilib nis nntplib ossaudiodev pipes sndhdr spwd sunau telnetlib uu xdrlib
`2to3` and `lib2to3` went as well.
## Also
- Docstrings lose their common indentation, which saves memory.
- iOS and Android are supported platforms (tier 3).
- Bug fixes now last two years for each version.
- Stricter certificate checks by default in `ssl`.
# 3.14 | October 2025 | Template strings, lazy annotations, official free threading | 2
## Template strings
```py
from string.templatelib import Template
user = "Ada"
t = t"Hello {user}!"
isinstance(t, Template)      # → True
t.strings, t.values          # → (('Hello ', '!'), ('Ada',))
```
A `t` prefix keeps text and values apart, so libraries can escape SQL or HTML safely (PEP 750).
## Annotations are evaluated lazily
```py
class Node:
    next: Node | None        # no quotes needed

import annotationlib as al
fmt = al.Format.STRING
al.get_annotations(Node, format=fmt)  # → {'next': 'Node | None'}
```
Faster definitions and easy forward references (PEP 649, PEP 749).
## Free threading is supported
No longer experimental, still a separate build (PEP 779). Single-threaded code pays about 5 to 10%.
## Subinterpreters in Python
```py
from concurrent import interpreters
i = interpreters.create()
i.call(divmod, 17, 5)        # → (3, 2)
i.close()
```
Real parallelism in one process (PEP 734), also through `InterpreterPoolExecutor`.
## except without brackets
```py
try:
    int("x")
except ValueError, TypeError:
    print("caught")          # → caught
```
Brackets are still needed with `as` (PEP 758).
## Spelling help for keywords
```text
>>> whille True:
SyntaxError: invalid syntax. Did you mean
'while'?
```
## Look inside live processes
- `python -m pdb -p PID` attaches a debugger (PEP 768).
- `python -m asyncio ps PID` and `pstree PID` list tasks.
## Zstandard
```py
from compression import zstd
data = b"abc" * 100
zstd.decompress(zstd.compress(data)) == data  # → True
```
## Library
| Path.copy(), Path.move() :: whole trees too
| functools.Placeholder :: gaps in `partial`
| uuid.uuid7() :: identifiers that sort by time
| heapq.heappush_max :: max-heaps
| map(strict=True) :: check the lengths
| annotationlib :: read annotations safely
| unittest :: `assertStartsWith`, `assertHasAttr`
## Also
- Syntax highlighting in the REPL; colour in many tools.
- A tail-calling interpreter: 3 to 5% faster with some compilers.
- `forkserver` became the default start method on Linux.
- `return` inside `finally` gives a `SyntaxWarning` (PEP 765).
- An incremental garbage collector shipped in 3.14.0 and was withdrawn in 3.14.5.
- Windows and macOS installers include the JIT, switched off.
# 3.15 | October 2026 | Lazy imports, frozendict, UTF-8 by default | 2
## Lazy imports
```py
import sys
lazy import colorsys
"colorsys" in sys.modules    # → False
colorsys.rgb_to_hls(0, 0, 0)[1]  # → 0.0
"colorsys" in sys.modules    # → True
```
A module loads when its name is first used, so large programs start faster (PEP 810). `-X lazy_imports=all` applies it everywhere it can.
## frozendict
```py
d = frozendict(x=1, y=2)
hash(d) == hash(frozendict(y=2, x=1))  # → True
d["z"] = 3                   # ! TypeError
```
An immutable built-in mapping, usable as a key (PEP 814).
## sentinel
```py
MISSING = sentinel("MISSING")
def get(d, k, default=MISSING):
    if default is MISSING:
        return d[k]
    return d.get(k, default)
MISSING                      # → MISSING
get({}, "a", None) is None   # → True
```
## Unpacking in comprehensions
```py
rows = [[1, 2], [3]]
[*r for r in rows]           # → [1, 2, 3]
{**d for d in [{"a": 1}, {"b": 2}]}  # → {'a': 1, 'b': 2}
```
## UTF-8 everywhere
`open()` uses UTF-8 when no encoding is given, on every system (PEP 686). `encoding="locale"` gives the old choice.
## Tachyon
`profiling.sampling` profiles live processes with almost no overhead, up to a million samples a second (PEP 799). `profiling.tracing` is the new home of `cProfile`.
```sh
python -m profiling.sampling attach PID
python -m profiling.sampling run app.py
```
## A stronger JIT
Upgraded tracing and register allocation: 7 to 8% faster on x86-64 Linux, 11 to 12% on Apple silicon against the tail-calling interpreter. Still experimental.
## Hints for other languages
```text
>>> [1, 2].push(3)
AttributeError: 'list' object has no
attribute 'push'. Did you mean '.append'?
```
## Typing
| TypeForm :: values that are types (PEP 747)
| TypedDict closed=, extra_items= :: control extra keys (PEP 728)
| @disjoint_base :: classes that cannot combine (PEP 800)
## Library
| math.integer :: integer functions (PEP 791)
| TaskGroup.cancel() :: stop early
| bytearray.take_bytes() :: hand over without a copy
| json array_hook= :: choose the array type
| re.prefixmatch() :: clearer name for `match`
| unicodedata.iter_graphemes() :: visible characters
| tomllib :: TOML 1.1
| threading.serialize_iterator :: share iterators
## For extension authors
- `abi3t`: one stable ABI for free-threaded builds (PEP 803).
- Frame pointers are on by default, so profilers see complete stacks (PEP 831).
- Package start-up code moves to `.start` files (PEP 829).
## Removed and deprecated
- `sre_compile`, `sre_parse` and `sre_constants` are gone, as is `http.server`'s CGI support.
- `profile` is deprecated, to be removed in 3.17.
