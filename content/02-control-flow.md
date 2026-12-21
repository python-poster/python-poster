---
num: 2
title: Statements & Control Flow
sub: Branching, looping, pattern matching and every statement in the grammar
color: #8a2f3c
hero: match event: case {"key": k}:
cols: 4
---
## Every simple statement
|= Statement :: Purpose
| x = 1 :: bind a name, attribute, item or slice
| x: int = 1 :: annotated assignment
| x += 1 :: augmented assignment; in place if possible
| f(x) :: expression statement
| pass :: do nothing
| del x, d["k"] :: unbind a name or remove an item
| return x :: leave a function, with a value
| yield x :: produce a value from a generator
| raise Err from e :: raise an exception
| break, continue :: leave a loop, or start its next turn
| import, from :: load modules and bind names
| lazy import m :: delay loading until first use (3.15)
| global, nonlocal :: rebind names in outer scopes
| assert cond, msg :: debugging check, removed by `-O`
| type A = int :: create a lazy type alias (3.12)
## Every compound statement
| if / elif / else :: choose a branch
| while ... else :: loop while a condition holds
| for ... else :: loop over an iterable
| match / case :: structural pattern matching
| try / except / finally :: handle exceptions
| with :: run setup and cleanup around a block
| def, class :: define functions and classes
| async def / for / with :: asynchronous versions
## if, elif, else
```py
def grade(score):
    if score >= 90:
        return "A"
    elif score >= 80:
        return "B"
    else:
        return "C"

grade(85)                    # → 'B'
```
A conditional expression picks between two values:
```py
n = 1
f"{n} item{'' if n == 1 else 's'}"  # → '1 item'
```
Comparisons chain, and each operand is evaluated once:
```py
x = 5
0 < x <= 10                  # → True
1 < 3 > 2                    # → True
```
## for loops
A `for` loop asks any iterable for items until it runs out. There is no counter to manage.
```py
for i in range(3):
    print(i, end=" ")        # 0 1 2

for i, ch in enumerate("ab", start=1):
    print(i, ch)             # 1 a, then 2 b

for k, v in {"x": 1}.items():
    print(k, v)

for a, b in zip([1, 2], "ab", strict=True):
    print(a, b)              # ValueError if lengths differ

for item in reversed([1, 2, 3]):
    print(item)

for first, *rest in [(1, 2, 3), (4, 5)]:
    print(first, rest)       # 1 [2, 3], then 4 [5]
```
### range(start, stop, step)
```py
list(range(5))               # → [0, 1, 2, 3, 4]
list(range(2, 10, 3))        # → [2, 5, 8]
list(range(3, 0, -1))        # → [3, 2, 1]
10**9 in range(0, 10**10, 2)  # → True
```
`range` is a lazy sequence: it uses constant memory and tests membership by arithmetic.
## while loops
```py
n, steps = 27, 0
while n != 1:
    n = n // 2 if n % 2 == 0 else 3 * n + 1
    steps += 1
steps                        # → 111
```
Python has no `do ... while`. Use `while True` with a `break`:
```py
data = iter(["a", "b", "quit", "c"])
seen = []
while True:
    line = next(data)
    if line == "quit":
        break
    seen.append(line)
seen                         # → ['a', 'b']
```
## Loop else
The `else` block of a loop runs when the loop finishes **without** `break`. Read it as "no break".
@d_forelse
```py
def smallest_factor(n):
    for d in range(2, int(n**0.5) + 1):
        if n % d == 0:
            break
    else:
        return f"{n} is prime"
    return d

smallest_factor(91)          # → 7
smallest_factor(97)          # → '97 is prime'
```
## The walrus operator :=
`:=` assigns inside an expression and returns the value.
```py
import re
if m := re.search(r"\d+", "order 66"):
    print(m[0])              # 66

chunks = iter([b"ab", b"cd", b""])
size = 0
while chunk := next(chunks):
    size += len(chunk)
size                         # → 4

[y for x in range(5) if (y := x * x) > 3]  # → [4, 9, 16]
```
- It needs parentheses at the top level of an expression statement.
- Inside a comprehension it binds in the enclosing function or module.
## Unpacking
```py
first, *middle, last = range(5)
middle                       # → [1, 2, 3]
(a, b), c = [1, 2], 3        # nested targets
head, *_ = "python"
[*range(3), *"ab"]           # → [0, 1, 2, 'a', 'b']
{**{"a": 1, "b": 2}, "b": 9}  # → {'a': 1, 'b': 9}
a, b, c = 1, 2               # ! ValueError
```
The right side is evaluated in full before any name is bound, left to right.
## match: structural patterns
`match` compares a value with patterns from top to bottom. The first match wins, names are bound, and there is no fall-through.
```py
def handle(cmd):
    match cmd:
        case "quit" | "exit":
            return "bye"
        case ["go", ("n" | "s") as way]:
            return f"going {way}"
        case ["take", item, *more]:
            return f"{item} +{len(more)}"
        case {"op": op, **rest}:
            return f"{op} {rest}"
        case int(n) if n > 100:
            return "big number"
        case _:
            return "unknown"

handle("exit")               # → 'bye'
handle(["go", "n"])          # → 'going n'
handle(["take", "axe", "rope"])  # → 'axe +1'
handle({"op": "add", "x": 1})  # → "add {'x': 1}"
handle(500)                  # → 'big number'
handle(7)                    # → 'unknown'
```
### Pattern types
|= Pattern :: Matches
| 42, "a", None, -1 :: literal; `None`, `True`, `False` by identity
| name :: anything, and binds it
| _ :: anything, binds nothing
| Color.RED :: a dotted name is compared with `==`
| p1 `|` p2 :: either; both must bind the same names
| p as name :: what `p` matches, and binds it
| [a, b, *rest] :: a sequence; not `str`, `bytes` or `bytearray`
| {"k": v, **rest} :: a mapping; extra keys are allowed
| Point(x=0, y=y) :: an instance, then its attributes
| Point(0, y) :: positional, through `__match_args__`
| str() :: any instance of the type
| case p if cond :: a guard, tested after the pattern
A bare name always captures. `case RED:` matches everything; write `case Color.RED:`.
## Matching on classes
```py
from dataclasses import dataclass

@dataclass
class Circle:
    r: float

@dataclass
class Rect:
    w: float
    h: float

def area(shape):
    match shape:
        case Circle(r=0) | Rect(w=0) | Rect(h=0):
            return 0
        case Circle(r):
            return 3 * r * r
        case Rect(w, h):
            return w * h
        case _:
            raise TypeError(f"not a shape: {shape!r}")

area(Circle(2)), area(Rect(2, 5))  # → (12, 10)
```
Dataclasses and named tuples define `__match_args__` for you.
## try in one picture
```py nx
try:
    value = risky()
except (KeyError, IndexError) as e:
    value = None             # runs on these errors
except OSError, TimeoutError:   # no brackets: 3.14
    raise
else:
    use(value)               # runs if nothing was raised
finally:
    cleanup()                # always runs
```
See poster 10 for exceptions in depth.
## with: guaranteed cleanup
```py
from pathlib import Path
with (
    open("a.txt", "w") as src,
    open("b.txt", "w") as dst,
):
    src.write("one")
    dst.write("two")
Path("a.txt").read_text()    # → 'one'
```
Each file is closed when the block ends, even after an exception, `return` or `break`.
## Comprehensions
```py
[x * x for x in range(5)]    # → [0, 1, 4, 9, 16]
[x for x in range(9) if x % 2]  # → [1, 3, 5, 7]
[x + y for x in "ab" for y in "12"]  # → ['a1', 'a2', 'b1', 'b2']
{w: len(w) for w in ("hi", "yes")}  # → {'hi': 2, 'yes': 3}
{c for c in "noon"} == {"n", "o"}  # → True
sum(x * x for x in range(4))  # → 14
```
### Unpacking inside (3.15)
```py
rows = [[1, 2], [3], []]
[*r for r in rows]           # → [1, 2, 3]
{**d for d in ({"a": 1}, {"b": 2})}  # → {'a': 1, 'b': 2}
```
Clauses read left to right like nested loops. The loop variable does not leak out.
## Loop patterns worth knowing
```py
import itertools as it
nums = [3, 1, 4, 1, 5, 9]

any(n > 8 for n in nums)     # → True
all(n > 0 for n in nums)     # → True
next((n for n in nums if n > 3), None)  # → 4
max(nums, key=lambda n: -n)  # → 1
list(it.pairwise(nums))[:2]  # → [(3, 1), (1, 4)]
list(it.batched(nums, 4))    # → [(3, 1, 4, 1), (5, 9)]

for x, y in it.product("ab", [1, 2]):
    ...                      # replaces a nested loop
```
### Do not resize a list while looping over it
```py
nums = [1, 2, 2, 3]
for n in nums:
    if n == 2:
        nums.remove(n)
nums                         # → [1, 2, 3]  (one 2 was skipped)
nums = [n for n in nums if n != 2]
nums                         # → [1, 3]
```
Changing a dict's size during iteration raises `RuntimeError`.
## assert
```py
def mean(xs):
    assert xs, "xs must not be empty"
    return sum(xs) / len(xs)

mean([])                     # ! AssertionError
```
Use it for internal invariants, never to validate input: `python -O` removes it.
## Leaving early
| break :: leaves the innermost loop only
| return :: leaves the function from any depth
| raise SystemExit(2) :: ends the program with exit status 2
| sys.exit("msg") :: prints to stderr, exits with status 1
`return`, `break` or `continue` that leaves a `finally` block gives a `SyntaxWarning` since 3.14, because it would swallow exceptions.
