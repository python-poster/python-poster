---
num: 1
title: Python 3.0 to 3.3
sub: The clean break with Python 2, and the years of catching up
color: #7a3b12
---
# 3.0 | December 2008 | The one release that broke compatibility on purpose | 2
## Why it happened
Python 3.0 removed old mistakes that could not be fixed compatibly. Its guiding rule was to reduce duplicate ways of doing things.
## Text is Unicode
`str` holds text and `bytes` holds data. Mixing them is an error, not a guess.
```py
len("é"), len("é".encode())  # → (1, 2)
"a" + b"b"                   # ! TypeError
```
The default source encoding became UTF-8, and identifiers may use non-ASCII letters.
## print is a function
```py
print("a", "b", sep="-", end="!\n")  # → a-b!
```
The old statement `print "hi"` became a syntax error.
## Python 2 to Python 3
|= Python 2 :: Python 3
| 1/2 == 0 :: `1/2 == 0.5`; use `//` to floor
| long, 10L :: one `int` type without limit
| unicode, u"x" :: `str`
| xrange() :: `range()`, which is lazy
| raw_input() :: `input()`
| d.iteritems() :: `d.items()`, a live view
| d.has_key(k) :: `k in d`
| except E, e: :: `except E as e:`
| raise E, "msg" :: `raise E("msg")`
| 0777 :: `0o777`
| a <> b :: `a != b`
| exec code :: `exec(code)`
| 1 < "a" :: raises `TypeError`
| __nonzero__ :: `__bool__`
| it.next() :: `next(it)`
| class C: __metaclass__ = M :: `class C(metaclass=M):`
## New syntax
```py
# annotations, and keyword-only parameters
def f(a: int, *, key=None) -> str: ...

first, *rest = [1, 2, 3]
rest                         # → [2, 3]
{x % 3 for x in range(9)}    # → {0, 1, 2}
{k: len(k) for k in ["a"]}   # → {'a': 1}

def outer():
    n = 0
    def inner():
        nonlocal n           # rebind an outer local
        n += 1
        return n
    return inner()
outer()                      # → 1
```
## Exceptions chain
`raise X from e` records the cause. An exception raised while handling another keeps it as context, and tracebacks show both.
## Lazier built-ins
`map`, `filter`, `zip` and `range` stopped building lists. `dict.keys()` and its relatives return views.
## Classes
- Every class is new-style and derives from `object`.
- `super()` works without arguments.
- Abstract base classes arrive with the `abc` module.
## Removed
- Backticks for `repr`, and the `<>` operator.
- `cmp()`, `apply()`, `file()`, `execfile()` and `basestring`.
- `reduce()` moved to `functools`, `reload()` to `imp`.
- Sorting takes `key=`, no longer `cmp=`.
## New literals
```py
0b101, 0o17                  # → (5, 15)
{1, 2} == set([1, 2])        # → True
```
## Library clean-up
Modules were renamed and grouped: `http`, `urllib`, `tkinter`, `configparser`, `queue`, `pickle` and `io`. `str.format()` became the new formatting tool. The `2to3` program helped to convert code.
# 3.1 | June 2009 | Speed and polish for 3.0 | 1
## OrderedDict
```py
from collections import OrderedDict
d = OrderedDict(b=1, a=2)
d.popitem(last=False)        # → ('b', 1)
```
## Counter
```py
from collections import Counter
Counter("banana")["a"]       # → 3
```
## Thousands separators
```py
format(1234567, ",d")        # → '1,234,567'
"{} {}".format("a", "b")     # → 'a b'
```
Field numbers in `format` became optional.
## Several managers in one with
```py nx
with open("a") as a, open("b") as b:
    ...
```
## Shorter floats
`repr(1.1)` gives `'1.1'`, not `'1.1000000000000001'`. It is the shortest text that reads back as the same number.
## Library
| importlib :: a pure-Python import system begins
| unittest :: test skipping, expected failures, `assertRaises` in `with`
| int.bit_length() :: size of an integer in bits
| itertools :: `combinations_with_replacement`, `compress`
| tkinter.ttk :: native-looking widgets
| json :: gains a C accelerator
## Much faster I/O
The new `io` library was rewritten in C, which removed the worst slowdown of 3.0.
## Also
- Directories and zip files that contain a `__main__.py` can be run directly.
- `string.maketrans` gave way to `bytes.maketrans`.
# 3.2 | February 2011 | No new syntax, a better library and a new GIL | 1
## A pause in the language
A moratorium (PEP 3003) froze the syntax so that other implementations could catch up.
## Thread and process pools
```py
import concurrent.futures as cf
with cf.ThreadPoolExecutor() as ex:
    fut = ex.submit(pow, 2, 5)
fut.result()                 # → 32
```
## argparse
A complete command-line parser replaced `optparse`, with subcommands and generated help.
## lru_cache
```py
from functools import lru_cache

@lru_cache(maxsize=None)
def fib(n):
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)
fib(50)                      # → 12586269025
```
## Interpreter
- A redesigned GIL switches threads by time, every 5 ms, not by counting instructions.
- `.pyc` files moved to `__pycache__`, tagged by version.
- A **stable ABI** lets one C extension serve many versions (PEP 384).
## Library
| datetime.timezone :: time zones with fixed offsets
| tempfile.TemporaryDirectory :: removes itself
| logging.config.dictConfig :: configure from a dict
| html.escape :: make text safe for HTML
| itertools.accumulate :: running totals
| threading.Barrier :: meet before continuing
| ssl.SSLContext :: shared TLS settings
| email :: works with bytes again
| ResourceWarning :: reports files left open
| callable() :: returned after its removal in 3.0
# 3.3 | September 2012 | The release that made Python 3 practical | 2
## yield from
A generator can hand over to another one. This is the basis on which coroutines were built.
```py
def flat(x):
    for y in x:
        if isinstance(y, list):
            yield from flat(y)
        else:
            yield y

list(flat([1, [2, [3]]]))    # → [1, 2, 3]
```
## Virtual environments
`python -m venv env` builds isolated environments without third-party tools (PEP 405).
## Flexible strings
Each string uses 1, 2 or 4 bytes per character, as its content requires (PEP 393). Memory use fell sharply, and the old narrow and wide builds disappeared. `len("\U0001F40D")` is 1 everywhere.
## Better OS errors
`IOError`, `select.error` and others merged into `OSError`, with precise subclasses (PEP 3151).
```py
try:
    open("missing")
except FileNotFoundError as e:
    print(e.errno)           # → 2
try:
    open("missing")
except OSError as e:
    print(type(e).__name__)  # → FileNotFoundError
```
## Easier migration
`u"text"` literals were allowed again (PEP 414), so one code base could support both 2 and 3.
## Hide the context
```py
def get(d, k):
    try:
        return d[k]
    except KeyError:
        raise AttributeError(k) from None
get({}, "x")                 # ! AttributeError
```
## Namespace packages
A package no longer needs `__init__.py`, and its parts may live in several directories (PEP 420).
## New modules
| ipaddress :: IPv4 and IPv6 addresses and networks
| unittest.mock :: replace parts of a system in tests
| faulthandler :: Python traceback when C code crashes
| lzma :: XZ compression
| venv :: virtual environments
## Library
| inspect.signature() :: one way to describe any call
| decimal in C :: up to 120 times faster
| collections.ChainMap :: several dicts as one
| types.SimpleNamespace :: a bare object for attributes
| time.monotonic() :: a clock that never goes back
| time.perf_counter() :: high-resolution timer
| shutil.which() :: find a program on the path
| list.clear(), list.copy() :: match `dict` and `set`
| __qualname__ :: `Outer.method`, not just `method`
## Under the hood
- The import system is now `importlib`, written in Python.
- Instances share the keys of their attribute dicts, so objects take less memory (PEP 412).
- **Hash randomisation** is on by default, which blocks a denial-of-service attack.
- The `py` launcher for Windows picks the right version.
```py
import ipaddress
net = ipaddress.ip_network("10.0.0.0/30")
[str(h) for h in net.hosts()]  # → ['10.0.0.1', '10.0.0.2']
```
