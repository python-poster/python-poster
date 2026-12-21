---
num: 11
title: Type Hints
sub: Annotations, generics, narrowing and everything in the typing module
color: #155e75
hero: def first[T](xs: list[T]) -> T:
cols: 4
---
## The idea
Annotations describe types for people and tools. The interpreter does not enforce them. A type checker such as mypy, Pyright, Pyrefly or ty reads the code and reports mismatches before it runs.
```py
def total(prices: list[float], tax: float = 0.2) -> float:
    return sum(prices) * (1 + tax)

count: int = 0               # annotated variable
name: str                    # declared, not assigned
total([10.0, 20.0], 0)       # → 30.0
```
Typing is gradual: code without annotations is treated as `Any` and left alone.
## Building blocks
|= Annotation :: Meaning
| int, str, MyClass :: an instance of that class or a subclass
| None :: the value `None`
| int `|` str :: either type (3.10)
| str `|` None :: may be missing; same as `Optional[str]`
| list[int] :: list whose items are `int` (3.9)
| dict[str, int] :: key type, then value type
| tuple[int, str] :: exactly two items
| tuple[int, ...] :: any number of `int`
| tuple[()] :: the empty tuple
| type[C] :: the class `C` itself, or a subclass
| Callable[[int, str], bool] :: a function with that signature
| Callable[..., bool] :: any arguments
| Any :: switch checking off
| object :: anything, but you must narrow before use
| Literal["r", "w"] :: only these exact values
| Final :: never reassigned or overridden
| ClassVar[int] :: class attribute, not a field
| Annotated[int, meta] :: a type plus metadata for other tools
| LiteralString :: a string built only from literals
| Never, NoReturn :: no value can exist; the call never returns
| Self :: the current class (3.11)
## Accept broad, return narrow
Parameters should ask for the least they need. Results should promise the most they can.
| Iterable[T] :: can be looped over once
| Collection[T] :: also has `len` and `in`
| Sequence[T] :: also has indexing; `list`, `tuple`, `str`
| Mapping[K, V] :: read-only view of a dict
| MutableMapping[K, V] :: a dict you will change
| Iterator[T] :: returned by a simple generator
| Generator[Y, S, R] :: yields, accepts, returns; `S` and `R` optional
| Awaitable[T], Coroutine :: asynchronous results
```py
from collections.abc import Iterable, Iterator

def evens(xs: Iterable[int]) -> Iterator[int]:
    for x in xs:
        if x % 2 == 0:
            yield x

list(evens({2, 3, 4}))       # → [2, 4]
```
Import these from `collections.abc`. The capitalised `typing.List`, `Dict` and similar aliases are deprecated.
## Generics (3.12 syntax)
Square brackets after a name declare type parameters.
```py
from collections.abc import Callable, Hashable

def first[T](xs: list[T]) -> T:
    return xs[0]

class Stack[T]:
    def __init__(self) -> None:
        self.items: list[T] = []
    def push(self, x: T) -> None:
        self.items.append(x)
    def pop(self) -> T:
        return self.items.pop()

type Pair[T] = tuple[T, T]   # lazy alias, may be recursive
type Json = (dict[str, Json] | list[Json]
             | str | int | float | bool | None)

s = Stack[int]()
s.push(1)
s.pop(), Pair.__value__      # → (1, tuple[T, T])
first.__type_params__        # → (T,)
```
|= Parameter :: Meaning
| [T] :: any type
| [T: Hashable] :: upper bound: `Hashable` or narrower
| [T: (int, str)] :: constrained: exactly one of these
| [T = int] :: default (3.13)
| [*Ts] :: any number of types, for variadic generics
| [**P] :: a whole parameter list
### Old spelling, still common
```py
from typing import TypeVar, Generic
T = TypeVar("T", bound=str)
class Box(Generic[T]): ...
Box[str]                     # → __main__.Box[str]
```
## Variance
Is `Box[Dog]` usable where `Box[Animal]` is expected?
@d_variance
With the 3.12 syntax the checker works this out. `list` is invariant because you could append a `Cat`; a `Sequence` is covariant because you can only read it.
## Typing decorators
`ParamSpec` carries the wrapped signature through.
```py
import functools

def logged[**P, R](fn: Callable[P, R]) -> Callable[P, R]:
    @functools.wraps(fn)
    def inner(*args: P.args, **kwargs: P.kwargs) -> R:
        return fn(*args, **kwargs)
    return inner

@logged
def add(a: int, b: int) -> int:
    return a + b

add(1, 2)                    # → 3
```
`Concatenate[X, P]` adds or removes leading parameters.
## Protocols: structural types
A class matches when it has the right members. It does not need to inherit.
```py
from typing import Protocol

class HasArea(Protocol):
    def area(self) -> float: ...

class Square:                # no inheritance needed
    def __init__(self, s: float) -> None:
        self.s = s
    def area(self) -> float:
        return self.s ** 2

def biggest(shapes: Iterable[HasArea]) -> HasArea:
    return max(shapes, key=lambda s: s.area())

biggest([Square(1), Square(3)]).s  # → 3
```
Add `@runtime_checkable` to allow `isinstance`. It checks that the members exist, not their types.
~ SupportsInt SupportsFloat SupportsAbs SupportsIndex SupportsBytes SupportsRound SupportsComplex
## TypedDict: shaped dictionaries
```py
from typing import TypedDict, NotRequired, ReadOnly

class Movie(TypedDict):
    title: str
    year: NotRequired[int]
    id: ReadOnly[int]

m: Movie = {"title": "Brazil", "id": 7}
type(m)                      # → <class 'dict'>
Movie.__required_keys__ == {"title", "id"}  # → True
```
| total=False :: every key is optional
| Required, NotRequired :: per-key control (3.11)
| ReadOnly :: do not modify (3.13)
| closed=True :: no other keys allowed (3.15)
| extra_items=int :: other keys hold `int` (3.15)
| **kw: Unpack[Movie] :: precise keyword arguments (3.12)
## Narrowing
Inside a tested branch, the checker knows more.
@d_narrow
```py
def show(x: int | str | None) -> str:
    if x is None:
        return "nothing"
    if isinstance(x, str):
        return x.upper()     # x is str here
    return f"{x:+d}"         # x is int here

show(None), show("a"), show(5)  # → ('nothing', 'A', '+5')
```
These narrow: `is None`, `isinstance`, `issubclass`, `callable`, `==` with literals, `in`, truth tests, `match`, `assert` and early `return`.
### Your own test
```py
from typing import TypeIs

def is_strs(xs: list[object]) -> TypeIs[list[str]]:
    return all(isinstance(x, str) for x in xs)
```
`TypeIs` (3.13) narrows both branches. `TypeGuard` (3.10) narrows only the true one.
## Exhaustiveness
```py
from typing import Literal, assert_never

type Op = Literal["add", "sub"]

def run(op: Op, a: int, b: int) -> int:
    match op:
        case "add":
            return a + b
        case "sub":
            return a - b
        case _:
            assert_never(op)   # error if a case is missed

run("sub", 5, 3)             # → 2
run("mul", 5, 3)             # ! AssertionError
```
## Overloads, override, final
```py
from typing import overload, override, final

@overload
def get(i: int) -> str: ...
@overload
def get(i: slice) -> list[str]: ...
def get(i):
    return ["a", "b", "c"][i]

get(0), get(slice(2))        # → ('a', ['a', 'b'])

class Base:
    def run(self) -> None: ...

@final                       # no subclasses
class Child(Base):
    @override                # checker verifies the name
    def run(self) -> None: ...
```
## New names for old types
```py
from typing import NewType
UserId = NewType("UserId", int)
uid = UserId(5)
type(uid)                    # → <class 'int'>  (free at run time)
```
The checker treats `UserId` as a distinct subtype of `int`, so plain numbers cannot be passed by mistake.
## Annotations at run time
Since 3.14 annotations are evaluated lazily, so forward references need no quotes.
```py
import annotationlib as al

class Node:
    next: Node | None        # Node is not defined yet
    data: Missing

al.get_annotations(Node, format=al.Format.STRING)["data"]  # → 'Missing'
fr = al.get_annotations(Node, format=al.Format.FORWARDREF)
type(fr["data"]).__name__    # → 'ForwardRef'
Node.__annotations__         # ! NameError
```
| Format.VALUE :: real objects; may raise `NameError`
| Format.FORWARDREF :: placeholders for unknown names
| Format.STRING :: source text
```py
from typing import get_type_hints, get_origin, get_args
def f(x: list[int]) -> None: ...
get_type_hints(f)["x"]       # → list[int]
get_origin(list[int])        # → <class 'list'>
get_args(list[int])          # → (<class 'int'>,)
```
## Talking to the checker
| cast(T, x) :: "trust me"; does nothing at run time
| reveal_type(x) :: report the inferred type
| assert_type(x, T) :: fail the check if it differs
| TYPE_CHECKING :: true only for checkers
| # type: ignore :: silence one line
| @no_type_check :: skip a function or class
| TypeForm[T] :: a value that is itself a type (3.15)
| @disjoint_base :: cannot be combined with another such base (3.15)
| @dataclass_transform :: "this decorator acts like dataclass"
| .pyi files :: stubs: signatures without code
| py.typed :: marks a package as shipping types
## Good habits
- Annotate function signatures first. Local variables are usually inferred.
- Prefer `object` to `Any` when you really mean "anything".
- Use a `Protocol` for what you consume, and concrete types for what you return.
- Turn on your checker's strict mode for new code and run it in CI.
