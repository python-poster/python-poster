---
num: 9
title: Iterators, Generators & Context Managers
sub: Lazy sequences, the itertools toolbox, and setup and cleanup you can rely on
color: #3f6212
hero: yield
cols: 4
---
## The iteration protocol
- An **iterable** has `__iter__()`, which returns an iterator.
- An **iterator** has `__next__()`, which returns the next item or raises `StopIteration`. Its `__iter__()` returns itself.
@d_iterproto
```py
it = iter("ab")
next(it), next(it)           # → ('a', 'b')
next(it)                     # ! StopIteration
next(it, "done")             # → 'done'
iter(it) is it               # → True
```
### What for really does
```py
def for_each(iterable, body):
    it = iter(iterable)
    while True:
        try:
            item = next(it)
        except StopIteration:
            break
        body(item)

for_each([1, 2], print)      # → 1 2
```
### iter(callable, sentinel)
```py
from io import StringIO
f = StringIO("abcdefg")
list(iter(lambda: f.read(3), ""))  # → ['abc', 'def', 'g']
```
## Writing an iterator by hand
```py
class Countdown:
    def __init__(self, n):
        self.n = n
    def __iter__(self):
        return self
    def __next__(self):
        if self.n <= 0:
            raise StopIteration
        self.n -= 1
        return self.n + 1

c = Countdown(3)
list(c), list(c)             # → ([3, 2, 1], [])
```
An iterator is used up after one pass. To allow many passes, write `__iter__` as a generator on a separate container:
```py
class Deck:
    def __init__(self, cards):
        self.cards = cards
    def __iter__(self):
        yield from self.cards

d = Deck("AKQ")
list(d) == list(d)           # → True
```
## Generators
A function that contains `yield` returns a generator. Its body runs only when asked, and pauses at each `yield` with all local state kept.
```py
def countdown(n):
    while n:
        yield n
        n -= 1

g = countdown(3)
next(g)                      # → 3
list(g)                      # → [2, 1]

def fib():
    a, b = 0, 1
    while True:              # infinite is fine
        yield a
        a, b = b, a + b

from itertools import islice
list(islice(fib(), 8))       # → [0, 1, 1, 2, 3, 5, 8, 13]
```
@d_genstates
```py
import inspect
g = countdown(1)
inspect.getgeneratorstate(g)  # → 'GEN_CREATED'
next(g); inspect.getgeneratorstate(g)  # → 'GEN_SUSPENDED'
g.close(); inspect.getgeneratorstate(g)  # → 'GEN_CLOSED'
```
## yield from
Delegates to another iterable, and passes through `send`, `throw` and the return value.
```py
def walk(tree):
    for node in tree:
        if isinstance(node, list):
            yield from walk(node)
        else:
            yield node

list(walk([1, [2, [3]], 4]))  # → [1, 2, 3, 4]

def inner():
    yield 1
    return "result"
def outer():
    got = yield from inner()
    yield got
list(outer())                # → [1, 'result']
```
## Two-way generators
```py
def averager():
    total = count = 0
    avg = None
    while True:
        x = yield avg        # receives send(x)
        total += x
        count += 1
        avg = total / count

avg = averager()
next(avg)                    # advance to the first yield
avg.send(10), avg.send(20)   # → (10.0, 15.0)
avg.close()
```
| next(g) :: resume; same as `g.send(None)`
| g.send(v) :: resume, with `yield` evaluating to `v`
| g.throw(exc) :: raise `exc` at the paused `yield`
| g.close() :: raise `GeneratorExit` there
| return v :: ends it with `StopIteration(v)`
## Generator expressions
```py
squares = (n * n for n in range(10**9))  # instant
next(squares), next(squares)  # → (0, 1)
sum(len(w) for w in ["a", "bcd"])  # → 4
",".join(str(n) for n in range(3))  # → '0,1,2'
[*(*r for r in [[1], [2, 3]])]  # → [1, 2, 3]  (3.15)
```
A list comprehension builds everything now. A generator expression holds one item at a time.
## Pipelines
Chain small generators. Data flows one item at a time, so memory stays flat whatever the input size.
@d_pipegen
```py
def read(lines):
    for line in lines:
        yield line.strip()

def keep(lines, word):
    return (ln for ln in lines if word in ln)

def field(lines, i):
    return (ln.split()[i] for ln in lines)

log = ["ERROR disk 91", "INFO ok 1", "ERROR net 7"]
list(field(keep(read(log), "ERROR"), 1))  # → ['disk', 'net']
```
## itertools: the whole module
Examples show the result as a list.
|= Function :: Example :: Gives
| count :: `count(10, 5)` :: 10 15 20 ...
| cycle :: `cycle("ab")` :: a b a b ...
| repeat :: `repeat(7, 3)` :: 7 7 7
| accumulate :: `accumulate([1, 2, 3])` :: 1 3 6
| batched :: `batched("abcde", 2)` :: ab cd e
| chain :: `chain("ab", "c")` :: a b c
| compress :: `compress("abc", [1, 0, 1])` :: a c
| dropwhile :: `dropwhile(f, [1, 5, 2])` :: 5 2, if `f` is `x < 3`
| takewhile :: `takewhile(f, [1, 5, 2])` :: 1
| filterfalse :: `filterfalse(f, [1, 5, 2])` :: 5
| groupby :: `groupby("aabc")` :: a:aa b:b c:c
| islice :: `islice("abcd", 1, 3)` :: b c
| pairwise :: `pairwise("abc")` :: ab bc
| starmap :: `starmap(pow, [(2, 3)])` :: 8
| tee :: `tee(it, 2)` :: two independent iterators
| zip_longest :: `zip_longest("ab", "x")` :: ax b-, with `fillvalue="-"`
| product :: `product("ab", "xy")` :: ax ay bx by
| permutations :: `permutations("abc", 2)` :: ab ac ba bc ca cb
| combinations :: `combinations("abc", 2)` :: ab ac bc
| combinations_with _replacement :: `(..., 2)` on `"ab"` :: aa ab bb
`groupby` only groups neighbours, so sort by the same key first.
```py
from itertools import groupby, batched, chain, product
words = sorted(["bee", "ant", "ape"])
[(k, len(list(v))) for k, v in groupby(words, lambda w: w[0])]
# gives [('a', 2), ('b', 1)]
list(chain.from_iterable([[1], [2, 3]]))  # → [1, 2, 3]
list(batched("abcd", 2, strict=True))  # → [('a', 'b'), ('c', 'd')]
len(list(product(range(2), repeat=3)))  # → 8
```
## Built-ins for iteration
| enumerate(it, start=0) :: pairs of index and item
| zip(a, b, strict=False) :: parallel items; `strict` checks lengths
| map(f, a, b) :: apply `f`; `strict=` too (3.14)
| filter(f, it) :: items where `f` is true
| reversed(seq) :: last to first
| sorted(it) :: a new list
| sum min max any all :: reduce to one value
| aiter(x), anext(x) :: asynchronous versions
`zip`, `map`, `filter`, `enumerate` and `reversed` return one-shot iterators.
```py
matrix = [(1, 2, 3), (4, 5, 6)]
list(zip(*matrix))           # → [(1, 4), (2, 5), (3, 6)]
list(zip([1, 2], [3], strict=True))  # ! ValueError
```
## The with statement
A context manager pairs setup with guaranteed cleanup.
@d_with
```py
class Managed:
    def __enter__(self):
        events.append("open")
        return self          # bound by "as"
    def __exit__(self, exc_type, exc, tb):
        events.append("close")
        return exc_type is KeyError   # True hides it

events = []
with Managed():
    raise KeyError("hidden")
events                       # → ['open', 'close']
```
## Context managers from generators
```py
from contextlib import contextmanager

@contextmanager
def tag(name, out):
    out.append(f"<{name}>")  # setup
    try:
        yield out            # value for "as"
    finally:
        out.append(f"</{name}>")  # cleanup

with tag("b", []) as out:
    out.append("bold")
"".join(out)                 # → '<b>bold</b>'
```
Without `try ... finally`, the cleanup is skipped when the block raises.
### The rest of contextlib
| suppress(*errors) :: ignore the listed exceptions
| closing(x) :: call `x.close()` at the end
| redirect_stdout(f) :: send `print` elsewhere
| chdir(path) :: change directory for a while (3.11)
| nullcontext(x) :: do nothing; fills an optional slot
| ExitStack() :: collect a variable number of cleanups
| asynccontextmanager :: for `async with`
```py
import contextlib, io
with contextlib.suppress(FileNotFoundError):
    open("missing.txt")
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    print("captured")
buf.getvalue()               # → 'captured\n'
```
## Everyday context managers
| open(path) :: close the file
| threading.Lock() :: release the lock
| tempfile.TemporaryDirectory() :: delete the folder
| sqlite3.connect(db) :: commit or roll back; does not close
| decimal.localcontext() :: restore precision
| concurrent.futures executors :: wait for workers
| warnings.catch_warnings() :: restore filters
| unittest.mock.patch() :: undo the patch
## Asynchronous iteration
```py
import asyncio

async def ticker(n):
    for i in range(n):
        await asyncio.sleep(0)
        yield i

async def main():
    return [i * 2 async for i in ticker(3)]

asyncio.run(main())          # → [0, 2, 4]
```
## Sharing iterators between threads
Generators are not thread-safe. Python 3.15 adds wrappers in `threading`:
| serialize_iterator(it) :: one lock around `next()`
| synchronized_iterator(f) :: decorator form for generator functions
| concurrent_tee(it, n) :: independent copies for `n` threads
