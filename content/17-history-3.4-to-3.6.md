---
num: 2
title: Python 3.4 to 3.6
sub: asyncio, pathlib, type hints, async and await, and f-strings
color: #245b73
---
# 3.4 | March 2014 | A library release: asyncio, enum, pathlib, pip | 2
## No new syntax
All the changes are in the library and the interpreter.
## asyncio
An event loop, futures, tasks, streams and subprocesses in the standard library (PEP 3156). It began as a provisional module based on `yield from`.
```text
@asyncio.coroutine          # style of 3.4,
def wait():                 # removed in 3.11
    yield from asyncio.sleep(1)
```
## pathlib
```py
from pathlib import PurePosixPath as P
p = P("/srv") / "app" / "main.py"
p.name, p.suffix, str(p.parent)  # → ('main.py', '.py', '/srv/app')
```
## enum
```py
from enum import Enum
class Color(Enum):
    RED = 1
    BLUE = 2
Color(1), Color["BLUE"].value  # → (<Color.RED: 1>, 2)
```
## statistics
```py
import statistics
statistics.median([1, 9, 4])  # → 4
```
## pip included
Installers bootstrap `pip` through the new `ensurepip` module (PEP 453). Virtual environments contain it as well.
## More new modules
| tracemalloc :: find out where memory was allocated
| selectors :: high-level I/O multiplexing
| ensurepip :: install pip offline
## functools
```py
from functools import singledispatch

@singledispatch
def kind(x): return "other"
@kind.register(int)
def _(x): return "int"
kind(1), kind("a")           # → ('int', 'other')
```
`partialmethod` arrived too, for use inside classes.
## Library
| contextlib.suppress :: ignore chosen exceptions
| contextlib.redirect_stdout :: capture output
| min(), max() :: `default=` for empty iterables
| pickle protocol 4 :: very large objects, more types
| multiprocessing :: `spawn` and `forkserver` start methods
| email.message.EmailMessage :: a simpler message API
| hashlib.pbkdf2_hmac :: password-based key derivation
| glob.escape :: match special characters literally
| importlib.reload :: moved from `imp`
## Security
- New file descriptors are not inherited by child processes (PEP 446).
- Strings hash with SipHash (PEP 456).
- TLS 1.1 and 1.2, server-side SNI, certificate checks across the library.
- `-I` starts Python in isolated mode.
## Interpreter
- Objects with `__del__` in reference cycles can be collected (PEP 442).
- Module globals are no longer set to `None` at exit in most cases.
- Argument Clinic gives built-ins proper signatures.
- Memory allocators can be replaced (PEP 445).
# 3.5 | September 2015 | async and await, type hints, the @ operator | 2
## async and await
Coroutines got their own syntax (PEP 492), with `async for` and `async with`.
```py
import asyncio

async def double(x):
    await asyncio.sleep(0)
    return x * 2

async def main():
    return await asyncio.gather(
        double(1), double(2))

asyncio.run(main())          # → [2, 4]
```
`asyncio.run` itself came in 3.7.
## Type hints
The `typing` module gave function annotations a standard meaning for tools (PEP 484).
```py
from typing import Optional

def find(name: str,
         limit: int = 10) -> Optional[str]:
    return name[:limit] or None

find("python", 2)            # → 'py'
```
## Matrix multiplication
`a @ b` calls `__matmul__` (PEP 465). NumPy adopted it at once.
```py
class V:
    def __init__(self, *x): self.x = x
    def __matmul__(self, o):
        pairs = zip(self.x, o.x)
        return sum(a * b for a, b in pairs)
V(1, 2) @ V(3, 4)            # → 11
```
## Unpack anywhere
```py
[*range(3), *[9]]            # → [0, 1, 2, 9]
{**{"a": 1}, "b": 2}         # → {'a': 1, 'b': 2}
print(*[1], *[2, 3])         # → 1 2 3
```
Several `*` and `**` are allowed in one call or display (PEP 448).
## subprocess.run
One function replaced `call`, `check_call` and `check_output` for most uses.
```py
import subprocess, sys
cmd = [sys.executable, "-c", "print(5)"]
r = subprocess.run(cmd, stdout=subprocess.PIPE)
r.stdout, r.returncode       # → (b'5\n', 0)
```
## bytes formatting returns
```py
b"id=%d;" % 7                # → b'id=7;'
b"\xff\x01".hex()            # → 'ff01'
```
## Library
| os.scandir() :: makes `os.walk` 3 to 20 times faster
| math.isclose() :: compare floats safely
| math.gcd, math.inf, math.nan :: new names
| Path.read_text, write_text :: whole files in one call
| Path.home() :: the user's folder
| json.JSONDecodeError :: precise error position
| http.HTTPStatus :: named status codes
| zipapp :: build runnable `.pyz` archives
| OrderedDict in C :: 4 to 100 times faster
| lru_cache in C :: much faster
## Behaviour
- A `StopIteration` that escapes inside a generator can become a `RuntimeError` (PEP 479, opt-in; always on since 3.7).
- `RecursionError` is a separate exception.
- System calls interrupted by a signal are retried automatically (PEP 475).
- `.pyo` files are gone; optimised files are tagged `.opt-1.pyc`.
- SSLv3 is disabled.
## Windows
A new installer installs for one user by default and no longer needs administrator rights. Builds use Visual C++ 14.
## New abstract types
`collections.abc` gained `Generator`, `Awaitable`, `Coroutine`, `AsyncIterable` and `AsyncIterator`.
# 3.6 | December 2016 | f-strings, and dicts that keep their order | 2
## f-strings
```py
name, n = "Ada", 3.14159
f"{name!r}: {n:.2f}"         # → "'Ada': 3.14"
f"{n * 2:{8}.{3}}|"          # → '    6.28|'
```
Expressions are evaluated where they stand (PEP 498). They quickly became the usual way to format text.
## Readable numbers
```py
1_000_000 == 10**6           # → True
0xFF_FF, f"{1234567:_}"      # → (65535, '1_234_567')
```
## Variable annotations
```py
from typing import Dict, NamedTuple

scores: Dict[str, int] = {}
count: int                   # no value yet

class Point(NamedTuple):
    x: int
    y: int = 0
Point(1)                     # → Point(x=1, y=0)
```
## Asynchronous generators
`yield` inside `async def`, and `async for` inside comprehensions (PEP 525, PEP 530).
```py
import asyncio
async def count(n):
    for i in range(n):
        yield i
async def main():
    return [i async for i in count(3)]
asyncio.run(main())          # → [0, 1, 2]
```
## Compact, ordered dict
The new `dict` uses 20 to 25% less memory and keeps insertion order. That was an implementation detail in 3.6 and a promise from 3.7. The order of `**kwargs` and class attributes was guaranteed at once.
## Simpler class customisation
`__init_subclass__` and `__set_name__` replace many metaclasses (PEP 487).
```py
class Base:
    subs = []
    def __init_subclass__(cls, **kw):
        super().__init_subclass__(**kw)
        Base.subs.append(cls.__name__)
class A(Base): pass
Base.subs                    # → ['A']
```
## secrets
```py
import secrets
len(secrets.token_bytes(16))  # → 16
```
Use it, not `random`, for passwords and tokens.
## Library
| os.fspath, os.PathLike :: paths accepted everywhere (PEP 519)
| enum.auto, Flag, IntFlag :: easier enumerations
| asyncio :: no longer provisional
| hashlib :: BLAKE2, SHA-3, SHAKE, scrypt
| random.choices() :: weighted picks
| datetime fold :: repeated hour at clock changes
| ModuleNotFoundError :: subclass of `ImportError`
| tracemalloc :: much better reports
## Platform
- Windows: UTF-8 for file names and the console (PEP 528, 529).
- `PYTHONMALLOC=debug` helps to find memory errors.
- DTrace and SystemTap probes.
- A hook for evaluating frames (PEP 523) opened the door to outside JITs.
